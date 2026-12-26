"""改版：從內測報告產生方案、選方案、直接修改、改完再測、退回前面的決定（契約 §2.4）。AI 是假的，流程是真的。"""
import base64
import io
import time
import zipfile

import pytest

from backend.app import db
from backend.app.iteration import changes
from backend.app.testing import fake_ai, store
from backend.tests.test_c1_documents import ready
from backend.tests.test_c3_runs import begin, done, quick, until  # noqa: F401
from backend.tests.test_mvp_contract import client, code, drive, pid  # noqa: F401


def after_a_run(c, **options):
    """走到試用、測完一輪、有問題。"""
    pid = drive(c, until="trial", **{"fake_triage": "fix", **options})["id"]
    ready(c, pid)
    return pid, until(c, begin(c, pid), done)["id"]


def wait(get, test, seconds=20):
    end = time.time() + seconds
    while time.time() < end:
        r = get()
        if test(r):
            return r
        time.sleep(0.02)
    pytest.fail(f"等不到：{r}")


def proposed(c, pid, rid, **over):
    base = f"/api/projects/{pid}/iteration/proposals"
    before = c.get(base).json()["version"]
    r = c.post(base, json={"run_id": rid, **over})
    assert r.status_code == 202, r.text
    return wait(lambda: c.get(base).json(), lambda d: d["job"]["status"] != "running" and d["version"] == before + 1)


def last(c, pid, *status):
    return wait(lambda: (c.get(f"/api/projects/{pid}/iteration/revisions").json() or [{"status": ""}])[-1], lambda r: r["status"] in status)


def choose(c, pid, proposal_id, **body):
    return c.post(f"/api/projects/{pid}/iteration/proposals/{proposal_id}/select", json=body)


def test_from_report_to_a_new_version_and_testing_it_again(client):
    pid, rid = after_a_run(client)
    flow = lambda: client.get(f"/api/projects/{pid}/flow").json()      # noqa: E731
    assert flow()["phase"] == "testing" and {"propose", "revise", "retest"} <= set(flow()["actions"])
    d = proposed(client, pid, rid, note="保守一點")
    assert (d["status"], d["run_id"], d["base_version"], d["note"], d["editable"], d["stale"], d["selectable_base_versions"]) == ("ready", rid, 1, "保守一點", True, False, [1])
    issues = {i["id"] for i in client.get(f"/api/projects/{pid}/testing/runs/{rid}/report").json()["issues"]}
    assert {i for x in d["proposals"] for ch in x["changes"] for i in ch["issue_ids"]} <= issues
    assert flow()["phase"] == "iteration" and "select_proposal" in flow()["actions"]
    r = choose(client, pid, d["proposals"][0]["id"], note="按鈕大一點")
    assert r.status_code == 202 and (r.json()["status"], r.json()["base_version"], r.json()["source"]) == ("running", 1, "proposal")
    r = last(client, pid, "completed")
    assert r["to_version"] > 1 and r["acceptance_verdict"] == "pass" and r["changes"] and r["stage"] is None
    texts = [m["content"] for m in db.list_messages(pid) if (m.get("meta") or {}).get("proposal_id")]
    assert len(texts) == 1 and d["proposals"][0]["changes"][0]["text"] in texts[0] and "按鈕大一點" in texts[0]
    assert client.get(f"/api/projects/{pid}/iteration/proposals").json()["selected_ids"] == [d["proposals"][0]["id"]]
    old = client.get(f"/api/projects/{pid}/testing/runs/{rid}/report").json()
    assert old["stale"] and old["stale_reasons"][0]["code"] == "newer_version" and old["issues"]      # 舊報告仍看得到
    again = client.post(f"/api/projects/{pid}/iteration/next", json={"action": "retest"}).json()["run"]
    again = until(client, f"/api/projects/{pid}/testing/runs/{again['id']}", done)
    assert again["target_version"] == r["to_version"] and not again["stale"] and flow()["phase"] == "testing"
    assert client.get(f"/api/projects/{pid}/iteration/proposals").json()["stale_reasons"][0]["code"] == "newer_version"


