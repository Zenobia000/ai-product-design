"""LiteLLM 版 ModelClient（只被進入點組裝；core 與 modules 不得 import 這裡或 litellm）。

demo 只有一條路徑：地端本機模型（Ollama）。設定見 configs/model-routing.yaml 的 `model:` 區段。
外部路徑未設定：收到 external 路由時直接丟錯（閘道本來就不會把機敏／未知資料路由過來）。

錯誤對應：連不上、逾時、服務不可用 → LocalModelUnavailable（閘道不得因此改走外部）；
其他呼叫錯誤（請求本身不合法等）→ 一般 DomainError，不誤報成「地端不可用」。
結構化輸出（response_format）等 AI科學家 T45 的實測結論，尚未支援。
"""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

from insightdock.core.contracts import Route
from insightdock.core.errors import DomainError, LocalModelUnavailable
from insightdock.core.ports import ModelResponse


class LiteLLMClient:
    def __init__(
        self,
        *,
        model: str,
        api_base: str | None = None,
        timeout: float = 120.0,
        completion: Callable[..., Any] | None = None,
    ) -> None:
        """completion 可注入（測試用）；預設才延遲 import litellm。"""
        self._model = model
        self._api_base = api_base
        self._timeout = timeout
        self._completion = completion

    def _litellm(self):
        import litellm

        return litellm

    def complete(
        self, route: Route, prompt: str, *, system: str | None = None, schema: dict | None = None
    ) -> ModelResponse:
        if route != Route.onprem:
            raise DomainError("外部模型路徑未設定（demo 只有地端本機模型）")
        litellm = self._litellm()
        completion = self._completion or litellm.completion
        started = time.monotonic()
        try:
            resp = completion(**self._request(prompt, system, schema))
        except (
            litellm.exceptions.APIConnectionError,
            litellm.exceptions.Timeout,
            litellm.exceptions.ServiceUnavailableError,
            litellm.exceptions.InternalServerError,
            litellm.exceptions.BadGatewayError,
        ) as exc:
            raise LocalModelUnavailable("地端模型目前不可用") from exc
        except Exception as exc:  # noqa: BLE001  其餘呼叫錯誤：有原因地失敗，不誤報成「地端不可用」
            raise DomainError(f"模型呼叫失敗：{type(exc).__name__}") from exc
        latency_ms = int((time.monotonic() - started) * 1000)
        text = resp.choices[0].message.content or ""
        usage = getattr(resp, "usage", None)
        tokens = int(getattr(usage, "total_tokens", 0) or 0)
        return ModelResponse(
            text=text, tokens=tokens, latency_ms=latency_ms, cost=self._cost(litellm, resp)
        )

    def _request(self, prompt: str, system: str | None, schema: dict | None) -> dict[str, Any]:
        messages = ([{"role": "system", "content": system}] if system else []) + [
            {"role": "user", "content": prompt}
        ]
        request: dict[str, Any] = {
            "model": self._model,
            "messages": messages,
            "api_base": self._api_base,
            "timeout": self._timeout,
        }
        if schema is not None:
            # 結構化輸出：`ollama_chat/` 前綴會把 response_format 轉成 Ollama 的 format 約束
            # （AI科學家 T45 實測）。strict＋溫度 0，讓輸出可重現。
            request["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "output", "schema": schema, "strict": True},
            }
            request["temperature"] = 0
        return request

    @staticmethod
    def _cost(litellm, resp) -> float:
        try:  # 本機模型沒有單價，litellm 算不出來就是 0
            return float(litellm.completion_cost(completion_response=resp) or 0.0)
        except Exception:  # noqa: BLE001  成本只是紀錄用量，算不出來不能讓呼叫失敗
            return 0.0
