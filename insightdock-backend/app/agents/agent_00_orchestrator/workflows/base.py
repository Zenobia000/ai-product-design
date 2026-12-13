"""三個階段共用的流程圖小工具與跨階段節點名稱。"""
from itertools import pairwise
from typing import Any, Callable

from langgraph.graph import StateGraph

from ..state import Update

#: 跨階段交接（0→1 推進，或從既有產品直接開案）
HANDOFF = "cross_stage_handoff"
#: 停止研究並結案
CLOSE = "close"


def chain(graph: StateGraph, *nodes: str) -> None:
    """依序把節點用一般的邊串起來。"""
    for left, right in pairwise(nodes):
        graph.add_edge(left, right)


def as_node(fn: Callable[..., Update]) -> Any:
    """LangGraph 的 add_node 型別要求節點收 TypedDict；這裡的節點都用 dict 讀 state，統一在這裡轉型給型別檢查器。"""
    return fn
