"""資料存取層。

示範版：存在記憶體（重開伺服器就消失），讓整條流程不用 Supabase 也能跑。
正式版：改寫成 SupabaseStore，方法名稱不變，router 就不用改。
資料表設計見 supabase/schema.sql。
"""
import threading
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from .config import settings
from .schemas import Finding, Interview, InterviewCreate, Job


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:10]}"


class MemoryStore:
    def __init__(self):
        self._lock = threading.Lock()
        self.interviews: dict[str, Interview] = {}
        self.segments: dict[str, list[dict]] = {}     # interview_id → 段落（含原文與遮蔽後文字）
        self.findings: dict[str, Finding] = {}
        self.jobs: dict[str, Job] = {}

    # ---- 訪談 ----
    def create_interview(self, data: InterviewCreate) -> Interview:
        now = datetime.now(timezone.utc)
        days = settings.RETENTION_DAYS if data.retention_days is None else data.retention_days
        iv = Interview(id=new_id("iv"), title=data.title, outline=data.outline,
                       participant_names=data.participant_names,
                       created_at=now, expires_at=now + timedelta(days=days))
        with self._lock:
            self.interviews[iv.id] = iv
        return iv

    def get_interview(self, interview_id: str) -> Optional[Interview]:
        return self.interviews.get(interview_id)

    def update_interview(self, interview_id: str, **fields) -> Interview:
        with self._lock:
            iv = self.interviews[interview_id].model_copy(update=fields)
            self.interviews[interview_id] = iv
        return iv

    # ---- 逐字稿段落 ----
    def save_segments(self, interview_id: str, segments: list[dict]):
        with self._lock:
            self.segments[interview_id] = segments

    def get_segments(self, interview_id: str) -> list[dict]:
        return self.segments.get(interview_id, [])

    # ---- AI 分析結果 ----
    def save_findings(self, interview_id: str, findings: list[Finding]):
        with self._lock:
            for fid in [k for k, f in self.findings.items() if f.interview_id == interview_id]:
                del self.findings[fid]
            for f in findings:
                self.findings[f.id] = f

    def list_findings(self, interview_id: str) -> list[Finding]:
        return [f for f in self.findings.values() if f.interview_id == interview_id]

    def get_finding(self, finding_id: str) -> Optional[Finding]:
        return self.findings.get(finding_id)

    def update_finding(self, finding_id: str, **fields) -> Finding:
        with self._lock:
            f = self.findings[finding_id].model_copy(update=fields)
            self.findings[finding_id] = f
        return f

    # ---- 背景工作 ----
    def create_job(self, interview_id: str) -> Job:
        job = Job(id=new_id("job"), interview_id=interview_id)
        with self._lock:
            self.jobs[job.id] = job
        return job

    def get_job(self, job_id: str) -> Optional[Job]:
        return self.jobs.get(job_id)

    def update_job(self, job_id: str, **fields) -> Job:
        with self._lock:
            job = self.jobs[job_id].model_copy(update=fields)
            self.jobs[job_id] = job
        return job

    # ---- 保存期限 ----
    def expired_interviews(self, now: datetime) -> list[Interview]:
        return [iv for iv in self.interviews.values() if iv.expires_at <= now]

    def delete_interview_data(self, interview_id: str):
        """刪除逐字稿、分析結果與訪談本身（錄影檔由呼叫端刪除）"""
        with self._lock:
            self.segments.pop(interview_id, None)
            for fid in [k for k, f in self.findings.items() if f.interview_id == interview_id]:
                del self.findings[fid]
            self.interviews.pop(interview_id, None)


store = MemoryStore()
