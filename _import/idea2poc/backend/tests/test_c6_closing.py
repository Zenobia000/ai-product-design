"""C6：結案。PRD 存好才結案；失敗、到上限或期間有變動都不結案；成效由人填，重新結案會帶過去。"""
import threading

import pytest

from backend.app import budget, db, validation
from backend.app.testing import ai, fake_ai, store
from backend.tests.test_c1_documents import ready
from backend.tests.test_c3_runs import begin, done, quick, until  # noqa: F401
from backend.tests.test_c5_changes import wait
from backend.tests.test_mvp_contract import client, code, drive, pid  # noqa: F401


def finish(c, pid):
    return c.post(f"/api/projects/{pid}/iteration/next", json={"action": "finish"})


def prd(c, pid, ok=lambda d: d["job"]["status"] != "running"):
    return wait(lambda: c.get(f"/api/projects/{pid}/iteration/closing-prd").json(), ok)


def closed(c, pid):
    return wait(lambda: c.get(f"/api/projects/{pid}").json(), lambda p: p["status"] == "delivered")


@pytest.mark.parametrize("mode", ["0to1", "upload"])
def test_finishing_saves_the_prd_and_closes(client, pid, mode):      # noqa: F811
    p = drive(client, until="trial")["id"] if mode == "0to1" else pid
    ready(client, p)
    rid = until(client, begin(client, p), done)["id"]
    assert prd(client, p)["status"] == "none" and "finish" in client.get(f"/api/projects/{p}/flow").json()["actions"]
    r = finish(client, p)
    assert r.status_code == 202 and r.json()["phase"] != "closed"
    assert closed(client, p)["phase"] == "closed"
    d = prd(client, p)
    assert (d["status"], d["version"], d["run_id"], d["target_version"], d["stale"]) == ("ready", 1, rid, 1, False) and d["sections"] and d["outcome"] is None
    base = f"/api/projects/{p}/iteration"
    assert client.put(f"{base}/closing-prd", json={"base_version": 1, "outcome": {"metric": "預約完成率"}}).json()["version"] == 2
    assert code(client.put(f"{base}/closing-prd", json={"base_version": 1, "outcome": {}})) == "version_conflict"
    assert client.post(f"{base}/reopen").status_code == 202
    d = prd(client, p)
    assert d["stale"] and [x["code"] for x in d["stale_reasons"]] == ["project_reopened"]
    filled = d["outcome_filled_at"]
    assert filled and d["outcome_version"] == 1
    r = client.post(f"{base}/next", json={"action": "finish", "note": "NOTE-MARK 寫短一點"})
    assert r.status_code == 202
    closed(client, p)
    d = prd(client, p, lambda d: d["version"] == 3)
    assert d["outcome"]["metric"] == "預約完成率" and not d["stale"]                    # 人填的成效帶到新版，時間不變
    assert (d["outcome_filled_at"], d["outcome_version"]) == (filled, 1)
    assert "NOTE-MARK 寫短一點" in d["sections"][-1]["body"] and "預約完成率" not in str([d["sections"], d["requirements"]])
    assert [(e["number"], e["version"]) for e in d["editions"]] == [(1, 2), (2, 3)]           # 存成效不算新的一份
    kept = client.get(f"{base}/closing-prd?version=2").json()
    assert kept["outcome"]["metric"] == "預約完成率" and kept["stale_reasons"][0]["code"] == "newer_version"
    old = client.get(f"{base}/closing-prd?version=1").json()
    assert (old["version"], old["outcome"], old["stale_reasons"][0]["code"]) == (1, None, "newer_version") and "NOTE-MARK" not in str(old["sections"])
    assert code(client.get(f"{base}/closing-prd?version=9"), 404) == "not_found"
    assert client.post(f"{base}/next", json={"action": "finish", "note": "x" * 4001}).status_code in (409, 422)


def test_a_failed_prd_does_not_close(client, monkeypatch):      # noqa: F811
    p = drive(client, until="trial")["id"]
    real = fake_ai.closing_prd
    monkeypatch.setattr(fake_ai, "closing_prd", lambda i: 1 / 0)
    finish(client, p)
    d = prd(client, p)
    assert (d["status"], d["job"]["status"]) == ("none", "failed")
    s = client.get(f"/api/projects/{p}").json()
    assert s["status"] == "waiting" and s["pending_checkpoint"]["kind"] == "trial"
    monkeypatch.setattr(fake_ai, "closing_prd", real)
    finish(client, p)
    assert closed(client, p) and prd(client, p)["run_id"] is None                        # 沒測過也能結案


def test_pressing_twice_makes_one_prd_and_a_change_meanwhile_keeps_it_open(client, monkeypatch):      # noqa: F811
    s = drive(client, until="trial")
    p, cp = s["id"], s["pending_checkpoint"]["id"]
    real, go, asked = fake_ai.closing_prd, threading.Event(), []

    def slow(i):
        asked.append(i)
        go.wait(20)
        return real(i)
    monkeypatch.setattr(fake_ai, "closing_prd", slow)
    assert finish(client, p).status_code == finish(client, p).status_code == 202
    assert client.post(f"/api/projects/{p}/checkpoints/{cp}/decision?wait=true", json={"option_ids": ["revise"], "text": "按鈕放大"}).status_code < 300
    go.set()
    d = prd(client, p)
    assert len(asked) == 1 and (d["job"]["status"], d["job"]["error"]["code"], d["version"]) == ("failed", "project_changed", 0)
    assert client.get(f"/api/projects/{p}").json()["status"] != "delivered"


