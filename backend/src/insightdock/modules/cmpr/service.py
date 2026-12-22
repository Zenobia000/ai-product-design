"""CMPR 用例：建立 v1／v2 對照並依事前標準判定、PM 記錄採用決策、查詢（CMPR-1）。

- 對照用的兩輪結果由研究員填（有效樣本、完成數、有效嘗試數）；判定與差值由系統算，不接受輸入。
- 事前標準＝兩輪開測時固定的計畫版本（Round.test_plan_ref）；開測後改計畫是新版本，不影響已固定的輪次。
- 複測輪使用的原型版本必須是 REDS 已核可的可複測版本。
- 採用決策走 CORE 的 record_decision（decision_type=adoption）；達標不等於採用，一定由 PM 記錄。
- 對照目前是否已有決策不儲存，讀取時取該版本最新一筆採用決策推算。
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from insightdock.core.access import AccessService
from insightdock.core.contracts import (
    Comparison,
    ComparisonResult,
    Decision,
    DecisionType,
    EvidenceKind,
    PrototypeVersion,
    Ref,
    Round,
    RoundResult,
    TestPlan,
)
from insightdock.core.contracts.text import is_blank
from insightdock.core.decisions import DecisionService
from insightdock.core.errors import (
    InvalidState,
    NotFound,
    PermissionDenied,
    ValidationFailed,
)
from insightdock.core.versioning import ObjectService
from insightdock.modules.reds.service import RedsService
from insightdock.modules.tria.service import TriaService

from . import rules
from .errors import RetestVersionNotApproved

ADOPTION_OUTCOMES = frozenset({"adopt", "adjust", "defer", "end"})


class DecisionStatus(StrEnum):
    """判定與決策是兩件事（FR-CMPR-11）。"""

    blocked = "blocked"  # 無法判定：不能記錄決策
    pending = "pending"  # 判定完成，決策未記錄
    decided = "decided"  # PM 已記錄決策


@dataclass(frozen=True)
class ComparisonDraft:
    """研究員填的對照內容。判定、差值、標準引用由系統算。"""

    baseline_round_ref: Ref
    retest_round_ref: Ref
    rounds: list[RoundResult]
    observation: str | None = None


@dataclass(frozen=True)
class ComparisonView:
    comparison: Comparison
    decision: Decision | None
    decision_status: DecisionStatus


class ComparisonService:
    def __init__(
        self,
        objects: ObjectService,
        access: AccessService,
        decisions: DecisionService,
        reds: RedsService,
        tria: TriaService,
    ) -> None:
        self._objects = objects
        self._access = access
        self._decisions = decisions
        self._reds = reds
        self._tria = tria

    # ---- 建立對照並判定 ----
    def compare(
        self,
        user_id: str,
        project_id: str,
        draft: ComparisonDraft,
        idempotency_key: str | None,
    ) -> tuple[ComparisonView, bool]:
        """建立 v1 對照並判定。回傳 (對照, reused)。"""
        self._require_human_member(user_id, project_id)
        baseline = self._objects.resolve_as(user_id, project_id, draft.baseline_round_ref, Round)
        retest = self._objects.resolve_as(user_id, project_id, draft.retest_round_ref, Round)
        if baseline.id == retest.id:
            raise ValidationFailed("初測輪與複測輪不得是同一輪", param=["retest_round_ref"])
        if baseline.round_no >= retest.round_no:
            raise ValidationFailed("複測輪必須晚於初測輪", param=["retest_round_ref"])
        by_ref = {r.round_ref.key(): r for r in draft.rounds}
        if len(by_ref) != len(draft.rounds) or set(by_ref) != {
            draft.baseline_round_ref.key(), draft.retest_round_ref.key()
        }:
            raise ValidationFailed("rounds 必須剛好含初測輪與複測輪各一筆結果", param=["rounds"])
        self._require_approved_retest_version(user_id, project_id, retest)
        baseline_plan = self._plan_of(user_id, project_id, baseline)
        retest_plan = self._plan_of(user_id, project_id, retest)
        verdict = rules.judge(
            by_ref[draft.baseline_round_ref.key()],
            by_ref[draft.retest_round_ref.key()],
            baseline_plan,
            retest_plan,
        )
        comparison, reused = self._objects.create_v1(
            user_id, Comparison, project_id, idempotency_key,
            baseline_round_ref=draft.baseline_round_ref,
            retest_round_ref=draft.retest_round_ref,
            rounds=draft.rounds,
            observation=draft.observation,
            threshold_ref=baseline.test_plan_ref if baseline_plan is not None else None,
            # 判定結果由規則算出，只能走 computed（system_fields，core 強制）
            computed={
                "delta": verdict.delta,
                "retest_rate": verdict.rate,
                "result": verdict.result,
                "result_reasons": verdict.reasons,
            },
        )
        return self._view(user_id, project_id, comparison), reused  # type: ignore[arg-type]

    # ---- PM 記錄決策 ----
    def decide(
        self,
        user_id: str,
        project_id: str,
        comparison_id: str,
        outcome: str,
        reason: str | None,
        *,
        comparison_ref: Ref | None = None,
        idempotency_key: str | None,
    ) -> ComparisonView:
        """PM 記錄採用決策（採用／調整／暫緩／結束；「不採用」一律記為暫緩）。

        決策依據的證據：兩輪的可用真人證據（系統帶入，不由使用者填）。
        對象不是最新版對照時，core 回 stale_version。
        """
        self._require_human_member(user_id, project_id)
        if outcome not in ADOPTION_OUTCOMES:
            raise ValidationFailed("outcome 須為 adopt、adjust、defer 或 end", param=["outcome"])
        if is_blank(reason):
            raise ValidationFailed("決策須填理由", param=["reason"])
        latest = self._get(user_id, project_id, comparison_id)
        if comparison_ref is not None and comparison_ref.id != comparison_id:
            raise ValidationFailed("comparison_ref 與路徑的對照不一致", param=["comparison_ref"])
        target = comparison_ref or latest.ref
        comparison = self._objects.resolve_as(user_id, project_id, target, Comparison)
        blocked = rules.adoption_block(comparison.result, outcome)
        if blocked is not None:
            raise InvalidState(blocked)
        evidence = self._round_evidence(user_id, project_id, comparison)
        if not evidence:
            raise ValidationFailed(
                "兩輪沒有可用的真人證據，無法記錄決策", param=["evidence_ids"]
            )
        self._decisions.record_decision(
            user_id, project_id, DecisionType.adoption, target, outcome,
            reason=reason, evidence_ids=evidence, idempotency_key=idempotency_key,
        )
        return self._view(user_id, project_id, comparison)

    # ---- 查詢 ----
    def get_comparison(
        self, user_id: str, project_id: str, comparison_id: str, version: int | None = None
    ) -> ComparisonView:
        obj = self._objects.get(user_id, project_id, comparison_id, version)
        if not isinstance(obj, Comparison):
            raise NotFound("找不到物件")
        return self._view(user_id, project_id, obj)

    def list_comparisons(self, user_id: str, project_id: str) -> list[ComparisonView]:
        items = self._objects.list_latest(user_id, project_id, Comparison.object_kind)
        found = sorted(
            (c for c in items if isinstance(c, Comparison)), key=lambda c: (c.created_at, c.id)
        )
        return [self._view(user_id, project_id, c) for c in found]

    # ---- 內部 ----
    def _require_human_member(self, user_id: str, project_id: str) -> None:
        self._access.require_member(user_id, project_id)
        if user_id.startswith("module:"):
            raise PermissionDenied("對照與決策只接受人為操作者")

    def _get(self, user_id: str, project_id: str, comparison_id: str) -> Comparison:
        obj = self._objects.get(user_id, project_id, comparison_id)
        if not isinstance(obj, Comparison):
            raise NotFound("找不到物件")
        return obj

    def _plan_of(self, user_id: str, project_id: str, rnd: Round) -> TestPlan | None:
        """輪次開測時固定的計畫版本；沒有就是事前標準缺漏（由 rules 判無法判定）。"""
        if rnd.test_plan_ref is None:
            return None
        return self._objects.resolve_as(user_id, project_id, rnd.test_plan_ref, TestPlan)

    def _require_approved_retest_version(
        self, user_id: str, project_id: str, retest: Round
    ) -> None:
        """複測輪的原型版本必須是 PM 核可、且仍是最新版的改版方案的新版原型（FR-REDS-03、04）。"""
        ref = retest.prototype_version_ref
        if ref is not None:
            self._objects.resolve_as(user_id, project_id, ref, PrototypeVersion)
            for p in self._reds.list_proposals(user_id, project_id):
                if p.retest_ready and p.proposal.new_prototype_version_ref == ref:
                    return
        raise RetestVersionNotApproved("複測輪使用的原型版本尚未經 PM 核可，不能進入對照")

    def _round_evidence(
        self, user_id: str, project_id: str, comparison: Comparison
    ) -> list[Ref]:
        refs: list[Ref] = []
        for rnd in (comparison.baseline_round_ref, comparison.retest_round_ref):
            for e in self._tria.list_evidence(
                user_id, project_id, EvidenceKind.human_observation, rnd.id
            ):
                if e.usable and not e.retracted:
                    refs.append(e.ref)
        return refs

    def _view(self, user_id: str, project_id: str, comparison: Comparison) -> ComparisonView:
        adoption = [
            d for d in self._decisions.list_decisions(user_id, project_id, comparison.id)
            if d.decision_type == DecisionType.adoption and d.target_ref == comparison.ref
        ]
        decision = adoption[0] if adoption else None  # list_decisions 新到舊
        if comparison.result == ComparisonResult.undeterminable:
            status = DecisionStatus.blocked
        elif decision is None:
            status = DecisionStatus.pending
        else:
            status = DecisionStatus.decided
        return ComparisonView(comparison=comparison, decision=decision, decision_status=status)
