import io
import json
import zipfile

import pytest
from fastapi.testclient import TestClient

from backend.app import bundle, db
from backend.app.main import app


@pytest.fixture(autouse=True)
def _env(monkeypatch, tmp_path):
    monkeypatch.setenv("IDEA2POC_AGENTS", "fake")
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "a.db"))
    monkeypatch.setenv("POC_VERSIONS_DIR", str(tmp_path / "versions"))
    monkeypatch.setenv("ACCEPTANCE_OUT_DIR", str(tmp_path / "acc"))
    monkeypatch.delenv("IDEA2POC_MODE", raising=False)
    monkeypatch.setenv("IDEA2POC_ALLOW_IMPORT", "1")       # 預設關閉，另由 test_premerge.py 測


def _delivered(c):
    pid = c.post("/api/projects?wait=true", json={"idea": "x", "options": {"fake_rejections": 0}}).json()["id"]
    s = c.get(f"/api/projects/{pid}").json()
    for t in ("a", "b"):
        s = c.post(f"/api/projects/{pid}/messages?wait=true", json={"content": t}).json()
    for body in ({"option_ids": ["approve"]}, {"option_ids": ["mvp-1"]}, {"option_ids": ["*"]}, {"option_ids": ["accept"]}):
        if body["option_ids"] == ["*"]:
            body = {"option_ids": [s["pending_checkpoint"]["options"][0]["id"]]}
        s = c.post(f"/api/projects/{pid}/checkpoints/{s['pending_checkpoint']['id']}/decision?wait=true", json=body).json()
    assert s["status"] == "delivered"
    return pid


def _seed_files(tmp_path, pid):
    (tmp_path / "versions" / pid / "v1" / "dist").mkdir(parents=True)
    (tmp_path / "versions" / pid / "v1" / "dist" / "index.html").write_text("<html>poc</html>")
    (tmp_path / "versions" / pid / "v1" / "node_modules" / "x").mkdir(parents=True)
    (tmp_path / "versions" / pid / "v1" / "node_modules" / "x" / "big.js").write_text("nope")
    (tmp_path / "acc" / pid / "v1" / "AC-1").mkdir(parents=True)
    (tmp_path / "acc" / pid / "v1" / "AC-1" / "s.png").write_bytes(b"\x89PNG-fake")


