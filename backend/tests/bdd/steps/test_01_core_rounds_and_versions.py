"""01-project-and-test-plan.feature：CORE-2 綁定兩則 NFR-02 Scenario（輪次與版本，PLAN-1 的綁定在 test_01_project_and_test_plan.py）。

測試計畫本身（七欄、完整性判定）屬 PLAN；這裡用 TestPlan 契約當「被固定保存的內容」，
驗 CORE 的版本與輪次機制（FR-CORE-05）。
"""

from pytest_bdd import given, scenario, then, when

from ...support import make_complete_plan, make_prototype

FEATURE = "01-project-and-test-plan.feature"


@scenario(FEATURE, "開始測試時保留當輪版本")
def test_round_start_keeps_the_plan_version():
    pass


@scenario(FEATURE, "變更測試條件須另存新版")
def test_changing_conditions_saves_a_new_version():
    pass


@given("研究員已在專案中")
def _in_project(two_projects, ctx):
    ctx.update(pid=two_projects["甲"], user="alice")


@given("測試計畫已完整")
def _complete_plan(env, ctx):
    pv = make_prototype(env, ctx["user"], ctx["pid"])
    ctx["plan"] = make_complete_plan(env, ctx["user"], ctx["pid"], pv)


@when("研究員開始第一輪測試")
def _start_round(env, ctx):
    ctx["round"], _ = env.core.rounds.create_round(
        ctx["user"], ctx["pid"], 1, test_plan_ref=ctx["plan"].ref,
        idempotency_key="round-1",
    )


@then("該輪使用的計畫內容被固定保存")
def _plan_pinned(env, ctx):
    pinned = env.core.objects.resolve(ctx["user"], ctx["pid"], ctx["round"].test_plan_ref)
    assert pinned == ctx["plan"]  # 版本與內容都與開測當下相同


@given("第一輪測試已開始")
def _round_started(env, ctx):
    _complete_plan(env, ctx)
    _start_round(env, ctx)


@when("研究員修改樣本條件")
def _edit_sample_criteria(env, ctx):
    ctx["new_plan"] = env.core.objects.new_version(
        ctx["user"], ctx["pid"], ctx["plan"].id, ctx["plan"].version, sample_criteria="10 人"
    )


@then("修改結果被另存為新版本")
def _saved_as_new_version(ctx):
    new = ctx["new_plan"]
    assert (new.version, new.prev_version, new.sample_criteria) == (2, 1, "10 人")


@then("第一輪的計畫內容維持不變")
def _first_round_unchanged(env, ctx):
    pinned = env.core.objects.resolve(ctx["user"], ctx["pid"], ctx["round"].test_plan_ref)
    assert (pinned.version, pinned.sample_criteria) == (1, "5 人")
    assert env.core.objects.get(ctx["user"], ctx["pid"], ctx["plan"].id, 1) == ctx["plan"]
