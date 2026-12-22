"""RedesignProposal 契約（ADR-004 附錄 A.5）。"""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from insightdock.core.contracts import OBJECT_KINDS, RedesignProposal, Ref

NOW = datetime(2026, 12, 21, tzinfo=UTC)
R = Ref(id="x", version=1)


def proposal(**over):
    base = {
        "id": "p1", "version": 1, "project_id": "p", "created_by": "alice", "created_at": NOW,
        "issue_ref": R, "evidence_ids": [R], "change_summary": "改入口",
        "expected_improvement": "完成率提高", "new_prototype_version_ref": R,
    }
    return RedesignProposal(**{**base, **over})


def test_registered_and_has_no_stored_status():
    assert OBJECT_KINDS["redesign_proposal"] is RedesignProposal
    assert "status" not in RedesignProposal.model_fields
    assert "status" not in proposal().model_dump()


def test_ai_draft_fields_do_not_belong_to_a_proposal():
    assert "origin" not in RedesignProposal.model_fields
    assert "cited_evidence_ids" not in RedesignProposal.model_fields


@pytest.mark.parametrize("field", ["change_summary", "expected_improvement"])
@pytest.mark.parametrize("blank", ["", "  "])
def test_content_must_not_be_blank(field, blank):
    with pytest.raises(ValidationError):
        proposal(**{field: blank})


def test_needs_at_least_one_evidence():
    with pytest.raises(ValidationError):
        proposal(evidence_ids=[])


def test_a_module_cannot_submit_a_proposal():
    with pytest.raises(ValidationError):
        proposal(created_by="module:reds")
