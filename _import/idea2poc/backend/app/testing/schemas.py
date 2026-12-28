"""內測 `/testing` 的公開契約（docs/06_api/MVP-merge-contract.md §2.2～2.6、§4）。"""
from __future__ import annotations

from typing import Annotated, Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from shared.schemas.models import GroundedQuote

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]
ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Device = Literal["desktop", "mobile"]
DEVICE = Field("desktop", description="desktop＝1280×800；mobile＝390×844，是手機寬度的桌面瀏覽器，不是真手機")
Level = Literal["low", "medium", "high"]
DocStatus = Literal["none", "draft", "confirmed"]


def _id(prefix: str):
    return Annotated[str, StringConstraints(pattern=rf"^{prefix}_[A-Za-z0-9-]{{1,40}}$")]     # 與 tester 的 common.schema.json 相同


PersonaId, TaskId, CriterionId, BoundaryId, RunId = _id("per"), _id("tsk"), _id("crt"), _id("bnd"), _id("run")


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ErrorDetail(BaseModel):
    model_config = ConfigDict(extra="allow")     # run_active 等會另附欄位
    code: str
    message: str


class ErrorBody(BaseModel):
    detail: ErrorDetail


class Job(Model):
    """產生工作的狀態；與文件本身的狀態分開，重新產生時舊內容仍可看。"""
    status: Literal["idle", "running", "paused_budget", "failed"] = "idle"
    error: Optional[ErrorDetail] = None


class Upstream(Model):
    kind: Literal["checkpoint", "personas", "plan", "run", "prototype"]
    ref: str


class StaleReason(Model):
    code: Literal["upstream_reopened", "upstream_changed", "newer_version", "project_reopened"]
    message: str


class Versioned(Model):
    version: int = Field(ge=0, description="0＝還沒有內容")
    based_on: list[Upstream] = []
    stale: bool = Field(False, description="過期只標示，不刪除、不自動重跑")
    stale_reasons: list[StaleReason] = []
    job: Job = Job()


# ---------------------------------------------------------------- 人設
class Strategy(Model):
    scan_scope: Literal["viewport_first", "full_page_first"]
    entry_preference: Literal["search_first", "navigation_first", "content_first"]
    label_matching: Literal["literal", "inferential"]
    switch_after: Literal[1, 2, 3]
    give_up_after: Literal[2, 4, 6]
    review_before_submit: bool


class TestPersona(Model):
    __test__ = False
    id: PersonaId
    source_persona_id: Optional[str] = Field(None, description="辯論人設的編號，例如 P1；新增的人設為 null")
    name: ShortText
    role: str = ""
    age: Optional[int] = None
    background: str = ""
    grounded_in: list[GroundedQuote] = []
    is_synthetic: Literal[True] = True
    goal: Text
    product_familiarity: Level
    operation_experience: Level
    exploration_patience: Level
    strategy: Strategy
    strategy_summary: Text


def _unique(items: list, what: str) -> None:
    if len({i.id for i in items}) != len(items):
        raise ValueError(f"{what} id 重複")


class PersonaSet(Versioned):
    status: DocStatus
    personas: list[TestPersona] = Field([], max_length=8)
    assumptions: list[str] = []
    confirmed_at: Optional[str] = None


class PersonasPut(Model):
    base_version: int = Field(ge=0)
    personas: list[TestPersona] = Field(min_length=1, max_length=8)

    @model_validator(mode="after")
    def _ids(self):
        _unique(self.personas, "人設")
        return self


class GenerateBody(Model):
    note: Optional[Text] = Field(None, description="重新產生時的意見")


class ConfirmBody(Model):
    version: int = Field(ge=1, description="使用者看到的版本；不是最新版就回 409")


# ---------------------------------------------------------------- 計畫
class SuccessCriterion(Model):
    id: CriterionId
    description: Text
    check: Literal["visible_text", "url_contains", "semantic"]
    expected: Optional[Text] = None

    @model_validator(mode="after")
    def _expected(self):
        if (self.check == "semantic") != (self.expected is None):
            raise ValueError("semantic 不填 expected；其他檢查方式必填")
        return self


class StopBoundary(Model):
    id: BoundaryId
    description: Text
    blocked_labels: list[ShortText] = Field(min_length=1, max_length=20)


