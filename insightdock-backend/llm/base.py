"""LLM provider 介面。

分析、漏問檢核、之後的報告草稿都只認這個介面，不直接呼叫某家 API。
要換模型供應商時，新增一個 provider 類別，再到 registry.py 註冊即可。

規則：傳進來的 system／user 一律是遮蔽後的文字，provider 不負責遮蔽。
"""
from abc import ABC, abstractmethod


class LLMError(RuntimeError):
    """呼叫失敗或回傳內容無法使用。呼叫端收到後應該退回規則版，並記下原因。"""


class LLMProvider(ABC):
    #: 供應商名稱，會記在 Job 的提醒裡，方便除錯
    name: str = "base"

    #: False 代表這個 provider 不會真的呼叫模型（fake 模式），呼叫端直接用規則版
    enabled: bool = True

    @abstractmethod
    def chat_json(self, system: str, user: str, *, temperature: float = 0.2) -> dict:
        """要求模型回傳一個 JSON 物件，解析成 dict 後回傳；失敗時丟 LLMError。"""
