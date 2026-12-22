"""TRIA 的純邏輯：證據可用性、判定檢查、讀取時推算 verdict。"""

from datetime import UTC, datetime, timedelta

import pytest

from insightdock.core.contracts import EvidenceKind, JudgedVerdict, Judgment, Ref, Verdict
from insightdock.modules.tria import rules
from insightdock.modules.tria.rules import EvidenceFacts, EvidenceProblem

R = Ref(id="x", version=1)
FILLED = {
    "content": "受測者找了 30 秒",
    "question_or_task_ref": R,
    "round_ref": R,
    "consent_scope": "已簽署同意書",
    "reviewer_id": "reviewer_1",
}


def test_all_required_filled_is_usable():
    assert rules.is_usable(FILLED) and rules.missing_evidence_fields(FILLED) == []


@pytest.mark.parametrize("name", rules.EVIDENCE_REQUIRED_FIELDS)
def test_missing_one_required_field_is_unusable_and_named(name):
    values = {k: v for k, v in FILLED.items() if k != name}
    assert rules.missing_evidence_fields(values) == [name]
    assert not rules.is_usable(values)


def test_all_missing_are_listed_together():
    assert rules.missing_evidence_fields({}) == list(rules.EVIDENCE_REQUIRED_FIELDS)


@pytest.mark.parametrize("blank", [None, "", "  ", "\n"])
def test_blank_consent_scope_counts_as_missing(blank):
    assert rules.missing_evidence_fields({**FILLED, "consent_scope": blank}) == ["consent_scope"]


def test_no_prototype_version_does_not_block_usability():
    assert rules.is_usable(FILLED)  # 沒有 prototype_version_ref


def _facts(kind=EvidenceKind.human_observation, usable=True, retracted=False, n=1):
    return EvidenceFacts(ref=Ref(id=f"e{n}", version=1), kind=kind, usable=usable, retracted=retracted)


def test_human_usable_linked_evidence_has_no_problem():
    f = _facts()
    assert rules.evidence_problems([f], [f.ref]) == []


@pytest.mark.parametrize(
    ("facts", "expected"),
    [
        (_facts(kind=EvidenceKind.ai_observation), EvidenceProblem.not_human),
        (_facts(kind=EvidenceKind.market), EvidenceProblem.not_human),
        (_facts(usable=False), EvidenceProblem.unusable),
        (_facts(retracted=True), EvidenceProblem.retracted),
    ],
)
def test_evidence_problems(facts, expected):
    assert rules.evidence_problems([facts], [facts.ref]) == [(facts.ref, expected)]


def test_unlinked_evidence_is_a_problem():
    f = _facts()
    assert rules.evidence_problems([f], []) == [(f.ref, EvidenceProblem.not_linked)]


def test_only_supported_requires_human_evidence():
    assert rules.supported_lacks_human_evidence("supported", [])
    assert not rules.supported_lacks_human_evidence("supported", [R])
    assert not rules.supported_lacks_human_evidence("refuted", [])
    assert not rules.supported_lacks_human_evidence("insufficient", [])


def _judgment(n: int, verdict: JudgedVerdict, issue="i1") -> Judgment:
    return Judgment(
        id=f"j{n}", version=1, project_id="p", created_by="alice",
        created_at=datetime(2026, 12, 21, tzinfo=UTC) + timedelta(seconds=n),
        issue_ref=Ref(id=issue, version=1), verdict=verdict, reason="理由",
        evidence_ids=[R] if verdict == JudgedVerdict.supported else [],
    )


def test_no_judgment_means_verdict_none():
    assert rules.verdict_of([]) is Verdict.none


def test_verdict_is_the_latest_judgment_not_the_first_or_strongest():
    js = [
        _judgment(1, JudgedVerdict.supported),
        _judgment(3, JudgedVerdict.insufficient),
        _judgment(2, JudgedVerdict.refuted),
    ]
    assert rules.verdict_of(js) is Verdict.insufficient
    assert rules.latest_judgment(js).id == "j3"
