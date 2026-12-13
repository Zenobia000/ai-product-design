"""設定：全部從環境變數（.env）讀取，沒設定就用預設值。"""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


def _bool(name: str, default: str) -> bool:
    return os.getenv(name, default).lower() in ("1", "true", "yes")


def _first(*names: str, default: str = "") -> str:
    """依序讀環境變數，回傳第一個有填值的；都沒填就用預設值。

    用來同時支援專案原本的名稱（LLM_*、ORCH_LOCAL_*）和課程 .env 的名稱（CLOUD_*、LOCAL_*），
    兩個都填時以排在前面的為準。
    """
    for name in names:
        value = os.getenv(name, "").strip()
        if value:
            return value
    return default


class Settings:
    # 模型開關
    USE_FAKE_TRANSCRIBE = _bool("USE_FAKE_TRANSCRIBE", "true")
    USE_FAKE_DIARIZE = _bool("USE_FAKE_DIARIZE", "true")
    USE_CKIP_NER = _bool("USE_CKIP_NER", "false")
    WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")
    WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "auto")
    PROJECT_VOCAB = [w for w in os.getenv("PROJECT_VOCAB", "").split(",") if w]
    HF_TOKEN = os.getenv("HF_TOKEN", "")

    # 生成模型（雲端）：也接受課程 .env 的 CLOUD_BASE_URL／CLOUD_API_KEY／CLOUD_MODEL
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "fake")
    LLM_BASE_URL = _first("LLM_BASE_URL", "CLOUD_BASE_URL", default="https://api.openai.com/v1")
    LLM_API_KEY = _first("LLM_API_KEY", "CLOUD_API_KEY")
    LLM_MODEL = _first("LLM_MODEL", "CLOUD_MODEL", default="gpt-4o-mini")
    LLM_TIMEOUT = float(os.getenv("LLM_TIMEOUT", "120"))          # 秒
    LLM_MAX_ATTEMPTS = int(os.getenv("LLM_MAX_ATTEMPTS", "2"))     # 含第一次；格式錯或暫時性錯誤會再試

    # 地端模型（Ollama 等 OpenAI 相容端點）：也接受課程 .env 的 LOCAL_BASE_URL／LOCAL_MODEL
    # 沒設定端點時，機敏資料的任務會直接失敗，不會改送雲端
    LOCAL_BASE_URL = _first("ORCH_LOCAL_BASE_URL", "LOCAL_BASE_URL")
    LOCAL_API_KEY = _first("ORCH_LOCAL_API_KEY", "LOCAL_API_KEY", default="local")
    LOCAL_MODEL = os.getenv("LOCAL_MODEL", "").strip()

    # 權限
    AUTH_DISABLED = _bool("AUTH_DISABLED", "true")
    SUPABASE_URL = os.getenv("SUPABASE_URL", "")
    SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY", "")
    SUPABASE_JWT_SECRET = os.getenv("SUPABASE_JWT_SECRET", "")

    # 其他
    STORAGE_DIR = Path(os.getenv("STORAGE_DIR", "storage"))
    RETENTION_DAYS = int(os.getenv("RETENTION_DAYS", "90"))
    MUTE_AUDIO = _bool("MUTE_AUDIO", "false")
    CORS_ORIGINS = [o for o in os.getenv("CORS_ORIGINS", "*").split(",") if o]

    SAMPLE_DIR = Path(__file__).resolve().parent.parent / "sample_data"


settings = Settings()