def test_closing_waits_for_a_run_and_for_the_budget(client):      # noqa: F811
    p = drive(client, until="trial")["id"]
    r = store.create_run(p, device="desktop", target_version=1, persona_version=1, plan_version=1, budget_usd=1, snapshot={"personas": [], "tasks": []}, progress={})
    assert code(finish(client, p)) == "run_active" and "finish" not in client.get(f"/api/projects/{p}/flow").json()["actions"]
    store.move_run(r["id"], ("pending",), status="stopped", ended_at=db.now())
    db.add_usage(p, "x", "m", cost_usd=99)
    assert code(finish(client, p)) == "budget_exceeded"


def test_the_budget_pauses_closing_and_raising_it_finishes(client, monkeypatch):      # noqa: F811
    p = drive(client, until="trial")["id"]
    limit, real = budget.status(p)["limit_usd"], ai.call

    def call(step, pid, inp, *a):
        if step == "closing_prd" and not db.get_project(pid)["options"].get("spent"):
            db.add_usage(pid, "x", "m", cost_usd=limit + 1)
            db.update_project(pid, options={**db.get_project(pid)["options"], "spent": True})
        return real(step, pid, inp, *a)
    monkeypatch.setattr(ai, "call", call)
    finish(client, p)
    assert prd(client, p)["job"]["status"] == "paused_budget"
    assert client.post(f"/api/projects/{p}/budget", json={"limit_usd": budget.spent(p) + 5}).json()["resumed"]
    assert closed(client, p)


def test_every_testimony_reaches_the_step_that_filters_and_counts(client, monkeypatch):      # noqa: F811
    p = drive(client, until="trial")["id"]
    said = [{"id": "T1", "quote": "可以", "review_status": "verified", "external_ok": True}, {"id": "T2", "quote": "不可以外送", "review_status": "verified"}]
    monkeypatch.setattr(validation, "load", lambda pid: {"testimonies": said})
    seen, real = [], fake_ai.closing_prd
    monkeypatch.setattr(fake_ai, "closing_prd", lambda i: seen.append(i) or real(i))
    finish(client, p)
    closed(client, p)
    assert [t["id"] for t in seen[0].human_testimonies] == ["T1", "T2"]
    left = next(x["body"] for x in prd(client, p)["sections"] if x["title"] == "還沒驗證的事")
    assert "有 1 則真人證言沒有納入" in left


def test_every_round_is_in_it_and_only_this_project(client, pid):      # noqa: F811
    ready(client, pid)
    first = until(client, begin(client, pid), done)["id"]
    second = until(client, begin(client, pid, device="mobile"), done)["id"]
    finish(client, pid)
    closed(client, pid)
    d = prd(client, pid)
    text = next(x["body"] for x in d["sections"] if x["title"].startswith("內測結果"))
    assert "第 1 輪，測第 1 版（電腦尺寸）" in text and "第 2 輪，測第 1 版（手機尺寸）" in text and "不是真人" in text
    assert d["run_id"] == second and [x["ref"] for x in d["based_on"]] == [first, second, "1"]
    assert all("來源：" in x["body"] or x["body"].startswith("沒有資料") for x in d["sections"])
    assert next(x["body"] for x in d["sections"] if x["title"] == "改版紀錄").startswith("沒有資料") and next(x["body"] for x in d["sections"] if x["title"].startswith("原型功能")).startswith("沒有資料")
    assert all(r["basis"] for r in d["requirements"])


def test_a_run_after_reopening_marks_the_old_prd(client, pid):      # noqa: F811
    ready(client, pid)
    until(client, begin(client, pid), done)
    finish(client, pid)
    closed(client, pid)
    client.post(f"/api/projects/{pid}/iteration/reopen")
    until(client, begin(client, pid), done)
    assert [x["code"] for x in prd(client, pid)["stale_reasons"]] == ["upstream_changed", "project_reopened"]


def test_a_paused_closing_is_dropped_when_something_else_runs(client, pid):      # noqa: F811
    job, _ = store.start_job(pid, "closing_prd", {"final_version": 1, "checkpoint_id": None, "note": ""})
    store.fail_job(pid, "closing_prd", job["token"], "paused_budget", {"code": "budget_exceeded", "message": "x"})
    store.create_run(pid, device="desktop", target_version=1, persona_version=1, plan_version=1, budget_usd=1, snapshot={"personas": [], "tasks": []}, progress={})
    client.post(f"/api/projects/{pid}/budget", json={"limit_usd": 90})
    assert prd(client, pid)["job"]["error"]["code"] == "run_active" and client.get(f"/api/projects/{pid}").json()["paused"] is None
