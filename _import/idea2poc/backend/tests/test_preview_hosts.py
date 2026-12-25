"""原型預覽：每個版本一個主機名稱（R2）。舊的 127.0.0.1 網址轉過去；一頁只能讀自己、只能用自己專案的 AI。"""
import http.client
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "poc-runtime"))
from pocrt.preview import PreviewServer, preview_url  # noqa: E402

A, B, STYLE = "prj_aaa", "prj_bbb", "prj_aaa-style-Opt_B"


@pytest.fixture
def backend():
    seen = []

    class H(BaseHTTPRequestHandler):
        def do_POST(self):
            seen.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
            data = b'{"source": "ai"}'
            self.send_response(200)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *a):
            pass
    s = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{s.server_address[1]}", seen
    s.shutdown()


@pytest.fixture
def root(tmp_path):
    for pid in (A, B, STYLE):
        dist = tmp_path / pid / "v1" / "dist"
        (dist / "_style").mkdir(parents=True)
        (dist / "index.html").write_text(f"<h1>{pid}</h1>")
        (dist / "_style" / "1.png").write_bytes(b"png")
    return tmp_path


@pytest.fixture
def port(root, backend):
    s = PreviewServer(root, port=0, fill_backend=backend[0]).start()
    yield s.port
    s.stop()


def ask(port, host, path, method="GET", body=None, **headers):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    c.putrequest(method, path, skip_host=True)
    for k, v in {"Host": f"{host}:{port}", "Content-Length": str(len(body or b"")), **headers}.items():
        c.putheader(k.replace("_", "-"), v)
    c.endheaders(body)
    r = c.getresponse()
    out = r.status, dict(r.getheaders()), r.read()
    c.close()
    return out


def test_the_address_names_the_version():
    assert preview_url(A, "v2", 4173) == f"http://{A}-v2.localhost:4173/preview/{A}/v2/"


def test_a_version_host_serves_only_itself(port):
    status, headers, body = ask(port, f"{A}-v1.localhost", f"/preview/{A}/v1/")
    assert (status, body) == (200, f"<h1>{A}</h1>".encode())
    assert headers["Cross-Origin-Resource-Policy"] == "same-origin" and "Access-Control-Allow-Origin" not in headers
    for path in (f"/preview/{B}/v1/", f"/preview/{B}/v1/index.html", f"/preview/{A}/v1/../../{B}/v1/index.html", "/"):
        status, _, body = ask(port, f"{A}-v1.localhost", path)
        assert status == 404 and B.encode() not in body, path
    assert ask(port, f"{A}-v9.localhost", f"/preview/{A}/v9/")[0] == 404
    assert ask(port, "evil.example", f"/preview/{A}/v1/")[0] == 403


def test_browsers_lower_case_the_host(port):
    assert ask(port, f"{STYLE}-v1.localhost".lower(), f"/preview/{STYLE}/v1/")[0] == 200
    status, headers, _ = ask(port, f"{STYLE}-v1.localhost".lower(), f"/preview/{STYLE}/v1/_style/1.png")
    assert status == 200 and headers["Cross-Origin-Resource-Policy"] == "cross-origin"      # 主畫面用 <img> 顯示的風格縮圖


def test_the_old_address_redirects_reads_and_refuses_ai(port, backend):
    status, headers, _ = ask(port, "127.0.0.1", f"/preview/{A}/v1?x=1")
    assert (status, headers["Location"]) == (302, f"http://{A}-v1.localhost:{port}/preview/{A}/v1/?x=1")
    assert ask(port, "127.0.0.1", "/preview/prj_none/v1/")[0] == 404
    for route in ("/_fill", "/_ask"):
        assert ask(port, "127.0.0.1", route, "POST", b'{"fields": [1], "question": "q", "project_id": "prj_bbb"}')[0] == 403
    assert not backend[1]


def test_ai_is_billed_to_the_host_not_to_what_the_page_says(port, backend):
    host = f"{A}-v1.localhost"
    origin = f"http://{host}:{port}"
    body = json.dumps({"fields": [{"id": "t"}], "question": "q", "project_id": B}).encode()
    for route in ("/_fill", "/_ask"):
        assert ask(port, host, route, "POST", body, Origin=origin, Referer=f"{origin}/preview/{B}/v1/")[0] == 200
    assert [(p, r["project_id"]) for p, r in backend[1]] == [("/api/poc/fill", A), ("/api/poc/ask", A)]
    for bad in ("null", f"http://{B}-v1.localhost:{port}", "http://127.0.0.1:5173"):
        assert ask(port, host, "/_fill", "POST", body, Origin=bad)[0] == 403
    assert ask(port, "prj_none-v1.localhost", "/_fill", "POST", body)[0] == 404 and len(backend[1]) == 2
