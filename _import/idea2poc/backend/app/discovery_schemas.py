"""0→1 既有端點的回應格式，只給 OpenAPI 與前端型別用。

一律掛在 responses=，不用 response_model：後者會過濾、補預設值，改變既有回傳內容。
這裡描述現況；tests/test_discovery_schemas.py 拿真的回應來比對，多一個或少一個鍵都會失敗。
必有的鍵不給預設值；有預設值＝可能沒有這個鍵。交接物本身沿用 shared/schemas/models.py。
"""
from __future__ import annotations

from typing import Any, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field

from shared.schemas.models import (AcceptanceReport, CheckpointKind, CheckpointOption, ChatQuestion, DesignSpec, EvidenceFile, EvidenceReport, GapQuestionnaire,
                                   IdeaBrief, LookupData, PersonaDebate, POCBuild, ResearchReport, Stage, TrialNotes)


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


def documents(model: Any, status: int = 200) -> dict[int | str, dict[str, Any]]:
    """只寫進 OpenAPI，不碰實際回應。"""
    return {status: {"model": model}}


Source = Literal["user", "research", "ai_guess", "ai_simulated", "human_verified"]
ArtifactType = Literal["idea_brief", "research_report", "design_spec", "poc_build", "acceptance_report", "persona_debate", "gap_questionnaire",
                       "evidence_report", "lookup_data"]
Artifact = Union[IdeaBrief, ResearchReport, DesignSpec, POCBuild, AcceptanceReport, PersonaDebate, GapQuestionnaire, EvidenceReport, LookupData]


# ---------------------------------------------------------------- 對話
class ImageRef(Body):
    name: str
    mime: str
    bytes: int
    url: Optional[str] = Field(None, description="匯入的專案沒帶附件時沒有這個鍵")
    omitted: bool = False


class FileRef(Body):
    name: str
    bytes: int
    chars: int
    id: Optional[str] = None
    url: Optional[str] = None
    truncated: bool = False
    omitted: bool = False


class UrlRef(Body):
    url: str
    ok: bool = Field(description="false＝讀不到，原因在 reason")
    title: Optional[str]
    chars: int
    truncated: bool
    reason: Optional[str]
    id: Optional[str] = None
    attach_url: Optional[str] = None
    omitted: bool = False


class DraftRow(Body):
    field: str
    label: str
    value: Optional[str] = Field(description="null＝還沒說")
    source: Optional[Literal["user", "ai_guess"]]
    editable: bool
    ai_items: list[str] = Field([], description="這一列裡 AI 自己補的項目")


class BriefDraft(Body):
    rows: list[DraftRow]
    missing: int
    quality_warnings: list[str]


class MessageMeta(Body):
    """每個鍵都只在用得到時才有。"""
    questions: list[ChatQuestion] = Field([], description="PM 的提問")
    draft: Optional[BriefDraft] = None
    images: list[ImageRef] = []
    files: list[FileRef] = []
    urls: list[UrlRef] = []
    skipped: list[str] = Field([], description="略過的題目編號")
    answers_multi: dict[str, list[str]] = Field({}, description="複選題的答案，鍵是題目編號")
    checkpoint_id: Optional[str] = Field(None, description="這則訊息是在哪個把關點寫的")
    reopen: bool = Field(False, description="true＝撤回決定時寫的原因")


class ChatMessage(Body):
    id: int
    project_id: str
    role: Literal["user", "assistant"]
    agent: str = Field(description="使用者的訊息是空字串")
    content: str
    meta: Optional[MessageMeta]
    created_at: str


# ---------------------------------------------------------------- 把關點
class StyleShot(Body):
    route: str
    name: str
    image_url: str


class StylePreview(Body):
    preview_url: Optional[str]
    screens: list[StyleShot]
    metrics: dict[str, Any]
    error: Optional[str]


class NoProgressItem(Body):
    id: str
    description: str
    owner: Optional[Literal["uiux", "dev"]]


class NoProgress(Body):
    rounds: int
    criteria: list[NoProgressItem]


class PainQuote(Body):
    quote: str
    url: Optional[str]
    source_type: str