def test_roundtrip_export_import_clean_db(monkeypatch, tmp_path):
    with TestClient(app) as c:
        pid = _delivered(c)
        _seed_files(tmp_path, pid)
        db.add_usage(pid, "pm", "m", 5, 6, 0.01, error="sk-should-not-leak-in-error-text-xxxxxxxx")
        z = c.get(f"/api/projects/{pid}/export")
        assert z.status_code == 200
        names = zipfile.ZipFile(io.BytesIO(z.content)).namelist()
        assert "manifest.json" in names and "poc/v1/dist/index.html" in names and "evidence/v1/AC-1/s.png" in names
        assert not any("node_modules" in n for n in names)
        orig_arts = c.get(f"/api/projects/{pid}/artifacts").json()
        orig_cps = c.get(f"/api/projects/{pid}/checkpoints").json()
    # 乾淨 DB／目錄
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "b.db"))
    monkeypatch.setenv("POC_VERSIONS_DIR", str(tmp_path / "versions2"))
    monkeypatch.setenv("ACCEPTANCE_OUT_DIR", str(tmp_path / "acc2"))
    with TestClient(app) as c:
        assert c.get(f"/api/projects/{pid}").status_code == 404
        r = c.post("/api/projects/import", content=z.content, headers={"content-type": "application/zip"})
        assert r.status_code == 201 and r.json()["status"] == "imported" and r.json()["graph"] is True
        assert c.post("/api/projects/import", content=z.content, headers={"content-type": "application/zip"}).json()["status"] == "skipped"
        s = c.get(f"/api/projects/{pid}").json()
        assert s["status"] == "delivered" and all(x["status"] == "done" for x in s["stages"])
        assert c.get(f"/api/projects/{pid}/artifacts").json() == orig_arts
        assert [x["id"] for x in c.get(f"/api/projects/{pid}/checkpoints").json()] == [x["id"] for x in orig_cps]
        assert (tmp_path / "versions2" / pid / "v1" / "dist" / "index.html").read_text() == "<html>poc</html>"
        assert c.get(f"/api/projects/{pid}/evidence/v1/AC-1/s.png").content == b"\x89PNG-fake"
        assert "usage" and c.get(f"/api/projects/{pid}/usage").json()["calls"][0]["error"] == ""
        assert any(e["type"] == "delivered" for e in db.events_after(pid, 0))
        # LangGraph 快照也在 → 重新打開、撤回都可用
        assert c.post(f"/api/projects/{pid}/iteration/reopen").status_code == 202        # 結案後要先重新打開，才能撤回決定
        cp = [x for x in c.get(f"/api/projects/{pid}/checkpoints").json() if x["kind"] == "select_mvp"][0]
        r = c.post(f"/api/projects/{pid}/checkpoints/{cp['id']}/reopen?wait=true", json={"acknowledge_cost": True})
        assert r.status_code < 300 and r.json()["pending_checkpoint"]["kind"] == "select_mvp", r.text
        # new-id：改寫 id，不帶快照
        r = c.post("/api/projects/import?new_id=true", content=z.content, headers={"content-type": "application/zip"}).json()
        assert r["project_id"] != pid and r["graph"] is False
        assert c.get(f"/api/projects/{r['project_id']}/artifacts/idea_brief").json()["project_id"] == r["project_id"]


def _zip(members: dict, manifest=None, symlink=None, compress=False) -> bytes:
    import hashlib
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED if compress else zipfile.ZIP_STORED) as z:
        man = manifest or {"format": bundle.FORMAT, "format_version": 1, "schema_version": "0.1.0", "project_id": "prj_evil",
                           "title": "t", "files": {k: hashlib.sha256(v).hexdigest() for k, v in members.items()}}
        z.writestr("manifest.json", json.dumps(man))
        for k, v in members.items():
            z.writestr(k, v)
        if symlink:
            zi = zipfile.ZipInfo(symlink)
            zi.external_attr = (0o120777 << 16)
            z.writestr(zi, "/etc/passwd")
    return buf.getvalue()


@pytest.mark.parametrize("label", ["slip", "abs", "symlink", "hash", "extra", "toobig", "notzip", "badformat", "badid"])
def test_malicious_bundles_rejected(label, monkeypatch):
    import hashlib
    good = {"db/project.json": b"{}"}
    if label == "slip":
        data = _zip({"../../evil.txt": b"x"})
    elif label == "abs":
        data = _zip({"/etc/evil.txt": b"x"})
    elif label == "symlink":
        data = _zip(good, symlink="poc/link")
    elif label == "hash":
        man = {"format": bundle.FORMAT, "format_version": 1, "schema_version": "0.1.0", "project_id": "p1",
               "files": {"db/project.json": "0" * 64}}
        data = _zip(good, manifest=man)
    elif label == "extra":
        man = {"format": bundle.FORMAT, "format_version": 1, "schema_version": "0.1.0", "project_id": "p1", "files": {}}
        data = _zip(good, manifest=man)
    elif label == "toobig":
        monkeypatch.setattr(bundle, "MAX_UNPACKED_BYTES", 3000)
        data = _zip({"poc/a": b"x" * 200000}, compress=True)   # zip bomb：壓縮後很小、解壓後超量
    elif label == "notzip":
        data = b"hello"
    elif label == "badformat":
        data = _zip(good, manifest={"format": "other", "format_version": 1, "files": {}})
    else:
        man = {"format": bundle.FORMAT, "format_version": 1, "schema_version": "0.1.0", "project_id": "../x",
               "files": {k: hashlib.sha256(v).hexdigest() for k, v in good.items()}}
        data = _zip(good, manifest=man)
    with TestClient(app) as c:
        r = c.post("/api/projects/import", content=data, headers={"content-type": "application/zip"})
        assert r.status_code == 422, (label, r.text)
        assert db.list_projects() == []


