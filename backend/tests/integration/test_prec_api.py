"""PREC-1 的整合測試（記憶體實作＋模型替身）：FR-PREC-01~06、14，以及失敗路徑與冪等。

BDD 綁定在 tests/bdd/steps/test_02_precheck_candidates.py；這裡驗 BDD 沒覆蓋的 DoD 與失敗路徑。
模型一律用 FakeModelClient 的 queue_response 餵固定輸出，不呼叫真模型。
"""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from insightdock.core.api import build_router, install_error_handlers
from insightdock.core.contracts import (
    CallOutcome,
    Fallback,
    Issue,
    PrecheckReport,
    RunStatus,
    StepResult,
    TaskType,
    TraceStep,
)
from insightdock.core.errors import LocalModelUnavailable
from insightdock.modules.prec.api import build_router as build_prec_router

from ..prec_support import GOOD_OUTPUT, FixedTrace, make_prec_world


@pytest.fixture
def world(env, two_projects):
    return make_prec_world(env)


def make_client(env, world) -> TestClient:
    app = FastAPI()
    install_error_handlers(app)
    app.include_router(build_router(env.core))
    app.include_router(build_prec_router(world.service))
    return TestClient(app)


@pytest.fixture
def client(env, world):
    return make_client(env, world)


def h(user: str) -> dict:
    return {"X-Demo-User": user}


def url(world, suffix: str = "") -> str:
    return f"/api/v1/projects/{world.pid}/prechecks{suffix}"


def body(world) -> dict:
    return {
        "prototype_version_ref": {"id": world.prototype.id, "version": world.prototype.version},
        "test_plan_ref": {"id": world.plan.id, "version": world.plan.version},
    }


def start(client, world, user="alice"):
    return client.post(url(world), headers=h(user), json=body(world))


def finish(client, env, world, output=None):
    """啟動預檢、餵模型輸出、跑一次 Worker，回傳最後的預檢內容。"""
    env.model.queue_response(GOOD_OUTPUT if output is None else output)
    run_id = start(client, world).json()["run"]["run_id"]
    world.run_worker()
    return client.get(url(world, f"/{run_id}"), headers=h("alice")).json()


# ---- FR-PREC-01、02：啟動與進度 ----
def test_start_accepts_the_run_and_progress_is_visible_before_it_finishes(client, world):
    r = start(client, world)
    assert r.status_code == 202
    out = r.json()
    assert out["run"]["status"] == "RUNNING" and out["run"]["progress"]  # 進度可查
    assert out["report"] is None and out["candidates"] == [] and out["no_findings"] is False
    again = client.get(url(world, f"/{out['run']['run_id']}"), headers=h("bob")).json()
    assert again["run"]["status"] == "RUNNING"


def test_progress_text_moves_while_the_worker_runs_it(client, env, world):
    env.model.queue_response(GOOD_OUTPUT)
    run_id = start(client, world).json()["run"]["run_id"]
    queued = client.get(url(world, f"/{run_id}"), headers=h("alice")).json()["run"]["progress"]
    world.run_worker()
    done = client.get(url(world, f"/{run_id}"), headers=h("alice")).json()["run"]
    assert queued != done["progress"] and done["status"] in ("DONE", "PARTIAL")


@pytest.mark.parametrize("plan_complete", [False])
def test_incomplete_test_plan_does_not_start_a_run(env, two_projects, plan_complete):
    world = make_prec_world(env, plan_complete=plan_complete)
    client = make_client(env, world)
    r = start(client, world)
    assert r.status_code == 422 and r.json()["error"]["param"] == ["test_plan_ref"]
    assert env.core.runs.list_runs("alice", world.pid, TaskType.precheck) == []  # 沒建立 run


def test_prototype_without_authorized_scope_does_not_start_a_run(env, two_projects):
    world = make_prec_world(env, allowed_domains=[])
    client = make_client(env, world)
    r = start(client, world)
    assert r.status_code == 422 and r.json()["error"]["param"] == ["prototype_version_ref"]
    assert env.core.runs.list_runs("alice", world.pid, TaskType.precheck) == []


def test_refs_must_be_a_prototype_version_and_a_test_plan(client, world):
    swapped = {"prototype_version_ref": body(world)["test_plan_ref"],
               "test_plan_ref": body(world)["prototype_version_ref"]}
    r = client.post(url(world), headers=h("alice"), json=swapped)
    assert r.status_code == 422 and r.json()["error"]["code"] == "reference_not_found"


