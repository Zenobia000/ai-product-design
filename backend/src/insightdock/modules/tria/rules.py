"""TRIA 的純邏輯：證據可用性、判定檢查、讀取時推算 verdict。不做 I/O。"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from insightdock.core.contracts import EvidenceKind, Judgment, Ref, Verdict

# 使用者登錄真人證據時可輸入的欄位（ADR-004 A.4）。其餘（kind、usable、retracted…）由系統設定。
EVIDENCE_INPUT_FIELDS: tuple[str, ...] = (
    "content",
    "question_or_task_ref",
    "round_ref",
    "consent_scope",
    "reviewer_id",
    "prototype_version_ref",
    "privacy_status",
    "source_uri",
)
# 缺任一項就不是「可用證據」；有產品版本時 prototype_version_ref 另外記錄，缺它不影響可用性
EVIDENCE_REQUIRED_FIELDS: tuple[str, ...] = (
    "content",
    "question_or_task_ref",
    "round_ref",
    "consent_scope",
    "reviewer_id",
)
JUDGMENT_INPUT_FIELDS: tuple[str, ...] = ("issue_ref", "verdict", "reason", "evidence_ids")


def is_blank(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == ""
    return False


def missing_evidence_fields(values: Mapping[str, Any]) -> list[str]:
    """缺漏的必填欄位（依 EVIDENCE_REQUIRED_FIELDS 順序，一次列出全部）。"""
    return [name for name in EVIDENCE_REQUIRED_FIELDS if is_blank(values.get(name))]


def is_usable(values: Mapping[str, Any]) -> bool:
    """四個血緣欄位（問題或任務、輪次、同意範圍、審核人）加內容都有值才可用（FR-CORE-03）。"""
    return not missing_evidence_fields(values)


class EvidenceProblem(StrEnum):
    not_human = "not_human"  # kind 不是 human_observation
    unusable = "unusable"  # usable=false
    retracted = "retracted"  # 已撤回
    not_linked = "not_linked"  # 沒有連結在該問題上


@dataclass(frozen=True)
class EvidenceFacts:
    ref: Ref
    kind: EvidenceKind
    usable: bool
    retracted: bool


def evidence_problems(
    facts: Iterable[EvidenceFacts], linked: Iterable[Ref]
) -> list[tuple[Ref, EvidenceProblem]]:
    """判定依據的證據都必須是可用、未撤回、已連結在該問題上的真人觀察（A7）。"""
    linked_keys = {r.key() for r in linked}
    found: list[tuple[Ref, EvidenceProblem]] = []
    for f in facts:
        if f.kind != EvidenceKind.human_observation:
            found.append((f.ref, EvidenceProblem.not_human))
        elif not f.usable:
            found.append((f.ref, EvidenceProblem.unusable))
        elif f.retracted:
            found.append((f.ref, EvidenceProblem.retracted))
        elif f.ref.key() not in linked_keys:
            found.append((f.ref, EvidenceProblem.not_linked))
    return found


def supported_lacks_human_evidence(verdict: str, evidence_ids: list[Ref]) -> bool:
    """只有判「支持」才要求至少一筆真人證據；反駁與證據不足可以為空（使用者 2026-12-21）。"""
    return verdict == "supported" and not evidence_ids


def latest_judgment(judgments: Iterable[Judgment]) -> Judgment | None:
    """同一問題的最新一筆判定（建立時間，再以 id 決勝負）。"""
    items = list(judgments)
    if not items:
        return None
    return max(items, key=lambda j: (j.created_at, j.id))


def verdict_of(judgments: Iterable[Judgment]) -> Verdict:
    """Issue.verdict 不儲存：讀取時取最新一筆 Judgment，沒有則為 none（ADR-004 A.4）。"""
    latest = latest_judgment(judgments)
    return Verdict(latest.verdict.value) if latest else Verdict.none
