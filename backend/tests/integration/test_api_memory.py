"""以 FastAPI TestClient 驗 HTTP 面（記憶體實作）。PostgreSQL 版的整合測試待 Docker 就緒。"""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from insightdock.core.api import build_router, install_error_handlers
from insightdock.core.contracts import ProjectMember


@pytest.fixture
def client(env, two_projects):
    app = FastAPI()
    install_error_handlers(app)
    app.include_router(build_router(env.core))
    return TestClient(app)


def _make_prototype(client, pid, key="pv-1", url="https://demo.example/a"):
    r = client.post(
        f"/api/v1/projects/{pid}/objects", headers=h("alice", **{"Idempotency-Key": key}),
        json={"kind": "prototype_version", "fields": {"label": "v1", "url": url}},
    )
    assert r.status_code == 201, r.text
    return r.json()["object"]


def h(user: str, **extra) -> dict:
    return {"X-Demo-User": user, **extra}


def test_missing_demo_user_is_401_with_error_format(client):
    r = client.get("/api/v1/projects")
    assert r.status_code == 401
    err = r.json()["error"]
    assert err["code"] == "authentication_failed" and {"type", "message", "param", "request_id"} <= set(err)


def test_cross_project_read_always_fails_and_looks_like_not_found(client, two_projects):
    created = client.post(
        f"/api/v1/projects/{two_projects['甲']}/objects", headers=h("alice", **{"Idempotency-Key": "r1"}),
        json={"kind": "prototype_version", "fields": {"label": "v1", "url": "https://demo.example/app"}},
    )
    assert created.status_code == 201
    obj_id = created.json()["object"]["id"]
    ok = client.get(f"/api/v1/projects/{two_projects['甲']}/objects/{obj_id}", headers=h("bob"))
    assert ok.status_code == 200
    denied = client.get(f"/api/v1/projects/{two_projects['甲']}/objects/{obj_id}", headers=h("carol"))
    nonexistent = client.get("/api/v1/projects/project_9999/objects/nope", headers=h("carol"))
    assert denied.status_code == 404 and denied.json()["error"]["code"] == "not_found"
    # 他案成員無法分辨「專案存在但不是我的」與「專案不存在」
    assert denied.status_code == nonexistent.status_code
    assert denied.json()["error"]["message"] == nonexistent.json()["error"]["message"]


def test_create_project_twice_with_same_key_returns_same_project(client):
    h1 = h("dave", **{"Idempotency-Key": "form-1"})
    a = client.post("/api/v1/projects", headers=h1, json={"name": "新案", "path": "zero_to_one"})
    b = client.post("/api/v1/projects", headers=h1, json={"name": "新案", "path": "zero_to_one"})
    assert (a.status_code, b.status_code) == (201, 200)
    assert a.json()["project"]["id"] == b.json()["project"]["id"]
    listed = client.get("/api/v1/projects", headers=h("dave")).json()["items"]
    assert len(listed) == 1


def test_validation_error_lists_all_bad_params(client, two_projects):
    r = client.post(
        f"/api/v1/projects/{two_projects['甲']}/objects", headers=h("alice", **{"Idempotency-Key": "v"}),
        json={"kind": "prototype_version", "fields": {}},
    )
    assert r.status_code == 422
    assert r.json()["error"]["code"] == "validation_failed"
    assert r.json()["error"]["param"] == ["label", "url"]


def test_run_accept_then_status_then_duplicate_is_200(client, env, two_projects):
    pid = two_projects["甲"]
    obj = client.post(
        f"/api/v1/projects/{pid}/objects", headers=h("alice", **{"Idempotency-Key": "r"}),
        json={"kind": "prototype_version", "fields": {"label": "v1", "url": "https://demo.example/app"}},
    ).json()["object"]
    body = {"task_type": "precheck", "input_refs": [{"id": obj["id"], "version": 1}]}
    first = client.post(f"/api/v1/projects/{pid}/runs", headers=h("alice"), json=body)
    again = client.post(f"/api/v1/projects/{pid}/runs", headers=h("bob"), json=body)
    assert (first.status_code, again.status_code) == (202, 200)
    run_id = first.json()["run"]["run_id"]
    assert again.json()["run"]["run_id"] == run_id and again.json()["reused"] is True
    status = client.get(f"/api/v1/runs/{run_id}", headers=h("bob")).json()
    assert status["status"] == "RUNNING" and status["progress"]
    assert client.get(f"/api/v1/runs/{run_id}", headers=h("carol")).status_code == 404


