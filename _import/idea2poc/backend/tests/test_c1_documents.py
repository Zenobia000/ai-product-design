"""人設與測試計畫：產生、修改、確認、過期、暫停與中斷。"""
import threading
import time

import pytest

from backend.app import budget, db
from backend.app.testing import ai, documents, fake_ai, store, tester
from backend.tests.test_mvp_contract import client, code, drive, pid  # noqa: F401


def settled(c, base, kind):
    for _ in range(200):
        d = c.get(f"{base}/{kind}").json()
        if d["job"]["status"] != "running":
            return d
        time.sleep(0.05)
    pytest.fail("一直在產生中")


def make(c, base, kind, note=None):
    r = c.post(f"{base}/{kind}/generate", json={"note": note})
    assert r.status_code == 202 and r.json()["job"]["status"] == "running", r.text
    return settled(c, base, kind)


def ready(c, pid):
    base = f"/api/projects/{pid}/testing"
    for kind in ("personas", "plan"):
        c.post(f"{base}/{kind}/confirm", json={"version": make(c, base, kind)["version"]})
    return base


def test_finishing_while_being_read_never_looks_done_but_empty(client, pid, monkeypatch):
    real, (job, _) = store.get_doc, store.start_job(pid, "personas", {"note": ""})

    def finishes_meanwhile(*a):
        d = real(*a)
        store.finish_job(pid, "personas", job["token"], "draft", {"personas": []}, [])
        return d
    monkeypatch.setattr(store, "get_doc", finishes_meanwhile)
    d = client.get(f"/api/projects/{pid}/testing/personas").json()
    assert (d["version"], d["job"]["status"]) == (0, "running")


def test_an_uploaded_site_gets_ready_step_by_step(client, pid):
    base, flow = f"/api/projects/{pid}/testing", lambda: client.get(f"/api/projects/{pid}/flow").json()
    d = client.get(f"{base}/personas").json()
    assert (d["version"], d["status"], d["personas"]) == (0, "none", [])
    assert code(client.get(f"{base}/personas?version=3"), 404) == "not_found"
    assert code(client.post(f"{base}/plan/generate")) == "personas_not_confirmed"
    assert [b["code"] for b in flow()["blockers"]] == ["personas_not_confirmed", "plan_not_confirmed"]
    d = make(client, base, "personas")
    assert d["version"] == 1 and d["status"] == "draft" and d["personas"] and "generate_plan" not in flow()["actions"]
    client.post(f"{base}/personas/confirm", json={"version": 1})
    p = make(client, base, "plan")
    assert p["persona_version"] == 1 and p["tasks"] and not p["stale"]
    client.post(f"{base}/plan/confirm", json={"version": 1})
    assert flow()["blockers"] == [] and "start_run" in flow()["actions"]

    client.put(f"{base}/personas", json={"base_version": 1, "personas": d["personas"][:2]})          # 改人設：計畫過期，但仍看得到
    assert [b["code"] for b in flow()["blockers"]] == ["personas_not_confirmed", "plan_stale"]
    client.post(f"{base}/personas/confirm", json={"version": 2})
    p = client.get(f"{base}/plan").json()
    assert p["stale"] and p["stale_reasons"][0]["code"] == "newer_version" and p["tasks"]
    p = client.post(f"{base}/plan/confirm", json={"version": 1}).json()                              # 看過、仍適用
    assert not p["stale"] and p["persona_version"] == 2 and flow()["blockers"] == []
    assert len(client.get(f"{base}/personas?version=1").json()["personas"]) == len(d["personas"])


def test_redoing_a_decision_marks_only_what_depends_on_it(client):
    s = drive(client, until="trial")
    base = ready(client, s["id"])
    assert client.get(f"/api/projects/{s['id']}").json()["phase"] == "testing"
    cps = {c["kind"]: c["id"] for c in client.get(f"/api/projects/{s['id']}/checkpoints").json()}
    stale = lambda: tuple(client.get(f"{base}/{k}").json()["stale"] for k in ("personas", "plan"))      # noqa: E731
    redo = lambda k: client.post(f"/api/projects/{s['id']}/checkpoints/{cps[k]}/reopen?wait=true", json={"acknowledge_cost": True})      # noqa: E731
    assert stale() == (False, False) and redo("select_style").status_code == 202
    assert stale() == (False, False) and client.get(f"/api/projects/{s['id']}").json()["phase"] == "discovery"
    redo("select_mvp")
    assert stale() == (False, True)
    redo("confirm_brief")
    d = client.get(f"{base}/personas").json()
    assert stale() == (True, True) and d["stale_reasons"][0]["code"] == "upstream_reopened" and d["personas"]


def test_a_new_prototype_version_does_not_make_them_stale(client):
    """改版會讓需求書升版；不能因此每次都要重新確認。"""
    s = drive(client, until="trial")
    base = ready(client, s["id"])
    for t in ("idea_brief", "poc_build"):
        db.save_artifact(s["id"], t, db.get_artifact(s["id"], t), "pm")
    assert not client.get(f"{base}/personas").json()["stale"] and not client.get(f"{base}/plan").json()["stale"]


def test_pressing_twice_costs_once_and_edits_are_kept(client, pid, monkeypatch):
    base, gate, calls = f"/api/projects/{pid}/testing", threading.Event(), []

    def slow(i):
        calls.append(i)
        gate.wait(10)
        return real(i)
    real = fake_ai.personas
    make(client, base, "personas")
    monkeypatch.setattr(fake_ai, "personas", slow)
    for note in ("多一點長輩", "別的意見"):
        assert client.post(f"{base}/personas/generate", json={"note": note}).json()["job"]["status"] == "running"
    old = client.get(f"{base}/personas").json()
    assert old["version"] == 1 and old["personas"]                     # 產生中仍看得到舊的
    client.put(f"{base}/personas", json={"base_version": 1, "personas": old["personas"][:1]})
    gate.set()
    assert settled(client, base, "personas")["version"] == 3 and [i.note for i in calls] == ["多一點長輩"] and calls[0].previous
    assert len(client.get(f"{base}/personas?version=2").json()["personas"]) == 1