class PainCard(Body):
    id: str
    summary: str
    evidence_count: int
    by_source: dict[str, int] = Field(description="鍵：爬蟲、搜尋、AI推測")
    quotes: list[PainQuote]
    frequency_estimate: Optional[int]
    frequency_label: str
    unsupported: bool = Field(description="true＝沒有找到佐證")
    rationale: Optional[str]


class RegenFailure(Body):
    kind: str = Field(description="模型或流程的失敗分類；bug＝程式錯誤")
    note: str


class CheckpointContext(Body):
    """把關點的補充資料。依 kind 只會有其中幾個鍵：

    - confirm_brief：artifact、version、revision、draft
    - select_pain：artifact、pain_points、default_selected、note
    - debate_decide：artifact、disclaimer、source、personas、questions（辯論題目）、hypotheses、persona_names
    - expert_decide：artifact、questionnaire_url、interview_url、matrix、opportunities、gaps、questions（訪談題目）、delivery、competitor_meta
    - evidence：artifact、empty、counts、evidence_url、interview_page_url、max_bytes、allowed_types、empty_text
    - select_mvp：artifact、concept_url
    - select_style：artifact、version、style_previews（有開實際截圖時）
    - trial：preview_url、poc_version、acceptance_verdict、acceptance_round、escalated、no_progress、trial_notes

    可重新產生的四種（select_pain、debate_decide、select_mvp、select_style）另有 attempt（第幾次；沒有就不能重新產生）、
    regen_note、result、concept（只有 select_mvp：當下的概念書）、regen_failure。

    questions 在兩種把關點的格式不同，完整格式見 PersonaDebate、GapQuestionnaire。
    """
    attempt: Optional[int] = None
    regen_note: Optional[str] = None
    result: Optional[dict[str, int]] = None
    concept: Optional[dict[str, Any]] = None
    regen_failure: Optional[RegenFailure] = None
    artifact: Optional[ArtifactType] = None
    version: Optional[int] = None
    revision: Optional[Any] = None
    draft: Optional[BriefDraft] = None
    pain_points: list[PainCard] = []
    default_selected: list[str] = []
    note: Optional[str] = None
    disclaimer: Optional[str] = None
    source: Optional[Source] = None
    personas: list[dict[str, Any]] = Field([], description="同 PersonaDebate.personas")
    questions: list[dict[str, Any]] = Field([], description="同 PersonaDebate.questions 或 GapQuestionnaire.questions")
    hypotheses: list[dict[str, Any]] = Field([], description="同 PersonaDebate.hypotheses")
    persona_names: dict[str, str] = {}
    questionnaire_url: Optional[str] = None
    interview_url: Optional[str] = None
    matrix: Optional[dict[str, Any]] = Field(None, description="同 GapQuestionnaire.matrix")
    opportunities: list[dict[str, Any]] = Field([], description="同 GapQuestionnaire.opportunities")
    gaps: list[dict[str, Any]] = Field([], description="同 GapQuestionnaire.gaps")
    delivery: Optional[dict[str, Any]] = Field(None, description="同 GapQuestionnaire.delivery")
    competitor_meta: list[dict[str, Any]] = Field([], description="同 GapQuestionnaire.competitor_meta")
    empty: Optional[bool] = None
    counts: Optional["EvidenceCounts"] = None
    evidence_url: Optional[str] = None
    interview_page_url: Optional[str] = None
    max_bytes: Optional[int] = None
    allowed_types: list[str] = []
    empty_text: Optional[str] = None
    concept_url: Optional[str] = None
    style_previews: dict[str, StylePreview] = Field({}, description="鍵是選項編號")
    preview_url: Optional[str] = None
    poc_version: Optional[int] = None
    acceptance_verdict: Optional[Literal["pass", "fail", "unknown"]] = None
    acceptance_round: Optional[int] = None
    escalated: Optional[bool] = None
    no_progress: Optional[NoProgress] = None
    trial_notes: Optional[TrialNotes] = None


class UserDecision(Body):
    option_ids: list[str]
    text: str


