"""匯出前檢查與匯出紀錄（FR-CORE-02；CORE 草案 §3.10）。

demo 不分角色、沒有匯出授權開關：專案成員可匯出、非成員被拒。被拒的嘗試也寫紀錄。
匯出檔案本身屬 DLVR，這裡只做檢查並留下紀錄。
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime

from .contracts import ExportFormat, ExportOutcome, ExportRecord, Project, Ref
from .errors import NotFound, ReferenceNotFound, ValidationFailed
from .idempotency import payload_hash
from .ports import Repository


class ExportService:
    def __init__(self, repo: Repository, clock: Callable[[], datetime]) -> None:
        self._repo = repo
        self._clock = clock

    def request_export(
        self,
        user_id: str,
        project_id: str,
        target_ref: Ref,
        fmt: ExportFormat,
        idempotency_key: str | None,
    ) -> tuple[ExportRecord, bool]:
        """成功回傳 (紀錄, reused)。

        順序（H1）：先驗成員、再查冪等。冪等鍵的作用域是「專案＋操作者＋鍵」並比對內容雜湊：
        - 非成員永遠不會碰到別人的紀錄：寫一筆自己的 denied 紀錄後丟 NotFound（回應同「不存在」）。
        - 同一位成員同鍵同內容 → 回原紀錄；同鍵不同內容 → VersionConflict。
        - 成員對不存在的對象匯出 → 寫 denied（reason=reference_not_found）後丟 ReferenceNotFound。
        """
        if not idempotency_key:
            raise ValidationFailed("缺少 Idempotency-Key", param=["Idempotency-Key"])
        if not isinstance(self._repo.get(project_id, project_id), Project):
            raise NotFound("找不到專案")  # 專案不存在：沒有可歸屬的紀錄
        is_member = self._repo.get_member(project_id, user_id) is not None
        target_exists = (
            is_member and self._repo.get(project_id, target_ref.id, target_ref.version) is not None
        )
        if not is_member:
            outcome, reason = ExportOutcome.denied, "not_member"
        elif not target_exists:
            outcome, reason = ExportOutcome.denied, "reference_not_found"
        else:
            outcome, reason = ExportOutcome.success, None
        scope = f"{project_id}|{user_id}|{idempotency_key}"
        content = payload_hash({"target": target_ref.key(), "format": fmt.value})
        record, reused = self._repo.add_export_once(
            project_id, scope, content,
            lambda: ExportRecord(
                project_id=project_id, target_ref=target_ref, format=fmt, outcome=outcome,
                reason=reason, actor_id=user_id, at=self._clock(), idempotency_key=idempotency_key,
            ),
        )
        if record.outcome == ExportOutcome.denied:
            if record.reason == "reference_not_found":
                raise ReferenceNotFound(f"匯出對象不存在：{target_ref.key()}", param=["target_ref"])
            raise NotFound("找不到專案")
        return record, reused

    def list_exports(self, user_id: str, project_id: str) -> list[ExportRecord]:
        if self._repo.get_member(project_id, user_id) is None:
            raise NotFound("找不到專案")
        return self._repo.list_exports(project_id)
