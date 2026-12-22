"""02-ai-precheck.feature：PREC-1 綁定「啟動預檢並取得候選問題」。

CORE-1 的 test_02_ai_precheck.py 綁了「重複送出只建立一份結果」；失敗重試與改走人工屬 CORE-3 的 run
機制（tests/unit/test_core3.py），PREC 這裡不重複綁，只在 integration 驗處理器接得上。
Background 的兩個 Given 在這個檔案各自實作（pytest-bdd 的步驟以檔案為範圍）。
"""

import pytest
from pytest_bdd import given, scenario, then, when

from insightdock.core.contracts import PrototypeVersion, TaskType

from ...prec_support import GOOD_OUTPUT, make_prec_world

FEATURE = "02-ai-precheck.feature"


@scenario(FEATURE, "啟動預檢並取得候選問題")
def test_start_precheck_and_get_candidates():
    pass


@pytest.fixture
def world(env, two_projects):
    return make_prec_world(env, allowed_domains=[])  # 先不授權，由 Background 的第二個 Given 授權


@given("專案已有一份完整的測試計畫與原型版本")
def _plan_and_prototype(world, ctx):
    assert world.plan.completeness.value == "complete"
    ctx["world"] = world


@given("研究員已授權 AI 預檢的任務範圍")
def _authorize(env, ctx):
    world = ctx["world"]
    pv = env.core.objects.new_version(
        "alice", world.pid, world.prototype.id, world.prototype.version,
        allowed_domains=["demo.example"],
    )
    assert isinstance(pv, PrototypeVersion) and pv.allowed_domains == ["demo.example"]
    world.prototype = pv


@when("研究員啟動 AI 預檢")
def _start(env, ctx):
    world = ctx["world"]
    env.model.queue_response(GOOD_OUTPUT)
    ctx["started"], _ = world.start()


@then("研究員可查看預檢進度")
def _progress(env, ctx):
    started = ctx["started"]
    assert started.run.status.value == "RUNNING" and started.run.progress
    run = env.core.runs.get_run("bob", started.run.run_id)  # 同專案的人也看得到
    assert run.task_type == TaskType.precheck and run.progress


@then("完成後看到候選問題清單")
def _list(ctx):
    world = ctx["world"]
    world.run_worker()
    view = world.service.get("bob", world.pid, ctx["started"].run.run_id)
    assert view.run.status.value in ("DONE", "PARTIAL")
    assert [c.issue.title for c in view.candidates] == [i["title"] for i in GOOD_OUTPUT["issues"]]
    ctx["view"] = view


@then("每個候選問題列出發生位置、步驟與對應版本")
def _fields(ctx):
    world = ctx["world"]
    for c in ctx["view"].candidates:
        assert c.issue.location and c.issue.steps
        assert c.issue.prototype_version_ref == world.prototype.ref
        assert c.issue.trace_step_ids  # 可回查 AI 看到了什麼


@then("每個候選問題被標示為「AI 觀察」")
def _label(ctx):
    for c in ctx["view"].candidates:
        assert c.issue.origin.value == "ai_observation" and c.label == "AI 觀察"
        assert c.issue.evidence_ids == []  # 不自動成為真人證據
