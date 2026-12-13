"""#0 調度 Agent：依 Notion 分工頁與流程圖逐項驗證。"""
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

from app.auth import get_current_user
from app.main import app
from app.schemas import User
from llm import set_llm
from llm import registry as llm_registry
from app.agents import agent_00_orchestrator as agent_0

from conftest import StubLLM

RUNS = "/api/research-runs"
QUESTION = "如何讓初次使用者更快找到預約入口？"
ANSWER = "優先驗證手機上的首次預約，因為入口不容易發現。"

#: 需要 #0 真的呼叫模型的測試：目前整個後端先不串接 LLM，串接後（LLM_CONNECTED=True）會自動恢復執行
needs_llm = pytest.mark.skipif(not llm_registry.LLM_CONNECTED,
                               reason="目前不串接 LLM（llm/registry.py 的 LLM_CONNECTED=False）")


@pytest.fixture
def workflow(monkeypatch):
    wf = agent_0.ResearchWorkflow()
    monkeypatch.setattr(agent_0, "research_workflow", wf)
    yield wf
    wf.close()


@pytest.fixture
def client(workflow):
    return TestClient(app)


def _start(client, **extra):
    response = client.post(RUNS, json={"question": QUESTION, **extra})
    assert response.status_code == 201, response.text
    return response.json()


def _post(client, run, step, body, status=200):
    response = client.post(f"{RUNS}/{run['id']}/{step}", json=body)
    assert response.status_code == status, response.text
    return response.json()


def _to_roadmap(client, **extra):
    run = _start(client, **extra)
    return _post(client, run, "questionnaire", {"answer": ANSWER})


def _to_usability(client, **extra):
    run = _to_roadmap(client, **extra)
    return _post(client, run, "roadmap-decision", {"decision": "advance", "reason": "證據足夠"})


def _to_adoption(client, plan_id="plan-B"):
    run = _to_usability(client)
    run = _post(client, run, "usability-test", {"sessions": 5, "observations": "5 位都找不到入口"})
    return _post(client, run, "plan-selection", {"plan_id": plan_id, "reason": "改動小、影響大"})


# ---------------------------- 0→1 找方向 ----------------------------

def test_discovery_dispatches_research_then_pauses_for_expert_questionnaire(client):
    run = _start(client)
    assert run["status"] == "waiting_for_human"
    assert run["stage"] == "discovery"
    assert run["pending_gate"]["kind"] == "expert_questionnaire"
    assert run["pending_gate"]["id"] == "expert_questionnaire:1"
    assert run["pending_gate"]["context"]["questions"]
    assert [t["kind"] for t in run["research_tasks"]] == [
        "pain_points", "scenario_simulation", "competitor_analysis"]
    assert all(t["assigned_to"] == "#1" and t["status"] == "done" and t["result"]
               for t in run["research_tasks"])
    # 派工順序：#0 拆解 → 痛點 → 情境 → 競品 → 找缺漏＋問卷
    assert [c["task"] for c in run["usage"]["calls"]] == [
        "plan_research", "pain_points", "scenario_simulation", "competitor_analysis", "questionnaire"]
    assert client.get(f"{RUNS}/{run['id']}").json() == run


def test_concept_has_roadmap_with_verification_and_evidence_matrix(client):
    run = _to_roadmap(client)
    assert run["pending_gate"]["kind"] == "roadmap_decision"
    assert run["pending_gate"]["options"] == ["advance", "pivot", "gather_evidence", "stop"]
    concept = run["concept"]
    assert concept["version"] == "concept-r1"
    assert all(step["verification"] for step in concept["roadmap"])
    types = {item["type"] for item in concept["evidence"]}
    assert types == {"ai_simulation", "market_data", "human_observation"}
    assert set(concept["evidence_matrix"]) == {"support", "oppose", "unknown"}
    assert concept["expert_input"] == ANSWER


