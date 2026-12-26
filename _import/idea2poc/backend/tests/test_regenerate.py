"""重新產生這一步（docs/06_api/MVP-regenerate-steps.md）。"""
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from langgraph.errors import GraphInterrupt

from backend.agents.research.agent import NoSources
from backend.app import db, graph, main
from backend.app.iteration import changes
from backend.app.main import app
from shared.limits import MAX_NOTE
from backend.tests.test_mvp_contract import client, code  # noqa: F401

STEPS = list(graph.REGEN_TASK)


@pytest.fixture(autouse=True)
def ready(monkeypatch):
    monkeypatch.setattr(graph, "REGEN_READY", set(STEPS))


def until(c, kind):
    s = c.post("/api/projects?wait=true", json={"idea": "x", "options": {"fake_rejections": 0, "validation": "on", "pain_gate": True}}).json()
    for t in ("a", "b"):
        s = c.post(f"/api/projects/{s['id']}/messages?wait=true", json={"content": t}).json()
    while s["pending_checkpoint"] and s["pending_checkpoint"]["kind"] != kind:
        cp = s["pending_checkpoint"]
        ids = {"confirm_brief": ["approve"], "expert_decide": [o["id"] for o in cp["options"]][-1:]}.get(cp["kind"], [cp["options"][0]["id"]])
        s = decide(c, s, ids)
    assert s["pending_checkpoint"], s["error"]
    return s


def decide(c, s, ids):
    r = c.post(f"/api/projects/{s['id']}/checkpoints/{s['pending_checkpoint']['id']}/decision?wait=true", json={"option_ids": ids})
    assert r.status_code == 202, r.text
    return r.json()


def url(s, tail="regenerate"):
    return f"/api/projects/{s['id']}/checkpoints/{s['pending_checkpoint']['id']}/{tail}"


def redo(c, s, note="換一個方向"):
    r = c.post(url(s) + "?wait=true", json={"note": note})
    assert r.status_code == 202, r.text
    return r.json()


def versions(pid):
    return [(r["type"], r["version"]) for r in db.list_artifact_rows(pid)]


def break_agents(monkeypatch, error):
    def boom(state):
        raise error
    monkeypatch.setattr(graph, "get_agent", lambda key, state=None: (boom, False))


@pytest.mark.parametrize("kind", STEPS)
def test_redo_returns_to_the_same_gate_with_a_new_attempt(client, kind):  # noqa: F811
    s = until(client, kind)
    old = s["pending_checkpoint"]
    assert old["context"]["attempt"] == 1 and old["context"]["regen_note"] is None
    before = versions(s["id"])
    preview = client.get(url(s, "regenerate-preview")).json()
    assert preview["blocked_reason"] is None and preview["estimated_cost_usd"] is not None and preview["will_mark_stale"] == []

    s = redo(client, s, "多找學生的意見")
    cp = s["pending_checkpoint"]
    assert cp["kind"] == kind and cp["id"] != old["id"]
    assert cp["context"]["attempt"] == 2 and cp["context"]["regen_note"] == "多找學生的意見"
    assert "regen_failure" not in cp["context"]
    if kind == "select_pain":
        assert cp["context"]["note"], "原本的提示文字不能被蓋掉"
    assert set(before) <= set(versions(s["id"])), "舊版本要留著"
    assert [c for c in db.list_checkpoints(s["id"]) if c["id"] == old["id"]][0]["superseded"]
    decide(client, s, [cp["options"][0]["id"]])          # 新的把關點照常作答


@pytest.mark.parametrize("error,kind", [
    (type("Refused", (RuntimeError,), {"error_kind": "refused"})("no"), "refused"),
    (type("Cut", (RuntimeError,), {"error_kind": "truncated"})("no"), "truncated"),
    (KeyError("x"), "bug"),
])
def test_failure_keeps_the_old_result_and_the_gate(client, monkeypatch, caplog, error, kind):  # noqa: F811
    s = until(client, "select_mvp")
    before, options = versions(s["id"]), s["pending_checkpoint"]["options"]
    with monkeypatch.context() as m:
        break_agents(m, error)
        s = redo(client, s, "範圍小一點")
    cp = s["pending_checkpoint"]
    assert s["status"] == "waiting" and cp["kind"] == "select_mvp" and cp["options"] == options
    assert cp["context"]["regen_failure"] == {"kind": kind, "note": "範圍小一點"}
    assert cp["context"]["attempt"] == 1 and versions(s["id"]) == before
    assert any(r.exc_info for r in caplog.records if "重新產生失敗" in r.message), "完整錯誤要進日誌"
    s = decide(client, s, [options[0]["id"]])
    assert s["pending_checkpoint"]["kind"] == "select_style"
    assert "regen_failure" not in s["pending_checkpoint"]["context"]


