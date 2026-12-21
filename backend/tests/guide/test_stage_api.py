"""GET /guide/stage：用真的 API 一步步走完一條 1→100 流程，看階段軌跟著前進（FR-GUIDE-01～04）。"""

import pytest
from fastapi.testclient import TestClient

from insightdock.core.contracts import Sensitivity
from insightdock.modules.guide.service import GuideService, guide_run_id

from ..conftest import make_env, seed_two_projects


def h(user, **extra):
    return {"X-Demo-User": user, **extra}


@pytest.fixture
def app_client(monkeypatch):
    from insightdock import main

    monkeypatch.delenv("DATABASE_URL", raising=False)
    return TestClient(main.create_app())


def _project(client, user, prefix):
    items = client.get("/api/v1/projects", headers=h(user)).json()["items"]
    return next(p["id"] for p in items if p["name"].startswith(prefix))


def stage(client, pid, user="alice"):
    r = client.get(f"/api/v1/projects/{pid}/guide/stage", headers=h(user))
    assert r.status_code == 200, r.text
    return r.json()


def test_one_to_hundred_flow_moves_the_stage_rail_forward_step_by_step(app_client):
    c = app_client
    pid = _project(c, "alice", "專案丙")
    base = f"/api/v1/projects/{pid}"
    s = stage(c, pid)
    assert s["path"] == "one_to_hundred"
    assert [x["label"] for x in s["stages"]] == ["測試計畫", "AI 預檢", "證據判定", "改版方案", "複測對照", "交付"]
    assert s["current_stage"] == "precheck"  # 種子已有完整計畫
    assert [x["status"] for x in s["stages"]] == ["done", "current"] + ["upcoming"] * 4
    assert s["next_actions"][0]["action_id"] == "act-precheck-run"

    # 啟動預檢（受理就算開始）→ 證據判定
    rnd = c.get(f"{base}/rounds", headers=h("alice")).json()["items"][0]
    proto = c.get(f"{base}/prototype-versions", headers=h("alice")).json()["items"][0]
    plan_id = rnd["test_plan_ref"]["id"]
    run = c.post(f"{base}/runs", headers=h("alice"), json={
        "task_type": "precheck", "input_refs": [rnd["test_plan_ref"], {"id": proto["id"], "version": 3}],
    })
    assert run.status_code == 202
    s = stage(c, pid)
    assert s["current_stage"] == "triage"
    assert s["next_actions"][0]["action_id"] == "act-triage-evidence"  # 還沒有真人觀察

    # 登錄真人觀察、連到問題、判定為支持 → 改版方案
    issue = next(i for i in c.get(f"{base}/issues", headers=h("alice")).json()["items"] if i["title"] == "找不到入口")
    ev = c.post(f"{base}/evidence", headers=h("alice", **{"Idempotency-Key": "g-ev"}), json={
        "content": "P1：找了一分鐘才看到年繳", "question_or_task_ref": {"id": plan_id, "version": 1},
        "round_ref": {"id": rnd["id"], "version": 1}, "consent_scope": "受測同意：研究用途",
        "reviewer_id": "rev-A", "prototype_version_ref": {"id": proto["id"], "version": 3},
    }).json()
    assert c.post(f"{base}/issues/{issue['id']}/evidence-links", headers=h("alice", **{"Idempotency-Key": "g-l"}),
                  json={"evidence_ref": {"id": ev["id"], "version": 1}, "expected_prev_version": 1}).status_code == 201
    s = stage(c, pid)
    assert s["current_stage"] == "triage" and "3 個候選問題未判定" in s["next_actions"][0]["detail"]
    assert c.post(f"{base}/issues/{issue['id']}/judgments", headers=h("alice", **{"Idempotency-Key": "g-j"}), json={
        "verdict": "supported", "reason": "多位受測者找不到年繳入口", "evidence_ids": [{"id": ev["id"], "version": 1}],
    }).status_code == 201
    s = stage(c, pid)
    assert s["current_stage"] == "redesign"
    assert s["next_actions"][0]["action_id"] == "act-redesign-submit"

    # 提交方案 → 等 PM 核可
    prop = c.post(f"{base}/issues/{issue['id']}/proposals", headers=h("alice", **{"Idempotency-Key": "g-p"}), json={
        "change_summary": "年繳放到頁面頂端", "expected_improvement": "更容易找到",
        "new_prototype": {"label": "v4b", "url": "https://demo.example/v4b"},
    })
    assert prop.status_code == 201, prop.text
    s = stage(c, pid)
    assert s["current_stage"] == "redesign"
    assert s["waiting_for"] == {"who": "PM", "what": "核可改版方案"}
    assert [a["action_id"] for a in s["next_actions"]] == ["act-redesign-approve"]
    assert s["next_actions"][0]["route"] == "redesign"  # 只導向頁面，沒有代按核可的動作
    assert "待核可" in s["summary"]

    # PM 核可 → 複測對照
    assert c.post(f"{base}/proposals/{prop.json()['id']}/approval", headers=h("bob", **{"Idempotency-Key": "g-a"}),
                  json={"outcome": "approved"}).status_code == 201
    s = stage(c, pid)
    assert s["current_stage"] == "compare"
    assert [x["status"] for x in s["stages"]] == ["done"] * 4 + ["current", "upcoming"]
    assert s["next_actions"][0]["action_id"] == "act-compare-run"


