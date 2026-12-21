"""DLVR 的 router（docs/06_api/DLVR-api-draft.md §3）。URL 與狀態碼是提議。

請求與回應都用 Pydantic 模型，OpenAPI 會帶出型別。
失敗後重試、改走人工撰寫用 CORE 的 `POST /runs/{run_id}/fallback`，這裡不重做。
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Header, Response
from pydantic import BaseModel, ConfigDict, StrictInt

from insightdock.core.api import available_actions, current_user
from insightdock.core.contracts import (
    Deliverable,
    ExportRecord,
    Fallback,
    Ref,
    RequirementItem,
    Run,
    RunStatus,
)

from .service import DeliverableService, DeliveryView, DraftView, ExportResult


class DeliveryInput(BaseModel):
    """要求產生交付物：依一筆採用決策。問題、方案、證據由系統從決策往上找。"""

    model_config = ConfigDict(extra="forbid")

    adoption_ref: Ref


class RequirementEdit(BaseModel):
    """PM 編輯需求項。沒有 `is_formal`：正式需求只能經逐項審核（多給會被擋）。"""

    model_config = ConfigDict(extra="forbid")

    item_id: str
    issue_ref: Ref
    evidence_ids: list[Ref] = []
    decision_ref: Ref | None = None


class DraftEdit(BaseModel):
    """PM 編輯草稿（寫新版本）。`origin`、`review_status` 不接受輸入，編輯後仍是 AI 草擬。"""

    model_config = ConfigDict(extra="forbid")

    expected_prev_version: StrictInt
    body: str | None = None
    requirements: list[RequirementEdit] | None = None


class RunInfo(BaseModel):
    run_id: str
    status: RunStatus
    progress: str
    error_reason: str | None = None
    partial_reasons: list[str] = []
    fallback: Fallback
    available_actions: list[str]


class ItemCheckOut(BaseModel):
    item_id: str
    failures: list[str]
    traceable: bool  # 問題、版本、測試證據、核可決策四項皆可解析（AI-DLVR-01）


class DraftOut(Deliverable):
    """草稿本體加每次查詢重算的欄位。`label` 由程式決定，畫面不採信任何模型自標的狀態。"""

    label: str
    edited: bool  # PM 編輯過（`origin` 仍是 ai_draft）
    degraded: bool
    failures: list[str]
    item_checks: list[ItemCheckOut]
    blocked_by: list[str]  # 內文引用中已撤回的證據：待複核，不可匯出


class DraftList(BaseModel):
    items: list[DraftOut]


class DeliveryOut(BaseModel):
    run: RunInfo
    drafts: list[DraftOut]
    missing_types: list[str]  # 沒產生的草稿類型（畫面顯示「未產生」，PM 可手寫）


class ExportOut(BaseModel):
    record: ExportRecord
    filename: str
    content: str  # 轉好註腳的 Markdown
    reused: bool  # true＝這個版本已匯出過，沿用既有紀錄


def _run_info(run: Run) -> RunInfo:
    return RunInfo(
        run_id=run.run_id, status=run.status, progress=run.progress,
        error_reason=run.error_reason, partial_reasons=list(run.partial_reasons),
        fallback=run.fallback, available_actions=available_actions(run),
    )


def _draft(view: DraftView) -> DraftOut:
    return DraftOut.model_validate({
        **view.deliverable.model_dump(),
        "label": view.label, "edited": view.edited, "degraded": view.degraded,
        "failures": view.failures,
        "item_checks": [
            ItemCheckOut(item_id=c.item_id, failures=c.failures, traceable=c.traceable)
            for c in view.item_checks
        ],
        "blocked_by": view.blocked_by,
    })


def _delivery(view: DeliveryView) -> DeliveryOut:
    return DeliveryOut(
        run=_run_info(view.run), drafts=[_draft(d) for d in view.drafts],
        missing_types=view.missing_types,
    )


def _export(result: ExportResult) -> ExportOut:
    return ExportOut(
        record=result.record, filename=result.filename, content=result.content,
        reused=result.reused,
    )


_REUSED: dict[int | str, dict[str, Any]] = {
    200: {"description": "同一個輸入（或同一個版本）重複送出：回傳既有的，不新建"},
}


def build_router(service: DeliverableService) -> APIRouter:
    router = APIRouter(prefix="/api/v1/projects/{project_id}", tags=["dlvr"])

    @router.post(
        "/deliveries", response_model=DeliveryOut, status_code=202, responses=_REUSED
    )
    def start_delivery(
        project_id: str, body: DeliveryInput, response: Response,
        user: str = Depends(current_user),
    ) -> DeliveryOut:
        view, reused = service.start(user, project_id, body.adoption_ref)
        if reused:
            response.status_code = 200
        return _delivery(view)

    @router.get("/deliveries/{run_id}", response_model=DeliveryOut)
    def get_delivery(
        project_id: str, run_id: str, user: str = Depends(current_user)
    ) -> DeliveryOut:
        return _delivery(service.get_delivery(user, project_id, run_id))

    @router.get("/deliverables", response_model=DraftList)
    def list_deliverables(
        project_id: str, decision_id: str | None = None, user: str = Depends(current_user)
    ) -> DraftList:
        return DraftList(
            items=[_draft(v) for v in service.list_drafts(user, project_id, decision_id)]
        )

    @router.get("/deliverables/{deliverable_id}", response_model=DraftOut)
    def get_deliverable(
        project_id: str, deliverable_id: str, version: int | None = None,
        user: str = Depends(current_user),
    ) -> DraftOut:
        return _draft(service.get_draft(user, project_id, deliverable_id, version))

    @router.post(
        "/deliverables/{deliverable_id}/versions", response_model=DraftOut, status_code=201
    )
    def edit_deliverable(
        project_id: str, deliverable_id: str, body: DraftEdit,
        user: str = Depends(current_user),
    ) -> DraftOut:
        requirements = (
            [
                RequirementItem(
                    item_id=r.item_id, issue_ref=r.issue_ref, evidence_ids=r.evidence_ids,
                    decision_ref=r.decision_ref, is_formal=False,
                )
                for r in body.requirements
            ]
            if body.requirements is not None
            else None
        )
        view = service.edit(
            user, project_id, deliverable_id, body.expected_prev_version,
            body=body.body, requirements=requirements,
        )
        return _draft(view)

    @router.post(
        "/deliverables/{deliverable_id}/export", response_model=ExportOut, status_code=201,
        responses=_REUSED,
    )
    def export_deliverable(
        project_id: str, deliverable_id: str, response: Response, version: int | None = None,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> ExportOut:
        result = service.export_markdown(user, project_id, deliverable_id, version, idempotency_key)
        if result.reused:
            response.status_code = 200
        return _export(result)

    return router
