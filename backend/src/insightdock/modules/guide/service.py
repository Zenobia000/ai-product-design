"""GUIDE service：讀專案現況 → 用規則算階段與下一步（GUIDE-1，不用模型）。

只經 core 的 service 讀物件（成員檢查由 ObjectService 執行），不碰 repo。
對話、修改建議與套用（GUIDE-2～4）也在這個模組，見同目錄其他檔案。
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from insightdock.core.access import AccessService
from insightdock.core.contracts import (
    ApprovalStatus,
    CallOutcome,
    Comparison,
    Decision,
    DecisionType,
    Deliverable,
    Evidence,
    EvidenceKind,
    ExportOutcome,
    Issue,
    JudgedVerdict,
    Judgment,
    KickoffSetup,
    Project,
    ProjectPath,
    ProjectStatus,
    RedesignProposal,
    TaskType,
    TestPlan,
)
from insightdock.core.contracts.plan import PLAN_CONTENT_FIELDS, missing_plan_fields
from insightdock.core.decisions import DecisionService
from insightdock.core.exports import ExportService
from insightdock.core.model_gateway import ModelGateway
from insightdock.core.runs import RunService
from insightdock.core.versioning import ObjectService

from .stage import Snapshot, StageResult, compute_stage


# 這個專案所有 guide 對話的模型呼叫都記在這個分組下（ModelCallRecord.run_id），
# 用來推算「AI 現在可不可用」，也方便稽核 guide 發出的呼叫。
def guide_run_id(project_id: str) -> str:
    return f"guide:{project_id}"


@dataclass(frozen=True)
class AiStatus:
    status: str  # available | unavailable | budget_exhausted
    reason: str | None
    checked_at: datetime


@dataclass(frozen=True)
class StageReport:
    result: StageResult
    ai: AiStatus


class GuideService:
    def __init__(
        self,
        objects: ObjectService,
        access: AccessService,
        decisions: DecisionService,
        runs: RunService,
        exports: ExportService,
        gateway: ModelGateway,
        clock: Callable[[], datetime],
    ) -> None:
        self._objects = objects
        self._access = access
        self._decisions = decisions
        self._runs = runs
        self._exports = exports
        self._gateway = gateway
        self._clock = clock

    # ---- GUIDE-1：階段與下一步（不用模型）----
    def stage(self, user_id: str, project_id: str) -> StageReport:
        self._access.require_member(user_id, project_id)
        snapshot = self.snapshot(user_id, project_id)
        return StageReport(compute_stage(snapshot), self.ai_status(project_id))

    def ai_status(self, project_id: str) -> AiStatus:
        """依最近一次 guide 呼叫的結果推算（不主動探測）：失敗→unavailable、被預算擋→budget_exhausted。"""
        last = self._gateway.latest_call(project_id, guide_run_id(project_id))
        now = self._clock()
        if last is None or last.outcome == CallOutcome.ok:
            return AiStatus("available", None, now)
        if last.outcome == CallOutcome.blocked_budget:
            return AiStatus("budget_exhausted", "本案模型預算已達上限", now)
        return AiStatus("unavailable", "地端模型上一次呼叫失敗", now)

    def snapshot(self, user_id: str, project_id: str) -> Snapshot:
        """把專案現況讀成規則看的事實。所有讀取都以發問者身分經 core，只會看到他本來就讀得到的。"""
        obj = self._objects.get(user_id, project_id, project_id)
        if not isinstance(obj, Project):
            raise ValueError("專案物件的種類不對")
        latest = lambda cls: [  # noqa: E731
            o for o in self._objects.list_latest(user_id, project_id, cls.object_kind)
            if isinstance(o, cls)
        ]
        kickoffs = sorted(latest(KickoffSetup), key=lambda k: k.created_at)
        plans = sorted(latest(TestPlan), key=lambda p: p.created_at)
        issues, judgments = latest(Issue), latest(Judgment)
        evidence = [
            e for e in latest(Evidence)
            if e.kind == EvidenceKind.human_observation and not e.retracted
        ]
        by_issue: dict[str, Judgment] = {}
        for j in sorted(judgments, key=lambda j: j.created_at):
            by_issue[j.issue_ref.id] = j  # 同一個問題取最新一筆判定
        issue_ids = {i.id for i in issues}
        judged = {iid for iid in by_issue if iid in issue_ids}
        supported = sum(1 for iid in judged if by_issue[iid].verdict == JudgedVerdict.supported)
        pending = approved = 0
        for p in latest(RedesignProposal):
            state = self._decisions.approval_state(user_id, project_id, p.ref).status
            pending += state == ApprovalStatus.pending_approval
            approved += state == ApprovalStatus.approved
        decisions = [d for d in self._decisions.list_decisions(user_id, project_id) if isinstance(d, Decision)]
        comparisons = latest(Comparison)
        cmp_ids = {c.id for c in comparisons}
        deliverables = latest(Deliverable)
        deliverable_ids = {d.id for d in deliverables}
        exported = any(
            e.outcome == ExportOutcome.success and e.target_ref.id in deliverable_ids
            for e in self._exports.list_exports(user_id, project_id)
        )
        latest_plan = plans[-1] if plans else None
        latest_kick = kickoffs[-1] if kickoffs else None
        return Snapshot(
            path=obj.path,
            kickoff_exists=latest_kick is not None,
            kickoff_gaps=len(latest_kick.gaps) if latest_kick else 0,
            kickoff_ready=obj.status == ProjectStatus.ready,
            direction_decided=any(d.decision_type == DecisionType.direction for d in decisions),
            handoff_opened=False,  # HNDF 未實作
            plan_exists=latest_plan is not None,
            plan_complete=any(p.completeness.value == "complete" for p in plans),
            plan_missing=(
                len(missing_plan_fields({n: getattr(latest_plan, n) for n in PLAN_CONTENT_FIELDS}))
                if latest_plan else len(PLAN_CONTENT_FIELDS)
            ),
            precheck_started=bool(self._runs.list_runs(user_id, project_id, TaskType.precheck))
            or bool(self._objects.list_latest(user_id, project_id, "precheck_report")),
            issues_total=len(issues),
            issues_judged=len(judged),
            supported_issues=supported,
            human_evidence=len(evidence),
            proposals_pending=pending,
            proposals_approved=approved,
            comparison_exists=bool(comparisons),
            comparison_decided=any(
                d.decision_type == DecisionType.adoption and d.target_ref.id in cmp_ids
                for d in decisions
            ),
            deliverable_exists=bool(deliverables),
            deliverable_exported=exported,
        )


__all__ = ["AiStatus", "GuideService", "ProjectPath", "StageReport", "guide_run_id"]