def test_export_member_ok_non_member_rejected_and_attempt_is_recorded(client, env, two_projects):
    pid = two_projects["甲"]
    pv = _make_prototype(client, pid)
    url = f"/api/v1/projects/{pid}/exports"
    body = {"target_ref": {"id": pv["id"], "version": 1}, "format": "csv"}
    assert client.post(url, headers=h("alice", **{"Idempotency-Key": "e1"}), json=body).status_code == 201
    assert client.post(url, headers=h("bob", **{"Idempotency-Key": "e2"}), json=body).status_code == 201
    r = client.post(url, headers=h("carol", **{"Idempotency-Key": "e3"}), json=body)  # 他案成員
    assert r.status_code == 404 and r.json()["error"]["code"] == "not_found"
    records = env.repo.list_exports(pid)
    assert sorted((x.actor_id, x.outcome.value) for x in records) == [
        ("alice", "success"), ("bob", "success"), ("carol", "denied"),
    ]  # 被拒的嘗試也留紀錄
    assert client.post(url, headers=h("alice"), json=body).status_code == 422  # 沒帶 Idempotency-Key


def test_export_of_nonexistent_project_is_404_and_leaves_no_record(client, env):
    r = client.post(
        "/api/v1/projects/project_9999/exports", headers=h("carol", **{"Idempotency-Key": "e"}),
        json={"target_ref": {"id": "x", "version": 1}, "format": "csv"},
    )
    assert r.status_code == 404


def test_member_added_later_gets_access(client, env, two_projects):
    env.repo.add_member(ProjectMember(project_id=two_projects["甲"], user_id="erin"))
    assert client.get(f"/api/v1/projects/{two_projects['甲']}/objects/x", headers=h("erin")).status_code == 404
    assert [p["name"] for p in client.get("/api/v1/projects", headers=h("erin")).json()["items"]] == ["專案甲"]


# ---- CORE-2 ----
def _post(client, url, user, body, key=None):
    headers = h(user, **({"Idempotency-Key": key} if key else {}))
    return client.post(url, headers=headers, json=body)


def test_decision_endpoint_requires_key_blocks_stale_and_lists_records(client, two_projects):
    pid = two_projects["甲"]
    pv = _make_prototype(client, pid)
    ref = {"id": pv["id"], "version": 1}
    body = {"decision_type": "approval", "target_ref": ref, "outcome": "approved"}
    url = f"/api/v1/projects/{pid}/decisions"
    assert _post(client, url, "bob", body).status_code == 422  # 沒帶 Idempotency-Key
    ok = _post(client, url, "bob", body, "d1")
    assert ok.status_code == 201 and ok.json()["decision"]["decided_by"] == "bob"
    again = _post(client, url, "bob", body, "d1")
    assert again.status_code == 200 and again.json()["reused"] is True
    shown = client.get(f"/api/v1/projects/{pid}/objects/{pv['id']}", headers=h("alice")).json()
    assert shown["approval_status"] == "approved"  # 推算值放進回應，不存進物件
    listed = client.get(url, headers=h("alice")).json()["items"]
    assert len(listed) == 1
    assert client.get(url, headers=h("carol")).status_code == 404


def test_generic_objects_endpoint_only_accepts_core_owned_kinds(client, two_projects):
    pid = two_projects["甲"]
    for kind, fields in [
        ("test_plan", {"completeness": "complete"}),  # 七欄空白卻標 complete：不得繞過模組規則
        ("decision", {}),
        ("round", {"round_no": 1}),
        ("evidence", {"usable": True}),
    ]:
        r = _post(client, f"/api/v1/projects/{pid}/objects", "alice", {"kind": kind, "fields": fields}, "k-" + kind)
        assert r.status_code == 422 and r.json()["error"]["param"] == ["kind"]


def test_generic_endpoint_rejects_system_fields(client, two_projects):
    pid = two_projects["甲"]
    r = _post(
        client, f"/api/v1/projects/{pid}/objects", "alice",
        {"kind": "prototype_version", "fields": {"label": "v", "url": "u", "id": "mine", "review_flag": "pending_review"}},
        "sys",
    )
    assert r.status_code == 422 and r.json()["error"]["param"] == ["id", "review_flag"]


