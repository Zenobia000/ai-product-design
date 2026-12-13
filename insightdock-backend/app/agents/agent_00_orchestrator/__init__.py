"""#0 調度 Agent：拆解問題、派工給 #1／#2／#3、彙整結果，遇到真人把關點就暫停。

流程（對照 Notion「分工」頁與 #0 流程圖）：

  0→1 找方向   #0 拆解任務 → #1 痛點收集 → #1 情境推演 → #1 競品分析 → #1 找缺漏＋擬問卷
               → ⏸ 真人填專家問卷 → #1 產出概念＋roadmap → ⏸ 真人決定做不做
                 推進 → 跨階段交接；轉向／補證 → 回到 #0 拆解任務；停止 → 結案
  1→100 做測試 跨階段交接 → #3 可測 Demo → #1 內測（AI 觀察）→ #1 規劃測試（鎖定版本）
               → ⏸ 真人易用性測試 → #1 分析報告
  1→100 做改版 #2 多版方案 → #3 標難度 → ⏸ 真人選定方案 → #2 改介面 → #3 HTML 原型
               → #1 同條件複測 → ⏸ 真人採用決策
                 採用 → #2 結案報告＋PRD；退回改版 → 重出方案；不採用 → #2 決策報告
  上線後       ⏸ 登錄成效與回饋，連回採用決策；可用 parent_run_id 從這一輪開下一輪

三階段共用（每次派工都經過 dispatcher.TaskDispatcher.dispatch）：
  - 資料分級路由：機敏資料（未公開原型、可辨識個人的內容）只走地端模型；分級不明當作機敏；
    地端失敗時不改送雲端，由研究員重試或人工處理
  - 預算控管：每次呼叫記錄用量、耗時、成本；達到專案預算就擋下新的計費工作，人工流程照常可用
  - 依成本選模型：簡單任務用便宜模型，難的用強模型
  - 任務狀態：顯示進度、逾時／失敗原因、可重試；同一份送出只建立一份結果

目前 #1／#2／#3 都是示範資料（mock_agents.py）。各負責人把自己的實作註冊進 AGENT_HANDLERS
就能替換，#0 的流程、路由與預算控管不用改。
執行紀錄存在記憶體（InMemorySaver＋UsageLedger），後端重啟就會消失；
正式版改接 Supabase（和資料庫負責人對齊資料表）。

模組分工：
  agent           核心調度（ResearchWorkflow、research_workflow）
  planner         拆解研究任務          dispatcher      派工、逾時、用量紀錄
  registry        下屬 Agent 註冊表      router          資料分級、地端／雲端路由
  model_selector  依成本選模型          budget          token／成本估算、預算控管
  state           流程 state 與任務狀態  approval        真人把關點
  aggregator      結果寫回與彙整        workflows       三階段流程圖
  schemas         型別與 API 格式        prompts／exceptions／config
"""
import sys
from types import ModuleType
from typing import Any

from . import config
from .agent import ResearchWorkflow, research_workflow
from .aggregator import AgentNode
from .budget import DEFAULT_CLOUD_PRICE, PRICES, UsageLedger, estimate_cost, estimate_tokens
from .exceptions import AgentTaskError, InvalidSubmission, LocalModelUnavailable, RunConflict, RunNotFound
from .model_selector import MODELS, ModelChoice, select_model
from .prompts import PLAN_SYSTEM
from .registry import AGENT_HANDLERS, AgentHandler
from .router import AgentContext, ModelGateway, classify, data_level_for
from .schemas import (
    ALL_RESEARCH_KINDS, GATE_SUBMISSIONS, TASKS, AdoptionChoice, AdoptionDecisionSubmission, AgentName, BudgetUpdate,
    CallStatus, DataLevel, Decision, Entry, ExistingProduct, ExpertQuestionnaireSubmission, FailureKind, GateKind,
    GateSubmission, LaunchOutcomeSubmission, LockedRound, LongText, ManualResultSubmission, ModelCall, PendingGate,
    PlanSelectionSubmission, Prototype, ResearchRun, ResearchRunCreate, ResearchTask, ResearchTaskKind,
    RoadmapChoice, RoadmapDecisionSubmission, Route, RunStatus, ShortText, Stage, TaskFailure, TaskSpec, Tier,
    UsabilityTestSubmission, UsageSummary,
)
from .schemas import _GateSubmission  # noqa: F401 - 單檔版本的舊名稱，維持相容
from .state import Applier, Update
from .workflows import AGENT_NODES

# ======================================================================
# 相容層：讓單檔版本的用法照常運作
# ======================================================================
# 舊版是單一模組，測試與其他程式會直接改模組上的設定，例如
#     monkeypatch.setattr(agent_0, "TASK_TIMEOUT_S", 0.05)
# 拆成套件後，這些設定實際存在 config.py。下面讓「讀」與「寫」這幾個名稱都轉到 config，
# 整個套件只有一份值，不會出現改了卻沒生效的情況。

DEFAULT_BUDGET_USD: float
TASK_TIMEOUT_S: float
LOCAL_BASE_URL: str
LOCAL_API_KEY: str

def _forward_to_config(name: str) -> property:
    def get(_module: ModuleType) -> Any:
        return getattr(config, name)

    def set_(_module: ModuleType, value: Any) -> None:
        setattr(config, name, value)

    return property(get, set_, doc=f"轉到 config.{name}")

class _CompatModule(ModuleType):
    DEFAULT_BUDGET_USD = _forward_to_config("DEFAULT_BUDGET_USD")
    TASK_TIMEOUT_S = _forward_to_config("TASK_TIMEOUT_S")
    LOCAL_BASE_URL = _forward_to_config("LOCAL_BASE_URL")
    LOCAL_API_KEY = _forward_to_config("LOCAL_API_KEY")

sys.modules[__name__].__class__ = _CompatModule

__all__ = [
    # 核心
    "ResearchWorkflow", "research_workflow", "Update", "Applier",
    # 下屬 Agent 介面
    "AGENT_HANDLERS", "AgentHandler", "AgentContext", "AGENT_NODES", "AgentNode", "TASKS", "TaskSpec",
    # 路由、選模型、預算
    "classify", "data_level_for", "ModelGateway", "MODELS", "ModelChoice", "select_model",
    "PRICES", "DEFAULT_CLOUD_PRICE", "UsageLedger", "estimate_cost", "estimate_tokens",
    "DEFAULT_BUDGET_USD", "TASK_TIMEOUT_S", "LOCAL_BASE_URL", "LOCAL_API_KEY",
    # 提示詞
    "PLAN_SYSTEM",
    # 例外
    "AgentTaskError", "LocalModelUnavailable", "RunNotFound", "RunConflict", "InvalidSubmission",
    # 型別
    "ShortText", "LongText", "AgentName", "DataLevel", "Route", "Tier", "Entry", "Stage", "ResearchTaskKind",
    "GateKind", "RoadmapChoice", "AdoptionChoice", "RunStatus", "FailureKind", "CallStatus", "ALL_RESEARCH_KINDS",
    # API 格式
    "ExistingProduct", "ResearchRunCreate", "GateSubmission", "ExpertQuestionnaireSubmission",
    "RoadmapDecisionSubmission", "UsabilityTestSubmission", "PlanSelectionSubmission",
    "AdoptionDecisionSubmission", "LaunchOutcomeSubmission", "ManualResultSubmission", "BudgetUpdate",
    "GATE_SUBMISSIONS", "ResearchTask", "PendingGate", "TaskFailure", "Decision", "ModelCall", "UsageSummary",
    "Prototype", "LockedRound", "ResearchRun",
]
