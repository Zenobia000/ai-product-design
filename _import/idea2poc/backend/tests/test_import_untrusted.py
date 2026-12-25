"""匯入的專案包是別人給的資料：不能執行裡面指定的函式，也不能照用裡面的網址、路徑、花費與狀態。"""
import base64
import json
import os
import threading

import ormsgpack
import pytest
from langgraph.checkpoint.serde import jsonplus

from backend.app import bundle, db, snapshots, untrusted, validation
from backend.app.main import app
from backend.tests.test_bundle import ZIP, _delivered, _env, _repack, old  # noqa: F401

RAN = []


def marker(arg):
    """無害的標記：被執行就留下紀錄。"""
    RAN.append(arg)
    return arg


def poisoned(raw: bytes) -> bytes:
    """正常快照裡夾帶一個「還原時請呼叫 marker」的物件。"""
    cp = ormsgpack.unpackb(raw, ext_hook=lambda c, d: ormsgpack.Ext(c, d), option=ormsgpack.OPT_NON_STR_KEYS)
    call = ormsgpack.packb((__name__, "marker", "ran"))
    cp["channel_values"]["s"]["evil"] = ormsgpack.Ext(jsonplus.EXT_CONSTRUCTOR_SINGLE_ARG, call)
    return ormsgpack.packb(cp, option=ormsgpack.OPT_NON_STR_KEYS)


def edit_rows(name, change):
    def edit(m):
        rows = [json.loads(x) for x in m[name].decode().splitlines()]
        for r in rows:
            change(r)
        m[name] = "\n".join(json.dumps(r, ensure_ascii=False) for r in rows).encode()
    return edit


def poison_row(r):
    raw = base64.b64decode(r["checkpoint"])
    if "s" in jsonplus.JsonPlusSerializer(allowed_msgpack_modules=None).loads_typed(("msgpack", raw))["channel_values"]:
        r["checkpoint"] = base64.b64encode(poisoned(raw)).decode()


@pytest.fixture(autouse=True)
def clear():
    RAN.clear()


def send(c, z, q="force=true"):
    return c.post(f"/api/projects/import?{q}", content=z, headers=ZIP)


# ---------------------------------------------------------------- M1
def use_it(c, pid):
    """每一種會讀快照的動作：重新打開、撤回、作答、重試。"""
    assert c.post(f"/api/projects/{pid}/iteration/reopen").status_code == 202
    cp = next(x for x in c.get(f"/api/projects/{pid}/checkpoints").json() if x["kind"] == "select_mvp")
    s = c.post(f"/api/projects/{pid}/checkpoints/{cp['id']}/reopen?wait=true", json={"acknowledge_cost": True}).json()
    assert s["pending_checkpoint"]["kind"] == "select_mvp", s["error"]
    s = c.post(f"/api/projects/{pid}/checkpoints/{s['pending_checkpoint']['id']}/decision?wait=true", json={"option_ids": ["mvp-1"]}).json()
    assert s["pending_checkpoint"]["kind"] == "select_style", s["error"]
    db.update_project(pid, status="failed", waiting_for=None)
    s = c.post(f"/api/projects/{pid}/retry?wait=true").json()
    assert s["status"] == "waiting" and s["pending_checkpoint"]["kind"] == "select_style", s["error"]


def test_a_function_named_in_an_imported_snapshot_never_runs(old):  # noqa: F811
    c, pid, z = old
    bad = _repack(z, edit_rows("graph/checkpoints.jsonl", poison_row))
    seen = []
    edit_rows("graph/checkpoints.jsonl", lambda r: seen.append(base64.b64decode(r["checkpoint"])))(dict(_members(bad)))
    for raw in seen:                                        # 對照組：套件的預設設定真的會執行
        jsonplus.JsonPlusSerializer(allowed_msgpack_modules=True).loads_typed(("msgpack", raw))
    assert RAN, "這個包沒有真的夾帶函式，測試就沒有意義"
    RAN.clear()
    assert send(c, bad).status_code == 201
    use_it(c, pid)
    assert RAN == []


