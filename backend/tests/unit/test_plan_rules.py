"""PLAN 完整性判定（FR-PLAN-03）：七欄皆非空才算完整，含邊界值。"""

import pytest

from insightdock.core.contracts import Ref
from insightdock.core.contracts.plan import Completeness
from insightdock.modules.plan import rules

FULL = {
    "target_segment": "首次使用的新手",
    "research_question": "新手能否在 30 秒內找到入口？",
    "prototype_version_ref": Ref(id="pv_1", version=1),
    "core_tasks": ["找到入口並開始任務"],
    "sample_criteria": "5 位新手",
    "success_criteria": "4 位以上完成",
    "retest_threshold": "完成率低於 60% 就複測",
}


def test_all_seven_filled_is_complete():
    status, missing = rules.evaluate(FULL)
    assert status is Completeness.complete and missing == []


@pytest.mark.parametrize("name", rules.CONTENT_FIELDS)
def test_missing_exactly_one_field_is_incomplete_and_names_it(name):
    values = {k: v for k, v in FULL.items() if k != name}
    status, missing = rules.evaluate(values)
    assert status is Completeness.incomplete
    assert missing == [name]


def test_all_missing_lists_all_seven_in_order():
    status, missing = rules.evaluate({})
    assert status is Completeness.incomplete
    assert missing == list(rules.CONTENT_FIELDS) and len(missing) == 7


@pytest.mark.parametrize("blank", [None, "", "   ", "\t\n"])
def test_blank_text_counts_as_empty(blank):
    _, missing = rules.evaluate({**FULL, "retest_threshold": blank})
    assert missing == ["retest_threshold"]


@pytest.mark.parametrize("tasks", [[], [""], ["  ", "\t"], None])
def test_core_tasks_empty_or_all_blank_counts_as_empty(tasks):
    _, missing = rules.evaluate({**FULL, "core_tasks": tasks})
    assert missing == ["core_tasks"]


def test_core_tasks_with_one_real_item_is_filled():
    status, _ = rules.evaluate({**FULL, "core_tasks": ["", "找入口"]})
    assert status is Completeness.complete


def test_placeholder_text_is_not_treated_as_empty():
    """佔位文字是否算空待決（PLAN SRS §6.2 #9）；目前不算空。"""
    status, _ = rules.evaluate({**FULL, "retest_threshold": "待定"})
    assert status is Completeness.complete


def test_same_input_same_result():
    assert rules.evaluate(FULL) == rules.evaluate(dict(FULL))


def test_missing_count_equals_empty_field_count():
    values = {**FULL, "problem": "不是七欄之一", "success_criteria": " ", "core_tasks": []}
    _, missing = rules.evaluate(values)
    assert len(missing) == 2
