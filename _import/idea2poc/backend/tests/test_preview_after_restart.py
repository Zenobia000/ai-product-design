"""後端重啟後，不必做新原型，舊版本的預覽就要打得開。"""
import socket
import urllib.request

from fastapi.testclient import TestClient

from backend.app import site_preview
from backend.app.main import app
from pocrt import preview


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def test_backend_start_serves_an_existing_version(tmp_path, monkeypatch, capfd):
    dist = tmp_path / "versions" / "prj_old" / "v1" / "dist"
    dist.mkdir(parents=True)
    (dist / "index.html").write_text("<p>old prototype</p>", encoding="utf-8")
    port = _free_port()
    servers = []
    start = preview.PreviewServer.start
    monkeypatch.setattr(preview.PreviewServer, "start", lambda self, *a, **k: servers.append(start(self, *a, **k)) or self)
    monkeypatch.setattr(preview, "VERSIONS_DIR", tmp_path / "versions")
    monkeypatch.setattr(preview, "PREVIEW_PORT", port)
    monkeypatch.setenv("IDEA2POC_PREVIEW_AUTOSTART", "1")
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "app.db"))
    try:
        for _ in range(2):                        # the second start finds the first listener and reuses it
            with TestClient(app):
                pass
        assert len(servers) == 1
        log = capfd.readouterr().err
        assert "http://127.0.0.1:5173 http://localhost:5173" in log and "different IDEA2POC_ALLOWED_ORIGINS" not in log
        monkeypatch.setenv("IDEA2POC_ALLOWED_ORIGINS", "http://127.0.0.1:5999")
        site_preview.ensure()                     # the listener in this process reads the new value too
        assert "http://127.0.0.1:5999" in capfd.readouterr().err
        monkeypatch.delenv("IDEA2POC_ALLOWED_ORIGINS")
        request = urllib.request.Request(f"http://127.0.0.1:{port}/preview/prj_old/v1/", headers={"Host": f"prj_old-v1.localhost:{port}"})
        with urllib.request.urlopen(request, timeout=5) as r:
            assert r.status == 200 and b"old prototype" in r.read()
            assert "frame-ancestors http://127.0.0.1:5173 http://localhost:5173" in r.headers["Content-Security-Policy"]
    finally:
        for s in servers:
            s.stop()


def test_autostart_off_starts_nothing(monkeypatch):
    port = _free_port()
    monkeypatch.setenv("IDEA2POC_PREVIEW_AUTOSTART", "0")
    site_preview.ensure(port)
    assert not preview._alive("127.0.0.1", port)
