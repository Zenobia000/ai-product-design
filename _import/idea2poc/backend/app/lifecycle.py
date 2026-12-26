"""結案與重新打開。結案後哪些動作還能做，全部寫在 AFTER_CLOSE 這張表（契約 §2.4）。

兩種 reopen 不要混淆：
- POST /checkpoints/{cid}/reopen：撤回某個決定，從那一步重做，會花錢。結案後不能用。
- POST /iteration/reopen：重新打開已結案的專案，只解除結案，不呼叫模型。
"""
from __future__ import annotations

from concurrent.futures import TimeoutError as FutureTimeout
from typing import Literal, Optional

from fastapi import Request

from . import db, events

Rule = Literal["block", "allow", "resend", "no_project"]
_P = "/api/projects/{pid}"
_REDO = "會推進或重做 0→1 流程，可能產生模型費用"
_EVIDENCE = "會改變結案依據的真人資料"
_TEST = "會改變或新增內測內容，可能產生模型費用"
AFTER_CLOSE: dict[tuple[str, str], tuple[Rule, str]] = {      # 每個非 GET 端點都要列規則與理由；漏列時測試會失敗，執行時一律當成拒絕
    ("POST", "/api/projects"): ("no_project", "建立新專案，不碰既有專案"),
    ("POST", "/api/projects/upload"): ("no_project", "建立新專案，不碰既有專案"),
    ("POST", "/api/projects/import"): ("no_project", "整包還原。只有明確帶 force=true 才會覆蓋同編號的專案，包含已結案的；失敗時舊專案不變"),
    ("POST", "/api/poc/ask"): ("no_project", "展示已結案的原型時仍需要；不改專案內容，費用記在該專案，另有每日次數上限"),
    ("POST", "/api/poc/fill"): ("no_project", "展示已結案的原型時仍需要；不改專案內容，費用記在該專案，另有每日次數上限"),

    ("POST", f"{_P}/messages"): ("block", _REDO),
    ("POST", f"{_P}/checkpoints/{{cid}}/decision"): ("resend", "重送同一個決定只回目前狀態，讓斷線重試不會看到錯誤；不同的決定由端點拒絕"),
    ("POST", f"{_P}/checkpoints/{{cid}}/reopen"): ("block", _REDO + "；要先重新打開專案"),
    ("POST", f"{_P}/checkpoints/{{cid}}/regenerate"): ("block", _REDO + "；要先重新打開專案"),
    ("POST", f"{_P}/retry"): ("block", _REDO),
    ("POST", f"{_P}/interview/sessions"): ("block", _EVIDENCE),
    ("POST", f"{_P}/real-evidence/files"): ("block", _EVIDENCE),
    ("DELETE", f"{_P}/real-evidence/files/{{fid}}"): ("block", _EVIDENCE),
    ("POST", f"{_P}/real-evidence/extract"): ("block", _EVIDENCE + "，而且會呼叫模型"),
    ("POST", f"{_P}/real-evidence/testimonies/{{tid}}/review"): ("block", _EVIDENCE),

    ("POST", f"{_P}/budget"): ("block", "結案後沒有要繼續的工作，不需要調高花費上限"),
    ("POST", f"{_P}/uploads"): ("block", "會產生新版本，結案時的版本就不再是最新版"),

    ("POST", f"{_P}/testing/personas/generate"): ("block", _TEST),
    ("PUT", f"{_P}/testing/personas"): ("block", _TEST),
    ("POST", f"{_P}/testing/personas/confirm"): ("block", _TEST),
    ("POST", f"{_P}/testing/plan/generate"): ("block", _TEST),
    ("PUT", f"{_P}/testing/plan"): ("block", _TEST),
    ("POST", f"{_P}/testing/plan/confirm"): ("block", _TEST),
    ("POST", f"{_P}/testing/runs"): ("block", _TEST),
    ("POST", f"{_P}/testing/runs/{{rid}}/stop"): ("allow", "只會停止花費，任何時候都要能用"),
    ("POST", f"{_P}/testing/runs/{{rid}}/resume"): ("block", _TEST),
    ("POST", f"{_P}/testing/runs/{{rid}}/analysis"): ("block", _TEST),

    ("POST", f"{_P}/iteration/proposals"): ("block", "會呼叫模型產生新方案"),
    ("POST", f"{_P}/iteration/proposals/{{proposal_id}}/select"): ("block", "會開始改版，產生新版本與模型費用"),
    ("POST", f"{_P}/iteration/next"): ("block", "會再測、改版、退回或再次結案"),
    ("POST", f"{_P}/iteration/reopen"): ("allow", "解除結案的唯一方式；不呼叫模型"),
    ("POST", f"{_P}/iteration/closing-prd/cancel"): ("block", "結案後沒有停下的結案可以放棄"),
    ("PUT", f"{_P}/iteration/closing-prd"): ("allow", "上線成效在結案之後才會有；只存人填的內容"),
}


def is_closed(p: dict) -> bool:
    return p["status"] == "delivered"


def guard(request: Request) -> None:
    """掛在整個 app 上。先於欄位檢查，所以結案後一律先回 project_closed。回放模式由各端點自己擋。"""
    from . import main
    from .routers.common import fail
    pid = request.path_params.get("pid")
    if not pid or request.method in ("GET", "HEAD", "OPTIONS") or main.mode() == "replay":
        return
    if AFTER_CLOSE.get((request.method, request.scope["route"].path), ("block", ""))[0] != "block":
        return
    p = db.get_project(pid)
    if p and is_closed(p):
        raise fail("project_closed")


def close_upload(pid: str) -> None:
    """上傳專案結案；結案 PRD 產生成功後呼叫。0→1 由 graph 的 deliver 結案。"""
    db.update_project(pid, status="delivered", waiting_for=None)
    events.emit(pid, "project_closed", {})


def history(pid: str) -> list[dict]:
    names = {"delivered": "closed", "project_closed": "closed", "project_reopened": "reopened"}
    return [{"action": names[e["type"]], "at": e["created_at"]} for e in db.events_after(pid, 0) if e["type"] in names]


def reopen(pid: str, orch, reason: str = "", timeout: float = 30.0) -> None:
    """只解除結案：不重跑、不花錢，版本與報告都不動。0→1 會在 trial 重新等使用者決定。"""
    from .routers.common import fail
    p = db.get_project(pid)
    if not is_closed(p):
        raise fail("project_not_closed")
    trial: Optional[dict] = None
    if p["mode"] != "1to100":
        trial = next((c for c in reversed(db.list_checkpoints(pid)) if c["kind"] == "trial" and c["status"] == "decided" and not c["superseded"]), None)
        lg = db.get_checkpoint_lg_id(trial["id"]) if trial else None
        if not lg or not orch.has_snapshot(pid, lg):      # 例如用新編號匯入的專案，沒有流程快照
            raise fail("reopen_unavailable")
    if not db.claim_closed(pid, "running" if trial else "created"):      # 連按兩次只有一次算數
        raise fail("project_not_closed")

    def unclose() -> None:
        if trial:
            db.supersede_checkpoint(trial["id"])      # 只作廢「接受」這個決定；不用 reopen_cascade，它會把之後的內容標過期
        events.emit(pid, "project_reopened", {"reason": reason})
    if not trial:
        unclose()
        return
    try:
        fut = orch.reopen(pid, lg, trial["id"], unclose)
    except BaseException:
        db.update_project(pid, status="delivered")
        raise
    try:
        fut.result(timeout)
    except FutureTimeout:
        return
    if is_closed(db.get_project(pid)):      # 途中出錯，已恢復成結案
        raise fail("reopen_failed")