def test_running_out_of_budget_midway_returns_to_the_gate(client, monkeypatch):  # noqa: F811
    s = until(client, "select_style")
    with monkeypatch.context() as m:
        break_agents(m, graph.budget.BudgetExceeded("滿了"))
        s = redo(client, s)
    assert s["pending_checkpoint"]["context"]["regen_failure"]["kind"] == "budget" and s["paused"] is None


@pytest.mark.parametrize("error", [GraphInterrupt(), db.ProjectClosed("p")])
def test_flow_control_is_not_swallowed(error):
    def inner(_):
        raise error
    with pytest.raises(type(error)):
        graph.regen_node("select_mvp", inner)({"s": {"project_id": "p", "regenerate_note": "n"}})


def test_concept_book_shows_the_regenerated_scope(client):  # noqa: F811
    s = until(client, "select_mvp")
    assert s["pending_checkpoint"]["context"]["concept"]["built_from"]["mvp_selected"] is None
    s = redo(client, s)
    cp = s["pending_checkpoint"]
    rows = lambda book: [i["label"] for x in book["sections"] if x["id"] == "mvp" for i in x["items"] if "還沒選" in i["text"]]  # noqa: E731
    assert rows(cp["context"]["concept"]) == [o["label"] for o in cp["options"]]
    assert rows(client.get(f"/api/projects/{s['id']}/concept").json()) == [o["label"] for o in cp["options"]]


def test_refusals(client, monkeypatch):  # noqa: F811
    s = until(client, "select_mvp")
    assert code(client.post(url(s), json={"note": "  "}), 422) == "feedback_required"
    assert code(client.post(f"/api/projects/{s['id']}/checkpoints/nope/regenerate", json={"note": "a"}), 404) == "checkpoint_not_found"
    decided = [c for c in db.list_checkpoints(s["id"]) if c["status"] == "decided"][0]
    assert code(client.post(f"/api/projects/{s['id']}/checkpoints/{decided['id']}/regenerate", json={"note": "a"})) == "checkpoint_not_waiting"
    assert client.post(url(s, "decision"), json={"option_ids": ["regenerate"]}).status_code == 422
    with monkeypatch.context() as m:
        m.setattr(graph, "REGEN_READY", set())
        assert code(client.post(url(s), json={"note": "a"})) == "checkpoint_not_waiting"
    db.update_project(s["id"], options={"budget_usd": 0})
    assert client.get(url(s, "regenerate-preview")).json()["blocked_reason"]
    assert code(client.post(url(s), json={"note": "a"})) == "budget_exceeded"
    monkeypatch.setenv("IDEA2POC_MODE", "replay")
    assert code(client.post(url(s), json={"note": "a"}), 403) == "replay_mode"


def test_steps_not_ready_get_no_attempt(client, monkeypatch):  # noqa: F811
    monkeypatch.setattr(graph, "REGEN_READY", set())
    cp = until(client, "select_pain")["pending_checkpoint"]
    assert "attempt" not in cp["context"] and cp["context"]["result"]["research_report"]


def test_second_click_runs_once(client, monkeypatch):  # noqa: F811
    s = until(client, "select_mvp")
    monkeypatch.setattr(db, "claim_decision", lambda *a, **k: False)
    assert client.post(url(s), json={"note": "a"}).status_code == 202
    assert not db.get_checkpoint(s["pending_checkpoint"]["id"])["superseded"]


def test_snapshot_says_what_is_being_redone(client):  # noqa: F811
    s = until(client, "select_mvp")
    cp = s["pending_checkpoint"]
    db.claim_decision(s["id"], cp["id"], {"option_ids": ["regenerate"], "text": "小一點"})
    db.update_project(s["id"], status="running", waiting_for=None)
    got = client.get(f"/api/projects/{s['id']}").json()["regenerating"]
    assert got == {"kind": "select_mvp", "note": "小一點", "started_at": db.get_checkpoint(cp["id"])["decided_at"]}


DEMO = Path(__file__).resolve().parents[1] / "demo_bundles" / "textbook.i2p.zip"


