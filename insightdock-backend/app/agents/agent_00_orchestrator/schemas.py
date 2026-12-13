"""#0 調度 Agent 的型別定義、派工任務規格表與 API 格式（Pydantic）。

這裡只放資料結構，不放流程邏輯；API 格式的類別名稱與欄位就是前端的合約，改動前要先和前端對齊
（tests/test_openapi.py 會檢查 docs/openapi.json）。
"""
from dataclasses import dataclass
from typing import Annotated, Any, Literal, Optional, get_args

from pydantic import BaseModel, Field, StringConstraints, model_validator

# ======================================================================
# 型別
# ======================================================================

ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
LongText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=8000)]

AgentName = Literal["#0", "#1", "#2", "#3"]
DataLevel = Literal["public", "internal", "sensitive"]
Route = Literal["local", "cloud"]
Tier = Literal["cheap", "strong"]
Entry = Literal["discovery", "existing_product"]
Stage = Literal["discovery", "testing", "revision", "delivered", "closed"]
ResearchTaskKind = Literal["pain_points", "scenario_simulation", "competitor_analysis"]
GateKind = Literal["expert_questionnaire", "roadmap_decision", "usability_test",
                   "plan_selection", "adoption_decision", "launch_outcome"]
RoadmapChoice = Literal["advance", "pivot", "gather_evidence", "stop"]
AdoptionChoice = Literal["adopt", "revise", "abandon"]
RunStatus = Literal["queued", "running", "waiting_for_human", "failed", "blocked_budget",
                    "completed", "stopped"]
FailureKind = Literal["failed", "timeout", "local_unavailable", "budget_exceeded"]
CallStatus = Literal["ok", "failed", "timeout", "local_unavailable", "budget_exceeded", "manual"]

ALL_RESEARCH_KINDS: tuple[str, ...] = get_args(ResearchTaskKind)

# ======================================================================
# 派工任務規格表
# ======================================================================

@dataclass(frozen=True)
class TaskSpec:
    """一種派工任務：交給誰、難不難、會碰到哪種資料（決定走地端或雲端）。"""
    agent: AgentName
    label: str
    complexity: Literal["simple", "complex"]
    data: Literal["question", "prototype", "human_data"]

TASKS: dict[str, TaskSpec] = {
    "plan_research": TaskSpec("#0", "拆解研究任務", "simple", "question"),
    "pain_points": TaskSpec("#1", "痛點收集", "simple", "question"),
    "scenario_simulation": TaskSpec("#1", "情境推演", "complex", "question"),
    "competitor_analysis": TaskSpec("#1", "競品分析", "simple", "question"),
    "questionnaire": TaskSpec("#1", "找出缺漏＋專家問卷", "simple", "question"),
    "concept": TaskSpec("#1", "產出概念＋roadmap", "complex", "question"),
    "demo": TaskSpec("#3", "可測 Demo", "simple", "prototype"),
    "internal_test": TaskSpec("#1", "Agent 內測", "complex", "prototype"),
    "test_plan": TaskSpec("#1", "規劃測試", "simple", "prototype"),
    "analysis_report": TaskSpec("#1", "分析報告", "complex", "human_data"),
    "plans": TaskSpec("#2", "多版方案", "complex", "prototype"),
    "difficulty": TaskSpec("#3", "標實作難度", "simple", "prototype"),
    "revise_ui": TaskSpec("#2", "修改介面", "complex", "prototype"),
    "html_prototype": TaskSpec("#3", "HTML 原型", "complex", "prototype"),
    "retest": TaskSpec("#1", "同條件複測", "complex", "human_data"),
    "final_report": TaskSpec("#2", "結案報告＋PRD", "complex", "human_data"),
    "decision_report": TaskSpec("#2", "決策報告", "simple", "human_data"),
}

# ======================================================================
# API 格式：Request
# ======================================================================

class ExistingProduct(BaseModel):
    name: ShortText
    description: LongText
    prototype_url: Optional[str] = None
    current_version: Optional[str] = None
    audience: Optional[str] = None

class ResearchRunCreate(BaseModel):
    question: ShortText
    entry: Entry = Field(
        default="discovery",
        description="discovery＝從 0→1 找方向；existing_product＝直接從既有產品開 1→100")
    existing_product: Optional[ExistingProduct] = Field(
        default=None, description="entry=existing_product 時必填（有 parent_run_id 時免填）")
    parent_run_id: Optional[str] = Field(default=None, description="從已結案交付的一輪開下一輪")
    data_level: Optional[DataLevel] = Field(default=None, description="不填＝分級不明，當作機敏，只走地端模型")
    budget_usd: Optional[float] = Field(default=None, ge=0, le=100_000, description="不填用預設預算")
    idempotency_key: Optional[str] = Field(default=None, max_length=200, description="重送同一個 key 只會建立一筆任務")

    @model_validator(mode="after")
    def _check_entry(self) -> "ResearchRunCreate":
        if self.entry == "existing_product" and not (self.existing_product or self.parent_run_id):
            raise ValueError("從既有產品開案需要 existing_product 或 parent_run_id")
        return self

class GateSubmission(BaseModel):
    """所有真人把關點回覆的共同欄位。"""
    gate_id: Optional[str] = Field(
        default=None,
        description="回覆哪個把關點（pending_gate.id）；迴圈中建議帶上，避免舊答案被當成新一輪的答案")