def test_the_other_proposal_and_an_older_version_can_still_be_chosen(client):
    pid, rid = after_a_run(client)
    a, b = [x["id"] for x in proposed(client, pid, rid)["proposals"]]
    choose(client, pid, a)
    first = last(client, pid, "completed")["to_version"]
    second = proposed(client, pid, rid)
    assert second["version"] == 2 and second["selectable_base_versions"] == [1, first] and not {a, b} & {x["id"] for x in second["proposals"]}
    assert client.get(f"/api/projects/{pid}/iteration/proposals?version=1").json()["proposals"][1]["id"] == b
    r = choose(client, pid, b, base_version=1).json()                 # 舊組的 B 案，從第 1 版出發
    assert r["base_version"] == 1
    r = wait(lambda: client.get(f"/api/projects/{pid}/iteration/revisions").json(), lambda x: len(x) == 2 and x[-1]["status"] == "completed")[-1]
    assert r["to_version"] > first
    assert code(choose(client, pid, a, base_version=99)) == "base_version_unavailable"
    assert code(choose(client, pid, "prp_nope"), 404) == "not_found"
    assert client.get(f"/api/projects/{pid}").json()["pending_checkpoint"]["kind"] == "trial"


def test_a_change_that_needs_a_decision_first(client):
    pid, rid = after_a_run(client, fake_triage="new_feature")
    choose(client, pid, proposed(client, pid, rid)["proposals"][0]["id"])
    r = last(client, pid, "needs_decision")
    p = client.get(f"/api/projects/{pid}").json()
    assert r["checkpoint_id"] == p["pending_checkpoint"]["id"] and p["phase"] == "iteration"
    while (p := client.get(f"/api/projects/{pid}").json())["pending_checkpoint"]["kind"] != "trial":
        cp = p["pending_checkpoint"]
        client.post(f"/api/projects/{pid}/checkpoints/{cp['id']}/decision?wait=true", json={"option_ids": [cp["options"][0]["id"]]})
    assert last(client, pid, "completed")["to_version"] > 1


def test_what_cannot_be_done_says_so_and_makes_no_version(client):
    pid, rid = after_a_run(client, fake_triage="new_capability", fake_capability="unsupported")
    choose(client, pid, proposed(client, pid, rid)["proposals"][0]["id"])
    r = last(client, pid, "no_change")
    assert r["to_version"] is None and r["error"]["code"] == "unsupported_capability" and "做不到" in r["error"]["message"]


def test_the_project_budget_pauses_a_change_and_raising_it_continues(client, monkeypatch):
    from backend.app import budget, registry
    pid, rid = after_a_run(client)
    x = proposed(client, pid, rid)["proposals"][0]["id"]
    real, limit = registry.FAKES["pm_triage"], budget.status(pid)["limit_usd"]

    def costly(s):
        db.add_usage(pid, "x", "m", cost_usd=limit + 1)
        return real(s)
    monkeypatch.setitem(registry.FAKES, "pm_triage", costly)
    choose(client, pid, x)
    assert last(client, pid, "paused_budget")["error"]["code"] == "budget_exceeded"
    p = client.get(f"/api/projects/{pid}").json()
    assert p["phase"] == "iteration" and p["paused"]
    assert client.post(f"/api/projects/{pid}/budget", json={"limit_usd": budget.spent(pid) + 5}).json()["resumed"]
    assert last(client, pid, "completed")["to_version"] > 1


def test_no_change_starts_when_the_budget_is_already_used_up(client):
    pid, rid = after_a_run(client)
    x = proposed(client, pid, rid)["proposals"][0]["id"]
    db.add_usage(pid, "x", "m", cost_usd=99)
    cp = client.get(f"/api/projects/{pid}").json()["pending_checkpoint"]["id"]
    assert code(choose(client, pid, x)) == "budget_exceeded"
    assert code(client.post(f"/api/projects/{pid}/checkpoints/{cp}/decision", json={"option_ids": ["revise"], "text": "改"})) == "budget_exceeded"
    assert client.get(f"/api/projects/{pid}").json()["pending_checkpoint"]["id"] == cp and client.get(f"/api/projects/{pid}/iteration/revisions").json() == []


