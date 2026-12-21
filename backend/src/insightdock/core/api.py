"""CORE 的 router：專案、物件、run、匯出檢查（docs/06_api/CORE-interface-draft.md）。

身分：demo 不做登入畫面，以 X-Demo-User 標頭切換帳號（ADR-009、使用者 2026-12-21 決定）。
URL 與 HTTP 動詞是提議（CORE 草案本身不綁 URL）。
"""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .container import CoreServices
from .contracts import OBJECT_KINDS, ProjectPath, Ref, Sensitivity, TaskType
from .errors import AuthenticationFailed, DomainError, NotFound, ValidationFailed


class CreateProjectBody(BaseModel):
    name: str
    path: ProjectPath


class CreateObjectBody(BaseModel):
    kind: str
    fields: dict[str, Any] = Field(default_factory=dict)


class CreateRunBody(BaseModel):
    task_type: TaskType
    input_refs: list[Ref]
    sensitivity: Sensitivity = Sensitivity.unknown


def current_user(x_demo_user: str | None = Header(default=None)) -> str:
    if not x_demo_user:
        raise AuthenticationFailed("缺少 X-Demo-User 標頭（demo 帳號切換）")
    return x_demo_user


def error_response(exc: DomainError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.http_status,
        content={
            "error": {
                "type": exc.error_type,
                "code": exc.code,
                "message": exc.message,
                "param": exc.param,
                "request_id": f"req_{uuid.uuid4().hex[:12]}",
            }
        },
    )


def build_router(core: CoreServices) -> APIRouter:
    router = APIRouter(prefix="/api/v1")

    @router.post("/projects")
    def create_project(
        body: CreateProjectBody,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> JSONResponse:
        project, reused = core.projects.create_project(
            user, body.name, body.path, idempotency_key
        )
        return JSONResponse(
            status_code=200 if reused else 201,
            content={"project": project.model_dump(mode="json"), "reused": reused},
        )

    @router.get("/projects")
    def list_projects(path: ProjectPath | None = None, user: str = Depends(current_user)) -> dict:
        items = core.projects.list_projects(user, path)
        return {"items": [p.model_dump(mode="json") for p in items]}

    @router.post("/projects/{project_id}/objects")
    def create_object(
        project_id: str,
        body: CreateObjectBody,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> JSONResponse:
        model = OBJECT_KINDS.get(body.kind)
        if model is None or body.kind == "project":
            raise ValidationFailed(f"不支援的物件種類：{body.kind}", param=["kind"])
        obj, reused = core.objects.create_v1(
            user, model, project_id, idempotency_key, **body.fields
        )
        return JSONResponse(
            status_code=200 if reused else 201,
            content={"object": obj.model_dump(mode="json"), "reused": reused},
        )

    @router.get("/projects/{project_id}/objects/{obj_id}")
    def get_object(
        project_id: str, obj_id: str, version: int | None = None,
        user: str = Depends(current_user),
    ) -> dict:
        return core.objects.get(user, project_id, obj_id, version).model_dump(mode="json")

    @router.post("/projects/{project_id}/runs")
    def create_run(
        project_id: str, body: CreateRunBody, user: str = Depends(current_user)
    ) -> JSONResponse:
        run, reused = core.runs.create_run(
            user, project_id, body.task_type, body.input_refs, body.sensitivity
        )
        return JSONResponse(
            status_code=200 if reused else 202,
            content={"run": run.model_dump(mode="json"), "reused": reused},
        )

    @router.get("/runs/{run_id}")
    def get_run(run_id: str, user: str = Depends(current_user)) -> dict:
        return core.runs.get_run(user, run_id).model_dump(mode="json")

    @router.post("/projects/{project_id}/exports/evidence-index/check")
    def check_export(project_id: str, user: str = Depends(current_user)) -> dict:
        """匯出授權檢查（CORE 只判斷，不產生檔案；檔案屬 DLVR）。"""
        core.access.require_export(user, project_id)
        return {"allowed": True}

    return router


def install_error_handlers(app: Any) -> None:
    @app.exception_handler(DomainError)
    async def _domain(_: Request, exc: DomainError) -> JSONResponse:
        return error_response(exc)

    @app.exception_handler(NotFound)
    async def _nf(_: Request, exc: NotFound) -> JSONResponse:
        return error_response(exc)
