"""建立專案與專案清單（CORE 正式範圍，CORE 草案 §3.13）。"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime

from pydantic import ValidationError

from .access import AccessService
from .contracts import Project, ProjectMember, ProjectPath
from .errors import ValidationFailed
from .idempotency import creation_scope, payload_hash
from .ports import Repository


class ProjectService:
    def __init__(
        self,
        repo: Repository,
        access: AccessService,
        clock: Callable[[], datetime],
        new_id: Callable[[str], str],
    ) -> None:
        self._repo = repo
        self._access = access
        self._clock = clock
        self._new_id = new_id

    def create_project(
        self,
        user_id: str,
        name: str,
        path: ProjectPath,
        idempotency_key: str | None = None,
    ) -> tuple[Project, bool]:
        """建立者成為專案成員（demo 不分角色）。專案的 id 即 project_id。"""
        pid = self._new_id("project")
        try:
            project = Project(
                id=pid, version=1, project_id=pid, created_by=user_id,
                created_at=self._clock(), idempotency_key=idempotency_key,
                path=path, name=name,
            )
        except ValidationError as exc:
            params = sorted({".".join(str(p) for p in e["loc"]) for e in exc.errors()})
            raise ValidationFailed("欄位驗證失敗：" + "、".join(params), param=params) from exc
        if idempotency_key is None:
            self._repo.append_version(project)
            reused = False
            stored = project
        else:
            scope = creation_scope(None, user_id, Project.object_kind, idempotency_key)
            content = {"name": name, "path": str(path)}
            stored, reused = self._repo.create_once(scope, payload_hash(content), lambda: project)
        if not reused:
            self._repo.add_member(ProjectMember(project_id=stored.id, user_id=user_id))
        return stored, reused  # type: ignore[return-value]

    def list_projects(self, user_id: str, path: ProjectPath | None = None) -> list[Project]:
        """只回傳呼叫者所屬專案的最新版。"""
        out: list[Project] = []
        for pid in self._repo.project_ids_of(user_id):
            latest = self._repo.get(pid, pid)
            if isinstance(latest, Project) and (path is None or latest.path == path):
                out.append(latest)
        return out
