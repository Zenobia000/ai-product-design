"""REDS 用例：提交改版方案、PM 核可或退回、查詢（FR-REDS-01~05，REDS-1）。

- 只有判定為「支持」的問題能提案；問題與證據由系統從問題帶入，不由使用者填。
- 新版原型走 CORE 的原型版本登錄（objects.create_v1 PrototypeVersion）。
- 核可用 CORE 的 record_decision（decision_type=approval），舊版核可阻擋由 core 做。
- 方案的狀態不儲存，讀取時取最新一筆 approval 決策推算。
"""

from __future__ import annotations

from dataclasses import dataclass, field

from insightdock.core.access import AccessService
from insightdock.core.contracts import (
    ApprovalStatus,
    Decision,
    DecisionType,
    PrototypeVersion,
    RedesignProposal,
    Ref,
)
from insightdock.core.contracts.text import is_blank
from insightdock.core.decisions import DecisionService
from insightdock.core.errors import NotFound, PermissionDenied, ValidationFailed
from insightdock.core.versioning import ObjectService
from insightdock.modules.tria.service import TriaService

from . import rules
from .errors import IssueNotSupported

OUTCOMES = frozenset({"approved", "rejected"})


@dataclass(frozen=True)
class NewPrototype:
    label: str | None = None
    url: str | None = None
    allowed_domains: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Submission:
    """設計師提交的內容。欄位都可空，缺漏由 service 一次列出（FR-REDS-02）。"""

    change_summary: str | None = None
    expected_improvement: str | None = None
    new_prototype: NewPrototype | None = None


@dataclass(frozen=True)
class ProposalView:
    proposal: RedesignProposal
    status: ApprovalStatus
    retest_ready: bool
    decision: Decision | None  # 該版本最新一筆 approval 決策（核可者、時間、結果）


class RedsService:
    def __init__(
        self,
        objects: ObjectService,
        access: AccessService,
        decisions: DecisionService,
        tria: TriaService,
    ) -> None:
        self._objects = objects
        self._access = access
        self._decisions = decisions
        self._tria = tria

    # ---- 提交 ----
    def submit(
        self,
        user_id: str,
        project_id: str,
        issue_id: str,
        submission: Submission,
        idempotency_key: str | None,
    ) -> tuple[ProposalView, bool]:
        """對判定為「支持」的問題提交改版方案，進入待 PM 核可。回傳 (方案, reused)。

        檢查順序：成員且是人 → 問題存在 → 問題為支持 → 必含項齊全 → 寫入。
        原型與方案共用同一個 Idempotency-Key（建立層唯一性含物件種類，互不干擾）。
        """
        self._require_human_member(user_id, project_id)
        view = self._tria.get_issue(user_id, project_id, issue_id)  # 他案或非問題 → NotFound
        reason = rules.why_not_proposable(view.verdict)
        if reason is not None:
            raise IssueNotSupported(reason)
        proto = submission.new_prototype or NewPrototype()
        flat = {
            "change_summary": submission.change_summary,
            "expected_improvement": submission.expected_improvement,
            "new_prototype.label": proto.label,
            "new_prototype.url": proto.url,
        }
        missing = rules.missing_submission_fields(flat)
        if missing:
            raise ValidationFailed("缺少必填欄位：" + "、".join(missing), param=missing)
        if not view.issue.evidence_ids:
            raise ValidationFailed("問題沒有連結的真人證據", param=["evidence_ids"])
        prototype, _ = self._objects.create_v1(
            user_id, PrototypeVersion, project_id, idempotency_key,
            label=proto.label, url=proto.url, allowed_domains=proto.allowed_domains,
        )
        proposal, reused = self._objects.create_v1(
            user_id, RedesignProposal, project_id, idempotency_key,
            issue_ref=view.issue.ref, evidence_ids=view.issue.evidence_ids,
            change_summary=submission.change_summary,
            expected_improvement=submission.expected_improvement,
            new_prototype_version_ref=prototype.ref,
        )
        return self._view(user_id, project_id, proposal), reused  # type: ignore[arg-type]

    # ---- 核可／退回 ----
    def decide(
        self,
        user_id: str,
        project_id: str,
        proposal_id: str,
        outcome: str,
        *,
        proposal_ref: Ref | None = None,
        reason: str | None = None,
        idempotency_key: str | None,
    ) -> ProposalView:
        """PM 核可或不核可（人工把關點）。核可只對被核可的那個版本有效。

        不給 proposal_ref 時取最新版；給了但不是最新版，core 回 stale_version（FR-REDS-09）。
        不核可須填理由，方案記為「已退回」（PM 暫定 2026-12-21）。
        """
        self._require_human_member(user_id, project_id)
        if outcome not in OUTCOMES:
            raise ValidationFailed("outcome 須為 approved 或 rejected", param=["outcome"])
        if outcome == "rejected" and is_blank(reason):
            raise ValidationFailed("不核可須填理由", param=["reason"])
        latest = self._get_proposal(user_id, project_id, proposal_id)
        if proposal_ref is not None and proposal_ref.id != proposal_id:
            raise ValidationFailed("proposal_ref 與路徑的方案不一致", param=["proposal_ref"])
        target = proposal_ref or latest.ref
        self._decisions.record_decision(
            user_id, project_id, DecisionType.approval, target, outcome,
            reason=reason, idempotency_key=idempotency_key,
        )
        return self._view(user_id, project_id, self._objects.resolve_as(
            user_id, project_id, target, RedesignProposal
        ))

    # ---- 查詢 ----
    def get_proposal(
        self, user_id: str, project_id: str, proposal_id: str, version: int | None = None
    ) -> ProposalView:
        obj = self._objects.get(user_id, project_id, proposal_id, version)
        if not isinstance(obj, RedesignProposal):
            raise NotFound("找不到物件")
        return self._view(user_id, project_id, obj)

    def list_proposals(
        self, user_id: str, project_id: str, issue_id: str | None = None
    ) -> list[ProposalView]:
        """各方案的最新版，舊到新。可依問題篩選。"""
        items = self._objects.list_latest(user_id, project_id, RedesignProposal.object_kind)
        found = [
            p for p in items
            if isinstance(p, RedesignProposal) and (issue_id is None or p.issue_ref.id == issue_id)
        ]
        found.sort(key=lambda p: (p.created_at, p.id))
        return [self._view(user_id, project_id, p) for p in found]

    # ---- 內部 ----
    def _require_human_member(self, user_id: str, project_id: str) -> None:
        self._access.require_member(user_id, project_id)
        if user_id.startswith("module:"):
            raise PermissionDenied("提交與核可只接受人為操作者")

    def _get_proposal(self, user_id: str, project_id: str, proposal_id: str) -> RedesignProposal:
        obj = self._objects.get(user_id, project_id, proposal_id)
        if not isinstance(obj, RedesignProposal):
            raise NotFound("找不到物件")
        return obj

    def _view(self, user_id: str, project_id: str, proposal: RedesignProposal) -> ProposalView:
        state = self._decisions.approval_state(user_id, project_id, proposal.ref)
        decision = (
            self._objects.resolve_as(user_id, project_id, state.decision_ref, Decision)
            if state.decision_ref is not None
            else None
        )
        latest = self._objects.get(user_id, project_id, proposal.id)
        return ProposalView(
            proposal=proposal,
            status=state.status,
            retest_ready=rules.retest_ready(state.approved, latest.version == proposal.version),
            decision=decision,
        )
