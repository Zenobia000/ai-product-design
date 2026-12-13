"""存在記憶體裡的草稿儲存區；正式部署時要換成 Supabase 儲存。"""
from datetime import datetime, timezone
import threading
import uuid

from .schemas import ModelMessage, ModelSession, ReportDraft


def _id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


class ModelWorkflowStore:
    """只給這份整合草稿用的暫時儲存區。"""

    def __init__(self):
        self._lock = threading.RLock()
        self.sessions: dict[str, ModelSession] = {}
        self.messages: dict[str, list[ModelMessage]] = {}
        self.reports: dict[str, ReportDraft] = {}

    def create_session(self, *, model_kind: str, title: str, persona: str | None,
                       outline: list[str], created_by: str) -> ModelSession:
        session = ModelSession(id=_id("ms"), model_kind=model_kind, title=title,
                               persona=persona, outline=outline,
                               created_by=created_by,
                               created_at=datetime.now(timezone.utc))
        with self._lock:
            self.sessions[session.id] = session
            self.messages[session.id] = []
        return session

    def get_session(self, session_id: str) -> ModelSession | None:
        return self.sessions.get(session_id)

    def close_session(self, session_id: str) -> ModelSession:
        with self._lock:
            session = self.sessions[session_id]
            if session.status != "closed":
                session = session.model_copy(update={"status": "closed",
                                                     "closed_at": datetime.now(timezone.utc)})
                self.sessions[session_id] = session
        return session

    def list_messages(self, session_id: str) -> list[ModelMessage]:
        return list(self.messages.get(session_id, []))

    def add_message(self, session_id: str, role: str, content: str,
                    generator: str | None = None) -> ModelMessage:
        message = ModelMessage(id=_id("msg"), role=role, content=content,
                               created_at=datetime.now(timezone.utc), generator=generator)
        with self._lock:
            self.messages.setdefault(session_id, []).append(message)
        return message

    def create_report(self, draft: ReportDraft) -> ReportDraft:
        with self._lock:
            self.reports[draft.id] = draft
        return draft

    def get_report(self, report_id: str) -> ReportDraft | None:
        return self.reports.get(report_id)

    def latest_approved_report(self, interview_id: str) -> ReportDraft | None:
        approved = [r for r in self.reports.values()
                    if r.interview_id == interview_id and r.status == "approved"]
        return max(approved, key=lambda r: r.reviewed_at or r.created_at, default=None)

    def delete_reports_for_interview(self, interview_id: str) -> int:
        """保存期限到期時和訪談一起刪除。"""
        with self._lock:
            ids = [rid for rid, r in self.reports.items() if r.interview_id == interview_id]
            for rid in ids:
                del self.reports[rid]
        return len(ids)

    def update_report(self, report_id: str, **fields) -> ReportDraft:
        with self._lock:
            updated = self.reports[report_id].model_copy(update=fields)
            self.reports[report_id] = updated
        return updated


store = ModelWorkflowStore()
