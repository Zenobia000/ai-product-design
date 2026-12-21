import itertools

import pytest

from insightdock.core.contracts import DecisionType
from insightdock.core.errors import (
    InvalidState,
    ReferenceNotFound,
    StaleVersion,
    ValidationFailed,
)

from ..support import make_prototype

_keys = itertools.count(1)


def _approve(env, user, pid, target, key=None, outcome="approved"):
    return env.core.decisions.record_decision(
        user, pid, DecisionType.approval, target, outcome,
        idempotency_key=key or f"auto-{next(_keys)}",
    )


def test_decision_records_actor_time_target_and_outcome(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    decision, _ = _approve(env, "bob", pid, pv.ref)
    got = env.core.objects.get("alice", pid, decision.id)
    assert (got.decided_by, got.target_ref, got.outcome) == ("bob", pv.ref, "approved")
    assert got.decided_at is not None
    assert env.core.decisions.list_decisions("alice", pid, pv.id)[0].id == decision.id


def test_decided_by_comes_from_the_caller_not_from_payload(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    decision, _ = _approve(env, "bob", pid, pv.ref)
    assert decision.decided_by == decision.created_by == "bob"


def test_approval_applies_only_to_the_approved_version(env, two_projects):
    pid = two_projects["甲"]
    v1 = make_prototype(env, "alice", pid)
    _approve(env, "bob", pid, v1.ref)
    v2 = env.core.objects.new_version("alice", pid, v1.id, 1, url="https://demo.example/v2")
    assert env.core.decisions.approval_state("alice", pid, v1.ref).approved
    assert not env.core.decisions.approval_state("alice", pid, v2.ref).approved  # 新版待核可
    with pytest.raises(StaleVersion):
        _approve(env, "bob", pid, v1.ref)  # 對舊版核可被拒
    assert env.core.decisions.approval_state("alice", pid, v1.ref).approved  # 舊版核可紀錄仍可查
    _approve(env, "bob", pid, v2.ref)
    assert env.core.decisions.approval_state("alice", pid, v2.ref).approved


def test_rejected_stale_approval_writes_nothing(env, two_projects):
    pid = two_projects["甲"]
    v1 = make_prototype(env, "alice", pid)
    env.core.objects.new_version("alice", pid, v1.id, 1, url="https://demo.example/v2")
    before = len(env.core.decisions.list_decisions("alice", pid))
    with pytest.raises(StaleVersion):
        _approve(env, "bob", pid, v1.ref)
    assert len(env.core.decisions.list_decisions("alice", pid)) == before


def test_rejected_outcome_is_not_an_approval(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    _approve(env, "bob", pid, pv.ref, outcome="rejected")
    assert not env.core.decisions.approval_state("alice", pid, pv.ref).approved


def test_changing_your_mind_adds_a_new_decision_and_keeps_the_old_one(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    first, _ = _approve(env, "bob", pid, pv.ref, key="d1")
    second, _ = _approve(env, "bob", pid, pv.ref, key="d2", outcome="rejected")  # 改判
    assert first.id != second.id
    assert len(env.core.decisions.list_decisions("alice", pid, pv.id)) == 2
    assert env.core.objects.get("alice", pid, first.id).outcome == "approved"  # 前筆不改


def test_same_creation_key_does_not_create_a_second_decision(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    a, r1 = _approve(env, "bob", pid, pv.ref, key="same")
    b, r2 = _approve(env, "bob", pid, pv.ref, key="same")
    assert (r1, r2, a.id == b.id) == (False, True, True)


def test_outcome_must_belong_to_the_decision_type(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    with pytest.raises(ValidationFailed):
        env.core.decisions.record_decision(
            "bob", pid, DecisionType.approval, pv.ref, "adopt", idempotency_key="x1"
        )
    with pytest.raises(ValidationFailed):  # direction 須有理由與證據
        env.core.decisions.record_decision(
            "bob", pid, DecisionType.direction, pv.ref, "proceed", idempotency_key="x2"
        )


def test_decision_target_must_exist_in_the_project(env, two_projects):
    other = make_prototype(env, "carol", two_projects["乙"], key="other")
    with pytest.raises(ReferenceNotFound):
        _approve(env, "bob", two_projects["甲"], other.ref)  # 他案物件


def test_decisions_are_fixed_once_written(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    decision, _ = _approve(env, "bob", pid, pv.ref)
    with pytest.raises(InvalidState):
        env.core.objects.new_version("bob", pid, decision.id, 1, outcome="rejected")