class TestTask(Model):
    __test__ = False
    id: TaskId
    name: ShortText
    goal: Text
    available_data: list[Text] = Field([], max_length=20)
    start_path: str = Field("/", pattern=r"^/([^/\\][^\\]*)?$", description="相對於受測版本根目錄；不收完整網址")
    success_criteria: list[SuccessCriterion] = Field(min_length=1, max_length=5)
    acceptance_refs: list[str] = Field([], description="對應 idea_brief 的驗收條件編號")
    max_actions: int = Field(30, ge=1, le=200)
    no_progress_limit: int = Field(4, ge=2, le=20)
    stop_boundaries: list[StopBoundary] = Field([], max_length=10)


class ReviewItem(Model):
    kind: Literal["missing_condition", "leak_risk", "strategy_limit_conflict"]
    task_id: TaskId
    message: str


class TestPlan(Versioned):
    __test__ = False
    status: DocStatus
    persona_version: Optional[int] = None
    tasks: list[TestTask] = Field([], max_length=5)
    review_items: list[ReviewItem] = []
    confirmed_at: Optional[str] = None


class PlanPut(Model):
    base_version: int = Field(ge=0)
    tasks: list[TestTask] = Field(min_length=1, max_length=5)

    @model_validator(mode="after")
    def _ids(self):
        _unique(self.tasks, "任務")
        return self


# ---------------------------------------------------------------- 一輪
RunStatus = Literal["pending", "running", "paused_budget", "stopping", "stopped", "completed", "failed"]
AttemptStatus = Literal["pending", "running", "finished", "interrupted", "not_run"]
Outcome = Literal["completed", "not_completed", "blocked_precondition", "execution_error"]


class RunCreate(Model):
    persona_version: int = Field(ge=1)
    plan_version: int = Field(ge=1)
    target_version: Optional[int] = Field(None, ge=1, description="不填＝目前版本")
    device: Device = DEVICE
    budget_usd: float = Field(5.0, gt=0, le=100)


class RunResume(Model):
    budget_usd: float = Field(gt=0, le=100, description="新的上限；必須高於已花費")


class AnalysisBody(Model):
    budget_usd: Optional[float] = Field(None, gt=0, le=100)


class PersonaProgress(Model):
    persona_id: PersonaId
    name: str
    status: AttemptStatus
    tasks_done: int = 0
    tasks_total: int = 1
    action_count: int = 0


class RunProgress(Model):
    stage: Literal["waiting", "checking_start_conditions", "executing_task", "judging_result", "stopping", "paused", "ended"]
    current_persona_id: Optional[PersonaId] = None
    last_reason: Optional[str] = Field(None, description="目前這位人設最近一步的理由；AI 自述，不是證據。沒有就不顯示")
    action_count: int = 0
    personas: list[PersonaProgress] = []


class Analysis(Model):
    status: Literal["not_started", "running", "paused_budget", "completed", "failed"]
    message: Optional[str] = Field(None, description="沒完成的原因；completed 時也可能有值，例如有幾個問題因為對不上紀錄被拿掉，畫面要顯示")
    models_used: list[str] = Field([], description="整理問題用的模型；還沒整理時是空陣列")


class Run(Model):
    id: RunId
    project_id: str
    status: RunStatus
    reason_code: Optional[str] = Field(None, description="stopped／failed／paused_budget 才有值；沿用 1→100 的原因碼")
    message: Optional[str] = None
    demo: bool = Field(False, description="true＝操作與判定是示範用的假 AI，不是真的測試結果；畫面要標明")
    analysis: Analysis
    device: Device = DEVICE
    viewport: "Viewport"
    target_version: int
    persona_version: int
    plan_version: int
    stale: bool = False
    stale_reasons: list[StaleReason] = []
    progress: RunProgress
    cost_usd: float
    budget_usd: float
    created_at: str
    started_at: Optional[str] = None
    ended_at: Optional[str] = None


# ---------------------------------------------------------------- 報告
class ModelsUsed(Model):
    """這次嘗試實際用過的模型，依第一次使用的順序；還沒呼叫時是空陣列。"""
    decide: list[str] = Field([], description="決定操作的模型，也就是由誰扮演人設；同一次嘗試不會中途換")
    judge: list[str] = Field([], description="判定結果的模型；升級後會有兩個")