def test_roadmap_pivot_loops_back_with_new_question_and_logs_reason(client):
    run = _to_roadmap(client)
    run = _post(client, run, "roadmap-decision",
                {"decision": "pivot", "reason": "痛點不夠痛", "new_question": "如何減少預約取消？"})
    assert run["question"] == "如何減少預約取消？"
    assert run["discovery_round"] == 2
    assert run["pending_gate"]["id"] == "expert_questionnaire:2"
    roadmap = [d for d in run["decisions"] if d["kind"] == "roadmap_decision"]
    assert roadmap == [{**roadmap[0], "decision": "pivot", "reason": "痛點不夠痛", "version": "concept-r1"}]

    run = _post(client, run, "questionnaire", {"answer": "第二輪答案", "gate_id": "expert_questionnaire:2"})
    assert run["concept"]["version"] == "concept-r2"
    run = _post(client, run, "roadmap-decision", {"decision": "gather_evidence", "reason": "要更多證據"})
    assert run["discovery_round"] == 3 and run["question"] == "如何減少預約取消？"


def test_roadmap_stop_closes_run(client):
    run = _to_roadmap(client)
    run = _post(client, run, "roadmap-decision", {"decision": "stop", "reason": "市場太小"})
    assert run["status"] == "stopped"
    assert run["stage"] == "closed"
    assert run["pending_gate"] is None


# ---------------------------- 1→100 做測試 ----------------------------

def test_advance_hands_off_and_locks_test_round(client):
    run = _to_usability(client)
    assert run["stage"] == "testing"
    handoff = run["handoff"]
    assert handoff["source"] == "discovery" and handoff["source_version"] == "concept-r1"
    assert handoff["approved_by_gate"] == "roadmap_decision:1"
    assert handoff["audience"] and handoff["hypotheses"] and handoff["success_criteria"]
    assert handoff["evidence_links"][0].startswith("concept-r1#ev-")
    assert [p["version"] for p in run["prototypes"]] == ["v1"]
    assert run["internal_test"]["label"] == "AI 觀察"
    assert run["test_plan"]["success_criteria"] and run["test_plan"]["retest_threshold"]
    assert run["test_rounds"][0] | {"locked_at": None} == {
        "round_id": "round-1", "kind": "usability", "prototype_version": "v1",
        "test_conditions_version": "tc-1", "locked_at": None}
    assert run["pending_gate"]["kind"] == "usability_test"
    # 派工順序：#3 Demo → #1 內測 → #1 規劃測試
    assert [c["task"] for c in run["usage"]["calls"]][-3:] == ["demo", "internal_test", "test_plan"]


def test_changed_test_conditions_are_saved_as_new_version(client):
    run = _to_usability(client)
    run = _post(client, run, "usability-test", {"sessions": 4, "observations": "少一位受測者",
                                                "test_conditions_changes": "樣本改為 4 人"})
    assert [c["version"] for c in run["test_conditions"]] == ["tc-1", "tc-2"]
    assert run["test_conditions"][1]["based_on"] == "tc-1"
    assert run["usability_results"]["test_conditions_version"] == "tc-2"
    assert run["analysis_report"]["issues"]
    assert run["stage"] == "revision"


# ---------------------------- 1→100 做改版 ----------------------------

def test_full_flow_to_delivery_and_launch_outcome(client):
    run = _to_usability(client)
    run = _post(client, run, "usability-test", {"sessions": 5, "observations": "5 位都找不到入口"})
    assert run["pending_gate"]["kind"] == "plan_selection"
    assert run["pending_gate"]["options"] == ["plan-A", "plan-B", "plan-C"]
    assert all(plan["difficulty"] in ("low", "medium", "high") for plan in run["plans"])

    run = _post(client, run, "plan-selection", {"plan_id": "plan-B", "reason": "改動小、影響大"})
    assert run["selected_plan"]["id"] == "plan-B"
    assert [p["version"] for p in run["prototypes"]] == ["v1", "v2"]
    retest = run["retests"][0]
    assert (retest["baseline_version"], retest["new_version"], retest["test_conditions_version"]) == (
        "v1", "v2", "tc-1")
    assert run["pending_gate"]["kind"] == "adoption_decision"

    run = _post(client, run, "adoption-decision", {"decision": "adopt", "reason": "複測達標"})
    assert run["deliverable"]["kind"] == "final_report" and run["deliverable"]["prd"]
    assert run["stage"] == "delivered"
    assert run["pending_gate"]["kind"] == "launch_outcome"

    run = _post(client, run, "outcome", {"metrics": "預約完成率 +15%", "observation_period": "2 週",
                                         "feedback_source": "客服紀錄"})
    assert run["status"] == "completed" and run["stage"] == "closed"
    assert run["outcome"]["linked_decision"] == "adoption_decision:1"
    assert [d["kind"] for d in run["decisions"]] == [
        "expert_questionnaire", "roadmap_decision", "usability_test", "plan_selection",
        "adoption_decision", "launch_outcome"]


