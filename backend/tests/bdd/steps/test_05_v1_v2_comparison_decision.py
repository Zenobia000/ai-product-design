"""05-v1-v2-comparison-decision.feature：CMPR-1 綁定「兩輪結果對照並判定達標」。

另綁「樣本不足或條件不可比時顯示無法判定」（Scenario Outline 兩列）：判定規則與「無法判定不能記錄採用」
是 PM 給 T49 的已決規則，CMPR-1 就會用到，所以一併綁定（SRS 把它排在 CMPR-2）。
未綁：補測（CMPR-3）、暫緩時決策報告、新問題（CMPR-4）。
"""

from pytest_bdd import given, parsers, scenario, then, when

from insightdock.core.errors import InvalidState

from ...cmpr_support import make_cmpr_world

FEATURE = "05-v1-v2-comparison-decision.feature"


@scenario(FEATURE, "兩輪結果對照並判定達標")
def test_two_rounds_compared_and_met():
    pass


@scenario(FEATURE, "樣本不足或條件不可比時顯示無法判定")
def test_undeterminable_when_sample_short_or_conditions_differ():
    pass


@given("事前已定義有效樣本、成功條件與門檻")
def _standards(ctx):
    ctx["world"] = None  # 場景在後面的 Given 依情況建立（條件不一致要改計畫版本）


@given("v1 與 v2 兩輪都有足夠的有效樣本")
def _both_rounds_sufficient(env, ctx):
    ctx["world"] = make_cmpr_world(env)
    ctx["draft"] = ctx["world"].draft(baseline=(5, 2, 5), retest=(5, 4, 5))


@given(parsers.parse('對照中 "{situation}"'))
def _situation(env, ctx, situation):
    if situation == "v2 有效樣本不足":
        ctx["world"] = make_cmpr_world(env)
        ctx["draft"] = ctx["world"].draft(retest=(3, 4, 5))
    else:  # 兩輪測試條件不一致：複測輪用的計畫版本改過樣本條件
        ctx["world"] = make_cmpr_world(env, retest_plan_changes={"sample_criteria": "10 人"})
        ctx["draft"] = ctx["world"].draft()


@when("研究員開啟對照")
def _open_comparison(ctx):
    w = ctx["world"]
    ctx["view"], _ = w.cmpr.compare("alice", w.pid, ctx["draft"], "open-1")


@then("畫面顯示兩輪有效樣本、完成數與有效嘗試數、差值與觀察")
def _shows_counts(ctx):
    c = ctx["view"].comparison
    by_round = {r.round_ref.id: r for r in c.rounds}
    base = by_round[ctx["world"].baseline_round.id]
    retest = by_round[ctx["world"].retest_round.id]
    assert (base.valid_samples, base.completed, base.valid_attempts) == (5, 2, 5)
    assert (retest.valid_samples, retest.completed, retest.valid_attempts) == (5, 4, 5)
    assert c.delta == 2 and c.observation


@then("結果依事前門檻判定為「達標」")
def _met(ctx):
    c = ctx["view"].comparison
    assert c.result.value == "met"
    assert c.threshold_ref == ctx["world"].plan.ref  # 用的是開測時固定的事前標準


@then("PM 可記錄採用決策")
def _pm_can_record(ctx):
    w = ctx["world"]
    assert ctx["view"].decision_status.value == "pending"  # 判定完成，決策未記錄
    decided = w.cmpr.decide(
        "bob", w.pid, ctx["view"].comparison.id, "adopt", "複測達標",
        idempotency_key="adopt-1",
    )
    assert decided.decision_status.value == "decided"
    assert decided.decision.decided_by == "bob" and decided.decision.outcome == "adopt"


@then("結果顯示「無法判定」")
def _undeterminable(ctx):
    assert ctx["view"].comparison.result.value == "undeterminable"
    assert ctx["view"].decision_status.value == "blocked"


@then(parsers.parse('顯示原因 "{reason}"'))
def _reason(ctx, reason):
    assert any(r.startswith(reason) for r in ctx["view"].comparison.result_reasons)
    w = ctx["world"]
    try:  # 無法判定時不能直接採用
        w.cmpr.decide(
            "bob", w.pid, ctx["view"].comparison.id, "adopt", "想採用", idempotency_key="no"
        )
    except InvalidState:
        return
    raise AssertionError("無法判定時不應能記錄採用")