class BlockedConnection(Model):
    """受測網站想連、但被我們擋掉的位置。畫面缺東西可能是因為這個，不一定是網站的問題。"""
    host: str
    port: int = Field(ge=1, le=65535)
    reason: Literal["not_allowed", "internal_address", "port_not_allowed"]
    count: int = Field(ge=1)


PersonaClaim = Literal["completed", "gave_up", "blocked"]


def doubted(outcome: Optional[str], claim: Optional[str]) -> bool:
    """成功條件都符合，但人設說自己沒有做完：不能寫成順利完成，要請人確認。"""
    return outcome == "completed" and claim in ("gave_up", "blocked")


class AttemptResult(Model):
    attempt_id: str
    persona_id: PersonaId
    persona_name: str
    task_id: TaskId
    task_name: str
    status: AttemptStatus
    outcome: Optional[Outcome] = None
    reason_code: Optional[str] = None
    message: Optional[str] = None
    persona_claim: Optional[PersonaClaim] = Field(None, description="人設自己怎麼說：completed 做完了、gave_up 放棄、blocked 缺少條件（畫面寫「人設說卡住了」，避免和 outcome 的 blocked_precondition「條件不足」混淆）；沒有回報就結束（例如達到操作上限）是 null。"
                                                  "只供對照，不決定 outcome。outcome 是 completed、這裡卻是 gave_up 或 blocked 時，needs_review 一定是 true")
    needs_review: bool = Field(False, description="這個結果需要人工確認")
    models_used: ModelsUsed
    blocked_connections: list[BlockedConnection] = Field([], description="這次嘗試中被我們擋掉的連線；沒有就是空陣列")
    blocked_connections_truncated: bool = Field(False, description="清單不完整：還有其他連線被擋下、沒有列出")
    action_count: int = 0
    evidence_ids: list[str] = []


class Viewport(Model):
    """截圖與座標的實際尺寸；前端不要寫死比例。"""
    width: Literal[1280, 390]
    height: Literal[800, 844]
    device_scale_factor: Literal[1] = 1


VIEWPORTS: dict[str, Viewport] = {"desktop": Viewport(width=1280, height=800), "mobile": Viewport(width=390, height=844)}


class Scroll(Model):
    x: int = Field(0, ge=0)
    y: int = Field(0, ge=0)


class Point(Model):
    """視窗座標，CSS px，原點在截圖左上角。"""
    x: float = Field(ge=0, lt=1280)
    y: float = Field(ge=0, lt=844)


class IssueMarker(Model):
    screen_group_id: str
    point: Point
    persona_ids: list[PersonaId] = Field(min_length=1)


class Issue(Model):
    id: str
    severity: Literal["blocker", "major", "minor"]
    title: str
    observed_fact: str
    impact: str
    possible_cause: Optional[str] = Field(None, description="AI 推測，畫面要標明")
    recommendation: str
    environment_note: Optional[str] = Field(None, description="這個問題的操作期間有圖片或其他外部連線被測試環境擋下時的提醒，由程式加；不影響嚴重度")
    affected_persona_ids: list[PersonaId]
    related_action_ids: list[str] = Field(min_length=1)
    markers: list["IssueMarker"] = Field([], description="卡點圖的位置；問題對不到畫面位置時為空陣列")
    evidence_ids: list[str] = Field(min_length=1)


class Observation(Model):
    id: str
    title: str
    description: str
    why_unverified: str
    how_to_verify: str
    evidence_ids: list[str] = []


class ActionTarget(Model):
    role: Optional[str] = None
    label: Optional[str] = Field(None, description="畫面上看得到的文字；純圖示為 null")


class ActionInput(Model):
    """這一步填了什麼；只有該種操作用得到的欄位有值。"""
    text: Optional[str] = Field(None, description="type_text 輸入的文字，或 respond_dialog 填的文字；sensitive 時一定是 null")
    sensitive: bool = Field(False, description="輸入的是敏感內容，不提供文字")
    clear_first: Optional[bool] = Field(None, description="type_text：先清空欄位")
    key: Optional[str] = Field(None, description="press_key，例如 Enter、Shift+Tab")
    direction: Optional[Literal["up", "down", "left", "right"]] = Field(None, description="scroll")
    amount_px: Optional[int] = Field(None, ge=1, le=3200, description="scroll 的距離")
    option_label: Optional[str] = Field(None, description="select_option 選了哪個選項")
    destination: Optional[Literal["back", "reload", "start_page", "previous_tab"]] = Field(None, description="navigate")
    response: Optional[Literal["accept", "dismiss"]] = Field(None, description="respond_dialog：確定或取消")


