"""資料庫任務表的佇列（ADR-009 §2.5：資料庫任務表＋單一 Worker 輪詢）。

dequeue 用 DELETE … FOR UPDATE SKIP LOCKED：多個 Worker 不會取到同一筆。
冪等不靠佇列（ADR-006）：重複投遞的 run 在 RunService.execute_next 會因狀態不是 RUNNING 而略過。
Worker 當機時已取出的任務不會自動重投（恢復機制待確認，ADR-002）。
"""

from __future__ import annotations

from psycopg_pool import ConnectionPool


class PostgresJobQueue:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def enqueue(self, run_id: str) -> None:
        with self._pool.connection() as conn:
            conn.execute("INSERT INTO jobs (run_id) VALUES (%s)", (run_id,))

    def pending_run_ids(self) -> set[str]:
        with self._pool.connection() as conn:
            return {r[0] for r in conn.execute("SELECT run_id FROM jobs").fetchall()}

    def requeue(self, run_id: str) -> None:
        self.enqueue(run_id)

    def dequeue(self) -> str | None:
        with self._pool.connection() as conn:
            row = conn.execute(
                "DELETE FROM jobs WHERE id = ("
                "  SELECT id FROM jobs ORDER BY id FOR UPDATE SKIP LOCKED LIMIT 1"
                ") RETURNING run_id"
            ).fetchone()
        return row[0] if row else None