def test_zero_to_one_project_shows_its_own_four_stages(app_client):
    c = app_client
    pid = _project(c, "alice", "專案甲")
    s = stage(c, pid)
    assert s["path"] == "zero_to_one"
    assert [x["label"] for x in s["stages"]] == ["研究設定", "證據判定", "方向決策", "交接"]
    statuses = [x["status"] for x in s["stages"]]
    assert statuses.count("current") == 1
    i = statuses.index("current")  # 前面都完成、後面都未開始（種子是否已有研究設定，目前階段會不同）
    assert statuses[:i] == ["done"] * i and statuses[i + 1:] == ["upcoming"] * (3 - i)
    assert s["current_stage"] == s["stages"][i]["key"] and s["current_stage"] in {"kickoff", "triage"}
    assert s["next_actions"][0]["action_id"].startswith("act-")


def test_stage_is_member_only_and_needs_an_identity(app_client):
    pid = _project(app_client, "alice", "專案丙")
    assert app_client.get(f"/api/v1/projects/{pid}/guide/stage", headers=h("carol")).status_code == 404
    assert app_client.get(f"/api/v1/projects/{pid}/guide/stage").status_code == 401
    assert app_client.get("/api/v1/projects/project_nope/guide/stage", headers=h("alice")).status_code == 404


def test_same_state_gives_the_same_stage_for_every_member(app_client):
    pid = _project(app_client, "alice", "專案丙")
    a, b = stage(app_client, pid, "alice"), stage(app_client, pid, "bob")
    a["ai"].pop("checked_at"), b["ai"].pop("checked_at")
    assert a == b


def test_openapi_types_the_stage_response(app_client):
    schemas = app_client.get("/openapi.json").json()["components"]["schemas"]
    assert {"StageOut", "StageViewOut", "ActionOut", "AiStatusOut", "WaitingForOut"} <= set(schemas)


# ---- AI 可用性：階段軌不受影響（FR-GUIDE-04）----
def _service(env):
    c = env.core
    return GuideService(c.objects, c.access, c.decisions, c.runs, c.exports, c.gateway, c.gateway._clock)


def test_stage_is_identical_whether_or_not_the_model_works_and_ai_status_follows_the_last_call():
    env = make_env()
    pid = seed_two_projects(env)["乙"]
    svc = _service(env)
    before = svc.stage("carol", pid)
    assert before.ai.status == "available"  # 從未呼叫：視為可用
    env.model.onprem_available = False
    try:
        env.core.gateway.complete(project_id=pid, run_id=guide_run_id(pid), sensitivity=Sensitivity.unknown, prompt="x")
    except Exception:  # noqa: BLE001  模擬 guide 的呼叫失敗
        pass
    down = svc.stage("carol", pid)
    assert down.ai.status == "unavailable" and down.ai.reason
    assert down.result == before.result  # 階段與下一步完全相同
    assert env.model.external_call_count() == 0
    env.model.onprem_available = True
    env.core.gateway.complete(project_id=pid, run_id=guide_run_id(pid), sensitivity=Sensitivity.unknown, prompt="x")
    assert svc.stage("carol", pid).ai.status == "available"


def test_budget_reached_is_reported_and_the_stage_rail_still_works():
    env = make_env(budget_limit=0.5, cost_per_call=0.6)
    pid = seed_two_projects(env)["乙"]
    svc = _service(env)
    gw = env.core.gateway
    gw.complete(project_id=pid, run_id=guide_run_id(pid), sensitivity=Sensitivity.unknown, prompt="x")
    with pytest.raises(Exception):  # noqa: B017  第二次被預算擋
        gw.complete(project_id=pid, run_id=guide_run_id(pid), sensitivity=Sensitivity.unknown, prompt="x")
    report = svc.stage("carol", pid)
    assert report.ai.status == "budget_exhausted" and "預算" in report.ai.reason
    assert report.result.current_stage == "plan" and report.result.next_actions  # 照常


def test_other_projects_calls_do_not_change_this_projects_ai_status():
    env = make_env()
    projects = seed_two_projects(env)
    svc = _service(env)
    env.model.onprem_available = False
    try:
        env.core.gateway.complete(project_id=projects["甲"], run_id=guide_run_id(projects["甲"]), sensitivity=Sensitivity.unknown, prompt="x")
    except Exception:  # noqa: BLE001
        pass
    assert svc.stage("alice", projects["甲"]).ai.status == "unavailable"
    assert svc.stage("carol", projects["乙"]).ai.status == "available"
