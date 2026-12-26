"""驗收要用的截圖工具在不在。缺了的話，每條驗收都會變成「無法判定」，看起來像原型有問題，所以要在啟動與健康檢查時講明。"""
from __future__ import annotations

import logging
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "poc-runtime"))
from pocrt.sandbox import _clean_env     # noqa: E402

log = logging.getLogger(__name__)
DIR = Path(__file__).resolve().parents[2] / "poc-runtime" / "screenshot"
FIX = "請在 poc-runtime/screenshot 執行 npm ci 與 npx playwright install chromium"
_PROBE = "import { existsSync } from 'node:fs'; import { chromium } from 'playwright'; process.exit(existsSync(chromium.executablePath()) ? 0 : 3)"


@lru_cache(maxsize=1)
def screenshot() -> dict:
    """{ok, reason}。每個行程只查一次；裝好套件後要重啟後端。"""
    try:
        p = subprocess.run(["node", "--input-type=module", "-e", _PROBE], cwd=DIR, capture_output=True, timeout=20, env=_clean_env())
        reason = {0: None, 3: "沒有安裝 Chromium"}.get(p.returncode, "沒有安裝 playwright 套件")
    except FileNotFoundError:
        reason = "找不到 node"
    except (OSError, subprocess.TimeoutExpired):
        reason = "檢查截圖工具時沒有回應"
    if reason:
        log.error("截圖工具不能用：%s。所有驗收都會是「無法判定」。%s", reason, FIX)
    return {"ok": reason is None, "reason": f"{reason}。{FIX}" if reason else None}
