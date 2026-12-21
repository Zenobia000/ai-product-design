"""證據撤回（FR-CORE-15；CORE 草案 §3.11）。

行為：撤回證據 → 證據寫一個 `retracted=True` 的新版本；所有引用它的結論（最新版）寫一個
`review_flag=pending_review` 的新版本；留一筆撤回紀錄（操作者、時間、受影響的結論）。
全部走 core 內部的 `system_version`（不對模組開放）；原版本與內容不動（ADR-004 D2：新增狀態版本）。
撤回政策（保存期限、誰可以撤回、已交付文件如何更新）demo 不做（B5）：專案成員即可撤回。

可重入：撤回做到一半（例如寫完證據、還沒標完結論）被中斷，再撤回一次會把剩下的補完，
撤回紀錄一個證據物件只會有一筆（資料庫約束）。
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime

from .access import AccessService
from .contracts import Envelope, Evidence, Ref, RetractionRecord, ReviewFlag
from .errors import ReferenceNotFound
from .ports import Repository
from .versioning import ObjectService


def references_to(repo: Repository, project_id: str, evidence_id: str) -> list[Envelope]:
    """專案內（各物件最新版）引用了這個證據物件的結論。證據本身不算。"""
    return [
        obj for obj in repo.list_latest(project_id)
        if obj.id != evidence_id and any(r.id == evidence_id for r in obj.refs())
    ]


class RetractionService:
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

    def withdraw(
        self, user_id: str, project_id: str, evidence_ref: Ref, reason: str | None = None
    ) -> tuple[RetractionRecord, bool]:
        """回傳 (撤回紀錄, reused)。evidence_ref 是使用者看到的那一版；不是最新版 → StaleVersion。"""
        self._access.require_member(user_id, project_id)
        latest = self._repo.get(project_id, evidence_ref.id)
        if not isinstance(latest, Evidence):
            raise ReferenceNotFound(f"不是證據：{evidence_ref.key()}", param=[evidence_ref.key()])
        if not latest.retracted:
            self._objects.system_version(
                project_id, latest.id, evidence_ref.version, retracted=True
            )
        affected: list[Ref] = []
        for obj in references_to(self._repo, project_id, latest.id):
            if obj.review_flag != ReviewFlag.pending_review:
                obj = self._objects.system_version(
                    project_id, obj.id, obj.version, review_flag=ReviewFlag.pending_review
                )
            affected.append(obj.ref)
        return self._repo.add_retraction_once(
            project_id, latest.id,
            lambda: RetractionRecord(
                project_id=project_id, evidence_ref=evidence_ref, affected_refs=affected,
                actor_id=user_id, at=self._clock(), reason=reason,
            ),
        )

    def list_retractions(self, user_id: str, project_id: str) -> list[RetractionRecord]:
        self._access.require_member(user_id, project_id)
        return self._repo.list_retractions(project_id)
