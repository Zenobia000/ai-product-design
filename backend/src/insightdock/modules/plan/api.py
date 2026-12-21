"""PLAN 的 router（docs/06_api/PLAN-api-draft.md §3）。URL 與狀態碼是提議。

回應是計畫物件本體加 `missing_fields`；重複送出命中冪等時回 200，新建回 201。
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Header
from fastapi.responses import JSONResponse

from insightdock.core.api import current_user

from .service import PlanService, PlanView


def _full(view: PlanView) -> dict[str, Any]:
    return {**view.plan.model_dump(mode="json"), "missing_fields": view.missing_fields}


def _summary(view: PlanView) -> dict[str, Any]:
    p = view.plan
    return {
        "id": p.id,
        "version": p.version,
        "completeness": p.completeness.value,
        "missing_fields": view.missing_fields,
        "created_by": p.created_by,
        "created_at": p.created_at.isoformat(),
    }


def build_router(service: PlanService) -> APIRouter:
    router = APIRouter(prefix="/api/v1/projects/{project_id}/test-plans")

    @router.post("")
    def create_plan(
        project_id: str,
        body: dict[str, Any] | None = None,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> JSONResponse:
        view, reused = service.create_plan(user, project_id, body or {}, idempotency_key)
        return JSONResponse(status_code=200 if reused else 201, content=_full(view))

    @router.get("")
    def list_plans(project_id: str, user: str = Depends(current_user)) -> dict[str, Any]:
        return {"items": [_summary(v) for v in service.list_plans(user, project_id)]}

    @router.get("/{plan_id}")
    def get_plan(
        project_id: str,
        plan_id: str,
        version: int | None = None,
        user: str = Depends(current_user),
    ) -> dict[str, Any]:
        return _full(service.get_plan(user, project_id, plan_id, version))

    return router
