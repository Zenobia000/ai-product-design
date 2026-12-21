"""模型替身：不呼叫任何模型，只記錄「走了哪條路徑」。Ollama 接上前使用。"""

from __future__ import annotations

from insightdock.core.contracts import Route
from insightdock.core.errors import LocalModelUnavailable
from insightdock.core.ports import ModelResponse


class FakeModelClient:
    def __init__(self) -> None:
        self.calls: list[tuple[Route, str]] = []
        self.onprem_available = True
        self.cost_per_call = 0.0  # 測試用：模擬計費

    def complete(self, route: Route, prompt: str) -> ModelResponse:
        self.calls.append((route, prompt))
        if route == Route.onprem and not self.onprem_available:
            raise LocalModelUnavailable("地端模型目前不可用")
        return ModelResponse(text=f"[fake:{route.value}] 已分析", tokens=len(prompt), latency_ms=1, cost=self.cost_per_call)

    def external_call_count(self) -> int:
        return sum(1 for route, _ in self.calls if route == Route.external)
