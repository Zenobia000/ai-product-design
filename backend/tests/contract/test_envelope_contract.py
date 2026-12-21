import pytest
from pydantic import ValidationError

from insightdock.core.contracts import (
    Evidence,
    EvidenceKind,
    Ref,
    ReviewFlag,
    Round,
    Sensitivity,
    collect_refs,
)

NOW = "2026-12-21T09:00:00Z"
BASE = {"id": "o1", "version": 1, "project_id": "p1", "created_by": "alice", "created_at": NOW}


def test_ref_json_shape_is_id_and_version():
    assert Ref(id="a", version=3).model_dump() == {"id": "a", "version": 3}


def test_envelope_defaults_follow_appendix_a():
    r = Round(round_no=1, **BASE)
    assert (r.schema_version, r.sensitivity, r.review_flag) == ("1", Sensitivity.unknown, ReviewFlag.none)


@pytest.mark.parametrize("missing", ["id", "version", "project_id", "created_by", "created_at"])
def test_required_envelope_fields(missing):
    data = {**BASE, "round_no": 1}
    data.pop(missing)
    with pytest.raises(ValidationError):
        Round(**data)


def test_version_chain_rules():
    with pytest.raises(ValidationError):
        Round(round_no=1, **{**BASE, "version": 2})  # v2 缺 prev_version
    with pytest.raises(ValidationError):
        Round(round_no=1, prev_version=1, **BASE)  # v1 不得有 prev_version
    assert Round(round_no=1, **{**BASE, "version": 2}, prev_version=1).prev_version == 1


def test_objects_are_frozen_and_reject_unknown_fields():
    r = Round(round_no=1, **BASE)
    with pytest.raises(ValidationError):
        r.round_no = 5  # type: ignore[misc]
    with pytest.raises(ValidationError):
        Round(round_no=1, surprise="x", **BASE)


def _evidence(**over):
    data = dict(
        kind=EvidenceKind.human_observation, content="c",
        question_or_task_ref=Ref(id="q", version=1), round_ref=Ref(id="r", version=1),
        consent_scope="無此項", reviewer_id="無此項", **BASE,
    )
    data.update(over)
    return Evidence(**data)


def test_evidence_lineage_fields_are_mandatory():
    for field in ("question_or_task_ref", "round_ref", "consent_scope", "reviewer_id", "content"):
        data = dict(
            kind=EvidenceKind.human_observation, content="c",
            question_or_task_ref=Ref(id="q", version=1), round_ref=Ref(id="r", version=1),
            consent_scope="無此項", reviewer_id="無此項", **BASE,
        )
        data.pop(field)
        with pytest.raises(ValidationError):
            Evidence(**data)


def test_ai_observation_must_declare_analysis_mode_and_source():
    with pytest.raises(ValidationError):
        _evidence(kind=EvidenceKind.ai_observation)


def test_collect_refs_walks_nested_values():
    ev = _evidence(prototype_version_ref=Ref(id="pv", version=2))
    assert {r.key() for r in collect_refs(ev)} == {"q@1", "r@1", "pv@2"}
