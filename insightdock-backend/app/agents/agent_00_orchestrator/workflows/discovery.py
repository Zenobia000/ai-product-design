"""第一階段：0→1 找方向。

  #0 拆解任務 → #1 痛點收集 → #1 情境推演 → #1 競品分析 → #1 找缺漏＋擬問卷
  → ⏸ 真人填專家問卷 → #1 產出概念＋roadmap → ⏸ 真人決定做不做
    推進 → 跨階段交接；轉向／補證 → 回到 #0 拆解任務；停止 → 結案
"""
from typing import Callable, Optional

from langgraph.graph import StateGraph

from ..aggregator import AgentNode, apply_concept, apply_plan, apply_questionnaire, apply_research
from .base import CLOSE, HANDOFF, chain

ENTRY = "plan_research"


def planned(kind: str) -> Callable[[dict], Optional[str]]:
    """只有 #0 這一輪有排到的研究才派工，沒排到的回 None（跳過）。"""
    def task(state: dict) -> Optional[str]:
        planned_kinds = {item["kind"] for item in state.get("research_tasks") or []}
        return kind if kind in planned_kinds else None
    return task


AGENT_NODES: dict[str, AgentNode] = {
    "plan_research": AgentNode("plan_research", apply_plan),
    "research_pain_points": AgentNode(planned("pain_points"), apply_research("pain_points")),
    "research_scenarios": AgentNode(planned("scenario_simulation"), apply_research("scenario_simulation")),
    "research_competitors": AgentNode(planned("competitor_analysis"), apply_research("competitor_analysis")),
    "draft_questionnaire": AgentNode("questionnaire", apply_questionnaire),
    "concept_and_roadmap": AgentNode("concept", apply_concept),
}


def route_roadmap(state: dict) -> str:
    """真人的 roadmap 決定：推進 → 交接；停止 → 結案；轉向／補證 → 回到拆解任務。"""
    return {"advance": HANDOFF, "stop": CLOSE}.get(state["roadmap_decision"], ENTRY)


def add_edges(graph: StateGraph) -> None:
    chain(graph, ENTRY, "research_pain_points", "research_scenarios",
          "research_competitors", "draft_questionnaire", "expert_questionnaire",
          "concept_and_roadmap", "roadmap_decision")
    graph.add_conditional_edges("roadmap_decision", route_roadmap, [HANDOFF, ENTRY, CLOSE])
