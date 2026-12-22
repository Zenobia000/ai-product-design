"""雲端 LLM Provider：Anthropic Claude（docs 指定 claude-opus-5-5，資料為 exportable 時才會被路由到這裡）。

使用官方 `anthropic` SDK（選用依賴，只有選用雲端模式時才 import）。
JSON 格式由核心的 StructuredLLM 解析與重試，這裡只做單次呼叫。
"""

from __future__ import annotations

import logging
from typing import Any

from design_master.core.errors import LLMError
from design_master.ports import LLMProviderPort
from design_master.ports.contracts import LLMResult

log = logging.getLogger(__name__)


class AnthropicProvider(LLMProviderPort):
    mode = "anthropic"
    name = "Anthropic Claude（雲端）"

    def __init__(self, model: str = "claude-opus-5-5", api_key: str = "", max_output_tokens: int = 16000,
                 timeout: float = 600, effort: str = "medium", use_fallbacks: bool = True) -> None:
        try:
            import anthropic
        except ImportError as exc:  # 未安裝時明確回報，不改走其他端點
            raise LLMError("雲端模式需要安裝 anthropic 套件（pip install anthropic）") from exc
        self._anthropic = anthropic
        # 未給 api_key 時由 SDK 自己找憑證（ANTHROPIC_API_KEY 或 ant auth login）
        self.client = anthropic.Anthropic(api_key=api_key or None, timeout=timeout)
        self.model = model
        self.max_output_tokens = max_output_tokens
        self.effort = effort
        self.use_fallbacks = use_fallbacks

    def complete(self, system: str, user: str, json_schema: dict[str, Any] | None = None) -> LLMResult:
        a = self._anthropic
        kwargs: dict[str, Any] = dict(
            model=self.model, max_tokens=self.max_output_tokens, system=system,
            messages=[{"role": "user", "content": user}],
            output_config={"effort": self.effort},
        )
        try:
            if self.use_fallbacks:
                resp = self.client.beta.messages.create(
                    betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kwargs)
            else:
                resp = self.client.messages.create(**kwargs)
        except a.APIStatusError as exc:
            raise LLMError(f"HTTP {exc.status_code}：{str(exc.message)[:300]}") from None
        except a.APIConnectionError as exc:
            raise LLMError(f"連線失敗：{exc}") from None
        if resp.stop_reason == "refusal":
            raise LLMError("模型拒絕回應（refusal）")
        if resp.stop_reason == "max_tokens":
            log.warning("雲端輸出達到 max_tokens=%s，內容可能被截斷", self.max_output_tokens)
        text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
        usage = resp.usage
        return LLMResult(content=text, model=resp.model, prompt_tokens=int(usage.input_tokens or 0),
                         completion_tokens=int(usage.output_tokens or 0))
