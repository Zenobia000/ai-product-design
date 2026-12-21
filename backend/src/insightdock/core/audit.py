"""操作紀錄：被拒絕的請求一律寫入，並提供合併成一份時間序的 list_audit_records（M1、NFR-CORE-05）。

來源：
- 被拒絕（4xx）或格式錯誤的請求：本檔寫入（只存操作者、時間、操作、錯誤碼、欄位名；不存內容與訊息）。
- 決策、匯出（含被拒的）、撤回：各自已有紀錄，這裡讀出來合併，不重複寫。
成功的一般寫入（建立物件、新增版本）本身就是帶操作者與時間的版本，不另寫操作紀錄。

寫入範圍：只在專案存在時寫（沒有可歸屬的專案就不寫）；沒有 project_id 的路徑（如 /runs/{id}）暫不寫；
匯出路徑不重複寫（ExportRecord 已記）。非成員的被拒嘗試也會寫在該專案底下，成員可查（回應仍同「不存在」）。
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime

from .access import AccessService
from .contracts import (
    AuditEntry,
    AuditKind,
    AuditRecord,
    Decision,
    Project,
)
from .ports import Repository


class AuditService:
    def __init__(
        self, repo: Repository, access: AccessService, clock: Callable[[], datetime]
    ) -> None:
        self._repo = repo
        self._access = access
        self._clock = clock

    def record_rejected(
        self,
        project_id: str | None,
        actor_id: str | None,
        operation: str,
        code: str,
        params: list[str] | None = None,
    ) -> bool:
        """寫一筆被拒絕請求的紀錄。回傳是否有寫（專案不存在或沒有操作者就不寫）。"""
        if not project_id or not actor_id:
            return False
        if not isinstance(self._repo.get(project_id, project_id), Project):
            return False
        self._repo.add_audit(
            AuditRecord(
                project_id=project_id, at=self._clock(), actor_id=actor_id, operation=operation,
                code=code, params=list(params or []),
            )
        )
        return True

    def list_audit_records(
        self,
        user_id: str,
        project_id: str,
        *,
        actor_id: str | None = None,
        kind: AuditKind | None = None,
        limit: int = 200,
    ) -> list[AuditEntry]:
        """專案的操作紀錄（新到舊）。非成員一律 not_found。"""
        self._access.require_member(user_id, project_id)
        entries: list[AuditEntry] = []
        for r in self._repo.list_audit(project_id):
            entries.append(AuditEntry(
                at=r.at, actor_id=r.actor_id, kind=AuditKind.rejected_request, outcome="rejected",
                code=r.code, detail=[r.operation, *r.params],
            ))
        for obj in self._repo.list_latest(project_id, Decision.object_kind):
            if isinstance(obj, Decision):
                entries.append(AuditEntry(
                    at=obj.decided_at, actor_id=obj.decided_by, kind=AuditKind.decision,
                    outcome=obj.outcome, target_ref=obj.target_ref, detail=[str(obj.decision_type)],
                ))
        for e in self._repo.list_exports(project_id):
            entries.append(AuditEntry(
                at=e.at, actor_id=e.actor_id, kind=AuditKind.export, outcome=e.outcome.value,
                target_ref=e.target_ref, code=e.reason, detail=[e.format.value],
            ))
        for t in self._repo.list_retractions(project_id):
            entries.append(AuditEntry(
                at=t.at, actor_id=t.actor_id, kind=AuditKind.retraction, outcome="retracted",
                target_ref=t.evidence_ref, detail=[r.key() for r in t.affected_refs],
            ))
        if actor_id is not None:
            entries = [e for e in entries if e.actor_id == actor_id]
        if kind is not None:
            entries = [e for e in entries if e.kind == kind]
        entries.sort(key=lambda e: e.at, reverse=True)
        return entries[:limit]
