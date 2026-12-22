"""專案隔離（FR-CORE-01、02）。demo 不分角色：專案成員可讀、寫、匯出；非成員一律不可。

匯出沒有獨立的授權開關（使用者 2026-12-21 決定）：「未授權匯出」＝他案成員，已被專案隔離涵蓋。
"""

from __future__ import annotations

from .contracts import ProjectMember
from .errors import NotFound
from .ports import Repository


class AccessService:
    def __init__(self, repo: Repository) -> None:
        self._repo = repo

    def require_member(self, user_id: str, project_id: str) -> ProjectMember:
        """非成員與專案不存在回應相同（NotFound），不洩漏存在與否。"""
        member = self._repo.get_member(project_id, user_id)
        if member is None:
            raise NotFound("找不到專案")
        return member

    def require_export(self, user_id: str, project_id: str) -> ProjectMember:
        """匯出前檢查（FR-CORE-02）：專案成員可匯出，非成員被拒（回應同「不存在」）。"""
        return self.require_member(user_id, project_id)
