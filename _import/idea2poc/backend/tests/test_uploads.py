"""上傳檔案的檢查與保存（R2）：惡意樣本整包拒收，而且不留下專案、檔案或任何資料夾外的東西。"""
import base64
import errno
import io
import stat
import struct
import threading
import time
import tracemalloc
import warnings
import zipfile

import pytest
from fastapi.testclient import TestClient

from backend.app import bundle, db, uploads
from backend.app.main import app
from backend.app.testing import store as testing_store

HOME = ("index.html", b"<h1>hi</h1>")


def info(name, mode=None, method=zipfile.ZIP_DEFLATED):
    i = zipfile.ZipInfo("x")
    i.filename = name                      # 繞過 ZipInfo 對檔名的整理，保留惡意內容
    i.compress_type = method
    if mode is not None:
        i.create_system, i.external_attr = 3, mode << 16
    return i


def make(*items):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z, warnings.catch_warnings():
        warnings.simplefilter("ignore")    # 故意放重複的檔名
        for name, body in items:
            z.writestr(name if isinstance(name, zipfile.ZipInfo) else info(name), body)
    return buf.getvalue()


def patch_all(data, sig, offset, fmt, value):
    """改掉每一個檔頭裡的欄位。"""
    out, at = bytearray(data), 0
    while (at := out.find(sig, at)) >= 0:
        struct.pack_into(fmt, out, at + offset, value)
        at += 4
    return bytes(out)


def code(data, name="a.zip"):
    with pytest.raises(uploads.UploadError) as e:
        uploads.read(name, data)
    return e.value.code


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("IDEA2POC_AGENTS", "fake")
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "db" / "t.db"))
    monkeypatch.setenv("UPLOADS_DIR", str(tmp_path / "up"))
    monkeypatch.setenv("POC_VERSIONS_DIR", str(tmp_path / "v"))
    monkeypatch.setenv("ACCEPTANCE_OUT_DIR", str(tmp_path / "e"))
    with TestClient(app) as c:
        yield c


def body(data, name="a.zip", **over):
    return {"name": "站", "description": "說明", "external_ok": True, "file": {"name": name, "data": base64.b64encode(data).decode()}, **over}


# ---------------------------------------------------------------- 路徑與檔案種類
@pytest.mark.parametrize("name", [
    "../evil.html", "a/../../evil.html", "/etc/passwd", "//host/x", "..\\evil.html", "a\\b.html", "C:/evil.html", "C:evil.html", "a//b.html", "./a.html",
    "a/./b.html", "a\x00.html", "a\n.html", "con.html", "a/NUL", "com1.txt", "a./b.html", "a /b.html", "file.html::$DATA", "a?.html", "x" * 300, "/".join(["d"] * 600)])
def test_unsafe_paths_are_rejected(name):
    assert code(make(HOME, (name, b"x"))) == "upload_unsafe_path"


def test_unsafe_path_inside_skipped_folder_is_still_rejected():
    assert code(make(HOME, ("node_modules/../../evil", b"x"))) == "upload_unsafe_path"


@pytest.mark.parametrize("kind", [stat.S_IFLNK, stat.S_IFCHR, stat.S_IFBLK, stat.S_IFIFO, stat.S_IFSOCK])
def test_links_and_devices_are_rejected(kind):
    assert code(make(HOME, (info("link", kind | 0o777), b"/etc/passwd"))) == "upload_unsafe_path"


@pytest.mark.parametrize("names", [("a.css", "a.css"), ("a.css", "A.CSS"), ("a", "a/b.css"), ("a/b.css", "A")])
def test_colliding_names_are_rejected(names):
    assert code(make(HOME, *((n, b"x") for n in names))) == "upload_unsafe_path"


