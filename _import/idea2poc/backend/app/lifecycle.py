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
AFTER_CLOSE: dict[tuple[str, str], Rule] = {      # 每個非 GET 端點都要列；漏列時測試會失敗
    # 不屬於某個既有專案
    ("POST", "/api/projects"): "no_project",
    ("POST", "/api/projects/import"): "no_project",
    ("POST", "/api/projects/upload"): "no_project",
    # 原型裡的 AI 功能：結案後原型仍可操作；不改專案資料，另有自己的次數與花費上限
    ("POST", "/api/poc/ask"): "no_project",
    ("POST", "/api/poc/fill"): "no_project",
    # 0→1
    ("POST", f"{_P}/messages"): "block",
    ("POST", f"{_P}/checkpoints/{{cid}}/decision"): "resend",      # 只有重送同一個決定會回目前狀態，不會再做一次
    ("POST", f"{_P}/checkpoints/{{cid}}/reopen"): "block",
    ("POST", f"{_P}/retry"): "block",
    ("POST", f"{_P}/interview/sessions"): "block",
    ("POST", f"{_P}/real-evidence/files"): "block",
    ("DELETE", f"{_P}/real-evidence/files/{{fid}}"): "block",
    ("POST", f"{_P}/real-evidence/extract"): "block",
    ("POST", f"{_P}/real-evidence/testimonies/{{tid}}/review"): "block",
    # 專案
    ("POST", f"{_P}/budget"): "block",
    ("POST", f"{_P}/uploads"): "block",
    # 內測
    ("POST", f"{_P}/testing/personas/generate"): "block",
    ("PUT", f"{_P}/testing/personas"): "block",
    ("POST", f"{_P}/testing/personas/confirm"): "block",
    ("POST", f"{_P}/testing/plan/generate"): "block",
    ("PUT", f"{_P}/testing/plan"): "block",
    ("POST", f"{_P}/testing/plan/confirm"): "block",
    ("POST", f"{_P}/testing/runs"): "block",
    ("POST", f"{_P}/testing/runs/{{rid}}/stop"): "allow",          # 任何時候都要能停止花費
    ("POST", f"{_P}/testing/runs/{{rid}}/resume"): "block",
    ("POST", f"{_P}/testing/runs/{{rid}}/analysis"): "block",
    # 改版
    ("POST", f"{_P}/iteration/proposals"): "block",
    ("POST", f"{_P}/iteration/proposals/{{proposal_id}}/select"): "block",
    ("POST", f"{_P}/iteration/next"): "block",
    ("POST", f"{_P}/iteration/reopen"): "allow",
    ("PUT", f"{_P}/iteration/closing-prd"): "allow",               # 上線成效本來就是結案之後才有
}


def is_closed(p: dict) -> bool:
    return p["status"] == "delivered"


def guard(request: Request) -> None:
    """掛在整個 app 上。先於欄位檢查，所以結案後一律先回 project_closed。回放模式由各端點自己擋。"""
    from . import main
    from .routers.common import fail
    rule = AFTER_CLOSE.get((request.method, request.scope["route"].path))
    if rule != "block" or main.mode() == "replay":
        return
    p = db.get_project(request.path_params["pid"])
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
    events.emit(pid, "project_reopened", {"reason": reason})
    if trial:
        db.supersede_checkpoint(trial["id"])      # 只作廢「接受」這個決定；不用 reopen_cascade，它會把之後的內容標過期
        try:
            orch.reopen(pid, lg, trial["id"]).result(timeout)
        except FutureTimeout:
            pass
