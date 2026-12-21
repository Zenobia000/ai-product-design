"""原型版本與測試計畫（ADR-004 附錄 A.3；KickoffSetup 隨 KICK-1 補）。"""

from __future__ import annotations

from collections.abc import Mapping
from enum import StrEnum
from typing import Any, ClassVar

from pydantic import Field, model_validator

from .envelope import Envelope, Ref


class ApprovalStatus(StrEnum):
    """核可狀態是**推算值**，不存進物件（ADR-004 T38）：由 DecisionService.approval_state 算出。"""

    pending_approval = "pending_approval"
    approved = "approved"
    rejected = "rejected"


class PrototypeVersion(Envelope):
    object_kind: ClassVar[str] = "prototype_version"

    label: str = Field(min_length=1)
    url: str = Field(min_length=1)
    allowed_domains: list[str] = Field(default_factory=list)


# 測試計畫的七個內容欄位（ADR-004 附錄 A.3）。順序即 missing 的回傳順序。
PLAN_CONTENT_FIELDS: tuple[str, ...] = (
    "target_segment",
    "research_question",
    "prototype_version_ref",
    "core_tasks",
    "sample_criteria",
    "success_criteria",
    "retest_threshold",
)


def is_blank(value: Any) -> bool:
    """空＝缺省、None、空字串、僅空白字元，或清單內全部項目皆空白。佔位文字不算空（暫定）。"""
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == ""
    if isinstance(value, (list, tuple)):
        return all(is_blank(item) for item in value)
    return False


def missing_plan_fields(values: Mapping[str, Any]) -> list[str]:
    """空欄位名（依 PLAN_CONTENT_FIELDS 順序）。完整性判定的唯一實作：
    PLAN 的 rules 與 TestPlan 契約都用它，不各做一份。"""
    return [name for name in PLAN_CONTENT_FIELDS if is_blank(values.get(name))]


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

    @model_validator(mode="after")
    def _complete_means_seven_fields_filled(self) -> TestPlan:
        if self.completeness == Completeness.complete:
            missing = missing_plan_fields({n: getattr(self, n) for n in PLAN_CONTENT_FIELDS})
            if missing:
                raise ValueError("completeness=complete 但七欄未填齊：" + "、".join(missing))
        return self