def test_export_refuses_when_secret_found(tmp_path):
    with TestClient(app) as c:
        pid = _delivered(c)
        (tmp_path / "versions" / pid / "v1").mkdir(parents=True)
        (tmp_path / "versions" / pid / "v1" / "config.js").write_text('const k = "sk-ant-abcdefghijklmnopqrstuvwxyz123456"')
        r = c.get(f"/api/projects/{pid}/export")
        assert r.status_code == 409 and "金鑰" in r.json()["detail"]


def test_replay_mode_blocks_writes_and_preview(monkeypatch):
    with TestClient(app) as c:
        pid = _delivered(c)
        cp = [x for x in c.get(f"/api/projects/{pid}/checkpoints").json() if x["kind"] == "select_mvp"][0]
        monkeypatch.setenv("IDEA2POC_MODE", "replay")
        assert c.get("/api/health").json()["mode"] == "replay"
        for r in (c.post("/api/projects", json={"idea": "x"}),
                  c.post(f"/api/projects/{pid}/messages", json={"content": "x"}),
                  c.post(f"/api/projects/{pid}/checkpoints/{cp['id']}/decision", json={"option_ids": ["a"]}),
                  c.post(f"/api/projects/{pid}/checkpoints/{cp['id']}/reopen", json={"acknowledge_cost": True}),
                  c.post(f"/api/projects/{pid}/retry")):
            assert r.status_code == 403 and r.json()["detail"]["code"] == "replay_mode" and "回放模式" in r.json()["detail"]["message"]
        pv = c.get(f"/api/projects/{pid}/checkpoints/{cp['id']}/reopen-preview").json()
        assert "回放模式" in pv["blocked_reason"]
        assert c.get(f"/api/projects/{pid}").status_code == 200            # 讀取照常


ZIP = {"content-type": "application/zip"}


def _everything(tmp_path):
    """兩個資料庫的每一列，加上專案資料夾裡的每個檔案。"""
    import sqlite3
    rows = {}
    for f, tables in ((db.db_path(), ("projects", *bundle.TABLES)), (bundle.langgraph_db(), bundle.LG_COLUMNS)):
        c = sqlite3.connect(f)
        rows.update({(f, t): sorted(map(repr, c.execute(f"SELECT * FROM {t}"))) for t in tables})
        c.close()
    disk = {str(x.relative_to(tmp_path)): x.read_bytes() for d in ("versions", "acc", "uploads", "att") for x in (tmp_path / d).rglob("*") if x.is_file()}
    return rows, disk


def _repack(z: bytes, edit) -> bytes:
    """改包內的檔案後重算雜湊，做出「格式合法、內容有問題」的包。"""
    import hashlib
    src = zipfile.ZipFile(io.BytesIO(z))
    m = {n: src.read(n) for n in src.namelist()}
    man = json.loads(m.pop("manifest.json"))
    edit(m)
    man["files"] = {n: hashlib.sha256(b).hexdigest() for n, b in m.items()}
    return _zip(m, manifest=man)


