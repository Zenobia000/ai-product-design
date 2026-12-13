"""派工：呼叫下屬 Agent，並套用三階段共用的關卡。

每次派工依序經過：資料分級路由 → 依成本選模型 → 預算控管 → 逾時 → 記錄用量。
"""
import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout

from . import config, registry
from .budget import UsageLedger, estimate_cost
from .exceptions import AgentTaskError, LocalModelUnavailable
from .model_selector import select_model
from .router import AgentContext, ModelGateway, data_level_for
from .schemas import TASKS, FailureKind
from .state import now

class TaskDispatcher:
    """把一個任務派給註冊的 Agent 實作，並負責路由、預算、逾時與用量紀錄。"""

    def __init__(self, ledger: UsageLedger, gateway: ModelGateway, *, max_workers: int) -> None:
        self._ledger = ledger
        self._gateway = gateway
        self._calls = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="agent0-call")

    def close(self) -> None:
        self._calls.shutdown(wait=False, cancel_futures=True)

    def dispatch(self, run_id: str, task: str, state: dict) -> tuple[dict, dict]:
        """派工的共用關卡：資料分級路由 → 依成本選模型 → 預算控管 → 逾時 → 記錄用量。

        回傳 (content, meta)：content 是 Agent 的輸出，meta 是 generator／model／route。
        失敗時丟 AgentTaskError，流程停在這一步等研究員重試或人工處理。
        """
        spec = TASKS[task]
        level = data_level_for(state.get("data_level"), spec)
        choice = select_model(spec, level)
        call = {"agent": spec.agent, "task": task, "label": spec.label, "model": choice.model,
                "route": choice.route, "tier": choice.tier, "data_level": level, "generator": "mock",
                "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0, "estimated": True,
                "elapsed_s": 0.0, "error": None, "at": now()}
        if choice.billable:
            try:
                self._ledger.ensure_budget(run_id)
            except AgentTaskError as exc:
                self._ledger.record(run_id, {**call, "status": "budget_exceeded", "error": exc.reason})
                raise
        ctx = AgentContext(run_id=run_id, task=task, state=dict(state), choice=choice, gateway=self._gateway)
        started = time.monotonic()
        timeout = config.TASK_TIMEOUT_S
        future = self._calls.submit(registry.AGENT_HANDLERS[task], ctx)
        try:
            content = future.result(timeout=timeout)
            if not isinstance(content, dict):
                raise TypeError(f"{task} 的實作要回傳 dict，收到 {type(content).__name__}")
        except FutureTimeout:
            future.cancel()
            reason = f"{spec.agent} {spec.label} 超過 {timeout:g} 秒沒有回應"
            self._ledger.record(run_id, {**call, "status": "timeout", "error": reason,
                                         "elapsed_s": round(time.monotonic() - started, 3)})
            raise AgentTaskError("timeout", reason) from None
        except Exception as exc:
            kind: FailureKind = "local_unavailable" if isinstance(exc, LocalModelUnavailable) else "failed"
            reason = f"{spec.agent} {spec.label} 失敗：{exc}"
            self._ledger.record(run_id, {**call, "status": kind, "error": reason,
                                         "elapsed_s": round(time.monotonic() - started, 3)})
            raise AgentTaskError(kind, reason) from exc
        cost = estimate_cost(choice, ctx.input_tokens, ctx.output_tokens)
        self._ledger.record(run_id, {**call, "status": "ok", "generator": ctx.generator,
                                     "input_tokens": ctx.input_tokens, "output_tokens": ctx.output_tokens,
                                     "cost_usd": cost, "elapsed_s": round(time.monotonic() - started, 3)})
        return content, {"generator": ctx.generator, "model": choice.model, "route": choice.route}

    def record_manual(self, run_id: str, task: str) -> None:
        """研究員人工補上結果時，在用量帳本留一筆 manual 紀錄（不計費）。"""
        spec = TASKS.get(task)
        self._ledger.record(run_id, {
            "agent": spec.agent if spec else "#0", "task": task, "label": spec.label if spec else task,
            "model": None, "route": None, "tier": None, "data_level": None, "status": "manual",
            "generator": "manual", "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0,
            "estimated": False, "elapsed_s": 0.0, "error": None, "at": now()})
