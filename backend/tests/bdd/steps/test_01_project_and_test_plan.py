"""01-project-and-test-plan.feature：PLAN-1 綁定「記錄完整的原型與測試計畫」。

其餘三個 Scenario（草稿、當輪版本、另存新版）屬 PLAN-2~4，本輪不綁。
"""

from pytest_bdd import given, scenario, then, when

from insightdock.core.contracts import PrototypeVersion
from insightdock.core.contracts.plan import Completeness
from insightdock.modules.plan.service import PlanService

FEATURE = "01-project-and-test-plan.feature"


@scenario(FEATURE, "記錄完整的原型與測試計畫")
def test_record_complete_plan():
    pass


@given("研究員已在專案中")
def _in_project(env, two_projects, ctx):
    pid = two_projects["甲"]
    pv, _ = env.core.objects.create_v1(
        "alice", PrototypeVersion, pid, "pv-1", label="v1", url="https://demo.example/app"
    )
    ctx.update(
        pid=pid,
        plan_service=PlanService(env.core.objects, env.core.access),
        prototype=pv,
    )


@when("研究員登錄目標族群、問題、原型版本、核心任務、樣本條件、成功條件與複測門檻")
def _record(ctx):
    ctx["input"] = {
        "target_segment": "首次使用的新手",
        "research_question": "新手能否在 30 秒內找到入口？",
        "prototype_version_ref": ctx["prototype"].ref.model_dump(),
        "core_tasks": ["找到入口並開始任務"],
        "sample_criteria": "5 位新手",
        "success_criteria": "4 位以上完成",
        "retest_threshold": "完成率低於 60% 就複測",
    }
    ctx["saved"], _ = ctx["plan_service"].create_plan("alice", ctx["pid"], ctx["input"], "form-1")


@then("測試計畫被儲存")
def _saved(ctx):
    plan = ctx["saved"].plan
    assert plan.version == 1 and plan.created_by == "alice"
    assert plan.completeness is Completeness.complete
    assert ctx["saved"].missing_fields == []


@then("計畫可被團隊成員查閱")
def _readable_by_teammate(ctx):
    seen = ctx["plan_service"].get_plan("bob", ctx["pid"], ctx["saved"].plan.id).plan
    assert seen.target_segment == ctx["input"]["target_segment"]
    assert seen.research_question == ctx["input"]["research_question"]
    assert seen.prototype_version_ref == ctx["prototype"].ref
    assert seen.core_tasks == ctx["input"]["core_tasks"]
    assert seen.sample_criteria == ctx["input"]["sample_criteria"]
    assert seen.success_criteria == ctx["input"]["success_criteria"]
    assert seen.retest_threshold == ctx["input"]["retest_threshold"]