def test_revise_loops_back_to_new_plans(client):
    run = _to_adoption(client)
    run = _post(client, run, "adoption-decision", {"decision": "revise", "reason": "想再試一版"})
    assert run["revision_round"] == 2
    assert run["pending_gate"]["id"] == "plan_selection:2"
    run = _post(client, run, "plan-selection", {"plan_id": "plan-A", "reason": "換方案",
                                                "gate_id": "plan_selection:2"})
    assert [p["version"] for p in run["prototypes"]] == ["v1", "v2", "v3"]
    assert run["retests"][-1]["baseline_version"] == "v2"


def test_not_met_cannot_be_adopted_and_abandon_writes_decision_report(client, monkeypatch):
    monkeypatch.setitem(agent_0.AGENT_HANDLERS, "retest",
                        lambda ctx: {"summary": "未達標", "verdict": "not_met", "sample_size": 5})
    run = _to_adoption(client)
    assert run["pending_gate"]["options"] == ["revise", "abandon"]
    _post(client, run, "adoption-decision", {"decision": "adopt", "reason": "硬上"}, status=422)
    run = _post(client, run, "adoption-decision", {"decision": "abandon", "reason": "成本太高"})
    assert run["deliverable"]["kind"] == "decision_report"
    assert run["status"] == "completed" and run["pending_gate"] is None


def test_unknown_plan_is_rejected(client):
    run = _to_usability(client)
    run = _post(client, run, "usability-test", {"sessions": 5, "observations": "找不到入口"})
    _post(client, run, "plan-selection", {"plan_id": "plan-Z", "reason": "?"}, status=422)


def test_existing_product_starts_in_testing_and_next_round_links_parent(client):
    run = _start(client, entry="existing_product",
                 existing_product={"name": "預約 App", "description": "已上線的預約功能"})
    assert run["stage"] == "testing"
    assert run["handoff"]["source"] == "existing_product"
    assert run["research_tasks"] == []
    assert run["pending_gate"]["kind"] == "usability_test"
    assert client.post(RUNS, json={"question": QUESTION, "entry": "existing_product"}).status_code == 422

    parent = _to_adoption(client)
    _post(client, parent, "adoption-decision", {"decision": "adopt", "reason": "達標"})
    child = _start(client, parent_run_id=parent["id"])
    assert child["entry"] == "existing_product"
    assert child["parent_run_id"] == parent["id"]
    assert child["handoff"]["product"]["current_version"] == "v2"


def test_next_round_requires_delivered_parent(client):
    parent = _to_roadmap(client)
    response = client.post(RUNS, json={"question": QUESTION, "parent_run_id": parent["id"]})
    assert response.status_code == 409


# ---------------------------- 三階段共用 ----------------------------

def test_unknown_data_level_routes_everything_to_local(client):
    run = _start(client)
    assert run["data_level"] == "sensitive"
    assert {c["route"] for c in run["usage"]["calls"]} == {"local"}


def test_public_discovery_goes_cloud_but_prototype_and_human_data_stay_local(client):
    run = _to_usability(client, data_level="public")
    routes = {c["task"]: c["route"] for c in run["usage"]["calls"]}
    assert routes["plan_research"] == routes["pain_points"] == "cloud"
    assert routes["demo"] == routes["internal_test"] == routes["test_plan"] == "local"


