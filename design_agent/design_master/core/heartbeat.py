"""Run 心跳（docs PROT §2.6、CORE「卡住（stalled）」）。

模型工作執行期間，背景執行緒定時寫入心跳檔；心跳停止超過容忍時間，status 會顯示「卡住」。
心跳另存一個小檔，不寫 task.json，避免與主流程同時寫同一檔。
"""

from __future__ import annotations

import threading
import time
from datetime import datetime, timezone
from pathlib import Path


class Heartbeat:
    def __init__(self, path: Path, interval: float = 15.0) -> None:
        self.path = Path(path)
        self.interval = max(0.5, interval)
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def beat(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(datetime.now(timezone.utc).isoformat(timespec="seconds"), encoding="utf-8")
        except OSError:
            pass

    def _loop(self) -> None:
        while not self._stop.wait(self.interval):
            self.beat()

    def __enter__(self) -> "Heartbeat":
        self.beat()
        self._thread = threading.Thread(target=self._loop, name="dm-heartbeat", daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *exc) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2)
        self.beat()


def seconds_since_beat(path: Path) -> float | None:
    p = Path(path)
    if not p.exists():
        return None
    return max(0.0, time.time() - p.stat().st_mtime)