def test_proposals_stop_at_the_budget_and_continue(client):
    pid, rid = after_a_run(client)
    db.add_usage(pid, "x", "m", cost_usd=1.0)
    db.update_project(pid, options={**db.get_project(pid)["options"], "budget_usd": 0.5})
    base = f"/api/projects/{pid}/iteration/proposals"
    client.post(base, json={"run_id": rid})
    d = wait(lambda: client.get(base).json(), lambda d: d["job"]["status"] != "running")
    assert d["job"]["status"] == "paused_budget" and client.get(f"/api/projects/{pid}").json()["paused"]
    assert client.post(f"/api/projects/{pid}/budget", json={"limit_usd": 50}).json()["resumed"]
    assert wait(lambda: client.get(base).json(), lambda d: d["version"] == 1)["proposals"]


def test_a_direct_change_after_testing_started_is_recorded(client):
    pid = drive(client, until="trial", fake_triage="fix")["id"]
    say = lambda: client.post(f"/api/projects/{pid}/checkpoints/{client.get(f'/api/projects/{pid}').json()['pending_checkpoint']['id']}/decision?wait=true",      # noqa: E731
                              json={"option_ids": ["revise"], "text": "按鈕放大"})
    assert say().status_code == 202 and client.get(f"/api/projects/{pid}/iteration/revisions").json() == []      # 還沒開始內測：不記
    ready(client, pid)
    base = client.get(f"/api/projects/{pid}/flow").json()["current_version"]
    assert say().status_code == 202
    r = last(client, pid, "completed")
    assert (r["source"], r["proposal_id"], r["note"], r["changes"], r["base_version"]) == ("direct", None, "按鈕放大", [], base) and r["to_version"] > base
    assert client.get(f"/api/projects/{pid}/flow").json()["phase"] == "iteration"


def test_going_back_marks_everything_stale_but_keeps_it(client):
    pid, rid = after_a_run(client)
    proposed(client, pid, rid)
    cps = {c["kind"]: c["id"] for c in client.get(f"/api/projects/{pid}/checkpoints").json()}
    r = client.post(f"/api/projects/{pid}/iteration/next", json={"action": "back", "step": "checkpoint", "checkpoint_id": cps["select_style"], "acknowledge_cost": True})
    assert r.status_code == 202 and r.json()["phase"] == "discovery"
    d = client.get(f"/api/projects/{pid}/iteration/proposals").json()
    assert d["proposals"] and "upstream_reopened" in [x["code"] for x in d["stale_reasons"]]
    rep = client.get(f"/api/projects/{pid}/testing/runs/{rid}/report").json()
    assert rep["issues"] and "upstream_reopened" in [x["code"] for x in rep["stale_reasons"]]
    assert not client.get(f"/api/projects/{pid}/testing/personas").json()["stale"]


def test_what_blocks_a_change(client, monkeypatch):
    pid, rid = after_a_run(client)
    x = proposed(client, pid, rid)["proposals"][0]["id"]
    cp = client.get(f"/api/projects/{pid}").json()["pending_checkpoint"]["id"]
    with monkeypatch.context() as m:
        m.setattr(changes, "testing_now", lambda pid: True)
        assert code(choose(client, pid, x)) == "run_active"
        assert code(client.post(f"/api/projects/{pid}/checkpoints/{cp}/decision", json={"option_ids": ["revise"], "text": "改"})) == "run_active"
    db.update_project(pid, status="running", waiting_for=None)
    assert code(choose(client, pid, x)) == "trial_not_waiting"
    assert client.get(f"/api/projects/{pid}/iteration/revisions").json() == []      # 沒開始的不留紀錄


def uploaded(c, pid):
    ready(c, pid)
    return until(c, begin(c, pid), done)["id"]


