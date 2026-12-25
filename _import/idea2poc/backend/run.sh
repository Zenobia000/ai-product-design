#!/usr/bin/env bash
# 一行啟動全部：後端（:8000）＋ POC 預覽伺服器（:4173，已在跑就沿用）。Ctrl-C 一起收掉。
#   ./backend/run.sh                         正常
#   IDEA2POC_AGENTS=fake ./backend/run.sh    強制全假資料
#   LLM_MOCK=1 ./backend/run.sh              真 Agent 但無 API 金鑰（離線 mock）；沒金鑰又沒設會失敗
#   NO_PREVIEW=1 ./backend/run.sh            不啟動預覽伺服器
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT"
PREVIEW_PORT="${POC_PREVIEW_PORT:-4173}"
PREVIEW_PID=""
# 後端啟動時也會開預覽伺服器，不要它就要兩邊一起關
if [ -n "$NO_PREVIEW" ]; then export IDEA2POC_PREVIEW_AUTOSTART=0; fi
if [ -z "$NO_PREVIEW" ] && [ -d poc-runtime/pocrt ]; then
  if (exec 3<>/dev/tcp/127.0.0.1/"$PREVIEW_PORT") 2>/dev/null; then
    # 只沿用同一版的預覽伺服器：舊版沒有按版本隔離
    if ! uv run --project backend python -c "import sys; sys.path.insert(0, 'poc-runtime'); from pocrt.preview import _alive; sys.exit(not _alive('127.0.0.1', int(sys.argv[1])))" "$PREVIEW_PORT"; then
      echo "[run.sh] :$PREVIEW_PORT is taken by something that is not this version of the preview server. Stop it, then run again." >&2
      exit 1
    fi
    echo "[run.sh] preview server already on :$PREVIEW_PORT"
  else
    # 原型與上傳網站同一個程序、同一個埠；上傳網站要 IDEA2POC_SITE_PREVIEW=1 才有內容
    uv run --project backend python -m backend.app.site_preview & PREVIEW_PID=$!
    echo "[run.sh] preview server started (pid $PREVIEW_PID) on :$PREVIEW_PORT"
  fi
fi
cleanup() { [ -n "$PREVIEW_PID" ] && kill "$PREVIEW_PID" 2>/dev/null || true; }
trap cleanup EXIT INT TERM
uv run --project backend uvicorn backend.app.main:app --timeout-graceful-shutdown 5 --host "${HOST:-127.0.0.1}" --port "${PORT:-8000}" "$@"
