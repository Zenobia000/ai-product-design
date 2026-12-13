"""下屬 Agent 註冊表：任務名稱 → 實作函式。

各負責人把自己的實作註冊進來就能替換示範資料，例如::

    from app.agents.agent_00_orchestrator import AGENT_HANDLERS
    AGENT_HANDLERS["pain_points"] = my_pain_points   # (ctx: AgentContext) -> dict

實作只讀 ``ctx.state``、回傳 dict；要呼叫模型請用 ``ctx.ask``（#0 會負責路由、選模型與記錄用量）。
派工時會在呼叫當下查這張表，所以執行期替換也會生效。
"""
from typing import Callable

from . import mock_agents
from .planner import plan_research
from .router import AgentContext

AgentHandler = Callable[[AgentContext], dict]

#: 任務名稱 → 實作。各負責人把 mock_* 換成自己的函式即可。
AGENT_HANDLERS: dict[str, AgentHandler] = {
    "plan_research": plan_research,
    "pain_points": mock_agents.mock_pain_points,
    "scenario_simulation": mock_agents.mock_scenarios,
    "competitor_analysis": mock_agents.mock_competitors,
    "questionnaire": mock_agents.mock_questionnaire,
    "concept": mock_agents.mock_concept,
    "demo": mock_agents.mock_demo,
    "internal_test": mock_agents.mock_internal_test,
    "test_plan": mock_agents.mock_test_plan,
    "analysis_report": mock_agents.mock_analysis,
    "plans": mock_agents.mock_plans,
    "difficulty": mock_agents.mock_difficulty,
    "revise_ui": mock_agents.mock_revise_ui,
    "html_prototype": mock_agents.mock_html_prototype,
    "retest": mock_agents.mock_retest,
    "final_report": mock_agents.mock_final_report,
    "decision_report": mock_agents.mock_decision_report,
}