class CheckpointRow(Body):
    id: str
    project_id: str
    stage: Stage
    kind: CheckpointKind
    seq: int = Field(description="同一種把關點第幾次")
    question: str
    options: list[CheckpointOption]
    multi_select: bool
    allow_text: bool
    status: Literal["pending", "decided"]
    context: CheckpointContext
    user_decision: Optional[UserDecision]
    created_at: str
    decided_at: Optional[str]
    superseded: bool = Field(description="true＝決定已被撤回改寫")
    reopened_from: Optional[str] = Field(description="由哪個把關點撤回後重開")
    lg_checkpoint_id: Optional[str] = Field(description="內部用，前端不要使用")


# ---------------------------------------------------------------- 專案快照
class StageState(Body):
    key: Stage
    label: str
    status: Literal["pending", "running", "waiting", "done", "failed"]


class WaitingFor(Body):
    type: Literal["message", "checkpoint"]
    checkpoint_id: Optional[str] = None


class PendingAction(Body):
    type: Literal["answer", "decide"]
    kind: str = Field(description="把關點的 kind；等回答時是 clarify")
    label: str
    short: str
    question: str
    checkpoint_id: Optional[str]
    index: Optional[int]
    total: Optional[int]


class Failure(Body):
    step: Optional[str]
    stage: Optional[str]
    stage_label: str
    agent: Optional[str]
    task: Optional[str]
    kind: str = Field(description="rate_limit、unavailable、timeout、validation、quota、billing、budget、exception、interrupted")
    message: str = Field(description="給使用者看的說明")
    detail: str
    traceback: Optional[str] = Field(description="除錯用，不要直接顯示")
    retryable: bool
    failed_at: Optional[str]


class Paused(Body):
    reason: Literal["budget_exceeded"]
    limit_usd: float
    spent_usd: float


class Regenerating(Body):
    kind: str = Field(description="把關點種類")
    note: str
    started_at: str


class ProjectSnapshot(Body):
    id: str
    title: str
    short_title: str = Field(description="需求書的標題；還沒有就是 title")
    idea: str
    mode: Literal["0to1", "1to100"]
    status: Literal["created", "running", "waiting", "delivered", "failed"]
    status_label: str
    phase: Literal["discovery", "testing", "iteration", "closed"]
    stage: Optional[Stage] = Field(description="上傳專案是 null")
    stages: list[StageState] = Field(description="上傳專案是空陣列")
    round: int = Field(description="已完成的驗收輪數")
    waiting_for: Optional[WaitingFor]
    pending_action: Optional[PendingAction]
    pending_checkpoint: Optional[CheckpointRow]
    stale_artifacts: list[str]
    error: Optional[str]
    failure: Optional[Failure]
    paused: Optional[Paused] = Field(description="花費到上限而暫停。這時 status 仍是 failed，請先看這個欄位")
    created_at: str
    updated_at: str
    regenerating: Optional[Regenerating] = Field(None, description="正在重新產生哪一步")


class LatestArtifacts(Body):
    """還沒產生的交接物沒有鍵。"""
    idea_brief: Optional[IdeaBrief] = None
    research_report: Optional[ResearchReport] = None
    design_spec: Optional[DesignSpec] = None
    poc_build: Optional[POCBuild] = None
    acceptance_report: Optional[AcceptanceReport] = None
    persona_debate: Optional[PersonaDebate] = None
    gap_questionnaire: Optional[GapQuestionnaire] = None
    evidence_report: Optional[EvidenceReport] = None
    lookup_data: Optional[LookupData] = None


class FullProject(ProjectSnapshot):
    messages: list[ChatMessage]
    checkpoints: list[CheckpointRow]
    artifacts: LatestArtifacts


class ArtifactRow(Body):
    type: str
    version: int
    created_by: str
    created_at: str
    stale: bool


# ---------------------------------------------------------------- 撤回、任務、花費
class BudgetStatus(Body):
    limit_usd: float
    spent_usd: float
    remaining_usd: float
    exceeded: bool


class RerunStage(Body):
    stage: Stage
    label: str
    tasks: int = Field(description="要重跑幾個任務")
    past_cost_usd: float


