"""07-onprem-sensitive-analysis.feature：CORE-1 綁兩則 happy path；CORE-3 綁「地端不可用時改用人工研判」「達案預算時停止新增計費工作，人工流程可繼續」。

Background「資料負責人已要求指定資料走地端」：DataRoutingAssignment 屬 ONPR，CORE-1 未建；
此步驟以輸入證據的 sensitivity=sensitive 表示。
"""

import pytest
from pytest_bdd import given, scenario, then, when

from insightdock.core.api import available_actions
from insightdock.core.contracts import (
    AnalysisMode,
    Evidence,
    EvidenceKind,
    Fallback,
    Route,
    RunStatus,
    Sensitivity,
    TaskType,
)
from insightdock.core.errors import InvalidState
from insightdock.core.model_gateway import BudgetPolicy

from ...support import make_human_evidence, make_issue, make_round, onprem_analysis_handler

FEATURE = "07-onprem-sensitive-analysis.feature"
RESTRICTED_TEXTS = ["受訪者本名李大華", "門診病歷第 8841 號", "內部帳號 admin-77"]


@scenario(FEATURE, "在核准環境分析機敏資料")
def test_analyze_sensitive_data_in_approved_environment():
    pass


@scenario(FEATURE, "機敏內容不送外部模型")
def test_sensitive_content_never_goes_external():
    pass


@given("專案資料負責人已要求指定資料走地端")
def _route_onprem(env, two_projects, ctx):
    pid = two_projects["甲"]
    ctx.update(pid=pid, round=make_round(env, "alice", pid), issue=make_issue(env, "alice", pid))


@given("研究員獲得授權")
def _authorized(ctx):
    ctx["user"] = "alice"


def _analyze(env, ctx, index: int, label: Sensitivity):
    ev = make_human_evidence(
        env, ctx["user"], ctx["pid"], key=f"ev-{index}", round_ref=ctx["round"],
        question_ref=ctx["issue"], sensitivity=label, content=RESTRICTED_TEXTS[index % len(RESTRICTED_TEXTS)],
    )
    run, _ = env.core.runs.create_run(ctx["user"], ctx["pid"], TaskType.onprem_analysis, [ev.ref])
    done = env.core.runs.execute_next({TaskType.onprem_analysis: onprem_analysis_handler(env)})
    assert done.run_id == run.run_id and done.status == RunStatus.DONE
    return ev, done


@when("研究員在地端分析機敏原型、文字、操作紀錄或影音")
def _analyze_once(env, ctx):
    ctx["source"], ctx["run"] = _analyze(env, ctx, 0, Sensitivity.sensitive)


@then("結果沿用與一般案件相同的引用、比對與審核流程")
def _same_flow(env, ctx):
    (result_ref,) = ctx["run"].result_refs
    result = env.core.objects.resolve(ctx["user"], ctx["pid"], result_ref)
    src = ctx["source"]
    assert (result.question_or_task_ref, result.round_ref) == (
        src.question_or_task_ref, src.round_ref,
    )
    assert result.consent_scope == src.consent_scope
    assert result.reviewer_id == "無此項"  # AI 結果沒有審核人，不沿用來源的審核人
    assert result.created_by == "module:onpr" and result.sensitivity == Sensitivity.sensitive
    for ref in result.refs():  # 所有引用都可回查
        env.core.objects.resolve(ctx["user"], ctx["pid"], ref)
    ctx["result"] = result


@then("結果標明分析方式為「地端」與來源")
def _marked_onprem(ctx):
    assert ctx["result"].analysis_mode == AnalysisMode.onprem
    assert ctx["result"].analysis_source.startswith("gateway:onprem:")


@when("研究員重複執行地端分析")
def _analyze_repeatedly(env, ctx):
    labels = [Sensitivity.sensitive, Sensitivity.unknown, Sensitivity.sensitive]
    for i, label in enumerate(labels):
        _analyze(env, ctx, i, label)
    ctx["rounds"] = len(labels)


@then("機敏內容未被送往外部模型")
def _no_external(env, ctx):
    assert env.model.external_call_count() == 0
    records = env.repo.list_model_calls(project_id=ctx["pid"])
    assert len(records) == ctx["rounds"]
    assert all(r.route == Route.onprem for r in records)


@then("處理紀錄不含受限制內容")
def _logs_clean(env, ctx):
    dumped = " ".join(r.model_dump_json() for r in env.repo.list_model_calls())
    dumped += " ".join(r.model_dump_json() for r in env.repo.list_runs(ctx["pid"]))
    assert not any(restricted_text in dumped for restricted_text in RESTRICTED_TEXTS)


