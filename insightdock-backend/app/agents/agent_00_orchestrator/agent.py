"""#0 調度 Agent 核心：接收任務、控制流程、管理任務狀態，對外提供 API 用的操作。

派工細節在 dispatcher、流程圖在 workflows、真人把關點在 approval、結果彙整在 aggregator。
"""
import logging
import os
from concurrent.futures import Future, ThreadPoolExecutor
from threading import Lock
from typing import Any, Optional
from uuid import uuid4

from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from . import config as orch_config
from .aggregator import build_run_view, manual_content
from .approval import clean_payload, mask_pii, validate_submission
from .budget import UsageLedger
from .dispatcher import TaskDispatcher
from .exceptions import AgentTaskError, RunConflict, RunNotFound
from .router import ModelGateway, classify
from .schemas import Entry, GateSubmission, ResearchRun, ResearchRunCreate
from .state import RunInput, RunMeta, Update, now, pending_gate, run_config
from .workflows import AGENT_NODES, build_graph

logger = logging.getLogger(__name__)

class ResearchWorkflow:
    """#0 調度流程。

    wait_for_jobs=True：API 等這一段跑完（跑到下一個把關點、結束或失敗）才回應。
    wait_for_jobs=False：工作排進佇列，API 立刻回傳 queued／running，前端輪詢 GET 看進度。
    """

    def __init__(self, *, wait_for_jobs: bool = True, max_workers: int = 4,
                 checkpointer: Optional[BaseCheckpointSaver] = None,
                 ledger: Optional[UsageLedger] = None, gateway: Optional[ModelGateway] = None) -> None:
        self._wait = wait_for_jobs
        self._jobs = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="agent0-job")
        self._ledger = ledger or UsageLedger()
        self._dispatcher = TaskDispatcher(self._ledger, gateway or ModelGateway(), max_workers=max_workers * 2)
        self._registry_lock = Lock()
        self._runs: dict[str, RunMeta] = {}
        self._idempotency: dict[tuple[str, str], str] = {}
        self._graph = build_graph(self._agent_node, checkpointer or InMemorySaver())

    def close(self) -> None:
        """停止背景工作（測試與 demo 結束時呼叫）。"""
        self._jobs.shutdown(wait=False, cancel_futures=True)
        self._dispatcher.close()

    def _agent_node(self, name: str):
        node_spec = AGENT_NODES[name]

        # LangGraph 依參數名稱 config 注入 RunnableConfig，名稱不能改
        def node(state: dict, config: RunnableConfig) -> Update:
            task = node_spec.task_for(state)
            if task is None:          # 這一輪沒排到的研究
                return {}
            content, meta = self._dispatcher.dispatch(config.get("configurable", {})["thread_id"], task, state)
            return node_spec.apply(state, content, meta)
        return node

    # ------------------------------ 工作佇列 ------------------------------

    def _launch(self, run_id: str, meta: RunMeta, graph_input: Any, inflight: tuple[str, dict]) -> Future:
        """呼叫前必須持有 meta.lock；同一筆任務同時只會有一個工作在跑。"""
        meta.failure = None
        meta.inflight = inflight
        meta.job = self._jobs.submit(self._run_job, run_id, graph_input)
        return meta.job

    def _run_job(self, run_id: str, graph_input: Any) -> None:
        cfg = run_config(run_id)
        failure: Optional[dict] = None
        try:
            self._graph.invoke(graph_input, cfg)
        except AgentTaskError as exc:
            failure = {"kind": exc.kind, "reason": exc.reason, "retryable": exc.retryable}
        except Exception as exc:  # noqa: BLE001 - 任何錯誤都要讓研究員看得到、可以重試
            logger.exception("research run %s failed", run_id)
            failure = {"kind": "failed", "reason": f"未預期的錯誤：{exc}", "retryable": True}
        if failure is not None:
            pending = self._graph.get_state(cfg).next
            node = pending[0] if pending else None
            failure.update(node=node, at=now(), manual_allowed=node in AGENT_NODES)
        meta = self._runs[run_id]
        with meta.lock:
            meta.failure, meta.job, meta.inflight = failure, None, None

    def _finish(self, run_id: str, job: Optional[Future]) -> ResearchRun:
        if job is not None and self._wait:
            job.result()
        return self._view(run_id)

    # ------------------------------ 對外操作 ------------------------------

    def start(self, body: ResearchRunCreate, *, user_id: str) -> ResearchRun:
        """開案並派工。同一個 idempotency_key 重送只會建立一筆任務。"""
        question = mask_pii(body.question)
        entry: Entry = body.entry
        product = ({key: mask_pii(value) if isinstance(value, str) else value
                    for key, value in body.existing_product.model_dump().items()}
                   if body.existing_product else None)
        if body.parent_run_id:
            product, entry = self._product_from_parent(body.parent_run_id, user_id), "existing_product"
        level = classify(body.data_level, body.question,
                         *(body.existing_product.model_dump(exclude_none=True).values()
                           if body.existing_product else ()))
        run_id = f"research_{uuid4().hex}"
        graph_input: RunInput = {
            "created_by": user_id, "question": question, "entry": entry, "data_level": level,
            "product": product, "parent_run_id": body.parent_run_id,
            "stage": "testing" if entry == "existing_product" else "discovery", "discovery_round": 1,
        }
        key = (user_id, body.idempotency_key) if body.idempotency_key else None
        job: Optional[Future] = None
        with self._registry_lock:
            existing = self._idempotency.get(key) if key else None
            if existing is None:
                self._runs[run_id] = meta = RunMeta(owner=user_id, initial=dict(graph_input), created_at=now())
                if key:
                    self._idempotency[key] = run_id
                budget = orch_config.DEFAULT_BUDGET_USD if body.budget_usd is None else body.budget_usd
                self._ledger.open(run_id, budget)
                with meta.lock:
                    job = self._launch(run_id, meta, graph_input, inflight=("start", {}))
        if existing is not None:      # 同一個 idempotency_key 重送：回傳原本那筆
            with self._runs[existing].lock:
                job = self._runs[existing].job
            return self._finish(existing, job)
        return self._finish(run_id, job)

    def get(self, run_id: str, *, user_id: str) -> ResearchRun:
        """查看進度、目前節點、等待中的把關點、失敗原因、用量與預算。"""
        self._owned(run_id, user_id)
        return self._view(run_id)

    def submit(self, run_id: str, kind: str, body: GateSubmission, *, user_id: str) -> ResearchRun:
        """回覆真人把關點。同一份內容重送只會回傳目前結果，不會重跑。"""
        meta = self._owned(run_id, user_id)
        payload = clean_payload(body)
        job: Optional[Future] = None
        with meta.lock:
            if meta.job is not None:
                if meta.inflight != (kind, payload):
                    raise RunConflict("這筆研究任務正在執行，請稍後再送")
                job = meta.job
            else:
                snapshot = self._graph.get_state(run_config(run_id))
                state = snapshot.values
                gates = state.get("gates") or {}
                pending = pending_gate(snapshot)
                if body.gate_id and body.gate_id in gates:
                    if gates[body.gate_id]["payload"] != payload:
                        raise RunConflict("這個把關點已經回覆過不同的內容")
                elif pending and pending["kind"] == kind and body.gate_id in (None, pending["id"]):
                    validate_submission(kind, payload, state)
                    answer = {"payload": payload, "answered_by": user_id, "answered_at": now()}
                    job = self._launch(run_id, meta, Command(resume=answer), inflight=(kind, payload))
                else:
                    answered = [gate for gate in gates.values() if gate["kind"] == kind]
                    if not answered or body.gate_id:
                        where = pending["kind"] if pending else "沒有在等待真人"
                        raise RunConflict(f"目前不在這個把關點（目前：{where}）")
                    if answered[-1]["payload"] != payload:
                        raise RunConflict("這個把關點已經回覆過不同的內容")
        return self._finish(run_id, job)

    def retry(self, run_id: str, *, user_id: str) -> ResearchRun:
        """從失敗的節點重跑。地端失敗時不會改送雲端，只會再試一次地端。"""
        meta = self._owned(run_id, user_id)
        with meta.lock:
            if meta.job is not None:
                if meta.inflight != ("retry", {}):
                    raise RunConflict("這筆研究任務正在執行，請稍後再送")
                job = meta.job
            else:
                if meta.failure is None:
                    raise RunConflict("目前沒有失敗的任務需要重試")
                job = self._launch(run_id, meta, None, inflight=("retry", {}))
        return self._finish(run_id, job)

    def submit_manual(self, run_id: str, result: str, *, user_id: str) -> ResearchRun:
        """人工處理：研究員補上失敗那一步的結果，流程接著往下跑。"""
        meta = self._owned(run_id, user_id)
        text = mask_pii(result)
        with meta.lock:
            if meta.job is not None:
                if meta.inflight != ("manual", {"result": text}):
                    raise RunConflict("這筆研究任務正在執行，請稍後再送")
                job = meta.job
            else:
                failure = meta.failure
                if failure is None:
                    raise RunConflict("目前沒有失敗的任務需要人工處理")
                node = failure.get("node")
                if node not in AGENT_NODES:
                    raise RunConflict("這一步不能人工補上，請改用重試")
                cfg = run_config(run_id)
                state = self._graph.get_state(cfg).values
                task = AGENT_NODES[node].task_for(state) or node
                content = manual_content(task, text, state)
                update = AGENT_NODES[node].apply(state, content, {"generator": "manual", "model": None,
                                                                  "route": None})
                self._graph.update_state(cfg, update, as_node=node)
                self._dispatcher.record_manual(run_id, task)
                job = self._launch(run_id, meta, None, inflight=("manual", {"result": text}))
        return self._finish(run_id, job)

    def set_budget(self, run_id: str, budget_usd: float, *, user_id: str) -> ResearchRun:
        """調整專案預算；被預算擋下的任務調高後可以重試。"""
        self._owned(run_id, user_id)
        self._ledger.set_budget(run_id, budget_usd)
        return self._view(run_id)

    # ------------------------------ 內部 ------------------------------

    def _owned(self, run_id: str, user_id: str) -> RunMeta:
        with self._registry_lock:
            meta = self._runs.get(run_id)
        if meta is None or meta.owner != user_id:
            raise RunNotFound
        return meta

    def _product_from_parent(self, parent_id: str, user_id: str) -> dict:
        """從上一輪已結案交付的任務，整理出下一輪的「既有產品」。"""
        self._owned(parent_id, user_id)
        parent = self._graph.get_state(run_config(parent_id)).values
        deliverable = parent.get("deliverable") or {}
        if deliverable.get("kind") != "final_report":
            raise RunConflict("上一輪還沒結案交付（採用並產出結案報告），不能接著開下一輪")
        prototype = parent["prototypes"][-1]
        return {"name": f"延續 {parent_id}", "description": deliverable.get("summary", ""),
                "prototype_url": prototype.get("preview_url"), "current_version": prototype["version"],
                "audience": (parent.get("handoff") or {}).get("audience"),
                "previous_outcome": parent.get("outcome")}

    def _view(self, run_id: str) -> ResearchRun:
        meta = self._runs[run_id]
        with meta.lock:
            running = meta.job is not None
            failure = dict(meta.failure) if meta.failure else None
        snapshot = self._graph.get_state(run_config(run_id))
        pending = None if running else pending_gate(snapshot)
        return build_run_view(run_id, meta, snapshot, running=running, failure=failure, pending=pending,
                              usage=self._ledger.summary(run_id))

#: API 使用的全域實例。ORCH_BACKGROUND_JOBS=true 時改成背景執行、前端輪詢。
research_workflow = ResearchWorkflow(
    wait_for_jobs=os.getenv("ORCH_BACKGROUND_JOBS", "false").lower() not in ("1", "true", "yes"))
