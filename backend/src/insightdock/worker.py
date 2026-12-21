"""Worker 進入點：輪詢資料庫任務表、執行長任務（ADR-009 §2.5）。

啟動時會先把「逾時又沒有 job」的 RUNNING run 重新排入（recover_stalled，門檻見 settings.stall_after_seconds）。
目前沒有任何任務處理器（PREC、ONPR 的 jobs.py 尚未實作），所以取到的 run 會被標成
ERROR「沒有處理器」，不假裝成功。處理器落地後在 HANDLERS 註冊即可。
需要 DATABASE_URL：沒有跨程序的佇列就沒有 Worker 可言，直接說明並結束。
"""

from __future__ import annotations

import logging
import signal
import sys
import time
from datetime import timedelta

from insightdock import settings
from insightdock.core.contracts import TaskType
from insightdock.core.runs import Handler

log = logging.getLogger("insightdock.worker")

HANDLERS: dict[TaskType, Handler] = {}  # 各模組的 jobs.py 落地後註冊


def run_forever(poll_seconds: float = 1.0) -> int:
    from insightdock.main import build_services

    core = build_services()
    recovered = core.runs.recover_stalled(timedelta(seconds=settings.stall_after_seconds()))
    if recovered:
        log.warning("重新排入 %d 個卡住的 run：%s", len(recovered), recovered)
    stop = {"now": False}
    signal.signal(signal.SIGTERM, lambda *_: stop.update(now=True))
    signal.signal(signal.SIGINT, lambda *_: stop.update(now=True))
    log.info("worker 啟動，輪詢間隔 %.1fs，已註冊處理器：%s", poll_seconds, sorted(HANDLERS) or "無")
    while not stop["now"]:
        run = core.runs.execute_next(HANDLERS)
        if run is None:
            time.sleep(poll_seconds)
        else:
            log.info("run %s → %s", run.run_id, run.status)
    return 0


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if not settings.database_url():
        print("worker 需要 DATABASE_URL（資料庫任務表）；沒有設定，不啟動。", file=sys.stderr)
        return 2
    return run_forever()


if __name__ == "__main__":
    raise SystemExit(main())
