"""任務狀態機、任務紀錄與合法轉換。"""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field

from design_master.core.errors import IllegalTransition
from design_master.core.models import utcnow
from design_master.ports.contracts import ReviewResult


class State(str, Enum):
    CREATED = "CREATED"
    AWAITING_RESEARCH = "AWAITING_RESEARCH"
    INPUT_INVALID = "INPUT_INVALID"
    SPEC_DRAFTED = "SPEC_DRAFTED"
    GATE1_PENDING = "GATE1_PENDING"
    GATE1_REJECTED = "GATE1_REJECTED"
    GATE1_APPROVED = "GATE1_APPROVED"
    GENERATING = "GENERATING"
    GENERATION_FAILED = "GENERATION_FAILED"
    DRAFTS_READY = "DRAFTS_READY"
    GATE2_PENDING = "GATE2_PENDING"
    GATE2_REJECTED = "GATE2_REJECTED"
    AWAITING_HUMAN_SELECTION = "AWAITING_HUMAN_SELECTION"
    SELECTION_CONFIRMED = "SELECTION_CONFIRMED"
    PROTOTYPE_GENERATING = "PROTOTYPE_GENERATING"
    PROTOTYPE_REVIEW = "PROTOTYPE_REVIEW"
    PROTOTYPE_FAILED = "PROTOTYPE_FAILED"
    PROTOTYPE_REGISTERED = "PROTOTYPE_REGISTERED"
    HANDOFF_PENDING = "HANDOFF_PENDING"
    HANDED_OFF = "HANDED_OFF"
    ALL_REJECTED = "ALL_REJECTED"
    PAUSED = "PAUSED"
    CANCELLED = "CANCELLED"


S = State

#: 合法轉換白名單（PAUSED／CANCELLED 另行處理）
TRANSITIONS: dict[State, set[State]] = {
    S.CREATED: {S.AWAITING_RESEARCH, S.INPUT_INVALID, S.SPEC_DRAFTED},
    S.AWAITING_RESEARCH: {S.AWAITING_RESEARCH, S.INPUT_INVALID, S.SPEC_DRAFTED},
    S.INPUT_INVALID: {S.AWAITING_RESEARCH, S.INPUT_INVALID, S.SPEC_DRAFTED},
    S.SPEC_DRAFTED: {S.GATE1_PENDING, S.AWAITING_RESEARCH},
    S.GATE1_PENDING: {S.GATE1_APPROVED, S.GATE1_REJECTED, S.SPEC_DRAFTED},
    S.GATE1_REJECTED: {S.AWAITING_RESEARCH, S.SPEC_DRAFTED, S.INPUT_INVALID},
    S.GATE1_APPROVED: {S.GENERATING, S.SPEC_DRAFTED, S.AWAITING_RESEARCH},
    S.GENERATING: {S.DRAFTS_READY, S.GENERATION_FAILED, S.SPEC_DRAFTED},
    S.GENERATION_FAILED: {S.GENERATING, S.SPEC_DRAFTED, S.AWAITING_RESEARCH},
    S.DRAFTS_READY: {S.GATE2_PENDING, S.SPEC_DRAFTED},
    S.GATE2_PENDING: {S.AWAITING_HUMAN_SELECTION, S.GATE2_REJECTED, S.SPEC_DRAFTED},
    S.GATE2_REJECTED: {S.GENERATING, S.AWAITING_RESEARCH, S.SPEC_DRAFTED},
    S.AWAITING_HUMAN_SELECTION: {
        S.SELECTION_CONFIRMED,
        S.GENERATING,
        S.AWAITING_RESEARCH,
        S.ALL_REJECTED,
        S.SPEC_DRAFTED,
    },
    # 選定後產互動原型（docs PROT Run 2）；可回到選擇換提案（docs §2.4 (d)）
    S.SELECTION_CONFIRMED: {S.PROTOTYPE_GENERATING, S.AWAITING_HUMAN_SELECTION, S.SPEC_DRAFTED},
    S.PROTOTYPE_GENERATING: {S.PROTOTYPE_REVIEW, S.PROTOTYPE_FAILED, S.SPEC_DRAFTED},
    S.PROTOTYPE_REVIEW: {S.PROTOTYPE_GENERATING, S.PROTOTYPE_REVIEW, S.PROTOTYPE_REGISTERED,
                         S.AWAITING_HUMAN_SELECTION, S.SPEC_DRAFTED},
    S.PROTOTYPE_FAILED: {S.PROTOTYPE_GENERATING, S.PROTOTYPE_REVIEW, S.AWAITING_HUMAN_SELECTION, S.SPEC_DRAFTED},
    S.PROTOTYPE_REGISTERED: {S.HANDOFF_PENDING, S.PROTOTYPE_GENERATING, S.AWAITING_HUMAN_SELECTION, S.SPEC_DRAFTED},
    S.HANDOFF_PENDING: {S.HANDED_OFF, S.HANDOFF_PENDING, S.SPEC_DRAFTED},
    S.HANDED_OFF: {S.SPEC_DRAFTED},
    S.ALL_REJECTED: {S.GENERATING, S.AWAITING_RESEARCH, S.SPEC_DRAFTED},
    S.PAUSED: set(),  # 由 resume 回到暫停前狀態
    S.CANCELLED: set(),
}


