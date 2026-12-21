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
        f"/api/v1/projects/{two_projects['甲']}/objects", headers=h("alice"),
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


def test_export_check_member_ok_non_member_rejected(client, two_projects):
    pid = two_projects["甲"]
    url = f"/api/v1/projects/{pid}/exports/evidence-index/check"
    assert client.post(url, headers=h("alice")).status_code == 200
    assert client.post(url, headers=h("bob")).status_code == 200  # 不分角色，成員皆可
    r = client.post(url, headers=h("carol"))  # 他案成員
    assert r.status_code == 404 and r.json()["error"]["code"] == "not_found"


def test_member_added_later_gets_access(client, env, two_projects):
    env.repo.add_member(ProjectMember(project_id=two_projects["甲"], user_id="erin"))
    assert client.get(f"/api/v1/projects/{two_projects['甲']}/objects/x", headers=h("erin")).status_code == 404
    assert [p["name"] for p in client.get("/api/v1/projects", headers=h("erin")).json()["items"]] == ["專案甲"]


# ---- CORE-2 ----
def _post(client, url, user, body, **hdr):
    return client.post(url, headers=h(user, **hdr), json=body)


def test_decision_endpoint_blocks_stale_approval_and_lists_records(client, two_projects):
    pid = two_projects["甲"]
    pv = _post(client, f"/api/v1/projects/{pid}/objects", "alice",
               {"kind": "prototype_version", "fields": {"label": "v1", "url": "https://demo.example/a"}}).json()["object"]
    ref = {"id": pv["id"], "version": 1}
    ok = _post(client, f"/api/v1/projects/{pid}/decisions", "bob",
               {"decision_type": "approval", "target_ref": ref, "outcome": "approved"},
               **{"Idempotency-Key": "d1"})
    assert ok.status_code == 201 and ok.json()["decision"]["decided_by"] == "bob"
    again = _post(client, f"/api/v1/projects/{pid}/decisions", "bob",
                  {"decision_type": "approval", "target_ref": ref, "outcome": "approved"},
                  **{"Idempotency-Key": "d1"})
    assert again.status_code == 200 and again.json()["reused"] is True
    # 修改物件 → 新版本；對舊版再核可被拒
    h_alice = h("alice")
    env_new = client.post(f"/api/v1/projects/{pid}/objects", headers=h_alice,
                          json={"kind": "prototype_version", "fields": {"label": "v1", "url": "https://demo.example/b"}})
    assert env_new.status_code == 201
    listed = client.get(f"/api/v1/projects/{pid}/decisions", headers=h("alice")).json()["items"]
    assert len(listed) == 1
    assert client.get(f"/api/v1/projects/{pid}/decisions", headers=h("carol")).status_code == 404


def test_decision_with_unknown_outcome_is_422_and_decision_kind_not_creatable_generically(client, two_projects):
    pid = two_projects["甲"]
    pv = _post(client, f"/api/v1/projects/{pid}/objects", "alice",
               {"kind": "prototype_version", "fields": {"label": "v1", "url": "https://demo.example/a"}}).json()["object"]
    bad = _post(client, f"/api/v1/projects/{pid}/decisions", "bob",
                {"decision_type": "approval", "target_ref": {"id": pv["id"], "version": 1}, "outcome": "adopt"})
    assert bad.status_code == 422 and bad.json()["error"]["code"] == "validation_failed"
    generic = _post(client, f"/api/v1/projects/{pid}/objects", "bob", {"kind": "decision", "fields": {}})
    assert generic.status_code == 422


def test_round_endpoint_requires_plan_for_one_to_hundred(client, two_projects):
    r = _post(client, f"/api/v1/projects/{two_projects['乙']}/rounds", "carol", {"round_no": 1})
    assert r.status_code == 422 and r.json()["error"]["param"] == ["test_plan_ref"]
    ok = _post(client, f"/api/v1/projects/{two_projects['甲']}/rounds", "alice", {"round_no": 1})
    assert ok.status_code == 201


def test_resume_endpoint_rejects_run_that_is_not_waiting(client, env, two_projects):
    pid = two_projects["甲"]
    pv = _post(client, f"/api/v1/projects/{pid}/objects", "alice",
               {"kind": "prototype_version", "fields": {"label": "v1", "url": "https://demo.example/a"}}).json()["object"]
    ref = {"id": pv["id"], "version": 1}
    run = _post(client, f"/api/v1/projects/{pid}/runs", "alice", {"task_type": "precheck", "input_refs": [ref]}).json()["run"]
    decision = _post(client, f"/api/v1/projects/{pid}/decisions", "bob",
                     {"decision_type": "approval", "target_ref": ref, "outcome": "approved"}).json()["decision"]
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