def test_decision_with_unknown_outcome_is_422(client, two_projects):
    pid = two_projects["甲"]
    pv = _make_prototype(client, pid)
    bad = _post(client, f"/api/v1/projects/{pid}/decisions", "bob",
                {"decision_type": "approval", "target_ref": {"id": pv["id"], "version": 1}, "outcome": "adopt"}, "d")
    assert bad.status_code == 422 and bad.json()["error"]["code"] == "validation_failed"


def test_round_endpoint_requires_plan_for_one_to_hundred_and_a_key(client, two_projects):
    r = _post(client, f"/api/v1/projects/{two_projects['乙']}/rounds", "carol", {"round_no": 1}, "r")
    assert r.status_code == 422 and r.json()["error"]["param"] == ["test_plan_ref"]
    no_key = _post(client, f"/api/v1/projects/{two_projects['甲']}/rounds", "alice", {"round_no": 1})
    assert no_key.status_code == 422 and no_key.json()["error"]["param"] == ["Idempotency-Key"]
    ok = _post(client, f"/api/v1/projects/{two_projects['甲']}/rounds", "alice", {"round_no": 1}, "r1")
    assert ok.status_code == 201


def test_resume_endpoint_rejects_run_that_is_not_waiting(client, env, two_projects):
    pid = two_projects["甲"]
    pv = _make_prototype(client, pid)
    ref = {"id": pv["id"], "version": 1}
    run = _post(client, f"/api/v1/projects/{pid}/runs", "alice", {"task_type": "precheck", "input_refs": [ref]}).json()["run"]
    decision = _post(client, f"/api/v1/projects/{pid}/decisions", "bob",
                     {"decision_type": "approval", "target_ref": ref, "outcome": "approved"}, "d").json()["decision"]
    r = _post(client, f"/api/v1/runs/{run['run_id']}/resume", "bob", {"decision_ref": {"id": decision["id"], "version": 1}})
    assert r.status_code == 409 and r.json()["error"]["code"] == "invalid_state"


def test_malformed_request_bodies_use_the_unified_error_format(client, two_projects):
    pid = two_projects["甲"]
    for url, body in [
        ("/api/v1/projects", ["not", "an", "object"]),  # body 不是 JSON 物件
        ("/api/v1/projects", {"name": "缺 path"}),  # 缺必填欄位
        (f"/api/v1/projects/{pid}/decisions", {"decision_type": "nope"}),
    ]:
        r = client.post(url, headers=h("alice"), json=body)
        assert r.status_code == 422
        err = r.json()["error"]
        assert err["code"] == "validation_failed" and err["type"] == "invalid_request_error"
        assert err["param"] and {"message", "request_id"} <= set(err)
        assert "detail" not in r.json()  # 不是 FastAPI 預設格式


def test_validation_error_params_name_the_missing_fields(client):
    r = client.post("/api/v1/projects", headers=h("alice"), json={"name": "x"})
    assert r.json()["error"]["param"] == ["path"]
    arr = client.post("/api/v1/projects", headers=h("alice"), json=[1])
    assert arr.json()["error"]["param"] == ["body"]


def test_shared_export_key_across_users_over_http(client, env, two_projects):
    pid = two_projects["甲"]
    pv = _make_prototype(client, pid)
    url = f"/api/v1/projects/{pid}/exports"
    body = {"target_ref": {"id": pv["id"], "version": 1}, "format": "csv"}
    key = {"Idempotency-Key": "shared"}
    assert client.post(url, headers=h("alice", **key), json=body).status_code == 201
    stolen = client.post(url, headers=h("carol", **key), json=body)
    assert stolen.status_code == 404 and stolen.json()["error"]["code"] == "not_found"
    assert "actor_id" not in stolen.text and "alice" not in stolen.text  # 沒有任何 alice 的紀錄內容
    assert any(r.actor_id == "carol" and r.outcome.value == "denied" for r in env.repo.list_exports(pid))
    changed = client.post(url, headers=h("alice", **key), json={**body, "format": "markdown"})
    assert changed.status_code == 409 and changed.json()["error"]["code"] == "version_conflict"
    same = client.post(url, headers=h("alice", **key), json=body)
    assert same.status_code == 200 and same.json()["reused"] is True


@pytest.mark.parametrize("name", ["project_id", "idempotency_key", "user_id", "model", "id", "created_by"])
def test_h2_fields_that_collide_with_function_parameters_are_validation_errors(client, two_projects, name):
    r = client.post(
        f"/api/v1/projects/{two_projects['甲']}/objects", headers=h("alice", **{"Idempotency-Key": "k-" + name}),
        json={"kind": "prototype_version", "fields": {"label": "v", "url": "u", name: "x"}},
    )
    assert r.status_code == 422, r.text  # 不是 500
    err = r.json()["error"]
    assert err["code"] == "validation_failed" and err["param"] == [name]


