"""交付草稿與需求項目（ADR-004 附錄 A.6）。

CORE-2 只需要需求回查鏈（FR-CORE-04）所需的部分；匯出與編輯屬 DLVR。
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import ClassVar

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .envelope import Envelope, Ref


class DocType(StrEnum):
    exec_summary = "exec_summary"
    decision_report = "decision_report"
    requirements = "requirements"


class Origin(StrEnum):
    human = "human"
    ai_draft = "ai_draft"


class ReviewStatus(StrEnum):
    unreviewed = "unreviewed"
    reviewed = "reviewed"


class RequirementItem(BaseModel):
    """缺 evidence_ids 或 decision_ref 任一者，不得標為正式（FR-CORE-04 (a)）。"""

    model_config = ConfigDict(frozen=True, extra="forbid")

    item_id: str = Field(min_length=1)
    issue_ref: Ref
    evidence_ids: list[Ref] = Field(default_factory=list)
    decision_ref: Ref | None = None
    is_formal: bool = False

    @model_validator(mode="after")
    def _formal_needs_trace(self) -> RequirementItem:
        if self.is_formal and not (self.evidence_ids and self.decision_ref):
            raise ValueError("正式需求必須附 evidence_ids 與 decision_ref")
        return self

    def missing_for_formal(self) -> list[str]:
        missing = []
        if not self.evidence_ids:
            missing.append("evidence_ids")
        if self.decision_ref is None:
            missing.append("decision_ref")
        return missing


class Deliverable(Envelope):
    object_kind: ClassVar[str] = "deliverable"

    doc_type: DocType
    source_decision_ref: Ref
    origin: Origin = Origin.human
    body: str = Field(min_length=1)
    review_status: ReviewStatus = ReviewStatus.unreviewed
    requirements: list[RequirementItem] = Field(default_factory=list)

    @model_validator(mode="after")
    def _requirements_rules(self) -> Deliverable:
        if self.doc_type == DocType.requirements and not self.requirements:
            raise ValueError("requirements 類至少一項需求")
        ids = [r.item_id for r in self.requirements]
        if len(ids) != len(set(ids)):
            raise ValueError("item_id 不得重複")
        return self


class ExportFormat(StrEnum):
    markdown = "markdown"
    csv = "csv"


class ExportOutcome(StrEnum):
    success = "success"
    denied = "denied"


class ExportRecord(BaseModel):
    """匯出紀錄（A.6）：非版本化，只新增。被拒的嘗試也要寫（FR-CORE-02、NFR-02 可查操作者與結果）。"""

    model_config = ConfigDict(frozen=True, extra="forbid")

    project_id: str
    target_ref: Ref
    format: ExportFormat
    outcome: ExportOutcome
    reason: str | None = None  # 拒絕原因，例：not_member
    actor_id: str
    at: datetime
    idempotency_key: str = Field(min_length=1)
