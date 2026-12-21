"""REDS 的純邏輯：提交必含項檢查、問題能否提案的說明、可複測判定。不做 I/O。"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from insightdock.core.contracts import Verdict
from insightdock.core.contracts.text import is_blank

# 方案必含項（SRS §3.2：問題、證據、改動內容、預期改善、新版原型）。
# 問題與證據由系統從問題帶入；使用者要填的是下面三項（原型含標籤與連結）。
SUBMISSION_FIELDS: tuple[str, ...] = (
    "change_summary",
    "expected_improvement",
    "new_prototype.label",
    "new_prototype.url",
)


def missing_submission_fields(values: Mapping[str, Any]) -> list[str]:
    """提交缺漏的欄位名（一次列出全部）。`values` 以扁平鍵傳入，原型欄位用 `new_prototype.*`。"""
    return [name for name in SUBMISSION_FIELDS if is_blank(values.get(name))]


def why_not_proposable(verdict: Verdict) -> str | None:
    """問題目前不能提案的原因；可以提案回 None（FR-REDS-01、UIUX R1 的提示文字）。"""
    if verdict == Verdict.supported:
        return None
    if verdict == Verdict.refuted:
        return "判定為反駁，不需改版"
    if verdict == Verdict.insufficient:
        return "證據不足，先補真人觀察"
    return "尚未判定，請先在證據判定中判定為支持"


def retest_ready(approved: bool, is_latest_version: bool) -> bool:
    """可複測版本＝已核可，且核可對象就是目前最新版（SRS §1.4）。"""
    return approved and is_latest_version
