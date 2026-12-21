"""執行與營運紀錄（ADR-004 附錄 A.7）：非版本化。"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .envelope import Ref, Sensitivity


class TaskType(StrEnum):
    precheck = "precheck"
    onprem_analysis = "onprem_analysis"
    generate_deliverables = "generate_deliverables"


class RunStatus(StrEnum):
    RUNNING = "RUNNING"
    AWAITING_HUMAN = "AWAITING_HUMAN"
    DONE = "DONE"
    PARTIAL = "PARTIAL"
    ERROR = "ERROR"
    BLOCKED_BUDGET = "BLOCKED_BUDGET"


class Fallback(StrEnum):
    """失敗後使用者的選擇（附錄 A.7）。"""

    retry = "retry"
    manual = "manual"
    none = "none"


class Run(BaseModel):
    """可更新的流程狀態，不是研究物件（ADR-004 附錄 A.7）：只能走 core/runs.py 的轉移表。"""

    model_config = ConfigDict(frozen=True, extra="forbid")

    run_id: str
    project_id: str
    task_type: TaskType
    input_refs: list[Ref]
    idempotency_key: str
    status: RunStatus = RunStatus.RUNNING
    progress: str = Field(min_length=1)
    error_reason: str | None = None
    fallback: Fallback = Fallback.none
    partial_reasons: list[str] = Field(default_factory=list)
    awaiting_role: str | None = None  # demo 不分角色，可空（待確認）
    awaiting_target_ref: Ref | None = None
    # 人工把關恢復時由哪一筆決策放行（附錄 A.7 尚未列，待架構師確認；CORE-2 新增）
    resume_decision_ref: Ref | None = None
    result_refs: list[Ref] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime  # 最後更新時間（ADR-004 附錄 A.7：Run 是可更新的流程狀態）

    @model_validator(mode="after")
    def _error_needs_reason(self) -> Run:
        if self.status == RunStatus.ERROR and not self.error_reason:
            raise ValueError("ERROR 時 error_reason 不可為空")
        if self.status == RunStatus.PARTIAL and not self.partial_reasons:
            raise ValueError("PARTIAL 時 partial_reasons 不可為空")
        if self.status in (RunStatus.DONE, RunStatus.PARTIAL) and not self.result_refs:
            raise ValueError("DONE／PARTIAL 時 result_refs 至少一筆")
        if self.status == RunStatus.AWAITING_HUMAN and self.awaiting_target_ref is None:
            raise ValueError("AWAITING_HUMAN 時 awaiting_target_ref 不可為空")
        return self


class Route(StrEnum):
    onprem = "onprem"
    external = "external"


class CallOutcome(StrEnum):
    ok = "ok"
    error = "error"
    blocked_budget = "blocked_budget"


class ModelCallRecord(BaseModel):
    """模型呼叫與用量。內容（prompt／回應）不得寫入此紀錄。"""

    model_config = ConfigDict(frozen=True, extra="forbid")

    call_id: str
    run_id: str
    project_id: str
    called_at: datetime
    sensitivity: Sensitivity
    route: Route
    tokens: int = Field(ge=0)
    latency_ms: int = Field(ge=0)
    cost: float = Field(ge=0)
    outcome: CallOutcome


class RetractionRecord(BaseModel):
    """撤回操作紀錄（A.7）：非版本化，只新增。保存期限與撤回政策 demo 不做（B5），行為本身要做。"""

    model_config = ConfigDict(frozen=True, extra="forbid")

    project_id: str
    evidence_ref: Ref  # 被撤回的證據版本（使用者撤回時看到的那一版）
    affected_refs: list[Ref] = Field(default_factory=list)  # 因此被標「待複核」的結論（新版本）
    actor_id: str
    at: datetime
    reason: str | None = None


class AuditRecord(BaseModel):
    """被拒絕（或格式錯誤）的請求紀錄：非版本化，只新增。

    只存「誰、何時、對哪個操作、為什麼被拒（錯誤碼與欄位名）」，**不存請求內容與錯誤訊息**，
    所以不會把受限制的內容帶進紀錄（NFR-CORE-03）。成功的操作另有各自的紀錄
    （決策、匯出、撤回），`list_audit_records` 把它們合併成一份時間序。
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    project_id: str
    at: datetime
    actor_id: str
    operation: str  # 例：「POST /api/v1/projects/{project_id}/objects」
    code: str  # 錯誤碼，例 not_found、validation_failed、stale_version
    params: list[str] = Field(default_factory=list)  # 出錯的欄位名（不含值）


class AuditKind(StrEnum):
    rejected_request = "rejected_request"
    decision = "decision"
    export = "export"
    retraction = "retraction"


class AuditEntry(BaseModel):
    """`list_audit_records` 的一列：操作者、時間、對象與版本、結果（NFR-CORE-05）。"""

    model_config = ConfigDict(frozen=True, extra="forbid")

    at: datetime
    actor_id: str
    kind: AuditKind
    outcome: str  # 例：rejected、approved、success、denied、retracted
    target_ref: Ref | None = None
    code: str | None = None  # 被拒時的錯誤碼
    detail: list[str] = Field(default_factory=list)  # 欄位名或受影響的引用 key（不含內容）
