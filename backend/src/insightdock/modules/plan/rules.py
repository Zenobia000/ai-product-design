"""測試計畫的完整性判定（FR-PLAN-03）：純邏輯，不做 I/O。

七欄皆非空 → complete；至少一欄為空 → incomplete。
「空」＝缺省、null、空字串、僅空白字元；`core_tasks` 為空清單或所有項目皆空白。
佔位文字（例如「待定」）不當作空（暫定，PLAN SRS §6.2 #9）。
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from insightdock.core.contracts.plan import Completeness

# 使用者可輸入的七個內容欄位（ADR-004 附錄 A.3）。順序即 missing_fields 的回傳順序。
CONTENT_FIELDS: tuple[str, ...] = (
    "target_segment",
    "research_question",
    "prototype_version_ref",
    "core_tasks",
    "sample_criteria",
    "success_criteria",
    "retest_threshold",
)


def is_blank(value: Any) -> bool:
    """欄位值是否視為空。"""
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == ""
    if isinstance(value, (list, tuple)):
        return all(is_blank(item) for item in value)
    return False


def missing_fields(values: Mapping[str, Any]) -> list[str]:
    """回傳空欄位的名稱（依 CONTENT_FIELDS 順序）。缺省的鍵視為空。"""
    return [name for name in CONTENT_FIELDS if is_blank(values.get(name))]


def evaluate(values: Mapping[str, Any]) -> tuple[Completeness, list[str]]:
    """判定完整性。對同一輸入結果一致；`missing_fields` 長度等於空欄位數。"""
    missing = missing_fields(values)
    status = Completeness.incomplete if missing else Completeness.complete
    return status, missing