class Transition(BaseModel):
    at: str = Field(default_factory=utcnow)
    from_state: State
    to_state: State
    reason: str
    research_version: str = ""
    spec_version: int | None = None
    set_version: int | None = None


class GateRecord(BaseModel):
    request_id: str
    gate: Literal[1, 2]
    submitted_at: str = Field(default_factory=utcnow)
    research_version: str
    spec_version: int
    spec_fingerprint: str
    set_version: int | None = None
    set_fingerprint: str | None = None
    result: ReviewResult | None = None
    effective_decision: Literal["pending", "approve", "reject"] = "pending"
    override_reason: str = ""


class SupplementRecord(BaseModel):
    request_id: str
    origin: str
    reason: str
    items: list[str]
    ack_status: str
    created_at: str = Field(default_factory=utcnow)
    research_version_at_request: str = ""
    fulfilled_by_version: str = ""


class SelectionRecord(BaseModel):
    selection_id: str
    proposal_id: str
    set_version: int
    set_fingerprint: str
    proposal_fingerprint: str
    decided_by: str
    note: str = ""
    is_test: bool = False
    confirmed_at: str = Field(default_factory=utcnow)
    #: 使用者換提案（back-to-selection）後撤回；撤回的選擇不再有效
    withdrawn: bool = False


class HandoffRecord(BaseModel):
    handoff_id: str
    selection_id: str
    status: str
    location: str = ""
    receipt_id: str = ""
    created_at: str = Field(default_factory=utcnow)
    updated_at: str = Field(default_factory=utcnow)


class PublishRecord(BaseModel):
    set_version: int
    stage: str
    status: str
    location: str
    files: list[str]
    at: str = Field(default_factory=utcnow)


RunStatus = Literal["RUNNING", "AWAITING_HUMAN", "DONE", "PARTIAL", "ERROR"]


class RunRecord(BaseModel):
    """一次模型工作（docs CORE Run）。設計大師的任務狀態機不變，Run 記錄每次生成的路由、發起者與結果。"""

    run_id: str
    task_type: Literal["prototype_proposals", "generate_prototype", "extract_research"]
    status: RunStatus = "RUNNING"
    created_by: str  # 人名（人發起）或 module:design（系統接續）
    input_refs: list[str] = Field(default_factory=list)
    route: str = "local_gpu"
    route_reason: str = ""
    route_override: str = ""
    retry_of: str = ""
    idempotency_key: str = ""
    instructions: list[str] = Field(default_factory=list)
    based_on_version: int | None = None
    error_code: str = ""
    error: str = ""
    completed: list[str] = Field(default_factory=list)  # PARTIAL 時已完成的方案
    started_at: str = Field(default_factory=utcnow)
    finished_at: str = ""


