"""PREC 的 router（docs/06_api/PREC-api-draft.md §3）。URL 與狀態碼是提議。

請求與回應都用 Pydantic 模型，OpenAPI 會帶出型別。
失敗後重試、改走人工用 CORE 的 `POST /runs/{run_id}/fallback`，這裡不重做。
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, ConfigDict

from insightdock.core.api import available_actions, current_user
from insightdock.core.contracts import (
    Fallback,
    Issue,
    PrecheckReport,
    Ref,
    Run,
    RunStatus,
)

from .service import Candidate, PrecheckService, PrecheckView


class PrecheckInput(BaseModel):
    """啟動預檢：一個原型版本加一份測試計畫。授權範圍取自原型版本的 `allowed_domains`。"""

    model_config = ConfigDict(extra="forbid")

    prototype_version_ref: Ref
    test_plan_ref: Ref


class RunInfo(BaseModel):
    """run 的對外狀態（進度、失敗原因、可選動作）。細節見 CORE 的 run 回應。"""

    run_id: str
    status: RunStatus
    progress: str
    error_reason: str | None = None
    partial_reasons: list[str] = []
    fallback: Fallback
    available_actions: list[str]


class CandidateOut(BaseModel):
    """一筆候選問題。`label` 一律是「AI 觀察」或「AI 觀察（證據未通過檢查）」，由程式依檢查結果決定。"""

    issue: Issue
    label: str
    degraded: bool
    failures: list[str]
    default_selected: bool  # 沒通過檢查的候選預設不勾選（FR-PREC-14）；研究員仍可手動勾


class PrecheckOut(BaseModel):
    run: RunInfo
    report: PrecheckReport | None = None
    candidates: list[CandidateOut]
    no_findings: bool  # 預檢完成但沒有候選問題：明示「未發現」，不是錯誤也不是空白（FR-PREC-03）


class PrecheckList(BaseModel):
    items: list[PrecheckOut]


def _run_info(run: Run) -> RunInfo:
    return RunInfo(
        run_id=run.run_id, status=run.status, progress=run.progress,
        error_reason=run.error_reason, partial_reasons=list(run.partial_reasons),
        fallback=run.fallback, available_actions=available_actions(run),
    )


def _candidate(c: Candidate) -> CandidateOut:
    return CandidateOut(
        issue=c.issue, label=c.label, degraded=c.degraded, failures=c.failures,
        default_selected=c.default_selected,
    )


def _out(view: PrecheckView) -> PrecheckOut:
    return PrecheckOut(
        run=_run_info(view.run), report=view.report,
        candidates=[_candidate(c) for c in view.candidates],
        no_findings=view.report is not None and not view.report.issue_refs,
    )


_REUSED: dict[int | str, dict[str, Any]] = {
    200: {"model": PrecheckOut, "description": "相同條件重複送出：回傳既有的那一份預檢"},
}


def build_router(service: PrecheckService) -> APIRouter:
    router = APIRouter(prefix="/api/v1/projects/{project_id}/prechecks", tags=["prec"])

    @router.post("", response_model=PrecheckOut, status_code=202, responses=_REUSED)
    def start_precheck(
        project_id: str,
        body: PrecheckInput,
        response: Response,
        user: str = Depends(current_user),
    ) -> PrecheckOut:
        view, reused = service.start(user, project_id, body.prototype_version_ref, body.test_plan_ref)
        if reused:
            response.status_code = 200
        return _out(view)

    @router.get("", response_model=PrecheckList)
    def list_prechecks(project_id: str, user: str = Depends(current_user)) -> PrecheckList:
        return PrecheckList(items=[_out(v) for v in service.list_runs(user, project_id)])

    @router.get("/{run_id}", response_model=PrecheckOut)
    def get_precheck(
        project_id: str, run_id: str, user: str = Depends(current_user)
    ) -> PrecheckOut:
        return _out(service.get(user, project_id, run_id))

    return router