def test_an_uploaded_site_is_edited_into_a_new_version(client, pid):      # noqa: F811
    from backend.app import uploads
    rid = uploaded(client, pid)
    d = proposed(client, pid, rid)
    assert d["editable"] and d["reason_code"] is None
    before = {f: f.read_bytes() for f in uploads.version_dir(pid, 1).rglob("*") if f.is_file()}
    assert choose(client, pid, d["proposals"][0]["id"]).json()["status"] == "running"
    r = last(client, pid, "completed", "failed")
    assert r["status"] == "completed" and (r["base_version"], r["to_version"]) == (1, 2)
    assert before == {f: f.read_bytes() for f in uploads.version_dir(pid, 1).rglob("*") if f.is_file()}      # 原本的版本沒有動
    assert "（已修改）" in (uploads.version_dir(pid, 2) / "index.html").read_text("utf-8")
    shown = r["comparisons"][0]
    assert shown["page"] == "index.html" and all(client.get(shown[k]).content.startswith(b"\x89PNG") for k in ("before_url", "after_url"))
    assert client.get(shown["after_url"].replace("1-after", "../../x")).status_code == 404
    versions = client.get(f"/api/projects/{pid}/versions").json()
    assert [(v["source"], v["revision_id"]) for v in versions] == [("upload", None), ("revision", r["id"])]
    f = client.get(f"/api/projects/{pid}/flow").json()
    assert f["phase"] == "iteration" and f["current_version"] == 2
    choose(client, pid, d["proposals"][1]["id"], base_version=1)                 # 另一案，仍從第 1 版出發
    assert wait(lambda: client.get(f"/api/projects/{pid}/iteration/revisions").json(), lambda x: len(x) == 2 and x[-1]["status"] == "completed")[-1]["to_version"] == 3


@pytest.mark.parametrize("bad", ["check", "scope", "archive", "extra", "other", "same", "pictures"])
def test_an_edit_that_fails_its_checks_makes_no_version(client, pid, monkeypatch, bad):      # noqa: F811
    from backend.app import uploads
    from backend.app.testing import tester
    real, tried = fake_ai.edits, []

    def edits(i):
        tried.append(i.problem)
        out = real(i)
        if bad == "check":
            out.edits[0]["oldText"] = "這段不存在"
        if bad == "scope":
            out.edits[0]["path"] = "other.js"
        return out
    monkeypatch.setattr(fake_ai, "edits", edits)
    call = tester.call
    if bad in ("extra", "other", "same", "pictures"):      # 執行器說成功，但送回來的不是核准的修改
        def tampered(m, path, body=None, *a, **k):
            r = call(m, path, body, *a, **k)
            if not path.endswith("/apply"):
                return r
            if bad == "pictures":
                return {**r, "comparisons": [{"pagePath": "index.html"}]}
            files = uploads.unpack(base64.b64decode(r["archive"]))
            files.update({"extra": {"new.js": b"x()"}, "other": {"index.html": files["index.html"] + b"<script>x()</script>"}, "same": {"style.css": b"body{display:none}"}}[bad])
            out = io.BytesIO()
            with zipfile.ZipFile(out, "w") as z:
                for n, b in files.items():
                    z.writestr(n, b)
            return {**r, "archive": base64.b64encode(out.getvalue()).decode()}
        monkeypatch.setattr(tester, "call", tampered)
    if bad == "archive":
        monkeypatch.setattr(tester, "call", lambda m, path, *a, **k: {**call(m, path, *a, **k), "archive": "UEsDBA=="} if path.endswith("/apply") else call(m, path, *a, **k))
    rid = uploaded(client, pid)
    d = proposed(client, pid, rid)
    choose(client, pid, d["proposals"][0]["id"])
    r = last(client, pid, "completed", "failed")
    assert r["status"] == "failed" and r["to_version"] is None and "沒有產生新版本" in r["error"]["message"] and "pit_" not in r["error"]["message"]
    assert uploads.latest(pid) == 1 and len(tried) == (2 if bad == "check" else 1) and (bad != "check" or tried[1])
    assert "select_proposal" in client.get(f"/api/projects/{pid}/flow").json()["actions"]                    # 可以再選一次