def test_the_model_is_only_asked_through_the_gateway_with_the_schema_and_system_prompt(
    client, env, world
):
    finish(client, env, world)
    (request,) = env.model.requests
    assert request["system"] and "JSON" in request["system"]
    enum = request["schema"]["properties"]["issues"]["items"]["properties"]["trace_step_ids"]["items"]["enum"]
    assert enum == ["step-01", "step-02", "step-03", "step-04"]  # 被擋與逾時的步驟選不到
    assert "step-05｜https://pay.example.test/checkout" in request["prompt"]


# ---- FR-PREC-03、04、05：候選問題清單 ----
def test_each_candidate_has_location_steps_version_and_the_ai_label(client, env, world):
    out = finish(client, env, world)
    assert len(out["candidates"]) == 3
    for c in out["candidates"]:
        issue = c["issue"]
        assert issue["location"] and issue["steps"]
        assert issue["prototype_version_ref"] == {
            "id": world.prototype.id, "version": world.prototype.version,
        }
        assert issue["origin"] == "ai_observation" and c["label"] == "AI 觀察"
        assert "已證實" not in c["label"]
        assert issue["created_by"] == "module:prec" and issue["run_id"] == out["run"]["run_id"]


def test_ai_candidates_carry_the_trace_and_never_claim_human_evidence(client, env, world):
    out = finish(client, env, world)
    for c in out["candidates"]:
        assert c["issue"]["evidence_ids"] == []  # 預檢階段一律為空（A7）
        assert c["issue"]["trace_step_ids"]
    assert [c["issue"]["trace_step_ids"] for c in out["candidates"]][2] == ["step-03", "step-04"]


def test_the_model_cannot_set_origin_status_or_evidence_it_only_gives_four_fields(client, env, world):
    """模型多給欄位（origin、evidence_ids）在 schema 就被拒，整份視同 ERROR。"""
    sneaky = {"issues": [{**GOOD_OUTPUT["issues"][0], "origin": "verified", "evidence_ids": ["x"]}]}
    out = finish(client, env, world, sneaky)
    assert out["run"]["status"] == "ERROR" and out["candidates"] == []
    assert "不符 schema" in out["run"]["error_reason"]


def test_candidates_are_ai_observations_that_do_not_enter_triage_on_their_own(client, env, world):
    finish(client, env, world)
    assert env.core.objects.list_latest("alice", world.pid, "judgment") == []
    issues = env.core.objects.list_latest("alice", world.pid, "issue")
    assert all(isinstance(i, Issue) and not i.evidence_ids for i in issues)


def test_no_findings_is_stated_not_an_error(env, two_projects):
    world = make_prec_world(
        env, provider=FixedTrace([TraceStep(
            step_id="step-01", location="/a", action="開啟", result=StepResult.ok)])
    )
    client = make_client(env, world)
    out = finish(client, env, world, {"issues": []})
    assert out["run"]["status"] == "DONE" and out["candidates"] == []
    assert out["no_findings"] is True and out["report"]["issue_refs"] == []


# ---- FR-PREC-06：授權範圍 ----
def test_out_of_scope_step_is_blocked_and_recorded_not_reported_as_broken(client, env, world):
    out = finish(client, env, world)
    steps = {s["step_id"]: s["result"] for s in out["report"]["trace"]}
    assert steps["step-05"] == "blocked_out_of_scope"  # 付款頁在範圍外
    assert steps["step-06"] == "timeout"  # 範圍內的逾時是另一回事
    assert {s["step_id"]: s["reason"] for s in out["report"]["incomplete_steps"]} == {
        "step-05": "blocked_out_of_scope", "step-06": "timeout",
    }


def test_an_out_of_scope_step_the_record_calls_ok_is_still_blocked(env, two_projects):
    risky = FixedTrace([
        TraceStep(step_id="step-01", location="/a", action="開啟", result=StepResult.ok),
        TraceStep(step_id="step-02", location="https://evil.example.test/x", action="跳轉",
                  result=StepResult.ok),
    ])
    world = make_prec_world(env, provider=risky)
    client = make_client(env, world)
    out = finish(client, env, world, {"issues": []})
    assert {s["step_id"]: s["result"] for s in out["report"]["trace"]}["step-02"] == (
        "blocked_out_of_scope"
    )
    assert out["run"]["status"] == "PARTIAL"
    enum = env.model.requests[0]["schema"]["properties"]["issues"]["items"]["properties"][
        "trace_step_ids"]["items"]["enum"]
    assert enum == ["step-01"]  # 範圍外的步驟模型選不到


