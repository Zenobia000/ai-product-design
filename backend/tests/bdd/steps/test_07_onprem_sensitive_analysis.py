"""07-onprem-sensitive-analysis.feature：CORE-1 綁定兩則 happy path。

Background「資料負責人已要求指定資料走地端」：DataRoutingAssignment 屬 ONPR，CORE-1 未建；
此步驟以輸入證據的 sensitivity=sensitive 表示。
"""

from pytest_bdd import given, scenario, then, when

from insightdock.core.contracts import AnalysisMode, Route, RunStatus, Sensitivity, TaskType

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
