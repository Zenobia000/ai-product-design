"""TRIA 的 router（docs/06_api/TRIA-api-draft.md §3）。URL 與狀態碼是提議。

建立新物件（證據、判定）靠 `Idempotency-Key` 判重；重複送出命中時回 200，新建回 201。
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, Header
from fastapi.responses import JSONResponse

from insightdock.core.api import current_user
from insightdock.core.contracts import Evidence, EvidenceKind, Judgment

from .service import IssueView, TriaService


def _evidence(e: Evidence) -> dict[str, Any]:
    return e.model_dump(mode="json")


def _judgment(j: Judgment) -> dict[str, Any]:
    return {
        **j.model_dump(mode="json"),
        "judged_by": j.judged_by,
        "judged_at": j.judged_at.isoformat(),
    }


def _issue(view: IssueView) -> dict[str, Any]:
    latest = view.latest_judgment
    return {
        **view.issue.model_dump(mode="json"),
        "verdict": view.verdict.value,  # 讀取時推算，不是儲存的欄位
        "human_evidence_count": view.human_evidence_count,
        "latest_judgment": _judgment(latest) if latest else None,
    }


def build_router(service: TriaService) -> APIRouter:
    router = APIRouter(prefix="/api/v1/projects/{project_id}")

    @router.post("/evidence")
    def register_evidence(
        project_id: str,
        body: dict[str, Any] | None = None,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> JSONResponse:
        evidence, reused = service.register_evidence(user, project_id, body or {}, idempotency_key)
        return JSONResponse(status_code=200 if reused else 201, content=_evidence(evidence))

    @router.get("/evidence")
    def list_evidence(
        project_id: str,
        kind: EvidenceKind | None = None,
        round_id: str | None = None,
        user: str = Depends(current_user),
    ) -> dict[str, Any]:
        items = service.list_evidence(user, project_id, kind, round_id)
        return {"items": [_evidence(e) for e in items]}

    @router.get("/evidence/{evidence_id}")
    def get_evidence(
        project_id: str,
        evidence_id: str,
        version: int | None = None,
        include_lineage: bool = False,
        user: str = Depends(current_user),
    ) -> dict[str, Any]:
        evidence = service.get_evidence(user, project_id, evidence_id, version)
        out = _evidence(evidence)
        if include_lineage:
            out["lineage"] = service.lineage(user, project_id, evidence)
        return out

    @router.get("/issues")
    def list_issues(project_id: str, user: str = Depends(current_user)) -> dict[str, Any]:
        return {"items": [_issue(v) for v in service.list_issues(user, project_id)]}

    @router.get("/issues/{issue_id}")
    def get_issue(
        project_id: str, issue_id: str, user: str = Depends(current_user)
    ) -> dict[str, Any]:
        return _issue(service.get_issue(user, project_id, issue_id))

    @router.post("/issues/{issue_id}/evidence-links")
    def link_evidence(
        project_id: str,
        issue_id: str,
        body: dict[str, Any] | None = None,
        user: str = Depends(current_user),
    ) -> JSONResponse:
        data = body or {}
        issue, reused = service.link_evidence(
            user, project_id, issue_id, data.get("evidence_ref"), data.get("expected_prev_version")
        )
        return JSONResponse(
            status_code=200 if reused else 201, content=issue.model_dump(mode="json")
        )

    @router.post("/issues/{issue_id}/judgments")
    def judge(
        project_id: str,
        issue_id: str,
        body: dict[str, Any] | None = None,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> JSONResponse:
        judgment, reused = service.judge(user, project_id, issue_id, body or {}, idempotency_key)
        return JSONResponse(status_code=200 if reused else 201, content=_judgment(judgment))

    @router.get("/issues/{issue_id}/judgments")
    def list_judgments(
        project_id: str, issue_id: str, user: str = Depends(current_user)
    ) -> dict[str, Any]:
        items = service.list_judgments(user, project_id, issue_id)
        return {"items": [_judgment(j) for j in items]}

    return router