# ---- 完成狀態由程式判定（FR-PREC-12 的 PARTIAL 呈現）----
def test_unfinished_steps_make_the_run_partial_with_each_reason_listed(client, env, world):
    out = finish(client, env, world)
    assert out["run"]["status"] == "PARTIAL"
    assert out["report"]["status"] == "PARTIAL"
    assert out["run"]["partial_reasons"] == ["step-05：被擋（範圍外）", "step-06：逾時"]
    assert len(out["candidates"]) == 3  # 部分完成仍有清單


def test_all_steps_ok_is_done(env, two_projects):
    world = make_prec_world(env, provider=FixedTrace([
        TraceStep(step_id="step-01", location="/a", action="開啟", result=StepResult.ok),
        TraceStep(step_id="step-02", location="/b", action="點擊", result=StepResult.ok),
    ]))
    client = make_client(env, world)
    out = finish(client, env, world, {"issues": [{
        "title": "按鈕文字不明確", "location": "/b", "steps": ["點擊"], "trace_step_ids": ["step-02"],
    }]})
    assert out["run"]["status"] == "DONE" and out["report"]["status"] == "DONE"
    assert out["run"]["partial_reasons"] == []


def test_status_never_follows_what_the_model_claims(client, env, world):
    """模型輸出裡寫 status=DONE 不被採信：schema 不收這個欄位，狀態只看操作紀錄。"""
    out = finish(client, env, world, {**GOOD_OUTPUT, "status": "DONE"})
    assert out["run"]["status"] == "ERROR"  # 多給欄位被 schema 擋
    out2 = finish_again(client, env, world)
    assert out2["run"]["status"] == "PARTIAL"


def finish_again(client, env, world):
    """另一份條件不同（換原型版本）的預檢，餵正常輸出。"""
    proto = env.core.objects.new_version(
        "alice", world.pid, world.prototype.id, 1, label="v3b"
    )
    env.model.queue_response(GOOD_OUTPUT)
    body_ = {
        "prototype_version_ref": {"id": proto.id, "version": proto.version},
        "test_plan_ref": body(world)["test_plan_ref"],
    }
    run_id = client.post(url(world), headers=h("alice"), json=body_).json()["run"]["run_id"]
    world.run_worker()
    return client.get(url(world, f"/{run_id}"), headers=h("alice")).json()


# ---- FR-PREC-14：沒通過檢查的候選預設不勾選 ----
def test_passing_candidates_are_selected_by_default(client, env, world):
    out = finish(client, env, world)
    assert all(c["default_selected"] and not c["degraded"] and not c["failures"]
               for c in out["candidates"])


def test_a_candidate_that_failed_a_check_is_degraded_unselected_but_not_deleted(
    client, env, world
):
    """檢查結果記在預檢報告，不寫回 Issue；這裡直接寫入一份帶失敗紀錄的報告驗畫面行為。"""
    from insightdock.core.contracts import CandidateCheck, IncompleteStep, PrecheckStatus
    from insightdock.core.runs import PartialResult

    run, _ = env.core.runs.create_run(
        "alice", world.pid, TaskType.precheck, [world.prototype.ref, world.plan.ref]
    )
    steps = [TraceStep(step_id="step-01", location="/a", action="開啟", result=StepResult.ok),
             TraceStep(step_id="step-02", location="/b", action="點擊", result=StepResult.timeout)]
    issues = [
        env.core.objects.create_v1_by_module(
            "prec", Issue, world.pid, via_run=run.run_id, node_id=f"issue-{n}",
            title=f"候選 {n}", origin="ai_observation", location="/a", steps=["開啟"],
            trace_step_ids=["step-01"], prototype_version_ref=world.prototype.ref,
            run_id=run.run_id,
        )[0]
        for n in (1, 2)
    ]
    report, _ = env.core.objects.create_v1_by_module(
        "prec", PrecheckReport, world.pid, via_run=run.run_id, node_id="report",
        run_id=run.run_id, prototype_version_ref=world.prototype.ref, test_plan_ref=world.plan.ref,
        authorized_scope=["demo.example"], trace=steps, issue_refs=[i.ref for i in issues],
        computed={
            "status": PrecheckStatus.PARTIAL,
            "incomplete_steps": [IncompleteStep(step_id="step-02", reason=StepResult.timeout)],
            "checks": [
                CandidateCheck(issue_ref=issues[0].ref),
                CandidateCheck(issue_ref=issues[1].ref, failures=["A5 trace_step_ids 為空"]),
            ],
        },
    )
    # 讓 run 收尾成 PARTIAL，查詢端點才找得到報告
    handler = {TaskType.precheck: lambda ctx: PartialResult(
        result_refs=[report.ref, *[i.ref for i in issues]], reasons=["step-02：逾時"],
    )}
    env.core.runs.execute_next(handler)
    out = client.get(url(world, f"/{run.run_id}"), headers=h("alice")).json()
    by_title = {c["issue"]["title"]: c for c in out["candidates"]}
    assert by_title["候選 1"]["label"] == "AI 觀察" and by_title["候選 1"]["default_selected"]
    bad = by_title["候選 2"]
    assert bad["label"] == "AI 觀察（證據未通過檢查）" and bad["degraded"]
    assert bad["default_selected"] is False and bad["failures"] == ["A5 trace_step_ids 為空"]
    assert len(out["candidates"]) == 2  # 降級不是刪除
    assert "verdict" not in bad["issue"]  # 降級是檢查器的衍生結果，不寫回 Issue


