"""人工決策／核可紀錄（ADR-004 附錄 A.5）。

統一一個物件，以 decision_type 區分；outcome 依類型用不同列舉，路徑由類型決定，不共用值。
決策寫入後固定；改判＝新增另一筆 Decision，前筆不改。
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import ClassVar

from pydantic import Field, model_validator

from .envelope import Envelope, Ref


class DecisionType(StrEnum):
    direction = "direction"  # 0→1 方向決策
    approval = "approval"  # 方案核可
    adoption = "adoption"  # 1→100 採用決策
    deliverable_review = "deliverable_review"  # 交付審核


OUTCOMES: dict[DecisionType, frozenset[str]] = {
    DecisionType.direction: frozenset({"proceed", "pivot", "need_evidence", "stop"}),
    DecisionType.adoption: frozenset({"adopt", "adjust", "defer", "end"}),
    DecisionType.approval: frozenset({"approved", "rejected"}),
    DecisionType.deliverable_review: frozenset({"reviewed"}),
}

# 讓被暫停的 run 可以恢復的結果（其餘如 rejected、stop、defer 不恢復）
POSITIVE_OUTCOMES = frozenset({"approved", "proceed", "adopt", "adjust", "reviewed"})


class Decision(Envelope):
    object_kind: ClassVar[str] = "decision"
    allow_new_version: ClassVar[bool] = False
    idempotency_exclude: ClassVar[frozenset[str]] = frozenset({"decided_at"})

    decision_type: DecisionType
    target_ref: Ref  # 對象物件與版本；核可只對此版本有效
    outcome: str
    reason: str | None = None
    evidence_ids: list[Ref] = Field(default_factory=list)
    decided_by: str = Field(min_length=1)
    decided_at: datetime

    @model_validator(mode="after")
    def _check_rules(self) -> Decision:
        if self.outcome not in OUTCOMES[self.decision_type]:
            allowed = "、".join(sorted(OUTCOMES[self.decision_type]))
            raise ValueError(f"{self.decision_type} 的 outcome 只能是：{allowed}")
        if self.decided_by.startswith("module:"):
            raise ValueError("決策必須由人做出，decided_by 不得是 module:*")
        if self.decision_type == DecisionType.direction and not (self.reason or "").strip():
            raise ValueError("direction 決策必須填理由")
        if self.decision_type in (DecisionType.direction, DecisionType.adoption) and not (
            self.evidence_ids
        ):
            raise ValueError(f"{self.decision_type} 決策必須附決策時看到的證據")
        return self

    @property
    def positive(self) -> bool:
        return self.outcome in POSITIVE_OUTCOMES