def test_a_reply_that_is_too_large_is_not_mistaken_for_a_missing_tester(monkeypatch):
    import http.server
    import threading
    from backend.app.testing import tester

    class Big(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            body = b'{"a": "' + b"x" * 200 + b'"}'
            self.rfile.read(int(self.headers["Content-Length"]))
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a): pass
    srv = http.server.HTTPServer(("127.0.0.1", 0), Big)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    monkeypatch.setenv("UXT_TESTER_URL", f"http://127.0.0.1:{srv.server_port}")
    try:
        monkeypatch.setattr(tester, "MAX_BODY", 209)              # 剛好這麼大還可以
        assert tester.call("POST", "/internal/files/apply", {})["a"]
        monkeypatch.setattr(tester, "MAX_BODY", 208)
        with pytest.raises(tester.TesterError) as e:
            tester.call("POST", "/internal/files/apply", {})
        assert e.value.code == "result_too_large"
    finally:
        srv.shutdown()
        srv.server_close()


def test_an_upload_the_ai_cannot_edit_still_gets_proposals(client, pid, monkeypatch):      # noqa: F811
    from backend.app.testing import site_support
    monkeypatch.setattr(site_support, "check", lambda pid, v: {"editable": False, "reason_code": "bundled_output", "reason": site_support.REASONS["bundled_output"]})
    d = proposed(client, pid, uploaded(client, pid))
    assert d["editable"] is False and d["reason_code"] == "bundled_output" and d["reason"] and len(d["proposals"]) == 2
    assert code(choose(client, pid, d["proposals"][0]["id"])) == "not_editable"


def test_no_issues_means_nothing_to_propose(client, pid, monkeypatch):      # noqa: F811
    from backend.app.testing import ai
    monkeypatch.setattr(fake_ai, "analyze", lambda i: ai.AnalyzeOut(models=["fake"], analysis={"issues": [], "observations": []}, message="有 1 個問題對不上紀錄，沒有列出"))
    rid = uploaded(client, pid)
    assert code(client.post(f"/api/projects/{pid}/iteration/proposals", json={"run_id": rid})) == "no_issues"
    a = client.get(f"/api/projects/{pid}/testing/runs/{rid}").json()
    assert a["analysis"]["message"] == "有 1 個問題對不上紀錄，沒有列出" and a["demo"] is True


def test_feedback_before_testing_pauses_at_the_budget_and_continues(client):
    """以前會被帶回重選功能範圍；到上限只能暫停。"""
    from backend.app import budget
    s = drive(client, until="trial", fake_triage="fix")
    pid, cp = s["id"], s["pending_checkpoint"]["id"]
    db.add_usage(pid, "x", "m", cost_usd=budget.status(pid)["limit_usd"] + 1)
    client.post(f"/api/projects/{pid}/checkpoints/{cp}/decision?wait=true", json={"option_ids": ["revise"], "text": "按鈕放大"})
    p = client.get(f"/api/projects/{pid}").json()
    assert p["paused"] and p["pending_checkpoint"] is None
    assert client.post(f"/api/projects/{pid}/budget", json={"limit_usd": budget.spent(pid) + 5}).json()["resumed"]
    p = wait(lambda: client.get(f"/api/projects/{pid}").json(), lambda p: p["status"] == "waiting")
    assert p["pending_checkpoint"]["kind"] == "trial" and p["pending_checkpoint"]["context"]["poc_version"] > 1


def test_a_change_cut_off_by_a_restart_can_be_retried(client):
    pid, rid = after_a_run(client)
    r = store.create_revision(pid, 1, "prp_x", {"source": "proposal", "base_version": 1, "note": None, "changes": [], "unverified": [], "sent": False})
    changes.after_restart()
    got = client.get(f"/api/projects/{pid}/iteration/revisions").json()[-1]
    assert (got["id"], got["status"], got["error"]["code"]) == (r["id"], "failed", "interrupted")
    r = store.create_revision(pid, 1, "prp_y", {"source": "proposal", "base_version": 1, "note": None, "changes": [], "unverified": [], "sent": True})
    db.update_project(pid, status="failed", waiting_for=None)
    changes.after_restart()
    assert client.get(f"/api/projects/{pid}/iteration/revisions").json()[-1]["status"] == "failed" and changes.current(pid)["id"] == r["id"]


def test_windows_line_endings_survive_an_edit():
    from backend.app.iteration import site_edit
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("index.html", b"<title>a</title>\r\n<p>b</p>\r\n")
    want = site_edit._expected(base64.b64encode(out.getvalue()).decode(), [{"path": "index.html", "oldText": "</title>\n<p>b", "newText": "</title>\n<p>c"}])
    assert want == {"index.html": b"<title>a</title>\r\n<p>c</p>\r\n"}


