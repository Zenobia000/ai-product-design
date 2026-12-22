"""PLAN 的 router（docs/06_api/PLAN-api-draft.md §3）。URL 與狀態碼是提議。

請求與回應都用 Pydantic 模型，OpenAPI 會帶出型別（前端用 openapi-typescript 產生）。
重複送出命中冪等時回 200，新建回 201。
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Header, Response
from pydantic import BaseModel, ConfigDict

from insightdock.core.api import current_user
from insightdock.core.contracts import Ref, TestPlan
from insightdock.core.contracts.plan import Completeness

from .service import PlanService, PlanView


class TestPlanInput(BaseModel):
    """登錄測試計畫的請求：七個內容欄位，全部可選填（缺漏分支存成草稿）。

    `completeness`、`id`、`version`、`created_by` 等由系統決定，不接受輸入（多給會被擋）。
    """

    __test__ = False  # 不是 pytest 測試類別
    model_config = ConfigDict(extra="forbid")

    target_segment: str | None = None
    research_question: str | None = None
    prototype_version_ref: Ref | None = None
    core_tasks: list[str] | None = None
    sample_criteria: str | None = None
    success_criteria: str | None = None
    retest_threshold: str | None = None


class PlanOut(TestPlan):
    """計畫物件本體加 `missing_fields`（衍生資料，不持久化）。"""

    missing_fields: list[str]


class PlanSummary(BaseModel):
    id: str
    version: int
    completeness: Completeness
    missing_fields: list[str]
    created_by: str
    created_at: datetime


class PlanList(BaseModel):
    items: list[PlanSummary]


def _full(view: PlanView) -> PlanOut:
    return PlanOut.model_validate({**view.plan.model_dump(), "missing_fields": view.missing_fields})


def _summary(view: PlanView) -> PlanSummary:
    p = view.plan
    return PlanSummary(
        id=p.id,
        version=p.version,
        completeness=p.completeness,
        missing_fields=view.missing_fields,
        created_by=p.created_by,
        created_at=p.created_at,
    )


_REUSED: dict[int | str, dict[str, Any]] = {
    200: {"model": PlanOut, "description": "同一個 Idempotency-Key 與內容重複送出：回傳既有計畫"},
}


def build_router(service: PlanService) -> APIRouter:
    router = APIRouter(prefix="/api/v1/projects/{project_id}/test-plans", tags=["plan"])

    @router.post("", response_model=PlanOut, status_code=201, responses=_REUSED)
    def create_plan(
        project_id: str,
        body: TestPlanInput,
        response: Response,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> PlanOut:
        view, reused = service.create_plan(
            user, project_id, body.model_dump(exclude_unset=True), idempotency_key
        )
        if reused:
            response.status_code = 200
        return _full(view)

    @router.get("", response_model=PlanList)
    def list_plans(project_id: str, user: str = Depends(current_user)) -> PlanList:
        return PlanList(items=[_summary(v) for v in service.list_plans(user, project_id)])

    @router.get("/{plan_id}", response_model=PlanOut)
    def get_plan(
        project_id: str,
        plan_id: str,
        version: int | None = None,
        user: str = Depends(current_user),
    ) -> PlanOut:
        return _full(service.get_plan(user, project_id, plan_id, version))

    return router
