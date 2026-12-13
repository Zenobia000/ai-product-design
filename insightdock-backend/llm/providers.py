"""目前支援的兩種 provider。

FakeProvider：不呼叫任何 API（預設，開發與測試用），呼叫端看到 enabled=False 就用規則版。
OpenAICompatibleProvider：呼叫 OpenAI 相容的 /chat/completions。
  OpenAI、Google Gemini（OpenAI 相容端點）、Groq、本機 Ollama 都能用，只要改 LLM_BASE_URL。
  選用不拿資料訓練的方案（簡報第 31 頁）。
"""
from typing import Optional

import httpx

from .base import LLMError, LLMProvider
from .parsing import parse_json_reply

# 這些狀態碼通常是暫時性的，值得再試一次
_RETRYABLE_STATUS = {408, 409, 429, 500, 502, 503, 504}


class FakeProvider(LLMProvider):
    name = "fake"
    enabled = False

    def chat_json(self, system: str, user: str, *, temperature: float = 0.2) -> dict:
        raise LLMError("目前是 fake 模式，呼叫端應該改用規則版")


class OpenAICompatibleProvider(LLMProvider):
    name = "openai_compatible"

    def __init__(self, base_url: str, api_key: str, model: str, *,
                 timeout: float = 120, max_attempts: int = 2,
                 client: Optional[httpx.Client] = None):
        if max_attempts < 1:
            raise ValueError("max_attempts 至少要 1")
        self.url = f"{base_url.rstrip('/')}/chat/completions"
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.max_attempts = max_attempts
        self._client = client          # 測試時注入 httpx.MockTransport
        # 有些供應商不支援 response_format；被拒絕一次後就記住，不再送
        self.use_json_mode = True

    def chat_json(self, system: str, user: str, *, temperature: float = 0.2) -> dict:
        messages = [{"role": "system", "content": system},
                    {"role": "user", "content": user}]
        last_error: Optional[LLMError] = None
        for _ in range(self.max_attempts):
            try:
                return parse_json_reply(self._complete(messages, temperature))
            except _PermanentError as e:
                raise LLMError(str(e)) from e   # 金鑰錯、模型名稱錯：重試也沒用
            except LLMError as e:
                last_error = e                  # 暫時性錯誤或格式錯誤：再試一次
        raise last_error

    # ---- 內部 ----
    def _complete(self, messages: list, temperature: float) -> str:
        resp = self._post(messages, temperature)
        if resp.status_code in (400, 422) and self.use_json_mode and _rejects_json_mode(resp):
            # 供應商明確說不支援 response_format：改成只靠 prompt 要求 JSON，這次不算重試
            self.use_json_mode = False
            resp = self._post(messages, temperature)
        if resp.status_code != 200:
            err = LLMError if resp.status_code in _RETRYABLE_STATUS else _PermanentError
            raise err(f"LLM API 錯誤 {resp.status_code}: {resp.text[:200]}")
        try:
            return resp.json()["choices"][0]["message"]["content"] or ""
        except (ValueError, KeyError, IndexError, TypeError) as e:
            raise LLMError(f"LLM API 回傳格式不符：{resp.text[:200]}") from e

    def _post(self, messages: list, temperature: float) -> httpx.Response:
        body = {"model": self.model, "temperature": temperature, "messages": messages}
        if self.use_json_mode:
            body["response_format"] = {"type": "json_object"}
        headers = {"Authorization": f"Bearer {self.api_key}"}
        try:
            if self._client is not None:
                return self._client.post(self.url, headers=headers, json=body, timeout=self.timeout)
            return httpx.post(self.url, headers=headers, json=body, timeout=self.timeout)
        except httpx.HTTPError as e:
            raise LLMError(f"連不到 LLM API：{e}") from e


def _rejects_json_mode(resp: httpx.Response) -> bool:
    """判斷 400／422 是不是因為 response_format 不被支援。"""
    text = resp.text.lower()
    return "response_format" in text or "json_object" in text


class _PermanentError(LLMError):
    """不值得重試的錯誤（401、404 等）。只在 provider 內部使用。"""
