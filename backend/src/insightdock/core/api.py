"""CORE 的 router：專案、物件、run、匯出檢查（docs/06_api/CORE-interface-draft.md）。

身分：demo 不做登入畫面，以 X-Demo-User 標頭切換帳號（ADR-009、使用者 2026-12-21 決定）。
URL 與 HTTP 動詞是提議（CORE 草案本身不綁 URL）。
"""

from __future__ import annotations

import uuid
from typing import Any

from fastapi import APIRouter, Depends, Header, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .container import CoreServices
from .contracts import OBJECT_KINDS, DecisionType, ProjectPath, Ref, Sensitivity, TaskType
from .errors import AuthenticationFailed, DomainError, ValidationFailed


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


class RecordDecisionBody(BaseModel):
    decision_type: DecisionType
    target_ref: Ref
    outcome: str
    reason: str | None = None
    evidence_ids: list[Ref] = Field(default_factory=list)


class ResumeBody(BaseModel):
    decision_ref: Ref


class CreateRoundBody(BaseModel):
    round_no: int
    prototype_version_ref: Ref | None = None
    test_plan_ref: Ref | None = None


class MarkOfficialBody(BaseModel):
    expected_prev_version: int
    evidence_ids: list[Ref] = Field(default_factory=list)
    decision_ref: Ref | None = None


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
        if model is None or body.kind in ("project", "decision", "round"):
            # project／decision／round 各有專屬操作（檢查與冪等規則不同）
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

    @router.post("/projects/{project_id}/decisions")
    def record_decision(
        project_id: str,
        body: RecordDecisionBody,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> JSONResponse:
        decision, reused = core.decisions.record_decision(
            user, project_id, body.decision_type, body.target_ref, body.outcome,
            reason=body.reason, evidence_ids=body.evidence_ids, idempotency_key=idempotency_key,
        )
        return JSONResponse(
            status_code=200 if reused else 201,
            content={"decision": decision.model_dump(mode="json"), "reused": reused},
        )

    @router.get("/projects/{project_id}/decisions")
    def list_decisions(
        project_id: str, target_id: str | None = None, user: str = Depends(current_user)
    ) -> dict:
        items = core.decisions.list_decisions(user, project_id, target_id)
        return {"items": [d.model_dump(mode="json") for d in items]}

    @router.post("/projects/{project_id}/rounds")
    def create_round(
        project_id: str,
        body: CreateRoundBody,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> JSONResponse:
        rnd, reused = core.rounds.create_round(
            user, project_id, body.round_no, prototype_version_ref=body.prototype_version_ref,
            test_plan_ref=body.test_plan_ref, idempotency_key=idempotency_key,
        )
        return JSONResponse(
            status_code=200 if reused else 201,
            content={"round": rnd.model_dump(mode="json"), "reused": reused},
        )

    @router.post("/projects/{project_id}/deliverables/{deliverable_id}/requirements/{item_id}/mark-official")
    def mark_official(
        project_id: str, deliverable_id: str, item_id: str, body: MarkOfficialBody,
        user: str = Depends(current_user),
    ) -> dict:
        new = core.requirements.mark_official(
            user, project_id, deliverable_id, body.expected_prev_version, item_id,
            body.evidence_ids, body.decision_ref,
        )
        return new.model_dump(mode="json")

    @router.post("/runs/{run_id}/resume")
    def resume_run(run_id: str, body: ResumeBody, user: str = Depends(current_user)) -> dict:
        return core.runs.resume_run(user, run_id, body.decision_ref).model_dump(mode="json")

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

    @app.exception_handler(RequestValidationError)
    async def _request_validation(_: Request, exc: RequestValidationError) -> JSONResponse:
        """請求格式錯（例如 body 不是 JSON 物件、缺必填欄位）也回統一錯誤格式（CORE §4.1）。"""
        params = sorted({
            ".".join(str(p) for p in e["loc"] if p != "body") or "body" for e in exc.errors()
        })
        return error_response(ValidationFailed("請求格式不正確：" + "、".join(params), param=params))