def test_deep_paths_cannot_use_up_memory():
    """稽核發現：6,000 項、每項約 500 層，曾經用掉 1.9 GB。放在會略過的資料夾裡也一樣要擋。"""
    ok = "/".join(["d"] * (uploads.MAX_DEPTH - 1) + ["a.css"])
    assert ok in uploads.read("a.zip", make(HOME, (ok, b"x"))).files
    assert code(make(HOME, ("d/" + ok, b"x"))) == "upload_unsafe_path"
    assert code(make(HOME, ("x" * 120 + "/" + "y" * 120, b"x"))) == "upload_unsafe_path"
    deep = make(HOME, *((f"node_modules/{i}/" + "/".join(["d"] * 500), b"") for i in range(6000)))
    wide = make(HOME, *((f"{i}/" + "/".join(["dd"] * 30), b"") for i in range(uploads.MAX_FILES - 1)))      # 稽核發現：約 6 萬個資料夾，存檔 77 秒
    kept = make(HOME, *((f"{i % 160}/" + "/".join(["dd"] * 30) + f"/{i}.css", b"") for i in range(uploads.MAX_FILES - 1)))      # 接近上限、合格
    empty = make(HOME, *((f"e{i}/", b"") for i in range(uploads.MAX_FOLDERS + 1)))
    for data, want in ((deep, "upload_unsafe_path"), (wide, "upload_too_many_files"), (empty, "upload_too_many_files"), (kept, None)):
        tracemalloc.start()
        try:
            assert (code(data) if want else uploads.read("a.zip", data).entry) == (want or "index.html")
            assert tracemalloc.get_traced_memory()[1] < 60_000_000
        finally:
            tracemalloc.stop()


# ---------------------------------------------------------------- 大小
def test_size_limits(monkeypatch):
    monkeypatch.setattr(uploads, "MAX_FILE_BYTES", 1000)
    monkeypatch.setattr(uploads, "MAX_UNPACKED_BYTES", 2500)
    monkeypatch.setattr(uploads, "MAX_FILES", 4)
    assert len(uploads.read("a.zip", make(HOME, ("a", b"0" * 1000))).files) == 2
    assert code(make(HOME, ("a", b"0" * 1001))) == "upload_too_many_files"
    assert code(make(HOME, *((f"f{i}", b"0" * 900) for i in range(3)))) == "upload_too_many_files"
    assert code(make(HOME, *((f"f{i}", b"") for i in range(4)))) == "upload_too_many_files"


def test_bomb_that_lies_about_its_size(monkeypatch):
    """檔頭宣稱 10 bytes、實際 50 MB：不能照宣稱的放行，也不能整個解進記憶體。"""
    monkeypatch.setattr(uploads, "MAX_FILE_BYTES", 1_000_000)
    data = make(("index.html", b"0" * 50_000_000))
    assert len(data) < 100_000
    assert code(data) == "upload_too_many_files"
    lied = patch_all(patch_all(data, b"PK\x01\x02", 24, "<I", 10), b"PK\x03\x04", 22, "<I", 10)
    assert code(lied) in ("upload_bad_format", "upload_too_many_files")


def test_too_many_entries_even_if_skipped(monkeypatch):
    monkeypatch.setattr(uploads, "MAX_ENTRIES", 5)
    assert code(make(HOME, *((f"node_modules/{i}", b"") for i in range(5)))) == "upload_too_many_files"


# ---------------------------------------------------------------- 格式
def test_broken_encrypted_and_odd_archives():
    good = make(HOME)
    assert code(b"PK\x03\x04 not a zip") == "upload_bad_format"
    assert code(good[:-10]) == "upload_bad_format"
    assert code(good.replace(good[45:50], b"\xff" * 5, 1)) == "upload_bad_format"              # 內容損壞
    assert code(patch_all(patch_all(good, b"PK\x01\x02", 8, "<H", 1), b"PK\x03\x04", 6, "<H", 1)) == "upload_bad_format"   # 加密
    assert code(make((info("index.html", method=zipfile.ZIP_LZMA), b"x"))) == "upload_bad_format"
    assert code(good, "a.html") == "upload_bad_format"                                        # zip 改副檔名
    assert code(b"x", "a.exe") == "upload_bad_format"


# ---------------------------------------------------------------- 首頁
@pytest.mark.parametrize("names,entry,first", [
    (["site/index.html", "site/a.css"], "index.html", "a.css"), (["site/dist/index.html"], "index.html", None),
    (["index.html", "sub/index.html"], "index.html", None), (["home.html", "a.css"], "home.html", None), (["a/INDEX.HTM", "b.css"], "a/INDEX.HTM", None),
    (["site/index.html", "__MACOSX/site/._index.html", "site/.DS_Store", "site/node_modules/x/index.html"], "index.html", None)])
