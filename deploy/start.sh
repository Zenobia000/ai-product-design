# 後端的啟動指令。兩個內部 token 由 tokens 服務產生。
set -eu
UXT_INTERNAL_TOKEN="$(cat /var/lib/app/tokens/internal)"; UXT_BACKEND_TOKEN="$(cat /var/lib/app/tokens/backend)"
export UXT_INTERNAL_TOKEN UXT_BACKEND_TOKEN
[ "$LLM_MOCK" = 1 ] || python /srv/deploy/real_check.py
exec uvicorn backend.app.main:app --host "$HOST" --port "$PORT" --log-level warning --timeout-graceful-shutdown 5
