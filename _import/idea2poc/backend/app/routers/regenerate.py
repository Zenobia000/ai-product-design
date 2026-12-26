"""重新產生這一步：停在 select_pain／debate_decide／select_mvp／select_style 時，帶一句說明讓同一個 Agent 再做一次。
設計見 docs/06_api/MVP-regenerate-steps.md。"""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field

from shared.limits import MAX_NOTE      # 端點收的和模型看到的同一個上限
from .. import budget, db, events, graph, lifecycle
from ..iteration import changes
from .common import errors, fail, need, require_live

router = APIRouter(prefix="/api/projects/{pid}/checkpoints/{cid}")


class RegeneratePreview(BaseModel):
    estimated_cost_usd: Optional[float] = Field(description="這一步上一次成功的實際花費，和實測過的金額取較大的；沒有紀錄是 null")
    remaining_usd: float
    will_mark_stale: list[str] = Field(description="這次按下去才會新標成過期的交接物；停在把關點時後面沒有新產出")
    blocked_reason: Optional[str]


class RegenerateBody(BaseModel):
    note: str = Field("", description=f"最多 {MAX_NOTE} 字")


# 真的模型實際花過的金額（美元，2026-12-25 重新產生一次）。上一次的紀錄可能是第一次產生、比較便宜，取兩者較大的，預估才不會偏低
MEASURED = {"research": 0.0237, "persona_debate": 0.0073}


def _estimate(task: str, last: float) -> float:
    from backend.agents.common import llm
    return last if llm.is_mock() else max(last, MEASURED.get(task, 0.0))


def _plan(pid: str, cid: str) -> tuple[dict, dict, Optional[tuple[str, str]]]:
    """回（專案, 把關點, 不能做的原因）；原因是（錯誤碼, 訊息）。"""
    from .. import main
    p = need(pid)
    cp = db.get_checkpoint(cid)
    if not cp or cp["project_id"] != pid:
        raise fail("checkpoint_not_found")
    blocked: Optional[tuple[str, str]] = None
    if main.mode() == "replay":
        blocked = ("replay_mode", "回放模式不能修改專案")
    elif lifecycle.is_closed(p):
        blocked = ("project_closed", "專案已結案，請先重新打開")
    elif changes.testing_now(pid):                  # 和送決定、撤回同一條規則；因花費上限暫停的一輪不算
        blocked = ("run_active", "內測進行中，這一輪結束或停止後才能重新產生")
    elif cp["kind"] not in graph.REGEN_READY:
        blocked = ("checkpoint_not_waiting", "這一步還不能重新產生")
    elif not (cp["status"] == "pending" and not cp["superseded"] and p["status"] == "waiting"
              and (p["waiting_for"] or {}).get("checkpoint_id") == cid):
        blocked = ("checkpoint_not_waiting", "目前不是停在這一步")
    elif budget.status(pid, p["options"])["exceeded"]:
        blocked = ("budget_exceeded", "花費到上限，調高後才能重新產生")
    return p, cp, blocked


@router.get("/regenerate-preview", response_model=RegeneratePreview, responses=errors("project_not_found", "checkpoint_not_found"))
def regenerate_preview(pid: str, cid: str):
    p, cp, blocked = _plan(pid, cid)
    task = graph.REGEN_TASK.get(cp["kind"])
    last = db.last_task_stats(pid, [task]) if task else {}
    return {"estimated_cost_usd": _estimate(task, last[task]["cost_usd"]) if task in last else None,
            "remaining_usd": budget.status(pid, p["options"])["remaining_usd"],
            "will_mark_stale": [], "blocked_reason": blocked[1] if blocked else None}


@router.post("/regenerate", status_code=202,
             responses=errors("project_not_found", "checkpoint_not_found", "replay_mode", "project_closed",
                              "checkpoint_not_waiting", "budget_exceeded", "feedback_required", "note_too_long", "run_active"))
async def regenerate(pid: str, cid: str, body: RegenerateBody, request: Request, wait: bool = False):
    from .. import main
    require_live()
    _, _, blocked = _plan(pid, cid)
    if blocked:
        raise fail(*blocked)
    note = body.note.strip()
    if not note:
        raise fail("feedback_required")
    if len(note) > MAX_NOTE:
        raise fail("note_too_long", f"說明最多 {MAX_NOTE} 字，目前 {len(note)} 字")
    mine = {"option_ids": [graph.REGENERATE], "text": note}
    if not db.claim_decision(pid, cid, mine, supersede=True):   # 連按兩次、或同時送出決定：只有一個贏
        return main.snapshot(pid)
    try:
        db.add_message(pid, "user", f"（重新產生）{note}", meta={"checkpoint_id": cid, "regenerate": True})
        events.emit(pid, "checkpoint_decided", db.get_checkpoint(cid))
    finally:                                        # 紀錄寫不進去也要讓流程往下走，不然專案一直顯示執行中
        fut = request.app.state.orch.resume(pid, {**mine, "images": []})
    await main._maybe_wait(fut, wait)
    return main.snapshot(pid)
