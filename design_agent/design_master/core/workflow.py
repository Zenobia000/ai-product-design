"""設計大師核心工作流（P§3）。

只依賴 Ports（研究輸入、管理審核、設計輸出、LLM）與本機持久化層；
不認識任何目錄名稱或 Adapter 類別。每一步都可中斷後重跑（冪等）。
"""

from __future__ import annotations

import json
import re

import logging
import uuid
from dataclasses import dataclass, field
from typing import Callable

from design_master.core.canonical import REVIEWER_LABELS, GateStatus, build_canonical
from design_master.core.errors import (
    BudgetExceeded,
    GateViolation,
    GenerationFailed,
    IllegalTransition,
    LLMError,
    PortUnavailable,
)
from design_master.core import confirmation as cf
from design_master.core import prototype as pt
from design_master.core.generation import ProposalGenerator
from design_master.core.heartbeat import Heartbeat, seconds_since_beat
from design_master.core.llm import StructuredLLM
from design_master.core.models import (
    MODULE_ACTOR,
    CommonSpec,
    MissingItem,
    Proposal,
    ProposalSet,
    PrototypeVersion,
    UXStage,
    ValidationReport,
    content_hash,
    is_module_actor,
    utcnow,
)
from design_master.core.routing import CLOUD, CloudGuard, CloudModelUnavailable, RouteDecision, decide_route
from design_master.core.repository import Repository
from design_master.core.research import (
    build_spec,
    extract_structured,
    gate1_summary,
    has_structured_content,
    validate_package,
)
from design_master.core.state import (
    GateRecord,
    HandoffRecord,
    PublishRecord,
    RunRecord,
    SelectionRecord,
    State,
    SupplementRecord,
    TaskRecord,
)
from design_master.core.validation import suspects, validate_set
from design_master.ports import DesignOutputPort, LLMProviderPort, ResearchInputPort, ReviewPort
from design_master.ports.contracts import (
    HandoffPackage,
    PackageRef,
    PublishRequest,
    ResearchPackage,
    ReviewRequest,
    ReviewResult,
    SupplementRequest,
)
from design_master.renderers.markdown_renderer import render_markdown

log = logging.getLogger(__name__)

PROPOSALS_MD = "Product_Design_Proposals.md"
PROPOSALS_PDF = "Product_Design_Proposals.pdf"
APPROVED_MD = "Approved_Design.md"
APPROVED_PDF = "Approved_Design.pdf"


def proposal_file_stem(index: int, name: str, is_test: bool) -> str:
    """單一方案檔名：test1_(片段式協作編輯器)。去掉 LLM 常加的「A.」前綴與檔名不允許的字元。"""
    clean = re.sub(r"^\s*[A-Za-z0-9]{1,2}\s*[.、:：)）]\s*", "", name or "").strip()
    clean = re.sub(r'[\\/:*?"<>|\r\n\t]+', "_", clean)[:40].strip(" ._") or f"方案{index}"
    return f"{'test' if is_test else '方案'}{index}_({clean})"


@dataclass
class WorkflowSettings:
    gate2_threshold: float = 85.0
    min_diversity: float = 0.35
    repair_rounds: int = 2
    llm_retry_limit: int = 3
    token_budget: int = 0
    use_json_schema: bool = True
    prototype_generator: str = "template"
    prototype_max_rounds: int = 2
    heartbeat_seconds: float = 15.0
    stall_tolerance_seconds: float = 45.0


@dataclass
class RunReport:
    task_id: str
    state: str
    messages: list[str] = field(default_factory=list)

    def say(self, msg: str) -> None:
        log.info(msg)
        self.messages.append(msg)