# ---- CORE-3 ----
@scenario(FEATURE, "地端不可用時改用人工研判")
def test_local_model_down_falls_back_to_manual():
    pass


@scenario(FEATURE, "達案預算時停止新增計費工作，人工流程可繼續")
def test_budget_reached_stops_billable_work_but_manual_continues():
    pass


def _analysis_run(env, ctx, index=0):
    src = make_human_evidence(
        env, ctx["user"], ctx["pid"], key=f"cap-{index}", round_ref=ctx["round"],
        question_ref=ctx["issue"], sensitivity=Sensitivity.sensitive, content=RESTRICTED_TEXTS[index],
    )
    run, _ = env.core.runs.create_run(ctx["user"], ctx["pid"], TaskType.onprem_analysis, [src.ref])
    return src, run


@given("地端模型目前不可用")
def _local_down(env):
    env.model.onprem_available = False


@when("研究員要求分析")
def _request_analysis_while_down(env, ctx):
    ctx["source"], run = _analysis_run(env, ctx)
    ctx["run"] = env.core.runs.execute_next({TaskType.onprem_analysis: onprem_analysis_handler(env)})
    assert ctx["run"].run_id == run.run_id


@then("系統不改走外部模型")
def _no_external_fallback(env, ctx):
    assert ctx["run"].status == RunStatus.ERROR
    assert env.model.external_call_count() == 0
    records = env.repo.list_model_calls(run_id=ctx["run"].run_id)
    assert [(r.route, r.outcome.value) for r in records] == [(Route.onprem, "error")]


@then("研究員可選擇重試或改用人工研判")
def _retry_or_manual(ctx):
    assert available_actions(ctx["run"]) == ["retry", "manual"]


@then("人工研判的結果標明分析方式為「人工」")
def _manual_result_marked(env, ctx):
    env.core.runs.choose_fallback(ctx["user"], ctx["run"].run_id, Fallback.manual)
    src = ctx["source"]
    manual, _ = env.core.objects.create_v1(
        ctx["user"], Evidence, ctx["pid"], "manual-judgment", kind=EvidenceKind.human_observation,
        content="研究員人工研判結果", question_or_task_ref=src.question_or_task_ref,
        round_ref=src.round_ref, consent_scope=src.consent_scope, reviewer_id=ctx["user"],
        analysis_mode=AnalysisMode.manual, analysis_source=f"manual:{ctx['user']}",
        sensitivity=Sensitivity.sensitive,
    )
    assert manual.analysis_mode == AnalysisMode.manual
    assert env.model.external_call_count() == 0


@given("本案模型用量已達案預算")
def _budget_reached(env, ctx):
    # 測試用門檻（預算數值未定，Q-005）：先花一次，讓累計超過上限
    env.model.cost_per_call = 0.6
    env.core.gateway._budget = BudgetPolicy(project_cost_limit=0.5)
    env.core.gateway.complete(
        project_id=ctx["pid"], run_id="seed-run", sensitivity=Sensitivity.sensitive, prompt="x"
    )


@when("研究員要求新的計費模型分析")
def _request_billable_analysis(env, ctx):
    ctx["source"], run = _analysis_run(env, ctx, 1)
    ctx["run"] = env.core.runs.execute_next({TaskType.onprem_analysis: onprem_analysis_handler(env)})
    assert ctx["run"].run_id == run.run_id


@then("系統停止新增計費工作並顯示原因")
def _stops_with_reason(env, ctx):
    assert ctx["run"].status == RunStatus.BLOCKED_BUDGET and "預算" in ctx["run"].progress
    records = env.repo.list_model_calls(run_id=ctx["run"].run_id)
    assert [r.outcome.value for r in records] == ["blocked_budget"]
    assert available_actions(ctx["run"]) == ["manual"]  # 重試只會再被擋，不給


@then("人工研判流程仍可繼續")
def _manual_continues(env, ctx):
    with pytest.raises(InvalidState):
        env.core.runs.choose_fallback(ctx["user"], ctx["run"].run_id, Fallback.retry)
    manual = env.core.runs.choose_fallback(ctx["user"], ctx["run"].run_id, Fallback.manual)
    assert manual.fallback == Fallback.manual
    make_human_evidence(
        env, "bob", ctx["pid"], key="human-under-budget", round_ref=ctx["round"],
        question_ref=ctx["issue"],
    )
