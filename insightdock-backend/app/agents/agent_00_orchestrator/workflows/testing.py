"""第二階段：1→100 做測試、做改版。

  做測試  跨階段交接 → #3 可測 Demo → #1 內測（AI 觀察）→ #1 規劃測試（鎖定版本）
          → ⏸ 真人易用性測試 → #1 分析報告
  做改版  #2 多版方案 → #3 標難度 → ⏸ 真人選定方案 → #2 改介面 → #3 HTML 原型
          → #1 同條件複測 → ⏸ 真人採用決策
            採用／不採用 → 成果交付；退回改版 → 重出方案
"""
from langgraph.graph import StateGraph

from ..aggregator import (
    AgentNode, apply_analysis, apply_difficulty, apply_internal_test, apply_plans, apply_prototype, apply_retest,
    apply_revise_ui, apply_test_plan,
)
from ..state import Update, now
from .base import HANDOFF, chain

AGENT_NODES: dict[str, AgentNode] = {
    "prepare_demo": AgentNode("demo", apply_prototype("#3 可測 Demo")),
    "run_internal_test": AgentNode("internal_test", apply_internal_test),
    "plan_tests": AgentNode("test_plan", apply_test_plan),
    "write_analysis_report": AgentNode("analysis_report", apply_analysis),
    "propose_plans": AgentNode("plans", apply_plans),
    "rate_difficulty": AgentNode("difficulty", apply_difficulty),
    "revise_ui": AgentNode("revise_ui", apply_revise_ui),
    "build_prototype": AgentNode("html_prototype", apply_prototype("#3 HTML 原型")),
    "retest": AgentNode("retest", apply_retest),
}


def handoff(state: dict) -> Update:
    """跨階段交接：把核可的方向帶進 1→100，保留來源版本。也支援直接從既有產品開案。"""
    if state.get("entry") == "existing_product":
        product = state.get("product") or {}
        data = {"source": "existing_product",
                "source_version": product.get("current_version") or "existing",
                "audience": product.get("audience") or "", "problem": state["question"],
                "hypotheses": [], "success_criteria": [], "evidence_links": [],
                "product": product, "parent_run_id": state.get("parent_run_id")}
    else:
        concept = state["concept"]
        roadmap_gates = [d for d in state.get("decisions") or [] if d["kind"] == "roadmap_decision"]
        data = {"source": "discovery", "source_version": concept["version"],
                "approved_by_gate": roadmap_gates[-1]["gate_id"] if roadmap_gates else None,
                "audience": concept.get("audience", ""), "problem": concept.get("problem", ""),
                "hypotheses": concept.get("hypotheses") or [],
                "success_criteria": concept.get("success_criteria") or [],
                "evidence_links": [f"{concept['version']}#{item['id']}"
                                   for item in concept.get("evidence") or []]}
    return {"handoff": {**data, "handed_off_at": now()}, "stage": "testing"}


def route_adoption(state: dict) -> str:
    """退回改版 → 重出方案；其他（採用／不採用）→ 成果交付。"""
    return "propose_plans" if state["adoption"] == "revise" else "deliver"


def add_edges(graph: StateGraph) -> None:
    # 做測試
    chain(graph, HANDOFF, "prepare_demo", "run_internal_test", "plan_tests",
          "usability_test", "write_analysis_report", "propose_plans")
    # 做改版
    chain(graph, "propose_plans", "rate_difficulty", "plan_selection", "revise_ui",
          "build_prototype", "retest", "adoption_decision")
    graph.add_conditional_edges("adoption_decision", route_adoption, ["propose_plans", "deliver"])
