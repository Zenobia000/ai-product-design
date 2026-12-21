"""測試計畫的完整性判定（FR-PLAN-03）：純邏輯，不做 I/O。

判定本身只有一份，在 `core.contracts.plan.missing_plan_fields`（TestPlan 契約的 validator
也用它）；這裡只把結果對應成 completeness。

七欄皆非空 → complete；至少一欄為空 → incomplete。
「空」＝缺省、null、空字串、僅空白字元；`core_tasks` 為空清單或所有項目皆空白。
佔位文字（例如「待定」）不當作空（暫定，PLAN SRS §6.2 #9）。
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from insightdock.core.contracts.plan import (
    PLAN_CONTENT_FIELDS,
    Completeness,
    missing_plan_fields,
)

# 使用者可輸入的七個內容欄位（ADR-004 附錄 A.3）
CONTENT_FIELDS: tuple[str, ...] = PLAN_CONTENT_FIELDS


def evaluate(values: Mapping[str, Any]) -> tuple[Completeness, list[str]]:
    """判定完整性。對同一輸入結果一致；`missing_fields` 長度等於空欄位數。"""
    missing = missing_plan_fields(values)
    status = Completeness.incomplete if missing else Completeness.complete
    return status, missing