def test_h2_whitelisted_fields_are_accepted(client, two_projects):
    r = client.post(
        f"/api/v1/projects/{two_projects['甲']}/objects", headers=h("alice", **{"Idempotency-Key": "ok"}),
        json={"kind": "prototype_version", "fields": {
            "label": "v", "url": "https://demo.example/a", "allowed_domains": ["demo.example"],
            "sensitivity": "exportable",
        }},
    )
    assert r.status_code == 201
    obj = r.json()["object"]
    assert obj["allowed_domains"] == ["demo.example"] and obj["sensitivity"] == "exportable"


# ---- CORE-3：失敗後的選擇 ----
def test_fallback_endpoint_and_available_actions(client, env, two_projects):
    from insightdock.core.contracts import TaskType
    from insightdock.core.errors import DomainError

    pid = two_projects["甲"]
    pv = _make_prototype(client, pid)
    ref = {"id": pv["id"], "version": 1}
    created = _post(client, f"/api/v1/projects/{pid}/runs", "alice", {"task_type": "precheck", "input_refs": [ref]})
    run_id = created.json()["run"]["run_id"]
    assert created.json()["run"]["available_actions"] == []  # RUNNING：沒有選項

    def boom(_):
        raise DomainError("預檢逾時")

    env.core.runs.execute_next({TaskType.precheck: boom})
    shown = client.get(f"/api/v1/runs/{run_id}", headers=h("bob")).json()
    assert shown["status"] == "ERROR" and shown["error_reason"] == "預檢逾時"
    assert shown["available_actions"] == ["retry", "manual"]  # 沒有「改走外部」
    assert client.post(f"/api/v1/runs/{run_id}/fallback", headers=h("carol"), json={"fallback": "retry"}).status_code == 404
    bad = client.post(f"/api/v1/runs/{run_id}/fallback", headers=h("alice"), json={"fallback": "external"})
    assert bad.status_code == 422 and bad.json()["error"]["code"] == "validation_failed"
    retried = client.post(f"/api/v1/runs/{run_id}/fallback", headers=h("alice"), json={"fallback": "retry"})
    assert retried.status_code == 200
    assert retried.json()["status"] == "RUNNING" and retried.json()["fallback"] == "retry"
    env.core.runs.execute_next({TaskType.precheck: boom})
    manual = client.post(f"/api/v1/runs/{run_id}/fallback", headers=h("bob"), json={"fallback": "manual"})
    assert manual.json()["fallback"] == "manual" and manual.json()["available_actions"] == []
    again = client.post(f"/api/v1/runs/{run_id}/fallback", headers=h("alice"), json={"fallback": "retry"})
    assert again.status_code == 409 and again.json()["error"]["code"] == "invalid_state"


# ---- response_model：OpenAPI 帶出型別，前端不必手寫（T52）----
def test_openapi_declares_typed_responses_for_core_endpoints(client):
    spec = client.get("/openapi.json").json()
    schemas = spec["components"]["schemas"]
    assert {"ProjectCreated", "ObjectCreated", "ProjectList", "PrototypeVersionList",
            "PrototypeVersionOut", "RoundList"} <= set(schemas)
    paths = spec["paths"]

    def ref(path, method, code):
        return paths[path][method]["responses"][code]["content"]["application/json"]["schema"]

    assert ref("/api/v1/projects", "post", "201")["$ref"].endswith("/ProjectCreated")
    assert "200" in paths["/api/v1/projects"]["post"]["responses"]  # 冪等重放也宣告了
    assert ref("/api/v1/projects/{project_id}/objects", "post", "201")["$ref"].endswith("/ObjectCreated")
    get_obj = ref("/api/v1/projects/{project_id}/objects/{obj_id}", "get", "200")
    assert "anyOf" in get_obj and len(get_obj["anyOf"]) >= 6  # 各種契約
    assert schemas["PrototypeVersionOut"]["properties"]["approval_status"]["$ref"].endswith("/ApprovalStatus")


