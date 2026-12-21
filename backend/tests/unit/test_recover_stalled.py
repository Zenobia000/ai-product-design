"""NFR-02：重啟後卡在 RUNNING 的 run 會被重新排入（架構師 T39 審查，ADR-006 demo 註記）。"""

from datetime import timedelta

from insightdock.core.contracts import RunStatus, TaskType

from ..support import (
    make_human_evidence,
    make_issue,
    make_round,
    onprem_analysis_handler,
)

NOW_OR_EARLIER = timedelta(seconds=0)
LONG = timedelta(days=365)


def _run(env, pid):
    src = make_human_evidence(
        env, "alice", pid, key="src", round_ref=make_round(env, "alice", pid),
        question_ref=make_issue(env, "alice", pid),
    )
    run, _ = env.core.runs.create_run("alice", pid, TaskType.onprem_analysis, [src.ref])
    return run


def test_run_whose_job_was_taken_by_a_dead_worker_is_requeued_once(env, two_projects):
    run = _run(env, two_projects["甲"])
    assert env.queue.dequeue() == run.run_id  # Worker 取走 job 後當機（run 還是 RUNNING）
    assert env.core.runs.recover_stalled(NOW_OR_EARLIER) == [run.run_id]
    assert env.core.runs.recover_stalled(NOW_OR_EARLIER) == []  # 已排入，不會重複排
    done = env.core.runs.execute_next({TaskType.onprem_analysis: onprem_analysis_handler(env)})
    assert done.run_id == run.run_id and done.status == RunStatus.DONE


def test_run_still_waiting_in_the_queue_is_left_alone(env, two_projects):
    run = _run(env, two_projects["甲"])
    assert env.core.runs.recover_stalled(NOW_OR_EARLIER) == []
    assert env.queue.pending_run_ids() == {run.run_id}


def test_recent_runs_are_not_treated_as_stalled(env, two_projects):
    run = _run(env, two_projects["甲"])
    env.queue.dequeue()
    assert env.core.runs.recover_stalled(LONG) == []  # 還沒逾時
    assert env.core.runs.recover_stalled(NOW_OR_EARLIER) == [run.run_id]


def test_finished_runs_are_never_requeued(env, two_projects):
    pid = two_projects["甲"]
    run = _run(env, pid)
    env.core.runs.execute_next({TaskType.onprem_analysis: onprem_analysis_handler(env)})
    assert env.core.runs.get_run("alice", run.run_id).status == RunStatus.DONE
    assert env.core.runs.recover_stalled(NOW_OR_EARLIER) == []


def test_requeued_run_does_not_duplicate_side_effects_or_model_calls(env, two_projects):
    pid = two_projects["甲"]
    run = _run(env, pid)
    handlers = {TaskType.onprem_analysis: onprem_analysis_handler(env)}
    env.queue.dequeue()
    env.core.runs.recover_stalled(NOW_OR_EARLIER)
    env.core.runs.execute_next(handlers)
    env.queue.requeue(run.run_id)  # 就算又被重投一次
    env.core.runs.execute_next(handlers)
    assert len(env.repo.list_model_calls(run_id=run.run_id)) == 1


def test_stall_threshold_is_configurable_and_defaults_to_five_minutes(monkeypatch):
    from insightdock import settings

    monkeypatch.delenv("INSIGHTDOCK_STALL_SECONDS", raising=False)
    assert settings.stall_after_seconds() == 300
    monkeypatch.setenv("INSIGHTDOCK_STALL_SECONDS", "42")
    assert settings.stall_after_seconds() == 42
