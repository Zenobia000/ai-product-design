"""02-ai-precheck.feature：CORE-1 綁定「重複送出只建立一份結果」。

「啟動預檢並取得候選問題」未綁：候選問題內容屬 PREC，CORE 以單元測試覆蓋
受理、狀態與進度（tests/unit/test_runs.py）。
"""

from pytest_bdd import given, scenario, then, when

from insightdock.core.contracts import PrototypeVersion, TaskType, TestPlan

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
