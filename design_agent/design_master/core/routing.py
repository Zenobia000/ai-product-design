"""模型路由（docs ADR-003、ADR-006、PROT §3.2「路由」）。

- 輸入取最嚴分級；只有 exportable（可外送）可走雲端，sensitive／unknown 一律地端。
- 雲端失敗不自動改走地端；由人執行 `retry-generation --onprem`（route_override=onprem）。
- CloudGuard 是第二道防線：即使上層判斷出錯，非 exportable 的請求也不會送出去。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from design_master.core.errors import LLMError
from design_master.ports import LLMProviderPort
from design_master.ports.contracts import LLMResult

LOCAL = "local_gpu"
CLOUD = "cloud"


@dataclass
class RouteDecision:
    route: str
    reason: str


def decide_route(sensitivity: str, cloud_configured: bool, route_override: str = "") -> RouteDecision:
    if route_override == "onprem":
        return RouteDecision(LOCAL, "使用者要求改用地端重試（route_override=onprem）")
    if sensitivity != "exportable":
        return RouteDecision(LOCAL, f"資料分級為 {sensitivity}，只走地端模型")
    if not cloud_configured:
        return RouteDecision(LOCAL, "資料可外送，但未設定雲端模型，使用地端模型")
    return RouteDecision(CLOUD, "資料分級為 exportable，走雲端模型")


class CloudModelUnavailable(LLMError):
    """雲端模型呼叫失敗（docs 錯誤碼 cloud_model_unavailable）。不自動改走地端。"""

    code = "cloud_model_unavailable"


class CloudGuard(LLMProviderPort):
    """包住雲端 Provider：分級不是 exportable 時拒絕外送；呼叫失敗轉成 CloudModelUnavailable。"""

    mode = "cloud_guard"

    def __init__(self, inner: LLMProviderPort, sensitivity: str) -> None:
        self.inner = inner
        self.sensitivity = sensitivity
        self.name = getattr(inner, "name", "雲端模型")
        self.model = getattr(inner, "model", "")
        self.outbound_calls = 0

    def complete(self, system: str, user: str, json_schema: dict[str, Any] | None = None) -> LLMResult:
        if self.sensitivity != "exportable":
            raise LLMError(f"資料分級為 {self.sensitivity}，禁止送往雲端模型")
        self.outbound_calls += 1
        try:
            return self.inner.complete(system, user, json_schema)
        except LLMError as exc:
            raise CloudModelUnavailable(f"雲端模型不可用：{exc}") from None
