"""內測預覽的登記：哪些版本現在開給 AI 測試者看，以及頁面有沒有真的要用 AI。

一次使用登記一筆（owner＝一輪內測或一次觀察），同一版可以同時有多筆。到期時間在使用中持續延長；
後端當掉沒刪時，幾分鐘後自己失效。AI 呼叫只記路徑，不記內容與次數。
"""
from __future__ import annotations

import time
from contextlib import contextmanager
from threading import Event, Thread

from . import db

TTL_S = 180
SCHEMA = """
CREATE TABLE IF NOT EXISTS test_grants(owner TEXT PRIMARY KEY, label TEXT NOT NULL, expires_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS test_ai_calls(owner TEXT NOT NULL, route TEXT NOT NULL, calls INTEGER NOT NULL, PRIMARY KEY(owner, route));
"""


def grant(owner: str, label: str) -> None:
    """開始或續跑前呼叫；同一個 owner 再呼叫一次就是延長。"""
    with db.conn() as c:
        c.execute("INSERT OR REPLACE INTO test_grants(owner, label, expires_at) VALUES(?,?,?)", (owner, label.lower(), time.time() + TTL_S))


def renew(owner: str) -> None:
    with db.conn() as c:
        c.execute("UPDATE test_grants SET expires_at=? WHERE owner=?", (time.time() + TTL_S, owner))


def release(owner: str, forget: bool = False) -> None:
    """forget：連 AI 呼叫的紀錄一起刪（沒有報告會用到時）。"""
    with db.conn() as c:
        c.execute("DELETE FROM test_grants WHERE owner=?", (owner,))
        if forget:
            c.execute("DELETE FROM test_ai_calls WHERE owner=?", (owner,))


def allow(label: str) -> bool:
    with db.conn() as c:
        return c.execute("SELECT 1 FROM test_grants WHERE label=? AND expires_at>?", (label.lower(), time.time())).fetchone() is not None


def record(label: str, route: str) -> None:
    """同一版同時有兩個使用者時分不出是誰叫的，兩邊都記。只記有沒有叫過：每次都寫的話，頁面猛送請求會卡住別的寫入。"""
    now = time.time()
    with db.conn() as c:                                      # 先讀，讀不會擋住別人寫；每次都看資料庫，後來才登記的也記得到
        if not c.execute("SELECT 1 FROM test_grants g WHERE label=? AND expires_at>? AND NOT EXISTS "
                         "(SELECT 1 FROM test_ai_calls a WHERE a.owner=g.owner AND a.route=?)", (label.lower(), now, route)).fetchone():
            return
        c.execute("INSERT OR IGNORE INTO test_ai_calls(owner, route, calls) SELECT owner, ?, 1 FROM test_grants WHERE label=? AND expires_at>?",
                  (route, label.lower(), now))


def ai_calls(owner: str) -> dict[str, int]:
    """叫過的路徑；值固定是 1，不是次數。"""
    with db.conn() as c:
        return {r["route"]: r["calls"] for r in c.execute("SELECT route, calls FROM test_ai_calls WHERE owner=?", (owner,))}


@contextmanager
def held(owner: str, label: str, every_s: float = TTL_S / 3):
    """一次短的使用（觀察首頁）：期間持續延長，結束就刪。"""
    grant(owner, label)
    done = Event()

    def beat() -> None:
        while not done.wait(every_s):
            renew(owner)

    Thread(target=beat, daemon=True).start()
    try:
        yield
    finally:
        done.set()
        release(owner, forget=True)
