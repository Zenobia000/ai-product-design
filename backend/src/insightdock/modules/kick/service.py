"""KICK 用例：建立 0→1 專案並登錄研究設定、補登錄、編輯、查詢（KICK-1，含資料缺口與草稿）。

- 研究設定七項都可以缺；缺的記成資料缺口，不擋儲存（FR-KICK-08、09）。
- 判定條件由研究員寫、研究員確認（人工把關點）；沒確認不得是 ready（FR-KICK-05）。
- `gaps`、確認人與時間、專案狀態由系統算，使用者不能直接填。
- 每次儲存都產生新版本；編輯後確認失效，要重新確認（PM 暫定，KICK 草案 Q5）。
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime

from insightdock.core.access import AccessService
from insightdock.core.contracts import (
    KickoffSetup,
    Project,
    ProjectPath,
    ProjectStatus,
    PrototypeVersion,
)
from insightdock.core.errors import InvalidState, NotFound, PermissionDenied, ValidationFailed
from insightdock.core.projects import ProjectService
from insightdock.core.versioning import ObjectService

from . import rules
from .errors import KickProjectHasPrototype


@dataclass(frozen=True)
class SetupInput:
    """研究員填的七項。缺省或空＝資料缺口。"""

    segment: str | None = None
    problem: str | None = None
    alternatives: list[str] = field(default_factory=list)
    need_hypotheses: list[str] = field(default_factory=list)
    business_hypotheses: list[str] = field(default_factory=list)
    method: str | None = None
    decision_criteria: str | None = None

    def values(self) -> dict:
        """契約欄位值；None 一律換成空字串（缺漏由 gaps 表達，不存 null）。"""
        return {
            "segment": self.segment or "",
            "problem": self.problem or "",
            "alternatives": list(self.alternatives),
            "need_hypotheses": list(self.need_hypotheses),
            "business_hypotheses": list(self.business_hypotheses),
            "method": self.method or "",
            "decision_criteria": self.decision_criteria or "",
        }


@dataclass(frozen=True)
class KickView:
    project: Project
    setup: KickoffSetup


class KickService:
    def __init__(
        self,
        objects: ObjectService,
        access: AccessService,
        projects: ProjectService,
        clock: Callable[[], datetime],
    ) -> None:
        self._objects = objects
        self._access = access
        self._projects = projects
        self._clock = clock

    # ---- 建立 ----
    def create_project(
        self,
        user_id: str,
        name: str,
        setup: SetupInput,
        criteria_confirmed: bool,
        idempotency_key: str | None,
    ) -> tuple[KickView, bool]:
        """建立 0→1 專案並登錄研究設定。回傳 (專案與設定, reused)。

        先檢查輸入，再建專案，避免輸入有問題卻留下空專案。
        """
        if user_id.startswith("module:"):
            raise PermissionDenied("0→1 專案只接受人為操作者")
        self._check_confirmable(setup, criteria_confirmed)
        project, _ = self._projects.create_project(
            user_id, name, ProjectPath.zero_to_one, idempotency_key
        )
        # 重複送出時專案已存在：設定仍走同一個建立層鍵，同內容回傳既有、不同內容回 version_conflict；
        # 上次只建了專案、設定沒寫成功時，這次會補寫設定
        return self.register_setup(
            user_id, project.id, setup, criteria_confirmed, idempotency_key
        )

    def register_setup(
        self,
        user_id: str,
        project_id: str,
        setup: SetupInput,
        criteria_confirmed: bool,
        idempotency_key: str | None,
    ) -> tuple[KickView, bool]:
        """替既有的 0→1 專案登錄研究設定（一個專案只有一份，修改走編輯）。

        已有原型版本的專案拒絕（暫定，PM 指示）。
        """
        self._require_human_member(user_id, project_id)
        project = self._project(user_id, project_id)
        if project.path != ProjectPath.zero_to_one:
            raise ValidationFailed("只有 0→1 專案可以登錄研究設定", param=["path"])
        self._check_confirmable(setup, criteria_confirmed)
        already = (
            idempotency_key is not None
            and self._objects.existing_by_key(user_id, KickoffSetup, project_id, idempotency_key)
            is not None
        )
        if not already:  # 同鍵重送要回傳既有設定，不受下面兩條檢查影響
            if self._objects.list_latest(user_id, project_id, PrototypeVersion.object_kind):
                raise KickProjectHasPrototype("這個專案已有原型版本，不能登錄 0→1 研究設定")
            if self._objects.list_latest(user_id, project_id, KickoffSetup.object_kind):
                raise InvalidState("這個專案已有研究設定；要修改請走編輯（寫新版本）")
        values = setup.values()
        gaps = rules.missing_kickoff_fields(values)
        confirm = self._confirmation(user_id, criteria_confirmed)
        created, reused = self._objects.create_v1(
            user_id, KickoffSetup, project_id, idempotency_key, computed={"gaps": gaps, **confirm},
            **values,
        )
        if not reused:
            self._sync_status(user_id, project_id, created)
        return self._view(user_id, project_id), reused

    # ---- 編輯 ----
    def edit_setup(
        self,
        user_id: str,
        project_id: str,
        expected_prev_version: int,
        setup: SetupInput,
        criteria_confirmed: bool,
    ) -> KickView:
        """寫研究設定的新版本（補齊缺口、修改內容）。

        七項以送來的為準（缺省＝空）。編輯後確認失效：要重新勾確認才算確認。
        前版不是最新版回 stale_version。
        """
        self._require_human_member(user_id, project_id)
        current = self._setup(user_id, project_id)
        self._check_confirmable(setup, criteria_confirmed)
        values = setup.values()
        new = self._objects.new_version(
            user_id, project_id, current.id, expected_prev_version,
            computed={
                "gaps": rules.missing_kickoff_fields(values),
                **self._confirmation(user_id, criteria_confirmed),
            },
            **values,
        )
        self._sync_status(user_id, project_id, new)  # type: ignore[arg-type]
        return self._view(user_id, project_id)

    # ---- 查詢 ----
    def get(self, user_id: str, project_id: str, version: int | None = None) -> KickView:
        """專案的最新狀態與研究設定（`version` 指定設定的版本）。"""
        return self._view(user_id, project_id, version)

    # ---- 內部 ----
    def _require_human_member(self, user_id: str, project_id: str) -> None:
        self._access.require_member(user_id, project_id)
        if user_id.startswith("module:"):
            raise PermissionDenied("研究設定與判定條件確認只接受人為操作者")

    def _check_confirmable(self, setup: SetupInput, criteria_confirmed: bool) -> None:
        if criteria_confirmed:
            reason = rules.unconfirmable_reason(setup.values())
            if reason is not None:
                raise ValidationFailed(reason, param=["decision_criteria"])

    def _confirmation(self, user_id: str, criteria_confirmed: bool) -> dict:
        """確認人與時間由系統寫（人工把關點；不接受請求自帶）。"""
        if not criteria_confirmed:
            return {"criteria_confirmed_by": None, "criteria_confirmed_at": None}
        return {"criteria_confirmed_by": user_id, "criteria_confirmed_at": self._clock()}

    def _project(self, user_id: str, project_id: str) -> Project:
        obj = self._objects.get(user_id, project_id, project_id)
        if not isinstance(obj, Project):
            raise NotFound("找不到專案")
        return obj

    def _setup(
        self, user_id: str, project_id: str, version: int | None = None
    ) -> KickoffSetup:
        found = [
            s for s in self._objects.list_latest(user_id, project_id, KickoffSetup.object_kind)
            if isinstance(s, KickoffSetup)
        ]
        if not found:
            raise NotFound("找不到研究設定")
        if version is None:
            return found[0]
        obj = self._objects.get(user_id, project_id, found[0].id, version)
        if not isinstance(obj, KickoffSetup):
            raise NotFound("找不到研究設定")
        return obj

    def _sync_status(self, user_id: str, project_id: str, setup: KickoffSetup) -> None:
        """依缺口與確認算出專案狀態並寫入（有變才寫新版本）。"""
        project = self._project(user_id, project_id)
        status = rules.status_of(setup.gaps, setup.criteria_confirmed_by is not None)
        if project.status != status:
            self._objects.new_version(
                user_id, project_id, project_id, project.version,
                computed={"status": ProjectStatus(status)},
            )

    def _view(self, user_id: str, project_id: str, version: int | None = None) -> KickView:
        return KickView(
            project=self._project(user_id, project_id),
            setup=self._setup(user_id, project_id, version),
        )