# ---- 失敗路徑（FR-PREC-08~11 由 CORE-3 的 run 機制提供，這裡驗 PREC 的處理器接得上）----
def test_a_model_timeout_fails_the_run_with_a_reason_and_retry_or_manual(client, env, world):
    env.model.onprem_available = False
    run_id = start(client, world).json()["run"]["run_id"]
    world.run_worker()
    out = client.get(url(world, f"/{run_id}"), headers=h("alice")).json()
    assert out["run"]["status"] == "ERROR" and out["run"]["error_reason"]
    assert out["run"]["available_actions"] == ["retry", "manual"]  # 地端不可用時沒有外部選項
    assert env.model.external_call_count() == 0
    assert out["report"] is None and out["candidates"] == []
    assert env.core.objects.list_latest("alice", world.pid, "issue") == []  # 沒有半份結果


def test_retry_runs_it_again_and_produces_exactly_one_result(client, env, world):
    env.model.onprem_available = False
    run_id = start(client, world).json()["run"]["run_id"]
    world.run_worker()
    env.model.onprem_available = True
    env.model.queue_response(GOOD_OUTPUT)
    r = client.post(f"/api/v1/runs/{run_id}/fallback", headers=h("alice"), json={"fallback": "retry"})
    assert r.status_code == 200 and r.json()["status"] == "RUNNING"
    world.run_worker()
    out = client.get(url(world, f"/{run_id}"), headers=h("alice")).json()
    assert out["run"]["status"] == "PARTIAL" and len(out["candidates"]) == 3
    reports = env.core.objects.list_latest("alice", world.pid, "precheck_report")
    assert len(reports) == 1


def test_manual_fallback_keeps_the_project_independent_of_the_precheck(client, env, world):
    env.model.onprem_available = False
    run_id = start(client, world).json()["run"]["run_id"]
    world.run_worker()
    r = client.post(f"/api/v1/runs/{run_id}/fallback", headers=h("alice"), json={"fallback": "manual"})
    assert r.status_code == 200 and r.json()["fallback"] == Fallback.manual.value
    assert env.core.runs.get_run("alice", run_id).status == RunStatus.ERROR  # 不假裝成功
    assert client.get(url(world, f"/{run_id}"), headers=h("alice")).json()["candidates"] == []


@pytest.mark.parametrize(
    "bad_text",
    ["不是 JSON", "[]", '{"issues": "x"}', '{"issues": [{"title": ""}]}'],
)
def test_malformed_model_output_is_an_error_with_a_reason(client, env, world, bad_text):
    out = finish(client, env, world, bad_text)
    assert out["run"]["status"] == "ERROR"
    assert out["run"]["error_reason"].startswith("模型輸出")
    assert out["candidates"] == []


def test_a_step_the_schema_forbids_is_rejected_instead_of_displayed(client, env, world):
    cites_blocked = {"issues": [{**GOOD_OUTPUT["issues"][0], "trace_step_ids": ["step-05"]}]}
    out = finish(client, env, world, cites_blocked)
    assert out["run"]["status"] == "ERROR" and "不在允許清單" in out["run"]["error_reason"]


