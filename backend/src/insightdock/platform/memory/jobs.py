"""記憶體版任務佇列。"""

from __future__ import annotations

import threading
from collections import deque


class InMemoryJobQueue:
    def __init__(self) -> None:
        self._q: deque[str] = deque()
        self._lock = threading.Lock()

    def enqueue(self, run_id: str) -> None:
        with self._lock:
            self._q.append(run_id)

    def dequeue(self) -> str | None:
        with self._lock:
            return self._q.popleft() if self._q else None

    def pending_run_ids(self) -> set[str]:
        with self._lock:
            return set(self._q)

    def requeue(self, run_id: str) -> None:
        """模擬 Worker 重投（同一 run 被送第二次）。"""
        self.enqueue(run_id)
