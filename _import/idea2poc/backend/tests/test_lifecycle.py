"""結案後只能看，要先重新打開才能改；重新打開不花錢。規則表在 lifecycle.AFTER_CLOSE。"""
import re

import pytest
from fastapi.testclient import TestClient

from backend.app import db, lifecycle
from backend.app.testing import store
from backend.app.main import app
from backend.tests.test_mvp_contract import UPLOAD, client, code, drive  # noqa: F401

P = "/api/projects/{pid}"


@pytest.fixture(params=["0to1", "1to100"])
def closed(request, client):  # noqa: F811
    if request.param == "0to1":
        s = drive(client)
        assert s["status"] == "delivered", s["error"]
        return s["id"]
    pid = client.post("/api/projects/upload", json=UPLOAD).json()["id"]
    lifecycle.close_upload(pid)
    return pid


def writes():
    """從 OpenAPI 列舉；app.routes 看不到子路由。藏起來不進 OpenAPI 的端點，由 guard 的預設拒絕擋下。"""
    return {(m.upper(), p) for p, ops in app.openapi()["paths"].items() for m in ops if m not in ("get", "head", "options")}


def test_every_write_endpoint_is_in_the_table():
    assert writes() == set(lifecycle.AFTER_CLOSE), "新增或移除端點時，要在 lifecycle.AFTER_CLOSE 決定結案後能不能用"
    assert all(reason for _, reason in lifecycle.AFTER_CLOSE.values())


def test_a_forgotten_endpoint_is_blocked(client, closed, monkeypatch):  # noqa: F811
    key = ("PUT", f"{P}/iteration/closing-prd")
    monkeypatch.delitem(lifecycle.AFTER_CLOSE, key)
    assert code(client.put(key[1].format(pid=closed), json={"base_version": 1, "outcome": {"metric": "x"}})) == "project_closed"


def _state(c, pid):
    paths = ("", "/messages", "/checkpoints", "/artifacts", "/tasks", "/usage", "/real-evidence", "/flow")
    out = {p: c.get(f"/api/projects/{pid}{p}").json() for p in paths}
    if out["/real-evidence"]["empty"]:
        out["/real-evidence"].pop("created_at")          # 還沒有資料時是每次現產生的時間
    return out


def test_closed_project_follows_the_table(client, closed):  # noqa: F811
    before = _state(client, closed)
    for (method, path), (rule, _) in lifecycle.AFTER_CLOSE.items():
        if rule != "block":
            continue
        url = path.replace("{pid}", closed)
        url = re.sub(r"\{\w+\}", "x", url)
        r = client.request(method, url, json={})              # 內容不對也要先回已結案，不是欄位錯誤
        assert code(r) == "project_closed", (method, path)
    assert _state(client, closed) == before


PRD = {"run_id": None, "target_version": 1, "title": "x", "sections": [], "requirements": [], "generated_at": "2026-01-01"}


def test_allowed_actions_still_work_when_closed(client, closed):  # noqa: F811
    base = f"/api/projects/{closed}"
    r = store.create_run(closed, device="desktop", target_version=1, persona_version=1, plan_version=1, budget_usd=1, snapshot={"personas": [], "tasks": []}, progress={})
    assert client.post(f"{base}/testing/runs/{r['id']}/stop").json()["status"] == "stopping"
    store.save_doc(closed, "closing_prd", 0, "ready", PRD, [])
    assert client.put(f"{base}/iteration/closing-prd", json={"base_version": 1, "outcome": {"metric": "x"}}).status_code == 200
    assert client.get(f"{base}/flow").json()["actions"] == ["reopen"]


def test_resending_the_accept_is_harmless_but_changing_it_is_blocked(client):  # noqa: F811
    s = drive(client)
    trial = [c for c in client.get(f"/api/projects/{s['id']}/checkpoints").json() if c["kind"] == "trial"][-1]
    url = f"/api/projects/{s['id']}/checkpoints/{trial['id']}/decision"
    assert client.post(url, json={"option_ids": ["accept"]}).json()["status"] == "delivered"
    assert code(client.post(url, json={"option_ids": ["revise"], "text": "改"})) == "project_closed"


def test_reopen_keeps_everything_and_costs_nothing(client, closed):  # noqa: F811
    base = f"/api/projects/{closed}"
    store.save_doc(closed, "closing_prd", 0, "ready", PRD, [])
    before = _state(client, closed)
    pv = [c for c in before["/checkpoints"] if c["status"] == "decided"]
    if pv:
        assert "已結案" in client.get(f"{base}/checkpoints/{pv[0]['id']}/reopen-preview").json()["blocked_reason"]
    r = client.post(f"{base}/iteration/reopen", json={"reason": "還想再改"})
    assert r.status_code == 202, r.text
    after = _state(client, closed)
    assert after[""]["phase"] == r.json()["phase"] != "closed"
    for same in ("/artifacts", "/tasks", "/usage", "/real-evidence", "/messages"):
        assert after[same] == before[same], same
    assert client.get(f"{base}/iteration/closing-prd").json()["stale_reasons"][-1]["code"] == "project_reopened"
    assert code(client.post(f"{base}/iteration/reopen")) == "project_not_closed"
    if pv:
        assert after[""]["status"] == "waiting" and after[""]["pending_checkpoint"]["kind"] == "trial" and after[""]["stale_artifacts"] == []


def test_close_and_reopen_any_number_of_times(client, closed):  # noqa: F811
    base = f"/api/projects/{closed}"
    for n in range(1, 4):
        assert client.post(f"{base}/iteration/reopen").status_code == 202
        s = client.get(base).json()
        if s["mode"] == "0to1":
            r = client.post(f"{base}/checkpoints/{s['pending_checkpoint']['id']}/decision?wait=true", json={"option_ids": ["accept"]})
            assert r.json()["status"] == "delivered", r.text
        else:
            lifecycle.close_upload(closed)
        h = client.get(f"{base}/flow").json()["history"]
        assert [x["action"] for x in h] == ["closed"] + ["reopened", "closed"] * n
        assert [x["at"] for x in h] == sorted(x["at"] for x in h)


def test_reopened_project_can_go_back_to_an_earlier_step(client):  # noqa: F811
    s = drive(client)
    base = f"/api/projects/{s['id']}"
    mvp = [c for c in client.get(f"{base}/checkpoints").json() if c["kind"] == "select_mvp"][0]["id"]
    assert code(client.post(f"{base}/checkpoints/{mvp}/reopen", json={"acknowledge_cost": True})) == "project_closed"
    client.post(f"{base}/iteration/reopen")
    r = client.post(f"{base}/checkpoints/{mvp}/reopen?wait=true", json={"acknowledge_cost": True})
    assert r.status_code == 202 and r.json()["pending_checkpoint"]["kind"] == "select_mvp"


def test_project_without_flow_snapshot_says_it_cannot_be_reopened(client, monkeypatch):  # noqa: F811
    monkeypatch.setenv("IDEA2POC_ALLOW_IMPORT", "1")
    s = drive(client)
    z = client.get(f"/api/projects/{s['id']}/export").content
    new = client.post("/api/projects/import?new_id=true", content=z, headers={"content-type": "application/zip"}).json()["project_id"]
    assert code(client.post(f"/api/projects/{new}/iteration/reopen")) == "reopen_unavailable"
    assert db.get_project(new)["status"] == "delivered"
