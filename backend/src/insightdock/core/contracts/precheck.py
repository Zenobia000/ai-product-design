"""AI 預檢報告（PREC-1）：一次預檢的操作紀錄、候選問題引用、逐項檢查結果與完成情形。

為什麼需要它：Run 的 DONE 至少要一筆 `result_refs`（ADR-004 A.7），但預檢可能「未發現」任何候選問題；
而且 AI 候選的「證據未通過檢查」是檢查器的衍生結果，**不寫回 Issue**（PREC 規格 §4.3，附錄 A 的 Issue 不含此欄），
需要有地方留下檢查紀錄。報告把這些收在一起，每次預檢一份，寫入即固定。

`status`、`incomplete_steps`、`checks` 是程式依操作紀錄與斷言算出來的，不採模型自報（PREC 規格 R1、R2）。
"""

from __future__ import annotations

from enum import StrEnum
from typing import ClassVar

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .envelope import Envelope, Ref


class StepResult(StrEnum):
    ok = "ok"
    blocked_out_of_scope = "blocked_out_of_scope"  # 被擋（範圍外），不是原型壞掉
    timeout = "timeout"
    error = "error"


class TraceStep(BaseModel):
    """操作紀錄的一步。AI 候選問題的 `trace_step_ids` 指向這裡的 `step_id`。"""

    model_config = ConfigDict(frozen=True, extra="forbid")

    step_id: str = Field(min_length=1)
    location: str = Field(min_length=1)
    action: str = Field(min_length=1)
    result: StepResult
    note: str | None = None


class IncompleteStep(BaseModel):
    """未完成的步驟與原因（被擋與真的壞分開，ADR-007）。"""

    model_config = ConfigDict(frozen=True, extra="forbid")

    step_id: str = Field(min_length=1)
    reason: StepResult


class CandidateCheck(BaseModel):
    """一筆候選問題的檢查結果：失敗清單為空＝通過。失敗的候選降級顯示、預設不勾選，但不刪除。"""

    model_config = ConfigDict(frozen=True, extra="forbid")

    issue_ref: Ref
    failures: list[str] = Field(default_factory=list)

    @property
    def passed(self) -> bool:
        return not self.failures


class PrecheckStatus(StrEnum):
    DONE = "DONE"
    PARTIAL = "PARTIAL"


class PrecheckReport(Envelope):
    object_kind: ClassVar[str] = "precheck_report"
    system_fields: ClassVar[frozenset[str]] = frozenset({"status", "incomplete_steps", "checks"})

    run_id: str = Field(min_length=1)
    prototype_version_ref: Ref
    test_plan_ref: Ref
    authorized_scope: list[str] = Field(min_length=1)
    trace: list[TraceStep] = Field(min_length=1)
    issue_refs: list[Ref] = Field(default_factory=list)  # 空＝預檢沒有發現候選問題（明示「未發現」）
    status: PrecheckStatus
    incomplete_steps: list[IncompleteStep] = Field(default_factory=list)
    checks: list[CandidateCheck] = Field(default_factory=list)

    @model_validator(mode="after")
    def _status_follows_the_trace(self) -> PrecheckReport:
        not_ok = {s.step_id for s in self.trace if s.result != StepResult.ok}
        listed = {s.step_id for s in self.incomplete_steps}
        if not_ok != listed:
            raise ValueError(f"incomplete_steps 必須逐項列出所有未完成的步驟：{sorted(not_ok)}")
        if (self.status == PrecheckStatus.DONE) == bool(not_ok):
            raise ValueError("有未完成步驟不得是 DONE，全部完成不得是 PARTIAL")
        if len({s.step_id for s in self.trace}) != len(self.trace):
            raise ValueError("操作紀錄的 step_id 不得重複")
        if {c.issue_ref.key() for c in self.checks} != {r.key() for r in self.issue_refs}:
            raise ValueError("checks 必須對應每一筆候選問題，不多也不少")
        return self
