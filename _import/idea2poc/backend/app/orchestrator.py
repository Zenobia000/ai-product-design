"""把 LangGraph 包成「專案生命週期」：start / resume / retry，背景執行緒跑，狀態同步進 DB。"""
from __future__ import annotations

import logging
import sqlite3
import threading
from concurrent.futures import Future, ThreadPoolExecutor
from contextlib import contextmanager
from typing import Any, Callable, Iterator

from langgraph.types import Command

from . import db, events, failure, snapshots
from .graph import build_graph

log = logging.getLogger(__name__)


class Orchestrator:
    def __init__(self) -> None:
        c = sqlite3.connect(db.db_path() + ".langgraph", check_same_thread=False)  # 與業務表分檔（避免 checkpoints 表名衝突）
        self.saver = snapshots.saver(c)
        self.graph = build_graph(self.saver)
        self.pool = ThreadPoolExecutor(max_workers=8)
        self._locks: dict[str, threading.Lock] = {}
        self._guard = threading.Lock()

    def _lock(self, pid: str) -> threading.Lock:
        with self._guard:
            return self._locks.setdefault(pid, threading.Lock())

    @contextmanager
    def exclusive(self, pid: str) -> Iterator[bool]:
        """沒有流程在跑時才拿得到；拿到的期間新的工作會排隊。有工作在跑回 False，不等待。"""
        lock = self._lock(pid)
        got = lock.acquire(blocking=False)
        try:
            yield got
        finally:
            if got:
                lock.release()

    @staticmethod
    def _cfg(pid: str) -> dict:
        return {"configurable": {"thread_id": pid}, "recursion_limit": 100}

    def _drive(self, pid: str, inp: Any, cfg: dict | None = None, reopened_from: str | None = None,
               unclose: Callable[[], None] | None = None) -> None:
        """unclose：重新打開結案的專案時，流程停在試用後才呼叫；沒走到那裡就恢復成已結案，可以再按一次。"""
        with self._lock(pid):
            db.update_project(pid, status="running", error=None)
            events.emit(pid, "status", {"status": "running"})
            self._tell_iteration(pid)
            try:
                self.graph.invoke(inp, cfg or self._cfg(pid))
                self._settle(pid, reopened_from, unclose)
            except Exception as e:  # noqa: BLE001      任何一步出錯都不能停在 running
                if db.stopping_down(e):
                    log.warning("後端關閉中，步驟沒跑完：%s", pid)
                    db.mark_interrupted(pid)
                    return
                if unclose:
                    log.exception("重新打開沒有完成，恢復成已結案：%s", pid)
                    self._back_to_closed(pid)
                    return
                db.update_project(pid, status="failed", error=str(e) or repr(e), waiting_for=None)
                events.emit(pid, "error", failure.on_graph_error(pid, e))
            self._tell_iteration(pid)

    @staticmethod
    def _tell_iteration(pid: str) -> None:
        """改版紀錄跟著流程走；它出錯不可以影響流程。"""
        from .iteration import changes
        try:
            changes.sync(pid)
        except Exception:  # noqa: BLE001
            log.exception("改版紀錄沒有更新：%s", pid)

    @staticmethod
    def _back_to_closed(pid: str) -> None:
        db.update_project(pid, status="delivered", waiting_for=None, error=None)
        events.emit(pid, "status", {"status": "delivered"})

    def _settle(self, pid: str, reopened_from: str | None, unclose: Callable[[], None] | None) -> None:
        """流程停下來之後，把狀態寫進資料庫。"""
        snap = self.graph.get_state(self._cfg(pid))
        if not snap.next:                         # 走到終點。deliver 已標結案；從終點重試（例如重新打開途中後端被關掉）也要回到結案
            if db.get_project(pid)["status"] == "running":
                db.update_project(pid, status="delivered", waiting_for=None)
            events.emit(pid, "status", {"status": db.get_project(pid)["status"]})
            return
        # 暫停在 interrupt：統一在這裡寫 waiting（節點重跑時不會誤改狀態）
        irq = next((i.value for t in snap.tasks for i in t.interrupts), None)
        if irq is None:
            raise RuntimeError("流程停住了，但沒有要等的決定")
        cid = irq.get("checkpoint_id")
        if cid:      # 記下「進入此把關前」的快照 id，撤回時從這裡分叉
            db.set_checkpoint_lg_id(cid, snap.config["configurable"]["checkpoint_id"])
        if unclose:
            unclose()
        if reopened_from and cid:
            db.tag_reopened(cid, reopened_from)
            db.update_project(pid, stage=db.get_checkpoint(cid)["stage"], round=snap.values["s"].get("round", 0))
        db.update_project(pid, status="waiting", waiting_for={k: v for k, v in irq.items() if k != "kind"})
        events.emit(pid, "waiting", irq)

    def start(self, pid: str) -> Future:
        p = db.get_project(pid)
        first = {"role": "user", "content": p["idea"]}
        msgs = db.list_messages(pid)
        meta0 = (msgs[0].get("meta") or {}) if msgs else {}
        for k in ("images", "files", "urls"):           # 建專案時附的圖／文件／網址：只放參照，內容在專案資料夾（backend.app.images.load／docs.load_text）
            if meta0.get(k):
                first[k] = meta0[k]
        state = {"project_id": pid, "idea": p["idea"], "stage": "", "round": 0, "options": p["options"] or {},
                 "messages": [first], "pm": {"answers": {}}, "awaiting_user": False}
        return self.pool.submit(self._drive, pid, {"s": state})

    @staticmethod
    def _mark_running(pid: str) -> None:
        """在 HTTP 回應之前就把狀態改成 running：否則 202 回去時 DB 還是舊的 failed／waiting，
        馬上輪詢的人（前端、demo_record.drive）會讀到過期狀態。"""
        db.update_project(pid, status="running", waiting_for=None, error=None)

    def resume(self, pid: str, value: Any) -> Future:
        self._mark_running(pid)
        return self.pool.submit(self._drive, pid, Command(resume=value))

    def retry(self, pid: str) -> Future:
        self._mark_running(pid)
        return self.pool.submit(self._drive, pid, None)

    def reopen(self, pid: str, lg_checkpoint_id: str, reopened_from: str, unclose: Callable[[], None] | None = None) -> Future:
        """從把關節點進入前的歷史快照分叉重跑（LangGraph time-travel）。"""
        cfg = {"configurable": {"thread_id": pid, "checkpoint_id": lg_checkpoint_id}, "recursion_limit": 100}
        return self.pool.submit(self._drive, pid, None, cfg, reopened_from, unclose)

    def state_at(self, pid: str, lg_checkpoint_id: str) -> dict | None:
        """那個快照當時的流程內容；快照不在就是 None。"""
        return (self.graph.get_state({"configurable": {"thread_id": pid, "checkpoint_id": lg_checkpoint_id}}).values or {}).get("s")

    def has_snapshot(self, pid: str, lg_checkpoint_id: str) -> bool:
        return self.graph.get_state({"configurable": {"thread_id": pid, "checkpoint_id": lg_checkpoint_id}}
                                    ).config is not None
