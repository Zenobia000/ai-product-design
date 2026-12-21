"""不可變寫入、預期前版檢查、引用完整性（FR-CORE-05、FR-CORE-03；CORE 草案 §3.3）。"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import datetime
from typing import Any, TypeVar

from pydantic import ValidationError

from .access import AccessService
from .contracts import Envelope, Ref, Run
from .errors import (
    InvalidState,
    NotFound,
    ReferenceNotFound,
    StaleVersion,
    ValidationFailed,
    VersionConflict,
)
from .idempotency import creation_scope, node_key, payload_hash
from .ports import Repository

T = TypeVar("T", bound=Envelope)

# 建立時由系統產生、不納入「內容是否相同」的欄位
_GENERATED = {"id", "created_at", "version", "prev_version", "idempotency_key", "created_by"}
# 信封欄位：由系統管理。sensitivity 是使用者可設的資料標籤，所以不在內。
_RESERVED = set(Envelope.model_fields) - {"sensitivity"}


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
        idempotency_key: str | None,
        *,
        computed: Mapping[str, Any] | None = None,
        **fields: Any,
    ) -> tuple[T, bool]:
        """使用者建立物件。回傳 (物件, reused)。

        一律要帶 Idempotency-Key（建立層，使用者決定）；沒帶丟 ValidationFailed。
        fields 不得含信封欄位（id、version、project_id、created_by…），那些由系統填；
        也不得含該模型的 system_fields（例如 Evidence.usable）：那是模組算出來的結果，
        只能經 `computed=` 傳入（core 認可的計算結果入口，ADR-004 A.1）。
        """
        self._access.require_member(user_id, project_id)
        if not idempotency_key:
            raise ValidationFailed("缺少 Idempotency-Key", param=["Idempotency-Key"])
        return self._create(
            user_id, model, project_id, idempotency_key, self._merge(model, fields, computed)
        )

    def create_v1_by_module(
        self,
        module: str,
        model: type[T],
        project_id: str,
        *,
        via_run: str,
        node_id: str,
        round_no: int = 1,
        computed: Mapping[str, Any] | None = None,
        **fields: Any,
    ) -> tuple[T, bool]:
        """模組（Worker 任務）建立結果物件，created_by 為 module:<代號>。

        不經成員檢查（呼叫者是已受理的 run 的處理器），也不要求 client 鍵；
        判重用「節點層」鍵 via_run（產生它的 run）＋node_id＋輪次（ADR-004 規則 6），不借用建立層。
        處理器被中斷後重跑時，先用 node_result() 找既有結果，再決定要不要重新呼叫模型。
        """
        key = node_key(via_run, node_id, round_no)
        return self._create(
            f"module:{module}", model, project_id, key, self._merge(model, fields, computed)
        )

    def node_result(
        self,
        module: str,
        model: type[T],
        project_id: str,
        *,
        via_run: str,
        node_id: str,
        round_no: int = 1,
    ) -> T | None:
        """該節點是否已有結果（中斷後重跑時用，避免重複呼叫模型與重複寫入）。"""
        key = node_key(via_run, node_id, round_no)
        scope = creation_scope(project_id, f"module:{module}", model.object_kind, key)
        found = self._repo.find_created(scope)
        return found if isinstance(found, model) else None

    def existing_by_key(
        self, user_id: str, model: type[T], project_id: str, idempotency_key: str
    ) -> T | None:
        """這個建立層鍵是否已建立過物件（先查冪等、再查其他規則時用）。"""
        scope = creation_scope(project_id, user_id, model.object_kind, idempotency_key)
        found = self._repo.find_created(scope)
        return found if isinstance(found, model) else None

    def _create(
        self,
        actor: str,
        model: type[T],
        project_id: str,
        idempotency_key: str,
        fields: dict[str, Any],
    ) -> tuple[T, bool]:
        self._reject_reserved(fields.keys())
        obj_id = self._new_id(model.object_kind)
        candidate = self._build(
            model, id=obj_id, version=1, project_id=project_id, created_by=actor,
            idempotency_key=idempotency_key, **fields,
        )
        self._check_refs(candidate)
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
        *,
        computed: Mapping[str, Any] | None = None,
        **changes: Any,
    ) -> Envelope:
        """寫入層：預期前版不是最新就拒絕（StaleVersion）；每次儲存都產生新版本。

        changes 只能是內容欄位，不得含信封欄位（id、project_id、schema_version、review_flag…）
        或系統產生的欄位；含了就丟 ValidationFailed。
        模組自己推算的欄位（例如 TestPlan.completeness）由模組重新計算後再傳進來，
        這裡不替它重算。
        同一個儲存請求重送（前一次其實已成功）時，回傳既有的新版本，不丟 StaleVersion。
        """
        self._access.require_member(user_id, project_id)
        self._reject_reserved(changes.keys())
        latest = self._repo.get(project_id, obj_id)
        if latest is None:
            raise NotFound("找不到物件")
        changes = self._merge(type(latest), changes, computed)
        if not latest.allow_new_version:
            raise InvalidState(f"{latest.object_kind} 寫入後固定，不可產生新版本")
        if latest.version != expected_prev_version:
            resent = self._same_save_already_applied(user_id, latest, expected_prev_version, changes)
            if resent is not None:
                return resent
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
        try:
            self._repo.append_version(new)
        except VersionConflict as exc:  # 同時有人存了同一版
            raise StaleVersion(f"{obj_id} 已被同時更新，請重新讀取後再存") from exc
        return new

    def _same_save_already_applied(
        self, user_id: str, latest: Envelope, expected_prev_version: int, changes: dict[str, Any]
    ) -> Envelope | None:
        if latest.prev_version != expected_prev_version or latest.created_by != user_id:
            return None
        prev = self._repo.get(latest.project_id, latest.id, expected_prev_version)
        if prev is None:
            return None
        data = prev.model_dump()
        data.update(changes)
        data.update({k: getattr(latest, k) for k in _GENERATED | _RESERVED if hasattr(latest, k)})
        try:
            candidate = type(latest).model_validate(data)
        except ValidationError:
            return None
        skip = _GENERATED | _RESERVED | set(latest.idempotency_exclude)
        same = candidate.model_dump(mode="json", exclude=skip) == latest.model_dump(
            mode="json", exclude=skip
        )
        return latest if same else None

    @staticmethod
    def _merge(
        model: type[Envelope], fields: Mapping[str, Any], computed: Mapping[str, Any] | None
    ) -> dict[str, Any]:
        """一般欄位與「計算結果」分開收：system_fields 只能走 computed，computed 只收 system_fields。"""
        only = set(model.system_only_fields)
        touched = sorted((set(fields) | set(computed or {})) & only)
        if touched:
            raise ValidationFailed(
                "這些欄位只能由系統事件寫入（例如撤回走撤回流程），任何呼叫者都不能填：" + "、".join(touched),
                param=touched,
            )
        system = set(model.system_fields)
        direct = sorted(set(fields) & system)
        if direct:
            raise ValidationFailed(
                "這些欄位由系統計算，不得直接填寫（模組請用 computed=）：" + "、".join(direct),
                param=direct,
            )
        extra = sorted(set(computed or {}) - system)
        if extra:
            raise ValidationFailed(
                f"computed 只收 {model.object_kind} 的系統計算欄位，多了：" + "、".join(extra),
                param=extra,
            )
        return {**fields, **(computed or {})}

    def system_version(
        self, project_id: str, obj_id: str, expected_prev_version: int, **changes: Any
    ) -> Envelope:
        """core 內部的系統寫入路徑（撤回的 `retracted`、`review_flag` 等）。

        **只給 core 自己的服務（例如 CORE-4 的撤回）使用，modules 不得呼叫**
        （tests/unit/test_system_fields.py 會掃 modules 擋下）。不經成員檢查；
        仍然只新增版本、要帶預期前版、引用完整性照查；只能改該模型的系統欄位與 `review_flag`，
        所以內容固定的種類（Decision、Round）也能寫狀態版本，內容本身不會變。
        """
        latest = self._repo.get(project_id, obj_id)
        if latest is None:
            raise NotFound("找不到物件")
        # 內容固定的種類（Decision、Round）仍可寫「狀態版本」：只動系統欄位與 review_flag，
        # 內容不變（ADR-004 D2：撤回採新增狀態版本，原紀錄不動）。
        if latest.version != expected_prev_version:
            raise StaleVersion(
                f"預期前版 {expected_prev_version} 不是最新版（目前為 {latest.version}）"
            )
        allowed = set(latest.system_fields) | set(latest.system_only_fields) | {"review_flag"}
        bad = sorted(set(changes) - allowed)
        if bad:
            raise ValidationFailed("系統寫入只能改系統欄位：" + "、".join(bad), param=bad)
        data = latest.model_dump()
        data.update(changes)
        # 狀態版本不重新署名：內容的作者與時間沿用原版（判定的 judged_by／judged_at、決策的
        # created_by 都不能變成 module:core——那會被「只能由人寫」的契約擋下，也會讓畫面顯示錯的判定人）。
        # 誰在什麼時候標了待複核／撤回，看 RetractionRecord（操作者、時間、受影響的新版本）。
        data.update(
            version=latest.version + 1, prev_version=latest.version,
            created_by=latest.created_by, created_at=latest.created_at, idempotency_key=None,
        )
        new = self._build(type(latest), **data)
        self._check_refs(new)
        try:
            self._repo.append_version(new)
        except VersionConflict as exc:
            raise StaleVersion(f"{obj_id} 已被同時更新，請重新讀取後再存") from exc
        return new

    @staticmethod
    def _reject_reserved(names: Any) -> None:
        bad = sorted(set(names) & (_RESERVED | _GENERATED))
        if bad:
            raise ValidationFailed("不得填寫系統欄位：" + "、".join(bad), param=bad)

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

    def resolve_as(
        self,
        user_id: str,
        project_id: str,
        ref: Ref,
        model: type[T],
        predicate: Callable[[T], bool] | None = None,
    ) -> T:
        """依 Ref 取物件並確認型別（與可選條件）。

        不存在、型別不符、不在本專案、predicate 為 False 一律丟 ReferenceNotFound（param 帶 ref）。
        模組不要自己 isinstance／手寫 repo.get，統一用這個。
        """
        self._access.require_member(user_id, project_id)
        obj = self._repo.get(project_id, ref.id, ref.version)
        if not isinstance(obj, model) or (predicate is not None and not predicate(obj)):
            raise ReferenceNotFound(f"引用不存在或不符：{ref.key()}", param=[ref.key()])
        return obj

    def read_run_input(self, run: Run, ref: Ref, model: type[T]) -> T:
        """Worker 處理器讀這個 run 的輸入物件（沒有使用者身分）。

        只允許讀 run.input_refs 裡的 ref，而且物件屬於 run.project_id；唯讀。
        不做成員檢查：受理時（create_run）已經檢查過成員。
        不在 input_refs 內、不存在、型別不符一律 ReferenceNotFound——處理器讀不到 run 輸入以外的東西。
        """
        if ref not in run.input_refs:
            raise ReferenceNotFound(f"不是這個 run 的輸入：{ref.key()}", param=[ref.key()])
        obj = self._repo.get(run.project_id, ref.id, ref.version)
        if not isinstance(obj, model):
            raise ReferenceNotFound(f"輸入物件不存在或型別不符：{ref.key()}", param=[ref.key()])
        return obj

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
