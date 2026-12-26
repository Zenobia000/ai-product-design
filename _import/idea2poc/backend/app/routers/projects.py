"""專案層：上傳專案、流程總覽、花費上限（契約 §2.1、§2.5）。

已是真的：上傳（檢查、解壓、保存、版本）、phase、paused、POST /budget。
/flow 的人設、計畫與每一輪與改版也是真的。上傳的網站還不能預覽，也還沒判斷 AI 能不能改。
"""
from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.routing import APIRoute

from .. import budget, bundle, db, failure, lifecycle, site_preview, untrusted, uploads
from .. import phase as phase_mod
from ..discovery_schemas import ProjectSnapshot, documents
from ..iteration.schemas import (BackTarget, BudgetBody, BudgetState, Flow, Impact, ImpactItem, UploadedVersion,
                                 UploadFileIn, UploadLimits, UploadProject, UploadVersion, Version)
from ..iteration import changes, closing
from ..testing import documents as testing_docs, runs, store
from .common import CODES, READ, errors, fail, need, need_write, require_live



class LimitedBody(APIRoute):
    """讀內容之前先看長度：FastAPI 會把整個 JSON 收進記憶體才呼叫端點，等到端點裡再檢查就太晚了。"""
    def get_route_handler(self):
        handler = super().get_route_handler()

        async def limited(request: Request):
            size = request.headers.get("content-length", "")
            if "transfer-encoding" in request.headers or not size.isdecimal():      # 分段傳送時不知道總長度；兩個都帶時，伺服器以分段為準
                raise fail("length_required")
            if len(size) > 12 or int(size) > uploads.MAX_BODY_BYTES:
                raise fail("upload_too_large", max_bytes=uploads.MAX_UPLOAD_BYTES)
            return await handler(request)
        return limited


router = APIRouter(prefix="/api", tags=["projects"])
upload_router = APIRouter(prefix="/api", tags=["projects"], route_class=LimitedBody)
UPLOAD_ERRORS = ("length_required", "external_not_allowed", "upload_too_large", "upload_bad_format", "upload_no_entry_html", "upload_unsafe_path", "upload_too_many_files", "upload_busy", "storage_full")


def paused_state(p: dict, failed: Optional[dict]) -> Optional[dict]:
    """資料庫仍記 failed（graph.py 的行為不變）；前端看到 paused 就顯示暫停，不顯示失敗。"""
    if (failed or {}).get("kind") != "budget" and not store.paused_jobs(p["id"]):      # 人設、計畫等產生工作碰到上限時，專案本身沒有失敗
        return None
    b = budget.status(p["id"], p["options"])
    return {"reason": "budget_exceeded", "limit_usd": b["limit_usd"], "spent_usd": b["spent_usd"]}


def upload_snapshot(p: dict, stub: Optional[str] = None) -> dict:
    """鍵與 0→1 的 snapshot 相同；沒有五階段，所以 stage＝None、stages＝[]。"""
    paused = paused_state(p, failure.for_project(p))      # 與 0→1 同一套：C 線在產生工作碰到上限時記成 kind=budget
    closed = lifecycle.is_closed(p)
    tested = any(r["status"] in ("completed", "stopped") for r in store.list_runs(p["id"]))
    if stub == "paused":
        paused = {"reason": "budget_exceeded", "limit_usd": 3.0, "spent_usd": 3.02}
    return {"id": p["id"], "title": p["title"], "idea": p["idea"], "status": p["status"], "stage": None, "short_title": p["title"],
            "mode": "1to100", "status_label": "1→100・已結案" if closed else "1→100・內測與改版" if tested else "1→100・準備內測", "pending_action": None, "stale_artifacts": [], "round": p["round"],
            "stages": [], "waiting_for": None, "pending_checkpoint": None, "error": p["error"], "failure": None, "regenerating": None,
            "phase": phase_mod.compute("1to100", p["status"], finished=closed, revision_open=changes.current(p["id"]) is not None, last_step=changes.last_step(p["id"])), "paused": paused, "created_at": p["created_at"], "updated_at": p["updated_at"]}


def _accept(pid_for, f: UploadFileIn) -> tuple[str, dict]:
    try:
        return uploads.accept(pid_for, f.name, f.data)
    except uploads.UploadError as e:
        raise fail(e.code, **e.extra)


@router.get("/upload-limits", response_model=UploadLimits)
def upload_limits():
    return UploadLimits(max_bytes=uploads.MAX_UPLOAD_BYTES, max_file_bytes=uploads.MAX_FILE_BYTES, max_unpacked_bytes=uploads.MAX_UNPACKED_BYTES,
                        max_files=uploads.MAX_FILES, extensions=list(uploads.EXTENSIONS))


