"""KickoffSetup 契約（ADR-004 附錄 A.3）。"""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from insightdock.core.contracts import OBJECT_KINDS, KickoffSetup

NOW = datetime(2026, 12, 21, tzinfo=UTC)
FULL = {
    "segment": "家屬", "problem": "佔線", "alternatives": ["電話"], "need_hypotheses": ["願意"],
    "business_hypotheses": ["據點接受"], "method": "訪談", "decision_criteria": "4 位願意",
}


def setup(**over):
    base = {"id": "k1", "version": 1, "project_id": "p", "created_by": "alice", "created_at": NOW}
    values = {**FULL, **over.pop("values", {})}
    return KickoffSetup(**{**base, **values, "gaps": [], **over})


def test_registered_and_system_fields_are_marked():
    assert OBJECT_KINDS["kickoff_setup"] is KickoffSetup
    assert {"gaps", "criteria_confirmed_by", "criteria_confirmed_at"} <= KickoffSetup.system_fields


def test_alternatives_and_both_hypotheses_are_separate_lists():
    fields = KickoffSetup.model_fields
    assert {"alternatives", "need_hypotheses", "business_hypotheses"} <= set(fields)
    assert setup().need_hypotheses != setup().business_hypotheses


def test_gaps_must_match_what_is_actually_empty():
    with pytest.raises(ValidationError):
        setup(gaps=["method"])  # 內容齊全卻宣稱缺 method
    with pytest.raises(ValidationError):
        setup(values={"method": ""}, gaps=[])  # method 空卻沒列缺口
    assert setup(values={"method": ""}, gaps=["method"]).gaps == ["method"]


def test_confirmation_by_and_at_come_together():
    with pytest.raises(ValidationError):
        setup(criteria_confirmed_by="alice")
    with pytest.raises(ValidationError):
        setup(criteria_confirmed_at=NOW)
    ok = setup(criteria_confirmed_by="alice", criteria_confirmed_at=NOW)
    assert ok.criteria_confirmed_by == "alice"


def test_a_module_cannot_confirm_the_criteria():
    with pytest.raises(ValidationError):
        setup(criteria_confirmed_by="module:kick", criteria_confirmed_at=NOW)


def test_blank_criteria_cannot_be_confirmed():
    with pytest.raises(ValidationError):
        setup(
            values={"decision_criteria": ""}, gaps=["decision_criteria"],
            criteria_confirmed_by="alice", criteria_confirmed_at=NOW,
        )
