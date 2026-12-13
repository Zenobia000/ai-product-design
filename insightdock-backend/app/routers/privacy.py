"""個資遮蔽（單獨測試用）與保存期限。"""
import shutil
from datetime import datetime, timezone

from fastapi import APIRouter, Depends

from ..auth import require_roles
from ..config import settings
from ..pipeline.redact import redact
from ..schemas import RedactRequest, RedactResponse, User
from ..agents.store import store as model_store
from ..store import store

router = APIRouter(prefix="/api", tags=["隱私"])


@router.post("/redact", response_model=RedactResponse)
def redact_text(body: RedactRequest, user: User = Depends(require_roles("researcher"))):
    """把一段文字的個資遮蔽。用來算「個資遮蔽召回率」或讓受測者預覽遮蔽結果。"""
    text, spans = redact(body.text, body.known_names)
    return RedactResponse(redacted=text, spans=spans)


@router.post("/admin/retention/run")
def run_retention(user: User = Depends(require_roles("researcher"))):
    """保存期限：刪除到期訪談的錄影、逐字稿與分析結果。
    正式版用排程每天跑一次（Supabase pg_cron 或 Edge Function 排程，或伺服器的排程工作）。"""
    now = datetime.now(timezone.utc)
    deleted = []
    for iv in store.expired_interviews(now):
        shutil.rmtree(settings.STORAGE_DIR / iv.id, ignore_errors=True)
        store.delete_interview_data(iv.id)
        model_store.delete_reports_for_interview(iv.id)
        deleted.append(iv.id)
    return {"deleted": deleted, "count": len(deleted)}
