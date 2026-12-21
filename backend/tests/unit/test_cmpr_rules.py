"""CMPR 判定規則（使用者 2026-12-21 決定：複測完成比例嚴格大於 70% 才達標；每輪至少 5 位有效樣本屬 PM 假設）。"""

from datetime import UTC, datetime

import pytest

from insightdock.core.contracts import ComparisonResult, Ref, RoundResult, TestPlan
from insightdock.core.contracts.plan import Completeness
from insightdock.modules.cmpr import rules

NOW = datetime(2026, 12, 21, tzinfo=UTC)


def counts(samples=5, completed=2, attempts=5, rid="r1") -> RoundResult:
    return RoundResult(
        round_ref=Ref(id=rid, version=1), valid_samples=samples, completed=completed,
        valid_attempts=attempts,
    )


def plan(**over) -> TestPlan:
    base = {
        "id": "p", "version": 1, "project_id": "x", "created_by": "alice", "created_at": NOW,
        "target_segment": "新手", "research_question": "找得到入口嗎", "core_tasks": ["註冊"],
        "prototype_version_ref": Ref(id="pv", version=1), "sample_criteria": "5 人",
        "success_criteria": "完成數 +2", "retest_threshold": "+2",
        "completeness": Completeness.complete,
    }
    return TestPlan(**{**base, **over})


def judge(base=None, retest=None, bp=None, rp=None):
    return rules.judge(
        base or counts(rid="r1"), retest or counts(completed=4, rid="r2"),
        bp if bp is not None else plan(), rp if rp is not None else plan(),
    )


def test_delta_is_retest_completed_minus_baseline_completed():
    assert rules.compute_delta(counts(completed=2), counts(completed=5, rid="r2")) == 3
    assert rules.compute_delta(counts(completed=4), counts(completed=1, rid="r2")) == -3


def test_four_of_five_is_met_and_three_of_five_is_not():
    met = judge()
    assert (met.result, met.reasons, met.delta) == (ComparisonResult.met, [], 2)
    assert met.rate == 0.8
    short = judge(retest=counts(completed=3, rid="r2"))
    assert short.result is ComparisonResult.not_met and short.rate == 0.6
    assert short.reasons == ["複測完成比例 60%（3／5），未超過 70%"]


def test_exactly_seventy_percent_is_not_met_but_just_above_is():
    seven_of_ten = judge(retest=counts(samples=10, completed=7, attempts=10, rid="r2"))
    assert seven_of_ten.result is ComparisonResult.not_met  # 剛好 70% 不算
    assert seven_of_ten.rate == 0.7
    above = judge(retest=counts(samples=100, completed=71, attempts=100, rid="r2"))
    assert above.result is ComparisonResult.met  # 71% 達標
    just_above = judge(retest=counts(samples=1000, completed=701, attempts=1000, rid="r2"))
    assert just_above.result is ComparisonResult.met


@pytest.mark.parametrize(("completed", "attempts"), [(7, 10), (14, 20), (21, 30), (70, 100)])
def test_every_exactly_seventy_percent_fraction_is_not_met(completed, attempts):
    """用分數比較，不被浮點誤差影響（0.1+0.2 式的問題）。"""
    j = judge(retest=counts(samples=attempts, completed=completed, attempts=attempts, rid="r2"))
    assert j.result is ComparisonResult.not_met


def test_baseline_completion_no_longer_decides_the_result():
    """差值只是參考：初測完成數再高、複測 4/5 一樣達標；初測再低、複測 3/5 一樣不達標。"""
    high_base = judge(base=counts(completed=5), retest=counts(completed=4, rid="r2"))
    assert high_base.result is ComparisonResult.met and high_base.delta == -1
    low_base = judge(base=counts(completed=0), retest=counts(completed=3, rid="r2"))
    assert low_base.result is ComparisonResult.not_met and low_base.delta == 3


def test_delta_is_still_computed_for_reference():
    assert judge().delta == 2
    assert judge(retest=counts(completed=3, rid="r2")).delta == 1


