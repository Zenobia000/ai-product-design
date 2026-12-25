"""來源檢查（R2，契約 §3.4）：其他網頁不能借使用者的瀏覽器讀寫專案，本機工具與代轉照常可用。"""
import http.client
import json
import sys
from pathlib import Path

import pytest
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from backend.app import db, files, origin
from backend.app.main import app

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "poc-runtime"))
from pocrt.preview import PreviewServer   # noqa: E402

FRONT = "http://127.0.0.1:5173"
EVIL = ["https://evil.example", "null", "http://127.0.0.1:4173", "http://prj-v1.localhost:4174", "http://127.0.0.1:8000", "http://127.0.0.1:5173.evil.example",
        "http://127.0.0.1:51730", "https://127.0.0.1:5173", "*", ""]


def _routes(routes):
    """新版 FastAPI 可能把 include_router 保留成巢狀物件，所以往下找。"""
    for r in routes:
        if isinstance(r, APIRoute):
            yield r
        elif getattr(r, "original_router", None) is not None:
            yield from _routes(r.original_router.routes)
        elif getattr(r, "routes", None):
            yield from _routes(r.routes)


WRITES = sorted({(m, p) for p, ms in app.openapi()["paths"].items() for m in (x.upper() for x in ms) if m not in ("GET", "HEAD", "OPTIONS")})


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("IDEA2POC_AGENTS", "fake")
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "t.db"))
    monkeypatch.setenv("ACCEPTANCE_OUT_DIR", str(tmp_path / "e"))
    monkeypatch.delenv("IDEA2POC_ALLOWED_HOSTS", raising=False)
    monkeypatch.delenv("IDEA2POC_ALLOWED_ORIGINS", raising=False)
    with TestClient(app, base_url="http://127.0.0.1:8000") as c:
        yield c


def refused(r):
    return r.status_code == 403 and r.json()["detail"]["code"] == "request_not_allowed" and "access-control-allow-origin" not in r.headers


def test_every_write_endpoint_refuses_every_foreign_origin(client):
    assert len(WRITES) > 25 and ("POST", "/api/projects/import") in WRITES and ("POST", "/api/poc/fill") in WRITES
    p = db.create_project("點子", None, {})
    for method, path in WRITES:
        url = path.replace("{pid}", p["id"]).replace("{", "").replace("}", "")
        for o in EVIL:
            for ctype in ("application/json", "text/plain", "multipart/form-data; boundary=x", "application/x-www-form-urlencoded"):
                assert refused(client.request(method, url, content=b"{}", headers={"Origin": o, "Content-Type": ctype})), (method, path, o)
        for site in ("cross-site", "same-site", "same-origin"):          # 瀏覽器送的，卻沒有 Origin
            assert refused(client.request(method, url, content=b"{}", headers={"Sec-Fetch-Site": site})), (method, path, site)
    assert len(db.list_projects()) == 1


def test_all_routes_are_covered():
    """不列在 OpenAPI 的端點也要在檢查範圍內：中介層在最外層，與路由無關。"""
    assert app.user_middleware[0].cls is origin.LocalOriginGuard
    assert list(_routes(app.routes))


@pytest.mark.parametrize("o", EVIL)
def test_foreign_origin_cannot_read_either(client, o):
    assert refused(client.get("/api/projects", headers={"Origin": o}))
    assert refused(client.options("/api/projects", headers={"Origin": o, "Access-Control-Request-Method": "POST"}))


@pytest.mark.parametrize("host", ["evil.example", "evil.example:8000", "127.0.0.1.evil.example", "x.localhost:8000", "127.0.0.1@evil.example", "0.0.0.0:8000", "", "[::1"])
def test_rebound_host_is_refused(client, host):
    assert refused(client.get("/api/projects", headers={"Host": host}))
    assert refused(client.post("/api/projects", json={"idea": "x"}, headers={"Host": host, "Origin": f"http://{host}"}))


@pytest.mark.parametrize("host", ["127.0.0.1:8000", "localhost", "LOCALHOST:1", "[::1]:8000"])
def test_local_hosts_work(client, host):
    assert client.get("/api/health", headers={"Host": host}).status_code == 200


def test_front_end_works(client):
    for o in (FRONT, "http://localhost:5173"):
        r = client.post("/api/projects", json={"idea": "點子"}, headers={"Origin": o, "Sec-Fetch-Site": "same-site"})
        assert r.status_code == 201 and r.headers["access-control-allow-origin"] == o
        r = client.options("/api/projects", headers={"Origin": o, "Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type"})
        assert r.status_code == 200 and r.headers["access-control-allow-origin"] == o


def test_tools_without_origin_work(client):
    assert client.get("/api/health").status_code == 200
    assert client.post("/api/projects", json={"idea": "點子"}).status_code == 201


def test_import_needs_the_zip_type(client, monkeypatch):
    monkeypatch.setenv("IDEA2POC_ALLOW_IMPORT", "1")
    for ctype in ("text/plain", "application/x-www-form-urlencoded", "multipart/form-data; boundary=x", ""):
        assert client.post("/api/projects/import?force=true", content=b"PK", headers={"Content-Type": ctype}).status_code == 415
    assert client.post("/api/projects/import", content=b"PK", headers={"Content-Type": "application/zip"}).status_code == 422


