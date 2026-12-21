"""T32／T37 稽核項目的回歸測試。"""

import dataclasses

import pytest

from insightdock.core.container import CoreServices
from insightdock.core.contracts import (
    ApprovalStatus,
    Completeness,
    DecisionType,
    Evidence,
    ModelCallRecord,
    PrototypeVersion,
    Ref,
    Run,
    RunStatus,
    TaskType,
    TestPlan,
)
from insightdock.core.contracts.plan import PLAN_CONTENT_FIELDS, missing_plan_fields
from insightdock.core.errors import (
    ReferenceNotFound,
    StaleVersion,
    ValidationFailed,
    VersionConflict,
)

from ..support import (
    make_complete_plan,
    make_human_evidence,
    make_issue,
    make_prototype,
    make_round,
    onprem_analysis_handler,
)


# ---- T37-3／T38：核可狀態是推算值，取最新一筆 ----
def test_approved_then_rejected_reads_as_rejected(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    for key, outcome in (("a", "approved"), ("b", "rejected")):
        env.core.decisions.record_decision(
            "bob", pid, DecisionType.approval, pv.ref, outcome, idempotency_key=key
        )
    state = env.core.decisions.approval_state("alice", pid, pv.ref)
    assert state.status == ApprovalStatus.rejected and not state.approved


def test_rejected_then_approved_reads_as_approved_and_no_decision_is_pending(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    assert env.core.decisions.approval_state("alice", pid, pv.ref).status == (
        ApprovalStatus.pending_approval
    )
    for key, outcome in (("a", "rejected"), ("b", "approved")):
        env.core.decisions.record_decision(
            "bob", pid, DecisionType.approval, pv.ref, outcome, idempotency_key=key
        )
    assert env.core.decisions.approval_state("alice", pid, pv.ref).approved


def test_prototype_version_has_no_stored_approval_status():
    assert "approval_status" not in PrototypeVersion.model_fields


# ---- T37-7：模組只拿 service，不拿 repo ----
def test_core_services_do_not_expose_the_repository():
    names = {f.name for f in dataclasses.fields(CoreServices)}
    assert "repo" not in names
    assert {"objects", "decisions", "runs", "rounds", "requirements", "exports"} <= names


# ---- T37-8：resolve_as ----
def test_resolve_as_checks_type_predicate_and_project(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    assert env.core.objects.resolve_as("bob", pid, pv.ref, PrototypeVersion) == pv
    with pytest.raises(ReferenceNotFound):  # 型別不符
        env.core.objects.resolve_as("bob", pid, pv.ref, TestPlan)
    with pytest.raises(ReferenceNotFound):  # predicate 為 False
        env.core.objects.resolve_as("bob", pid, pv.ref, PrototypeVersion, lambda o: False)
    with pytest.raises(ReferenceNotFound) as exc:  # 不存在
        env.core.objects.resolve_as("bob", pid, Ref(id="nope", version=1), PrototypeVersion)
    assert exc.value.param == ["nope@1"]
    other = make_prototype(env, "carol", two_projects["乙"], key="o")
    with pytest.raises(ReferenceNotFound):  # 他案物件
        env.core.objects.resolve_as("alice", pid, other.ref, PrototypeVersion)


# ---- T37-2：new_version 不得改信封欄位 ----
# project_id 無法經 **changes 傳入：它是方法的位置參數，呼叫端會先得到 TypeError
@pytest.mark.parametrize("field", ["schema_version", "review_flag", "version", "created_by"])
def test_new_version_rejects_envelope_changes(env, two_projects, field):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    with pytest.raises(ValidationFailed) as exc:
        env.core.objects.new_version("alice", pid, pv.id, 1, **{field: "x"})
    assert field in exc.value.param


def test_sensitivity_is_a_user_settable_label(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    new = env.core.objects.new_version("alice", pid, pv.id, 1, sensitivity="sensitive")
    assert new.sensitivity.value == "sensitive"


def test_create_v1_rejects_system_fields_instead_of_crashing(env, two_projects):
    with pytest.raises(ValidationFailed) as exc:
        env.core.objects.create_v1(
            "alice", PrototypeVersion, two_projects["甲"], "k", label="v", url="u", id="mine"
        )
    assert exc.value.param == ["id"]


# ---- T37-5／M3：建立 v1 一律要帶 Idempotency-Key ----
def test_user_create_without_key_is_a_validation_error(env, two_projects):
    pid = two_projects["甲"]
    for bad in (None, ""):
        with pytest.raises(ValidationFailed) as exc:
            env.core.objects.create_v1("alice", PrototypeVersion, pid, bad, label="v", url="u")
        assert exc.value.param == ["Idempotency-Key"]
    from insightdock.core.contracts import ProjectPath

    with pytest.raises(ValidationFailed):
        env.core.projects.create_project("alice", "x", ProjectPath.zero_to_one, None)


# ---- T37-10 與重送 ----
def test_resending_the_same_save_returns_the_existing_version_not_stale(env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    first = env.core.objects.new_version("alice", pid, pv.id, 1, url="https://demo.example/v2")
    again = env.core.objects.new_version("alice", pid, pv.id, 1, url="https://demo.example/v2")
    assert again == first and env.core.objects.get("alice", pid, pv.id).version == 2
    with pytest.raises(StaleVersion):  # 內容不同＝真的過期
        env.core.objects.new_version("alice", pid, pv.id, 1, url="https://demo.example/other")
    with pytest.raises(StaleVersion):  # 別人重送同內容也不算同一個儲存
        env.core.objects.new_version("bob", pid, pv.id, 1, url="https://demo.example/v2")


def test_version_conflict_on_write_becomes_stale_version(env, two_projects, monkeypatch):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)

    def boom(obj):
        raise VersionConflict("x")

    monkeypatch.setattr(env.repo, "append_version", boom)
    with pytest.raises(StaleVersion):
        env.core.objects.new_version("alice", pid, pv.id, 1, url="https://demo.example/v2")


# ---- M4：節點層冪等，中斷重跑不再呼叫第二次模型 ----
class Crash(BaseException):
    """模擬 Worker 被殺掉（不是 Exception，execute_next 不會把它當成任務失敗）。"""


def test_rerun_after_interruption_does_not_call_the_model_twice(env, two_projects):
    pid = two_projects["甲"]
    src = make_human_evidence(
        env, "alice", pid, key="src", round_ref=make_round(env, "alice", pid),
        question_ref=make_issue(env, "alice", pid),
    )
    run, _ = env.core.runs.create_run("alice", pid, TaskType.onprem_analysis, [src.ref])
    real = onprem_analysis_handler(env)
    state = {"crash": True}

    def flaky(ctx):
        result = real(ctx)  # 結果已寫入、模型已呼叫一次
        if state["crash"]:
            state["crash"] = False
            raise Crash
        return result

    with pytest.raises(Crash):
        env.core.runs.execute_next({TaskType.onprem_analysis: flaky})
    assert env.core.runs.get_run("alice", run.run_id).status == RunStatus.RUNNING
    env.queue.requeue(run.run_id)  # 重投
    done = env.core.runs.execute_next({TaskType.onprem_analysis: flaky})
    assert done.status == RunStatus.DONE
    assert len(env.repo.list_model_calls(run_id=run.run_id)) == 1  # 沒有多呼叫一次
    results = [e for e in env.repo.list_latest(pid, "evidence") if isinstance(e, Evidence)
               and e.created_by == "module:onpr"]
    assert len(results) == 1


def test_module_results_use_the_node_layer_key_not_a_client_key(env, two_projects):
    pid = two_projects["甲"]
    src = make_human_evidence(
        env, "alice", pid, key="src", round_ref=make_round(env, "alice", pid),
        question_ref=make_issue(env, "alice", pid),
    )
    kwargs = {
        "kind": "ai_observation", "content": "c", "question_or_task_ref": src.question_or_task_ref,
        "round_ref": src.round_ref, "consent_scope": "無此項", "reviewer_id": "無此項",
        "analysis_mode": "onprem", "analysis_source": "gateway:onprem:x",
    }
    a, r1 = env.core.objects.create_v1_by_module("t", Evidence, pid, via_run="r1", node_id="n", **kwargs)
    b, r2 = env.core.objects.create_v1_by_module("t", Evidence, pid, via_run="r1", node_id="n", **kwargs)
    c, r3 = env.core.objects.create_v1_by_module("t", Evidence, pid, via_run="r1", node_id="n2", **kwargs)
    assert (r1, r2, r3) == (False, True, False) and a.id == b.id != c.id


# ---- M6：DONE 一定要有結果 ----
def test_handler_returning_no_results_makes_the_run_fail_not_crash(env, two_projects):
    pid = two_projects["甲"]
    src = make_human_evidence(
        env, "alice", pid, key="src", round_ref=make_round(env, "alice", pid),
        question_ref=make_issue(env, "alice", pid),
    )
    run, _ = env.core.runs.create_run("alice", pid, TaskType.precheck, [src.ref])
    result = env.core.runs.execute_next({TaskType.precheck: lambda ctx: []})
    assert result.status == RunStatus.ERROR and result.error_reason


# ---- H4：Run 欄位與 updated_at ----
def test_run_matches_appendix_fields_and_updated_at_moves(env, two_projects):
    assert "created_by" not in Run.model_fields and "updated_at" in Run.model_fields
    pid = two_projects["甲"]
    src = make_human_evidence(
        env, "alice", pid, key="src", round_ref=make_round(env, "alice", pid),
        question_ref=make_issue(env, "alice", pid),
    )
    run, _ = env.core.runs.create_run("alice", pid, TaskType.onprem_analysis, [src.ref])
    done = env.core.runs.execute_next({TaskType.onprem_analysis: onprem_analysis_handler(env)})
    assert done.updated_at > run.updated_at >= run.created_at


# ---- M5：completeness 驗證只有一份 ----
def test_complete_plan_requires_all_seven_fields(env, two_projects):
    pid = two_projects["甲"]
    with pytest.raises(ValidationFailed):
        env.core.objects.create_v1(
            "alice", TestPlan, pid, "p", target_segment="新手", completeness=Completeness.complete
        )
    pv = make_prototype(env, "alice", pid)
    plan = make_complete_plan(env, "alice", pid, pv)
    assert plan.completeness == Completeness.complete


def test_missing_plan_fields_semantics():
    assert missing_plan_fields({}) == list(PLAN_CONTENT_FIELDS)
    values = dict.fromkeys(PLAN_CONTENT_FIELDS, "x")
    values["core_tasks"] = ["  ", ""]  # 清單全空白
    values["success_criteria"] = "   "  # 僅空白
    assert missing_plan_fields(values) == ["core_tasks", "success_criteria"]


def test_dropping_a_field_on_a_complete_plan_requires_recomputing_completeness(env, two_projects):
    pid = two_projects["甲"]
    plan = make_complete_plan(env, "alice", pid, make_prototype(env, "alice", pid))
    with pytest.raises(ValidationFailed):  # 模組要自己重算 completeness 再傳進來
        env.core.objects.new_version("alice", pid, plan.id, 1, retest_threshold="")
    ok = env.core.objects.new_version(
        "alice", pid, plan.id, 1, retest_threshold="", completeness=Completeness.incomplete
    )
    assert ok.completeness == Completeness.incomplete


def test_model_call_record_still_has_no_content_fields():
    assert not {"prompt", "text", "content"} & set(ModelCallRecord.model_fields)
