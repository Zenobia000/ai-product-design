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
        json={"kind": "round", "fields": {"round_no": 1}},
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
        json={"kind": "round", "fields": {"round_no": 1}},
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


def test_export_check_http_codes(client, two_projects):
    pid = two_projects["甲"]
    assert client.post(f"/api/v1/projects/{pid}/exports/evidence-index/check", headers=h("alice")).status_code == 200
    r = client.post(f"/api/v1/projects/{pid}/exports/evidence-index/check", headers=h("bob"))
    assert r.status_code == 403 and r.json()["error"]["code"] == "permission_denied"
    assert client.post(f"/api/v1/projects/{pid}/exports/evidence-index/check", headers=h("carol")).status_code == 404


def test_member_added_later_gets_access(client, env, two_projects):
    env.repo.add_member(ProjectMember(project_id=two_projects["甲"], user_id="erin"))
    assert client.get(f"/api/v1/projects/{two_projects['甲']}/objects/x", headers=h("erin")).status_code == 404
    assert [p["name"] for p in client.get("/api/v1/projects", headers=h("erin")).json()["items"]] == ["專案甲"]
