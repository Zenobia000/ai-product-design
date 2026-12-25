"""0→1 從任一個曾經停在試用的版本出發改版（契約 §2.4）。

流程快照還在，所以不用複製檔案：回到那一版「等使用者試用」的位置，重新等一次決定，不重跑任何 Agent、不花錢。
和「撤回決定」不同：那之後的版本、報告都不標過期，之後仍可以再從它們出發。
"""
from __future__ import annotations

from .. import db


class CannotFork(RuntimeError):
    """目前不能從這一版出發。"""


def bases(pid: str, orch) -> dict[int, dict]:
    """可以出發的版本 → 那一版最近一次的試用關卡。"""
    out: dict[int, dict] = {}
    for cp in db.list_checkpoints(pid):
        v = (cp.get("context") or {}).get("poc_version")
        lg = db.get_checkpoint_lg_id(cp["id"]) if cp["kind"] == "trial" and v else None
        if lg and orch.has_snapshot(pid, lg):
            out[int(v)] = cp
    return out


def start_from(pid: str, version: int, orch, timeout: float = 30.0) -> dict:
    """回傳那一版重新等決定的試用關卡。失敗時專案留在原本的關卡。"""
    now = next((c for c in db.list_checkpoints(pid) if c["kind"] == "trial" and c["status"] == "pending" and not c["superseded"]), None)
    if not now:
        raise CannotFork("現在不是停在試用")
    if (now["context"] or {}).get("poc_version") == version:
        return now
    old = bases(pid, orch).get(version)
    if not old:
        raise CannotFork("這一版沒有可以回去的位置")
    if not db.claim_waiting(pid, "checkpoint"):
        raise CannotFork("現在不是停在試用")
    waiting = {"type": "checkpoint", "checkpoint_id": now["id"]}
    db.park_checkpoint(now["id"], True)          # 不收起來的話，流程會沿用目前的關卡，而不是開那一版的
    try:
        orch.reopen(pid, db.get_checkpoint_lg_id(old["id"]), old["id"]).result(timeout)
        new = next((c for c in reversed(db.list_checkpoints(pid)) if c["kind"] == "trial" and c["status"] == "pending" and not c["superseded"]), None)
        if not new or db.get_project(pid)["status"] != "waiting" or (new["context"] or {}).get("poc_version") != version:
            raise CannotFork("沒有回到指定的版本")
        return new
    except Exception:
        db.park_checkpoint(now["id"], False)
        db.update_project(pid, status="waiting", waiting_for=waiting, error=None)
        raise
