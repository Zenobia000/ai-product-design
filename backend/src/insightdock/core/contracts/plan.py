"""原型版本與測試計畫（ADR-004 附錄 A.3；KickoffSetup 隨 KICK-1 補）。"""

from __future__ import annotations

from enum import StrEnum
from typing import ClassVar

from pydantic import Field

from .envelope import Envelope, Ref


class ApprovalStatus(StrEnum):
    pending_approval = "pending_approval"
    approved = "approved"


class PrototypeVersion(Envelope):
    object_kind: ClassVar[str] = "prototype_version"

    label: str = Field(min_length=1)
    url: str = Field(min_length=1)
    allowed_domains: list[str] = Field(default_factory=list)
    approval_status: ApprovalStatus = ApprovalStatus.pending_approval


class Completeness(StrEnum):
    complete = "complete"
    incomplete = "incomplete"


class TestPlan(Envelope):
    """缺欄可存為草稿（completeness=incomplete）；每次儲存都是新版本。"""

    __test__ = False  # 不是 pytest 測試類別
    object_kind: ClassVar[str] = "test_plan"

    target_segment: str = ""
    research_question: str = ""
    prototype_version_ref: Ref | None = None
    core_tasks: list[str] = Field(default_factory=list)
    sample_criteria: str = ""
    success_criteria: str = ""
    retest_threshold: str = ""
    completeness: Completeness = Completeness.incomplete