# ---------------------------------------------------------------- 說實話：沒改到、只改到一部分
def test_a_new_version_without_any_change_is_not_called_completed(client):
    pid, rid = after_a_run(client, fake_fix_noop=True, fake_triage_targets=["dev"])
    choose(client, pid, proposed(client, pid, rid)["proposals"][0]["id"])
    r = last(client, pid, "completed", "no_change")
    assert (r["status"], r["to_version"], r["error"]["code"]) == ("no_change", None, "not_applied") and "沒有成功改到" in r["error"]["message"]
    assert store.get_revision(r["id"])["data"]["made_version"] > r["base_version"] and "made_version" not in r      # 結案時往回找改版要經過這一版


def test_what_was_left_out_is_listed_and_not_counted_as_done(client, monkeypatch):
    from backend.app import registry
    from backend.app.iteration import stubs as iteration_stubs
    from backend.app.testing import ai
    pid, rid = after_a_run(client)
    more = ai.ProposalsOut(models=["fake"], proposals=[x.model_copy(update={"changes": [*x.changes, x.changes[0].model_copy(update={"text": "加上每週統計"})]}) for x in iteration_stubs.proposals().proposals])
    monkeypatch.setattr(fake_ai, "proposals", lambda i: more)
    x = proposed(client, pid, rid)["proposals"][0]
    real, skip = registry.FAKES["pm_triage"], x["changes"][-1]["text"]

    def split(s):
        s = real(s)
        t = s["feedback_triage"]
        t["items"] = [{"kind": "fix", "targets": t["targets"], "quote": x["changes"][0]["text"], "maps_to": None, "summary": "修"},
                      {"kind": "new_feature", "targets": [], "quote": f"{len(x['changes'])}. {skip}", "maps_to": None, "summary": "新功能"}]
        return s
    monkeypatch.setitem(registry.FAKES, "pm_triage", split)
    choose(client, pid, x["id"])
    r = last(client, pid, "completed", "no_change")
    assert r["status"] == "completed" and [c["text"] for c in r["changes"]] == [c["text"] for c in x["changes"][:-1]]
    assert [n["text"] for n in r["not_done"]] == [skip] and "沒有處理" in r["not_done"][0]["reason"]


def test_what_the_developer_step_could_not_do_is_listed(client, monkeypatch):
    from backend.app import trial_notes
    monkeypatch.setattr(trial_notes, "_meta_gaps", lambda pid, poc: [] if poc["version"] == 2 else [{"kind": "capability", "description": "沒做到：自動抓取書價（對應：首頁）（POC 沒有聯網、爬取、即時資料；不寫死醫療內容）"}, {"kind": "custom", "description": "x"}])
    made = {2: "2026-01-01", 3: "2026-03-01"}                      # 第 2 版是別次改的
    asked = []
    monkeypatch.setattr(db, "get_artifact", lambda pid, kind, v: asked.append(v) or {"created_at": made[v], "version": v})
    d = {"base_version": 1, "changes": [{"text": "放大按鈕"}, {"text": "自動抓取書價"}]}
    skipped, out = changes._left_out("prj_x", {"created_at": "2026-02-01", "data": d}, {}, {"poc_version": 3})
    assert skipped == [1] and [x["text"] for x in out] == ["自動抓取書價"] and asked == [2, 3] and "連網" in out[0]["reason"]


def test_an_older_answer_is_not_used_to_judge_this_change():
    ctx = {"trial_notes": {"feedback": {"quote": "上一次說的", "steps": [{"agent": "dev", "changed": False, "what": ""}]}}}
    assert changes._told(ctx, {"said": "這一次說的"}) == {} and changes._told(ctx, {}) == {} and changes._told(ctx, {"said": "上一次說的 "})


