"""訪談後批次處理：③錄影上傳 → ④轉錄＋說話者分離 → ⑤個資遮蔽 → ⑥AI 分析。

對應簡報第 28 頁。原則：先遮蔽，再分析——送給 LLM 的只有遮蔽後的文字。

示範版用 FastAPI 的 BackgroundTasks 執行。
正式版：一小時的錄影要跑好幾分鐘，建議改用 RQ 或 Celery 等工作佇列，
伺服器重開也不會遺失工作，進度寫回 Supabase，前端用 Realtime 收狀態。
"""
import traceback
from pathlib import Path

from ..config import settings
from ..store import store
from . import analyze, audio, diarize, redact, transcribe


def process_interview(job_id: str):
    job = store.get_job(job_id)
    iv = store.get_interview(job.interview_id)
    step = "開始"
    try:
        store.update_job(job_id, status="running")
        store.update_interview(iv.id, status="processing")

        step = "精準轉錄"
        store.update_job(job_id, step=step)
        segs = transcribe.transcribe(iv.recording_path)

        step = "說話者分離"
        store.update_job(job_id, step=step)
        segs = diarize.assign_speakers(segs, diarize.diarize(iv.recording_path))

        step = "個資遮蔽"
        store.update_job(job_id, step=step)
        segments, mute = [], []
        for i, s in enumerate(segs):
            redacted, spans = redact.redact(s["text"], iv.participant_names)
            segments.append({"id": f"{iv.id}_s{i:04d}", "start": s["start"], "end": s["end"],
                             "speaker": s["speaker"], "text_raw": s["text"],
                             "text_redacted": redacted, "pii": spans})
            if spans:
                mute.append((s["start"], s["end"]))
        store.save_segments(iv.id, segments)
        if settings.MUTE_AUDIO and mute:
            src = Path(iv.recording_path)
            audio.mute_ranges(str(src), str(src.with_name(src.stem + "_muted" + src.suffix)), mute)

        step = "AI 分析"
        store.update_job(job_id, step=step)
        result = analyze.run_analysis(iv.id, segments)
        store.save_findings(iv.id, result.findings)

        store.update_job(job_id, status="done", step="完成", warnings=result.warnings)
        store.update_interview(iv.id, status="ready")
    except Exception as e:
        traceback.print_exc()
        store.update_job(job_id, status="failed", error=f"{step}失敗：{e}")
        store.update_interview(iv.id, status="failed")