def test_old_demo_snapshot_still_reopens_and_finishes(client, monkeypatch):  # noqa: F811
    monkeypatch.setenv("IDEA2POC_ALLOW_IMPORT", "1")
    r = client.post("/api/projects/import", content=DEMO.read_bytes(), headers={"content-type": "application/zip"})
    assert r.status_code < 300, r.text
    pid = r.json()["project_id"]
    opened = client.post(f"/api/projects/{pid}/iteration/reopen")
    assert opened.status_code == 202, opened.text
    style = [c for c in db.list_checkpoints(pid) if c["kind"] == "select_style" and not c["superseded"]][-1]
    r = client.post(f"/api/projects/{pid}/checkpoints/{style['id']}/reopen?wait=true", json={"acknowledge_cost": True})
    assert r.status_code == 202, r.text
    s = r.json()
    while s["pending_checkpoint"]:
        cp = s["pending_checkpoint"]
        s = decide(client, s, {"trial": ["accept"], "confirm_brief": ["approve"]}.get(cp["kind"], [cp["options"][0]["id"]]))
    assert s["status"] == "delivered", s["error"]


def test_real_pm_agent_does_not_hide_a_model_failure(client, monkeypatch):  # noqa: F811
    """pm/mvp.py 平常會吞掉模型錯誤回原建議；重新產生時要讓畫面知道失敗了。"""
    from backend.agents.common import LLMError
    from backend.agents.pm import mvp

    s = until(client, "select_mvp")

    def down(*a, **k):
        raise LLMError("model down")

    with monkeypatch.context() as m:
        m.setattr(mvp, "complete_json", down)
        m.setattr(graph, "get_agent", lambda key, state=None: (mvp.run, True))
        s = redo(client, s, "範圍小一點")
    cp = s["pending_checkpoint"]
    assert cp["kind"] == "select_mvp" and cp["context"]["regen_failure"]["kind"] == "llm"
    assert cp["context"]["attempt"] == 1


def _claim_without_running(c, s, monkeypatch, note="小一點"):
    """搶到關卡、流程還沒往下走就被關掉。"""
    with monkeypatch.context() as m:
        m.setattr(app.state.orch, "resume", lambda *a: None)
        assert c.post(url(s), json={"note": note}).status_code == 202


def test_restart_after_claim_can_be_retried(client, monkeypatch):  # noqa: F811
    s = until(client, "select_mvp")
    old = s["pending_checkpoint"]["id"]
    _claim_without_running(client, s, monkeypatch)
    with TestClient(app) as again:                      # 啟動時把執行中的專案標成中斷
        assert again.get(f"/api/projects/{s['id']}").json()["status"] == "failed"
        s = again.post(f"/api/projects/{s['id']}/retry?wait=true").json()
        cp = s["pending_checkpoint"]
        assert cp["id"] != old and cp["status"] == "pending" and cp["context"]["attempt"] == 2, s["error"]
        assert decide(again, s, [cp["options"][0]["id"]])["pending_checkpoint"]["kind"] == "select_style"


def test_concept_during_a_second_redo_shows_the_previous_result(client, monkeypatch):  # noqa: F811
    s = redo(client, until(client, "select_mvp"))
    shown = client.get(f"/api/projects/{s['id']}/concept").json()["sections"]
    _claim_without_running(client, s, monkeypatch, "再小一點")
    assert client.get(f"/api/projects/{s['id']}/concept").json()["sections"] == shown


@pytest.mark.parametrize("other", ["regenerate", "decision"])
def test_two_requests_at_once_only_one_runs(client, other):  # noqa: F811
    s = until(client, "select_mvp")
    bodies = {"regenerate": {"note": "a"}, "decision": {"option_ids": [s["pending_checkpoint"]["options"][0]["id"]]}}
    barrier = threading.Barrier(2)

    def send(tail):
        barrier.wait()
        return client.post(url(s, tail) + "?wait=true", json=bodies[tail]).status_code

    with ThreadPoolExecutor(2) as pool:
        codes = list(pool.map(send, ["regenerate", other]))
    assert all(x in (202, 409) for x in codes), codes
    deadline = time.time() + 30
    while client.get(f"/api/projects/{s['id']}").json()["status"] == "running" and time.time() < deadline:
        time.sleep(0.2)
    after = client.get(f"/api/projects/{s['id']}").json()
    assert after["status"] == "waiting" and after["pending_checkpoint"]["status"] == "pending", after["error"]
    ran = [t for t in db.list_tasks(s["id"]) if t["task"] in ("pm_mvp", "design")]
    assert len(ran) == 2, "原本一次，兩個請求只有一個多跑一次"


def test_timeout_keeps_the_old_result(client, monkeypatch):  # noqa: F811
    s = until(client, "select_mvp")
    with monkeypatch.context() as m:
        break_agents(m, graph.runner.AgentTimeout("slow"))
        s = redo(client, s)
    assert s["pending_checkpoint"]["context"]["regen_failure"]["kind"] == "timeout"


