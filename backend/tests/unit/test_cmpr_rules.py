"""CMPR 判定規則（Q-002 待確認；demo：差值＝完成數相減、門檻 +2、最少 5 個有效樣本）。"""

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


def test_met_when_delta_reaches_the_threshold():
    j = judge()
    assert (j.result, j.reasons, j.delta) == (ComparisonResult.met, [], 2)


def test_not_met_just_below_the_threshold_with_a_reason():
    j = judge(retest=counts(completed=3, rid="r2"))
    assert j.result is ComparisonResult.not_met and j.delta == 1
    assert "未達複測門檻" in j.reasons[0]


def test_boundary_exactly_at_threshold_is_met_and_one_below_is_not():
    assert judge(retest=counts(completed=4, rid="r2")).result is ComparisonResult.met
    assert judge(retest=counts(completed=3, rid="r2")).result is ComparisonResult.not_met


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
