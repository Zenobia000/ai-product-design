"""Comparison 契約（ADR-004 附錄 A.5）。"""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from insightdock.core.contracts import OBJECT_KINDS, Comparison, ComparisonResult, Ref, RoundResult

NOW = datetime(2026, 12, 21, tzinfo=UTC)
A, B, T = Ref(id="r1", version=1), Ref(id="r2", version=1), Ref(id="plan", version=1)


def result(ref, samples=5, completed=2, attempts=5):
    return RoundResult(round_ref=ref, valid_samples=samples, completed=completed, valid_attempts=attempts)


def comparison(**over):
    base = {
        "id": "c1", "version": 1, "project_id": "p", "created_by": "alice", "created_at": NOW,
        "baseline_round_ref": A, "retest_round_ref": B, "rounds": [result(A), result(B, completed=4)],
        "delta": 2, "threshold_ref": T, "result": ComparisonResult.met, "result_reasons": [],
    }
    return Comparison(**{**base, **over})


def test_registered_and_decision_is_not_stored_on_the_comparison():
    assert OBJECT_KINDS["comparison"] is Comparison
    assert "decision_ref" not in Comparison.model_fields and "decision" not in Comparison.model_fields


def test_system_computed_fields_are_marked():
    assert {"delta", "retest_rate", "result", "result_reasons"} <= Comparison.system_fields


def test_completed_cannot_exceed_valid_attempts():
    with pytest.raises(ValidationError):
        result(A, completed=6, attempts=5)


def test_rounds_must_hold_exactly_the_two_compared_rounds():
    with pytest.raises(ValidationError):
        comparison(rounds=[result(A), result(Ref(id="other", version=1))])
    with pytest.raises(ValidationError):
        comparison(rounds=[result(A), result(A)])


def test_same_round_cannot_be_both_baseline_and_retest():
    with pytest.raises(ValidationError):
        comparison(baseline_round_ref=A, retest_round_ref=A, rounds=[result(A), result(A)])


def test_not_met_and_undeterminable_need_reasons():
    for r in (ComparisonResult.not_met, ComparisonResult.undeterminable):
        with pytest.raises(ValidationError):
            comparison(result=r, result_reasons=[])


def test_a_determined_result_must_point_to_its_standard():
    with pytest.raises(ValidationError):
        comparison(threshold_ref=None)
    ok = comparison(
        threshold_ref=None, result=ComparisonResult.undeterminable, result_reasons=["事前標準缺漏"]
    )
    assert ok.threshold_ref is None  # 標準缺漏時沒有可指向的計畫版本


def test_retest_rate_is_between_zero_and_one_or_none():
    assert comparison(retest_rate=0.8).retest_rate == 0.8
    assert comparison(retest_rate=None).retest_rate is None
    for bad in (-0.1, 1.1):
        with pytest.raises(ValidationError):
            comparison(retest_rate=bad)