# ---------------------------------------------------------------- 失敗之後
def broken_change(c, monkeypatch):
    """第一案改到一半，開發那一步出錯。"""
    from backend.app import registry
    pid, rid = after_a_run(c)
    d = proposed(c, pid, rid)["proposals"]
    real, state = registry.FAKES["dev"], {"broken": True, "triaged": 0}
    triage = registry.FAKES["pm_triage"]

    def dev(s):
        if state["broken"]:
            raise RuntimeError("壞了")
        return real(s)

    def count(s):
        state["triaged"] += 1
        return triage(s)
    monkeypatch.setitem(registry.FAKES, "dev", dev)
    monkeypatch.setitem(registry.FAKES, "pm_triage", count)
    choose(c, pid, d[0]["id"], note="小心一點")
    failed = last(c, pid, "failed")
    wait(lambda: c.get(f"/api/projects/{pid}").json(), lambda p: p["status"] == "failed")
    return pid, rid, d, failed, state


def test_choosing_the_same_proposal_after_a_failure_continues_it(client, monkeypatch):
    pid, _, d, failed, state = broken_change(client, monkeypatch)
    assert "select_proposal" in client.get(f"/api/projects/{pid}/flow").json()["actions"]
    state["broken"] = False
    r = choose(client, pid, d[0]["id"])
    assert r.status_code == 202 and (r.json()["id"], r.json()["status"]) == (failed["id"], "running")
    r = last(client, pid, "completed")
    assert r["id"] == failed["id"] and r["to_version"] > 1 and r["error"] is None and state["triaged"] == 1      # 前面做完的不重做
    assert len(client.get(f"/api/projects/{pid}/iteration/revisions").json()) == 1


def test_choosing_another_proposal_after_a_failure_starts_from_its_base(client, monkeypatch):
    pid, _, d, failed, state = broken_change(client, monkeypatch)
    state["broken"] = False
    r = choose(client, pid, d[1]["id"])
    assert r.status_code == 202 and r.json()["id"] != failed["id"]
    rows = wait(lambda: client.get(f"/api/projects/{pid}/iteration/revisions").json(), lambda x: len(x) == 2 and x[-1]["status"] not in ("running",))
    assert [x["status"] for x in rows] == ["failed", "completed"] and rows[1]["to_version"] > 1 and rows[1]["proposal_id"] == d[1]["id"]
    assert client.get(f"/api/projects/{pid}").json()["pending_checkpoint"]["kind"] == "trial"


def test_a_failure_elsewhere_does_not_open_the_proposals(client):
    pid, rid = after_a_run(client)
    x = proposed(client, pid, rid)["proposals"][0]["id"]
    r = store.create_revision(pid, 1, x, {"source": "proposal", "base_version": 1, "note": None, "changes": [], "unverified": [], "sent": True})
    changes.reopened(pid, "select_style")
    db.update_project(pid, status="failed", waiting_for=None)
    assert store.get_revision(r["id"])["status"] == "failed" and code(choose(client, pid, x)) == "trial_not_waiting"
    assert "select_proposal" not in client.get(f"/api/projects/{pid}/flow").json()["actions"]


def test_issues_that_were_not_sorted_out_are_not_called_none(client, monkeypatch):
    monkeypatch.setattr(fake_ai, "analyze", lambda i: 1 / 0)
    pid, rid = after_a_run(client)
    assert client.get(f"/api/projects/{pid}/testing/runs/{rid}").json()["analysis"]["status"] == "failed"
    assert code(client.post(f"/api/projects/{pid}/iteration/proposals", json={"run_id": rid})) == "issues_not_ready"


# ---------------------------------------------------------------- 有沒有改到，以產生的檔案為準
def built(tmp_path, monkeypatch, *specs):
    """用真的產碼寫出每一版的原始碼。"""
    from backend.agents.dev import codegen
    from backend.app import trial_notes
    for v, spec in enumerate(specs, 1):
        for name, text in codegen.generate_full(spec)[0].items():
            f = tmp_path / f"v{v}" / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text, encoding="utf-8")
    monkeypatch.setattr(db, "get_artifact", lambda pid, kind, v=None: {"version": v, "created_at": "2026"})
    monkeypatch.setattr(trial_notes, "_poc_dir", lambda pid, poc: tmp_path / f"v{poc['version']}" if poc.get("version") else None)


