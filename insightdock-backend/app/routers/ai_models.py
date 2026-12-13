"""Draft API routes for respondent, interviewer, and report models.

Wire this router from app/main.py during integration. Sessions and report
drafts currently use an in-memory adapter and are not durable across restarts.
"""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException

from ..auth import require_roles
from ..pipeline.redact import redact
from ..schemas import User
from ..agents import engines
from ..agents.schemas import (
    ModelSession, ModelSessionCreate, ModelSessionDetail, ModelTurnRequest, ModelTurnResponse,
    ReportDraft, ReportReviewRequest,
)
from ..agents.store import store as model_store
from ..store import store

router = APIRouter(prefix="/api", tags=["AI 模型"])


def _clean(text: str) -> str:
    return redact(text)[0]


def _session_or_404(session_id: str):
    session = model_store.get_session(session_id)
    if session is None:
        raise HTTPException(404, "找不到這個模型工作階段")
    return session


@router.post("/model-sessions", response_model=ModelSession, status_code=201)
def create_model_session(body: ModelSessionCreate,
                         user: User = Depends(require_roles("researcher", "team"))):
    if body.model_kind == "respondent" and not (body.persona and body.persona.strip()):
        raise HTTPException(422, "模擬受訪者需要合成角色描述 persona")
    if body.model_kind == "interviewer" and not body.outline:
        raise HTTPException(422, "AI 訪談主持需要訪談大綱 outline")
    return model_store.create_session(
        model_kind=body.model_kind, title=_clean(body.title),
        persona=_clean(body.persona) if body.persona else None,
        outline=[_clean(q) for q in body.outline], created_by=user.id,
    )


@router.get("/model-sessions/{session_id}", response_model=ModelSessionDetail)
def get_model_session(session_id: str,
                      user: User = Depends(require_roles("researcher", "team"))):
    session = _session_or_404(session_id)
    if session.created_by != user.id:
        raise HTTPException(404, "找不到這個模型工作階段")
    return ModelSessionDetail(session=session, messages=model_store.list_messages(session_id))


@router.post("/model-sessions/{session_id}/close", response_model=ModelSession)
def close_model_session(session_id: str,
                        user: User = Depends(require_roles("researcher", "team"))):
    """結束工作階段：之後仍可讀取紀錄，但不能再送新回合。重複關閉會直接回傳目前狀態。"""
    session = _session_or_404(session_id)
    if session.created_by != user.id:
        raise HTTPException(404, "找不到這個模型工作階段")
    return model_store.close_session(session_id)


@router.post("/model-sessions/{session_id}/turns", response_model=ModelTurnResponse)
def create_model_turn(session_id: str, body: ModelTurnRequest,
                      user: User = Depends(require_roles("researcher", "team"))):
    session = _session_or_404(session_id)
    if session.created_by != user.id:
        raise HTTPException(404, "找不到這個模型工作階段")
    if session.status != "active":
        raise HTTPException(409, "這個模型工作階段已結束")
    safe_input = _clean(body.message)
    history = [{"role": m.role, "content": m.content}
               for m in model_store.list_messages(session_id)]
    # Store only the redacted user input; raw PII is discarded before persistence.
    model_store.add_message(session_id, "user", safe_input)
    try:
        if session.model_kind == "respondent":
            reply = engines.simulated_respondent_reply(
                session.persona or "一般模擬使用者", safe_input, history)
        else:
            reply = engines.next_interviewer_question(
                session.outline, history, safe_input)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    assistant_message = model_store.add_message(session_id, "assistant", _clean(reply.text),
                                                generator=reply.generator)
    return ModelTurnResponse(session_id=session_id, model_kind=session.model_kind,
                             message=assistant_message, warnings=reply.warnings)


@router.post("/interviews/{interview_id}/report-drafts", response_model=ReportDraft,
             status_code=201)
def create_report_draft(interview_id: str,
                        user: User = Depends(require_roles("researcher"))):
    interview = store.get_interview(interview_id)
    if interview is None:
        raise HTTPException(404, "找不到這場訪談")
    segments = store.get_segments(interview_id)
    approved = [f for f in store.list_findings(interview_id)
                if f.status in ("accepted", "edited")]
    try:
        draft = engines.build_report_draft(interview_id, interview.title, segments, approved,
                                           created_by=user.id,
                                           known_names=interview.participant_names)
    except ValueError as exc:
        raise HTTPException(409, str(exc)) from exc
    return model_store.create_report(draft)


@router.get("/report-drafts/{report_id}", response_model=ReportDraft)
def get_report_draft(report_id: str,
                     user: User = Depends(require_roles("researcher"))):
    draft = model_store.get_report(report_id)
    if draft is None:
        raise HTTPException(404, "找不到這份報告草稿")
    if draft.created_by != user.id:
        raise HTTPException(404, "找不到這份報告草稿")
    return draft


@router.patch("/report-drafts/{report_id}", response_model=ReportDraft)
def review_report_draft(report_id: str, body: ReportReviewRequest,
                        user: User = Depends(require_roles("researcher"))):
    draft = model_store.get_report(report_id)
    if draft is None:
        raise HTTPException(404, "找不到這份報告草稿")
    if draft.created_by != user.id:
        raise HTTPException(404, "找不到這份報告草稿")
    if draft.status != "draft":
        raise HTTPException(409, "這份報告草稿已完成審核，請重新產生一份草稿")
    if body.action == "edit":
        approved = [f for f in store.list_findings(draft.interview_id) if f.status in engines.APPROVED]
        try:
            interview = store.get_interview(draft.interview_id)
            if interview is None:
                raise HTTPException(404, "找不到這份草稿對應的訪談")
            revised = engines.revise_report_draft(
                draft, store.get_segments(draft.interview_id), approved,
                title=body.title, executive_summary=body.executive_summary, sections=body.sections,
                known_names=interview.participant_names)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        return model_store.create_report(revised)
    return model_store.update_report(
        report_id, status="approved" if body.action == "approve" else "rejected",
        reviewed_by=user.id, reviewed_at=datetime.now(timezone.utc),
    )