class TrialScenario(Body):
    choice: Literal["fix", "new_feature"]
    label: str
    tasks: list[str]
    human_gates: int
    estimated_cost_usd: float
    estimated_seconds: float
    never_run: list[str]
    note: str


class ReopenPreview(Body):
    checkpoint_id: str
    kind: CheckpointKind
    stage: Stage
    rerun_stages: list[RerunStage]
    estimated_cost_usd: float
    will_mark_stale: list[str]
    budget: BudgetStatus
    blocked_reason: Optional[str] = Field(description="有值＝現在不能撤回")
    scenarios: Optional[list[TrialScenario]] = Field(description="只有試用把關點才有")
    note: str


class TaskRow(Body):
    id: int
    project_id: str
    agent: str
    task: str
    stage: str
    round: Optional[int]
    status: str
    error: Optional[str]
    error_kind: Optional[str]
    started_at: str
    finished_at: Optional[str]


class UsageCall(Body):
    id: int
    project_id: str
    task_id: Optional[int]
    agent: str
    model: str
    tier: str
    prompt_tokens: int
    completion_tokens: int
    cost_usd: float
    latency_ms: int
    ok: int = Field(description="1＝成功，0＝失敗")
    error: str
    created_at: str
    fallback_from: str
    cost_unknown: int = Field(description="這次呼叫有幾次請求沒收到回覆、費用不明；cost_usd 已用最壞金額暫計")
    run_id: Optional[str] = Field(description="內測那一輪；null＝算在專案上限")
    attempt_id: Optional[str]
    step: str = Field(description="1→100 的步驟名稱；0→1 是空的")


class UsageTotal(Body):
    prompt_tokens: int
    completion_tokens: int
    cost_usd: float


class Usage(Body):
    calls: list[UsageCall]
    total: UsageTotal
    budget: BudgetStatus


# ---------------------------------------------------------------- 概念書
class ConceptBasis(Body):
    brief_version: Optional[int]
    research_version: Optional[int]
    mvp_selected: Optional[list[str]]
    persona_debate_version: Optional[int]
    evidence_version: Optional[int]


class ConceptFact(Body):
    key: Literal["who", "when", "where", "what", "why", "how"]
    text: Optional[str] = Field(description="null＝需求書沒有這一格")
    source: Optional[Source]


class ConceptTestimony(Body):
    id: str
    quote: str
    respondent_label: str
    stance: Optional[Literal["support", "refute", "reserved"]] = Field(None, description="對這條假設的立場；null＝沒標明")


class ConceptItem(Body):
    label: str
    text: str
    source: Optional[Source]
    kind: Optional[Literal["statement", "highlight", "do", "dont", "ac"]] = None
    group: Optional[str] = None
    evidence_count: Optional[int] = Field(None, description="human_verified：支持這條假設的受訪者人數")
    testimonies: Optional[list[ConceptTestimony]] = Field(None, description="只有假設才有：使用者核可並採納、說到這條假設的證言，支持與反駁都列")


class ConceptSection(Body):
    id: str
    title: str
    status: Literal["ready", "partial", "unverified", "not_generated"]
    items: list[ConceptItem]


class ConceptUnverified(Body):
    text: str
    reason: Literal["ai_guess", "no_human_evidence", "open_question", "simulated"]


class ConceptStats(Body):
    items: int
    user: int
    research: int
    ai_guess: int
    ai_simulated: int
    human_verified: int = Field(description="有受訪者支持的假設數；不算在 items 裡")
    unknown_source: int
    hypotheses: int = Field(0, description="要驗證的假設數；不算在 items 裡")


class Concept(Body):
    version: int
    project_id: str
    built_from: ConceptBasis
    quality_warnings: list[str]
    five_w1h: list[ConceptFact]
    sections: list[ConceptSection]
    unverified: list[ConceptUnverified]
    stats: ConceptStats


# ---------------------------------------------------------------- 真人資料與訪談
class EvidenceCounts(Body):
    files: int
    respondents: int
    verified: int
    pending: int


class InterviewHypothesis(Body):
    text: str
    needs: Literal["interview", "questionnaire"]


