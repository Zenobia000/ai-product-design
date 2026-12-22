"""FR-DM-06～11、16、18：三方案分階段生成、修正、混合。

流程：策略（3 個）→ 每案 core → ux → system；每階段由程式驗證，
不合格就帶問題清單請 LLM 修正（有上限）。絕不退回固定範本。
每個完成的階段都寫入快取，中斷後可從已完成階段繼續。
"""

from __future__ import annotations

import json
import logging
from typing import Callable

from design_master.core.errors import GenerationFailed
from design_master.core.ids import IdMap, normalize_core, normalize_system, normalize_ux
from design_master.core.llm import StructuredLLM
from design_master.core.models import (
    CommonSpec,
    CoreStage,
    Proposal,
    Strategy,
    StrategySet,
    SystemStage,
    UXStage,
    ValidationIssue,
    content_hash,
)
from design_master.core.research import spec_to_text
from design_master.core.repository import Repository
from design_master.core.validation import check_core, check_system, check_ux, diversity, validate_set
from design_master.core.prototype import normalize_palette
from design_master.prompts import render, system_prompt

log = logging.getLogger(__name__)
Progress = Callable[[str], None]


def _errors(issues: list[ValidationIssue]) -> list[str]:
    return [i.message for i in issues if i.severity == "error"]


