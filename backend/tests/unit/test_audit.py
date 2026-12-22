"""被拒絕的請求一律寫操作紀錄；list_audit_records 合併決策、匯出、撤回（M1、NFR-CORE-05）。"""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from insightdock.core.api import build_router, install_error_handlers
from insightdock.core.contracts import AuditKind, DecisionType, ExportFormat
from insightdock.core.errors import NotFound

from ..support import make_human_evidence, make_issue, make_prototype, make_round


@pytest.fixture
def client(env, two_projects):
    app = FastAPI()
    install_error_handlers(app, env.core.audit)  # 有接 audit
    app.include_router(build_router(env.core))
    return TestClient(app)


def h(user, **extra):
    return {"X-Demo-User": user, **extra}


def test_rejected_request_by_a_member_is_recorded_without_content(client, env, two_projects):
    pid = two_projects["甲"]
    secret = "受訪者本名李大華ZZZ"
    r = client.post(
        f"/api/v1/projects/{pid}/objects", headers=h("alice", **{"Idempotency-Key": "k"}),
        json={"kind": "prototype_version", "fields": {"label": secret, "url": "u", "project_id": secret}},
    )
    assert r.status_code == 422
    (rec,) = env.repo.list_audit(pid)
    assert (rec.actor_id, rec.code, rec.params) == ("alice", "validation_failed", ["project_id"])
    assert rec.operation == "POST /api/v1/projects/{project_id}/objects"
    assert secret not in rec.model_dump_json()  # 只存欄位名，不存值


def test_a_non_members_attempt_is_recorded_under_the_project_but_the_response_hides_it(client, env, two_projects):
    pid = two_projects["甲"]
    r = client.get(f"/api/v1/projects/{pid}/objects/anything", headers=h("carol"))
    assert r.status_code == 404
    (rec,) = env.repo.list_audit(pid)
    assert (rec.actor_id, rec.code) == ("carol", "not_found")
    entries = client.get(f"/api/v1/projects/{pid}/audit-records", headers=h("alice")).json()["items"]
    assert [(e["actor_id"], e["kind"], e["outcome"]) for e in entries] == [("carol", "rejected_request", "rejected")]
    assert client.get(f"/api/v1/projects/{pid}/audit-records", headers=h("carol")).status_code == 404


def test_nothing_is_recorded_without_a_project_or_actor(client, env, two_projects):
    pid = two_projects["甲"]
    client.get(f"/api/v1/projects/{pid}/objects/x")  # 沒有身分 → 401
    client.get("/api/v1/projects/project_nope/objects/x", headers=h("alice"))  # 專案不存在
    client.get("/api/v1/runs/run_nope", headers=h("alice"))  # 沒有 project_id 的路徑
    assert env.repo.list_audit(pid) == [] and env.repo.list_audit("project_nope") == []


def test_malformed_body_is_recorded_too(client, env, two_projects):
    pid = two_projects["甲"]
    r = client.post(f"/api/v1/projects/{pid}/rounds", headers=h("alice"), json=["not", "an", "object"])
    assert r.status_code == 422
    assert [(a.actor_id, a.code, a.params) for a in env.repo.list_audit(pid)] == [("alice", "validation_failed", ["body"])]


def test_export_attempts_are_not_double_logged(client, env, two_projects):
    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    r = client.post(
        f"/api/v1/projects/{pid}/exports", headers=h("carol", **{"Idempotency-Key": "e"}),
        json={"target_ref": {"id": pv.id, "version": 1}, "format": "csv"},
    )
    assert r.status_code == 404
    assert env.repo.list_audit(pid) == []  # 匯出有自己的 ExportRecord
    entries = env.core.audit.list_audit_records("alice", pid)
    assert [(e.kind, e.outcome, e.actor_id) for e in entries] == [(AuditKind.export, "denied", "carol")]


def test_list_merges_all_sources_newest_first_with_filters(env, two_projects):
    pid = two_projects["甲"]
    rnd = make_round(env, "alice", pid)
    q = make_issue(env, "alice", pid, round_ref=rnd)
    ev = make_human_evidence(env, "alice", pid, key="ev", round_ref=rnd, question_ref=q)
    pv = make_prototype(env, "alice", pid)
    env.core.decisions.record_decision("bob", pid, DecisionType.approval, pv.ref, "approved", idempotency_key="d")
    env.core.exports.request_export("alice", pid, pv.ref, ExportFormat.csv, "e")
    env.core.retractions.withdraw("bob", pid, ev.ref, "撤回")
    env.core.audit.record_rejected(pid, "alice", "POST /x", "stale_version", ["expected_prev_version"])
    entries = env.core.audit.list_audit_records("alice", pid)
    assert [e.kind for e in entries] == [
        AuditKind.rejected_request, AuditKind.retraction, AuditKind.export, AuditKind.decision,
    ]
    assert all(entries[i].at >= entries[i + 1].at for i in range(len(entries) - 1))
    dec = next(e for e in entries if e.kind == AuditKind.decision)
    assert (dec.actor_id, dec.outcome, dec.target_ref) == ("bob", "approved", pv.ref)  # 操作者、結果、對象版本
    assert [e.kind for e in env.core.audit.list_audit_records("alice", pid, actor_id="bob")] == [
        AuditKind.retraction, AuditKind.decision,
    ]
    assert [e.kind for e in env.core.audit.list_audit_records("alice", pid, kind=AuditKind.export)] == [AuditKind.export]
    assert len(env.core.audit.list_audit_records("alice", pid, limit=2)) == 2
    with pytest.raises(NotFound):
        env.core.audit.list_audit_records("carol", pid)
