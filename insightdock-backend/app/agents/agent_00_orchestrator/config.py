"""#0 調度 Agent 的執行期設定（環境變數 ORCH_*）。

其他模組一律在「呼叫當下」讀 ``config.XXX``，不要用 ``from .config import XXX`` 複製一份，
這樣測試或執行期調整（例如 ``monkeypatch.setattr(agent_0, "TASK_TIMEOUT_S", 0.05)``）才會生效。
套件上的同名屬性（agent_00_orchestrator.TASK_TIMEOUT_S 等）讀寫都會轉到這裡，見 __init__.py 的相容層。
"""
import os

from ...config import settings

def _env_float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, str(default)))
    except ValueError:
        return default

#: 每個專案（研究任務）的預設預算，美元
DEFAULT_BUDGET_USD = _env_float("ORCH_BUDGET_USD", 5.0)
#: 單一 Agent 任務的逾時秒數
TASK_TIMEOUT_S = _env_float("ORCH_TASK_TIMEOUT", settings.LLM_TIMEOUT)
#: 地端模型的 OpenAI 相容端點，例如 Ollama：http://localhost:11434/v1
#: 讀 ORCH_LOCAL_BASE_URL，沒填就用課程 .env 的 LOCAL_BASE_URL（見 app/config.py）
LOCAL_BASE_URL = settings.LOCAL_BASE_URL
LOCAL_API_KEY = settings.LOCAL_API_KEY
