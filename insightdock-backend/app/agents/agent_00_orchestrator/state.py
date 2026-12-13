"""任務狀態：流程 state 的結構、執行期中繼資料，以及對外顯示的狀態判斷。

執行紀錄存在記憶體（LangGraph InMemorySaver），後端重啟就會消失；正式版改接 Supabase。
"""
import operator
from concurrent.futures import Future
from dataclasses import dataclass, field
from datetime import datetime, timezone
from threading import Lock
from typing import Annotated, Any, Callable, Optional, TypedDict

from langchain_core.runnables import RunnableConfig
from langgraph.types import StateSnapshot

from .schemas import DataLevel, Entry, RunStatus, Stage

Update = dict[str, Any]
#: (state, content, meta) → 要寫回 state 的欄位
Applier = Callable[[dict, dict, dict], Update]

def now() -> str:
    """UTC 時間字串（ISO 8601，到秒）。"""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def merge_dicts(left: Optional[dict], right: Optional[dict]) -> dict:
    """LangGraph reducer：合併兩個 dict（右邊覆蓋左邊）。"""
    return {**(left or {}), **(right or {})}

class RunInput(TypedDict, total=False):
    """開案時寫進流程的欄位。"""
    created_by: str
    question: str
    entry: Entry
    data_level: DataLevel
    product: Optional[dict]
    parent_run_id: Optional[str]
    stage: Stage
    discovery_round: int

class RunState(RunInput, total=False):
    """整條流程共用的 state。標了 operator.add／merge_dicts 的欄位是累加，不會被覆蓋。"""
    research_plan: dict
    research_tasks: list[dict]
    questionnaire: dict
    questionnaire_answer: str
    concept: dict
    roadmap_decision: str
    handoff: dict
    prototypes: Annotated[list[dict], operator.add]
    internal_test: dict
    test_plan: dict
    test_conditions: Annotated[list[dict], operator.add]
    test_rounds: Annotated[list[dict], operator.add]
    usability_results: dict
    analysis_report: dict
    revision_round: int
    plans: list[dict]
    selected_plan: dict
    ui_revision: dict
    retests: Annotated[list[dict], operator.add]
    adoption: str
    deliverable: dict
    outcome: dict
    closed_reason: str
    gates: Annotated[dict[str, dict], merge_dicts]
    decisions: Annotated[list[dict], operator.add]

@dataclass
class RunMeta:
    """一筆研究任務在記憶體裡的執行狀態：誰的、正在跑的工作、失敗原因。"""
    owner: str
    initial: dict
    created_at: str
    lock: Lock = field(default_factory=Lock)
    job: Optional[Future] = None
    inflight: Optional[tuple[str, dict]] = None
    failure: Optional[dict] = None

def run_config(run_id: str) -> RunnableConfig:
    """LangGraph 的設定：用 run_id 當 thread_id，才能暫停後續跑。"""
    return {"configurable": {"thread_id": run_id}, "recursion_limit": 100}

def next_prototype_version(state: dict) -> str:
    """下一個原型版本號（v1、v2…）。"""
    return f"v{len(state.get('prototypes') or []) + 1}"

def pending_gate(snapshot: StateSnapshot) -> Optional[dict]:
    """流程正停在哪個真人把關點；沒有就回 None。"""
    for task in snapshot.tasks:
        for pending in task.interrupts:
            return pending.value
    return None

def derive_status(*, running: bool, failure: Optional[dict], pending: Optional[dict],
                  values: dict, next_nodes: tuple[str, ...], closed_reason: Optional[str]) -> RunStatus:
    """依執行中、失敗、等待真人、是否跑完，判斷對外顯示的任務狀態。"""
    if running:
        return "running" if values else "queued"
    if failure:
        return "blocked_budget" if failure["kind"] == "budget_exceeded" else "failed"
    if pending:
        return "waiting_for_human"
    if values and not next_nodes:
        return "stopped" if closed_reason == "stopped" else "completed"
    return "queued"

def current_step(pending: Optional[dict], failure: Optional[dict], next_nodes: tuple[str, ...]) -> Optional[str]:
    """正在跑、暫停或失敗的節點名稱。"""
    if pending:
        return pending["kind"]
    if failure:
        return failure["node"]
    return next_nodes[0] if next_nodes else None