class InterviewQuestion(Body):
    id: str
    text: str
    helps_with: str


class InterviewDone(Body):
    file_id: str
    respondent_label: str
    at: str
    answered: int
    total: int


class InterviewPage(Body):
    title: str
    hypotheses: list[InterviewHypothesis]
    questions: list[InterviewQuestion]
    consent_suggestions: list[str]
    sessions: list[InterviewDone]
    evidence_url: str
    counts: EvidenceCounts


class RawLine(Body):
    n: int
    text: str


class RawText(Body):
    """沒帶 line：整份原文。"""
    file_id: str
    text: str


class RawLines(Body):
    """有帶 line：那一行與前後 2 行。"""
    file_id: str
    line: int
    from_: int = Field(alias="from")
    lines: list[RawLine]


class ExtractStarted(Body):
    status: Literal["running"]


# ---------------------------------------------------------------- 原型上可以點哪裡
class PocControl(Body):
    route: Optional[str]
    label: Optional[str]
    to_route: Optional[str]
    outcome: Optional[str] = Field(description="works、no_effect、error、dead_link、nav_only_action、skipped")
    kind: Optional[str]
    testid: Optional[str]
    detail: Optional[str]


class PocControls(Body):
    available: bool = Field(description="false＝這一版沒有巡檢資料")
    version: Optional[int]
    controls: list[PocControl]
    summary: Optional[dict[str, Any]]


CheckpointContext.model_rebuild()
RESPONSES: dict[tuple[str, str], tuple[int, Any]] = {      # (方法, 路徑) → (狀態碼, 格式)；main.py 掛載與測試共用
    ("get", "/api/projects"): (200, list[ProjectSnapshot]),
    ("post", "/api/projects"): (201, ProjectSnapshot),
    ("get", "/api/projects/{pid}"): (200, ProjectSnapshot),
    ("get", "/api/projects/{pid}/full"): (200, FullProject),
    ("get", "/api/projects/{pid}/messages"): (200, list[ChatMessage]),
    ("post", "/api/projects/{pid}/messages"): (202, ProjectSnapshot),
    ("get", "/api/projects/{pid}/checkpoints"): (200, list[CheckpointRow]),
    ("post", "/api/projects/{pid}/checkpoints/{cid}/decision"): (202, ProjectSnapshot),
    ("get", "/api/projects/{pid}/checkpoints/{cid}/reopen-preview"): (200, ReopenPreview),
    ("post", "/api/projects/{pid}/checkpoints/{cid}/reopen"): (202, ProjectSnapshot),
    ("post", "/api/projects/{pid}/retry"): (202, ProjectSnapshot),
    ("get", "/api/projects/{pid}/artifacts"): (200, list[ArtifactRow]),
    ("get", "/api/projects/{pid}/artifacts/{type_}"): (200, Artifact),
    ("get", "/api/projects/{pid}/tasks"): (200, list[TaskRow]),
    ("get", "/api/projects/{pid}/usage"): (200, Usage),
    ("get", "/api/projects/{pid}/concept"): (200, Concept),
    ("get", "/api/projects/{pid}/interview"): (200, InterviewPage),
    ("post", "/api/projects/{pid}/interview/sessions"): (200, EvidenceFile),
    ("get", "/api/projects/{pid}/real-evidence"): (200, EvidenceReport),
    ("post", "/api/projects/{pid}/real-evidence/files"): (200, EvidenceFile),
    ("delete", "/api/projects/{pid}/real-evidence/files/{fid}"): (200, EvidenceReport),
    ("get", "/api/projects/{pid}/real-evidence/files/{fid}/raw"): (200, Union[RawText, RawLines]),
    ("post", "/api/projects/{pid}/real-evidence/extract"): (202, ExtractStarted),
    ("post", "/api/projects/{pid}/real-evidence/testimonies/{tid}/review"): (200, EvidenceReport),
    ("get", "/api/projects/{pid}/poc/controls"): (200, PocControls),
}


def responses(method: str, path: str) -> dict[int | str, dict[str, Any]]:
    status, model = RESPONSES[method, path]
    return documents(model, status)
