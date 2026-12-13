"""訪談、錄影上傳、處理進度、逐字稿、AI 結果確認、客戶報告。"""
import shutil

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile

from ..auth import get_current_user, require_roles
from ..config import settings
from ..pipeline import coverage
from ..pipeline.runner import process_interview
from ..schemas import (ClientReport, ClientReportSection, CoverageRequest, CoverageResponse,
                       Finding, Interview, InterviewCreate, Job, ReportFinding, ReviewAction,
                       Segment, User)
from ..agents.store import store as model_store
from ..store import store

router = APIRouter(prefix="/api", tags=["訪談"])

ALLOWED_EXT = {".mp4", ".webm", ".mov", ".m4a", ".mp3", ".wav"}
CONFIRMED = ("accepted", "edited")


def _get_interview(interview_id: str) -> Interview:
    iv = store.get_interview(interview_id)
    if not iv:
        raise HTTPException(404, "找不到這場訪談")
    return iv


@router.post("/interviews", response_model=Interview)
def create_interview(data: InterviewCreate, user: User = Depends(require_roles("researcher"))):
    """建立訪談。正式版可由前端直接寫 Supabase，這支主要給測試與示範用。"""
    return store.create_interview(data)


@router.get("/interviews/{interview_id}", response_model=Interview)
def get_interview(interview_id: str, user: User = Depends(require_roles("researcher", "team"))):
    return _get_interview(interview_id)


@router.post("/interviews/{interview_id}/recording", response_model=Job, status_code=202)
def upload_recording(interview_id: str, bg: BackgroundTasks, file: UploadFile = File(...),
                     user: User = Depends(require_roles("researcher"))):
    """③ 錄影上傳：收到檔案就回傳工作編號，處理在背景進行。
    正式版：前端直接上傳到 Supabase Storage，這裡改收檔案路徑。"""
    iv = _get_interview(interview_id)
    ext = "." + file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_EXT:
        raise HTTPException(400, f"不支援的檔案格式，請上傳 {'、'.join(sorted(ALLOWED_EXT))}")
    folder = settings.STORAGE_DIR / iv.id
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"recording{ext}"
    with path.open("wb") as f:
        shutil.copyfileobj(file.file, f)
    store.update_interview(iv.id, recording_path=str(path))
    job = store.create_job(iv.id)
    bg.add_task(process_interview, job.id)
    return job


@router.get("/jobs/{job_id}", response_model=Job)
def get_job(job_id: str, user: User = Depends(require_roles("researcher", "team"))):
    """處理進度：前端每幾秒問一次（正式版改用 Supabase Realtime）"""
    job = store.get_job(job_id)
    if not job:
        raise HTTPException(404, "找不到這個工作")
    return job


@router.get("/interviews/{interview_id}/transcript", response_model=list[Segment])
def get_transcript(interview_id: str, user: User = Depends(require_roles("researcher", "team"))):
    """依角色給資料：研究員看原文，團隊看遮蔽後的逐字稿，客戶不能看。"""
    _get_interview(interview_id)
    full = user.role == "researcher"
    return [Segment(id=s["id"], start=s["start"], end=s["end"], speaker=s["speaker"],
                    text=s["text_raw"] if full else s["text_redacted"],
                    pii=s["pii"] if full else [])
            for s in store.get_segments(interview_id)]


@router.get("/interviews/{interview_id}/findings", response_model=list[Finding])
def list_findings(interview_id: str, user: User = Depends(require_roles("researcher", "team"))):
    """AI 分析結果（含待確認的）。每一條的 segment_ids 可以連回逐字稿出處。"""
    _get_interview(interview_id)
    return store.list_findings(interview_id)


@router.patch("/findings/{finding_id}", response_model=Finding)
def review_finding(finding_id: str, body: ReviewAction,
                   user: User = Depends(require_roles("researcher"))):
    """確認流程：研究員採納、修改或駁回 AI 結果。確認後才會出現在報告裡。"""
    f = store.get_finding(finding_id)
    if not f:
        raise HTTPException(404, "找不到這條分析結果")
    if body.action == "edit":
        if not body.text:
            raise HTTPException(400, "修改時要附上新的文字")
        return store.update_finding(finding_id, status="edited", text=body.text)
    return store.update_finding(finding_id, status="accepted" if body.action == "accept" else "rejected")


@router.get("/interviews/{interview_id}/report", response_model=ClientReport)
def client_report(interview_id: str, user: User = Depends(get_current_user)):
    """客戶／決策者看的報告：只有研究員確認過的結論，引用的片段一律是遮蔽後文字。"""
    iv = _get_interview(interview_id)
    segs = {s["id"]: s for s in store.get_segments(interview_id)}
    findings = [ReportFinding(text=f.text, topic=f.topic,
                              quotes=[segs[i]["text_redacted"] for i in f.segment_ids if i in segs])
                for f in store.list_findings(interview_id) if f.status in CONFIRMED]
    report = ClientReport(interview_id=iv.id, title=iv.title, findings=findings)

    # 有核准的報告稿就優先提供，但只給客戶安全的欄位
    draft = model_store.latest_approved_report(interview_id)
    if draft is None:
        return report
    confirmed_ids = {f.id for f in store.list_findings(interview_id) if f.status in CONFIRMED}
    cited = {fid for s in draft.sections for fid in s.source_finding_ids}
    if not cited or not cited <= confirmed_ids:
        # 核准後研究員又撤回了某條結論：這份稿已過期，退回只顯示確認過的結論
        return report
    report.source = "approved_draft"
    report.title = draft.title
    report.executive_summary = draft.executive_summary
    report.approved_at = draft.reviewed_at
    report.sections = [ClientReportSection(heading=s.heading, text=s.text,
                                           quotes=[segs[i]["text_redacted"] for i in s.source_segment_ids
                                                   if i in segs])
                       for s in draft.sections]
    return report


@router.post("/interviews/{interview_id}/coverage-check", response_model=CoverageResponse)
def coverage_check(interview_id: str, body: CoverageRequest,
                   user: User = Depends(require_roles("researcher", "team"))):
    """② AI 漏問檢核：按下「結束訪談」前呼叫，列出大綱裡還沒問到的題目。
    訪談中：傳入 Web Speech API 的即時逐字稿；訪談後：不傳，用處理好的逐字稿。"""
    iv = _get_interview(interview_id)
    if not iv.outline:
        raise HTTPException(400, "這場訪談沒有設定大綱")
    if body.transcript:
        utterances = [u for u in body.transcript.splitlines() if u.strip()]
    else:
        utterances = [s["text_redacted"] for s in store.get_segments(interview_id)
                      if s["speaker"] in ("主訪", "副訪")]
    items, generator = coverage.check_with_generator(iv.outline, utterances)
    return CoverageResponse(missing=[i["question"] for i in items if not i["covered"]], items=items,
                            generator=generator)
