"""依設定選出 LLM provider。程式其他地方一律用 get_llm() 取得，不直接建立 provider。"""
from typing import Optional

from app.config import settings
from .base import LLMProvider
from .providers import FakeProvider, OpenAICompatibleProvider

#: 總開關。False＝整個後端先不串接大語言模型：不論 LLM_PROVIDER 設成什麼，一律用 FakeProvider，
#: 各模組自動改走規則版／示範資料，不會呼叫任何外部或地端模型。要串接時改成 True。
LLM_CONNECTED = False

_current: Optional[LLMProvider] = None


def build_from_settings() -> LLMProvider:
    if not LLM_CONNECTED or settings.LLM_PROVIDER == "fake":
        return FakeProvider()
    if settings.LLM_PROVIDER == "openai_compatible":
        return OpenAICompatibleProvider(settings.LLM_BASE_URL, settings.LLM_API_KEY, settings.LLM_MODEL,
                                        timeout=settings.LLM_TIMEOUT,
                                        max_attempts=settings.LLM_MAX_ATTEMPTS)
    raise ValueError(f"不認得的 LLM_PROVIDER：{settings.LLM_PROVIDER}（可用 fake、openai_compatible）")


def get_llm() -> LLMProvider:
    global _current
    if _current is None:
        _current = build_from_settings()
    return _current


def set_llm(provider: Optional[LLMProvider]) -> None:
    """換掉目前的 provider（測試用）。傳 None 代表下次依設定重新建立。"""
    global _current
    _current = provider