def test_entry_page_and_wrapping_folder(names, entry, first):
    s = uploads.read("a.zip", make(*((n, b"x") for n in names)))
    assert s.entry == entry and (first is None or first in s.files)
    assert not any("node_modules" in n or "MACOSX" in n for n in s.files)


def test_missing_or_ambiguous_entry():
    assert code(make(("a.css", b"x"))) == code(make()) == "upload_no_entry_html"
    with pytest.raises(uploads.UploadError) as e:
        uploads.read("a.zip", make(("a.html", b""), ("b.html", b"")))
    assert e.value.extra["candidates"] == ["a.html", "b.html"]


def test_chinese_names_from_old_windows_zip():
    raw = "許功蓋.html".encode("cp950")            # 「許功蓋」的第二個位元組就是反斜線
    data = make(HOME, ("Z" * len(raw), b"x")).replace(b"Z" * len(raw), raw)
    assert "許功蓋.html" in uploads.read("a.zip", data).files
    evil = "..\\許.html".encode("cp950")
    assert code(make(HOME, ("Z" * len(evil), b"x")).replace(b"Z" * len(evil), evil)) == "upload_unsafe_path"


# ---------------------------------------------------------------- 端點與保存
def test_upload_saves_versions(client, tmp_path):
    r = client.post("/api/projects/upload", json=body(make(("site/index.html", b"<h1>v1</h1>"), ("site/assets/a.css", b"b{}"))))
    assert r.status_code == 201, r.text
    pid = r.json()["id"]
    assert (uploads.version_dir(pid, 1) / "assets" / "a.css").read_bytes() == b"b{}"
    r = client.post(f"/api/projects/{pid}/uploads", json={k: v for k, v in body(b"<h1>v2</h1>", "b.html").items() if k in ("external_ok", "file")})
    assert r.json() == {"version": 2, "editable": None, "reason_code": None}
    assert (uploads.version_dir(pid, 1) / "index.html").read_bytes() == b"<h1>v1</h1>"          # 舊版沒被改
    assert [v["version"] for v in client.get(f"/api/projects/{pid}/versions").json()] == [1, 2]
    assert client.get(f"/api/projects/{pid}/flow").json()["current_version"] == 2
    assert sorted(p.name for p in (tmp_path / "up" / pid).iterdir()) == ["v1", "v2"]            # 沒有殘留暫存
    assert not any(p.stat().st_mode & 0o111 for p in uploads.version_dir(pid, 1).rglob("*") if p.is_file())
    bundle.delete_project(pid)
    assert not (tmp_path / "up" / pid).exists()


@pytest.mark.parametrize("bad,status,want", [
    (lambda: make(HOME, ("../../evil.html", b"x")), 422, "upload_unsafe_path"),
    (lambda: make(HOME, (info("l", stat.S_IFLNK | 0o777), b"/etc")), 422, "upload_unsafe_path"),
    (lambda: make(("a.css", b"x")), 422, "upload_no_entry_html"), (lambda: b"junk", 422, "upload_bad_format")])
def test_rejected_upload_leaves_nothing(client, tmp_path, bad, status, want):
    before = {p for p in tmp_path.rglob("*") if "db" not in p.parts}
    r = client.post("/api/projects/upload", json=body(bad()))
    assert r.status_code == status and r.json()["detail"]["code"] == want
    assert client.get("/api/projects").json() == []
    assert {p for p in tmp_path.rglob("*") if "db" not in p.parts} == before


@pytest.mark.parametrize("value", ["yes", "on", "true", 1, None])
def test_consent_must_be_a_real_boolean(client, value):
    assert client.post("/api/projects/upload", json=body(make(HOME), external_ok=value)).status_code == 422
    assert client.get("/api/projects").json() == []


@pytest.mark.parametrize("err,status,want", [(errno.ENAMETOOLONG, 422, "upload_unsafe_path"), (errno.EEXIST, 422, "upload_unsafe_path"), (errno.ENOSPC, 507, "storage_full")])
def test_names_the_disk_cannot_hold(client, tmp_path, monkeypatch, caplog, err, status, want):
    real = open
    def fake(path, mode="r", *a, **k):
        if mode == "xb":
            raise OSError(err, "x")
        return real(path, mode, *a, **k)
    monkeypatch.setattr(uploads, "open", fake, raising=False)
    r = client.post("/api/projects/upload", json=body(make(HOME)))
    assert r.status_code == status and r.json()["detail"]["code"] == want
    assert errno.errorcode[err] in caplog.text and "index.html" not in caplog.text      # 原始錯誤留在紀錄，但不記檔名
    assert client.get("/api/projects").json() == [] and not list((tmp_path / "up").rglob("*"))


