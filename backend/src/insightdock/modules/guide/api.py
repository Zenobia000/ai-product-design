"""GUIDE 的 router（docs/06_api/GUIDE-api-draft.md）。URL 與狀態碼是提議。

請求與回應都用 Pydantic 模型，OpenAPI 會帶出型別。
"""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from insightdock.core.api import current_user

from .service import GuideService


class StageViewOut(BaseModel):
    key: str
    label: str
    status: Literal["done", "current", "upcoming"]
    route: str
    available: bool  # 這個階段的畫面本輪有沒有做（false＝前端標「尚未開放」）


class ActionOut(BaseModel):
    action_id: str
    label: str
    route: str
    detail: str


class WaitingForOut(BaseModel):
    who: str
    what: str


class AiStatusOut(BaseModel):
    status: Literal["available", "unavailable", "budget_exhausted"]
    reason: str | None
    checked_at: datetime


class StageOut(BaseModel):
    path: Literal["zero_to_one", "one_to_hundred"]
    stages: list[StageViewOut]
    current_stage: str | None
    summary: str
    waiting_for: WaitingForOut | None
    next_actions: list[ActionOut]
    ai: AiStatusOut


def build_router(service: GuideService) -> APIRouter:
    router = APIRouter(prefix="/api/v1/projects/{project_id}/guide", tags=["guide"])

    @router.get("/stage", response_model=StageOut)
    def get_stage(project_id: str, user: str = Depends(current_user)) -> StageOut:
        """階段軌與下一步清單：規則推算、不存、不用模型，地端掛了也照常回（FR-GUIDE-02、04）。"""
        report = service.stage(user, project_id)
        r = report.result
        return StageOut(
            path=r.path.value,
            stages=[StageViewOut(**v.__dict__) for v in r.stages],
            current_stage=r.current_stage,
            summary=r.summary,
            waiting_for=WaitingForOut(**r.waiting_for) if r.waiting_for else None,
            next_actions=[
                ActionOut(action_id=a.action_id, label=a.label, route=a.route, detail=a.detail)
                for a in r.next_actions
            ],
            ai=AiStatusOut(
                status=report.ai.status, reason=report.ai.reason, checked_at=report.ai.checked_at
            ),
        )

    return router
