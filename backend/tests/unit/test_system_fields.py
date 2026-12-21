"""T43-A：system_fields 的強制與 computed 入口；system_version 只給 core 內部。"""

import pathlib

import pytest

from insightdock.core.contracts import (
    Evidence,
    EvidenceKind,
    ProjectPath,
    PrototypeVersion,
    ReviewFlag,
)
from insightdock.core.errors import InvalidState, StaleVersion, ValidationFailed

from ..support import make_issue, make_prototype, make_round


def _evidence_fields(env, pid, **extra):
    rnd, issue = make_round(env, "alice", pid), make_issue(env, "alice", pid)
    return {
        "kind": EvidenceKind.human_observation, "content": "觀察", "question_or_task_ref": issue,
        "round_ref": rnd, "consent_scope": "無此項", "reviewer_id": "無此項", **extra,
    }


def test_system_fields_cannot_be_written_as_ordinary_fields(env, two_projects):
    pid = two_projects["甲"]
    for field in ("usable", "retracted"):
        with pytest.raises(ValidationFailed) as exc:
            env.core.objects.create_v1(
                "alice", Evidence, pid, f"k-{field}", **_evidence_fields(env, pid, **{field: True})
            )
        assert exc.value.param == [field]


def test_computed_accepts_system_fields_and_stores_them(env, two_projects):
    pid = two_projects["甲"]
    ev, _ = env.core.objects.create_v1(
        "alice", Evidence, pid, "k", computed={"usable": True}, **_evidence_fields(env, pid)
    )
    assert ev.usable is True and ev.retracted is False


def test_computed_rejects_keys_that_are_not_system_fields(env, two_projects):
    pid = two_projects["甲"]
    with pytest.raises(ValidationFailed) as exc:
        env.core.objects.create_v1(
            "alice", Evidence, pid, "k", computed={"content": "偷改", "usable": True},
            **_evidence_fields(env, pid),
        )
    assert exc.value.param == ["content"]


def test_computed_value_counts_in_the_idempotency_content(env, two_projects):
    pid = two_projects["甲"]
    fields = _evidence_fields(env, pid)
    a, _ = env.core.objects.create_v1("alice", Evidence, pid, "same", computed={"usable": True}, **fields)
    b, reused = env.core.objects.create_v1("alice", Evidence, pid, "same", computed={"usable": True}, **fields)
    assert reused and a.id == b.id
    from insightdock.core.errors import VersionConflict

    with pytest.raises(VersionConflict):  # 同鍵、computed 不同＝不同內容
        env.core.objects.create_v1("alice", Evidence, pid, "same", computed={"usable": False}, **fields)


def test_new_version_uses_computed_for_system_fields(env, two_projects):
    pid = two_projects["甲"]
    ev, _ = env.core.objects.create_v1(
        "alice", Evidence, pid, "k", computed={"usable": False}, **_evidence_fields(env, pid)
    )
    with pytest.raises(ValidationFailed):
        env.core.objects.new_version("alice", pid, ev.id, 1, usable=True)
    new = env.core.objects.new_version("alice", pid, ev.id, 1, computed={"usable": True})
    assert (new.version, new.usable) == (2, True)


def test_project_status_is_a_system_field(env, two_projects):
    pid = two_projects["甲"]
    with pytest.raises(ValidationFailed) as exc:
        env.core.objects.new_version("alice", pid, pid, 1, status="ready")
    assert exc.value.param == ["status"]
    ready = env.core.objects.new_version("alice", pid, pid, 1, computed={"status": "ready"})
    assert ready.status.value == "ready" and ready.path == ProjectPath.zero_to_one


def test_module_results_can_carry_computed_values(env, two_projects):
    pid = two_projects["甲"]
    fields = _evidence_fields(env, pid)
    ev, _ = env.core.objects.create_v1_by_module(
        "tria", Evidence, pid, via_run="run-1", node_id="n", computed={"usable": True}, **fields
    )
    assert ev.usable is True and ev.created_by == "module:tria"


# ---- system_version：撤回等內部寫入路徑 ----
def test_system_version_can_flag_pending_review_and_retract(env, two_projects):
    pid = two_projects["甲"]
    ev, _ = env.core.objects.create_v1(
        "alice", Evidence, pid, "k", computed={"usable": True}, **_evidence_fields(env, pid)
    )
    flagged = env.core.objects.system_version(pid, ev.id, 1, retracted=True, review_flag=ReviewFlag.pending_review)
    assert (flagged.version, flagged.retracted, flagged.review_flag) == (2, True, ReviewFlag.pending_review)
    assert (flagged.created_by, flagged.created_at) == (ev.created_by, ev.created_at)  # 狀態版本不重新署名
    assert env.core.objects.get("alice", pid, ev.id, 1).retracted is False  # 前版不變