class ActionClick(Model):
    """只有真的送到瀏覽器的點擊才有。"""
    point: Point
    click_count: Literal[1, 2]
    viewport: Viewport
    scroll: Scroll = Scroll()
    screen_group_id: str


class Action(Model):
    """一步操作；action-event.schema.json 的公開子集，內部欄位（雜湊、模型回合等）不帶出。"""
    action_id: str
    attempt_id: str
    persona_id: PersonaId
    task_id: TaskId
    sequence: int = Field(ge=1)
    kind: Literal["click", "type_text", "press_key", "scroll", "hover", "select_option", "navigate", "respond_dialog"]
    target: Optional[ActionTarget] = None
    input: ActionInput
    model_reason: Optional[str] = Field(None, description="AI 自述，不是證據")
    status: Literal["succeeded", "failed", "rejected", "unknown"]
    progress_result: Literal["progress", "no_progress", "indeterminate"]
    before_evidence_id: str
    after_evidence_id: Optional[str] = None
    click: Optional[ActionClick] = None
    error: Optional[ErrorDetail] = None
    started_at: str
    ended_at: Optional[str] = None


class ChartFilter(Model):
    persona_ids: list[PersonaId]
    task_ids: list[TaskId]


class ScreenGroup(Model):
    screen_group_id: str
    page_key: str = Field(description="相對於受測版本根目錄的路徑，保留 #（例如 /#/book）。0→1 原型每一頁的 page_title 都相同，分組名稱要一起顯示它")
    page_title: Optional[str] = None
    open_layers: list[str] = []
    viewport: Viewport
    scroll: Scroll = Scroll()
    representative_evidence_id: str
    click_action_ids: list[str]
    click_count: int = Field(ge=0)
    persona_ids: list[PersonaId]
    task_ids: list[TaskId]


class ChartTotals(Model):
    click_count: int = Field(ge=0)
    persona_count: int = Field(ge=0, le=8)
    task_count: int = Field(ge=0, le=5)


class ClickChart(Model):
    """點擊圖；欄位同 chart.schema.json。回全部人設與任務，篩選由前端做。"""
    metric: Literal["agent_click_density"] = "agent_click_density"
    filter: ChartFilter
    groups: list[ScreenGroup]
    totals: ChartTotals


class Evidence(Model):
    id: str
    image_url: str
    captured_at: str
    persona_id: PersonaId
    task_id: TaskId


class Report(Model):
    run_id: RunId
    target_version: int
    device: Device = DEVICE
    viewport: Viewport
    completeness: Literal["full", "partial"]
    is_synthetic: Literal[True] = Field(True, description="AI 模擬的使用者，不是真人證據")
    stale: bool = False
    stale_reasons: list[StaleReason] = []
    preview_ai_called: bool = Field(False, description="受測的原型有用到 AI 的地方，而內測時 AI 是關的；分不出來也是 true，上傳的網站是 false")
    analysis: Analysis
    results: list[AttemptResult]
    issues: list[Issue]
    observations: list[Observation]
    chart: ClickChart
    actions: list[Action] = Field(description="操作步驟，依人設、任務、順序排列；點擊座標在 click")
    evidence: list[Evidence]
    evidence_missing: int = Field(0, ge=0, description="執行器列出、但沒有收進來的截圖張數；不在 evidence 裡，整理問題時也沒有看到")


# ---------------------------------------------------------------- SSE 事件的 data
class TestingUpdated(Model):
    __test__ = False
    document: Literal["personas", "plan"]
    version: int
    status: DocStatus
    stale: bool
    job: Job


class RunProgressEvent(Model):
    run_id: RunId
    status: RunStatus
    progress: RunProgress
    cost_usd: float
    budget_usd: float


class RunPaused(Model):
    run_id: RunId
    reason_code: Literal["budget_exceeded"]
    cost_usd: float
    budget_usd: float


class RunFinished(Model):
    run_id: RunId
    result: Literal["completed", "stopped", "failed"]
    reason_code: Optional[str] = None


EVENTS: dict[str, Any] = {"testing_updated": TestingUpdated, "run_progress": RunProgressEvent,
                          "run_paused": RunPaused, "run_finished": RunFinished}