class ProposalGenerator:
    def __init__(
        self,
        llm: StructuredLLM,
        repo: Repository,
        repair_rounds: int = 2,
        min_diversity: float = 0.35,
        progress: Progress | None = None,
    ) -> None:
        self.llm = llm
        self.repo = repo
        self.repair_rounds = repair_rounds
        self.min_diversity = min_diversity
        self.progress = progress or (lambda _m: None)

    # ------------------------------------------------------------------
    # 快取
    # ------------------------------------------------------------------

    def _cached(self, task_id: str, key: str, cls, produce):
        data = self.repo.load_stage(task_id, key)
        if data is not None:
            return cls.model_validate(data)
        obj = produce()
        self.repo.save_stage(task_id, key, obj.model_dump(mode="json"))
        return obj

    # ------------------------------------------------------------------
    # 階段
    # ------------------------------------------------------------------

    def _strategies(self, spec: CommonSpec, instructions: list[str], task_id: str = "", key: str = "") -> list[Strategy]:
        prompt = render("strategies", spec_text=spec_to_text(spec), instructions=instructions)
        feedback: list[str] = []
        for attempt in range(1, self.repair_rounds + 2):
            sset = self.llm.generate(system_prompt(), prompt + self._feedback(feedback), StrategySet, "strategies")
            feedback = []
            if len(sset.strategies) != 3:
                feedback.append(f"必須剛好 3 個方向，你給了 {len(sset.strategies)} 個")
            else:
                names = [s.name.strip() for s in sset.strategies]
                if len(set(names)) < 3:
                    feedback.append("三個方案名稱不可重複")
                for s in sset.strategies:
                    if len(s.differentiators) < 2:
                        feedback.append(f"方案「{s.name}」的 differentiators 至少要 2 項")
            if not feedback:
                for k, s in zip("ABC", sset.strategies):
                    s.key = k
                return sset.strategies
            if task_id:
                self._save_failed(task_id, key or "strategies", attempt, sset, feedback)
        raise GenerationFailed("無法產生 3 個有效且不同的設計方向", feedback)

    @staticmethod
    def _feedback(issues: list[str], previous=None) -> str:
        if not issues:
            return ""
        lines = "\n".join(f"- {i}" for i in issues[:25])
        text = f"\n\n上一版有以下問題，必須全部修正後輸出完整 JSON：\n{lines}"
        if previous is not None and hasattr(previous, "model_dump_json"):
            # 帶上一版：只修正列出的問題，其餘保持不變（避免每次重寫又漏掉別的項目）
            prev = previous.model_dump_json()
            if len(prev) <= 40000:
                text += ("\n\n上一版輸出如下。請以它為基礎修改：只修正上面列出的問題，"
                         "其餘已經正確的畫面、元件、流程與 ID 原樣保留，輸出修改後的完整 JSON。\n"
                         f"<previous_output>\n{prev}\n</previous_output>")
        return text

    def _save_failed(self, task_id: str, key: str, attempt: int, obj, issues: list[str]) -> None:
        """保存不合格的 AI 原始輸出（修法六），供事後查原因；不影響快取與流程。"""
        try:
            data = obj.model_dump(mode="json") if hasattr(obj, "model_dump") else obj
            self.repo.save_failed_stage(task_id, key, attempt, {"issues": issues, "output": data})
        except Exception as exc:  # 存檔失敗不得中斷生成
            log.warning("保存失敗輸出時發生錯誤：%s", exc)

    def _stage(self, name: str, prompt: str, cls, check, normalize, pid: str, task_id: str = "", key: str = ""):
        feedback: list[str] = []
        last: list[ValidationIssue] = []
        obj = None
        for attempt in range(1, self.repair_rounds + 2):
            obj = self.llm.generate(system_prompt(), prompt + self._feedback(feedback, obj if feedback else None), cls, f"{pid}:{name}")
            normalize(obj)
            last = [i for i in check(obj) if i.severity == "error"]
            if not last:
                return obj
            feedback = [i.message for i in last]
            if task_id:
                self._save_failed(task_id, key or f"{pid}-{name}", attempt, obj, feedback)
            if attempt <= self.repair_rounds:
                self.progress(f"方案 {pid} {name} 有 {len(last)} 個問題，要求修正")
        # 修正次數用完：若只剩禁止功能命中（可能是用詞誤判），不讓整次生成失敗，
        # 改由整組驗證列為「疑似違反」並交第二道審核由人判定（修法二 ③）
        if obj is not None and all(i.code == "FORBIDDEN_FEATURE" for i in last):
            self.progress(f"方案 {pid} {name} 修正後仍有 {len(last)} 處疑似違反禁止功能，標記後交第二道審核由人判定")
            return obj
        raise GenerationFailed(f"方案 {pid} 的 {name} 階段在 {self.repair_rounds} 次修正後仍不合格", [i.message for i in last])

    def build_proposal(
        self,
        task_id: str,
        spec: CommonSpec,
        strategy: Strategy,
        pid: str,
        others: list[Strategy],
        cache_prefix: str,
        instructions: list[str] | None = None,
        previous: Proposal | None = None,
        references: list[Proposal] | None = None,
    ) -> Proposal:
        instructions = list(instructions or [])
        spec_text = spec_to_text(spec, include_findings=False)
        must_ids = [r.id for r in spec.requirements if r.priority == "must"]
        hard = [c for c in spec.constraints if c.hard]
        ids = IdMap(pid)

        ref_text = ""
        if references:
            ref_text = "\n\n參考方案（依指示取用其中內容）：\n" + "\n".join(
                f"<proposal id=\"{r.proposal_id}\">\n{json.dumps(r.model_dump(mode='json'), ensure_ascii=False)[:12000]}\n</proposal>"
                for r in references
            )

        def prev(part: str) -> str:
            if previous is None:
                return ""
            return json.dumps(getattr(previous, part).model_dump(mode="json"), ensure_ascii=False)

        self.progress(f"方案 {pid}：產品與功能規格")
        core_prompt = render(
            "stage_core", pid=pid, strategy=strategy, others=others, must_ids=must_ids,
            hard_ids=[c.id for c in hard],
            forbidden_text="；".join(f"{f.id} {f.text}" for f in spec.forbidden_features),
            instructions=instructions, previous=prev("core"), spec_text=spec_text,
        ) + ref_text
        core: CoreStage = self._cached(
            task_id, f"{cache_prefix}-{pid}-core", CoreStage,
            lambda: self._stage("core", core_prompt, CoreStage,
                                lambda o: check_core(pid, o, spec),
                                lambda o: normalize_core(o, ids), pid, task_id, f"{cache_prefix}-{pid}-core"),
        )
        ids.assign("FR", [f.model_copy() for f in core.features])  # 讓快取載入時也有對照表

        self.progress(f"方案 {pid}：UI/UX、外觀與流程")
        ux_prompt = render(
            "stage_ux", pid=pid, strategy=strategy, features=core.features,
            instructions=instructions, previous=prev("ux"),
        ) + ref_text
        ux: UXStage = self._cached(
            task_id, f"{cache_prefix}-{pid}-ux", UXStage,
            lambda: self._stage("ux", ux_prompt, UXStage,
                                lambda o: check_ux(pid, o, core, strict_palette=True),
                                lambda o: (normalize_ux(o, ids), normalize_palette(o)), pid, task_id, f"{cache_prefix}-{pid}-ux"),
        )

        self.progress(f"方案 {pid}：系統、資料、風險與估算")
        sys_prompt = render(
            "stage_system", pid=pid, strategy=strategy, features=core.features,
            screens=[f"{s.id} {s.name}" for s in ux.screens],
            hard_text="；".join(f"{c.id} {c.text}" for c in hard),
            instructions=instructions, previous=prev("system"), spec_text=spec_text,
        ) + ref_text
        system: SystemStage = self._cached(
            task_id, f"{cache_prefix}-{pid}-system", SystemStage,
            lambda: self._stage("system", sys_prompt, SystemStage,
                                lambda o: check_system(pid, o, core, spec),
                                lambda o: normalize_system(o, ids), pid, task_id, f"{cache_prefix}-{pid}-system"),
        )
        strategy = strategy.model_copy(update={"key": pid})
        return Proposal(proposal_id=pid, strategy=strategy, core=core, ux=ux, system=system)

    # ------------------------------------------------------------------
    # 對外操作
    # ------------------------------------------------------------------

    def generate_set(
        self,
        task_id: str,
        spec: CommonSpec,
        set_version: int,
        instructions: list[str] | None = None,
        strategy_round: int = 0,
    ) -> list[Proposal]:
        """strategy_round > 0 時使用新的快取前綴：重新制定三個方向，並依新方向重建三個方案（修法五）。"""
        instructions = list(instructions or [])
        prefix = f"s{set_version}-{spec.fingerprint()}-{content_hash(instructions)[:6]}"
        if strategy_round:
            prefix += f"-r{strategy_round}"
        self.progress("制定三個設計方向" + (f"（第 {strategy_round + 1} 次重新制定）" if strategy_round else ""))
        strategies = self._cached(
            task_id, f"{prefix}-strategies", StrategySet,
            lambda: StrategySet(strategies=self._strategies(spec, instructions, task_id, f"{prefix}-strategies")),
        ).strategies

        proposals: list[Proposal] = []
        failed: dict[str, GenerationFailed] = {}
        for s in strategies:
            others = [o for o in strategies if o.key != s.key]
            try:
                proposals.append(self.build_proposal(task_id, spec, s, s.key, others, prefix, instructions))
            except GenerationFailed as exc:
                # 一案失敗不中斷其他方案（docs PROT：只產出部分提案＝PARTIAL，已完成的保留，可重試其餘）
                failed[s.key] = exc
        if failed:
            issues = [f"方案 {k}：{i}" for k, e in failed.items() for i in (e.issues or [str(e)])]
            err = GenerationFailed(
                f"方案 {'、'.join(failed)} 在 {self.repair_rounds} 次修正後仍不合格"
                + (f"；方案 {'、'.join(p.proposal_id for p in proposals)} 已完成並保留" if proposals else ""), issues)
            err.completed = [p.proposal_id for p in proposals]  # type: ignore[attr-defined]
            raise err

        # 差異度不足時，重寫較晚的方案並要求拉開差距
        for round_no in range(1, self.repair_rounds + 1):
            report = validate_set(proposals, spec, self.min_diversity)
            low = [i for i in report.issues if i.code == "LOW_DIVERSITY"]
            if not low:
                break
            target = low[0].refs[1]
            peer = low[0].refs[0]
            self.progress(f"方案 {target} 與 {peer} 太相似，重新設計方案 {target}")
            idx = next(i for i, p in enumerate(proposals) if p.proposal_id == target)
            others = [p.strategy for p in proposals if p.proposal_id != target]
            extra = instructions + [
                f"本案與方案 {peer} 太相似（差異度 {diversity(proposals[idx], next(p for p in proposals if p.proposal_id == peer))}）。"
                "請在功能組合、使用者流程、介面結構與系統架構上做出實質不同的設計。"
            ]
            proposals[idx] = self.build_proposal(
                task_id, spec, proposals[idx].strategy, target, others, f"{prefix}-div{round_no}", extra
            )
        return proposals

    def revise(
        self,
        task_id: str,
        spec: CommonSpec,
        proposal: Proposal,
        instructions: list[str],
        new_pid: str | None = None,
        references: list[Proposal] | None = None,
        cache_tag: str = "rev",
    ) -> Proposal:
        pid = new_pid or proposal.proposal_id
        prefix = f"{cache_tag}-{spec.fingerprint()}-{content_hash([proposal.fingerprint(), instructions])[:8]}"
        others: list[Strategy] = []
        revised = self.build_proposal(
            task_id, spec, proposal.strategy, pid, others, prefix, instructions,
            previous=proposal, references=references,
        )
        revised.version = proposal.version + 1 if pid == proposal.proposal_id else 1
        revised.origin = "mixed" if references else "revised"
        revised.derived_from = [proposal.proposal_id] + [r.proposal_id for r in references or []]
        return revised
