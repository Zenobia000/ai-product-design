"""不可變寫入、預期前版檢查、引用完整性（FR-CORE-05、FR-CORE-03；CORE 草案 §3.3）。"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import Any, TypeVar

from pydantic import ValidationError

from .access import AccessService
from .contracts import Envelope, Ref
from .errors import InvalidState, NotFound, ReferenceNotFound, StaleVersion, ValidationFailed
from .idempotency import creation_scope, payload_hash
from .ports import Repository

T = TypeVar("T", bound=Envelope)

# 建立時由系統產生、不納入「內容是否相同」的欄位
_GENERATED = {"id", "created_at", "version", "prev_version", "idempotency_key", "created_by"}


class ObjectService:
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

    # ---- 建立 v1 ----
    def create_v1(
        self,
        user_id: str,
        model: type[T],
        project_id: str,
        idempotency_key: str | None = None,
        **fields: Any,
    ) -> tuple[T, bool]:
        """使用者建立物件。回傳 (物件, reused)。

        未帶 idempotency_key 時不判重（建立層「未帶鍵」行為待確認）。
        """
        self._access.require_member(user_id, project_id)
        return self._create(user_id, model, project_id, idempotency_key, fields)

    def create_v1_by_module(
        self,
        module: str,
        model: type[T],
        project_id: str,
        idempotency_key: str,
        **fields: Any,
    ) -> tuple[T, bool]:
        """模組（Worker 任務）建立結果物件，created_by 為 module:<代號>。

        不經成員檢查：呼叫者是已受理的 run 的處理器；必須帶冪等鍵（建議 f"{run_id}:result"）。
        """
        return self._create(f"module:{module}", model, project_id, idempotency_key, fields)

    def _create(
        self,
        actor: str,
        model: type[T],
        project_id: str,
        idempotency_key: str | None,
        fields: dict[str, Any],
    ) -> tuple[T, bool]:
        obj_id = self._new_id(model.object_kind)
        candidate = self._build(
            model, id=obj_id, version=1, project_id=project_id, created_by=actor,
            idempotency_key=idempotency_key, **fields,
        )
        self._check_refs(candidate)
        if idempotency_key is None:
            self._repo.append_version(candidate)
            return candidate, False
        scope = creation_scope(project_id, actor, model.object_kind, idempotency_key)
        content = candidate.model_dump(
            mode="json", exclude=_GENERATED | set(model.idempotency_exclude)
        )
        stored, reused = self._repo.create_once(scope, payload_hash(content), lambda: candidate)
        return stored, reused  # type: ignore[return-value]

    # ---- 新版本 ----
    def new_version(
        self,
        user_id: str,
        project_id: str,
        obj_id: str,
        expected_prev_version: int,
        **changes: Any,
    ) -> Envelope:
        """寫入層：預期前版不是最新就拒絕（StaleVersion）；每次儲存都產生新版本。"""
        self._access.require_member(user_id, project_id)
        latest = self._repo.get(project_id, obj_id)
        if latest is None:
            raise NotFound("找不到物件")
        if not latest.allow_new_version:
            raise InvalidState(f"{latest.object_kind} 寫入後固定，不可產生新版本")
        if latest.version != expected_prev_version:
            raise StaleVersion(
                f"預期前版 {expected_prev_version} 不是最新版（目前為 {latest.version}）"
            )
        data = latest.model_dump()
        data.update(changes)
        data.update(
            version=latest.version + 1,
            prev_version=latest.version,
            created_by=user_id,
            created_at=self._clock(),
            idempotency_key=None,
        )
        new = self._build(type(latest), **data)
        self._check_refs(new)
        self._repo.append_version(new)
        return new

    # ---- 讀取 ----
    def get(
        self, user_id: str, project_id: str, obj_id: str, version: int | None = None
    ) -> Envelope:
        self._access.require_member(user_id, project_id)
        obj = self._repo.get(project_id, obj_id, version)
        if obj is None:
            raise NotFound("找不到物件")
        return obj

    def list_latest(self, user_id: str, project_id: str, kind: str | None = None) -> list[Envelope]:
        self._access.require_member(user_id, project_id)
        return self._repo.list_latest(project_id, kind)

    def list_versions(self, user_id: str, project_id: str, obj_id: str) -> list[Envelope]:
        self._access.require_member(user_id, project_id)
        return self._repo.list_versions(project_id, obj_id)

    def resolve(self, user_id: str, project_id: str, ref: Ref) -> Envelope:
        """沿 Ref 回查（血緣走查的一步）。"""
        return self.get(user_id, project_id, ref.id, ref.version)

    # ---- 內部 ----
    def _build(self, model: type[T], **data: Any) -> T:
        data.setdefault("created_at", self._clock())
        try:
            return model.model_validate(data)
        except ValidationError as exc:
            params = sorted({".".join(str(p) for p in e["loc"]) for e in exc.errors()})
            raise ValidationFailed("欄位驗證失敗：" + "、".join(params), param=params) from exc

    def _check_refs(self, obj: Envelope) -> None:
        """引用完整性：引用的物件與版本必須存在於同一專案（ADR-004 §4）。"""
        if not obj.check_refs_in_project:
            return
        missing = [
            r.key() for r in obj.refs() if self._repo.get(obj.project_id, r.id, r.version) is None
        ]
        if missing:
            raise ReferenceNotFound("引用的物件不存在：" + "、".join(missing), param=missing)
