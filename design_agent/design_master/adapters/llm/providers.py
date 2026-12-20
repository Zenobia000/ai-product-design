"""LLM Provider 實作。只負責單次 HTTP 呼叫；重試與驗證在核心。

- OllamaProvider：Ollama 原生 /api/chat，可設定 num_ctx（OpenAI 相容端點無法設定上下文長度）、
  以 `format` 傳 JSON Schema 做結構化輸出，並可關閉 thinking。
- OpenAICompatibleProvider：任何 OpenAI 相容 /chat/completions（OpenAI、雲端服務、LM Studio…）。

API Key 只從設定讀取，不寫入 Log；錯誤訊息會先遮蔽 Key。
"""

from __future__ import annotations

import json
import logging
from typing import Any

import httpx

from design_master.core.errors import LLMError
from design_master.ports import LLMProviderPort
from design_master.ports.contracts import LLMResult

log = logging.getLogger(__name__)


def _redact(text: str, secret: str) -> str:
    return text.replace(secret, "***") if secret else text


class OllamaProvider(LLMProviderPort):
    mode = "ollama"
    name = "Ollama 原生 API"

    def __init__(self, base_url: str, model: str, temperature: float = 0.6, max_output_tokens: int = 8192,
                 timeout: float = 600, num_ctx: int = 32768, think: bool = False, api_key: str = "",
                 use_format_schema: bool = True) -> None:
        self.base_url = base_url.rstrip("/").removesuffix("/v1")
        self.model = model
        self.temperature = temperature
        self.max_output_tokens = max_output_tokens
        self.timeout = timeout
        self.num_ctx = num_ctx
        self.think = think
        self.api_key = api_key
        self.use_format_schema = use_format_schema

    def complete(self, system: str, user: str, json_schema: dict[str, Any] | None = None) -> LLMResult:
        body: dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "stream": False,
            "think": self.think,
            "options": {"temperature": self.temperature, "num_ctx": self.num_ctx, "num_predict": self.max_output_tokens},
        }
        if json_schema is not None:
            body["format"] = json_schema if self.use_format_schema else "json"
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        try:
            r = httpx.post(f"{self.base_url}/api/chat", json=body, headers=headers, timeout=self.timeout)
            r.raise_for_status()
            data = r.json()
        except httpx.HTTPStatusError as exc:
            raise LLMError(_redact(f"HTTP {exc.response.status_code}：{exc.response.text[:300]}", self.api_key)) from None
        except (httpx.HTTPError, json.JSONDecodeError) as exc:
            raise LLMError(_redact(f"{type(exc).__name__}：{exc}", self.api_key)) from None
        content = (data.get("message") or {}).get("content", "")
        if data.get("done_reason") == "length":
            log.warning("輸出達到長度上限（num_predict=%s），內容可能被截斷", self.max_output_tokens)
        return LLMResult(content=content, model=data.get("model", self.model),
                         prompt_tokens=int(data.get("prompt_eval_count") or 0),
                         completion_tokens=int(data.get("eval_count") or 0))


class OpenAICompatibleProvider(LLMProviderPort):
    mode = "openai_compatible"
    name = "OpenAI 相容 API"

    def __init__(self, base_url: str, model: str, api_key: str = "", temperature: float = 0.6,
                 max_output_tokens: int = 8192, timeout: float = 600, structured: str = "json_schema",
                 extra_body: dict[str, Any] | None = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.temperature = temperature
        self.max_output_tokens = max_output_tokens
        self.timeout = timeout
        self.structured = structured  # json_schema / json_object / none
        self.extra_body = extra_body or {}

    def complete(self, system: str, user: str, json_schema: dict[str, Any] | None = None) -> LLMResult:
        body: dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "temperature": self.temperature,
            "max_tokens": self.max_output_tokens,
            **self.extra_body,
        }
        if json_schema is not None and self.structured == "json_schema":
            body["response_format"] = {"type": "json_schema", "json_schema": {"name": "output", "schema": json_schema}}
        elif json_schema is not None and self.structured == "json_object":
            body["response_format"] = {"type": "json_object"}
        headers = {"Authorization": f"Bearer {self.api_key or 'none'}"}
        try:
            r = httpx.post(f"{self.base_url}/chat/completions", json=body, headers=headers, timeout=self.timeout)
            r.raise_for_status()
            data = r.json()
        except httpx.HTTPStatusError as exc:
            raise LLMError(_redact(f"HTTP {exc.response.status_code}：{exc.response.text[:300]}", self.api_key)) from None
        except (httpx.HTTPError, json.JSONDecodeError) as exc:
            raise LLMError(_redact(f"{type(exc).__name__}：{exc}", self.api_key)) from None
        try:
            content = data["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, TypeError):
            raise LLMError(f"回應格式不符：{str(data)[:300]}") from None
        usage = data.get("usage") or {}
        return LLMResult(content=content, model=data.get("model", self.model),
                         prompt_tokens=int(usage.get("prompt_tokens") or 0),
                         completion_tokens=int(usage.get("completion_tokens") or 0))
