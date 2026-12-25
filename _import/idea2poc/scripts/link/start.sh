#!/usr/bin/env bash
# 對接執行器用：假 AI 的 backend（8000）、agent-steps（8001）、原型預覽（4173），全部只聽 127.0.0.1；另建一個停在試用關卡的示範專案。
# 接著啟動執行器，再執行 scripts/link/run.py <專案編號>。只放假資料；兩個 token 是固定的測試值，不可用在別的地方。
set -e
cd "$(dirname "$0")/../.."
export PYTHONPATH=. LLM_MOCK=1 IDEA2POC_AGENTS=fake IDEA2POC_DB="${IDEA2POC_DB:-/tmp/link/app.db}"
export UXT_TESTER_URL="${UXT_TESTER_URL:-http://127.0.0.1:4310}" UXT_PREVIEW_URL="${UXT_PREVIEW_URL:-http://{host\}.localhost:4173}"
export UXT_INTERNAL_TOKEN=link-test-only-backend-to-tester-000001 UXT_BACKEND_TOKEN=link-test-only-tester-to-backend-000002
PY="${PYTHON:-python3}"
(cd poc-runtime && exec "$PY" -m pocrt.preview) &
"$PY" -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --log-level warning &
"$PY" scripts/link/run.py
wait
