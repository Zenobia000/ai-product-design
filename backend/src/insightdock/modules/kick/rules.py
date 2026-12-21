"""KICK 的純邏輯：專案狀態、確認條件。不做 I/O。

資料缺口的判定只有一份，在 `core.contracts.kickoff.missing_kickoff_fields`
（KickoffSetup 契約的 validator 也用它）。這裡只決定「缺口＋確認 → 專案狀態」。

專案狀態（ADR-004 A.2、KICK 草案 §2.3）：
- 有缺口 → `draft`（SRS 的 PARTIAL）
- 無缺口、判定條件未確認 → `awaiting_confirmation`（不得顯示為 READY，FR-KICK-05）
- 無缺口、判定條件已確認 → `ready`
**待確認（Q-001）**：「材料足夠」的必填集合與筆數下限；demo 以「七項皆非空」為準。
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from insightdock.core.contracts import ProjectStatus
from insightdock.core.contracts.kickoff import KICKOFF_SETUP_FIELDS, missing_kickoff_fields
from insightdock.core.contracts.text import is_blank

__all__ = ["KICKOFF_SETUP_FIELDS", "missing_kickoff_fields", "status_of", "unconfirmable_reason"]


def status_of(gaps: list[str], criteria_confirmed: bool) -> ProjectStatus:
    """判定條件沒確認，不得是 ready。"""
    if gaps:
        return ProjectStatus.draft
    return ProjectStatus.ready if criteria_confirmed else ProjectStatus.awaiting_confirmation


def unconfirmable_reason(values: Mapping[str, Any]) -> str | None:
    """判定條件不能確認的原因；可以確認回 None（FR-KICK-05：判定條件由人寫，空的不能確認）。"""
    if is_blank(values.get("decision_criteria")):
        return "判定條件是空的，不能確認"
    return None