def test_system_version_only_touches_system_fields_and_checks_the_previous_version(env, two_projects):
    pid = two_projects["甲"]
    ev, _ = env.core.objects.create_v1(
        "alice", Evidence, pid, "k", computed={"usable": True}, **_evidence_fields(env, pid)
    )
    with pytest.raises(ValidationFailed):
        env.core.objects.system_version(pid, ev.id, 1, content="偷改內容")
    env.core.objects.system_version(pid, ev.id, 1, retracted=True)
    with pytest.raises(StaleVersion):
        env.core.objects.system_version(pid, ev.id, 1, retracted=False)
    rnd = make_round(env, "alice", pid, key="another")
    # 輪次內容固定，使用者不能改；但系統可以寫「狀態版本」（review_flag），內容不變
    state = env.core.objects.system_version(pid, rnd.id, 1, review_flag=ReviewFlag.pending_review)
    assert state.version == 2 and state.review_flag == ReviewFlag.pending_review
    assert state.model_dump(exclude={"version", "prev_version", "review_flag", "created_at", "created_by", "idempotency_key"}) == (
        env.core.objects.get("alice", pid, rnd.id, 1).model_dump(exclude={"version", "prev_version", "review_flag", "created_at", "created_by", "idempotency_key"})
    )
    with pytest.raises(InvalidState):  # 使用者仍然不能對輪次寫新版本
        env.core.objects.new_version("alice", pid, rnd.id, 2, round_no=9)
    with pytest.raises(ValidationFailed):  # 系統路徑也不能改內容
        env.core.objects.system_version(pid, rnd.id, 2, round_no=9)


def test_ordinary_new_version_still_cannot_set_review_flag(env, two_projects):
    pv = make_prototype(env, "alice", two_projects["甲"])
    with pytest.raises(ValidationFailed):
        env.core.objects.new_version("alice", two_projects["甲"], pv.id, 1, review_flag="pending_review")
    assert isinstance(pv, PrototypeVersion)


def test_modules_never_call_system_version():
    """system_version 不對模組開放：掃 modules 的原始碼（import-linter 管不到方法名）。"""
    root = pathlib.Path(__file__).resolve().parents[2] / "src" / "insightdock" / "modules"
    offenders = [
        str(p.relative_to(root)) for p in root.rglob("*.py") if "system_version" in p.read_text(encoding="utf-8")
    ]
    assert offenders == [], f"modules 不得呼叫 system_version：{offenders}"


# ---- retracted 只能走撤回流程（T67 架構師、T68）----
def test_retracted_cannot_be_written_through_computed_or_fields(env, two_projects):
    from insightdock.core.contracts import Evidence

    pid = two_projects["甲"]
    base = _evidence_fields(env, pid)
    for value in (True, False):
        with pytest.raises(ValidationFailed) as exc:
            env.core.objects.create_v1("alice", Evidence, pid, f"k-{value}", computed={"retracted": value}, **base)
        assert exc.value.param == ["retracted"]
    ev, _ = env.core.objects.create_v1("alice", Evidence, pid, "ok", computed={"usable": True}, **base)
    for kwargs in ({"computed": {"retracted": True}}, {"retracted": True}):
        with pytest.raises(ValidationFailed) as exc:
            env.core.objects.new_version("alice", pid, ev.id, 1, **kwargs)
        assert exc.value.param == ["retracted"]
    with pytest.raises(ValidationFailed):
        env.core.objects.create_v1_by_module(
            "tria", Evidence, pid, via_run="r", node_id="n", computed={"retracted": True}, **base
        )
    assert env.core.objects.get("alice", pid, ev.id).retracted is False  # 一個版本都沒多
    assert env.repo.list_retractions(pid) == []


def test_retraction_flow_is_the_only_way_to_set_retracted(env, two_projects):
    from insightdock.core.contracts import Evidence

    pid = two_projects["甲"]
    ev, _ = env.core.objects.create_v1(
        "alice", Evidence, pid, "ok", computed={"usable": True}, **_evidence_fields(env, pid)
    )
    record, _ = env.core.retractions.withdraw("bob", pid, ev.ref)
    assert env.core.objects.get("alice", pid, ev.id).retracted is True
    assert record.actor_id == "bob" and env.repo.list_retractions(pid) == [record]  # 有紀錄
