"""DLVR 用例：從採用決策產生三份草稿、PM 編輯（新版本）、匯出決策報告 Markdown（DLVR-1）。

- 只有「採用」決策能產生交付物（其他決策的決策報告屬 DLVR-3）。
- 產生走 CORE 的 run（任務層冪等：同一個決策、同樣的輸入重複送出只有一份）；執行在 Worker（jobs.py）。
- PM 編輯寫成新版本，`origin` 不變（仍是 AI 草擬），`review_status` 不變；原產出版本仍可查。
- 斷言 L1～L10 每次查詢時重算；沒通過的降級顯示，不刪除；引用已撤回證據的草稿不可匯出。
- 匯出走 CORE 的匯出閘與匯出紀錄；同一個版本重複匯出沿用既有紀錄，不新增。
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from insightdock.core.access import AccessService
from insightdock.core.contracts import (
    Comparison,
    Decision,
    DecisionType,
    Deliverable,
    DocType,
    Envelope,
    ExportFormat,
    ExportOutcome,
    ExportRecord,
    Issue,
    RedesignProposal,
    Ref,
    RequirementItem,
    Round,
    Run,
    TaskType,
)
from insightdock.core.decisions import DecisionService
from insightdock.core.errors import (
    ExportBlocked,
    InvalidState,
    NotFound,
    PermissionDenied,
    ValidationFailed,
)
from insightdock.core.exports import ExportService
from insightdock.core.runs import RunService
from insightdock.core.versioning import ObjectService

from . import checks, render
from .context import DraftInputs, load


@dataclass(frozen=True)
class ItemCheck:
    item_id: str
    failures: list[str]
    traceable: bool  # AI-DLVR-01：問題、版本、證據、核可決策四項皆可解析


@dataclass(frozen=True)
class DraftView:
    deliverable: Deliverable
    failures: list[str]  # 這份的斷言失敗（L3、L4、L5、L10）；空＝通過
    item_checks: list[ItemCheck]
    blocked_by: list[str]  # 內文引用中已撤回的證據：待複核，不可匯出

    @property
    def edited(self) -> bool:
        return not self.deliverable.created_by.startswith("module:")

    @property
    def degraded(self) -> bool:
        return bool(self.failures) or any(c.failures for c in self.item_checks)

    @property
    def label(self) -> str:
        return checks.label_for(self.failures + [f for c in self.item_checks for f in c.failures], self.edited)


@dataclass(frozen=True)
class DeliveryView:
    run: Run
    drafts: list[DraftView]
    missing_types: list[str]  # L1：沒產生的草稿類型（畫面顯示「未產生」，PM 可手寫）


@dataclass(frozen=True)
class ExportResult:
    record: ExportRecord
    filename: str
    content: str
    reused: bool


class DeliverableService:
    def __init__(
        self,
        objects: ObjectService,
        access: AccessService,
        runs: RunService,
        decisions: DecisionService,
        exports: ExportService,
    ) -> None:
        self._objects = objects
        self._access = access
        self._runs = runs
        self._decisions = decisions
        self._exports = exports

    # ---- 產生 ----
    def start(
        self, user_id: str, project_id: str, adoption_ref: Ref
    ) -> tuple[DeliveryView, bool]:
        """要求產生交付物。回傳 (結果, reused)；相同輸入重複送出回傳既有的那一份。"""
        self._require_human_member(user_id, project_id)
        inputs = self._plan(user_id, project_id, adoption_ref)
        run, reused = self._runs.create_run(
            user_id, project_id, TaskType.generate_deliverables, inputs.refs(),
            sensitivity=inputs.adoption.sensitivity,
        )
        return self._delivery(user_id, project_id, run), reused

    def get_delivery(self, user_id: str, project_id: str, run_id: str) -> DeliveryView:
        run = self._runs.get_run(user_id, run_id)
        if run.project_id != project_id or run.task_type != TaskType.generate_deliverables:
            raise NotFound("找不到 run")
        return self._delivery(user_id, project_id, run)

    # ---- 草稿 ----
    def get_draft(
        self, user_id: str, project_id: str, deliverable_id: str, version: int | None = None
    ) -> DraftView:
        return self._draft_view(user_id, project_id, self._get(user_id, project_id, deliverable_id, version))

    def list_drafts(
        self, user_id: str, project_id: str, decision_id: str | None = None
    ) -> list[DraftView]:
        items = self._objects.list_latest(user_id, project_id, Deliverable.object_kind)
        found = [
            d for d in items
            if isinstance(d, Deliverable)
            and (decision_id is None or d.source_decision_ref.id == decision_id)
        ]
        found.sort(key=lambda d: (d.created_at, d.id))
        return [self._draft_view(user_id, project_id, d) for d in found]

    def edit(
        self,
        user_id: str,
        project_id: str,
        deliverable_id: str,
        expected_prev_version: int,
        *,
        body: str | None = None,
        requirements: Sequence[RequirementItem] | None = None,
    ) -> DraftView:
        """PM 編輯草稿：寫成新版本，原產出版本仍可查（FR-DLVR-04）。

        `origin` 不變（編輯後仍是 AI 草擬，畫面標「PM 已編輯」）、`review_status` 不變；
        需求項的 `is_formal` 不接受輸入（正式需求只能經審核，FR-CORE-04）。
        前版不是最新版回 `stale_version`。AI 管家的修改建議由人按下套用時也呼叫這個方法。
        """
        self._require_human_member(user_id, project_id)
        current = self._get(user_id, project_id, deliverable_id)
        changes: dict[str, Any] = {}
        if body is not None:
            if not body.strip():
                raise ValidationFailed("內文不得為空白", param=["body"])
            changes["body"] = body
        if requirements is not None:
            if current.doc_type != DocType.requirements:
                raise ValidationFailed("只有需求草稿有需求項目", param=["requirements"])
            if any(r.is_formal for r in requirements):
                raise ValidationFailed(
                    "正式需求只能經逐項審核，不能在編輯時標記", param=["requirements"]
                )
            changes["requirements"] = list(requirements)
        if not changes:
            raise ValidationFailed("沒有要修改的內容", param=["body"])
        new = self._objects.new_version(
            user_id, project_id, deliverable_id, expected_prev_version, **changes
        )
        return self._draft_view(user_id, project_id, new)  # type: ignore[arg-type]

    # ---- 匯出 ----
    def export_markdown(
        self,
        user_id: str,
        project_id: str,
        deliverable_id: str,
        version: int | None,
        idempotency_key: str | None,
    ) -> ExportResult:
        """匯出決策報告 Markdown（FR-DLVR-05、06）。PRD 與 CSV 屬後續切片。

        順序：成員且是人 → 只收決策報告 → 內文引用的證據都未撤回（否則 `ExportBlocked`）
        → 同一個版本已匯出過就沿用紀錄 → 否則走 CORE 匯出閘寫紀錄 → 轉註腳。
        """
        self._require_human_member(user_id, project_id)
        doc = self._get(user_id, project_id, deliverable_id, version)
        if doc.doc_type != DocType.decision_report:
            raise InvalidState("目前只能匯出決策報告（PRD 與證據索引屬後續切片）")
        view = self._draft_view(user_id, project_id, doc)
        if view.blocked_by:
            raise ExportBlocked(
                "草稿引用的證據已撤回，需複核後才能匯出：" + "、".join(view.blocked_by),
                param=view.blocked_by,
            )
        previous = next(
            (
                r for r in self._exports.list_exports(user_id, project_id)
                if r.target_ref == doc.ref and r.format == ExportFormat.markdown
                and r.outcome == ExportOutcome.success
            ),
            None,
        )
        if previous is not None:  # 同一個版本重複匯出：沿用既有紀錄，不新增（UIUX R9）
            record, reused = previous, True
        else:
            record, reused = self._exports.request_export(
                user_id, project_id, doc.ref, ExportFormat.markdown, idempotency_key
            )
        content = render.to_markdown(doc.body, lambda ev, v: self._describe(user_id, project_id, ev, v))
        return ExportResult(
            record=record, filename=f"decision-report-v{doc.version}.md", content=content,
            reused=reused,
        )

    # ---- 內部 ----
    def _require_human_member(self, user_id: str, project_id: str) -> None:
        self._access.require_member(user_id, project_id)
        if user_id.startswith("module:"):
            raise PermissionDenied("產生、編輯與匯出只接受人為操作者")

    def _get(
        self, user_id: str, project_id: str, deliverable_id: str, version: int | None = None
    ) -> Deliverable:
        obj = self._objects.get(user_id, project_id, deliverable_id, version)
        if not isinstance(obj, Deliverable):
            raise NotFound("找不到物件")
        return obj

    def _plan(self, user_id: str, project_id: str, adoption_ref: Ref) -> DraftInputs:
        """從採用決策往上走：比較 → 複測輪的原型 → 改版方案 → 方案核可、問題、證據。"""
        adoption = self._objects.resolve_as(user_id, project_id, adoption_ref, Decision)
        if adoption.decision_type != DecisionType.adoption:
            raise ValidationFailed("adoption_ref 必須是採用決策（adoption）", param=["adoption_ref"])
        if adoption.outcome != "adopt":
            raise InvalidState(
                f"決策結果是 {adoption.outcome}，只有「採用」可以產生交付物（其他決策屬 DLVR-3）"
            )
        comparison = self._objects.resolve_as(user_id, project_id, adoption.target_ref, Comparison)
        baseline = self._objects.resolve_as(user_id, project_id, comparison.baseline_round_ref, Round)
        retest = self._objects.resolve_as(user_id, project_id, comparison.retest_round_ref, Round)
        retest_proto = retest.prototype_version_ref
        proposal = next(
            (
                p for p in self._objects.list_latest(user_id, project_id, RedesignProposal.object_kind)
                if isinstance(p, RedesignProposal) and p.new_prototype_version_ref == retest_proto
            ),
            None,
        )
        if proposal is None:
            raise InvalidState("找不到對應複測版本的改版方案，無法回查核可決策")
        state = self._decisions.approval_state(user_id, project_id, proposal.ref)
        if not state.approved or state.decision_ref is None:
            raise InvalidState("對應的改版方案沒有核可決策")
        approval = self._objects.resolve_as(user_id, project_id, state.decision_ref, Decision)
        issue = self._objects.resolve_as(user_id, project_id, proposal.issue_ref, Issue)
        evidence_ids = {
            r.id: r for r in [*adoption.evidence_ids, *proposal.evidence_ids, *issue.evidence_ids]
        }
        evidence = [self._objects.get(user_id, project_id, i) for i in evidence_ids]  # 最新版：撤回看得到
        prototypes = {
            ref.id: ref for ref in (baseline.prototype_version_ref, retest_proto) if ref is not None
        }
        refs = [
            adoption.ref, approval.ref, proposal.ref, issue.ref,
            *prototypes.values(), *(e.ref for e in evidence),
        ]
        return load(lambda r: self._objects.resolve_as(user_id, project_id, r, Envelope), refs)

    def _delivery(self, user_id: str, project_id: str, run: Run) -> DeliveryView:
        drafts: list[DraftView] = []
        for ref in run.result_refs:
            obj = self._objects.get(user_id, project_id, ref.id)  # 取最新版（PM 編輯後）
            if isinstance(obj, Deliverable):
                drafts.append(self._draft_view(user_id, project_id, obj))
        present = {d.deliverable.doc_type for d in drafts}
        missing = [t.value for t in DocType if t not in present]
        return DeliveryView(run=run, drafts=drafts, missing_types=missing if drafts else [])

    def _draft_view(self, user_id: str, project_id: str, doc: Deliverable) -> DraftView:
        try:
            inputs = self._plan(user_id, project_id, doc.source_decision_ref)
        except (InvalidState, NotFound, ValidationFailed):
            return DraftView(
                deliverable=doc, failures=["L0 檢查依據（決策、方案、證據）已改變，無法重新檢查"],
                item_checks=[], blocked_by=[],
            )
        ctx = inputs.check_context()
        plain = doc.model_dump(mode="json")
        failures = checks.check_doc(plain, ctx)
        item_checks = [
            ItemCheck(
                item_id=it["item_id"], failures=checks.check_item(it, ctx),
                traceable=checks.is_traceable(it, ctx),
            )
            for it in plain.get("requirements", [])
        ]
        return DraftView(
            deliverable=doc, failures=failures, item_checks=item_checks,
            blocked_by=checks.retracted_citations(doc.body, ctx),
        )

    def _describe(self, user_id: str, project_id: str, evidence_id: str, version: int) -> str:
        try:
            obj = self._objects.get(user_id, project_id, evidence_id, version)
        except NotFound:
            return "（找不到這筆證據）"
        return getattr(obj, "content", None) or "（沒有內容）"