def test_full_disk_is_refused_before_writing(client, tmp_path, monkeypatch):
    monkeypatch.setattr(uploads, "MIN_FREE_BYTES", 10 ** 18)
    r = client.post("/api/projects/upload", json=body(make(HOME)))
    assert r.status_code == 507 and r.json()["detail"]["code"] == "storage_full"
    assert client.get("/api/projects").json() == []


def test_unpacking_is_limited(client, monkeypatch):
    now, peak, lock = [0], [0], threading.Lock()
    real = uploads.read
    def slow(*a):
        with lock:
            now[0] += 1
            peak[0] = max(peak[0], now[0])
        time.sleep(0.2)
        with lock:
            now[0] -= 1
        return real(*a)
    monkeypatch.setattr(uploads, "read", slow)
    ts = [threading.Thread(target=client.post, args=("/api/projects/upload",), kwargs={"json": body(make(HOME))}) for _ in range(6)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert peak[0] <= uploads.MAX_PARALLEL and len(client.get("/api/projects").json()) == 6


def test_waiting_for_a_slot_gives_up(client, monkeypatch):
    monkeypatch.setattr(uploads, "SLOT_WAIT", 0.05)
    for lock, n in ((uploads._slots, uploads.MAX_PARALLEL), (uploads._line, uploads.MAX_PARALLEL + uploads.MAX_WAITING)):
        [lock.acquire() for _ in range(n)]
        try:
            r = client.post("/api/projects/upload", json=body(make(HOME)))
        finally:
            [lock.release() for _ in range(n)]
        assert r.status_code == 503 and r.json()["detail"]["code"] == "upload_busy"
    assert client.get("/api/projects").json() == []
    assert client.post("/api/projects/upload", json=body(make(HOME))).status_code == 201      # 名額有還回去


def test_no_consent_leaves_nothing(client, tmp_path):
    assert client.post("/api/projects/upload", json=body(make(HOME), external_ok=False)).status_code == 409
    assert client.get("/api/projects").json() == [] and not (tmp_path / "up").exists()


def test_failed_save_rolls_back(client, tmp_path, monkeypatch):
    def boom(*a, **k):
        raise RuntimeError("disk")
    monkeypatch.setattr(db, "save_artifact", boom)
    with pytest.raises(RuntimeError):
        client.post("/api/projects/upload", json=body(make(HOME)))
    assert client.get("/api/projects").json() == [] and not list((tmp_path / "up").rglob("*"))


def test_body_is_refused_before_it_is_read(client, monkeypatch):
    monkeypatch.setattr(uploads, "MAX_BODY_BYTES", 100)
    r = client.post("/api/projects/upload", content=b"{" + b"x" * 200, headers={"content-type": "application/json"})   # 不是合法 JSON：有讀的話會先回 422
    assert r.status_code == 413 and r.json()["detail"]["code"] == "upload_too_large"
    r = client.post("/api/projects/upload", content=iter([b"{", b"}"]), headers={"content-type": "application/json"})
    assert r.status_code == 411
    r = client.post("/api/projects/upload", content=b"{}", headers={"content-type": "application/json", "transfer-encoding": "chunked", "content-length": "2"})
    assert r.status_code == 411


def test_status_label_after_the_first_test_run(client):
    pid = client.post("/api/projects/upload", json=body(make(HOME))).json()["id"]
    label = lambda: client.get(f"/api/projects/{pid}").json()["status_label"]
    assert label() == "1→100・準備內測"
    run = testing_store.create_run(pid, device="desktop", target_version=1, persona_version=1, plan_version=1, budget_usd=1.0, snapshot={}, progress={})
    assert label() == "1→100・準備內測"       # 還在跑
    testing_store.move_run(run["id"], (run["status"],), status="completed")
    assert label() == "1→100・內測與改版"
