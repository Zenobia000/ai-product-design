import itertools

import pytest

from insightdock.core.contracts import ProjectPath, Round
from insightdock.core.errors import InvalidState, ReferenceNotFound, ValidationFailed

from ..support import make_complete_plan, make_prototype

_n = itertools.count(1)


def _round(env, user, pid, no, **kw):
    kw.setdefault("idempotency_key", f"round-key-{next(_n)}")
    return env.core.rounds.create_round(user, pid, no, **kw)


def test_round_pins_the_plan_version_and_later_edits_do_not_touch_it(env, two_projects):
    pid = two_projects["甲"]
    plan = make_complete_plan(env, "alice", pid, make_prototype(env, "alice", pid))
    rnd, _ = _round(env, "alice", pid, 1, test_plan_ref=plan.ref)
    plan_v2 = env.core.objects.new_version("alice", pid, plan.id, 1, sample_criteria="10 人")
    assert (plan_v2.version, plan_v2.sample_criteria) == (2, "10 人")
    pinned = env.core.objects.resolve("alice", pid, rnd.test_plan_ref)
    assert (pinned.version, pinned.sample_criteria) == (1, "5 人")  # 第一輪內容不變


def test_one_to_hundred_round_requires_a_plan_version(env, two_projects):
    with pytest.raises(ValidationFailed) as exc:
        _round(env, "carol", two_projects["乙"], 1)
    assert exc.value.param == ["test_plan_ref"]


def test_zero_to_one_round_may_have_no_plan(env, two_projects):
    rnd, _ = _round(env, "alice", two_projects["甲"], 1)
    assert rnd.test_plan_ref is None


def test_plan_ref_must_point_at_a_test_plan(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    with pytest.raises(ReferenceNotFound):
        _round(env, "alice", pid, 1, test_plan_ref=pv.ref)


def test_dangling_plan_ref_is_rejected(env, two_projects):
    from insightdock.core.contracts import Ref

    with pytest.raises(ReferenceNotFound):
        _round(env, "alice", two_projects["甲"], 1, test_plan_ref=Ref(id="x", version=1))


def test_round_numbers_are_unique_per_project(env, two_projects):
    pid = two_projects["甲"]
    _round(env, "alice", pid, 1)
    with pytest.raises(ValidationFailed) as exc:
        _round(env, "alice", pid, 1)
    assert exc.value.param == ["round_no"]
    _round(env, "alice", pid, 2)


def test_same_creation_key_returns_the_same_round(env, two_projects):
    pid = two_projects["甲"]
    a, _ = _round(env, "alice", pid, 1, idempotency_key="k")
    b, reused = _round(env, "alice", pid, 1, idempotency_key="k")
    assert reused and a.id == b.id


def test_a_started_round_is_fixed(env, two_projects):
    pid = two_projects["甲"]
    rnd, _ = _round(env, "alice", pid, 1)
    with pytest.raises(InvalidState):
        env.core.objects.new_version("alice", pid, rnd.id, 1, round_no=2)
    assert isinstance(env.core.objects.get("alice", pid, rnd.id), Round)


def test_project_path_is_what_decides_the_plan_requirement(env, two_projects):
    assert env.core.projects.list_projects("carol")[0].path == ProjectPath.one_to_hundred
