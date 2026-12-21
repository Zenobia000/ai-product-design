"""專案隔離與匯出授權（FR-CORE-01、02）。demo 不分角色：成員即可讀寫。"""

from __future__ import annotations

from .contracts import ProjectMember
from .errors import NotFound, PermissionDenied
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
        """證據匯出授權獨立於成員身分（FR-CORE-02）。"""
        member = self.require_member(user_id, project_id)
        if not member.can_export_evidence:
            raise PermissionDenied("沒有證據匯出授權")
        return member
