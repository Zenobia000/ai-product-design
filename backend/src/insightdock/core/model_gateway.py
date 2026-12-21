"""模型閘道：唯一的模型呼叫入口（FR-CORE-11；ADR-003 提議）。

- 依 sensitivity 路由；機敏與未知只走地端。
- 每次呼叫寫一筆 ModelCallRecord，紀錄不含 prompt 與回應內容。
- 地端失敗不改走外部（FR-CORE-12）。預算閘屬 CORE-3，尚未做。
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime

from .contracts import AnalysisMode, CallOutcome, ModelCallRecord, Route, Sensitivity
from .errors import BudgetExhausted, LocalModelUnavailable, PermissionDenied
from .ports import ModelClient, Repository

_RESTRICTED = {Sensitivity.sensitive, Sensitivity.unknown}


class RoutingTable:
    """標籤 × 路徑。機敏與未知不得設成外部，違反即在建立時失敗（設定錯誤擋在啟動時）。"""

    def __init__(self, routes: Mapping[str, str]) -> None:
        table: dict[Sensitivity, Route] = {}
        for label in Sensitivity:
            if label.value not in routes:
                raise ValueError(f"路由表缺少標籤：{label.value}")
            table[label] = Route(routes[label.value])
        for label in _RESTRICTED:
            if table[label] != Route.onprem:
                raise ValueError(f"標籤 {label.value} 只能走地端（NFR-01）")
        self._table = table

    def route_for(self, sensitivity: Sensitivity) -> Route:
        return self._table[sensitivity]


@dataclass(frozen=True)
class BudgetPolicy:
    """每案模型用量上限（成本單位）。None＝不設上限。

    數值未定（Q-005，不編造）：預設不設；測試以測試用門檻驗證機制。
    已花費＝該專案所有 outcome=ok 的呼叫的 cost 加總；達到或超過上限，之後的呼叫一律被擋。
    """

    project_cost_limit: float | None = None


@dataclass(frozen=True)
class ModelResult:
    text: str
    call_id: str
    route: Route
    analysis_mode: AnalysisMode


class ModelGateway:
    def __init__(
        self,
        repo: Repository,
        client: ModelClient,
        routing: RoutingTable,
        clock: Callable[[], datetime],
        new_id: Callable[[str], str],
        budget: BudgetPolicy | None = None,
    ) -> None:
        self._repo = repo
        self._client = client
        self._routing = routing
        self._budget = budget or BudgetPolicy()
        self._clock = clock
        self._new_id = new_id

    def latest_call(self, project_id: str, run_id: str) -> ModelCallRecord | None:
        """某個 run（或呼叫者自訂的分組，例如 guide:{project}）最近一次呼叫的紀錄。

        給「AI 現在可不可用」這類顯示用：不主動探測模型（探測也是一次呼叫），看最近一次的結果。
        """
        calls = self._repo.list_model_calls(project_id=project_id, run_id=run_id)
        return calls[-1] if calls else None

    def complete(
        self,
        *,
        project_id: str,
        run_id: str,
        sensitivity: Sensitivity,
        prompt: str,
        system: str | None = None,
        schema: dict | None = None,
    ) -> ModelResult:
        """system、schema 原樣轉給客戶端（結構化輸出）；不影響路由、預算與紀錄
        （紀錄仍然只有路徑、用量、耗時、成本，不含提示詞與回應內容）。"""
        route = self._routing.route_for(sensitivity)
        if route == Route.external and sensitivity in _RESTRICTED:  # 縱深防禦
            raise PermissionDenied("機敏或未知資料不得送往外部模型")
        call_id = self._new_id("call")
        called_at = self._clock()
        limit = self._budget.project_cost_limit
        if limit is not None:
            spent = sum(
                c.cost for c in self._repo.list_model_calls(project_id=project_id)
                if c.outcome == CallOutcome.ok
            )
            if spent >= limit:  # 達案預算：不呼叫模型，留一筆被擋的紀錄（FR-CORE-13 (b)）
                self._repo.add_model_call(self._record(
                    call_id, run_id, project_id, called_at, sensitivity, route, 0, 0, 0.0,
                    CallOutcome.blocked_budget,
                ))
                raise BudgetExhausted(f"本案模型用量已達預算上限（{spent:g}／{limit:g}），已停止新增計費工作")
        try:
            resp = self._client.complete(route, prompt, system=system, schema=schema)
        except LocalModelUnavailable:
            self._repo.add_model_call(self._record(
                call_id, run_id, project_id, called_at, sensitivity, route, 0, 0, 0.0,
                CallOutcome.error,
            ))
            raise  # 不改走外部
        self._repo.add_model_call(self._record(
            call_id, run_id, project_id, called_at, sensitivity, route,
            resp.tokens, resp.latency_ms, resp.cost, CallOutcome.ok,
        ))
        mode = AnalysisMode.onprem if route == Route.onprem else AnalysisMode.external
        return ModelResult(text=resp.text, call_id=call_id, route=route, analysis_mode=mode)

    @staticmethod
    def _record(
        call_id: str, run_id: str, project_id: str, called_at: datetime,
        sensitivity: Sensitivity, route: Route, tokens: int, latency_ms: int, cost: float,
        outcome: CallOutcome,
    ) -> ModelCallRecord:
        return ModelCallRecord(
            call_id=call_id, run_id=run_id, project_id=project_id, called_at=called_at,
            sensitivity=sensitivity, route=route, tokens=tokens, latency_ms=latency_ms,
            cost=cost, outcome=outcome,
        )