@router.get("/projects/{pid}/versions", response_model=list[Version], responses=READ)
def list_versions(pid: str):
    """上傳專案的 preview_url 還是 null：要先有隔離的預覽來源（契約 §3.4）。"""
    p = need(pid)
    if p["mode"] == "1to100":
        return [Version(version=r["version"], source="revision" if (made := (db.get_artifact(pid, uploads.ARTIFACT, r["version"]) or {}).get("revision_id")) else "upload", revision_id=made or None,
                        preview_url=site_preview.url(pid, r["version"]), created_at=r["created_at"]) for r in db.list_artifact_rows(pid) if r["type"] == uploads.ARTIFACT]
    out = []
    for r in db.list_artifact_rows(pid):
        if r["type"] == "poc_build":
            v = r["version"]
            out.append(Version(version=v, source="prototype", preview_url=untrusted.preview_url(pid, db.get_artifact(pid, "poc_build", v) or {}) or None,
                               download_url=f"/api/projects/{pid}/poc.html?version={v}", stale=bool(r["stale"]), created_at=r["created_at"]))
    return out


@upload_router.post("/projects/upload", status_code=201, response_model=None, responses={**documents(ProjectSnapshot, 201), **errors("replay_mode", *UPLOAD_ERRORS)})
def upload_project(body: UploadProject) -> dict:
    require_live()
    if not body.external_ok:
        raise fail("external_not_allowed")
    made: list[dict] = []

    def create() -> str:
        made.append(db.create_project(body.description, body.name, {}, mode="1to100"))
        return made[0]["id"]
    try:
        _accept(create, body.file)
    except Exception:
        if made:                               # 存檔失敗：不留下空專案
            bundle.delete_project(made[0]["id"])
        raise
    return upload_snapshot(made[0])


@upload_router.post("/projects/{pid}/uploads", status_code=201, response_model=UploadedVersion,
             responses=errors("project_not_found", "replay_mode", "project_closed", *UPLOAD_ERRORS, "wrong_mode", "run_active", "revision_running"))
def upload_version(pid: str, body: UploadVersion):
    if need_write(pid)["mode"] != "1to100":
        raise fail("wrong_mode")
    if not body.external_ok:
        raise fail("external_not_allowed")
    if any(r["status"] == "running" for r in store.list_revisions(pid)):
        raise fail("revision_running")
    return UploadedVersion(version=_accept(lambda: pid, body.file)[1]["version"])


@router.post("/projects/{pid}/budget", response_model=BudgetState, responses=errors("project_not_found", "replay_mode", "project_closed", "budget_too_low"))
def raise_budget(pid: str, body: BudgetBody, request: Request):
    """只管 0→1 與改版；一輪內測的上限用 /testing/runs/{rid}/resume。"""
    p = need_write(pid)
    if body.limit_usd <= budget.spent(pid):
        raise fail("budget_too_low", spent_usd=budget.spent(pid))
    failed = failure.for_project(p)
    paused, stopped = paused_state(p, failed) is not None, (failed or {}).get("kind") == "budget"
    db.update_project(pid, options={**(p["options"] or {}), "budget_usd": body.limit_usd})
    now = db.get_project(pid)
    resumed = closing.resume_paused(now, request.app.state.orch) or any([testing_docs.resume_paused(now), changes.resume_paused(now)])      # 先看結案：要接著結案，就不接續其他停著的人設、計畫、方案或改版
    if stopped and p["mode"] != "1to100":          # 上傳專案沒有 LangGraph 流程；重新開始產生工作由 C 線接
        request.app.state.orch.retry(pid)          # LangGraph 從停下的節點接續，前面的結果不重做
    return BudgetState(**budget.status(pid), resumed=paused or resumed)


_ITEMS = [("personas", "人設"), ("plan", "測試計畫"), ("report", "內測報告"), ("proposals", "改版方案"), ("closing_prd", "結案 PRD")]


def _later(pid: str, first: int) -> list[ImpactItem]:
    """從第 first 項起，已經有內容的才會過期；還沒做的不列。"""
    out = []
    for item, label in _ITEMS[first:]:
        n = sum(r["result"] is not None for r in store.list_runs(pid)) if item == "report" else (store.get_doc(pid, item) or {}).get("version", 0)
        if n:
            out.append(ImpactItem(item=item, label=label, version=None if item == "report" else n))
    return out