def test_zero_valid_attempts_is_undeterminable_with_no_rate():
    j = judge(retest=counts(samples=5, completed=0, attempts=0, rid="r2"))
    assert j.result is ComparisonResult.undeterminable and j.rate is None
    assert "複測輪沒有有效嘗試" in j.reasons


def test_boundary_min_valid_samples():
    ok = judge(retest=counts(samples=rules.MIN_VALID_SAMPLES, completed=4, rid="r2"))
    short = judge(retest=counts(samples=rules.MIN_VALID_SAMPLES - 1, completed=4, rid="r2"))
    assert ok.result is ComparisonResult.met
    assert short.result is ComparisonResult.undeterminable
    assert short.reasons == ["樣本不足：v2 有效樣本 4／最少 5"]


def test_insufficient_samples_on_both_rounds_lists_both():
    j = judge(base=counts(samples=3), retest=counts(samples=2, completed=4, rid="r2"))
    assert j.result is ComparisonResult.undeterminable
    assert [r.split("：")[1][:2] for r in j.reasons] == ["v1", "v2"]


def test_undeterminable_never_reports_met_even_if_delta_is_large():
    j = judge(retest=counts(samples=1, completed=5, rid="r2"))
    assert j.result is ComparisonResult.undeterminable and j.delta == 3


@pytest.mark.parametrize(
    ("field", "label"),
    [
        ("target_segment", "受測族群"), ("core_tasks", "核心任務"), ("sample_criteria", "樣本條件"),
        ("success_criteria", "成功條件"), ("retest_threshold", "複測門檻"),
    ],
)
def test_conditions_that_differ_make_the_rounds_not_comparable(field, label):
    changed = {"core_tasks": ["結帳"]} if field == "core_tasks" else {field: "改過了"}
    j = judge(rp=plan(**changed))
    assert j.result is ComparisonResult.undeterminable
    assert j.reasons == [f"測試條件不可比：{label}不一致"]


def test_all_differing_conditions_are_listed_together():
    j = judge(rp=plan(target_segment="老手", sample_criteria="10 人"))
    assert j.reasons == ["測試條件不可比：受測族群、樣本條件不一致"]


@pytest.mark.parametrize("which", ["baseline", "retest"])
def test_missing_or_incomplete_standard_is_undeterminable(which):
    incomplete = plan(completeness=Completeness.incomplete, success_criteria="")
    kwargs = {"bp": incomplete} if which == "baseline" else {"rp": incomplete}
    j = judge(**kwargs)
    assert j.result is ComparisonResult.undeterminable
    assert j.reasons[0].startswith("事前標準缺漏")


def test_no_plan_pinned_to_the_round_is_a_missing_standard():
    j = rules.judge(counts(rid="r1"), counts(completed=4, rid="r2"), None, plan())
    assert j.result is ComparisonResult.undeterminable
    assert j.reasons[0].startswith("事前標準缺漏")


def test_reasons_accumulate_standard_sample_and_conditions_independently():
    j = judge(base=counts(samples=1), rp=plan(sample_criteria="10 人"))
    assert [r.split("：")[0] for r in j.reasons] == ["樣本不足", "測試條件不可比"]


@pytest.mark.parametrize(
    ("result", "outcome", "blocked"),
    [
        (ComparisonResult.met, "adopt", False), (ComparisonResult.met, "defer", False),
        (ComparisonResult.not_met, "adopt", True), (ComparisonResult.not_met, "adjust", False),
        (ComparisonResult.not_met, "defer", False), (ComparisonResult.not_met, "end", False),
        (ComparisonResult.undeterminable, "adopt", True), (ComparisonResult.undeterminable, "defer", True),
        (ComparisonResult.undeterminable, "adjust", True), (ComparisonResult.undeterminable, "end", True),
    ],
)
def test_which_decisions_a_result_allows(result, outcome, blocked):
    assert (rules.adoption_block(result, outcome) is not None) is blocked
