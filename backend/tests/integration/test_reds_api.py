"""REDS-1 的 HTTP 面（記憶體實作）：FR-REDS-01~05。

BDD 綁定在 tests/bdd/steps/test_04_reds_proposal_approval.py；這裡驗 BDD 沒覆蓋的 DoD 項目與失敗路徑。
"""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from insightdock.core.api import build_router, install_error_handlers
from insightdock.core.contracts import (
    Issue,
    IssueOrigin,
    JudgedVerdict,
    Judgment,
    PrototypeVersion,
    RedesignProposal,
)
from insightdock.modules.reds.api import build_router as build_reds_router
from insightdock.modules.reds.service import RedsService
from insightdock.modules.tria.api import build_router as build_tria_router
from insightdock.modules.tria.service import TriaService

from ..support import make_prototype, make_supported_issue

BODY = {
    "change_summary": "把年繳方案入口放到首頁",
    "expected_improvement": "任務完成率提高",
    "new_prototype": {"label": "v4", "url": "https://demo.example/subscribe-v4"},
}


@pytest.fixture
def world(env, two_projects):
    pid = two_projects["甲"]
    base = make_prototype(env, "alice", pid, key="base")
    issue, evidence = make_supported_issue(env, "alice", pid, base)
    return {"pid": pid, "base": base, "issue": issue, "evidence": evidence}


@pytest.fixture
def client(env, two_projects, world):
    tria = TriaService(env.core.objects, env.core.access)
    app = FastAPI()
    install_error_handlers(app)
    app.include_router(build_router(env.core))
    app.include_router(build_tria_router(tria))
    app.include_router(
        build_reds_router(RedsService(env.core.objects, env.core.access, env.core.decisions, tria))
    )
    return TestClient(app)


def h(user: str, key: str | None = None) -> dict:
    headers = {"X-Demo-User": user}
    if key:
        headers["Idempotency-Key"] = key
    return headers


def base(pid: str) -> str:
    return f"/api/v1/projects/{pid}"


def submit(client, world, key="sub-1", body=None, user="alice", issue=None):
    issue = issue or world["issue"]
    return client.post(
        f"{base(world['pid'])}/issues/{issue.id}/proposals", headers=h(user, key),
        json=BODY if body is None else body,
    )


def approve(client, world, proposal, outcome="approved", key="ap-1", user="bob", **body):
    return client.post(
        f"{base(world['pid'])}/proposals/{proposal['id']}/approval", headers=h(user, key),
        json={"outcome": outcome, **body},
    )


def other_issue(env, world, verdict: JudgedVerdict | None, key: str) -> Issue:
    """另一個問題，判定為指定的結論（None＝尚未判定）。"""
    issue, _ = env.core.objects.create_v1(
        "alice", Issue, world["pid"], key, title=f"問題 {key}", origin=IssueOrigin.human,
        round_ref=world["issue"].round_ref, evidence_ids=[world["evidence"].ref],
    )
    if verdict is not None:
        env.core.objects.create_v1(
            "alice", Judgment, world["pid"], f"j-{key}", issue_ref=issue.ref, verdict=verdict,
            reason="理由", evidence_ids=[world["evidence"].ref] if verdict == "supported" else [],
        )
    return issue


def count(env, world, model) -> int:
    return len(env.core.objects.list_latest("alice", world["pid"], model.object_kind))


# ---- FR-REDS-01、02、03：提交 ----
def test_submit_lists_issue_evidence_change_improvement_and_prototype(client, env, world):
    r = submit(client, world)
    assert r.status_code == 201
    p = r.json()
    assert p["issue_ref"] == {"id": world["issue"].id, "version": world["issue"].version}
    assert p["evidence_ids"] == [{"id": world["evidence"].id, "version": 1}]  # 證據由系統從問題帶入
    assert p["change_summary"] == BODY["change_summary"]
    assert p["expected_improvement"] == BODY["expected_improvement"]
    proto = env.core.objects.get(
        "alice", world["pid"], p["new_prototype_version_ref"]["id"], p["new_prototype_version_ref"]["version"]
    )
    assert isinstance(proto, PrototypeVersion)  # 新版原型走 CORE 的原型版本登錄
    assert (proto.label, proto.url) == ("v4", "https://demo.example/subscribe-v4")
    assert p["created_by"] == "alice"


def test_submitted_proposal_is_pending_and_not_retest_ready(client, world):
    p = submit(client, world).json()
    assert p["status"] == "pending_approval"
    assert p["retest_ready"] is False and p["approval"] is None


