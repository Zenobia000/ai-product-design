"""REDS 的 router（docs/06_api/REDS-api-draft.md §3）。URL 與狀態碼是提議。

請求與回應都用 Pydantic 模型，OpenAPI 會帶出型別。
新建回 201，同一個 Idempotency-Key 與內容重複送出回 200。
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from fastapi import APIRouter, Depends, Header, Response
from pydantic import BaseModel, ConfigDict

from insightdock.core.api import current_user
from insightdock.core.contracts import ApprovalStatus, RedesignProposal, Ref

from .service import NewPrototype, ProposalView, RedsService, Submission


class NewPrototypeInput(BaseModel):
    """新版原型：設計師自製，平台只登錄（走 CORE 原型版本登錄）。"""

    model_config = ConfigDict(extra="forbid")

    label: str | None = None
    url: str | None = None
    allowed_domains: list[str] | None = None


class ProposalInput(BaseModel):
    """提交改版方案。問題在路徑上，證據由系統從問題帶入；缺漏由 service 一次列出全部。"""

    model_config = ConfigDict(extra="forbid")

    change_summary: str | None = None
    expected_improvement: str | None = None
    new_prototype: NewPrototypeInput | None = None


class DecisionOutcome(StrEnum):
    approved = "approved"
    rejected = "rejected"


class ApprovalInput(BaseModel):
    """PM 核可或不核可。`proposal_ref` 是 PM 看到的版本，不是最新版會被擋（stale_version）。"""

    model_config = ConfigDict(extra="forbid")

    outcome: DecisionOutcome
    proposal_ref: Ref | None = None
    reason: str | None = None


class ApprovalInfo(BaseModel):
    """該版本最新一筆核可決策：核可者、時間、對象版本、結果（FR-REDS-05）。"""

    decision_ref: Ref
    outcome: str
    decided_by: str
    decided_at: datetime
    target_ref: Ref
    reason: str | None = None


class ProposalOut(RedesignProposal):
    """方案本體加讀取時推算的欄位（status 不儲存）。"""

    status: ApprovalStatus
    retest_ready: bool
    approval: ApprovalInfo | None = None


class ProposalList(BaseModel):
    items: list[ProposalOut]


def _out(view: ProposalView) -> ProposalOut:
    d = view.decision
    approval = (
        ApprovalInfo(
            decision_ref=d.ref, outcome=d.outcome, decided_by=d.decided_by,
            decided_at=d.decided_at, target_ref=d.target_ref, reason=d.reason,
        )
        if d is not None
        else None
    )
    return ProposalOut.model_validate({
        **view.proposal.model_dump(),
        "status": view.status,
        "retest_ready": view.retest_ready,
        "approval": approval,
    })


_REUSED: dict[int | str, dict[str, Any]] = {
    200: {"model": ProposalOut, "description": "同一個 Idempotency-Key 與內容重複送出：回傳既有物件"},
}


def build_router(service: RedsService) -> APIRouter:
    router = APIRouter(prefix="/api/v1/projects/{project_id}", tags=["reds"])

    @router.post(
        "/issues/{issue_id}/proposals", response_model=ProposalOut, status_code=201,
        responses=_REUSED,
    )
    def submit_proposal(
        project_id: str,
        issue_id: str,
        body: ProposalInput,
        response: Response,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> ProposalOut:
        proto = body.new_prototype
        submission = Submission(
            change_summary=body.change_summary,
            expected_improvement=body.expected_improvement,
            new_prototype=(
                NewPrototype(
                    label=proto.label, url=proto.url, allowed_domains=proto.allowed_domains or []
                )
                if proto is not None
                else None
            ),
        )
        view, reused = service.submit(user, project_id, issue_id, submission, idempotency_key)
        if reused:
            response.status_code = 200
        return _out(view)

    @router.get("/proposals", response_model=ProposalList)
    def list_proposals(
        project_id: str, issue_id: str | None = None, user: str = Depends(current_user)
    ) -> ProposalList:
        views = service.list_proposals(user, project_id, issue_id)
        return ProposalList(items=[_out(v) for v in views])

    @router.get("/proposals/{proposal_id}", response_model=ProposalOut)
    def get_proposal(
        project_id: str, proposal_id: str, version: int | None = None,
        user: str = Depends(current_user),
    ) -> ProposalOut:
        return _out(service.get_proposal(user, project_id, proposal_id, version))

    @router.post("/proposals/{proposal_id}/approval", response_model=ProposalOut, status_code=201)
    def decide(
        project_id: str,
        proposal_id: str,
        body: ApprovalInput,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> ProposalOut:
        view = service.decide(
            user, project_id, proposal_id, body.outcome.value,
            proposal_ref=body.proposal_ref, reason=body.reason, idempotency_key=idempotency_key,
        )
        return _out(view)

    return router
