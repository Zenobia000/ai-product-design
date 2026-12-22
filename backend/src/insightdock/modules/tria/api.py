"""TRIA 的 router（docs/06_api/TRIA-api-draft.md §3）。URL 與狀態碼是提議。

請求與回應都用 Pydantic 模型，OpenAPI 會帶出型別（前端用 openapi-typescript 產生）。
建立新物件（證據、判定）靠 `Idempotency-Key` 判重；重複送出命中時回 200，新建回 201。
判定人與時間就是 `created_by`／`created_at`（ADR-004 A.4），回應不另列。
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Header, Response
from pydantic import BaseModel, ConfigDict, StrictInt

from insightdock.core.api import current_user
from insightdock.core.contracts import (
    Evidence,
    EvidenceKind,
    Issue,
    JudgedVerdict,
    Judgment,
    PrivacyStatus,
    Ref,
    Verdict,
)

from .service import IssueView, TriaService


class EvidenceInput(BaseModel):
    """登錄真人證據的請求。必填欄位也宣告為可選，缺漏時由 service 一次列出全部缺項。

    `kind`、`usable`、`retracted` 等系統欄位不接受輸入（多給會被擋）。
    """

    model_config = ConfigDict(extra="forbid")

    content: str | None = None
    question_or_task_ref: Ref | None = None
    round_ref: Ref | None = None
    consent_scope: str | None = None
    reviewer_id: str | None = None
    prototype_version_ref: Ref | None = None
    privacy_status: PrivacyStatus | None = None
    source_uri: str | None = None


class EvidenceLink(BaseModel):
    """把真人證據連結到候選問題（寫入 Issue 新版本）。"""

    model_config = ConfigDict(extra="forbid")

    evidence_ref: Ref
    expected_prev_version: StrictInt


class JudgmentInput(BaseModel):
    """下判定的請求。判定人與時間由系統寫，不接受輸入。"""

    model_config = ConfigDict(extra="forbid")

    issue_ref: Ref | None = None  # 省略時取該問題最新版
    verdict: JudgedVerdict
    reason: str
    evidence_ids: list[Ref] = []


class EvidenceOut(Evidence):
    """證據本體；`include_lineage=true` 時另附沿引用回查的物件。"""

    lineage: dict[str, Any] | None = None


class EvidenceList(BaseModel):
    items: list[Evidence]


class IssueOut(Issue):
    """候選問題加讀取時推算的欄位（verdict 不儲存，取最新一筆 Judgment）。"""

    verdict: Verdict
    human_evidence_count: int
    latest_judgment: Judgment | None = None


class IssueList(BaseModel):
    items: list[IssueOut]


class JudgmentList(BaseModel):
    items: list[Judgment]


def _issue(view: IssueView) -> IssueOut:
    return IssueOut.model_validate(
        {
            **view.issue.model_dump(),
            "verdict": view.verdict,
            "human_evidence_count": view.human_evidence_count,
            "latest_judgment": view.latest_judgment,
        }
    )


_REUSED = "同一個 Idempotency-Key 與內容重複送出：回傳既有物件"


def _reused(model: type[BaseModel]) -> dict[int | str, dict[str, Any]]:
    return {200: {"model": model, "description": _REUSED}}


def build_router(service: TriaService) -> APIRouter:
    router = APIRouter(prefix="/api/v1/projects/{project_id}", tags=["tria"])

    @router.post("/evidence", response_model=Evidence, status_code=201, responses=_reused(Evidence))
    def register_evidence(
        project_id: str,
        body: EvidenceInput,
        response: Response,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> Evidence:
        evidence, reused = service.register_evidence(
            user, project_id, body.model_dump(exclude_unset=True), idempotency_key
        )
        if reused:
            response.status_code = 200
        return evidence

    @router.get("/evidence", response_model=EvidenceList)
    def list_evidence(
        project_id: str,
        kind: EvidenceKind | None = None,
        round_id: str | None = None,
        user: str = Depends(current_user),
    ) -> EvidenceList:
        return EvidenceList(items=service.list_evidence(user, project_id, kind, round_id))

    @router.get("/evidence/{evidence_id}", response_model=EvidenceOut)
    def get_evidence(
        project_id: str,
        evidence_id: str,
        version: int | None = None,
        include_lineage: bool = False,
        user: str = Depends(current_user),
    ) -> EvidenceOut:
        evidence = service.get_evidence(user, project_id, evidence_id, version)
        lineage = service.lineage(user, project_id, evidence) if include_lineage else None
        return EvidenceOut.model_validate({**evidence.model_dump(), "lineage": lineage})

    @router.get("/issues", response_model=IssueList)
    def list_issues(project_id: str, user: str = Depends(current_user)) -> IssueList:
        return IssueList(items=[_issue(v) for v in service.list_issues(user, project_id)])

    @router.get("/issues/{issue_id}", response_model=IssueOut)
    def get_issue(project_id: str, issue_id: str, user: str = Depends(current_user)) -> IssueOut:
        return _issue(service.get_issue(user, project_id, issue_id))

    @router.post(
        "/issues/{issue_id}/evidence-links",
        response_model=Issue,
        status_code=201,
        responses=_reused(Issue),
    )
    def link_evidence(
        project_id: str,
        issue_id: str,
        body: EvidenceLink,
        response: Response,
        user: str = Depends(current_user),
    ) -> Issue:
        issue, reused = service.link_evidence(
            user, project_id, issue_id, body.evidence_ref.model_dump(), body.expected_prev_version
        )
        if reused:
            response.status_code = 200
        return issue

    @router.post(
        "/issues/{issue_id}/judgments",
        response_model=Judgment,
        status_code=201,
        responses=_reused(Judgment),
    )
    def judge(
        project_id: str,
        issue_id: str,
        body: JudgmentInput,
        response: Response,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> Judgment:
        judgment, reused = service.judge(
            user, project_id, issue_id, body.model_dump(exclude_unset=True), idempotency_key
        )
        if reused:
            response.status_code = 200
        return judgment

    @router.get("/issues/{issue_id}/judgments", response_model=JudgmentList)
    def list_judgments(
        project_id: str, issue_id: str, user: str = Depends(current_user)
    ) -> JudgmentList:
        return JudgmentList(items=service.list_judgments(user, project_id, issue_id))

    return router