class DesignMasterWorkflow:
    def __init__(
        self,
        repo: Repository,
        research_input: ResearchInputPort,
        review: ReviewPort,
        output: DesignOutputPort,
        llm_provider: LLMProviderPort | None,
        settings: WorkflowSettings | None = None,
        cloud_provider: LLMProviderPort | None = None,
        pdf_renderer=None,
        progress: Callable[[str], None] | None = None,
    ) -> None:
        self.repo = repo
        self.research_input = research_input
        self.review = review
        self.output = output
        self.llm_provider = llm_provider
        self.cloud_provider = cloud_provider
        self.last_route = RouteDecision("local_gpu", "")
        self.settings = settings or WorkflowSettings()
        self.pdf_renderer = pdf_renderer
        self.progress = progress or (lambda m: log.info(m))

    # ------------------------------------------------------------------
    # 共用
    # ------------------------------------------------------------------

    def _llm(self, sensitivity: str = "unknown", route_override: str = "") -> StructuredLLM:
        """依資料分級選模型（docs ADR-003）：只有 exportable 走雲端；雲端失敗不自動改走地端。"""
        decision = decide_route(sensitivity, self.cloud_provider is not None, route_override)
        self.last_route = decision
        if decision.route == CLOUD:
            provider: LLMProviderPort = CloudGuard(self.cloud_provider, sensitivity)  # type: ignore[arg-type]
        else:
            if self.llm_provider is None:
                raise PortUnavailable("llm", "disabled", "地端 LLM Provider 未配置")
            provider = self.llm_provider
        return StructuredLLM(
            provider,
            retry_limit=self.settings.llm_retry_limit,
            token_budget=self.settings.token_budget,
            use_schema=self.settings.use_json_schema,
        )

    def _save(self, task: TaskRecord) -> None:
        self.repo.save_task(task)

    def _spec(self, task: TaskRecord) -> CommonSpec | None:
        if task.current_spec_version is None:
            return None
        return self.repo.load_spec(task.task_id, task.current_spec_version)

    def _set(self, task: TaskRecord) -> ProposalSet | None:
        if task.current_set_version is None:
            return None
        return self.repo.load_set(task.task_id, task.current_set_version)

    def _pause(self, task: TaskRecord, report: RunReport, reason: str) -> None:
        if task.state != State.PAUSED:
            task.transition(State.PAUSED, reason)
        task.last_error = reason
        self._save(task)
        report.say(f"暫停：{reason}")

    def load_or_create(self, task_id: str, project_id: str = "", is_test: bool = False) -> TaskRecord:
        task = self.repo.load_task(task_id)
        if task is None:
            task = TaskRecord(task_id=task_id, project_id=project_id, is_test=is_test)
            self._save(task)
        return task

    # ------------------------------------------------------------------
    # 1. 研究輸入
    # ------------------------------------------------------------------

    def discover(self, report: RunReport) -> list[PackageRef]:
        listing = self.research_input.list_packages()
        for p in listing.problems:
            report.say(f"輸入端問題：{p}")
        if listing.status == "not_configured":
            raise PortUnavailable("research_input", self.research_input.mode, "；".join(listing.problems) or "未配置")
        if listing.status == "empty":
            report.say("研究輸入目前沒有資料，等待研究大師提供")
        return listing.packages

    def ingest(self, task: TaskRecord, ref: PackageRef, report: RunReport) -> bool:
        """載入研究包並建立新版共同規格。回傳 True 表示有新版本被處理。"""
        if ref.research_version and ref.research_version in task.research_versions:
            return False
        pkg = self.research_input.load_package(ref)
        if pkg.task_id and pkg.task_id != task.task_id:
            report.say(f"略過不屬於本任務的研究包 {ref.package_id}")
            return False
        if not task.project_id:
            task.project_id = pkg.project_id
        if pkg.is_test:
            task.is_test = True
        missing, format_errors = validate_package(pkg)
        if pkg.research_version and pkg.research_version in task.research_versions:
            return False
        if format_errors:
            task.last_error = "；".join(format_errors)
            if task.state != State.INPUT_INVALID:
                task.transition(State.INPUT_INVALID, f"研究包格式錯誤：{task.last_error}")
            self._save(task)
            report.say(f"研究包 {ref.package_id} 格式錯誤：{task.last_error}")
            return False

        # 新研究版本使所有既有審核、方案與選擇失效（以版本綁定自動失效）
        previous_state = task.state
        self.repo.save_research(task.task_id, pkg)
        task.research_versions.append(pkg.research_version)
        task.current_research_version = pkg.research_version
        for sup in task.supplements:
            if not sup.fulfilled_by_version:
                sup.fulfilled_by_version = pkg.research_version

        critical_pre = [m for m in missing if m.severity == "critical"]
        if critical_pre:
            spec = None
            task.current_spec_version = None
            task.current_set_version = None
        else:
            if has_structured_content(pkg.structured):
                structured = pkg.structured
            else:
                report.say(f"研究包 {pkg.research_version} 沒有結構化欄位，以 LLM 從 {len(pkg.sources)} 份文件抽取（結果標 INFERRED，需經第一道審核）")
                structured = extract_structured(pkg, self._llm(pkg.sensitivity, task.route_override), self.progress)
            version = (task.current_spec_version or 0) + 1
            spec = build_spec(pkg, structured, version, missing)
            self.repo.save_spec(spec)
            task.current_spec_version = version
            task.current_set_version = None

        crit = critical_pre or (spec.critical_missing if spec else [])
        if crit:
            self._request_supplement(task, "validation", "研究資料有關鍵缺失", [f"{m.field}：{m.message}" for m in crit], report)
            target = State.AWAITING_RESEARCH
        else:
            target = State.SPEC_DRAFTED
        if previous_state not in (State.CREATED, State.AWAITING_RESEARCH, State.INPUT_INVALID):
            report.say(f"收到新研究版本 {pkg.research_version}：既有審核、方案與選擇依版本綁定自動失效，需重新通過第一道審核")
        self._move_to(task, target, f"接收研究版本 {pkg.research_version}")
        self._save(task)
        report.say(f"已接收研究版本 {pkg.research_version}（{len(pkg.sources)} 份來源，經由 {pkg.received_via}）")
        return True

    def _move_to(self, task: TaskRecord, target: State, reason: str) -> None:
        """轉到目標狀態；若不能直接轉換，經由 SPEC_DRAFTED（所有進行中狀態都可回到此處）。"""
        if task.state == target and target == State.AWAITING_RESEARCH:
            return
        if target in _allowed(task.state):
            task.transition(target, reason)
            return
        task.transition(State.SPEC_DRAFTED, reason)
        if target != State.SPEC_DRAFTED:
            task.transition(target, reason)

    def _request_supplement(self, task: TaskRecord, origin: str, reason: str, items: list[str], report: RunReport) -> None:
        req = SupplementRequest(task_id=task.task_id, project_id=task.project_id,
                                research_version=task.current_research_version, reason=reason, items=items,
                                origin=origin)  # type: ignore[arg-type]
        try:
            ack = self.research_input.request_supplement(req)
            status, detail = ack.status, ack.detail
        except PortUnavailable as exc:
            status, detail = "not_configured", str(exc)
        task.supplements.append(SupplementRecord(request_id=req.request_id, origin=origin, reason=reason, items=items,
                                                 ack_status=status, research_version_at_request=task.current_research_version))
        self.repo.save_json(task.task_id, f"supplements/{req.request_id}.json", req.model_dump(mode="json"))
        report.say(f"補件請求 {req.request_id}（{status}）：{reason}；{'；'.join(items[:5])}{'…' if len(items) > 5 else ''}。{detail}")

    # ------------------------------------------------------------------
    # 2. 審核
    # ------------------------------------------------------------------

    def _submit_gate1(self, task: TaskRecord, spec: CommonSpec, report: RunReport) -> None:
        pkg = self.repo.load_research(task.task_id, spec.research_version)
        req = ReviewRequest(task_id=task.task_id, project_id=task.project_id, gate=1,
                            research_version=spec.research_version, spec_version=spec.spec_version,
                            spec_fingerprint=spec.fingerprint(), is_test=task.is_test,
                            summary_markdown=gate1_summary(spec, pkg) if pkg else "")
        sub = self.review.submit(req)
        if sub.status != "submitted":
            raise PortUnavailable("review", self.review.mode, sub.detail or "審核端未就緒")
        task.gate1.append(GateRecord(request_id=req.request_id, gate=1, research_version=req.research_version,
                                     spec_version=req.spec_version, spec_fingerprint=req.spec_fingerprint))
        task.transition(State.GATE1_PENDING, f"送第一道審核 {req.request_id}")
        self._save(task)
        report.say(f"已送第一道管理審核（{req.request_id}）。{sub.detail}")

    def _effective(self, task: TaskRecord, rec: GateRecord, result: ReviewResult, spec: CommonSpec) -> tuple[str, str]:
        """依規則決定實際生效的審核結果；人工或測試回覆都要過同一套檢查。"""
        if result.request_id != rec.request_id or result.gate != rec.gate:
            return "reject", "審核結果與送審請求不對應"
        if result.decision == "reject":
            return "reject", ""
        if result.reviewer_kind == "test_double" and not task.is_test:
            return "reject", "測試替身的審核結果不得用於正式任務"
        if result.reviewer_kind == "human_proxy" and is_module_actor(result.reviewer):
            return "reject", "人工暫代審核的審核者不得是系統（module:*）"
        if rec.gate == 1 and spec.critical_missing:
            return "reject", "仍有關鍵缺失，第一道審核不得通過"
        if rec.gate == 2:
            if result.critical_issues:
                return "reject", "有重大缺失，無論分數多高皆不得通過"
            if result.score is None or result.score < self.settings.gate2_threshold:
                return "reject", f"分數 {result.score} 低於門檻 {self.settings.gate2_threshold}"
        return "approve", ""

    def _poll_gate(self, task: TaskRecord, gate: int, report: RunReport) -> bool:
        rec = task.latest_gate(gate)
        if rec is None or rec.result is not None:
            return False
        result = self.review.fetch_result(rec.request_id)
        if result is None:
            report.say(f"第{'一' if gate == 1 else '二'}道審核（{rec.request_id}）等待中")
            return False
        spec = self._spec(task)
        assert spec is not None
        decision, why = self._effective(task, rec, result, spec)
        rec.result = result
        rec.effective_decision = decision  # type: ignore[assignment]
        rec.override_reason = why
        self.repo.save_json(task.task_id, f"reviews/{rec.request_id}.json", result.model_dump(mode="json"))
        who = REVIEWER_LABELS.get(result.reviewer_kind, result.reviewer_kind)
        if decision == "approve":
            target = State.GATE1_APPROVED if gate == 1 else State.AWAITING_HUMAN_SELECTION
            task.transition(target, f"第{'一' if gate == 1 else '二'}道審核通過（{who}）")
            report.say(f"第{'一' if gate == 1 else '二'}道審核通過（{who}，分數 {result.score}）")
        else:
            target = State.GATE1_REJECTED if gate == 1 else State.GATE2_REJECTED
            task.transition(target, f"第{'一' if gate == 1 else '二'}道審核退回（{who}）{('：' + why) if why else ''}")
            report.say(f"第{'一' if gate == 1 else '二'}道審核退回（{who}）{('：' + why) if why else ''}")
            if gate == 1:
                # 第一道退回：一律依退回要求向研究大師請求補充或修正資料，不自行改寫研究內容
                items = list(result.supplement_requests) or (
                    list(result.revision_instructions) + [f"重大缺失：{c}" for c in result.critical_issues]
                ) or [why or "依第一道審核意見修正研究資料與共同規格"]
                self._request_supplement(task, "gate1", "第一道審核退回，請研究大師補充或修正", items, report)
            else:
                if result.supplement_requests:
                    self._request_supplement(task, "gate2", "第二道審核要求補研究資料", result.supplement_requests, report)
                task.pending_revisions = list(result.revision_instructions) + [f"重大缺失：{c}" for c in result.critical_issues]
                if why:
                    task.pending_revisions.append(f"審核未通過原因：{why}")
        self._save(task)
        return True

    def _submit_gate2(self, task: TaskRecord, spec: CommonSpec, pset: ProposalSet, locations: list[str], report: RunReport,
                      report_v: ValidationReport | None = None) -> None:
        req = ReviewRequest(task_id=task.task_id, project_id=task.project_id, gate=2,
                            research_version=spec.research_version, spec_version=spec.spec_version,
                            spec_fingerprint=spec.fingerprint(), set_version=pset.set_version,
                            set_fingerprint=pset.fingerprint(), document_locations=locations, is_test=task.is_test,
                            summary_markdown=gate2_summary(spec, pset, report_v, locations))
        sub = self.review.submit(req)
        if sub.status != "submitted":
            raise PortUnavailable("review", self.review.mode, sub.detail or "審核端未就緒")
        task.gate2.append(GateRecord(request_id=req.request_id, gate=2, research_version=req.research_version,
                                     spec_version=req.spec_version, spec_fingerprint=req.spec_fingerprint,
                                     set_version=pset.set_version, set_fingerprint=req.set_fingerprint))
        task.transition(State.GATE2_PENDING, f"送第二道審核 {req.request_id}")
        self._save(task)
        report.say(f"已送第二道管理審核（{req.request_id}）。{sub.detail}")

    # ------------------------------------------------------------------
    # 3. 生成、渲染、發布
    # ------------------------------------------------------------------

    def gate_statuses(self, task: TaskRecord, spec: CommonSpec, pset: ProposalSet | None) -> list[GateStatus]:
        out = []
        for gate in (1, 2):
            rec = task.latest_gate(gate)
            if rec is None:
                out.append(GateStatus(gate=gate, status="未送審"))
                continue
            valid = task.gate1_valid(spec.fingerprint()) if gate == 1 else (
                pset is not None and task.gate2_valid(pset.set_version, pset.fingerprint()))
            r = rec.result
            if r is None:
                status = "待審"
            elif rec.effective_decision == "approve":
                status = "通過" if valid else "已失效"
            else:
                status = "退回"
            if gate == 2 and pset is not None and rec.set_version != pset.set_version:
                status = "未送審（新版本）"
                r = None
            out.append(GateStatus(
                gate=gate, status=status, request_id=rec.request_id,
                reviewer_kind=r.reviewer_kind if r else "",
                reviewer_label=REVIEWER_LABELS.get(r.reviewer_kind, "") if r else "",
                score=r.score if r else None, decided_at=r.decided_at if r else "",
                comments=(r.comments + (f"（{rec.override_reason}）" if rec.override_reason else "")) if r else "",
            ))
        return out

    def render_documents(self, task: TaskRecord, spec: CommonSpec, pset: ProposalSet, report_v: ValidationReport, stage: str) -> dict[str, bytes]:
        canonical = build_canonical(stage, spec, pset, self.gate_statuses(task, spec, pset), report_v)  # type: ignore[arg-type]
        docs = {PROPOSALS_MD: render_markdown(canonical).encode("utf-8")}
        if self.pdf_renderer is not None:
            docs[PROPOSALS_PDF] = self.pdf_renderer.render(canonical)
        # 每個方案另外輸出一份單獨文件，依內容命名：test1_(名稱)、test2_(名稱)…（正式任務用 方案1_(名稱)）
        gates = self.gate_statuses(task, spec, pset)
        for i, p in enumerate(pset.proposals, start=1):
            base = proposal_file_stem(i, p.strategy.name, pset.is_test)
            one = build_canonical(stage, spec, pset, gates, report_v, only=[p.proposal_id])  # type: ignore[arg-type]
            docs[f"{base}.md"] = render_markdown(one).encode("utf-8")
            if self.pdf_renderer is not None:
                docs[f"{base}.pdf"] = self.pdf_renderer.render(one)
        self.repo.save_documents(task.task_id, f"documents/set_v{pset.set_version}/{stage}", docs)
        return docs

    def _publish(self, task: TaskRecord, pset: ProposalSet, docs: dict[str, bytes], stage: str, label: str, report: RunReport) -> list[str]:
        res = self.output.publish(PublishRequest(task_id=task.task_id, set_version=pset.set_version, stage=stage,  # type: ignore[arg-type]
                                                 status_label=label, documents=docs, is_test=task.is_test))
        task.publications.append(PublishRecord(set_version=pset.set_version, stage=stage, status=res.status,
                                               location=res.location, files=res.files))
        if res.status == "not_configured":
            report.say(f"輸出端未配置，文件只保存在設計大師內部：{res.detail}")
        else:
            report.say(f"文件已輸出（{label}）：{res.location}")
        return [f"{res.location}/{f}" for f in res.files] if res.files else []

    # ---- Run 紀錄（docs CORE）----

    def _start_run(self, task: TaskRecord, task_type: str, created_by: str, input_refs: list[str],
                   retry_of: str = "", key: str = "", instructions: list[str] | None = None,
                   based_on_version: int | None = None) -> RunRecord:
        d = self.last_route
        run = RunRecord(run_id=f"RUN-{uuid.uuid4().hex[:10]}", task_type=task_type, created_by=created_by,  # type: ignore[arg-type]
                        input_refs=input_refs, route=d.route, route_reason=d.reason, route_override=task.route_override,
                        retry_of=retry_of, idempotency_key=key, instructions=list(instructions or []),
                        based_on_version=based_on_version)
        task.runs.append(run)
        self._save(task)
        self.progress(f"Run {run.run_id}（{task_type}，{d.route}：{d.reason}）")
        return run

    def _finish_run(self, task: TaskRecord, run: RunRecord, status: str, code: str = "", error: str = "",
                    completed: list[str] | None = None) -> None:
        run.status = status  # type: ignore[assignment]
        run.error_code = code
        run.error = error[:500]
        run.completed = list(completed or [])
        if status != "AWAITING_HUMAN":
            run.finished_at = utcnow()
        self._save(task)

    def run_health(self, task: TaskRecord) -> str:
        """讀取時推算「卡住」：Run 在 RUNNING 但心跳超過容忍時間沒更新（不是新狀態）。"""
        run = task.latest_run()
        if run is None or run.status != "RUNNING":
            return ""
        age = seconds_since_beat(self.repo.heartbeat_path(task.task_id, run.run_id))
        if age is None or age > self.settings.stall_tolerance_seconds:
            return f"卡住（stalled）：Run {run.run_id} 已 {int(age or 0)} 秒沒有心跳，可能程式已中斷；再執行 run 會從已完成的階段接續"
        return f"執行中：Run {run.run_id} 心跳正常（{int(age)} 秒前）"

    def _generate(self, task: TaskRecord, spec: CommonSpec, report: RunReport, fresh: bool = False,
                  created_by: str = "", retry_of: str = "") -> None:
        if not task.gate1_valid(spec.fingerprint()):
            raise GateViolation("第一道審核未通過或已失效，禁止生成三方案")
        instructions = list(task.pending_revisions)
        set_version = (task.current_set_version or 0) + 1
        if task.state != State.GENERATING:
            task.transition(State.GENERATING, f"生成方案組 v{set_version}")
        else:
            report.say(f"從中斷處繼續生成方案組 v{set_version}（已完成的階段由快取載入）")
        self._save(task)
        llm = self._llm(spec.sensitivity, task.route_override)
        run = self._start_run(task, "prototype_proposals", created_by or MODULE_ACTOR,
                              [f"research:{spec.research_version}", f"spec:v{spec.spec_version}"], retry_of)
        gen = ProposalGenerator(llm, self.repo, self.settings.repair_rounds, self.settings.min_diversity, self.progress)
        previous = None if fresh else self._set(task)
        hb = Heartbeat(self.repo.heartbeat_path(task.task_id, run.run_id), self.settings.heartbeat_seconds)
        hb.__enter__()
        try:
            if previous is not None and instructions and previous.spec_fingerprint == spec.fingerprint():
                # 第二道退回且共同規格未變：修正既有方案
                proposals = [gen.revise(task.task_id, spec, p, instructions) for p in previous.proposals if p.proposal_id in "ABC"]
            else:
                proposals = gen.generate_set(task.task_id, spec, set_version, instructions, task.strategy_round)
            pset = ProposalSet(task_id=task.task_id, set_version=set_version, research_version=spec.research_version,
                               spec_version=spec.spec_version, spec_fingerprint=spec.fingerprint(),
                               proposals=proposals, llm_model=llm.model_name, is_test=task.is_test)
            report_v = validate_set(pset.proposals, spec, self.settings.min_diversity)
            if not report_v.passed:
                raise GenerationFailed("三方案驗證未通過", [i.message for i in report_v.errors()])
        except (GenerationFailed, LLMError) as exc:
            hb.__exit__(None, None, None)
            issues = getattr(exc, "issues", [])
            completed = list(getattr(exc, "completed", []))
            task.last_error = f"{exc}" + (f"：{'；'.join(issues[:8])}" if issues else "")
            code = "cloud_model_unavailable" if isinstance(exc, CloudModelUnavailable) else (
                "model_output_invalid" if isinstance(exc, GenerationFailed) else "llm_error")
            self._finish_run(task, run, "PARTIAL" if completed else "ERROR", code, task.last_error, completed)
            task.transition(State.GENERATION_FAILED, task.last_error[:300])
            self._save(task)
            report.say(f"生成失敗（不會改用固定範本）：{task.last_error}")
            if completed:
                report.say(f"只完成方案 {'、'.join(completed)}（PARTIAL）：已完成的方案保留，"
                           "執行 retry-generation 只重跑其餘方案；三案齊全才會送第二道審核")
            if code == "cloud_model_unavailable":
                report.say("雲端模型不可用：不會自動改走地端。確認可改用地端時，執行 retry-generation --onprem")
            if isinstance(exc, BudgetExceeded):
                self._pause(task, report, str(exc))
            return
        hb.__exit__(None, None, None)
        pset.route = self.last_route.route
        task.last_error = ""  # 成功後清掉上次的失敗訊息，避免 status 顯示過期錯誤
        self._finish_run(task, run, "DONE")
        self.repo.save_set(pset)
        task.current_set_version = set_version
        task.pending_revisions = []
        self.repo.save_json(task.task_id, f"proposals/validation_v{set_version}.json", report_v.model_dump(mode="json"))
        docs = self.render_documents(task, spec, pset, report_v, "internal_draft")
        task.transition(State.DRAFTS_READY, f"方案組 v{set_version} 驗證通過（LLM 呼叫 {llm.calls} 次，{llm.tokens_used} tokens）")
        self._save(task)
        report.say(f"方案組 v{set_version} 生成並驗證通過；差異度 {report_v.diversity}")
        locations = self._publish(task, pset, docs, "internal_draft", "內部草案", report)
        self._save(task)
        sus = suspects(report_v)
        if sus:
            report.say(f"有 {len(sus)} 處疑似違反禁止功能（AI 修正後仍命中關鍵詞），已列入第二道審核資料，需人工判定")
        self._submit_gate2(task, spec, pset, locations, report, report_v)

    # ------------------------------------------------------------------
    # 主迴圈
    # ------------------------------------------------------------------

    def run(self, task_id: str | None = None, max_steps: int = 20) -> RunReport:
        report = RunReport(task_id=task_id or "", state="")
        try:
            refs = self.discover(report)
        except PortUnavailable as exc:
            refs = []
            report.say(f"研究輸入端無法使用：{exc}（不會讀取其他來源或捏造資料）")
        if task_id is None:
            ids = sorted({r.task_id for r in refs if r.task_id}) or self.repo.list_tasks()
            if not ids:
                report.state = "NO_TASK"
                report.say("沒有任何任務：請先讓研究大師提供研究包")
                return report
            if len(ids) > 1:
                report.state = "AMBIGUOUS"
                report.say(f"有多個任務 {ids}，請用 --task 指定")
                return report
            task_id = ids[0]
        report.task_id = task_id
        project = next((r.project_id for r in refs if r.task_id == task_id), "")
        task = self.load_or_create(task_id, project)
        if task.state in (State.PAUSED, State.CANCELLED):
            report.say(f"任務狀態 {task.state.value}：{task.pause_reason or '已取消'}" +
                       ("。請排除原因後執行 resume" if task.state == State.PAUSED else ""))
            report.state = task.state.value
            return report

        try:
            for ref in refs:
                if ref.task_id == task_id and ref.research_version not in task.research_versions:
                    try:
                        self.ingest(task, ref, report)
                    except LLMError as exc:
                        task.last_error = f"研究資料抽取失敗：{exc}"
                        self._save(task)
                        report.say(task.last_error)
                        raise
            if task.state == State.CREATED:
                task.transition(State.AWAITING_RESEARCH, "等待研究資料")
                self._save(task)
            for _ in range(max_steps):
                if not self._step(task, report):
                    break
        except PortUnavailable as exc:
            self._pause(task, report, f"{exc}（不會改用其他端點、捏造資料或跳過審核）")
        except BudgetExceeded as exc:
            self._pause(task, report, str(exc))
        except LLMError as exc:
            self._pause(task, report, f"LLM 技術錯誤超過重試上限：{exc}")
        report.state = task.state.value
        return report

    def _step(self, task: TaskRecord, report: RunReport) -> bool:
        """推進一步；回傳 False 表示需要等待外部（研究、審核、使用者）或已結束。"""
        s = task.state
        spec = self._spec(task)
        if s == State.SPEC_DRAFTED:
            if spec is None or spec.critical_missing:
                task.transition(State.AWAITING_RESEARCH, "共同規格缺失或有關鍵缺失")
                self._save(task)
                return False
            self._submit_gate1(task, spec, report)
            return True
        if s == State.GATE1_PENDING:
            return self._poll_gate(task, 1, report)
        if s == State.GATE1_REJECTED:
            task.transition(State.AWAITING_RESEARCH, "第一道審核退回，等待研究大師提供補充或修正後的新研究版本")
            self._save(task)
            return False
        if s in (State.GATE1_APPROVED, State.GENERATING) and spec is not None:
            self._generate(task, spec, report)
            return task.state == State.GATE2_PENDING
        if s == State.GATE2_PENDING:
            changed = self._poll_gate(task, 2, report)
            if changed and task.state == State.AWAITING_HUMAN_SELECTION:
                self._publish_for_selection(task, report)
            return changed
        if s == State.GATE2_REJECTED and spec is not None:
            if any(sup.origin == "gate2" and not sup.fulfilled_by_version for sup in task.supplements):
                task.transition(State.AWAITING_RESEARCH, "第二道審核要求補研究資料，等待新研究版本（之後須先重過第一道審核）")
                self._save(task)
                return False
            self._generate(task, spec, report)
            return task.state == State.GATE2_PENDING
        if s == State.AWAITING_HUMAN_SELECTION:
            report.say("三方案已通過兩道審核，等待使用者選擇（select / mix / revise / redo / reject-all / request-research）")
        elif s == State.SELECTION_CONFIRMED:
            report.say("已選定方案但原型尚未產生（可能上次中斷）：執行 prototype-retry 或 back-to-selection")
        elif s == State.PROTOTYPE_GENERATING:
            report.say("原型產生中斷：執行 prototype-retry 從頭產生這一輪（已登錄的版本不受影響）")
        elif s == State.PROTOTYPE_REVIEW:
            report.say("互動原型等待設計師檢視：prototype-revise（修改）／prototype-confirm（確認登錄）／back-to-selection（換提案）")
        elif s == State.PROTOTYPE_FAILED:
            report.say(f"原型產生失敗：{task.last_error}。可執行 prototype-retry（雲端不可用時加 --onprem）或 back-to-selection")
        elif s == State.PROTOTYPE_REGISTERED:
            report.say("原型已登錄：執行 handoff 送交開發大師（需二次確認）")
        elif s == State.HANDOFF_PENDING:
            self.check_handoff(task.task_id, report)
        elif s == State.AWAITING_RESEARCH:
            report.say("等待研究資料或補件")
        elif s == State.INPUT_INVALID:
            report.say(f"研究包格式錯誤，等待研究大師修正：{task.last_error}")
        elif s == State.GENERATION_FAILED:
            report.say(f"上次生成失敗：{task.last_error}。可執行 retry-generation 重試")
        elif s == State.ALL_REJECTED:
            report.say("使用者已拒絕全部方案，等待新指示（redo 或 request-research）")
        elif s == State.HANDED_OFF:
            report.say("已完成交接")
        return False

    def _publish_for_selection(self, task: TaskRecord, report: RunReport) -> None:
        spec = self._spec(task)
        pset = self._set(task)
        assert spec and pset
        if not (task.gate1_valid(spec.fingerprint()) and task.gate2_valid(pset.set_version, pset.fingerprint())):
            raise GateViolation("兩道審核未同時有效，不得呈交使用者")
        report_v = validate_set(pset.proposals, spec, self.settings.min_diversity)
        docs = self.render_documents(task, spec, pset, report_v, "for_selection")
        self._publish(task, pset, docs, "for_selection", "可供選擇", report)
        self._save(task)

    # ------------------------------------------------------------------
    # 4. 人類決策
    # ------------------------------------------------------------------

    def _require_selectable(self, task: TaskRecord) -> tuple[CommonSpec, ProposalSet]:
        spec, pset = self._spec(task), self._set(task)
        if task.state != State.AWAITING_HUMAN_SELECTION or spec is None or pset is None:
            raise GateViolation(f"目前狀態 {task.state.value} 不能做使用者選擇")
        if not task.gate1_valid(spec.fingerprint()):
            raise GateViolation("第一道審核已失效")
        if not task.gate2_valid(pset.set_version, pset.fingerprint()):
            raise GateViolation("第二道審核未通過或已失效，方案不得供選擇")
        return spec, pset

    def _human(self, who: str, action: str) -> str:
        """人工把關的記錄者必須是人（docs：module:* 不能選定、確認或送出）。"""
        if not (who or "").strip():
            raise GateViolation(f"{action}必須記錄是誰按的")
        if is_module_actor(who):
            raise GateViolation(f"{action}的記錄者必須是人，不得是系統（{who}）")
        return who

    def confirmation_for_selection(self, task_id: str, proposal_id: str) -> cf.ConfirmationSummary:
        task = self._must_task(task_id)
        spec, pset = self._require_selectable(task)
        return cf.for_selection(spec, pset.set_version, pset.get(proposal_id))

    def select(self, task_id: str, proposal_id: str, confirm: bool, decided_by: str, note: str = "",
               confirmation_code: str | None = None) -> RunReport:
        """人工把關點 1：選定方案（二次確認）＝人發起產生互動原型的 Run（docs PROT FR-PROT-03、18）。"""
        report = RunReport(task_id=task_id, state="")
        task = self._must_task(task_id)
        # 冪等：同一方案組、同一方案重送選定，回傳原本的選擇，不重複產生
        pset_now = self._set(task)
        if task.state != State.AWAITING_HUMAN_SELECTION and pset_now is not None:
            sel = task.valid_selection(pset_now.set_version, pset_now.fingerprint())
            if sel is not None and sel.proposal_id == proposal_id:
                report.say(f"方案 {proposal_id} 已選定（{sel.selection_id}，選定者 {sel.decided_by}），不重複處理（reused）")
                report.state = task.state.value
                return report
        spec, pset = self._require_selectable(task)
        proposal = pset.get(proposal_id)
        summary = cf.for_selection(spec, pset.set_version, proposal)
        if not confirm:
            report.say(summary.text())
            report.state = task.state.value
            return report
        self._human(decided_by, "選定方案")
        cf.require(summary, confirmation_code)
        sel = SelectionRecord(selection_id=f"SEL-{uuid.uuid4().hex[:10]}", proposal_id=proposal_id,
                              set_version=pset.set_version, set_fingerprint=pset.fingerprint(),
                              proposal_fingerprint=proposal.fingerprint(), decided_by=decided_by, note=note,
                              is_test=task.is_test)
        task.selections.append(sel)
        task.transition(State.SELECTION_CONFIRMED, f"使用者 {decided_by} 確認選擇方案 {proposal_id}（確認碼 {summary.code}）")
        self._save(task)
        # 先在設計大師內暫存完整選定方案
        self.repo.save_json(task_id, f"selected/{sel.selection_id}.json", {
            "selection": sel.model_dump(mode="json"),
            "confirmation": summary.model_dump(mode="json"),
            "proposal": proposal.model_dump(mode="json"),
            "common_spec": spec.model_dump(mode="json"),
            "gate1": task.latest_gate(1).model_dump(mode="json") if task.latest_gate(1) else None,
            "gate2": task.latest_gate(2).model_dump(mode="json") if task.latest_gate(2) else None,
        })
        report.say(f"已暫存選定方案 {proposal_id}（{sel.selection_id}）；開始產生互動原型")
        self._make_prototype(task, spec, pset, sel, report, created_by=decided_by)
        report.state = task.state.value
        return report

    # ------------------------------------------------------------------
    # 5. 互動原型（docs PROT Run 2：產生 → H1～H5 → 存放 → 設計師檢視、修改、登錄）
    # ------------------------------------------------------------------

    def _current_selection(self, task: TaskRecord) -> tuple[CommonSpec, ProposalSet, SelectionRecord]:
        spec, pset = self._spec(task), self._set(task)
        if spec is None or pset is None:
            raise GateViolation("沒有共同規格或方案組")
        if not (task.gate1_valid(spec.fingerprint()) and task.gate2_valid(pset.set_version, pset.fingerprint())):
            raise GateViolation("兩道審核未同時有效，不能處理原型")
        sel = task.valid_selection(pset.set_version, pset.fingerprint())
        if sel is None:
            raise GateViolation("沒有有效的使用者選擇")
        return spec, pset, sel

    def current_prototype(self, task: TaskRecord) -> PrototypeVersion | None:
        if not task.current_prototype_id or task.current_prototype_version is None:
            return None
        return self.repo.load_prototype(task.task_id, task.current_prototype_id, task.current_prototype_version)

    def _make_prototype(self, task: TaskRecord, spec: CommonSpec, pset: ProposalSet, sel: SelectionRecord,
                        report: RunReport, created_by: str, instructions: list[str] | None = None,
                        base: PrototypeVersion | None = None, retry_of: str = "") -> None:
        instructions = list(instructions or [])
        proposal = pset.get(sel.proposal_id)
        prototype_id = f"PROTO-{sel.selection_id.removeprefix('SEL-')}"
        rnd = (base.round + 1) if base else 1
        generator = self.settings.prototype_generator
        key = content_hash([sel.selection_id, base.version if base else 0, instructions, generator, task.route_override])[:16]
        # 冪等：同一請求重送不重複呼叫模型（docs 節點層冪等鍵）
        for old in self.repo.list_prototypes(task.task_id, prototype_id):
            if old.idempotency_key == key and not old.confirmed_at:
                task.current_prototype_id, task.current_prototype_version = prototype_id, old.version
                if task.state != State.PROTOTYPE_REVIEW:
                    self._move_proto(task, State.PROTOTYPE_REVIEW, f"沿用相同請求的原型 v{old.version}")
                self._save(task)
                report.say(f"相同請求已產生過原型 v{old.version}，直接沿用（不重複呼叫模型）")
                return
        if task.state != State.PROTOTYPE_GENERATING:
            task.transition(State.PROTOTYPE_GENERATING, f"產生互動原型（第 {rnd} 輪）")
        self._save(task)
        ux = pt.ux_from_snapshot(base.ux_snapshot) if base and base.ux_snapshot else proposal.ux.model_copy(deep=True)
        need_llm = generator == "llm" or bool(instructions)
        llm = self._llm(spec.sensitivity, task.route_override) if need_llm else None
        if not need_llm:
            self.last_route = RouteDecision("program", "程式依選定方案的畫面設計排版，不呼叫模型")
        run = self._start_run(task, "generate_prototype", created_by,
                              [f"selection:{sel.selection_id}", f"proposal:{sel.proposal_id}@{sel.proposal_fingerprint}",
                               f"spec:v{spec.spec_version}"] + ([f"prototype:{prototype_id}@v{base.version}"] if base else []),
                              retry_of, key, instructions, base.version if base else None)
        hb = Heartbeat(self.repo.heartbeat_path(task.task_id, run.run_id), self.settings.heartbeat_seconds)
        try:
            with hb:
                html, ux, hotspots, checks, coverage = self._produce_html(
                    task, spec, proposal, ux, instructions, base, llm, generator)
        except (GenerationFailed, LLMError) as exc:
            code = "cloud_model_unavailable" if isinstance(exc, CloudModelUnavailable) else "model_output_invalid"
            issues = getattr(exc, "issues", [])
            task.last_error = f"{exc}" + (f"：{'；'.join(issues[:8])}" if issues else "")
            self._finish_run(task, run, "ERROR", code, task.last_error)
            task.transition(State.PROTOTYPE_FAILED, f"原型產生失敗（{code}）")
            self._save(task)
            report.say(f"原型產生失敗（{code}），提案選擇已保留：{task.last_error}")
            report.say("可執行 prototype-retry 重試" + ("，或 prototype-retry --onprem 改用地端重試（不會自動改走）"
                                                   if code == "cloud_model_unavailable" else "") + "，或 back-to-selection 換提案")
            return
        version = len(self.repo.list_prototypes(task.task_id, prototype_id)) + 1
        proto = PrototypeVersion(
            prototype_id=prototype_id, version=version, selection_id=sel.selection_id, proposal_id=sel.proposal_id,
            proposal_fingerprint=sel.proposal_fingerprint, based_on_version=base.version if base else None, round=rnd,
            generator=generator if generator == "llm" else ("template+llm" if instructions else "template"),
            instruction="；".join(instructions), idempotency_key=key, bundle_sha256=pt.bundle_hash(html),
            screens=[s.id for s in ux.screens], hotspots=hotspots, coverage=coverage, checks=checks,
            ux_snapshot=ux.model_dump(mode="json"), sensitivity=spec.sensitivity, route=self.last_route.route,
            is_test=task.is_test)
        self._store_prototype(task, pset, proto, html, ux, report)
        task.last_error = ""
        self._finish_run(task, run, "AWAITING_HUMAN")
        self._move_proto(task, State.PROTOTYPE_REVIEW, f"原型 v{version} 已產生，等待設計師檢視")
        self._save(task)
        missing = len(proto.coverage_missing)
        report.say(f"互動原型 {prototype_id} v{version} 已產生（{pt.summarize_checks(checks)}；"
                   f"覆蓋：{sum(c.status == '點得動' for c in coverage)} 點得動／{sum(c.status == '只有畫面' for c in coverage)} 只有畫面／{missing} 沒有對應畫面）")
        report.say("請檢視原型：可 prototype-revise 要求修改（可循環）、或 prototype-confirm 確認登錄")

    def _move_proto(self, task: TaskRecord, target: State, reason: str) -> None:
        if task.state == target and target != State.PROTOTYPE_REVIEW:
            return
        task.transition(target, reason)

    def _produce_html(self, task, spec, proposal: Proposal, ux: UXStage, instructions, base, llm, generator):
        from design_master.core.models import CoreStage  # noqa: F401  (型別說明)
        from design_master.core.validation import check_ux
        from design_master.prompts import render, system_prompt

        rounds = max(0, self.settings.prototype_max_rounds) + 1
        if instructions and generator != "llm":
            # 程式排版模式的修改：請模型改「原型的畫面設計快照」，選定方案本身不變（不影響第二道審核）
            feedback: list[str] = []
            for attempt in range(1, rounds + 1):
                prompt = render("prototype_revise_ux", pid=proposal.proposal_id, pname=proposal.strategy.name,
                                features=proposal.core.features, instructions=instructions, feedback=feedback,
                                ux_json=json.dumps(ux.model_dump(mode="json"), ensure_ascii=False))
                cand = llm.generate(system_prompt(), prompt, UXStage, f"{proposal.proposal_id}:prototype-ux")
                pt.normalize_palette(cand)
                errs = [i.message for i in check_ux(proposal.proposal_id, cand, proposal.core, strict_palette=True)
                        if i.severity == "error"]
                if not errs:
                    ux = cand
                    break
                feedback = errs
                self.progress(f"原型修改第 {attempt} 次有 {len(errs)} 個問題，要求修正")
            else:
                raise GenerationFailed(f"原型修改在 {rounds - 1} 次修正後仍不合格", feedback)
        if generator == "llm":
            return self._llm_html(spec, proposal, ux, instructions, base, llm, rounds, task)
        hotspots = pt.flow_hotspots(ux)
        html = pt.render_template_html(spec, proposal, ux, hotspots, task.is_test)
        coverage = pt.compute_coverage(spec, proposal.model_copy(update={"ux": ux}), hotspots)
        checks = pt.check_html(html, [s.id for s in ux.screens], hotspots, coverage)
        bad = pt.blocking(checks)
        if bad:
            raise GenerationFailed("原型未通過靜態檢查（model_output_invalid），不進沙箱", bad)
        return html, ux, hotspots, checks, coverage

    def _llm_html(self, spec, proposal: Proposal, ux: UXStage, instructions, base, llm, rounds, task):
        from pydantic import BaseModel, Field as F

        from design_master.core.models import Hotspot
        from design_master.prompts import render, system_prompt

        class HtmlOut(BaseModel):
            html: str
            hotspots: list[Hotspot] = F(default_factory=list)

        prev_html = self.repo.read_prototype_html(task.task_id, base.prototype_id, base.version) if base else ""
        feedback: list[str] = []
        for attempt in range(1, rounds + 1):
            prompt = render("prototype_html", pid=proposal.proposal_id, pname=proposal.strategy.name,
                            schema_hint=pt.html_json_schema_hint(), screens=ux.screens,
                            ux_json=json.dumps(ux.model_dump(mode="json"), ensure_ascii=False),
                            instructions=instructions, previous_html=prev_html[:30000], feedback=feedback)
            out = llm.generate(system_prompt(), prompt, HtmlOut, f"{proposal.proposal_id}:prototype-html")
            coverage = pt.compute_coverage(spec, proposal.model_copy(update={"ux": ux}), out.hotspots)
            checks = pt.check_html(out.html, [s.id for s in ux.screens], out.hotspots, coverage)
            bad = pt.blocking(checks)
            if not bad:
                return out.html, ux, out.hotspots, checks, coverage
            feedback = bad
            self._save_failed_html(task, proposal.proposal_id, attempt, out.html, bad)
            self.progress(f"原型 HTML 第 {attempt} 次未通過 H1～H4（{len(bad)} 項），要求重產")
        raise GenerationFailed(f"原型 HTML 在 {rounds - 1} 次重產後仍未通過 H1～H4（model_output_invalid），不進沙箱", feedback)

    def _save_failed_html(self, task, pid, attempt, html, issues) -> None:
        # 未通過檢查的 HTML 只存在 generation_cache/failed，不寫入可服務位置
        self.repo.save_failed_stage(task.task_id, f"prototype-{pid}-html", attempt, {"issues": issues, "html": html[:200000]})

    def _store_prototype(self, task: TaskRecord, pset: ProposalSet, proto: PrototypeVersion, html: str, ux: UXStage,
                         report: RunReport) -> None:
        names = {s.id: s.name for s in ux.screens}
        preview = pt.render_preview(proto, html, names)
        base = self.repo.save_prototype(task.task_id, proto, {"prototype.html": html.encode("utf-8"),
                                                              "preview.html": preview.encode("utf-8")})
        proto.bundle_path = str(base / "prototype.html")
        self.repo.save_prototype(task.task_id, proto, {})
        task.current_prototype_id, task.current_prototype_version = proto.prototype_id, proto.version
        tag = f"{proto.prototype_id}_v{proto.version}"
        res = self.output.publish(PublishRequest(
            task_id=task.task_id, set_version=pset.set_version, stage="prototype",
            status_label=("已登錄原型" if proto.confirmed_at else "互動原型（AI 產生，待設計師確認）"),
            documents={f"{tag}.html": html.encode("utf-8"), f"{tag}_preview.html": preview.encode("utf-8"),
                       f"{tag}.json": proto.model_dump_json(indent=2, exclude={"ux_snapshot"}).encode("utf-8")},
            is_test=task.is_test))
        task.publications.append(PublishRecord(set_version=pset.set_version, stage="prototype", status=res.status,
                                               location=res.location, files=res.files))
        if res.status != "not_configured":
            report.say(f"原型已輸出：{res.location}（用瀏覽器開 {tag}_preview.html 檢視）")

    def prototype_revise(self, task_id: str, instructions: list[str], decided_by: str, html_file: str | None = None) -> RunReport:
        """人工把關點 2：設計師要求修改（可循環），每次修改寫新版本、舊版保留（docs FR-PROT-12）。"""
        report = RunReport(task_id=task_id, state="")
        task = self._must_task(task_id)
        if task.state not in (State.PROTOTYPE_REVIEW, State.PROTOTYPE_REGISTERED):
            raise GateViolation(f"目前狀態 {task.state.value} 不能修改原型")
        self._human(decided_by, "修改原型")
        spec, pset, sel = self._current_selection(task)
        base = self.current_prototype(task)
        if base is None:
            raise GateViolation("目前沒有原型版本")
        if html_file:
            self._designer_edit(task, spec, pset, base, html_file, decided_by, instructions, report)
        else:
            if task.state == State.PROTOTYPE_REGISTERED:
                task.transition(State.PROTOTYPE_GENERATING, f"設計師 {decided_by} 對已登錄的原型再修改")
            self._make_prototype(task, spec, pset, sel, report, created_by=decided_by, instructions=instructions, base=base)
        report.state = task.state.value
        return report

    def _designer_edit(self, task, spec, pset, base: PrototypeVersion, html_file: str, who: str, notes: list[str], report) -> None:
        from pathlib import Path

        from design_master.core.models import Hotspot

        html = Path(html_file).read_text(encoding="utf-8")
        scan = pt.scan_html(html)
        screens = scan.screens
        hotspots = [Hotspot(hotspot_id=h, screen_id=scan.hotspot_screen.get(h, ""), label=scan.hotspot_label.get(h, h), goes_to=t)
                    for h, t in scan.hotspots.items()]
        ux = pt.ux_from_snapshot(base.ux_snapshot)
        proposal = pset.get(base.proposal_id)
        coverage = pt.compute_coverage(spec, proposal.model_copy(update={"ux": ux}), hotspots, screens)
        checks = pt.check_html(html, screens, hotspots, coverage)
        bad = pt.blocking(checks)
        if bad:
            raise GateViolation("手動修改的 HTML 未通過 H1～H4，不寫入：" + "；".join(bad[:8]))
        version = len(self.repo.list_prototypes(task.task_id, base.prototype_id)) + 1
        proto = base.model_copy(update=dict(
            version=version, based_on_version=base.version, round=base.round + 1, origin="designer_edit",
            generator="designer", instruction="；".join(notes) or "設計師手動修改", idempotency_key="",
            bundle_sha256=pt.bundle_hash(html), screens=screens, hotspots=hotspots, coverage=coverage, checks=checks,
            created_by=who, created_at=utcnow(), confirmed_by="", confirmed_at=""))
        self._store_prototype(task, pset, proto, html, ux, report)
        self._move_proto(task, State.PROTOTYPE_REVIEW, f"設計師 {who} 手動修改原型 v{version}")
        self._save(task)
        report.say(f"已寫入設計師手動修改的原型 v{version}（仍保留 AI 來源標示，確認登錄前不算定稿）")

    def prototype_retry(self, task_id: str, decided_by: str, onprem: bool = False) -> RunReport:
        report = RunReport(task_id=task_id, state="")
        task = self._must_task(task_id)
        if task.state != State.PROTOTYPE_FAILED:
            raise IllegalTransition(f"目前狀態 {task.state.value} 不需要重試原型")
        self._human(decided_by, "重試原型")
        last = task.latest_run("generate_prototype")
        if onprem:
            if last is None or last.error_code != "cloud_model_unavailable":
                raise IllegalTransition("只有雲端模型不可用（cloud_model_unavailable）時才能改用地端重試（invalid_state）")
            task.route_override = "onprem"
        spec, pset, sel = self._current_selection(task)
        base = self.current_prototype(task) if last and last.based_on_version else None
        self._make_prototype(task, spec, pset, sel, report, created_by=decided_by,
                             instructions=list(last.instructions) if last else [], base=base,
                             retry_of=last.run_id if last else "")
        report.state = task.state.value
        return report

    def confirmation_for_prototype(self, task_id: str, action: str = "register") -> cf.ConfirmationSummary:
        task = self._must_task(task_id)
        spec, _pset, _sel = self._current_selection(task)
        proto = self.current_prototype(task)
        if proto is None:
            raise GateViolation("目前沒有原型版本")
        return cf.for_prototype(action, spec, proto)

    def prototype_confirm(self, task_id: str, confirm: bool, decided_by: str, confirmation_code: str | None = None) -> RunReport:
        """確認登錄（二次確認）＝由人寫入帶 confirmed_by／confirmed_at 的新版本（docs FR-PROT-13）。"""
        report = RunReport(task_id=task_id, state="")
        task = self._must_task(task_id)
        proto = self.current_prototype(task)
        if task.state == State.PROTOTYPE_REGISTERED and proto is not None and proto.confirmed_at:
            report.say(f"原型 v{proto.version} 已由 {proto.confirmed_by} 登錄，不重複登錄")
            report.state = task.state.value
            return report
        if task.state != State.PROTOTYPE_REVIEW or proto is None:
            raise GateViolation(f"目前狀態 {task.state.value} 不能登錄原型")
        spec, pset, _sel = self._current_selection(task)
        summary = cf.for_prototype("register", spec, proto)
        if not confirm:
            report.say(summary.text())
            report.state = task.state.value
            return report
        self._human(decided_by, "登錄原型")
        cf.require(summary, confirmation_code)
        html = self.repo.read_prototype_html(task.task_id, proto.prototype_id, proto.version)
        version = len(self.repo.list_prototypes(task.task_id, proto.prototype_id)) + 1
        reg = proto.model_copy(update=dict(version=version, based_on_version=proto.version, idempotency_key="",
                                           created_by=decided_by, created_at=utcnow(),
                                           confirmed_by=decided_by, confirmed_at=utcnow()))
        self._store_prototype(task, pset, reg, html, pt.ux_from_snapshot(proto.ux_snapshot), report)
        run = task.latest_run("generate_prototype")
        if run is not None and run.status == "AWAITING_HUMAN":
            self._finish_run(task, run, "DONE")
        task.transition(State.PROTOTYPE_REGISTERED, f"設計師 {decided_by} 確認登錄原型 v{version}（確認碼 {summary.code}）")
        self._save(task)
        report.say(f"已登錄為原型版本 v{version}（{decided_by}）。接著可執行 handoff 送交開發大師")
        report.state = task.state.value
        return report

    def back_to_selection(self, task_id: str, decided_by: str) -> RunReport:
        """設計師要換提案（docs §2.4 (d)）：回到選擇；已選定的提案與原型版本都保留。"""
        report = RunReport(task_id=task_id, state="")
        task = self._must_task(task_id)
        if task.state not in (State.SELECTION_CONFIRMED, State.PROTOTYPE_REVIEW, State.PROTOTYPE_FAILED, State.PROTOTYPE_REGISTERED):
            raise IllegalTransition(f"目前狀態 {task.state.value} 不能回到選擇")
        self._human(decided_by, "換提案")
        for s in task.selections:
            if s.set_version == task.current_set_version:
                s.withdrawn = True
        task.current_prototype_id, task.current_prototype_version = "", None
        task.transition(State.AWAITING_HUMAN_SELECTION, f"使用者 {decided_by} 要換提案")
        self._save(task)
        report.say("已回到方案選擇；先前的選擇與原型版本保留在紀錄中")
        report.state = task.state.value
        return report

    # ------------------------------------------------------------------
    # 6. 送交開發大師（人工把關點 3，二次確認）
    # ------------------------------------------------------------------

    def handoff(self, task_id: str, confirm: bool, decided_by: str, confirmation_code: str | None = None) -> RunReport:
        report = RunReport(task_id=task_id, state="")
        task = self._must_task(task_id)
        if task.state in (State.HANDOFF_PENDING, State.HANDED_OFF):
            report.say("已送交過，不重複交接")
            report.state = task.state.value
            return report
        if task.state != State.PROTOTYPE_REGISTERED:
            raise GateViolation(f"目前狀態 {task.state.value} 不能送交：需先確認登錄原型（prototype-confirm）")
        spec, pset, sel = self._current_selection(task)
        proto = self.current_prototype(task)
        if proto is None or not proto.confirmed_at:
            raise GateViolation("原型尚未登錄（prototype_not_confirmed），不能送交")
        summary = cf.for_prototype("handoff", spec, proto)
        if not confirm:
            report.say(summary.text())
            report.state = task.state.value
            return report
        self._human(decided_by, "送交開發大師")
        cf.require(summary, confirmation_code)
        self._handoff(task, spec, pset, sel, report, proto=proto, decided_by=decided_by)
        report.state = task.state.value
        return report

    def _handoff(self, task: TaskRecord, spec: CommonSpec, pset: ProposalSet, sel: SelectionRecord, report: RunReport,
                 proto: PrototypeVersion | None = None, decided_by: str = "") -> None:
        """產生只含選定方案的 Approved_Design.md（附已登錄原型）並經輸出 Port 交接；同一選擇不重複交接。"""
        if any(h.selection_id == sel.selection_id and h.status != "not_configured" for h in task.handoffs):
            report.say("此選擇已交接過，不重複交接")
            return
        task.handoffs = [h for h in task.handoffs if h.selection_id != sel.selection_id]
        report_v = validate_set([pset.get(sel.proposal_id)], spec, self.settings.min_diversity, original_ids=())
        selection_info = {
            "選擇 ID": sel.selection_id, "選定方案": sel.proposal_id, "方案指紋": sel.proposal_fingerprint,
            "決定者": sel.decided_by, "確認時間": sel.confirmed_at, "備註": sel.note or "—",
        }
        if proto is not None:
            selection_info.update({
                "已登錄原型": f"{proto.prototype_id} v{proto.version}", "原型 sha256": proto.bundle_sha256,
                "原型登錄者": proto.confirmed_by, "原型登錄時間": proto.confirmed_at,
                "原型靜態檢查": pt.summarize_checks(proto.checks), "送交者": decided_by or "—",
            })
        canonical = build_canonical("approved", spec, pset, self.gate_statuses(task, spec, pset), report_v,
                                    selection=selection_info, only=[sel.proposal_id])
        canonical.document_title = "核定設計（Approved Design）"
        if proto is not None:
            canonical.prototype = proto.model_dump(mode="json", exclude={"ux_snapshot"})
        docs = {APPROVED_MD: render_markdown(canonical, title="核定設計（Approved Design）").encode("utf-8")}
        if self.pdf_renderer is not None:
            # 與 MD 同源的 PDF，方便人工檢驗；不論開發大師是否已接收都會產生
            docs[APPROVED_PDF] = self.pdf_renderer.render(canonical, title="核定設計（Approved Design）")
        if proto is not None:
            html = self.repo.read_prototype_html(task.task_id, proto.prototype_id, proto.version)
            docs["prototype.html"] = html.encode("utf-8")
            docs["prototype_preview.html"] = pt.render_preview(
                proto, html, {s.id: s.name for s in pt.ux_from_snapshot(proto.ux_snapshot).screens}).encode("utf-8")
        self.repo.save_documents(task.task_id, f"selected/{sel.selection_id}", docs)
        pkg = HandoffPackage(task_id=task.task_id, project_id=task.project_id, selection_id=sel.selection_id,
                             proposal_id=sel.proposal_id, set_version=pset.set_version,
                             proposal_fingerprint=sel.proposal_fingerprint, documents=docs, is_test=task.is_test,
                             prototype_id=proto.prototype_id if proto else "",
                             prototype_version=proto.version if proto else None,
                             prototype_sha256=proto.bundle_sha256 if proto else "", decided_by=decided_by)
        try:
            res = self.output.handoff(pkg)
            status, location, receipt = res.status, res.location, res.receipt_id
        except PortUnavailable as exc:
            status, location, receipt = "not_configured", "", ""
            report.say(f"交接端未就緒：{exc}")
        task.handoffs.append(HandoffRecord(handoff_id=pkg.handoff_id, selection_id=sel.selection_id, status=status,
                                           location=location, receipt_id=receipt))
        if task.state in (State.SELECTION_CONFIRMED, State.PROTOTYPE_REGISTERED):
            task.transition(State.HANDOFF_PENDING, f"{decided_by or '使用者'} 送出交接（{status}）")
        if status == "accepted":
            task.transition(State.HANDED_OFF, f"開發大師確認接收（{receipt}）")
            report.say(f"開發大師已確認接收（{receipt}）")
        elif status == "not_configured":
            report.say(f"選定方案與 {'、'.join(docs)} 已暫存在設計大師內部；交接端未配置，狀態：待交接")
        else:
            report.say(f"已產生 {'、'.join(docs)}（{location}）。開發大師尚未確認接收，狀態：待交接")
        self._save(task)

    def check_handoff(self, task_id: str, report: RunReport | None = None) -> RunReport:
        report = report or RunReport(task_id=task_id, state="")
        task = self._must_task(task_id)
        if not task.handoffs or task.state not in (State.HANDOFF_PENDING, State.HANDED_OFF):
            report.say("沒有待確認的交接")
            report.state = task.state.value
            return report
        h = task.handoffs[-1]
        if h.status == "not_configured":
            spec, pset = self._spec(task), self._set(task)
            sel = next(s for s in task.selections if s.selection_id == h.selection_id)
            if spec and pset:
                self._handoff(task, spec, pset, sel, report, proto=self.current_prototype(task))  # 交接端就緒後重送同一選擇
        elif h.status != "accepted":
            try:
                res = self.output.check_receipt(h.handoff_id)
            except PortUnavailable as exc:
                report.say(f"交接端未就緒：{exc}")
                report.state = task.state.value
                return report
            h.status = res.status
            h.receipt_id = res.receipt_id
            h.updated_at = res.model_dump().get("updated_at", h.updated_at)
            if res.status == "accepted" and task.state == State.HANDOFF_PENDING:
                task.transition(State.HANDED_OFF, f"開發大師確認接收（{res.receipt_id}）")
                report.say(f"開發大師已確認接收（{res.receipt_id}）")
            else:
                report.say(f"交接 {h.handoff_id} 狀態：{res.status}。{res.detail}")
        self._save(task)
        report.state = task.state.value
        return report

    def _must_task(self, task_id: str) -> TaskRecord:
        task = self.repo.load_task(task_id)
        if task is None:
            raise IllegalTransition(f"找不到任務 {task_id}")
        return task

    def revise(self, task_id: str, proposal_id: str, instructions: list[str], decided_by: str) -> RunReport:
        """使用者要求修改某方案 → 新方案組版本 → 必須重送第二道審核。"""
        report = RunReport(task_id=task_id, state="")
        task = self._must_task(task_id)
        spec, pset = self._require_selectable(task)
        return self._new_set_from_human(task, spec, pset, report, lambda gen: [
            gen.revise(task_id, spec, p, instructions) if p.proposal_id == proposal_id else p for p in pset.proposals
        ], f"使用者 {decided_by} 要求修改方案 {proposal_id}")

    def mix(self, task_id: str, base_id: str, other_ids: list[str], instructions: list[str], decided_by: str) -> RunReport:
        report = RunReport(task_id=task_id, state="")
        task = self._must_task(task_id)
        spec, pset = self._require_selectable(task)
        existing = [p.proposal_id for p in pset.proposals if p.proposal_id.startswith("M")]
        new_id = f"M{len(existing) + 1}"
        base = pset.get(base_id)
        refs = [pset.get(i) for i in other_ids]
        return self._new_set_from_human(task, spec, pset, report, lambda gen: pset.proposals + [
            gen.revise(task_id, spec, base, instructions + [f"以方案 {base_id} 為主，依指示混合方案 {'、'.join(other_ids)} 的內容"],
                       new_pid=new_id, references=refs, cache_tag="mix")
        ], f"使用者 {decided_by} 要求混合方案（{base_id} + {'、'.join(other_ids)}）")

    def redo(self, task_id: str, instructions: list[str], decided_by: str) -> RunReport:
        """使用者要求重做：重新制定三個方向（共同規格未變，第一道審核仍有效），之後須重送第二道審核。"""
        report = RunReport(task_id=task_id, state="")
        task = self._must_task(task_id)
        if task.state == State.ALL_REJECTED:
            spec = self._spec(task)
            if spec is None or not task.gate1_valid(spec.fingerprint()):
                raise GateViolation("第一道審核已失效，不能重做")
        else:
            spec, _ = self._require_selectable(task)
        task.pending_revisions = instructions + ["使用者要求重新設計，請提出與前一版不同的三個方向"]
        task.transition(State.GENERATING, f"使用者 {decided_by} 要求重做")
        self._save(task)
        try:
            self._generate(task, spec, report, fresh=True, created_by=decided_by)
        except (PortUnavailable, BudgetExceeded) as exc:
            self._pause(task, report, str(exc))
        report.state = task.state.value
        return report

    def _new_set_from_human(self, task, spec, pset, report, build, reason) -> RunReport:
        task.transition(State.GENERATING, reason)
        self._save(task)
        llm = self._llm(spec.sensitivity, task.route_override)
        run = self._start_run(task, "prototype_proposals", reason.split(" ")[1] if reason.startswith("使用者 ") else MODULE_ACTOR,
                              [f"set:v{pset.set_version}", f"spec:v{spec.spec_version}"])
        gen = ProposalGenerator(llm, self.repo, self.settings.repair_rounds, self.settings.min_diversity, self.progress)
        try:
            proposals = build(gen)
            new = ProposalSet(task_id=task.task_id, set_version=pset.set_version + 1, research_version=spec.research_version,
                              spec_version=spec.spec_version, spec_fingerprint=spec.fingerprint(), proposals=proposals,
                              llm_model=llm.model_name or pset.llm_model, is_test=task.is_test)
            report_v = validate_set(new.proposals, spec, self.settings.min_diversity)
            if not report_v.passed:
                raise GenerationFailed("修改後的方案驗證未通過", [i.message for i in report_v.errors()])
        except (GenerationFailed, LLMError) as exc:
            task.last_error = str(exc) + ("：" + "；".join(getattr(exc, "issues", [])[:8]) if getattr(exc, "issues", None) else "")
            self._finish_run(task, run, "ERROR", "cloud_model_unavailable" if isinstance(exc, CloudModelUnavailable)
                             else "model_output_invalid", task.last_error)
            task.transition(State.GENERATION_FAILED, task.last_error[:300])
            self._save(task)
            report.say(f"修改失敗：{task.last_error}")
            report.state = task.state.value
            return report
        new.route = self.last_route.route
        self._finish_run(task, run, "DONE")
        self.repo.save_set(new)
        task.current_set_version = new.set_version
        docs = self.render_documents(task, spec, new, report_v, "internal_draft")
        task.transition(State.DRAFTS_READY, f"方案組 v{new.set_version}（{reason}）驗證通過")
        self._save(task)
        locations = self._publish(task, new, docs, "internal_draft", "內部草案", report)
        self._submit_gate2(task, spec, new, locations, report, report_v)
        report.say("方案有實質變動，舊的第二道審核與選擇已失效，需重新審核")
        report.state = task.state.value
        return report

    def reject_all(self, task_id: str, reason: str, decided_by: str) -> RunReport:
        report = RunReport(task_id=task_id, state="")
        task = self._must_task(task_id)
        self._require_selectable(task)
        task.transition(State.ALL_REJECTED, f"使用者 {decided_by} 拒絕全部方案：{reason}")
        self._save(task)
        report.say("已記錄拒絕全部方案，等待新指示（redo 或 request-research）")
        report.state = task.state.value
        return report

    def request_research(self, task_id: str, items: list[str], decided_by: str) -> RunReport:
        report = RunReport(task_id=task_id, state="")
        task = self._must_task(task_id)
        self._request_supplement(task, "human", f"使用者 {decided_by} 要求補研究", items, report)
        if State.AWAITING_RESEARCH in _allowed(task.state):
            task.transition(State.AWAITING_RESEARCH, "等待補充研究資料")
        self._save(task)
        report.state = task.state.value
        return report

    def retry_generation(self, task_id: str, fresh_strategies: bool = False, onprem: bool = False,
                         decided_by: str = "") -> RunReport:
        """生成失敗後重試。預設沿用快取（已通過的階段與三個方向不重跑）；
        fresh_strategies=True 時重新制定三個方向並依新方向重建三個方案（方向本身導致失敗時使用）。"""
        report = RunReport(task_id=task_id, state="")
        task = self._must_task(task_id)
        if task.state != State.GENERATION_FAILED:
            raise IllegalTransition(f"目前狀態 {task.state.value} 不需要重試生成")
        spec = self._spec(task)
        if spec is None:
            raise IllegalTransition("沒有共同規格")
        last = task.latest_run("prototype_proposals")
        if onprem:
            # docs retry-onprem：只有雲端模型不可用的失敗才能改用地端；由人按，不自動改走
            if last is None or last.error_code != "cloud_model_unavailable":
                raise IllegalTransition("只有雲端模型不可用（cloud_model_unavailable）時才能改用地端重試（invalid_state）")
            task.route_override = "onprem"
            self._save(task)
            report.say("改用地端模型重試（route_override=onprem）；之後本任務的模型工作都走地端")
        if fresh_strategies:
            task.strategy_round += 1
            self._save(task)
            report.say(f"重新制定三個設計方向（第 {task.strategy_round + 1} 次），三個方案依新方向重建")
        try:
            self._generate(task, spec, report, created_by=decided_by, retry_of=last.run_id if last else "")
        except (PortUnavailable, BudgetExceeded) as exc:
            self._pause(task, report, str(exc))
        report.state = task.state.value
        return report

    def resume(self, task_id: str) -> RunReport:
        task = self._must_task(task_id)
        task.resume("使用者恢復任務")
        self._save(task)
        return self.run(task_id)

    def cancel(self, task_id: str, reason: str) -> RunReport:
        task = self._must_task(task_id)
        task.transition(State.CANCELLED, reason)
        self._save(task)
        return RunReport(task_id=task_id, state=task.state.value, messages=[f"任務已取消：{reason}"])


