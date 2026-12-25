#!/usr/bin/env bash
# 對接執行器用：假 AI 的 backend（8000）、agent-steps（8001）、原型預覽（4173），全部只聽 127.0.0.1；另建一個停在試用關卡的示範專案。
# 接著啟動執行器，再執行 scripts/link/run.py <專案編號>。只放假資料；兩個 token 是固定的測試值，不可用在別的地方。
set -e
cd "$(dirname "$0")/../.."
export PYTHONPATH=. LLM_MOCK=1 IDEA2POC_AGENTS=fake IDEA2POC_DB="${IDEA2POC_DB:-/tmp/link/app.db}"
export UXT_TESTER_URL="${UXT_TESTER_URL:-http://127.0.0.1:4310}" UXT_PREVIEW_URL="${UXT_PREVIEW_URL:-http://{host\}.localhost:4173}"
export IDEA2POC_ALLOWED_ORIGINS="${IDEA2POC_ALLOWED_ORIGINS:-http://127.0.0.1:5185}"
export IDEA2POC_FAKE_CLICK="${IDEA2POC_FAKE_CLICK-1}" IDEA2POC_FAKE_USD="${IDEA2POC_FAKE_USD-0.01}"
export UXT_INTERNAL_TOKEN=link-test-only-backend-to-tester-000001 UXT_BACKEND_TOKEN=link-test-only-tester-to-backend-000002
PY="${PYTHON:-python3}"
(cd poc-runtime && exec "$PY" -m pocrt.preview) &
# 要試 backend 中途重啟：pkill -f "[b]ackend.app.main"（會自己再開）
(while true; do "$PY" -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --log-level warning || true; echo "backend 已結束，2 秒後重開"; sleep 2; done) &
"$PY" scripts/link/run.py
wait