def test_status_is_not_stored_on_the_proposal(client, env, world):
    p = submit(client, world).json()
    stored = env.core.objects.get("alice", world["pid"], p["id"])
    assert isinstance(stored, RedesignProposal) and "status" not in stored.model_dump()


@pytest.mark.parametrize(
    ("verdict", "text"),
    [
        (JudgedVerdict.refuted, "判定為反駁，不需改版"),
        (JudgedVerdict.insufficient, "證據不足，先補真人觀察"),
        (None, "尚未判定"),
    ],
)
def test_only_supported_issues_can_get_a_proposal(client, env, world, verdict, text):
    issue = other_issue(env, world, verdict, "other")
    before = (count(env, world, RedesignProposal), count(env, world, PrototypeVersion))
    r = submit(client, world, issue=issue)
    assert r.status_code == 409
    err = r.json()["error"]
    assert err["code"] == "issue_not_supported" and text in err["message"]
    after = (count(env, world, RedesignProposal), count(env, world, PrototypeVersion))
    assert after == before  # 沒有寫入方案，也沒有登錄孤兒原型


def test_missing_items_are_listed_all_at_once_and_nothing_is_written(client, env, world):
    before = count(env, world, PrototypeVersion)
    r = submit(client, world, body={"change_summary": "  ", "new_prototype": {"label": "v4"}})
    assert r.status_code == 422
    assert r.json()["error"]["param"] == [
        "change_summary", "expected_improvement", "new_prototype.url"
    ]
    assert client.get(f"{base(world['pid'])}/proposals", headers=h("alice")).json()["items"] == []
    assert count(env, world, PrototypeVersion) == before


def test_system_fields_cannot_be_supplied(client, world):
    r = submit(client, world, body={**BODY, "status": "approved", "evidence_ids": [], "issue_ref": {}})
    assert r.status_code == 422
    assert r.json()["error"]["param"] == ["evidence_ids", "issue_ref", "status"]


def test_create_requires_idempotency_key(client, world):
    r = client.post(
        f"{base(world['pid'])}/issues/{world['issue'].id}/proposals", headers=h("alice"), json=BODY
    )
    assert r.status_code == 422 and r.json()["error"]["param"] == ["Idempotency-Key"]


def test_duplicate_submit_creates_one_proposal_and_one_prototype(client, env, world):
    first = submit(client, world, key="form-1")
    again = submit(client, world, key="form-1")
    assert (first.status_code, again.status_code) == (201, 200)
    assert first.json()["id"] == again.json()["id"]
    assert count(env, world, RedesignProposal) == 1
    assert count(env, world, PrototypeVersion) == 2  # 測試原本就有的基準原型＋新版原型各一個
    changed = submit(client, world, key="form-1", body={**BODY, "change_summary": "別的"})
    assert changed.status_code == 409 and changed.json()["error"]["code"] == "version_conflict"


def test_issue_of_other_object_kind_or_other_project_is_not_found(client, world):
    r = client.post(
        f"{base(world['pid'])}/issues/{world['base'].id}/proposals", headers=h("alice", "k"),
        json=BODY,
    )
    assert r.status_code == 404


# ---- FR-REDS-04、05：核可 ----
def test_pm_approval_makes_the_version_retest_ready_and_records_who_and_when(client, world):
    p = submit(client, world).json()
    r = approve(client, world, p)
    assert r.status_code == 201
    out = r.json()
    assert out["status"] == "approved" and out["retest_ready"] is True
    a = out["approval"]
    assert a["decided_by"] == "bob" and a["decided_at"]  # 核可者與時間
    assert a["outcome"] == "approved"
    assert a["target_ref"] == {"id": p["id"], "version": 1}  # 對象版本
    again = client.get(f"{base(world['pid'])}/proposals/{p['id']}", headers=h("alice")).json()
    assert again["status"] == "approved" and again["approval"]["decided_by"] == "bob"


def test_before_approval_the_version_is_not_retest_ready(client, world):
    p = submit(client, world).json()
    got = client.get(f"{base(world['pid'])}/proposals/{p['id']}", headers=h("bob")).json()
    assert got["retest_ready"] is False and got["approval"] is None


def test_rejection_needs_a_reason_and_marks_the_proposal_returned(client, world):
    p = submit(client, world).json()
    no_reason = approve(client, world, p, "rejected", key="rj-0")
    assert no_reason.status_code == 422 and no_reason.json()["error"]["param"] == ["reason"]
    r = approve(client, world, p, "rejected", key="rj-1", reason="先補預期改善的量化方式")
    assert r.status_code == 201
    out = r.json()
    assert out["status"] == "rejected" and out["retest_ready"] is False
    assert out["approval"]["reason"] == "先補預期改善的量化方式"