def test_settings(client, monkeypatch):
    monkeypatch.setenv("IDEA2POC_ALLOWED_ORIGINS", "http://127.0.0.1:5180/, *")
    monkeypatch.setenv("IDEA2POC_ALLOWED_HOSTS", "backend")
    assert client.get("/api/projects", headers={"Origin": "http://127.0.0.1:5180", "Host": "backend:8000"}).status_code == 200
    assert refused(client.get("/api/projects", headers={"Origin": FRONT}))            # 設定會取代預設值
    assert refused(client.get("/api/projects", headers={"Origin": "https://evil.example"}))
    assert client.get("/api/health").status_code == 200                               # 本機永遠可用


def test_internal_paths_refuse_every_page():
    h = [(b"host", b"127.0.0.1"), (b"origin", FRONT.encode())]
    assert origin.refused("POST", "/internal/agent-steps/decide", h) and not origin.refused("POST", "/api/x", h)
    assert not origin.refused("POST", "/internal/agent-steps/decide", h[:1])
    assert origin.refused("GET", "/api/x", h[:1] * 2)


def test_stored_files_never_run_on_the_api_origin(client):
    p = db.create_project("點子", None, {})
    d = files.base_dir() / p["id"]
    d.mkdir(parents=True)
    (d / "x.html").write_text("<script>fetch('/api/projects')</script>")
    r = client.get(f"/api/projects/{p['id']}/evidence/x.html")
    assert r.headers["content-security-policy"] == "sandbox" and r.headers["x-content-type-options"] == "nosniff"


# ---------------------------------------------------------------- 預覽伺服器
@pytest.fixture
def preview(tmp_path, monkeypatch):
    monkeypatch.delenv("IDEA2POC_ALLOWED_HOSTS", raising=False)
    d = tmp_path / "prj" / "v1" / "dist"
    d.mkdir(parents=True)
    (d / "index.html").write_text("<h1>hi</h1>")
    s = PreviewServer(tmp_path, port=0, fill_backend="http://127.0.0.1:9").start()
    def call(method, path, content="{}", **headers):
        c = http.client.HTTPConnection("127.0.0.1", s.port, timeout=10)
        c.request(method, path, body=content.encode() if method == "POST" else None, headers={k.replace("_", "-"): v for k, v in headers.items()})
        r = c.getresponse()
        out = r.status, dict(r.getheaders()), r.read()
        c.close()
        return out
    call.port = s.port
    yield call
    s.stop()


def test_preview_serves_pages_that_cannot_call_the_api(preview):
    status, headers, _ = preview("GET", "/preview/prj/v1/", Host="prj-v1.localhost:4174")
    assert status == 200 and "connect-src 'self'" in headers["Content-Security-Policy"] and "form-action 'self'" in headers["Content-Security-Policy"]
    assert preview("GET", "/preview/prj/v1/")[0] == 302                # the old address only redirects to the version's own host


def test_preview_refuses_rebound_hosts_and_foreign_posts(preview):
    for m in ("GET", "HEAD", "POST"):
        assert preview(m, "/preview/prj/v1/", Host="evil.example")[0] == 403
    for path in ("/_fill", "/_ask", "/_tts"):
        assert preview("POST", path, Origin="https://evil.example")[0] == 403


def test_preview_still_forwards_for_prototypes(preview):
    host = f"prj-v1.localhost:{preview.port}"
    for o in ({}, {"Origin": f"http://{host}"}):
        status, _, body = preview("POST", "/_fill", Host=host, **o)
        assert status == 200 and json.loads(body)["source"] == "off"
    for o in ("null", f"http://127.0.0.1:{preview.port}"):
        assert preview("POST", "/_fill", Host=host, Origin=o)[0] == 403


def test_fill_proxy_passes_the_guard():
    """代轉用的是伺服器端請求：沒有 Origin 與 Sec-Fetch-Site，Host 是後端位址。"""
    import inspect
    from pocrt import askproxy, fillproxy
    for m in (fillproxy, askproxy):
        assert "urllib.request.Request" in inspect.getsource(m) and "Origin" not in inspect.getsource(m)
    assert not origin.refused("POST", "/api/poc/fill", [(b"host", b"127.0.0.1:8000"), (b"content-type", b"application/json"), (b"user-agent", b"Python-urllib/3.12")])


@pytest.mark.parametrize("path", ["/_fill", "/_ask"])
def test_ai_proxies_take_the_project_from_the_host_name(preview, monkeypatch, path):
    """花誰的額度由主機名決定：內容裡寫什麼都不算，舊網址與沒有這一版的主機名不轉給後端。"""
    import urllib.request
    sent = []

    def backend(req, timeout=None):
        sent.append(json.loads(req.data)["project_id"])
        raise OSError("off")
    monkeypatch.setattr(urllib.request, "urlopen", backend)
    ask = {"question": "x", "fields": [{"name": "a"}]}
    assert preview("POST", path, json.dumps({**ask, "project_id": "prj"}))[0] == 403
    assert preview("POST", path, json.dumps(ask), Host="nope-v1.localhost")[0] == 404
    assert sent == []
    for extra in ({}, {"project_id": "nope"}, {"project_id": ".."}):
        assert preview("POST", path, json.dumps({**ask, **extra}), Host="prj-v1.localhost")[0] == 200
    assert sent == ["prj"] * 3
