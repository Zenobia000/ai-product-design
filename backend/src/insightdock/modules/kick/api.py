"""KICK 的 router（docs/06_api/KICK-api-draft.md §3）。URL 與狀態碼是提議。

請求與回應都用 Pydantic 模型，OpenAPI 會帶出型別。
新建回 201，同一個 Idempotency-Key 與內容重複送出回 200。
`criteria_confirmed` 對應畫面上的「我已確認以上內容與判定條件」勾選框；確認人與時間由系統寫。
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Header, Response
from pydantic import BaseModel, ConfigDict, StrictInt

from insightdock.core.api import current_user
from insightdock.core.contracts import KickoffSetup, Project

from .service import KickService, KickView, SetupInput


class SetupBody(BaseModel):
    """研究設定七項，全部可選填；缺的記成資料缺口。`gaps`、確認人與時間不接受輸入。"""

    model_config = ConfigDict(extra="forbid")

    segment: str | None = None
    problem: str | None = None
    alternatives: list[str] | None = None
    need_hypotheses: list[str] | None = None
    business_hypotheses: list[str] | None = None
    method: str | None = None
    decision_criteria: str | None = None

    def to_input(self) -> SetupInput:
        return SetupInput(
            segment=self.segment,
            problem=self.problem,
            alternatives=self.alternatives or [],
            need_hypotheses=self.need_hypotheses or [],
            business_hypotheses=self.business_hypotheses or [],
            method=self.method,
            decision_criteria=self.decision_criteria,
        )


class KickProjectInput(BaseModel):
    """建立 0→1 專案並登錄研究設定。`status`、`path` 不接受輸入（路徑固定 0→1，狀態由系統算）。"""

    model_config = ConfigDict(extra="forbid")

    name: str
    setup: SetupBody | None = None
    criteria_confirmed: bool = False


class SetupRegistration(BaseModel):
    """替既有的 0→1 專案登錄研究設定。"""

    model_config = ConfigDict(extra="forbid")

    setup: SetupBody | None = None
    criteria_confirmed: bool = False


class SetupEdit(BaseModel):
    """編輯研究設定（寫新版本）。七項以送來的為準，缺省＝空；確認要重新勾。"""

    model_config = ConfigDict(extra="forbid")

    expected_prev_version: StrictInt
    setup: SetupBody | None = None
    criteria_confirmed: bool = False


class KickOut(BaseModel):
    """專案與研究設定。`project.status` 與 `setup.gaps` 是儲存的欄位，由系統依內容寫入。"""

    project: Project
    setup: KickoffSetup


def _out(view: KickView) -> KickOut:
    return KickOut(project=view.project, setup=view.setup)


def _input(body: SetupBody | None) -> SetupInput:
    return (body or SetupBody()).to_input()


_REUSED: dict[int | str, dict[str, Any]] = {
    200: {"model": KickOut, "description": "同一個 Idempotency-Key 與內容重複送出：回傳既有物件"},
}


def build_router(service: KickService) -> APIRouter:
    router = APIRouter(prefix="/api/v1", tags=["kick"])

    @router.post("/kickoff-projects", response_model=KickOut, status_code=201, responses=_REUSED)
    def create_kickoff_project(
        body: KickProjectInput,
        response: Response,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> KickOut:
        view, reused = service.create_project(
            user, body.name, _input(body.setup), body.criteria_confirmed, idempotency_key
        )
        if reused:
            response.status_code = 200
        return _out(view)

    @router.post(
        "/projects/{project_id}/kickoff-setup",
        response_model=KickOut,
        status_code=201,
        responses=_REUSED,
    )
    def register_setup(
        project_id: str,
        body: SetupRegistration,
        response: Response,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> KickOut:
        view, reused = service.register_setup(
            user, project_id, _input(body.setup), body.criteria_confirmed, idempotency_key
        )
        if reused:
            response.status_code = 200
        return _out(view)

    @router.get("/projects/{project_id}/kickoff-setup", response_model=KickOut)
    def get_setup(
        project_id: str, version: int | None = None, user: str = Depends(current_user)
    ) -> KickOut:
        return _out(service.get(user, project_id, version))

    @router.post(
        "/projects/{project_id}/kickoff-setup/versions", response_model=KickOut, status_code=201
    )
    def edit_setup(
        project_id: str, body: SetupEdit, user: str = Depends(current_user)
    ) -> KickOut:
        view = service.edit_setup(
            user, project_id, body.expected_prev_version, _input(body.setup),
            body.criteria_confirmed,
        )
        return _out(view)

    return router
