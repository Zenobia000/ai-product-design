"""H1 回歸：別人拿到我的 Idempotency-Key 也不能讀到我的結果（先驗成員、鍵作用域含操作者）。"""

import pytest

from insightdock.core.contracts import (
    DecisionType,
    ExportFormat,
    ExportOutcome,
    PrototypeVersion,
    Round,
)
from insightdock.core.errors import NotFound, ReferenceNotFound, VersionConflict

from ..support import make_prototype


def _export(env, user, pid, ref, key="shared", fmt=ExportFormat.csv):
    return env.core.exports.request_export(user, pid, ref, fmt, key)


def test_a_non_member_with_a_members_key_gets_not_found_and_a_denied_record(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    mine, _ = _export(env, "alice", pid, pv.ref)
    assert mine.outcome == ExportOutcome.success
    with pytest.raises(NotFound):
        _export(env, "carol", pid, pv.ref)  # 同一把鍵、他案成員
    records = {(r.actor_id, r.outcome.value) for r in env.repo.list_exports(pid)}
    assert records == {("alice", "success"), ("carol", "denied")}  # 留了 carol 的 denied，沒拿到 alice 的
    denied = next(r for r in env.repo.list_exports(pid) if r.actor_id == "carol")
    assert denied.reason == "not_member"
    # carol 重送也一樣，不會因為「已有紀錄」而變成成功
    with pytest.raises(NotFound):
        _export(env, "carol", pid, pv.ref)
    assert len([r for r in env.repo.list_exports(pid) if r.actor_id == "carol"]) == 1


def test_b_same_member_same_key_different_content_is_a_version_conflict(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    _export(env, "alice", pid, pv.ref, fmt=ExportFormat.csv)
    with pytest.raises(VersionConflict):
        _export(env, "alice", pid, pv.ref, fmt=ExportFormat.markdown)  # 換 format
    other = make_prototype(env, "alice", pid, key="pv2")
    with pytest.raises(VersionConflict):
        _export(env, "alice", pid, other.ref)  # 換對象
    assert len(env.repo.list_exports(pid)) == 1


def test_c_same_member_same_key_same_content_returns_the_original_record(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    first, reused1 = _export(env, "alice", pid, pv.ref)
    again, reused2 = _export(env, "alice", pid, pv.ref)
    assert (reused1, reused2) == (False, True) and again == first
    assert len(env.repo.list_exports(pid)) == 1


def test_two_members_may_use_the_same_key_independently(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    a, _ = _export(env, "alice", pid, pv.ref)
    b, reused = _export(env, "bob", pid, pv.ref)
    assert not reused and a.actor_id == "alice" and b.actor_id == "bob"


def test_member_exporting_a_missing_target_is_recorded_as_denied(env, two_projects):
    from insightdock.core.contracts import Ref

    pid = two_projects["甲"]
    with pytest.raises(ReferenceNotFound):
        _export(env, "alice", pid, Ref(id="nope", version=1), key="k")
    (rec,) = env.repo.list_exports(pid)
    assert (rec.actor_id, rec.outcome, rec.reason) == (
        "alice", ExportOutcome.denied, "reference_not_found",
    )


# ---- 其他「建立」操作：先驗成員再碰冪等，別人用我的鍵也拿不到我的物件 ----
def test_create_v1_with_a_shared_key_never_leaks_across_projects(env, two_projects):
    mine, _ = env.core.objects.create_v1(
        "alice", PrototypeVersion, two_projects["甲"], "shared", label="v", url="u"
    )
    with pytest.raises(NotFound):  # carol 不是專案甲成員：不會拿到 alice 的物件
        env.core.objects.create_v1(
            "carol", PrototypeVersion, two_projects["甲"], "shared", label="v", url="u"
        )
    theirs, reused = env.core.objects.create_v1(  # 在自己專案用同一把鍵＝另一個物件
        "carol", PrototypeVersion, two_projects["乙"], "shared", label="v", url="u"
    )
    assert not reused and theirs.id != mine.id and theirs.project_id == two_projects["乙"]


def test_record_decision_and_create_round_check_membership_before_the_key(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    env.core.decisions.record_decision(
        "bob", pid, DecisionType.approval, pv.ref, "approved", idempotency_key="shared"
    )
    env.core.rounds.create_round("alice", pid, 1, idempotency_key="shared-round")
    with pytest.raises(NotFound):
        env.core.decisions.record_decision(
            "carol", pid, DecisionType.approval, pv.ref, "approved", idempotency_key="shared"
        )
    with pytest.raises(NotFound):
        env.core.rounds.create_round("carol", pid, 1, idempotency_key="shared-round")
    assert len(env.core.decisions.list_decisions("alice", pid)) == 1
    assert len(env.repo.list_latest(pid, Round.object_kind)) == 1


def test_create_project_key_is_scoped_to_the_caller(env):
    from insightdock.core.contracts import ProjectPath

    a, _ = env.core.projects.create_project("alice", "A", ProjectPath.zero_to_one, "same")
    b, reused = env.core.projects.create_project("carol", "A", ProjectPath.zero_to_one, "same")
    assert not reused and a.id != b.id  # 不同人用同一把鍵＝各自的專案
    assert [p.id for p in env.core.projects.list_projects("carol")] == [b.id]