@pytest.mark.parametrize("mode", ["1to100", "0to1"])
def test_the_budget_pauses_and_raising_it_continues(client, pid, monkeypatch, mode):      # noqa: F811
    if mode == "0to1":
        pid = drive(client, until="trial")["id"]
        monkeypatch.setattr(client.app.state.orch, "retry", lambda pid: pytest.fail("0→1 流程沒有失敗，不可以重跑"))
    base = f"/api/projects/{pid}/testing"
    db.update_project(pid, options={"budget_usd": 0})
    d = make(client, base, "personas", "多一點長輩")
    assert d["job"] == {"status": "paused_budget", "error": {"code": "budget_exceeded", "message": d["job"]["error"]["message"]}} and d["version"] == 0
    before = client.get(f"/api/projects/{pid}").json()
    assert before["paused"] == {"reason": "budget_exceeded", "limit_usd": 0, "spent_usd": budget.spent(pid)} and before["status"] != "failed"
    assert client.post(f"/api/projects/{pid}/budget", json={"limit_usd": 2}).json()["resumed"] is True
    assert client.get(f"/api/projects/{pid}").json()["paused"] is None
    assert settled(client, base, "personas")["version"] == 1


def test_one_paused_job_that_no_longer_fits_does_not_hold_up_the_rest(client, monkeypatch):      # noqa: F811
    from backend.app.iteration import changes
    pid = drive(client, until="trial")["id"]
    base = f"/api/projects/{pid}/testing"
    ready(client, pid)
    db.update_project(pid, options={"budget_usd": 0})
    assert make(client, base, "plan")["job"]["status"] == "paused_budget"
    d = client.get(f"{base}/personas").json()
    client.put(f"{base}/personas", json={"base_version": d["version"], "personas": d["personas"]})      # 改了人設，還沒確認
    others = []
    monkeypatch.setattr(changes, "resume_paused", lambda p: others.append(p["id"]) or False)
    r = client.post(f"/api/projects/{pid}/budget", json={"limit_usd": 2})
    assert r.status_code == 200 and r.json()["limit_usd"] == 2 and others == [pid]
    job = client.get(f"{base}/plan").json()["job"]
    assert (job["status"], job["error"]["code"]) == ("failed", "personas_not_confirmed") and "請先確認人設" in job["error"]["message"]


class Refused(RuntimeError):
    error_kind = "refused"


@pytest.mark.parametrize("error,want", [(Refused("x"), "model_refused"), (tester.TesterError("site_unreachable", "打不開"), "site_unreachable"), (KeyError("secret/path"), "internal_error")])
def test_failures_are_explained_and_can_be_retried(client, pid, monkeypatch, error, want):
    base = f"/api/projects/{pid}/testing"

    def broken(i):
        raise error
    monkeypatch.setattr(fake_ai, "personas", broken)
    d = make(client, base, "personas")
    assert d["job"]["status"] == "failed" and d["job"]["error"]["code"] == want and "secret" not in str(d)
    monkeypatch.undo()


def test_login_pages_cannot_be_tested(client, pid, monkeypatch):
    monkeypatch.setattr(tester, "configured", lambda: True)
    monkeypatch.setattr(tester, "observe", lambda p, v, device="desktop": ({}, None, True))
    assert make(client, f"/api/projects/{pid}/testing", "personas")["job"]["error"]["code"] == "login_not_supported"


def test_a_restart_marks_unfinished_work_as_failed(client, pid):
    store.start_job(pid, "personas", {"note": ""})
    documents.after_restart()
    d = client.get(f"/api/projects/{pid}/testing/personas").json()
    assert d["job"]["status"] == "failed" and d["job"]["error"]["code"] == "interrupted"


def test_closing_while_generating_discards_the_result(client, monkeypatch):
    s = drive(client, until="trial")
    base, gate, real = f"/api/projects/{s['id']}/testing", threading.Event(), fake_ai.personas
    monkeypatch.setattr(fake_ai, "personas", lambda i: gate.wait(10) and real(i))
    client.post(f"{base}/personas/generate")
    cp = s["pending_checkpoint"]["id"]
    assert client.post(f"/api/projects/{s['id']}/checkpoints/{cp}/decision?wait=true", json={"option_ids": ["accept"]}).json()["status"] == "delivered"
    gate.set()
    assert settled(client, base, "personas")["version"] == 0


def test_no_prototype_no_personas_and_the_ai_gets_real_context(client, monkeypatch):
    s = client.post("/api/projects?wait=true", json={"idea": "x"}).json()
    assert code(client.post(f"/api/projects/{s['id']}/testing/personas/generate")) == "prototype_not_ready"
    s, seen, real = drive(client, until="trial"), [], fake_ai.personas
    monkeypatch.setattr(fake_ai, "personas", lambda i: seen.append(i) or real(i))
    make(client, f"/api/projects/{s['id']}/testing", "personas")
    brief = db.get_artifact(s["id"], "idea_brief")
    assert seen[0].product.title == brief["title"] and [a["id"] for a in seen[0].product.acceptance_criteria] == [a["id"] for a in brief["acceptance_criteria"]]
    rows = {k: len(v["rows"]) for k, v in db.get_artifact(s["id"], "design_spec")["data_model"].items() if v.get("rows")}
    assert rows and seen[0].product.data_counts == rows
    assert isinstance(seen[0], ai.PersonasIn) and budget.spent(s["id"]) >= 0
