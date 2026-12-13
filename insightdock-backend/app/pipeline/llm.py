"""相容入口：舊程式用的 chat_json() 仍可呼叫。

新程式請改用 llm 套件的 get_llm()，它可以換 provider、會清理 JSON 外框並重試。
這裡只會收到「遮蔽後」的文字。
"""
from llm import LLMError, get_llm

__all__ = ["LLMError", "chat_json"]


def chat_json(system: str, user: str, timeout: float = 120) -> dict:
    """要求模型回傳 JSON，並解析成 dict。timeout 參數保留相容，實際逾時看 LLM_TIMEOUT。"""
    return get_llm().chat_json(system, user)
