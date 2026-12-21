import threading

import pytest
from pydantic import ValidationError

from insightdock.core.contracts import PrototypeVersion, Ref, Round, TestPlan
from insightdock.core.errors import (
    NotFound,
    ReferenceNotFound,
    StaleVersion,
    ValidationFailed,
    VersionConflict,
)


def test_create_v1_sets_envelope(env, two_projects):
    pid = two_projects["甲"]
    pv, reused = env.core.objects.create_v1(
        "alice", PrototypeVersion, pid, "pv-1", label="v1", url="https://demo.example/app"
    )
    assert not reused
    assert (pv.version, pv.prev_version, pv.project_id, pv.created_by) == (1, None, pid, "alice")


def test_new_version_keeps_previous_unchanged(env, two_projects):
    pid = two_projects["甲"]
    v1, _ = env.core.objects.create_v1("alice", TestPlan, pid, "plan-1", target_segment="新手")
    v2 = env.core.objects.new_version(
        "alice", pid, v1.id, expected_prev_version=1, target_segment="新手與老手"
    )
    assert (v2.version, v2.prev_version) == (2, 1)
    assert env.core.objects.get("alice", pid, v1.id, 1).target_segment == "新手"


def test_every_save_is_a_new_version_even_if_content_is_identical(env, two_projects):
    pid = two_projects["甲"]
    v1, _ = env.core.objects.create_v1("alice", TestPlan, pid, "plan-1", target_segment="新手")
    v2 = env.core.objects.new_version("alice", pid, v1.id, 1, target_segment="新手")
    assert v2.version == 2  # PM 決定：相同內容也產生新版


def test_stale_expected_prev_version_is_rejected(env, two_projects):
    pid = two_projects["甲"]
    v1, _ = env.core.objects.create_v1("alice", TestPlan, pid, "plan-1")
    env.core.objects.new_version("alice", pid, v1.id, 1, target_segment="A")
    with pytest.raises(StaleVersion):
        env.core.objects.new_version("bob", pid, v1.id, 1, target_segment="B")


def test_objects_are_immutable(env, two_projects):
    v1, _ = env.core.objects.create_v1("alice", Round, two_projects["甲"], "r", round_no=1)
    with pytest.raises(ValidationError):
        v1.round_no = 2  # type: ignore[misc]


def test_same_creation_key_returns_existing_and_different_content_conflicts(env, two_projects):
    pid = two_projects["甲"]
    a, r1 = env.core.objects.create_v1("alice", Round, pid, "k", round_no=1)
    b, r2 = env.core.objects.create_v1("alice", Round, pid, "k", round_no=1)
    assert (r1, r2, a.id == b.id) == (False, True, True)
    with pytest.raises(VersionConflict):
        env.core.objects.create_v1("alice", Round, pid, "k", round_no=2)


def test_concurrent_duplicate_creates_store_one_object(env, two_projects):
    pid = two_projects["甲"]
    results = []

    def go():
        results.append(env.core.objects.create_v1("alice", Round, pid, "dup", round_no=1))

    threads = [threading.Thread(target=go) for _ in range(8)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert len({obj.id for obj, _ in results}) == 1
    assert sum(1 for _, reused in results if not reused) == 1
    assert len(env.repo.list_latest(pid, "round")) == 1


def test_dangling_reference_is_rejected(env, two_projects):
    with pytest.raises(ReferenceNotFound):
        env.core.objects.create_v1(
            "alice", Round, two_projects["甲"], "r", round_no=1,
            prototype_version_ref=Ref(id="nope", version=1),
        )


def test_reference_to_another_projects_object_is_rejected(env, two_projects):
    other, _ = env.core.objects.create_v1("carol", Round, two_projects["乙"], "r", round_no=1)
    with pytest.raises(ReferenceNotFound):
        env.core.objects.create_v1(
            "alice", Round, two_projects["甲"], "r2", round_no=1,
            prototype_version_ref=other.ref,
        )


def test_validation_failure_lists_all_bad_fields(env, two_projects):
    with pytest.raises(ValidationFailed) as exc:
        env.core.objects.create_v1("alice", PrototypeVersion, two_projects["甲"], "pv")
    assert exc.value.param == ["label", "url"]


def test_get_unknown_object_is_not_found(env, two_projects):
    with pytest.raises(NotFound):
        env.core.objects.get("alice", two_projects["甲"], "missing")


def test_list_latest_returns_latest_versions_and_list_versions_returns_all(env, two_projects):
    pid = two_projects["甲"]
    v1, _ = env.core.objects.create_v1("alice", TestPlan, pid, "p")
    env.core.objects.new_version("alice", pid, v1.id, 1, target_segment="x")
    latest = env.core.objects.list_latest("alice", pid, "test_plan")
    assert [o.version for o in latest] == [2]
    assert [o.version for o in env.core.objects.list_versions("alice", pid, v1.id)] == [2, 1]
