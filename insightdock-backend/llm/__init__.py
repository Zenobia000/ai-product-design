"""可替換的 LLM 介面。

用法：
    from llm import LLMError, get_llm
    llm = get_llm()
    if llm.enabled:
        data = llm.chat_json(system_prompt, redacted_text)
"""
from .base import LLMError, LLMProvider
from .parsing import clean_reply, parse_json_reply
from .providers import FakeProvider, OpenAICompatibleProvider
from .registry import build_from_settings, get_llm, set_llm

__all__ = ["LLMError", "LLMProvider", "FakeProvider", "OpenAICompatibleProvider",
           "clean_reply", "parse_json_reply", "build_from_settings", "get_llm", "set_llm"]