def test_note_length_and_closed_project(client):  # noqa: F811
    s = until(client, "select_mvp")
    cid = s["pending_checkpoint"]["id"]
    assert code(client.post(url(s), json={"note": "字" * (MAX_NOTE + 1)}), 422) == "note_too_long"
    assert client.post(url(s) + "?wait=true", json={"note": "字" * MAX_NOTE}).status_code == 202
    db.update_project(s["id"], status="delivered", waiting_for=None)
    assert code(client.post(f"/api/projects/{s['id']}/checkpoints/{cid}/regenerate", json={"note": "a"})) == "project_closed"


def test_many_redos_in_a_row(client):  # noqa: F811
    s = until(client, "select_mvp")
    for n in range(2, 6):
        s = redo(client, s, f"第{n}次")
        assert s["pending_checkpoint"]["context"]["attempt"] == n
    assert [c["kind"] for c in db.list_checkpoints(s["id"]) if c["status"] == "pending"] == ["select_mvp"]


def test_no_sources_has_its_own_kind(client, monkeypatch):  # noqa: F811
    s = until(client, "select_mvp")
    with monkeypatch.context() as m:
        break_agents(m, NoSources("x"))
        s = redo(client, s)
    assert s["pending_checkpoint"]["context"]["regen_failure"]["kind"] == "no_sources"


def test_withdraw_after_an_interrupted_decision_is_not_stuck(client, monkeypatch):  # noqa: F811
    s = until(client, "select_mvp")
    cp = s["pending_checkpoint"]
    with monkeypatch.context() as m:
        m.setattr(app.state.orch, "resume", lambda *a: None)
        assert client.post(url(s, "decision"), json={"option_ids": [cp["options"][0]["id"]]}).status_code == 202
    with TestClient(app) as again:
        assert again.post(url(s, "reopen") + "?wait=true", json={"acknowledge_cost": True}).status_code == 202
        assert db.unapplied_decision(s["id"]) is None
        s = again.get(f"/api/projects/{s['id']}").json()
        assert s["pending_checkpoint"]["kind"] == "select_mvp", s["error"]
        assert decide(again, s, [s["pending_checkpoint"]["options"][0]["id"]])["pending_checkpoint"]["kind"] == "select_style"


def test_retry_resends_the_attachments(client, monkeypatch):  # noqa: F811
    s = until(client, "select_mvp")
    cid = s["pending_checkpoint"]["id"]
    assert db.claim_decision(s["id"], cid, {"option_ids": ["a"], "text": "t"})
    db.add_message(s["id"], "user", "t", meta={"checkpoint_id": cid, "images": ["i1"], "files": [{"name": "f"}]})
    db.update_project(s["id"], status="failed")
    sent = []
    monkeypatch.setattr(app.state.orch, "resume", lambda pid, value: sent.append(value))
    assert client.post(f"/api/projects/{s['id']}/retry").status_code == 202
    assert sent == [{"option_ids": ["a"], "text": "t", "images": ["i1"], "files": [{"name": "f"}]}]


def test_a_withdrawn_pending_card_cannot_be_decided(client):  # noqa: F811
    """撤回與決定撞在一起：舊卡已作廢，晚到的決定不能套到現在的關卡。"""
    s = until(client, "select_mvp")
    cid = s["pending_checkpoint"]["id"]
    db.supersede_checkpoint(cid)
    assert db.claim_decision(s["id"], cid, {"option_ids": ["a"]}) is False


def test_shutdown_mid_step_reads_as_interrupted_and_can_be_retried(client, monkeypatch):  # noqa: F811
    s = until(client, "select_mvp")
    with monkeypatch.context() as m:
        break_agents(m, RuntimeError("cannot schedule new futures after shutdown"))
        s = redo(client, s)
    assert s["status"] == "failed" and s["error"] == db.INTERRUPTED, s["error"]
    s = client.post(f"/api/projects/{s['id']}/retry?wait=true").json()
    assert s["pending_checkpoint"]["context"]["attempt"] == 2, s["error"]


@pytest.mark.parametrize("run_status,blocked", [("running", True), ("stopping", True), ("paused_budget", False)])
def test_no_regeneration_while_a_test_run_is_going(client, monkeypatch, run_status, blocked):  # noqa: F811
    s = until(client, "select_mvp")
    monkeypatch.setattr(changes.store, "list_runs", lambda pid, unfinished=False: [{"status": run_status, "created_at": ""}])
    reason = client.get(url(s, "regenerate-preview")).json()["blocked_reason"]
    assert (reason is not None and "內測" in reason) == blocked
    res = client.post(url(s) + "?wait=true", json={"note": "小一點"})
    if not blocked:
        assert res.status_code == 202
        return
    assert code(res) == "run_active"
    after = client.get(f"/api/projects/{s['id']}").json()
    assert after["status"] == "waiting" and after["pending_checkpoint"] == s["pending_checkpoint"]
