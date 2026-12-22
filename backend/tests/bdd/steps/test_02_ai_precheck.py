"""02-ai-precheck.feature：CORE-1 綁定「重複送出只建立一份結果」。

「啟動預檢並取得候選問題」未綁：候選問題內容屬 PREC，CORE 以單元測試覆蓋
受理、狀態與進度（tests/unit/test_runs.py）。
"""

import pytest
from pytest_bdd import given, scenario, then, when

from insightdock.core.api import available_actions
from insightdock.core.contracts import Fallback, PrototypeVersion, RunStatus, TaskType, TestPlan
from insightdock.core.errors import DomainError, InvalidState

from ...support import make_human_evidence, make_issue, make_round

FEATURE = "02-ai-precheck.feature"


@scenario(FEATURE, "重複送出只建立一份結果")
def test_duplicate_precheck_submit_creates_one_result():
    pass


@given("專案已有一份完整的測試計畫與原型版本")
def _plan_and_prototype(env, two_projects, ctx):
    pid = two_projects["甲"]
    pv, _ = env.core.objects.create_v1(
        "alice", PrototypeVersion, pid, "pv", label="v1", url="https://demo.example/app"
    )
    plan, _ = env.core.objects.create_v1(
        "alice", TestPlan, pid, "plan", target_segment="新手", research_question="找得到入口嗎",
        prototype_version_ref=pv.ref, core_tasks=["註冊"], sample_criteria="5 人",
        success_criteria="成功率 80%", retest_threshold="低於 60%", completeness="complete",
    )
    ctx.update(pid=pid, plan=plan, prototype=pv)


@given("研究員已授權 AI 預檢的任務範圍")
def _authorize_scope(env, ctx):
    pv = env.core.objects.new_version(
        "alice", ctx["pid"], ctx["prototype"].id, 1, allowed_domains=["demo.example"]
    )
    assert pv.allowed_domains == ["demo.example"]
    ctx["prototype"] = pv


@given("研究員已啟動一次 AI 預檢")
def _first_precheck(env, ctx):
    run, reused = env.core.runs.create_run(
        "alice", ctx["pid"], TaskType.precheck, [ctx["plan"].ref, ctx["prototype"].ref]
    )
    assert not reused
    ctx["first_run"] = run


@when("研究員以相同條件再次送出預檢")
def _second_precheck(env, ctx):
    ctx["second_run"], ctx["reused"] = env.core.runs.create_run(
        "alice", ctx["pid"], TaskType.precheck, [ctx["prototype"].ref, ctx["plan"].ref]
    )


@then("專案中只存在一份預檢結果")
def _only_one(env, ctx):
    runs = env.core.runs.list_runs("alice", ctx["pid"], TaskType.precheck)
    assert len(runs) == 1
    assert ctx["reused"] and ctx["second_run"].run_id == ctx["first_run"].run_id


# ---- CORE-3 ----
@scenario(FEATURE, "預檢失敗後重試")
def test_precheck_failure_then_retry():
    pass


@scenario(FEATURE, "預檢失敗後改走人工測試")
def test_precheck_failure_then_manual():
    pass


def _failing_precheck(env, ctx):
    run, _ = env.core.runs.create_run(
        "alice", ctx["pid"], TaskType.precheck, [ctx["plan"].ref, ctx["prototype"].ref]
    )

    def timeout(_):
        raise DomainError("預檢逾時")

    ctx["run"] = env.core.runs.execute_next({TaskType.precheck: timeout})
    assert ctx["run"].run_id == run.run_id and ctx["run"].status == RunStatus.ERROR


@given("AI 預檢因逾時而失敗")
def _failed_by_timeout(env, ctx):
    _failing_precheck(env, ctx)


@given("AI 預檢失敗")
def _failed(env, ctx):
    _failing_precheck(env, ctx)


@then("研究員看到失敗原因")
def _sees_reason(env, ctx):
    run = env.core.runs.get_run("alice", ctx["run"].run_id)
    assert "逾時" in run.error_reason
    assert available_actions(run) == ["retry", "manual"]  # 選項只有重試與人工


@when("研究員選擇重試")
def _retry(env, ctx):
    ctx["run"] = env.core.runs.choose_fallback("alice", ctx["run"].run_id, Fallback.retry)


@then("預檢重新執行並回報進度")
def _reruns_with_progress(env, ctx):
    assert (ctx["run"].status, ctx["run"].progress) == (RunStatus.RUNNING, "重新執行中")
    done = env.core.runs.execute_next({TaskType.precheck: lambda c: [ctx["plan"].ref]})
    assert done.status == RunStatus.DONE and done.progress == "完成"


@when("研究員選擇繼續人工測試")
def _manual(env, ctx):
    ctx["run"] = env.core.runs.choose_fallback("alice", ctx["run"].run_id, Fallback.manual)


@then("真人測試流程可照常進行")
def _human_flow_continues(env, ctx):
    ev = make_human_evidence(
        env, "bob", ctx["pid"], key="human-test", round_ref=make_round(env, "bob", ctx["pid"]),
        question_ref=make_issue(env, "bob", ctx["pid"]),
    )
    assert ev.created_by == "bob"


@then("專案不依賴預檢結果")
def _no_dependency(env, ctx):
    assert ctx["run"].fallback == Fallback.manual and ctx["run"].result_refs == []
    with pytest.raises(InvalidState):
        env.core.runs.require_done("alice", ctx["run"].run_id)
