"""PostgreSQL 連線池（psycopg 3）。API 與 Worker 各自一個，共用同一組連線字串。"""

from __future__ import annotations

from psycopg_pool import ConnectionPool


def make_pool(dsn: str, *, max_size: int = 10) -> ConnectionPool:
    """開連線池並等到第一條連線可用；連不上就在這裡明確失敗，不拖到第一個請求。"""
    pool = ConnectionPool(dsn, min_size=1, max_size=max_size, open=True)
    pool.wait(timeout=30)
    return pool