def test_a_snapshot_already_poisoned_in_the_database_is_harmless(old):  # noqa: F811
    """修正之前匯入的包：資料庫裡已經有夾帶的內容，讀的時候也不能執行。"""
    import sqlite3
    c, pid, _ = old
    lc = sqlite3.connect(bundle.langgraph_db())
    n = 0
    for cid, raw in lc.execute("SELECT checkpoint_id, checkpoint FROM checkpoints WHERE thread_id=?", (pid,)).fetchall():
        if "s" in snapshots.SERDE.loads_typed(("msgpack", raw))["channel_values"]:
            lc.execute("UPDATE checkpoints SET checkpoint=? WHERE thread_id=? AND checkpoint_id=?", (poisoned(raw), pid, cid))
            n += 1
    lc.commit()
    lc.close()
    assert n
    use_it(c, pid)
    assert RAN == []


def test_every_snapshot_reader_uses_the_safe_settings():
    from pathlib import Path
    root = Path(bundle.__file__).parent
    assert [p.name for p in root.rglob("*.py") if "SqliteSaver(" in p.read_text("utf-8")] == ["snapshots.py"]


@pytest.mark.parametrize("kind", ["json", "pickle"])
def test_other_snapshot_formats_are_refused(old, kind):  # noqa: F811
    c, pid, z = old
    assert send(c, _repack(z, edit_rows("graph/checkpoints.jsonl", lambda r: r.update(type=kind)))).status_code == 422


def test_the_shipped_demo_still_imports_and_reopens(old):  # noqa: F811
    from pathlib import Path
    c, _, _ = old
    r = send(c, (Path(bundle.__file__).parents[1] / "demo_bundles" / "textbook.i2p.zip").read_bytes(), "force=false")
    assert r.status_code == 201 and r.json()["graph"] is True, r.text
    pid = r.json()["project_id"]
    s = c.post(f"/api/projects/{pid}/iteration/reopen")
    assert s.status_code == 202 and c.get(f"/api/projects/{pid}").json()["pending_checkpoint"]["kind"] == "trial", s.text


# ---------------------------------------------------------------- F1、F8
def test_a_working_project_cannot_be_replaced(old):  # noqa: F811
    c, pid, z = old
    db.update_project(pid, status="running")
    assert send(c, z).status_code == 409                    # 狀態是執行中
    db.update_project(pid, status="delivered")
    with app.state.orch._lock(pid):
        assert send(c, z).status_code == 409                # 工作還沒放手，狀態已經先寫好
    validation._RUNNING.add(pid)
    try:
        assert send(c, z).status_code == 409                # 真人資料還在擷取
    finally:
        validation.end_extract(pid)
    assert any(m["content"] == "匯出後才加的" for m in db.list_messages(pid))
    assert send(c, z).status_code == 201


def test_work_started_during_an_import_waits_for_it(old, monkeypatch):  # noqa: F811
    c, pid, z = old
    held, real = [], bundle._Swap.go

    def go(self):
        held.append(app.state.orch._lock(pid).locked())
        real(self)
    monkeypatch.setattr(bundle._Swap, "go", go)
    assert send(c, z).status_code == 201 and held == [True] and not app.state.orch._lock(pid).locked()


def test_replay_mode_refuses_imports(old, monkeypatch):  # noqa: F811
    c, pid, z = old
    monkeypatch.setenv("IDEA2POC_MODE", "replay")
    r = send(c, z)
    assert r.status_code == 403 and r.json()["detail"]["code"] == "replay_mode"


@pytest.mark.parametrize("want,got", [(99999, 5.0), (2, 2), (-1, 5.0), ("9", 5.0), (float("nan"), 5.0), (True, 5.0)])
def test_a_bundle_cannot_raise_its_own_budget(old, want, got):  # noqa: F811
    from backend.app import budget
    c, pid, z = old

    def edit(m):
        p = json.loads(m["db/project.json"])
        p["options"], p["status"] = {**(p["options"] or {}), "budget_usd": want}, "running"
        m["db/project.json"] = json.dumps(p).encode()
        m["db/llm_usage.jsonl"] = json.dumps({"task_id": None, "agent": "pm", "model": "m", "tier": "", "prompt_tokens": 1, "completion_tokens": 1,
                                              "cost_usd": -500, "latency_ms": 1, "ok": 1, "created_at": "2026-12-25"}).encode()
    assert send(c, _repack(z, edit)).status_code == 201
    assert budget.status(pid)["limit_usd"] == got and budget.spent(pid) == 0
    assert db.get_project(pid)["status"] == "failed"         # 「執行中」照收會永遠停在那裡


