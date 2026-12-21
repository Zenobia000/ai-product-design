"""FR-CORE-14：人工把關點暫停與恢復。"""

import pytest

from insightdock.core.contracts import DecisionType, Evidence, EvidenceKind, RunStatus, TaskType
from insightdock.core.errors import InvalidState, NotFound, StaleVersion, ValidationFailed
from insightdock.core.idempotency import node_key
from insightdock.core.runs import AwaitHuman

from ..support import make_human_evidence, make_issue, make_prototype, make_round


@pytest.fixture
def gate(env, two_projects):
    pid = two_projects["甲"]
    rnd, issue = make_round(env, "alice", pid), make_issue(env, "alice", pid)
    src = make_human_evidence(env, "alice", pid, key="src", round_ref=rnd, question_ref=issue)
    target = make_prototype(env, "alice", pid)
    trace: list[str] = []

    def handler(ctx):
        run = ctx.run
        # 把關點前的有副作用節點：恢復時會重跑，但靠節點層冪等鍵不會重複產生結果
        env.core.objects.create_v1_by_module(
            "demo", Evidence, run.project_id, node_key(run.run_id, "pre-gate"),
            kind=EvidenceKind.human_observation, content="把關前的結果",
            question_or_task_ref=src.question_or_task_ref, round_ref=src.round_ref,
            consent_scope="無此項", reviewer_id="無此項",
        )
        trace.append("pre")
        if run.resume_decision_ref is None:
            raise AwaitHuman(target.ref)
        trace.append("post")  # 把關點之後的步驟
        return [src.ref]

    run, _ = env.core.runs.create_run("alice", pid, TaskType.precheck, [src.ref])
    handlers = {TaskType.precheck: handler}
    return env, pid, run, target, handlers, trace


def test_run_pauses_at_the_gate_and_nothing_after_it_runs(gate):
    env, pid, run, target, handlers, trace = gate
    paused = env.core.runs.execute_next(handlers)
    assert paused.status == RunStatus.AWAITING_HUMAN
    assert paused.awaiting_target_ref == target.ref
    assert trace == ["pre"]  # 未核可前，後續步驟不執行
    assert env.core.runs.get_run("bob", run.run_id).status == RunStatus.AWAITING_HUMAN
    assert env.core.runs.execute_next(handlers) is None  # 佇列沒東西，也不會自己往下走


def test_approval_resumes_and_side_effect_node_is_not_duplicated(gate):
    env, pid, run, target, handlers, trace = gate
    env.core.runs.execute_next(handlers)
    decision, _ = env.core.decisions.record_decision(
        "bob", pid, DecisionType.approval, target.ref, "approved", idempotency_key="ok"
    )
    resumed = env.core.runs.resume_run("bob", run.run_id, decision.ref)
    assert resumed.status == RunStatus.RUNNING and resumed.resume_decision_ref == decision.ref
    assert resumed.awaiting_target_ref is None
    done = env.core.runs.execute_next(handlers)
    assert done.status == RunStatus.DONE and trace == ["pre", "pre", "post"]
    pre_results = [
        e for e in env.repo.list_latest(pid, "evidence") if e.content == "把關前的結果"
    ]
    assert len(pre_results) == 1  # 重跑的節點沒有產生第二份
    assert decision.decided_by == "bob" and decision.decided_at  # 核可者與時間被記錄


def test_rejected_or_wrong_target_decisions_do_not_resume(gate):
    env, pid, run, target, handlers, _ = gate
    env.core.runs.execute_next(handlers)
    rejected, _ = env.core.decisions.record_decision(
        "bob", pid, DecisionType.approval, target.ref, "rejected", idempotency_key="no"
    )
    with pytest.raises(InvalidState):
        env.core.runs.resume_run("bob", run.run_id, rejected.ref)
    other = make_prototype(env, "alice", pid, key="other")
    wrong, _ = env.core.decisions.record_decision(
        "bob", pid, DecisionType.approval, other.ref, "approved", idempotency_key="wrong"
    )
    with pytest.raises(ValidationFailed):
        env.core.runs.resume_run("bob", run.run_id, wrong.ref)
    assert env.core.runs.get_run("bob", run.run_id).status == RunStatus.AWAITING_HUMAN


def test_approval_of_a_superseded_version_cannot_release_the_gate(gate):
    env, pid, run, target, handlers, _ = gate
    env.core.runs.execute_next(handlers)
    env.core.objects.new_version("alice", pid, target.id, 1, url="https://demo.example/v2")
    with pytest.raises(StaleVersion):
        env.core.decisions.record_decision(
            "bob", pid, DecisionType.approval, target.ref, "approved"
        )


def test_resume_requires_awaiting_state_and_membership(gate):
    env, pid, run, target, handlers, _ = gate
    decision, _ = env.core.decisions.record_decision(
        "bob", pid, DecisionType.approval, target.ref, "approved", idempotency_key="k"
    )
    with pytest.raises(InvalidState):  # run 還在 RUNNING
        env.core.runs.resume_run("bob", run.run_id, decision.ref)
    env.core.runs.execute_next(handlers)
    with pytest.raises(NotFound):  # 他案成員
        env.core.runs.resume_run("carol", run.run_id, decision.ref)
