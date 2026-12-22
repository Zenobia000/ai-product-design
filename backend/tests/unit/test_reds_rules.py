"""REDS 的純邏輯：提交必含項、問題能否提案、可複測判定。"""

import pytest

from insightdock.core.contracts import Verdict
from insightdock.modules.reds import rules

FULL = {
    "change_summary": "把年繳方案入口放到首頁",
    "expected_improvement": "任務完成率提高",
    "new_prototype.label": "v4",
    "new_prototype.url": "https://demo.example/subscribe-v4",
}


def test_complete_submission_has_nothing_missing():
    assert rules.missing_submission_fields(FULL) == []


@pytest.mark.parametrize("name", rules.SUBMISSION_FIELDS)
def test_each_required_item_is_reported_when_missing(name):
    values = {k: v for k, v in FULL.items() if k != name}
    assert rules.missing_submission_fields(values) == [name]


def test_all_missing_are_listed_together_in_order():
    assert rules.missing_submission_fields({}) == list(rules.SUBMISSION_FIELDS)


@pytest.mark.parametrize("blank", [None, "", "   ", "\n"])
def test_blank_counts_as_missing(blank):
    assert rules.missing_submission_fields({**FULL, "expected_improvement": blank}) == [
        "expected_improvement"
    ]


def test_only_supported_issues_can_get_a_proposal():
    assert rules.why_not_proposable(Verdict.supported) is None
    assert "反駁" in rules.why_not_proposable(Verdict.refuted)
    assert "補真人觀察" in rules.why_not_proposable(Verdict.insufficient)
    assert "尚未判定" in rules.why_not_proposable(Verdict.none)


@pytest.mark.parametrize(
    ("approved", "latest", "expected"),
    [(True, True, True), (True, False, False), (False, True, False), (False, False, False)],
)
def test_retest_ready_needs_approval_on_the_latest_version(approved, latest, expected):
    assert rules.retest_ready(approved, latest) is expected
