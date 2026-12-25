"""上傳網站的預覽伺服器、/live 與能不能自動改（R2）。上傳內容一律當成惡意。"""
import base64
import http.client
import io
import os
import threading
import zipfile

import pytest
from fastapi.testclient import TestClient

from backend.app import db, site_preview, uploads
from backend.app.main import app
from backend.app.testing import site_support, tester

FILES = {"index.html": b"<h1>hi</h1>", "a b.js": b"1", "sub/index.html": b"sub", "secret.bin": b"\x00"}


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "t.db"))
    monkeypatch.setenv("UPLOADS_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("IDEA2POC_SITE_PREVIEW", "1")
    monkeypatch.setenv("IDEA2POC_SITE_PORT", "0")
    monkeypatch.setenv("IDEA2POC_AGENTS", "fake")
    monkeypatch.delenv("UXT_TESTER_URL", raising=False)
    monkeypatch.delenv("IDEA2POC_SITE_SUFFIX", raising=False)
    monkeypatch.delenv("IDEA2POC_ALLOWED_ORIGINS", raising=False)
    with TestClient(app, base_url="http://127.0.0.1") as c:
        yield c


def upload(client, files=FILES):
    packed = io.BytesIO()
    with zipfile.ZipFile(packed, "w") as z:
        for name, body in files.items():
            z.writestr(name, body)
    r = client.post("/api/projects/upload", json={"description": "d", "name": "n", "external_ok": True,
                                                  "file": {"name": "s.zip", "data": base64.b64encode(packed.getvalue()).decode()}})
    assert r.status_code == 201, r.text
    return r.json()["id"]


@pytest.fixture
def server():
    s = site_preview.serve()
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield s.server_address[1]
    s.shutdown()
    s.server_close()


def ask(port, host, path="/", method="GET", headers=None):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    c.putrequest(method, path, skip_host=True)
    for k, v in {"Host": host, **(headers or {})}.items():
        c.putheader(k, v)
    c.endheaders()
    r = c.getresponse()
    out = r.status, dict(r.getheaders()), r.read()
    c.close()
    return out


def guarded(headers):
    csp = headers["Content-Security-Policy"]
    assert "connect-src 'self'" in csp and "frame-ancestors http://127.0.0.1:5173 http://localhost:5173" in csp
    assert headers["X-Content-Type-Options"] == "nosniff" and headers["Cross-Origin-Resource-Policy"] == "same-origin"
    assert not any(k.lower().startswith("access-control") for k in headers)


def test_serves_only_the_version_named_by_the_host(client, server):
    a, b = upload(client), upload(client, {"index.html": b"other"})
    host = f"{a}-v1.localhost:4174"
    status, headers, body = ask(server, host)
    assert (status, body, headers["Content-Type"]) == (200, b"<h1>hi</h1>", "text/html")
    guarded(headers)
    assert ask(server, host, "/a%20b.js")[1]["Content-Type"] == "text/javascript"
    assert ask(server, host, "/secret.bin")[1]["Content-Type"] == "application/octet-stream"
    assert ask(server, host, "/sub")[1]["Location"] == "/sub/"
    assert ask(server, host, "/sub/?x=1")[2] == b"sub"
    assert ask(server, host, "/", "HEAD")[2] == b""
    assert ask(server, f"{b}-v1.localhost")[2] == b"other"


@pytest.mark.parametrize("host", ["127.0.0.1:4174", "localhost", "evil.example", "{p}-v2.localhost", "{p}-v01.localhost",
                                  "{p}.localhost", "x.{p}-v1.localhost", "{p}-v1.evil.example", "prj_0000000000-v1.localhost"])
def test_unknown_hosts_get_nothing(client, server, host):
    pid = upload(client)
    status, headers, body = ask(server, host.format(p=pid))
    assert status == 404 and b"hi" not in body
    guarded(headers)


@pytest.mark.parametrize("path", ["/../t.db", "/%2e%2e/%2e%2e/t.db", "/..%2f..%2ft.db", "/..%5c..%5ct.db", "//etc/passwd",
                                  "/%252e%252e/index.html", "/c:/windows/win.ini", "/index.html%00.png", "/%ff", "http://evil/index.html"])
def test_paths_cannot_leave_the_version(client, server, path):
    pid = upload(client)
    status, headers, body = ask(server, f"{pid}-v1.localhost", path)
    assert status == 404 and b"SQLite" not in body
    guarded(headers)


def test_links_are_never_followed(client, server, tmp_path):
    pid = upload(client)
    (tmp_path / "outside").mkdir()
    (tmp_path / "outside" / "x.txt").write_text("private")
    folder = uploads.version_dir(pid, 1)
    try:
        os.symlink(tmp_path / "outside", folder / "link", target_is_directory=True)
        os.symlink(tmp_path / "outside" / "x.txt", folder / "x.txt")
    except OSError:
        pytest.skip("這台電腦不能建立連結")
    for path in ("/link/x.txt", "/x.txt"):
        assert ask(server, f"{pid}-v1.localhost", path)[0] == 404


@pytest.mark.parametrize("method", ["POST", "PUT", "PATCH", "DELETE", "OPTIONS", "TRACE"])
def test_only_get_and_head(client, server, method):
    pid = upload(client)
    status, headers, _ = ask(server, f"{pid}-v1.localhost", "/_fill", method)
    assert status in (405, 501)
    guarded(headers)


def test_no_service_worker_and_an_extra_suffix(client, server, monkeypatch):
    pid = upload(client)
    assert ask(server, f"{pid}-v1.localhost", headers={"Service-Worker": "script"})[0] == 403
    assert ask(server, f"{pid}-v1.sites.internal")[0] == 404
    monkeypatch.setenv("IDEA2POC_SITE_SUFFIX", "sites.internal")
    assert ask(server, f"{pid}-v1.sites.internal:4174")[0] == 200


def test_closed_by_default(client, server, monkeypatch):
    pid = upload(client)
    monkeypatch.delenv("IDEA2POC_SITE_PREVIEW")
    assert ask(server, f"{pid}-v1.localhost")[0] == 404
    assert client.get(f"/api/projects/{pid}/versions").json()[0]["preview_url"] is None
    assert client.get(f"/live/{pid}/", follow_redirects=False).status_code == 404


def test_live_and_versions_point_at_a_url_built_by_the_backend(client, monkeypatch):
    monkeypatch.setenv("IDEA2POC_SITE_PORT", "4174")
    pid = upload(client, {"my page.html": b"x"})
    url = f"http://{pid}-v1.localhost:4174/my%20page.html"
    assert client.get(f"/api/projects/{pid}/versions").json()[0]["preview_url"] == url
    r = client.get(f"/live/{pid}/", follow_redirects=False)
    assert (r.status_code, r.headers["location"], r.headers["x-content-type-options"]) == (302, url, "nosniff")
    assert "frame-ancestors" in r.headers["content-security-policy"]
    assert client.get("/live/prj_0000000000/", follow_redirects=False).status_code == 404


def test_support_is_saved_per_version_and_can_be_redone(client, monkeypatch):
    pid = upload(client)
    with monkeypatch.context() as m:
        m.setattr(tester, "call", lambda *a, **k: (_ for _ in ()).throw(tester.OFFLINE))
        assert site_support.of(pid, 1) is None and site_support.check(pid, 1) is None      # 執行器沒開：維持還沒判斷
    sent = []

    def fake(method, path, body):
        sent.append((path, body["entryHtml"], zipfile.ZipFile(io.BytesIO(base64.b64decode(body["archive"]))).namelist()))
        return {"support": {"status": "unsupported", "reasons": ["bundled_output"]}}
    monkeypatch.setattr(tester, "call", fake)
    out = site_support.check(pid, 1)
    assert out == site_support.of(pid, 1) and out["editable"] is False and out["reason_code"] == "bundled_output"
    assert sent[0][:2] == ("/internal/files/inspect", "index.html") and "sub/index.html" in sent[0][2]
    monkeypatch.setattr(tester, "call", lambda *a: {"support": {"status": "supported", "reasons": []}})
    site_support.check(pid, 1)
    assert site_support.of(pid, 1) == {"editable": True, "reason_code": None, "reason": None}
    assert site_support.of(pid, 2) is None


def test_live_rebuilds_the_prototype_url(client):
    pid = db.create_project("i", "t", {})["id"]
    assert client.get(f"/live/{pid}/", follow_redirects=False).status_code == 404
    db.save_artifact(pid, "poc_build", {"preview_url": "http://evil.example/preview/x/v1/"}, "system")
    location = client.get(f"/live/{pid}/", follow_redirects=False).headers["location"]
    assert location == f"http://127.0.0.1:4173/preview/{pid}/v1/"
