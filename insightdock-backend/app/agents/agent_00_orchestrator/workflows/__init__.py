"""三階段流程：組出 #0 的 LangGraph 流程圖。

  discovery  第一階段：0→1 找方向
  testing    第二階段：1→100 做測試、做改版
  delivery   第三階段：成果交付與結案
"""
from typing import Callable, get_args

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph import START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from ..aggregator import AgentNode
from ..approval import gate_node
from ..schemas import GateKind
from ..state import RunInput, RunState, Update
from . import delivery, discovery, testing
from .base import CLOSE, HANDOFF, as_node

#: 流程圖上所有派工節點（依階段順序）
AGENT_NODES: dict[str, AgentNode] = {**discovery.AGENT_NODES, **testing.AGENT_NODES, **delivery.AGENT_NODES}

#: 依節點名稱建立派工節點的函式；由 ResearchWorkflow 提供（裡面會呼叫 dispatcher）
AgentNodeFactory = Callable[[str], Callable[..., Update]]


def route_start(state: dict) -> str:
    """從既有產品開案直接跳到跨階段交接；否則從 0→1 開始。"""
    return HANDOFF if state.get("entry") == "existing_product" else discovery.ENTRY


def build_graph(make_agent_node: AgentNodeFactory, checkpointer: BaseCheckpointSaver) -> CompiledStateGraph:
    """組出完整流程圖：派工節點、#0 自己的節點、真人把關點，以及三個階段的邊。"""
    graph = StateGraph(RunState, input_schema=RunInput)
    for name in AGENT_NODES:
        graph.add_node(name, as_node(make_agent_node(name)))
    graph.add_node(HANDOFF, as_node(testing.handoff))
    graph.add_node(CLOSE, as_node(delivery.close))
    for kind in get_args(GateKind):
        graph.add_node(kind, as_node(gate_node(kind)))

    graph.add_conditional_edges(START, route_start, [discovery.ENTRY, HANDOFF])
    discovery.add_edges(graph)
    testing.add_edges(graph)
    delivery.add_edges(graph)
    return graph.compile(checkpointer=checkpointer)


__all__ = ["AGENT_NODES", "AgentNodeFactory", "build_graph", "route_start"]
