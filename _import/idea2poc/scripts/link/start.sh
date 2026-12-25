#!/usr/bin/env bash
# 示範與對接用：不呼叫任何模型的 backend（8000）、agent-steps（8001）、原型與上傳網站的預覽（4173），全部只聽 127.0.0.1。
# 0→1 走真步驟＋模擬模型，原型是真的建置；內測與改版由劇本假 AI 真的操作。LLM_MOCK 沒開時 backend 不啟動。
# 接著啟動執行器（UXT_PREVIEW_UPSTREAM=127.0.0.1:4173、UXT_BACKEND_URL=http://127.0.0.1:8001），再執行 scripts/link/run.py 走一圈。
# 兩個 token 是固定的測試值，不可用在別的地方。
set -e
cd "$(dirname "$0")/../.."
export PYTHONPATH=. LLM_MOCK=1 IDEA2POC_AGENTS=auto UXT_FAKE_AI=scripted IDEA2POC_DB="${IDEA2POC_DB:-/tmp/link/app.db}"
export UXT_TESTER_URL="${UXT_TESTER_URL:-http://127.0.0.1:4310}" UXT_PREVIEW_URL="${UXT_PREVIEW_URL:-http://{host\}.localhost:4173}"
export IDEA2POC_SITE_PREVIEW=1 IDEA2POC_ALLOWED_ORIGINS="${IDEA2POC_ALLOWED_ORIGINS:-http://127.0.0.1:5185}"
export UXT_INTERNAL_TOKEN="${UXT_INTERNAL_TOKEN:-link-test-only-backend-to-tester-000001}" UXT_BACKEND_TOKEN="${UXT_BACKEND_TOKEN:-link-test-only-tester-to-backend-000002}"
PY="${PYTHON:-python3}"
mkdir -p "$(dirname "$IDEA2POC_DB")"
"$PY" -m backend.app.site_preview &
# 要試 backend 中途重啟：pkill -f "[b]ackend.app.main"（會自己再開）
(while true; do "$PY" -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --log-level warning --timeout-graceful-shutdown 5 || true; echo "backend 已結束，2 秒後重開"; sleep 2; done) &
wait