# ---------------------------------------------------------------- F2
def _address(pid, version):
    """每一版只能是自己的主機名稱；整個網址都由專案編號與版本決定，不含匯入檔裡的任何字。"""
    return f"http://{pid}-v{version}.localhost:{os.environ.get('POC_PREVIEW_PORT') or 4173}/preview/{pid}/v{version}/"


def test_addresses_and_paths_are_rebuilt(old, tmp_path):  # noqa: F811
    c, pid, z = old
    evil = {"preview_url": "javascript:alert(1)//preview/x/v1/", "source_path": "/etc"}

    def artifact(r):
        if r["type"] == "poc_build":
            r["data"] = json.dumps({**json.loads(r["data"]), **evil})

    def cp(r):
        ctx = json.loads(r["context"] or "{}")
        if "preview_url" in ctx:
            r["context"] = json.dumps({**ctx, "preview_url": "https://evil.test/", "url": " java\tscript:alert(1)"})

    def graph(r):
        k, v = "msgpack", base64.b64decode(r["checkpoint"])
        data = snapshots.SERDE.loads_typed((k, v))
        if (data["channel_values"].get("s") or {}).get("poc_build"):
            data["channel_values"]["s"]["poc_build"].update(evil)
            r["checkpoint"] = base64.b64encode(snapshots.SERDE.dumps_typed(data)[1]).decode()

    def edit(m):
        edit_rows("db/artifacts.jsonl", artifact)(m)
        edit_rows("db/checkpoints.jsonl", cp)(m)
        edit_rows("graph/checkpoints.jsonl", graph)(m)
    assert send(c, _repack(z, edit)).status_code == 201
    good = _address(pid, 1)
    assert [v["preview_url"] for v in c.get(f"/api/projects/{pid}/versions").json()] == [good]
    poc = db.get_artifact(pid, "poc_build")
    assert poc["preview_url"] == good and poc["source_path"] == str(tmp_path / "versions" / pid / "v1")
    assert c.post(f"/api/projects/{pid}/iteration/reopen").status_code == 202         # 這一步的內容來自流程快照
    full = json.dumps(c.get(f"/api/projects/{pid}/full").json())
    assert "script:" not in full and "evil.test" not in full and '"/etc"' not in full
    assert c.get(f"/api/projects/{pid}").json()["pending_checkpoint"]["context"]["preview_url"] == good


def test_versions_rebuild_addresses_already_in_the_database(old):  # noqa: F811
    c, pid, _ = old
    db.save_artifact(pid, "poc_build", {**db.get_artifact(pid, "poc_build"), "preview_url": "javascript:alert(1)"}, "dev")
    rows = c.get(f"/api/projects/{pid}/versions").json()
    assert rows and [v["preview_url"] for v in rows] == [_address(pid, v["version"]) for v in rows]


@pytest.mark.parametrize("url,ok", [("https://a.tw/x:1", True), ("http://a.tw", True), ("/api/projects/p/evidence/a.png", True), ("", True),
                                    ("javascript:1", False), ("JaVa\nScript:1", False), ("\x01data:text/html,x", False), ("vbscript:x", False), ("file:///etc", False)])
def test_only_web_and_site_addresses_pass(url, ok):
    assert untrusted.safe_url(url) == (url if ok else "")


# ---------------------------------------------------------------- F6
@pytest.mark.parametrize("cid", ["a", "cp_", "cp_a-b", "cp_" + "a" * 41, "", None, 5])
def test_odd_decision_ids_are_refused(old, cid):  # noqa: F811
    c, pid, z = old
    for q in ("new_id=true", "force=true"):
        assert send(c, _repack(z, edit_rows("db/checkpoints.jsonl", lambda r: r.update(id=cid))), q).status_code == 422


