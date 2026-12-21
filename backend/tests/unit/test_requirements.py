import pytest
from pydantic import ValidationError

from insightdock.core.contracts import (
    DecisionType,
    Deliverable,
    DocType,
    Issue,
    IssueOrigin,
    Ref,
    RequirementItem,
)
from insightdock.core.errors import ReferenceNotFound, StaleVersion, ValidationFailed

from ..support import (
    make_adoption,
    make_prototype,
    make_requirements_deliverable,
    make_supported_issue,
)


def _setup(env, pid):
    pv = make_prototype(env, "alice", pid)
    issue, ev = make_supported_issue(env, "alice", pid, pv)
    adoption = make_adoption(env, "alice", pid, pv.ref, ev.ref)
    deliverable = make_requirements_deliverable(env, "alice", pid, issue.ref, adoption.ref)
    return pv, issue, ev, adoption, deliverable


def test_requirement_item_cannot_be_formal_without_evidence_and_decision():
    ref = Ref(id="i", version=1)
    with pytest.raises(ValidationError):
        RequirementItem(item_id="R", issue_ref=ref, is_formal=True)
    with pytest.raises(ValidationError):
        RequirementItem(item_id="R", issue_ref=ref, evidence_ids=[ref], is_formal=True)
    assert RequirementItem(item_id="R", issue_ref=ref).missing_for_formal() == [
        "evidence_ids", "decision_ref",
    ]


def test_requirements_doc_needs_items_and_unique_item_ids(env, two_projects):
    pid = two_projects["甲"]
    pv, issue, ev, adoption, _ = _setup(env, pid)
    with pytest.raises(ValidationFailed):
        env.core.objects.create_v1(
            "alice", Deliverable, pid, "empty", doc_type=DocType.requirements,
            source_decision_ref=adoption.ref, body="x", requirements=[],
        )
    item = RequirementItem(item_id="R1", issue_ref=issue.ref)
    with pytest.raises(ValidationFailed):
        env.core.objects.create_v1(
            "alice", Deliverable, pid, "dup", doc_type=DocType.requirements,
            source_decision_ref=adoption.ref, body="x", requirements=[item, item],
        )


def test_missing_items_are_listed_and_requirement_stays_draft(env, two_projects):
    pid = two_projects["甲"]
    _, _, ev, _, deliverable = _setup(env, pid)
    with pytest.raises(ValidationFailed) as exc:
        env.core.requirements.mark_official("alice", pid, deliverable.id, 1, "R1", [], None)
    assert exc.value.param == ["evidence_ids", "decision_ref"]
    with pytest.raises(ValidationFailed) as exc2:
        env.core.requirements.mark_official("alice", pid, deliverable.id, 1, "R1", [ev.ref], None)
    assert exc2.value.param == ["decision_ref"]
    latest = env.core.objects.get("alice", pid, deliverable.id)
    assert latest.version == 1 and not any(r.is_formal for r in latest.requirements)


def test_marking_official_writes_a_new_version_and_traces_all_four(env, two_projects):
    pid = two_projects["甲"]
    pv, issue, ev, adoption, deliverable = _setup(env, pid)
    review, _ = env.core.decisions.record_decision(
        "alice", pid, DecisionType.deliverable_review, deliverable.ref, "reviewed",
        idempotency_key="rev-1",
    )
    new = env.core.requirements.mark_official(
        "alice", pid, deliverable.id, 1, "R1", [ev.ref], review.ref
    )
    assert new.version == 2
    assert not env.core.objects.get("alice", pid, deliverable.id, 1).requirements[0].is_formal
    trace = env.core.requirements.trace("bob", pid, new.ref, "R1")
    assert trace.issue.id == issue.id and trace.prototype_version.ref == pv.ref
    assert [e.id for e in trace.evidence] == [ev.id] and trace.decision.id == review.id
    assert trace.broken == []
    # R2 沒標正式，仍是草稿
    assert not next(r for r in new.requirements if r.item_id == "R2").is_formal


def test_broken_chain_is_reported_not_hidden(env, two_projects):
    pid = two_projects["甲"]
    pv, issue, ev, adoption, _ = _setup(env, pid)
    no_version_issue, _ = env.core.objects.create_v1(
        "alice", Issue, pid, "i2", title="另一個問題", origin=IssueOrigin.human,
        round_ref=issue.round_ref,
    )
    d = make_requirements_deliverable(
        env, "alice", pid, no_version_issue.ref, adoption.ref, item_ids=("R9",), key="deliv-2"
    )
    trace = env.core.requirements.trace("alice", pid, d.ref, "R9")
    assert "version" in trace.broken and "evidence" in trace.broken and "decision" in trace.broken


def test_mark_official_rejects_stale_deliverable_and_dangling_refs(env, two_projects):
    pid = two_projects["甲"]
    _, _, ev, adoption, deliverable = _setup(env, pid)
    env.core.objects.new_version("alice", pid, deliverable.id, 1, body="改過")
    with pytest.raises(StaleVersion):
        env.core.requirements.mark_official(
            "alice", pid, deliverable.id, 1, "R1", [ev.ref], adoption.ref
        )
    with pytest.raises(ReferenceNotFound):
        env.core.requirements.mark_official(
            "alice", pid, deliverable.id, 2, "R1", [Ref(id="no", version=1)], adoption.ref
        )