def test_pii_in_question_forces_sensitive_and_is_redacted(client):
    run = _start(client, question="請聯絡 0912345678 的受訪者", data_level="public")
    assert run["data_level"] == "sensitive"
    assert "0912345678" not in run["question"]


def test_model_choice_follows_task_complexity(client):
    run = _start(client, data_level="public")
    tiers = {c["task"]: (c["tier"], c["model"]) for c in run["usage"]["calls"]}
    assert tiers["pain_points"] == ("cheap", agent_0.MODELS[("cloud", "cheap")])
    assert tiers["scenario_simulation"] == ("strong", agent_0.MODELS[("cloud", "strong")])


@needs_llm
def test_local_failure_never_falls_back_to_cloud(client, monkeypatch):
    stub = StubLLM(reply={"tasks": ["pain_points"], "reason": "只做痛點"})
    set_llm(stub)
    monkeypatch.setattr(agent_0, "LOCAL_BASE_URL", "")
    run = _start(client)                          # 分級不明 → 機敏 → 地端
    assert run["status"] == "failed"
    assert run["failure"]["kind"] == "local_unavailable"
    assert run["failure"]["node"] == "plan_research"
    assert stub.calls == []                       # 沒有改送雲端


@needs_llm
def test_cloud_planner_uses_llm_and_records_estimated_cost(client):
    stub = StubLLM(reply={"tasks": ["pain_points"], "reason": "只做痛點"})
    set_llm(stub)
    run = _start(client, data_level="public")
    assert len(stub.calls) == 1
    assert [t["kind"] for t in run["research_tasks"]] == ["pain_points"]
    plan_call = run["usage"]["calls"][0]
    assert plan_call["generator"] == agent_0.MODELS[("cloud", "cheap")]
    assert plan_call["cost_usd"] > 0 and plan_call["estimated"] is True
    assert run["usage"]["spent_usd"] == plan_call["cost_usd"]


def test_budget_blocks_billable_work_but_manual_flow_still_works(client):
    run = _start(client, data_level="public", budget_usd=0)
    assert run["status"] == "blocked_budget"
    assert run["failure"]["node"] == "plan_research"
    assert run["usage"]["calls"][-1]["status"] == "budget_exceeded"

    run = _post(client, run, "manual-result", {"result": "人工決定三項研究都做"})
    # 人工補上拆解結果後，下一個計費任務仍會被擋
    assert run["status"] == "blocked_budget" and run["failure"]["node"] == "research_pain_points"
    assert run["usage"]["calls"][0]["status"] == "budget_exceeded"

    response = client.put(f"{RUNS}/{run['id']}/budget", json={"budget_usd": 1})
    assert response.json()["usage"]["budget_usd"] == 1
    run = _post(client, run, "retry", {})
    assert run["status"] == "waiting_for_human"
    assert run["pending_gate"]["kind"] == "expert_questionnaire"


def test_failure_can_be_retried(client, monkeypatch):
    original = agent_0.AGENT_HANDLERS["concept"]

    def fail(ctx):
        raise RuntimeError("模型掛了")

    monkeypatch.setitem(agent_0.AGENT_HANDLERS, "concept", fail)
    run = _to_roadmap(client)
    assert run["status"] == "failed"
    assert run["failure"] | {"at": None} == {
        "node": "concept_and_roadmap", "kind": "failed", "reason": "#1 產出概念＋roadmap 失敗：模型掛了",
        "retryable": True, "manual_allowed": True, "at": None}
    # 已回覆的問卷重送不會重跑，也不會被當成新答案
    assert _post(client, run, "questionnaire", {"answer": ANSWER})["status"] == "failed"
    _post(client, run, "questionnaire", {"answer": "別的答案"}, status=409)

    monkeypatch.setitem(agent_0.AGENT_HANDLERS, "concept", original)
    run = _post(client, run, "retry", {})
    assert run["status"] == "waiting_for_human" and run["concept"]["version"] == "concept-r1"
    _post(client, run, "retry", {}, status=409)


