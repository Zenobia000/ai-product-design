"""執行與營運紀錄（ADR-004 附錄 A.7）：非版本化。"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .envelope import Ref, Sensitivity


class TaskType(StrEnum):
    precheck = "precheck"
    onprem_analysis = "onprem_analysis"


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
    """run 狀態會變（只能走 core/runs.py 的轉移表）。

    附錄 A.7 標題寫「非版本化，只新增」，但 run 狀態必然更新；以此為準的不一致已回報。
    result_refs 為 CORE 草案 §3.2 的欄位，附錄 A 尚未列入。
    """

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
    result_refs: list[Ref] = Field(default_factory=list)
    created_by: str
    created_at: datetime

    @model_validator(mode="after")
    def _error_needs_reason(self) -> Run:
        if self.status == RunStatus.ERROR and not self.error_reason:
            raise ValueError("ERROR 時 error_reason 不可為空")
        if self.status == RunStatus.PARTIAL and not self.partial_reasons:
            raise ValueError("PARTIAL 時 partial_reasons 不可為空")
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
