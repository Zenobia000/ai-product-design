"""專案層：上傳專案、流程總覽、花費上限（契約 §2.1、§2.5）。

已是真的：建立上傳專案的資料列、phase、paused、POST /budget。
還是假的：上傳的檔案會直接丟棄，不解壓也不檢查（C 線、R2 審查）；/uploads 與 /flow 的內測部分。
"""
from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, HTTPException, Query, Request

from .. import budget, db, failure
from .. import phase as phase_mod
from ..iteration.schemas import BackTarget, BudgetBody, BudgetState, Flow, Impact, ImpactItem, UploadedVersion, UploadProject, UploadVersion
from .common import CODES, READ, errors, fail, need, need_write, require_live

router = APIRouter(prefix="/api/projects", tags=["projects"])


def paused_state(p: dict, failed: Optional[dict]) -> Optional[dict]:
    """資料庫仍記 failed（graph.py 的行為不變）；前端看到 paused 就顯示暫停，不顯示失敗。"""
    if (failed or {}).get("kind") != "budget":
        return None
    b = budget.status(p["id"], p["options"])
    return {"reason": "budget_exceeded", "limit_usd": b["limit_usd"], "spent_usd": b["spent_usd"]}


def upload_snapshot(p: dict) -> dict:
    """鍵與 0→1 的 snapshot 相同；沒有五階段，所以 stage＝None、stages＝[]。"""
    return {"id": p["id"], "title": p["title"], "idea": p["idea"], "status": p["status"], "stage": None, "short_title": p["title"],
            "mode": "1to100", "status_label": "1→100・準備內測", "pending_action": None, "stale_artifacts": [], "round": p["round"],
            "stages": [], "waiting_for": None, "pending_checkpoint": None, "error": p["error"], "failure": None,
            "phase": phase_mod.compute("1to100", p["status"]), "paused": None, "created_at": p["created_at"], "updated_at": p["updated_at"]}


@router.post("/upload", status_code=201, responses=errors("external_not_allowed", "replay_mode"))
def upload_project(body: UploadProject) -> dict:
    require_live()
    if not body.external_ok:
        raise fail("external_not_allowed")
    return upload_snapshot(db.create_project(body.description, body.name, {}, mode="1to100"))


@router.post("/{pid}/uploads", status_code=201, response_model=UploadedVersion,
             responses=errors("project_not_found", "replay_mode", "project_closed", "external_not_allowed", "wrong_mode", "run_active"))
def upload_version(pid: str, body: UploadVersion):
    if need_write(pid)["mode"] != "1to100":
        raise fail("wrong_mode")
    if not body.external_ok:
        raise fail("external_not_allowed")
    return UploadedVersion(version=2, editable=True)


@router.post("/{pid}/budget", response_model=BudgetState, responses=errors("project_not_found", "replay_mode", "budget_too_low"))
def raise_budget(pid: str, body: BudgetBody, request: Request):
    """只管 0→1 與改版；一輪內測的上限用 /testing/runs/{rid}/resume。"""
    p = need_write(pid)
    if body.limit_usd <= budget.spent(pid):
        raise fail("budget_too_low", spent_usd=budget.spent(pid))
    paused = paused_state(p, failure.for_project(p)) is not None
    db.update_project(pid, options={**(p["options"] or {}), "budget_usd": body.limit_usd})
    if paused:
        request.app.state.orch.retry(pid)          # LangGraph 從停下的節點接續，前面的結果不重做
    return BudgetState(**budget.status(pid), resumed=paused)


_ITEMS = [("personas", "人設"), ("plan", "測試計畫"), ("report", "內測報告"), ("proposals", "改版方案"), ("closing_prd", "結案 PRD")]


@router.get("/{pid}/impact", response_model=Impact, responses=errors("project_not_found", "not_found"))
def get_impact(pid: str, step: Literal["personas", "plan", "proposals", "checkpoint"], checkpoint_id: Optional[str] = None):
    """退回把關點的重跑階段與花費是真的（沿用 reopen-preview）；其餘版本號是假資料。"""
    need(pid)
    if step != "checkpoint":
        after = {"personas": 1, "plan": 2, "proposals": 4}[step]      # 該步之後、會受影響的項目；換方案不影響已完成的報告
        return Impact(step=step, will_stale=[ImpactItem(item=i, label=n, version=1) for i, n in _ITEMS[after:]])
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
                  will_stale=[ImpactItem(item="discovery", label="0→1 後續結果")] + [ImpactItem(item=i, label=n, version=1) for i, n in _ITEMS[keep:]],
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


@router.get("/{pid}/flow", response_model=Flow, responses=READ)
def get_flow(pid: str, stub: Optional[Literal["testing", "ready", "running", "paused", "tested", "iteration", "closed"]] =
             Query(None, alias="_stub", include_in_schema=False)):
    from .. import main
    snap = main.snapshot(need(pid)["id"])
    if stub:
        phase, active, paused, blockers, actions = _FLOW[stub]
    elif snap["phase"] == "testing":
        phase, active, paused, blockers, actions = _FLOW["testing"]
    elif snap["phase"] == "closed":
        phase, active, paused, blockers, actions = _FLOW["closed"]
    else:                                   # 0→1：停在 trial 才能準備內測
        trial = (snap["pending_checkpoint"] or {}).get("kind") == "trial"
        phase, active, paused, blockers = snap["phase"], None, None, _FLOW["testing"][3] if trial else ["prototype_not_ready"]
        actions = (["generate_personas"] if trial else []) + (["decide_checkpoint"] if snap["pending_checkpoint"] else [])
    back = [BackTarget(step="personas", label="人設"), BackTarget(step="plan", label="測試計畫")] if "back" in actions else []
    if "select_proposal" in actions:
        back.append(BackTarget(step="proposals", label="改版方案"))
    if "back" in actions and snap["mode"] == "0to1":
        back += [BackTarget(step="checkpoint", label=c["question"], checkpoint_id=c["id"], needs_cost_ack=True)
                 for c in db.list_checkpoints(pid) if c["status"] == "decided" and not c["superseded"]]
    return Flow(phase=phase, last_event_id=db.last_event_id(pid), current_version=1 if snap["mode"] == "1to100" else (db.get_artifact(pid, "poc_build") or {}).get("version"),
                active_run_id=active, paused_run_id=paused, blockers=[{"code": c, "message": CODES[c][1]} for c in blockers], actions=actions, back_targets=back)