def test_unknown_outcome_and_mismatched_ref_are_rejected(client, world):
    p = submit(client, world).json()
    bad = client.post(
        f"{base(world['pid'])}/proposals/{p['id']}/approval", headers=h("bob", "k"),
        json={"outcome": "maybe"},
    )
    assert bad.status_code == 422 and bad.json()["error"]["param"] == ["outcome"]
    other = approve(client, world, p, key="k2", proposal_ref={"id": "someone-else", "version": 1})
    assert other.status_code == 422 and other.json()["error"]["param"] == ["proposal_ref"]


def test_approval_is_for_one_version_only(client, env, world):
    p = submit(client, world).json()
    approve(client, world, p)
    v2 = env.core.objects.new_version(
        "alice", world["pid"], p["id"], 1, change_summary="入口改到導覽列"
    )
    new = client.get(f"{base(world['pid'])}/proposals/{p['id']}", headers=h("bob")).json()
    assert new["version"] == v2.version == 2
    assert new["status"] == "pending_approval" and new["retest_ready"] is False  # 新版須重新核可
    old = client.get(f"{base(world['pid'])}/proposals/{p['id']}?version=1", headers=h("bob")).json()
    assert old["status"] == "approved" and old["retest_ready"] is False  # 舊版核可仍可查，但不可複測
    stale = approve(client, world, p, key="ap-old", proposal_ref={"id": p["id"], "version": 1})
    assert stale.status_code == 409 and stale.json()["error"]["code"] == "stale_version"
    fresh = approve(client, world, p, key="ap-new")  # 不給 ref＝核可最新版
    assert fresh.json()["version"] == 2 and fresh.json()["retest_ready"] is True


def test_approval_requires_idempotency_key(client, world):
    p = submit(client, world).json()
    r = client.post(
        f"{base(world['pid'])}/proposals/{p['id']}/approval", headers=h("bob"),
        json={"outcome": "approved"},
    )
    assert r.status_code == 422 and r.json()["error"]["param"] == ["Idempotency-Key"]
    assert client.get(
        f"{base(world['pid'])}/proposals/{p['id']}", headers=h("bob")
    ).json()["status"] == "pending_approval"


def test_duplicate_approval_submit_records_one_decision(client, env, world):
    p = submit(client, world).json()
    approve(client, world, p, key="same")
    approve(client, world, p, key="same")
    decisions = env.core.decisions.list_decisions("alice", world["pid"], p["id"])
    assert len(decisions) == 1


# ---- 隔離與列表 ----
def test_other_project_member_gets_not_found_everywhere(client, world):
    p = submit(client, world).json()
    pid = base(world["pid"])
    attempts = [
        client.get(f"{pid}/proposals", headers=h("carol")),
        client.get(f"{pid}/proposals/{p['id']}", headers=h("carol")),
        submit(client, world, key="c-1", user="carol"),
        approve(client, world, p, key="c-2", user="carol"),
    ]
    assert {r.status_code for r in attempts} == {404}
    assert client.get(f"{pid}/proposals/{p['id']}", headers=h("alice")).json()["status"] == (
        "pending_approval"
    )


def test_list_filters_by_issue_and_shows_latest_status(client, env, world):
    p = submit(client, world).json()
    approve(client, world, p)
    other = other_issue(env, world, JudgedVerdict.supported, "second")
    submit(client, world, key="sub-2", issue=other)
    pid = base(world["pid"])
    allp = client.get(f"{pid}/proposals", headers=h("bob")).json()["items"]
    assert [x["status"] for x in allp] == ["approved", "pending_approval"]
    mine = client.get(f"{pid}/proposals?issue_id={world['issue'].id}", headers=h("bob")).json()
    assert [x["id"] for x in mine["items"]] == [p["id"]]


def test_proposal_id_of_other_kind_is_not_found(client, world):
    r = client.get(f"{base(world['pid'])}/proposals/{world['base'].id}", headers=h("alice"))
    assert r.status_code == 404


def test_openapi_declares_typed_models_for_reds(client):
    spec = client.get("/openapi.json").json()
    schemas = spec["components"]["schemas"]
    assert {"ProposalInput", "ApprovalInput", "ProposalOut", "ApprovalInfo"} <= set(schemas)
    assert {"status", "retest_ready", "approval"} <= set(schemas["ProposalOut"]["properties"])
    op = spec["paths"]["/api/v1/projects/{project_id}/issues/{issue_id}/proposals"]["post"]
    assert "201" in op["responses"] and "200" in op["responses"]
