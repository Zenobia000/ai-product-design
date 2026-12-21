"""Issue／Judgment 契約（ADR-004 附錄 A.4）。"""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from insightdock.core.contracts import (
    OBJECT_KINDS,
    Issue,
    IssueOrigin,
    JudgedVerdict,
    Judgment,
    Ref,
)

NOW = datetime(2026, 12, 21, tzinfo=UTC)
R = Ref(id="x", version=1)


def judgment(**over):
    base = {
        "id": "j1", "version": 1, "project_id": "p", "created_by": "alice", "created_at": NOW,
        "issue_ref": R, "verdict": JudgedVerdict.supported, "reason": "理由", "evidence_ids": [R],
    }
    return Judgment(**{**base, **over})


def issue(**over):
    base = {
        "id": "i1", "version": 1, "project_id": "p", "created_by": "alice", "created_at": NOW,
        "title": "找不到入口", "origin": IssueOrigin.human, "round_ref": R,
    }
    return Issue(**{**base, **over})


def test_issue_has_no_stored_verdict():
    assert "verdict" not in Issue.model_fields
    assert "verdict" not in issue().model_dump()


def test_human_issue_requires_round_ref():
    with pytest.raises(ValidationError):
        issue(round_ref=None)


def test_ai_observation_issue_is_located_by_version_and_run_without_round():
    i = issue(
        origin=IssueOrigin.ai_observation, round_ref=None, prototype_version_ref=R, run_id="run-1"
    )
    assert i.round_ref is None and i.run_id == "run-1"


def test_issue_keeps_prototype_version_ref_for_trace():
    assert "prototype_version_ref" in Issue.model_fields and "trace_step_ids" in Issue.model_fields


def test_judgment_is_registered_as_object_kind():
    assert OBJECT_KINDS["judgment"] is Judgment


def test_judgment_judged_by_and_at_are_creator_and_time():
    j = judgment()
    assert (j.judged_by, j.judged_at) == ("alice", NOW)


def test_judgment_cannot_be_written_by_a_module():
    with pytest.raises(ValidationError):
        judgment(created_by="module:prec")


def test_supported_judgment_needs_at_least_one_evidence():
    with pytest.raises(ValidationError):
        judgment(evidence_ids=[])


@pytest.mark.parametrize("verdict", [JudgedVerdict.refuted, JudgedVerdict.insufficient])
def test_refuted_and_insufficient_may_have_no_evidence(verdict):
    assert judgment(verdict=verdict, evidence_ids=[]).evidence_ids == []


@pytest.mark.parametrize("reason", ["", "   "])
def test_judgment_reason_must_not_be_blank(reason):
    with pytest.raises(ValidationError):
        judgment(reason=reason)


def test_judgment_verdict_cannot_be_none():
    with pytest.raises(ValidationError):
        judgment(verdict="none")
