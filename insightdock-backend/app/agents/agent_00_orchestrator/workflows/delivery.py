"""第三階段：成果交付與結案。

  採用   → #2 結案報告＋PRD → ⏸ 上線後登錄成效與回饋（連回採用決策）→ 結案
  不採用 → #2 決策報告 → 結案
  0→1 決定停止 → 結案
上線後可用 parent_run_id 從這一輪開下一輪。
"""
from langgraph.graph import END, StateGraph

from ..aggregator import AgentNode, apply_deliver, deliver_task
from ..state import Update
from .base import CLOSE

AGENT_NODES: dict[str, AgentNode] = {
    "deliver": AgentNode(deliver_task, apply_deliver),
}


def close(state: dict) -> Update:
    """0→1 階段決定停止：直接結案。"""
    return {"stage": "closed", "closed_reason": "stopped"}


def route_deliver(state: dict) -> str:
    """採用才需要登錄上線成效；不採用交付決策報告後就結束。"""
    return "launch_outcome" if state.get("adoption") == "adopt" else END


def add_edges(graph: StateGraph) -> None:
    graph.add_conditional_edges("deliver", route_deliver, ["launch_outcome", END])
    graph.add_edge("launch_outcome", END)
    graph.add_edge(CLOSE, END)
