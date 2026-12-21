"""人工決策紀錄與舊版核可阻擋（FR-CORE-06、07；CORE 草案 §3.6）。

- 決策是獨立紀錄，寫入後固定；改判＝新增另一筆。
- 核可只對被核可的那個版本有效：對象不是最新版就拒絕（StaleVersion）。
- approval_state 由「對該版本的最新一筆核可決策」推得，不改被核可的物件
  （改物件＝新版本，就不再是被核可的那一版）。
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from .access import AccessService
from .contracts import ApprovalStatus, Decision, DecisionType, Ref
from .errors import ReferenceNotFound, StaleVersion
from .ports import Repository
from .versioning import ObjectService


@dataclass(frozen=True)
class ApprovalState:
    status: ApprovalStatus
    decision_ref: Ref | None = None

    @property
    def approved(self) -> bool:
        return self.status == ApprovalStatus.approved


class DecisionService:
    def __init__(
        self,
        repo: Repository,
        access: AccessService,
        objects: ObjectService,
        clock: Callable[[], datetime],
    ) -> None:
        self._repo = repo
        self._access = access
        self._objects = objects
        self._clock = clock

    def record_decision(
        self,
        user_id: str,
        project_id: str,
        decision_type: DecisionType,
        target_ref: Ref,
        outcome: str,
        *,
        reason: str | None = None,
        evidence_ids: list[Ref] | None = None,
        idempotency_key: str | None,
    ) -> tuple[Decision, bool]:
        """操作者由介面層解出（不由 payload 自填）。回傳 (決策, reused)。

        冪等屬建立層（Idempotency-Key），不以「同操作者＋同對象」判重，
        否則會擋掉正當的改判（先核可、後駁回）。
        """
        self._access.require_member(user_id, project_id)
        target = self._repo.get(project_id, target_ref.id)
        if target is None or self._repo.get(project_id, target_ref.id, target_ref.version) is None:
            raise ReferenceNotFound(f"決策對象不存在：{target_ref.key()}", param=["target_ref"])
        if target.version != target_ref.version:
            raise StaleVersion(
                f"{target_ref.key()} 已被新版取代（最新為 v{target.version}）；"
                "核可只對被核可的版本有效，新版需重新核可"
            )
        return self._objects.create_v1(
            user_id, Decision, project_id, idempotency_key,
            decision_type=decision_type, target_ref=target_ref, outcome=outcome,
            reason=reason, evidence_ids=evidence_ids or [],
            decided_by=user_id, decided_at=self._clock(),
        )

    def list_decisions(
        self, user_id: str, project_id: str, target_id: str | None = None
    ) -> list[Decision]:
        """查某專案（或某對象）的決策紀錄，新到舊。"""
        self._access.require_member(user_id, project_id)
        found = [
            d for d in self._repo.list_latest(project_id, Decision.object_kind)
            if isinstance(d, Decision) and (target_id is None or d.target_ref.id == target_id)
        ]
        return sorted(found, key=lambda d: d.decided_at, reverse=True)

    def approval_state(self, user_id: str, project_id: str, ref: Ref) -> ApprovalState:
        """該「版本」的核可狀態（推算值，ADR-004 T38）。

        取 decision_type=approval 且 target_ref 等於該 (id, version) 的**最新一筆**決策：
        approved → 已核可；rejected → 已退回；沒有 → 待核可。先核可、後退回回傳退回。
        舊版的核可不適用新版：只比對完全相同的 ref。
        """
        matching = [
            d for d in self.list_decisions(user_id, project_id, ref.id)
            if d.decision_type == DecisionType.approval and d.target_ref == ref
        ]
        if not matching:
            return ApprovalState(ApprovalStatus.pending_approval)
        latest = matching[0]  # list_decisions 已依 decided_at 新到舊
        status = (
            ApprovalStatus.approved if latest.outcome == "approved" else ApprovalStatus.rejected
        )
        return ApprovalState(status, latest.ref)