@pytest.fixture
def old(monkeypatch, tmp_path):
    monkeypatch.setenv("UPLOADS_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("ATTACHMENTS_DIR", str(tmp_path / "att"))
    with TestClient(app, raise_server_exceptions=False) as c:
        pid = _delivered(c)
        _seed_files(tmp_path, pid)
        z = c.get(f"/api/projects/{pid}/export").content
        # 匯出之後舊專案又有變動：成功覆蓋會消失，失敗必須還在
        db.add_message(pid, "user", "匯出後才加的")
        (tmp_path / "versions" / pid / "v1" / "dist" / "later.txt").write_text("later")
        (tmp_path / "uploads" / pid).mkdir(parents=True)
        (tmp_path / "uploads" / pid / "u.txt").write_text("u")
        yield c, pid, z


def _bad_rows(m):
    m["db/events.jsonl"] += b'\n{"type": "x"}'


def _foreign_graph(m):
    lines = m["graph/checkpoints.jsonl"].decode().splitlines()
    m["graph/checkpoints.jsonl"] = json.dumps({**json.loads(lines[0]), "thread_id": "prj_other"}).encode()


@pytest.mark.parametrize("edit", [_bad_rows, _foreign_graph])
def test_a_bad_bundle_leaves_the_old_project_untouched(old, tmp_path, edit):
    c, pid, z = old
    before = _everything(tmp_path)
    r = c.post("/api/projects/import?force=true", content=_repack(z, edit), headers=ZIP)
    assert r.status_code == 422, r.text
    assert _everything(tmp_path) == before and not list(tmp_path.rglob(".import-*"))


@pytest.mark.parametrize("n", range(1, 6))
def test_failing_while_folders_are_swapped_puts_everything_back(old, tmp_path, monkeypatch, n):
    c, pid, z = old
    before, real, calls = _everything(tmp_path), bundle._Swap._move, []

    def move(self, src, dst):
        calls.append(src)
        if len(calls) == n:
            raise PermissionError("檔案被別的程式開著")
        real(self, src, dst)
    monkeypatch.setattr(bundle._Swap, "_move", move)
    assert c.post("/api/projects/import?force=true", content=z, headers=ZIP).status_code == 500
    assert len(calls) == n                                                # 每一步真的都有失敗到：舊、新版本，舊、新截圖，舊上傳
    assert _everything(tmp_path) == before and not list(tmp_path.rglob(".import-*"))


def test_failing_at_the_final_commit_puts_everything_back(old, tmp_path, monkeypatch):
    from contextlib import contextmanager
    c, pid, z = old
    before, real = _everything(tmp_path), db.conn

    @contextmanager
    def broken():
        with real() as conn:
            yield conn
            if conn.in_transaction and conn.execute("PRAGMA database_list").fetchall()[-1][1] == "lg":
                raise OSError("磁碟滿了")
    monkeypatch.setattr(db, "conn", broken)
    assert c.post("/api/projects/import?force=true", content=z, headers=ZIP).status_code == 500
    monkeypatch.setattr(db, "conn", real)
    assert _everything(tmp_path) == before and not list(tmp_path.rglob(".import-*"))


def test_force_replaces_the_whole_project(old, tmp_path):
    c, pid, z = old
    assert c.post("/api/projects/import", content=z, headers=ZIP).json()["status"] == "skipped"
    assert any(m["content"] == "匯出後才加的" for m in db.list_messages(pid))
    r = c.post("/api/projects/import?force=true", content=z, headers=ZIP)
    assert r.status_code == 201 and r.json()["graph"] is True, r.text
    assert not any(m["content"] == "匯出後才加的" for m in db.list_messages(pid))
    d = tmp_path / "versions" / pid / "v1" / "dist"
    assert (d / "index.html").exists() and not (d / "later.txt").exists() and not (tmp_path / "uploads" / pid).exists()
    assert not list(tmp_path.rglob(".import-*"))
    assert c.post(f"/api/projects/{pid}/iteration/reopen").status_code == 202        # 流程快照也換好了


def test_importing_a_copy_does_not_take_the_original_decisions(old, tmp_path):
    c, pid, z = old
    before = c.get(f"/api/projects/{pid}/checkpoints").json()
    new = c.post("/api/projects/import?new_id=true", content=z, headers=ZIP).json()["project_id"]
    copy = c.get(f"/api/projects/{new}/checkpoints").json()
    assert before and c.get(f"/api/projects/{pid}/checkpoints").json() == before
    assert len(copy) == len(before) and not {x["id"] for x in copy} & {x["id"] for x in before}