def outcome(monkeypatch, steps):
    context = {"poc_version": 2, "trial_notes": {"feedback": {"quote": "改設計", "steps": steps}}}
    monkeypatch.setattr(changes, "_trial", lambda p: {"context": context})
    return changes._where({"id": "prj_x", "status": "waiting"}, {"created_at": "2025", "data": {"base_version": 1, "said": "改設計", "changes": []}})


NOT_DEV = [{"agent": "pm", "what": "", "changed": None}, {"agent": "uiux", "what": "", "changed": False}, {"agent": "dev", "what": "沒有檔案被修改", "changed": False}]


@pytest.mark.parametrize("what,status", [("page", "completed"), ("colour", "completed"), ("nothing", "no_change")])
def test_a_design_only_change_counts_by_what_was_built(monkeypatch, tmp_path, what, status):
    import copy
    import json
    from pathlib import Path
    import backend.agents.uiux as uiux
    old = json.loads((Path(uiux.__file__).parent / "examples" / "demo_design_spec.json").read_text("utf-8"))
    old["chosen_style"] = old.get("chosen_style") or old["style_options"][0]
    new = copy.deepcopy(old)
    if what == "page":
        new["pages"][0]["name"] = "換了名字的首頁"
    if what == "colour":
        new["chosen_style"] = {**new["chosen_style"], "tokens": {**new["chosen_style"]["tokens"], **{k: "#123456" for k, v in new["chosen_style"]["tokens"].items() if str(v).startswith("#")}}}
    built(tmp_path, monkeypatch, old, new)
    got, more = outcome(monkeypatch, NOT_DEV)
    assert got == status and (more["error"] or {}).get("code") == ("not_applied" if status == "no_change" else None)


def test_an_item_is_matched_by_its_number_and_never_guessed():
    items = ["放大首頁的搜尋按鈕", "搜尋結果加上排序按鈕", "刪除頁尾"]
    assert changes._items("2. 搜尋結果加上排序按鈕", items) == [1]
    assert changes._items("2. 結果頁要能排序，加上搜尋結果排序按鈕", items) == [1]      # AI 改寫過
    assert changes._items("按鈕", items) == [] and changes._items("搜尋", items) == [] and changes._items("加上每週統計", items) == []
    assert changes._items("刪除頁尾（對應：首頁）", items) == [2] and changes._items("刪除頁尾。", items) == [2]
    assert changes._items("補充：登入頁加上驗證碼", ["登入頁加上說明"]) == []             # 像，但不是同一項


def test_words_that_match_no_item_are_listed_as_they_are():
    d = {"base_version": 1, "changes": [{"text": "登入頁加上說明"}, {"text": "刪除頁尾"}, {"text": "放大按鈕"}]}
    told = {"deferred": ["補充：登入頁加上驗證碼", "2. 刪除頁尾\n3. 放大按鈕"]}
    skipped, out = changes._left_out("prj_x", {"created_at": "", "data": d}, told, {"trial_notes": {}})
    assert skipped == [1, 2] and [x["text"] for x in out] == ["補充：登入頁加上驗證碼", "刪除頁尾", "放大按鈕"]


def test_each_version_keeps_the_design_it_was_built_from(client):
    from backend.app import versions
    from backend.app.testing import documents
    pid, rid = after_a_run(client)
    d = proposed(client, pid, rid)["proposals"]
    first = versions.materials(pid, 1)
    choose(client, pid, d[0]["id"])
    v2 = last(client, pid, "completed")["to_version"]
    second = versions.materials(pid, v2)
    assert first["design_spec"]["version"] < second["design_spec"]["version"]
    choose(client, pid, d[1]["id"], base_version=1)
    rows = wait(lambda: client.get(f"/api/projects/{pid}/iteration/revisions").json(), lambda x: len(x) == 2 and x[-1]["status"] == "completed")
    third = versions.materials(pid, rows[-1]["to_version"])
    assert versions.materials(pid, 1) == first and versions.materials(pid, v2) == second and third["design_spec"]["version"] > second["design_spec"]["version"]
    assert first["idea_brief"] and documents.product(db.get_project(pid), 1).acceptance_criteria
    assert versions.materials(pid, 99)["design_spec"] == db.current_artifact(pid, "design_spec")      # 沒有快照：用目前的
