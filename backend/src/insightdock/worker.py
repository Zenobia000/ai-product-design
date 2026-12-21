"""Worker 進入點：輪詢資料庫任務表、執行長任務（ADR-009 §2.5）。

啟動時會先把「逾時又沒有 job」的 RUNNING run 重新排入（recover_stalled，門檻見 settings.stall_after_seconds）。
目前只註冊了 PREC 的預檢處理器（`build_handlers`）；ONPR 等還沒有處理器的任務，取到的 run 會被標成
ERROR「沒有處理器」，不假裝成功。新處理器在 `build_handlers` 註冊。
需要 DATABASE_URL：沒有跨程序的佇列就沒有 Worker 可言，直接說明並結束。
"""

from __future__ import annotations

import logging
import signal
import sys
import time
from datetime import timedelta

from insightdock import settings
from insightdock.core.container import CoreServices
from insightdock.core.contracts import TaskType
from insightdock.core.runs import Handler
from insightdock.modules.dlvr.jobs import DeliverablesJob
from insightdock.modules.prec.jobs import PrecheckJob
from insightdock.modules.prec.trace import SeedTraceProvider

log = logging.getLogger("insightdock.worker")

def build_handlers(core: CoreServices) -> dict[TaskType, Handler]:
    """各模組的 jobs.py 在這裡註冊。PREC-1：操作紀錄用種子（不開瀏覽器），實際操作排在 PREC-2。"""
    return {
        TaskType.precheck: PrecheckJob(core.objects, core.gateway, SeedTraceProvider()),
        TaskType.generate_deliverables: DeliverablesJob(core.objects, core.gateway),
    }


def run_forever(poll_seconds: float = 1.0) -> int:
    from insightdock.main import build_services

    core = build_services()
    handlers = build_handlers(core)
    recovered = core.runs.recover_stalled(timedelta(seconds=settings.stall_after_seconds()))
    if recovered:
        log.warning("重新排入 %d 個卡住的 run：%s", len(recovered), recovered)
    stop = {"now": False}
    signal.signal(signal.SIGTERM, lambda *_: stop.update(now=True))
    signal.signal(signal.SIGINT, lambda *_: stop.update(now=True))
    log.info("worker 啟動，輪詢間隔 %.1fs，已註冊處理器：%s", poll_seconds, sorted(handlers) or "無")
    while not stop["now"]:
        run = core.runs.execute_next(handlers)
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