class TaskRecord(BaseModel):
    task_id: str
    project_id: str = ""
    state: State = S.CREATED
    state_before_pause: State | None = None
    pause_reason: str = ""
    created_at: str = Field(default_factory=utcnow)
    updated_at: str = Field(default_factory=utcnow)
    research_versions: list[str] = Field(default_factory=list)
    current_research_version: str = ""
    current_spec_version: int | None = None
    current_set_version: int | None = None
    gate1: list[GateRecord] = Field(default_factory=list)
    gate2: list[GateRecord] = Field(default_factory=list)
    supplements: list[SupplementRecord] = Field(default_factory=list)
    selections: list[SelectionRecord] = Field(default_factory=list)
    handoffs: list[HandoffRecord] = Field(default_factory=list)
    publications: list[PublishRecord] = Field(default_factory=list)
    pending_revisions: list[str] = Field(default_factory=list)
    history: list[Transition] = Field(default_factory=list)
    last_error: str = ""
    is_test: bool = False
    # retry-generation --fresh-strategies 的次數；> 0 時生成改用新的快取前綴，重新制定三個方向
    strategy_round: int = 0
    runs: list[RunRecord] = Field(default_factory=list)
    #: retry-generation --onprem 後為 onprem：之後的模型工作只走地端（docs retry-onprem）
    route_override: str = ""
    current_prototype_id: str = ""
    current_prototype_version: int | None = None

    def latest_run(self, task_type: str | None = None) -> RunRecord | None:
        for r in reversed(self.runs):
            if task_type is None or r.task_type == task_type:
                return r
        return None

    # ---- 狀態轉換 ----

    def transition(self, to: State, reason: str) -> None:
        if self.state == S.CANCELLED:
            raise IllegalTransition("任務已取消，不可再轉換")
        if to in (S.PAUSED, S.CANCELLED):
            pass
        elif to not in TRANSITIONS.get(self.state, set()):
            raise IllegalTransition(f"非法轉換：{self.state.value} → {to.value}（{reason}）")
        self.history.append(
            Transition(
                from_state=self.state,
                to_state=to,
                reason=reason,
                research_version=self.current_research_version,
                spec_version=self.current_spec_version,
                set_version=self.current_set_version,
            )
        )
        if to == S.PAUSED:
            self.state_before_pause = self.state
            self.pause_reason = reason
        self.state = to
        self.updated_at = utcnow()

    def resume(self, reason: str = "恢復") -> None:
        if self.state != S.PAUSED or self.state_before_pause is None:
            raise IllegalTransition("只有 PAUSED 狀態可以恢復")
        target = self.state_before_pause
        self.history.append(
            Transition(from_state=self.state, to_state=target, reason=reason,
                       research_version=self.current_research_version,
                       spec_version=self.current_spec_version,
                       set_version=self.current_set_version)
        )
        self.state = target
        self.state_before_pause = None
        self.pause_reason = ""
        self.updated_at = utcnow()

    # ---- 審核有效性（依版本綁定計算，而非記憶的旗標）----

    def latest_gate(self, gate: int) -> GateRecord | None:
        records = self.gate1 if gate == 1 else self.gate2
        return records[-1] if records else None

    def gate1_valid(self, spec_fingerprint: str) -> bool:
        for rec in reversed(self.gate1):
            if (
                rec.effective_decision == "approve"
                and rec.research_version == self.current_research_version
                and rec.spec_version == self.current_spec_version
                and rec.spec_fingerprint == spec_fingerprint
            ):
                return True
        return False

    def gate2_valid(self, set_version: int | None, set_fingerprint: str | None) -> bool:
        if set_version is None:
            return False
        for rec in reversed(self.gate2):
            if (
                rec.effective_decision == "approve"
                and rec.set_version == set_version
                and rec.set_fingerprint == set_fingerprint
                and rec.spec_version == self.current_spec_version
                and rec.research_version == self.current_research_version
            ):
                return True
        return False

    def valid_selection(self, set_version: int | None, set_fingerprint: str | None) -> SelectionRecord | None:
        for sel in reversed(self.selections):
            if sel.set_version == set_version and sel.set_fingerprint == set_fingerprint and not sel.withdrawn:
                return sel
        return None


#: 任務狀態 → docs CORE Run 狀態詞（只供顯示；PARTIAL 由 Run 紀錄決定）
_RUN_VIEW = {
    S.GENERATING: "RUNNING",
    S.PROTOTYPE_GENERATING: "RUNNING",
    S.GATE1_PENDING: "AWAITING_HUMAN",
    S.GATE2_PENDING: "AWAITING_HUMAN",
    S.AWAITING_HUMAN_SELECTION: "AWAITING_HUMAN",
    S.PROTOTYPE_REVIEW: "AWAITING_HUMAN",
    S.PROTOTYPE_REGISTERED: "AWAITING_HUMAN",
    S.GENERATION_FAILED: "ERROR",
    S.PROTOTYPE_FAILED: "ERROR",
    S.DRAFTS_READY: "DONE",
}


def run_view(task: TaskRecord) -> str:
    run = task.latest_run()
    if task.state == S.GENERATION_FAILED and run is not None and run.status == "PARTIAL":
        return "PARTIAL"
    return _RUN_VIEW.get(task.state, "—")
