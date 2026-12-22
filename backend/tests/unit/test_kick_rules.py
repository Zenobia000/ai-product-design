"""KICK 的純邏輯：資料缺口、專案狀態、確認條件。"""

import pytest

from insightdock.core.contracts import ProjectStatus
from insightdock.core.contracts.kickoff import KICKOFF_SETUP_FIELDS, missing_kickoff_fields
from insightdock.modules.kick import rules

FULL = {
    "segment": "社區長者家屬", "problem": "每週打電話預約常佔線",
    "alternatives": ["電話預約", "現場排隊"], "need_hypotheses": ["家屬願意線上代訂"],
    "business_hypotheses": ["據點願意接受線上代訂"], "method": "訪談 6 位家屬",
    "decision_criteria": "至少 4 位表示願意線上預約",
}


def test_seven_fields_in_a_stable_order():
    assert KICKOFF_SETUP_FIELDS == (
        "segment", "problem", "alternatives", "need_hypotheses", "business_hypotheses",
        "method", "decision_criteria",
    )


def test_nothing_is_missing_when_all_seven_are_filled():
    assert missing_kickoff_fields(FULL) == []


@pytest.mark.parametrize("name", KICKOFF_SETUP_FIELDS)
def test_each_missing_item_is_a_gap_by_name(name):
    values = {k: v for k, v in FULL.items() if k != name}
    assert missing_kickoff_fields(values) == [name]


def test_only_segment_and_problem_leaves_five_gaps_in_order():
    gaps = missing_kickoff_fields({"segment": "家屬", "problem": "佔線"})
    assert gaps == ["alternatives", "need_hypotheses", "business_hypotheses", "method", "decision_criteria"]


@pytest.mark.parametrize("empty", [None, "", "   ", [], [""], ["  ", "\t"]])
def test_blank_text_and_empty_or_all_blank_lists_are_gaps(empty):
    assert "alternatives" in missing_kickoff_fields({**FULL, "alternatives": empty})
    assert "method" in missing_kickoff_fields({**FULL, "method": empty})


def test_a_list_with_one_real_item_is_filled():
    assert missing_kickoff_fields({**FULL, "alternatives": ["", "現場排隊"]}) == []


@pytest.mark.parametrize(
    ("gaps", "confirmed", "status"),
    [
        (["method"], False, ProjectStatus.draft),
        (["method"], True, ProjectStatus.draft),  # 有缺口，確認也不會變 ready
        ([], False, ProjectStatus.awaiting_confirmation),
        ([], True, ProjectStatus.ready),
    ],
)
def test_status_never_ready_without_confirmation_or_with_gaps(gaps, confirmed, status):
    assert rules.status_of(gaps, confirmed) is status


def test_criteria_must_be_written_before_it_can_be_confirmed():
    assert rules.unconfirmable_reason(FULL) is None
    for blank in (None, "", "  "):
        assert "不能確認" in rules.unconfirmable_reason({**FULL, "decision_criteria": blank})