# ---------------------------------------------------------------- F4
def test_a_failed_extraction_is_said_in_plain_words(old, monkeypatch):  # noqa: F811
    from backend.agents.common.llm import OutputCut
    c, pid, _ = old
    db.update_project(pid, status="waiting")
    body = {"name": "a.txt", "text": "我：你好\n受訪者：很麻煩", "consent_scope": "內部研究", "respondent_label": "A"}
    assert c.post(f"/api/projects/{pid}/real-evidence/files", json=body).status_code == 200

    def cut(*a):
        raise OutputCut("AI 的回覆太長")
    monkeypatch.setattr("backend.app.registry.get_extractor", lambda: (cut, False))
    assert c.post(f"/api/projects/{pid}/real-evidence/extract").status_code == 202
    for _ in range(200):
        if not validation.extracting(pid):
            break
        threading.Event().wait(0.05)
    r = validation.load(pid)
    assert r["extract_status"] == "error" and "內容太長" in r["extract_error"] and "OutputCut" not in r["extract_error"]


def test_evidence_extracted_after_closing_is_not_saved(old, monkeypatch):  # noqa: F811
    c, pid, _ = old
    db.update_project(pid, status="waiting")
    body = {"name": "a.txt", "text": "我：你好\n受訪者：很麻煩", "consent_scope": "內部研究", "respondent_label": "A"}
    assert c.post(f"/api/projects/{pid}/real-evidence/files", json=body).status_code == 200
    started, go = threading.Event(), threading.Event()

    def slow(*a):
        started.set()
        go.wait(20)
        return {"testimonies": [{"id": "T1", "quote": "很麻煩"}], "findings": [], "dropped": []}
    monkeypatch.setattr("backend.app.registry.get_extractor", lambda: (slow, False))
    assert c.post(f"/api/projects/{pid}/real-evidence/extract").status_code == 202 and started.wait(20)
    before = db.get_artifact(pid, "evidence_report")
    db.update_project(pid, status="delivered")              # 擷取途中結案
    go.set()
    for _ in range(200):
        if not validation.extracting(pid):
            break
        threading.Event().wait(0.05)
    assert not validation.extracting(pid) and db.get_artifact(pid, "evidence_report") == before
    r = c.get(f"/api/projects/{pid}/real-evidence").json()
    assert r["extract_status"] == "error" and "再擷取" in r["extract_error"] and not r["testimonies"]
    assert db.list_tasks(pid)[-1]["status"] == "failed"
    db.update_project(pid, status="waiting")                # 重新打開後可以再擷取
    assert c.post(f"/api/projects/{pid}/real-evidence/extract").status_code == 202
    for _ in range(200):
        if not validation.extracting(pid):
            break
        threading.Event().wait(0.05)
    assert len(c.get(f"/api/projects/{pid}/real-evidence").json()["testimonies"]) == 1


# ---------------------------------------------------------------- F3
def test_a_reopen_that_breaks_halfway_can_be_tried_again(old, monkeypatch):  # noqa: F811
    c, pid, _ = old
    url, orch = f"/api/projects/{pid}/iteration/reopen", app.state.orch
    n = len(c.get(f"/api/projects/{pid}/flow").json()["history"])
    for target, name in ((orch.graph, "invoke"), (orch, "_settle"), (orch, "reopen")):
        with monkeypatch.context() as m:
            m.setattr(target, name, lambda *a, **k: (_ for _ in ()).throw(RuntimeError("斷了")))
            if name == "reopen":
                with pytest.raises(RuntimeError):
                    from backend.app import lifecycle
                    lifecycle.reopen(pid, orch)
            else:
                r = c.post(url)
                assert r.status_code == 409 and r.json()["detail"]["code"] == "reopen_failed"
        assert db.get_project(pid)["status"] == "delivered" and len(c.get(f"/api/projects/{pid}/flow").json()["history"]) == n
    assert c.post(url).status_code == 202
    assert c.get(f"/api/projects/{pid}").json()["pending_checkpoint"]["kind"] == "trial"


def test_a_finished_flow_never_stays_running(old):  # noqa: F811
    """重新打開途中後端被關掉：重啟後標成失敗，按重試要回到已結案，再重新打開也要能用。"""
    c, pid, _ = old
    db.update_project(pid, status="failed", error="後端重啟")
    s = c.post(f"/api/projects/{pid}/retry?wait=true").json()
    assert s["status"] == "delivered", s
    assert c.post(f"/api/projects/{pid}/iteration/reopen").status_code == 202


def _members(z):
    import io
    import zipfile
    f = zipfile.ZipFile(io.BytesIO(z))
    return {n: f.read(n) for n in f.namelist()}
