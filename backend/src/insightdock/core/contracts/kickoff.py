"""0→1 研究設定（ADR-004 附錄 A.3 KickoffSetup，KICK-1）。

七項設定都可以空（缺的記成資料缺口，不擋儲存）；`gaps`、確認人與時間由系統算，使用者不能直接填。
「空」的定義與 PLAN 共用 `text.is_blank`；`gaps` 的判定只有 `missing_kickoff_fields` 一份，
契約的 validator 也用它，所以不會有人存出和內容不一致的 gaps。
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from typing import Any, ClassVar

from pydantic import Field, model_validator

from .envelope import Envelope
from .text import is_blank

# 研究設定的七項（附錄 A.3）。順序即 gaps 的順序。
KICKOFF_SETUP_FIELDS: tuple[str, ...] = (
    "segment",
    "problem",
    "alternatives",
    "need_hypotheses",
    "business_hypotheses",
    "method",
    "decision_criteria",
)


def missing_kickoff_fields(values: Mapping[str, Any]) -> list[str]:
    """空的設定項名稱（資料缺口）。清單項目至少一筆非空才算有；缺省的鍵視為空。"""
    return [name for name in KICKOFF_SETUP_FIELDS if is_blank(values.get(name))]


class KickoffSetup(Envelope):
    object_kind: ClassVar[str] = "kickoff_setup"
    system_fields: ClassVar[frozenset[str]] = frozenset(
        {"gaps", "criteria_confirmed_by", "criteria_confirmed_at"}
    )
    # 確認時間是系統當下時間，重複送出時不同；不納入「同鍵是否同內容」的比對
    idempotency_exclude: ClassVar[frozenset[str]] = frozenset({"criteria_confirmed_at"})

    segment: str = ""  # 客群
    problem: str = ""  # 問題
    alternatives: list[str] = Field(default_factory=list)  # 現有替代方案，每項一筆
    need_hypotheses: list[str] = Field(default_factory=list)  # 需求假設
    business_hypotheses: list[str] = Field(default_factory=list)  # 商業假設（與需求假設分開）
    method: str = ""  # 研究方法
    decision_criteria: str = ""  # 判定條件，研究員撰寫，系統不產生
    criteria_confirmed_by: str | None = None
    criteria_confirmed_at: datetime | None = None
    gaps: list[str] = Field(default_factory=list)  # 資料缺口

    @model_validator(mode="after")
    def _gaps_and_confirmation_are_consistent(self) -> KickoffSetup:
        expected = missing_kickoff_fields({n: getattr(self, n) for n in KICKOFF_SETUP_FIELDS})
        if list(self.gaps) != expected:
            raise ValueError(f"gaps 必須等於實際空缺的設定項：{expected}")
        if (self.criteria_confirmed_by is None) != (self.criteria_confirmed_at is None):
            raise ValueError("確認人與確認時間必須同時有或同時沒有")
        if self.criteria_confirmed_by is not None:
            if self.criteria_confirmed_by.startswith("module:"):
                raise ValueError("判定條件只能由人確認，不得是 module:*")
            if is_blank(self.decision_criteria):
                raise ValueError("判定條件是空的，不能確認")
        return self
