import pytest

from insightdock.core.contracts import ProjectPath, Round
from insightdock.core.errors import NotFound, PermissionDenied


def test_non_member_cannot_read_write_or_see_existence(env, two_projects):
    pid = two_projects["甲"]
    with pytest.raises(NotFound):
        env.core.objects.get("carol", pid, "anything")
    with pytest.raises(NotFound):
        env.core.objects.create_v1("carol", Round, pid, "k", round_no=1)
    with pytest.raises(NotFound):  # 專案不存在與他案回應相同
        env.core.access.require_member("alice", "project_does_not_exist")


def test_same_project_members_can_both_read_and_write(env, two_projects):
    pid = two_projects["甲"]
    obj, _ = env.core.objects.create_v1("alice", Round, pid, "k", round_no=1)
    assert env.core.objects.get("bob", pid, obj.id).id == obj.id
    env.core.objects.create_v1("bob", Round, pid, "k2", round_no=2)


def test_export_requires_authorization_separate_from_membership(env, two_projects):
    pid = two_projects["甲"]
    env.core.access.require_export("alice", pid)
    with pytest.raises(PermissionDenied):
        env.core.access.require_export("bob", pid)
    with pytest.raises(NotFound):
        env.core.access.require_export("carol", pid)


def test_project_list_only_shows_own_projects(env, two_projects):
    assert [p.name for p in env.core.projects.list_projects("alice")] == ["專案甲"]
    assert [p.name for p in env.core.projects.list_projects("carol")] == ["專案乙"]
    assert env.core.projects.list_projects("mallory") == []


def test_create_project_is_idempotent_per_user_and_key(env):
    a, r1 = env.core.projects.create_project("alice", "X", ProjectPath.zero_to_one, "same")
    b, r2 = env.core.projects.create_project("alice", "X", ProjectPath.zero_to_one, "same")
    assert (r1, r2, a.id == b.id) == (False, True, True)
    assert len(env.core.projects.list_projects("alice")) == 1