#: 舊名稱（單檔版本用的私有類別名），保留給既有程式使用
_GateSubmission = GateSubmission

class ExpertQuestionnaireSubmission(GateSubmission):
    answer: LongText

class RoadmapDecisionSubmission(GateSubmission):
    decision: RoadmapChoice = Field(description="advance 推進／pivot 轉向／gather_evidence 補證／stop 停止")
    reason: ShortText
    new_question: Optional[ShortText] = Field(default=None, description="轉向時的新問題，不填沿用原本的問題")

class UsabilityTestSubmission(GateSubmission):
    sessions: int = Field(ge=1, le=500, description="完成的測試場次")
    observations: LongText
    test_conditions_changes: Optional[ShortText] = Field(default=None, description="測試條件有改時填寫，會另存新版")

class PlanSelectionSubmission(GateSubmission):
    plan_id: ShortText
    reason: ShortText

class AdoptionDecisionSubmission(GateSubmission):
    decision: AdoptionChoice = Field(description="adopt 採用／revise 退回改版／abandon 不採用（產出決策報告）")
    reason: ShortText

class LaunchOutcomeSubmission(GateSubmission):
    metrics: LongText
    observation_period: ShortText
    feedback_source: ShortText
    feedback: Optional[LongText] = None

class ManualResultSubmission(BaseModel):
    result: LongText


class BudgetUpdate(BaseModel):
    budget_usd: float = Field(ge=0, le=100_000)


GATE_SUBMISSIONS: dict[str, type[GateSubmission]] = {
    "expert_questionnaire": ExpertQuestionnaireSubmission,
    "roadmap_decision": RoadmapDecisionSubmission,
    "usability_test": UsabilityTestSubmission,
    "plan_selection": PlanSelectionSubmission,
    "adoption_decision": AdoptionDecisionSubmission,
    "launch_outcome": LaunchOutcomeSubmission,
}


# ======================================================================
# API 格式：Response
# ======================================================================

class ResearchTask(BaseModel):
    kind: ResearchTaskKind
    assigned_to: Literal["#1"]
    status: Literal["pending", "done"]
    result: Optional[str] = None
    generator: Optional[str] = None
    model: Optional[str] = None
    route: Optional[Route] = None


class PendingGate(BaseModel):
    id: str
    kind: GateKind
    prompt: str
    options: list[str] = Field(default_factory=list)
    context: dict[str, Any] = Field(default_factory=dict)


class TaskFailure(BaseModel):
    node: Optional[str]
    kind: FailureKind
    reason: str
    retryable: bool
    manual_allowed: bool
    at: str


class Decision(BaseModel):
    gate_id: str
    kind: GateKind
    decision: str
    reason: Optional[str] = None
    version: Optional[str] = None
    stage: Stage
    decided_by: str
    decided_at: str


class ModelCall(BaseModel):
    agent: AgentName
    task: str
    label: str
    model: Optional[str]
    route: Optional[Route]
    tier: Optional[Tier]
    data_level: Optional[DataLevel]
    status: CallStatus
    generator: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    estimated: bool
    elapsed_s: float
    error: Optional[str] = None
    at: str


class UsageSummary(BaseModel):
    budget_usd: float
    spent_usd: float
    remaining_usd: float
    calls: list[ModelCall]


class Prototype(BaseModel):
    version: str
    preview_url: Optional[str]
    source: str
    notes: str
    based_on: Optional[str]
    generator: Optional[str]
    created_at: str


class LockedRound(BaseModel):
    round_id: str
    kind: Literal["usability", "retest"]
    prototype_version: str
    test_conditions_version: str
    locked_at: str


class ResearchRun(BaseModel):
    id: str
    question: str
    entry: Entry
    data_level: DataLevel
    parent_run_id: Optional[str] = None
    stage: Stage
    status: RunStatus
    current_step: Optional[str] = Field(default=None, description="正在跑、暫停或失敗的節點")
    pending_gate: Optional[PendingGate] = None
    failure: Optional[TaskFailure] = None
    discovery_round: int = 1
    revision_round: int = 0
    research_tasks: list[ResearchTask] = Field(default_factory=list)
    questionnaire: Optional[dict[str, Any]] = None
    concept: Optional[dict[str, Any]] = None
    handoff: Optional[dict[str, Any]] = None
    prototypes: list[Prototype] = Field(default_factory=list)
    test_conditions: list[dict[str, Any]] = Field(default_factory=list)
    test_rounds: list[LockedRound] = Field(default_factory=list)
    internal_test: Optional[dict[str, Any]] = None
    test_plan: Optional[dict[str, Any]] = None
    usability_results: Optional[dict[str, Any]] = None
    analysis_report: Optional[dict[str, Any]] = None
    plans: list[dict[str, Any]] = Field(default_factory=list)
    selected_plan: Optional[dict[str, Any]] = None
    ui_revision: Optional[dict[str, Any]] = None
    retests: list[dict[str, Any]] = Field(default_factory=list)
    deliverable: Optional[dict[str, Any]] = None
    outcome: Optional[dict[str, Any]] = None
    decisions: list[Decision] = Field(default_factory=list)
    usage: UsageSummary
    created_at: str
