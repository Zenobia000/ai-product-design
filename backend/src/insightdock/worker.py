"""Worker 進入點：輪詢任務表、執行長任務（ADR-009 §2.5）。

任務表（platform/jobs，PostgreSQL）待 Docker 就緒後落地；在那之前沒有跨程序的佇列，
這裡不假裝可用，直接說明。測試以 RunService.execute_next 驅動。
"""

from __future__ import annotations

import sys


def main() -> int:
    print(
        "worker 尚不可用：資料庫任務表（platform/jobs）待 Docker／PostgreSQL 就緒後實作。",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