@router.get("/projects/{pid}/impact", response_model=Impact, responses=errors("project_not_found", "not_found"))
def get_impact(pid: str, step: Literal["personas", "plan", "proposals", "checkpoint"], checkpoint_id: Optional[str] = None):
    """哪些已有的內容會標過期；退回把關點另附重跑階段與花費（沿用 reopen-preview）。"""
    need(pid)
    if step != "checkpoint":
        return Impact(step=step, will_stale=_later(pid, {"personas": 1, "plan": 2, "proposals": 4}[step]))      # 換方案不影響已完成的報告
    from .. import main
    cp = db.get_checkpoint(checkpoint_id or "")
    if not cp or cp["project_id"] != pid:
        raise fail("not_found")
    try:
        _, _, plan = main._reopen_plan(pid, cp["id"])
    except HTTPException as e:
        return Impact(step=step, will_stale=[], blocked={"code": "checkpoint_unavailable", "message": str(e.detail)})
    reason = plan["blocked_reason"]
    keep = {"select_style": 2, "select_mvp": 1}.get(cp["kind"], 0)     # 契約 §2.2：只有依據的決定被撤回才過期
    return Impact(step=step, reruns=[r["label"] for r in plan["rerun_stages"]], estimated_cost_usd=plan["estimated_cost_usd"] if plan["rerun_stages"] else None,
                  will_stale=[ImpactItem(item="discovery", label="0→1 後續結果")] + _later(pid, keep),
                  blocked={"code": "reopen_blocked", "message": reason} if reason else None)


_FLOW = {  # 狀態 → (phase, 進行中, 暫停中, 擋住的原因, 可做的動作)
    "testing": ("testing", None, None, ["personas_not_confirmed", "plan_not_confirmed"], ["generate_personas", "back"]),
    "ready": ("testing", None, None, [], ["start_run", "back"]),
    "running": ("testing", "run_demo-running", None, ["run_active"], ["stop_run"]),
    "paused": ("testing", None, "run_demo-paused", ["run_paused"], ["resume_run", "stop_run"]),
    "tested": ("testing", None, None, [], ["propose", "retest", "revise", "back", "finish"]),
    "iteration": ("iteration", None, None, [], ["select_proposal", "retest", "revise", "back", "finish"]),
    "closed": ("closed", None, None, ["project_closed"], ["reopen"]),
}


@router.get("/projects/{pid}/flow", response_model=Flow, responses=READ)
def get_flow(pid: str, stub: Optional[Literal["testing", "ready", "running", "paused", "tested", "iteration", "closed"]] =
             Query(None, alias="_stub", include_in_schema=False)):
    from .. import main
    p = need(pid)
    snap = main.snapshot(pid)
    if stub:
        phase, active, paused, blockers, actions = _FLOW[stub]
    elif snap["phase"] == "closed":
        phase, active, paused, blockers, actions = _FLOW["closed"]
    else:                                   # 0→1：停在 trial 才能準備內測
        mine = next(iter(store.list_runs(pid, unfinished=True)), None)
        paused = mine["id"] if mine and mine["status"] == "paused_budget" else None
        phase, active = snap["phase"], mine["id"] if mine and not paused else None
        testable = snap["mode"] == "1to100" or (snap["pending_checkpoint"] or {}).get("kind") == "trial"
        blockers = testing_docs.blockers(pid) if testable else ["prototype_not_ready"]
        actions = ["generate_personas"] if testable else []
        if testable and not any(b.startswith("personas_") for b in blockers):
            actions.append("generate_plan")
        busy = store.busy(pid)
        if busy:
            blockers = [*blockers, busy.code]
        if not blockers:
            actions.append("start_run")
        if "start_run" in actions and store.list_runs(pid):
            actions.append("retest")
        actions += changes.actions(p) + (["finish"] if closing.can_finish(p) else [])
        actions += ["resume_run", "stop_run"] if paused else ["stop_run"] if active else []
        actions += (["decide_checkpoint"] if snap["pending_checkpoint"] else []) + (["back"] if phase in ("testing", "iteration") else [])
    back = [BackTarget(step="personas", label="人設"), BackTarget(step="plan", label="測試計畫")] if "back" in actions else []
    if "select_proposal" in actions:
        back.append(BackTarget(step="proposals", label="改版方案"))
    if "back" in actions and snap["mode"] == "0to1":
        back += [BackTarget(step="checkpoint", label=c["question"], checkpoint_id=c["id"], needs_cost_ack=True)
                 for c in db.list_checkpoints(pid) if c["status"] == "decided" and not c["superseded"]]
    return Flow(phase=phase, last_event_id=db.last_event_id(pid), current_version=uploads.latest(pid) or None if snap["mode"] == "1to100" else (db.current_artifact(pid, "poc_build") or {}).get("version"),
                default_run_budget_usd=runs.default_budget(), active_run_id=active, paused_run_id=paused, blockers=[{"code": c, "message": CODES[c][1]} for c in blockers], actions=actions, back_targets=back, history=lifecycle.history(pid))
