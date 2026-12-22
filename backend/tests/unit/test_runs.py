import threading

import pytest

from insightdock.core.contracts import Round, RunStatus, TaskType
from insightdock.core.errors import InvalidState, NotFound, ReferenceNotFound, ValidationFailed
from insightdock.core.runs import transition

from ..support import make_human_evidence, make_issue, make_round, onprem_analysis_handler


def _input(env, pid):
    return make_human_evidence(
        env, "alice", pid, key="ev-1", round_ref=make_round(env, "alice", pid),
        question_ref=make_issue(env, "alice", pid),
    ).ref


def test_create_run_accepts_immediately_with_status_and_progress(env, two_projects):
    pid = two_projects["甲"]
    run, reused = env.core.runs.create_run("alice", pid, TaskType.onprem_analysis, [_input(env, pid)])
    assert (reused, run.status, run.progress) == (False, RunStatus.RUNNING, "已受理，排隊中")
    assert env.core.runs.get_run("bob", run.run_id).run_id == run.run_id  # 同專案成員可查


def test_same_conditions_return_same_run(env, two_projects):
    pid = two_projects["甲"]
    ref = _input(env, pid)
    r1, _ = env.core.runs.create_run("alice", pid, TaskType.onprem_analysis, [ref])
    r2, again = env.core.runs.create_run("bob", pid, TaskType.onprem_analysis, [ref])
    assert (again, r1.run_id == r2.run_id) == (True, True)
    assert len(env.core.runs.list_runs("alice", pid, TaskType.onprem_analysis)) == 1


def test_concurrent_duplicate_submit_creates_one_run(env, two_projects):
    pid = two_projects["甲"]
    ref = _input(env, pid)
    out = []

    def go():
        out.append(env.core.runs.create_run("alice", pid, TaskType.onprem_analysis, [ref]))

    ts = [threading.Thread(target=go) for _ in range(8)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert len({r.run_id for r, _ in out}) == 1
    assert sum(1 for _, reused in out if not reused) == 1
    assert env.queue.dequeue() is not None and env.queue.dequeue() is None  # 只排一次


def test_worker_redelivery_does_not_produce_second_result(env, two_projects):
    pid = two_projects["甲"]
    run, _ = env.core.runs.create_run("alice", pid, TaskType.onprem_analysis, [_input(env, pid)])
    handlers = {TaskType.onprem_analysis: onprem_analysis_handler(env)}
    done = env.core.runs.execute_next(handlers)
    env.queue.requeue(run.run_id)  # 重投
    env.core.runs.execute_next(handlers)
    assert done.status == RunStatus.DONE
    assert len(env.repo.list_latest(pid, "evidence")) == 2  # 輸入 1 + 結果 1
    assert len(env.repo.list_model_calls(run_id=run.run_id)) == 1


def test_failed_handler_yields_error_with_reason(env, two_projects):
    pid = two_projects["甲"]
    run, _ = env.core.runs.create_run("alice", pid, TaskType.precheck, [_input(env, pid)])

    def boom(ctx):
        raise RuntimeError("逾時")

    result = env.core.runs.execute_next({TaskType.precheck: boom})
    assert result.status == RunStatus.ERROR and result.error_reason
    assert env.core.runs.get_run("alice", run.run_id).error_reason


def test_create_run_validates_inputs(env, two_projects):
    pid = two_projects["甲"]
    with pytest.raises(ValidationFailed):
        env.core.runs.create_run("alice", pid, TaskType.precheck, [])
    from insightdock.core.contracts import Ref
    with pytest.raises(ReferenceNotFound):
        env.core.runs.create_run("alice", pid, TaskType.precheck, [Ref(id="x", version=1)])


def test_other_project_member_cannot_read_run(env, two_projects):
    pid = two_projects["甲"]
    run, _ = env.core.runs.create_run("alice", pid, TaskType.onprem_analysis, [_input(env, pid)])
    with pytest.raises(NotFound):
        env.core.runs.get_run("carol", run.run_id)
    with pytest.raises(NotFound):
        env.core.runs.get_run("carol", "run_missing")  # 與不存在回應相同


def test_transition_table_and_error_needs_reason(env, two_projects):
    pid = two_projects["甲"]
    run, _ = env.core.runs.create_run("alice", pid, TaskType.precheck, [_input(env, pid)])
    done = transition(run, RunStatus.DONE, result_refs=[_input(env, pid)])
    with pytest.raises(InvalidState):
        transition(done, RunStatus.RUNNING)
    with pytest.raises(ValueError):
        transition(run, RunStatus.ERROR)  # 沒原因
    with pytest.raises(ValueError):
        transition(run, RunStatus.PARTIAL)  # 沒未達項
    with pytest.raises(ValueError):
        transition(run, RunStatus.DONE)  # DONE 至少一筆 result_refs（ADR-004 A.7）
    partial = transition(
        run, RunStatus.PARTIAL, partial_reasons=["樣本不足"], result_refs=[_input(env, pid)]
    )
    assert partial.status == RunStatus.PARTIAL


def test_awaiting_human_needs_target_ref_and_fallback_defaults_to_none(env, two_projects):
    pid = two_projects["甲"]
    ref = _input(env, pid)
    run, _ = env.core.runs.create_run("alice", pid, TaskType.precheck, [ref])
    assert run.fallback.value == "none"
    with pytest.raises(ValueError):
        transition(run, RunStatus.AWAITING_HUMAN)
    waiting = transition(run, RunStatus.AWAITING_HUMAN, awaiting_target_ref=ref)
    assert waiting.awaiting_target_ref == ref


def test_round_object_is_usable_as_input(env, two_projects):
    pid = two_projects["甲"]
    rnd, _ = env.core.objects.create_v1("alice", Round, pid, "r", round_no=1)
    run, _ = env.core.runs.create_run("alice", pid, TaskType.precheck, [rnd.ref])
    assert run.input_refs == [rnd.ref]