def gate2_summary(spec: CommonSpec, pset: ProposalSet, report_v: ValidationReport | None, locations: list[str]) -> str:
    """第二道審核的審閱資料：程式驗證結果（疑似違反置頂）＋文件位置（修法三）。"""
    L = [
        "# 第二道管理審核：三方案草案",
        f"- 任務：{spec.task_id}｜研究版本：{spec.research_version}｜共同規格 v{spec.spec_version}｜方案組 v{pset.set_version}",
        "",
    ]
    if report_v is not None:
        sus = suspects(report_v)
        L += ["## ⚠ 疑似違反禁止功能（需人工判定）", ""]
        if sus:
            L += ["AI 修正後仍命中禁止功能關鍵詞。可能是真的違規，也可能只是用詞相近；請逐項判定。"
                  "確定違規請以 --critical 列為重大缺失（無論分數皆不通過）或以 --revise 要求修改。", ""]
            L += [f"- 方案 {i.proposal_id}：{i.message}" for i in sus]
        else:
            L += ["- 無"]
        others = [i for i in report_v.issues if i.code != "FORBIDDEN_SUSPECT"]
        L += ["", f"## 程式驗證提醒（{len(others)} 項，不阻擋）", ""]
        L += [f"- [{i.severity}] 方案 {i.proposal_id or '—'}｜{i.code}｜{i.message}" for i in others] or ["- 無"]
        if report_v.diversity:
            L += ["", "## 三方案差異度（0＝相同，1＝完全不同）", "",
                  "、".join(f"{k}：{v}" for k, v in report_v.diversity.items())]
    L += ["", "## 審閱文件", ""] + [f"- {loc}" for loc in locations]
    return "\n".join(L)


def _allowed(state: State) -> set[State]:
    from design_master.core.state import TRANSITIONS

    return TRANSITIONS.get(state, set())
