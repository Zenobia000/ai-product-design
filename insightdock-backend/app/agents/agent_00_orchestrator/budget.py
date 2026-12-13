"""Token／成本估算與專案預算控管。

用量帳本目前存在記憶體，後端重啟就會消失；正式版改存 Supabase 的用量表（和資料庫負責人對齊）。
"""
from threading import Lock

from . import config
from .exceptions import AgentTaskError
from .model_selector import ModelChoice
from .schemas import ModelCall, UsageSummary

#: 每百萬 token 的估算價格（美元：輸入, 輸出），只用來做預算控管，請依實際帳單調整。
PRICES: dict[str, tuple[float, float]] = {
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-4o": (2.50, 10.00),
}
#: 不認得的雲端模型用較貴的價格估，寧可提早擋下
DEFAULT_CLOUD_PRICE = (2.50, 10.00)

def estimate_tokens(text: str) -> int:
    """粗估 token 數：中文大約一個字一個 token，估高一點對預算控管比較安全。"""
    return max(1, len(text))

def estimate_cost(choice: ModelChoice, input_tokens: int, output_tokens: int) -> float:
    """估算一次呼叫的成本（美元）；地端不計費。"""
    if not choice.billable:
        return 0.0
    price_in, price_out = PRICES.get(choice.model, DEFAULT_CLOUD_PRICE)
    return round((input_tokens * price_in + output_tokens * price_out) / 1_000_000, 6)

class UsageLedger:
    """每筆研究任務的預算與模型呼叫紀錄（執行緒安全）。"""

    def __init__(self) -> None:
        self._lock = Lock()
        self._budgets: dict[str, float] = {}
        self._calls: dict[str, list[dict]] = {}

    def open(self, run_id: str, budget_usd: float) -> None:
        """開一本新帳：設定預算並清空呼叫紀錄。"""
        with self._lock:
            self._budgets[run_id] = budget_usd
            self._calls[run_id] = []

    def set_budget(self, run_id: str, budget_usd: float) -> None:
        with self._lock:
            self._budgets[run_id] = budget_usd

    def spent(self, run_id: str) -> float:
        with self._lock:
            return round(sum(call["cost_usd"] for call in self._calls.get(run_id, [])), 6)

    def ensure_budget(self, run_id: str) -> None:
        """達到專案預算就擋下新的計費工作（人工流程不受影響）。"""
        spent, budget = self.spent(run_id), self._budgets.get(run_id, config.DEFAULT_BUDGET_USD)
        if spent >= budget:
            raise AgentTaskError("budget_exceeded",
                                 f"已用 {spent:.4f} 美元，達到專案預算 {budget:.4f} 美元；"
                                 "請調高預算後重試，或改用人工處理")

    def record(self, run_id: str, call: dict) -> None:
        with self._lock:
            self._calls.setdefault(run_id, []).append(call)

    def summary(self, run_id: str) -> UsageSummary:
        with self._lock:
            calls = list(self._calls.get(run_id, []))
            budget = self._budgets.get(run_id, config.DEFAULT_BUDGET_USD)
        spent = round(sum(call["cost_usd"] for call in calls), 6)
        return UsageSummary(budget_usd=budget, spent_usd=spent,
                            remaining_usd=round(max(budget - spent, 0.0), 6),
                            calls=[ModelCall.model_validate(call) for call in calls])