def test_manual_result_replaces_failed_step(client, monkeypatch):
    monkeypatch.setitem(agent_0.AGENT_HANDLERS, "concept",
                        lambda ctx: (_ for _ in ()).throw(RuntimeError("壞了")))
    run = _to_roadmap(client)
    run = _post(client, run, "manual-result", {"result": "研究員手寫的概念，電話 0912345678"})
    assert run["status"] == "waiting_for_human"
    assert run["concept"]["generator"] == "manual"
    assert "0912345678" not in run["concept"]["summary"]
    assert run["usage"]["calls"][-1]["status"] == "manual"


def test_timeout_is_reported_with_reason(client, monkeypatch):
    monkeypatch.setattr(agent_0, "TASK_TIMEOUT_S", 0.05)
    monkeypatch.setitem(agent_0.AGENT_HANDLERS, "pain_points",
                        lambda ctx: time.sleep(0.3) or {"summary": "太慢"})
    run = _start(client)
    assert run["failure"]["kind"] == "timeout"
    assert "超過 0.05 秒" in run["failure"]["reason"]
    assert run["current_step"] == "research_pain_points"


def test_idempotency_key_creates_one_run(client):
    first = _start(client, idempotency_key="abc")
    second = _start(client, idempotency_key="abc")
    assert first["id"] == second["id"]
    assert _start(client)["id"] != first["id"]


def test_concurrent_identical_submissions_run_once(client, monkeypatch):
    calls = []
    original = agent_0.AGENT_HANDLERS["concept"]

    def record(ctx):
        calls.append(ctx.state["questionnaire_answer"])
        time.sleep(0.05)
        return original(ctx)

    monkeypatch.setitem(agent_0.AGENT_HANDLERS, "concept", record)
    run = _start(client)
    path = f"{RUNS}/{run['id']}/questionnaire"
    with ThreadPoolExecutor(max_workers=4) as workers:
        responses = list(workers.map(lambda _: client.post(path, json={"answer": ANSWER}), range(4)))
    assert [r.status_code for r in responses] == [200] * 4
    assert all(r.json() == responses[0].json() for r in responses)
    assert calls == [ANSWER]
    assert client.post(path, json={"answer": "不同的答案"}).status_code == 409


def test_submitting_wrong_gate_is_rejected(client):
    run = _start(client)
    _post(client, run, "roadmap-decision", {"decision": "advance", "reason": "x"}, status=409)
    _post(client, run, "questionnaire", {"answer": ANSWER, "gate_id": "expert_questionnaire:9"}, status=409)


def test_background_mode_queues_and_can_be_polled(monkeypatch):
    wf = agent_0.ResearchWorkflow(wait_for_jobs=False)
    monkeypatch.setattr(agent_0, "research_workflow", wf)
    try:
        client = TestClient(app)
        run = client.post(RUNS, json={"question": QUESTION}).json()
        assert run["status"] in ("queued", "running", "waiting_for_human")
        for _ in range(100):
            run = client.get(f"{RUNS}/{run['id']}").json()
            if run["status"] == "waiting_for_human":
                break
            time.sleep(0.02)
        assert run["pending_gate"]["kind"] == "expert_questionnaire"
    finally:
        wf.close()


def test_invalid_and_unauthorized_requests_do_not_advance_run(client):
    assert client.post(RUNS, json={"question": "  "}).status_code == 422
    run = _start(client)
    path = f"{RUNS}/{run['id']}"
    assert client.post(f"{path}/questionnaire", json={"answer": "  "}).status_code == 422
    assert client.get(f"{RUNS}/missing").status_code == 404
    assert client.post(f"{RUNS}/missing/questionnaire", json={"answer": ANSWER}).status_code == 404

    app.dependency_overrides[get_current_user] = lambda: User(id="other", role="researcher")
    try:
        assert client.get(path).status_code == 404
        assert client.post(f"{path}/questionnaire", json={"answer": ANSWER}).status_code == 404
        assert client.post(f"{path}/retry").status_code == 404
    finally:
        del app.dependency_overrides[get_current_user]

    app.dependency_overrides[get_current_user] = lambda: User(id="dev-researcher", role="team")
    try:
        assert client.get(path).status_code == 403
    finally:
        del app.dependency_overrides[get_current_user]

    assert client.get(path).json() == run
