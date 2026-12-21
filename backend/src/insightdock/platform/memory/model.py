"""模型替身：不呼叫任何模型，只記錄「走了哪條路徑」。測試與沒開 Ollama 的展示機使用。"""

from __future__ import annotations

import json
from collections import deque
from typing import Any

from insightdock.core.contracts import Route
from insightdock.core.errors import LocalModelUnavailable
from insightdock.core.ports import ModelResponse


class FakeModelClient:
    def __init__(self) -> None:
        self.calls: list[tuple[Route, str]] = []  # (路徑, prompt)；保持原本形狀
        self.requests: list[dict[str, Any]] = []  # 每次呼叫的完整請求（含 system、schema）
        self.onprem_available = True
        self.cost_per_call = 0.0  # 測試用：模擬計費
        self._responses: deque[str] = deque()

    def queue_response(self, content: str | dict | list) -> None:
        """指定接下來的呼叫要回傳什麼（先進先出）。dict／list 會轉成 JSON 字串；
        佇列用完後回到預設的 `[fake:路徑] 已分析`。測試用來餵固定的模型輸出。"""
        self._responses.append(
            content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
        )

    def complete(
        self, route: Route, prompt: str, *, system: str | None = None, schema: dict | None = None
    ) -> ModelResponse:
        self.calls.append((route, prompt))
        self.requests.append({"route": route, "prompt": prompt, "system": system, "schema": schema})
        if route == Route.onprem and not self.onprem_available:
            raise LocalModelUnavailable("地端模型目前不可用")
        text = self._responses.popleft() if self._responses else f"[fake:{route.value}] 已分析"
        return ModelResponse(
            text=text, tokens=len(prompt), latency_ms=1, cost=self.cost_per_call
        )

    def external_call_count(self) -> int:
        return sum(1 for route, _ in self.calls if route == Route.external)