# ---- 冪等（FR-PREC-07）與重投 ----
def test_same_conditions_twice_returns_the_same_run(client, world):
    first, second = start(client, world), start(client, world)
    assert (first.status_code, second.status_code) == (202, 200)
    assert first.json()["run"]["run_id"] == second.json()["run"]["run_id"]
    assert len(client.get(url(world), headers=h("alice")).json()["items"]) == 1


def test_worker_redelivery_does_not_call_the_model_or_write_a_second_result(client, env, world):
    out = finish(client, env, world)
    run_id = out["run"]["run_id"]
    env.core.runs._queue.enqueue(run_id)  # 重投：同一個 run 再進佇列
    world.run_worker()
    assert len(env.model.requests) == 1  # 沒有第二次模型呼叫
    assert len(env.core.objects.list_latest("alice", world.pid, "precheck_report")) == 1
    assert len(env.core.objects.list_latest("alice", world.pid, "issue")) == 3


def test_a_handler_restart_after_the_report_exists_returns_it_without_the_model(env, world):
    """處理器在寫完報告之後當機重跑：節點層鍵找回既有結果，不重複呼叫模型。"""
    env.model.queue_response(GOOD_OUTPUT)
    run, _ = world.start()
    world.run_worker()
    calls_before = len(env.model.requests)
    refs = world.job(type("Ctx", (), {"run": env.core.runs.get_run("alice", run.run.run_id)})())
    assert refs is not None and len(env.model.requests) == calls_before


# ---- 用量與路徑記錄（R3）----
def test_every_precheck_writes_a_model_call_record_without_prompt_content(client, env, world):
    out = finish(client, env, world)
    calls = env.repo.list_model_calls(run_id=out["run"]["run_id"])
    assert len(calls) == 1
    call = calls[0]
    assert call.route.value == "onprem" and call.outcome == CallOutcome.ok
    assert call.called_at and call.tokens >= 0 and call.latency_ms >= 0
    assert "step-01" not in call.model_dump_json()  # 紀錄不含提示詞內容


def test_a_failed_call_is_recorded_too(client, env, world):
    env.model.onprem_available = False
    run_id = start(client, world).json()["run"]["run_id"]
    world.run_worker()
    (call,) = env.repo.list_model_calls(run_id=run_id)
    assert call.outcome == CallOutcome.error


def test_localmodelunavailable_is_what_the_gateway_raises(env, world):
    env.model.onprem_available = False
    with pytest.raises(LocalModelUnavailable):
        env.core.gateway.complete(
            project_id=world.pid, run_id="r", sensitivity=world.prototype.sensitivity, prompt="x"
        )


# ---- 隔離與權限 ----
def test_other_project_member_gets_not_found(client, world):
    run_id = start(client, world).json()["run"]["run_id"]
    attempts = [
        client.get(url(world), headers=h("carol")),
        client.get(url(world, f"/{run_id}"), headers=h("carol")),
        start(client, world, user="carol"),
    ]
    assert {r.status_code for r in attempts} == {404}


def test_a_run_of_another_task_type_is_not_found_through_the_precheck_endpoint(client, env, world):
    run, _ = env.core.runs.create_run(
        "alice", world.pid, TaskType.onprem_analysis, [world.plan.ref]
    )
    assert client.get(url(world, f"/{run.run_id}"), headers=h("alice")).status_code == 404


def test_start_input_is_typed_and_extra_fields_are_rejected(client, world):
    r = client.post(url(world), headers=h("alice"), json={**body(world), "authorized_scope": ["x"]})
    assert r.status_code == 422 and r.json()["error"]["param"] == ["authorized_scope"]


def test_openapi_declares_typed_models_for_prec(client):
    spec = client.get("/openapi.json").json()
    schemas = spec["components"]["schemas"]
    assert {"PrecheckInput", "PrecheckOut", "CandidateOut", "RunInfo"} <= set(schemas)
    assert {"label", "degraded", "default_selected", "failures"} <= set(
        schemas["CandidateOut"]["properties"]
    )
    op = spec["paths"]["/api/v1/projects/{project_id}/prechecks"]["post"]
    assert "202" in op["responses"] and "200" in op["responses"]