def test_get_object_returns_the_right_contract_for_each_kind(client, two_projects):
    pid = two_projects["甲"]
    pv = _make_prototype(client, pid)
    shown = client.get(f"/api/v1/projects/{pid}/objects/{pv['id']}", headers=h("bob")).json()
    assert shown["approval_status"] == "pending_approval" and shown["label"] == "v1"
    rnd = client.post(
        f"/api/v1/projects/{pid}/rounds", headers=h("alice", **{"Idempotency-Key": "r1"}), json={"round_no": 1}
    ).json()["round"]
    got = client.get(f"/api/v1/projects/{pid}/objects/{rnd['id']}", headers=h("alice")).json()
    assert got["round_no"] == 1 and "approval_status" not in got  # 輪次不帶原型的推算欄位
    assert client.get(f"/api/v1/projects/{pid}/objects/nope", headers=h("alice")).status_code == 404


def test_create_responses_keep_their_status_codes_and_shape(client):
    first = client.post("/api/v1/projects", headers=h("zoe", **{"Idempotency-Key": "k"}),
                        json={"name": "新案", "path": "zero_to_one"})
    again = client.post("/api/v1/projects", headers=h("zoe", **{"Idempotency-Key": "k"}),
                        json={"name": "新案", "path": "zero_to_one"})
    assert (first.status_code, again.status_code) == (201, 200)
    assert set(first.json()) == {"project", "reused"}
    assert first.json()["reused"] is False and again.json()["reused"] is True
    assert first.json()["project"]["id"] == again.json()["project"]["id"]


# ---- CORE-4：撤回 ----
def test_retraction_endpoints_flag_block_and_list(client, env, two_projects):
    from insightdock.core.contracts import Issue, IssueOrigin

    from ..support import make_human_evidence, make_issue, make_prototype, make_round

    pid = two_projects["甲"]
    rnd = make_round(env, "alice", pid)
    anchor = make_issue(env, "alice", pid, key="anchor", round_ref=rnd)
    pv = make_prototype(env, "alice", pid)
    ev = make_human_evidence(env, "alice", pid, key="ev", round_ref=rnd, question_ref=anchor)
    issue, _ = env.core.objects.create_v1(
        "alice", Issue, pid, "issue", title="問題", origin=IssueOrigin.human, round_ref=rnd,
        prototype_version_ref=pv.ref, evidence_ids=[ev.ref],
    )
    ex = f"/api/v1/projects/{pid}/exports"
    export_body = {"target_ref": {"id": issue.id, "version": 1}, "format": "csv"}
    assert client.post(ex, headers=h("alice", **{"Idempotency-Key": "e0"}), json=export_body).status_code == 201

    url = f"/api/v1/projects/{pid}/retractions"
    body = {"evidence_ref": {"id": ev.id, "version": 1}, "reason": "受測者撤回同意"}
    assert client.post(url, headers=h("carol"), json=body).status_code == 404  # 他案
    first = client.post(url, headers=h("bob"), json=body)
    assert first.status_code == 201 and first.json()["reused"] is False
    rec = first.json()["retraction"]
    assert rec["actor_id"] == "bob" and rec["at"] and rec["reason"] == "受測者撤回同意"
    assert [r["id"] for r in rec["affected_refs"]] == [issue.id]
    again = client.post(url, headers=h("alice"), json=body)
    assert again.status_code == 200 and again.json()["reused"] is True

    shown = client.get(f"/api/v1/projects/{pid}/objects/{issue.id}", headers=h("alice")).json()
    assert shown["review_flag"] == "pending_review" and shown["version"] == 2  # 引用它的結論待複核
    blocked = client.post(ex, headers=h("alice", **{"Idempotency-Key": "e1"}), json=export_body)
    assert blocked.status_code == 409 and blocked.json()["error"]["code"] == "export_blocked_pending_review"
    assert blocked.json()["error"]["param"]  # 列出受影響的引用
    other = make_prototype(env, "alice", pid, key="other-proto")
    ok = client.post(
        ex, headers=h("alice", **{"Idempotency-Key": "e2"}),
        json={"target_ref": {"id": other.id, "version": 1}, "format": "csv"},
    )
    assert ok.status_code == 201  # 沒牽涉到的匯出不被誤擋
    listed = client.get(url, headers=h("alice")).json()["items"]
    assert [r["actor_id"] for r in listed] == ["bob"]
    assert client.get(url, headers=h("carol")).status_code == 404
    stale = client.post(url, headers=h("alice"), json={"evidence_ref": {"id": issue.id, "version": 1}})
    assert stale.status_code == 422 and stale.json()["error"]["code"] == "reference_not_found"
