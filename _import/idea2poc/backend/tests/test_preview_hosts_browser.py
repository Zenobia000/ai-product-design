"""真瀏覽器：嵌在主畫面裡的原型跑得起來（module script），但讀不到別的專案。"""
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from test_preview_hosts import A, B, PreviewServer, preview_url

sync_api = pytest.importorskip("playwright.sync_api")

PAGE = """<!doctype html><pre id="out">running</pre><script type="module" src="./app.js"></script>"""
APP = """
const out = {own: 'ran'};
const other = '__OTHER__';
const done = (k, v) => { out[k] = v; if (Object.keys(out).length === 6) document.getElementById('out').textContent = JSON.stringify(out) };
fetch('./data.txt').then(r => r.text()).then(t => done('ownFetch', t), () => done('ownFetch', 'blocked'));
fetch(other + 'data.txt').then(r => r.text()).then(t => done('fetch', t), () => done('fetch', 'blocked'));
const s = document.createElement('script'); s.src = other + 'secret.js';
s.onload = () => done('script', window.SECRET || 'loaded'); s.onerror = () => done('script', 'blocked'); document.body.append(s);
const f = document.createElement('iframe'); f.src = other;
f.onload = () => { try { done('iframe', f.contentDocument.body.textContent || 'blocked') } catch { done('iframe', 'blocked') } }; document.body.append(f);
try { const w = new Worker(other + 'secret.js'); w.onerror = () => done('worker', 'blocked'); w.onmessage = e => done('worker', e.data) } catch { done('worker', 'blocked') }
"""


def test_an_embedded_prototype_runs_and_reads_only_itself(tmp_path, monkeypatch):
    for pid in (A, B):
        dist = tmp_path / pid / "v1" / "dist"
        dist.mkdir(parents=True)
        (dist / "data.txt").write_text(f"DATA-{pid}")
        (dist / "secret.js").write_text("window.SECRET = 'SECRET'; if (self.postMessage && !self.window) postMessage('SECRET')")
    server = PreviewServer(tmp_path, port=0).start()
    mine = preview_url(A, "v1", server.port)
    (tmp_path / A / "v1" / "dist" / "index.html").write_text(PAGE)
    (tmp_path / A / "v1" / "dist" / "app.js").write_text(APP.replace("__OTHER__", preview_url(B, "v1", server.port)))
    (tmp_path / B / "v1" / "dist" / "index.html").write_text("<body>OTHER</body>")
    html = f'<iframe src="{mine}" sandbox="allow-scripts allow-forms allow-same-origin"></iframe>'.encode()

    class Main(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)

        def log_message(self, *a):
            pass
    main = ThreadingHTTPServer(("127.0.0.1", 0), Main)
    threading.Thread(target=main.serve_forever, daemon=True).start()
    monkeypatch.setenv("IDEA2POC_ALLOWED_ORIGINS", f"http://127.0.0.1:{main.server_address[1]}")     # 只有主畫面可以嵌入
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(f"http://127.0.0.1:{main.server_address[1]}/")
            out = page.frame_locator("iframe").locator("#out")
            sync_api.expect(out).not_to_have_text("running", timeout=40_000)
            import json
            result = json.loads(out.inner_text())
            assert result.pop("own") == "ran" and result.pop("ownFetch") == f"DATA-{A}", result
            assert result == {k: "blocked" for k in ("fetch", "script", "iframe", "worker")}, result
            # 舊網址在瀏覽器裡轉得到
            page.goto(f"http://127.0.0.1:{server.port}/preview/{B}/v1/")
            assert page.url == preview_url(B, "v1", server.port) and "OTHER" in page.content()
            browser.close()
    finally:
        main.shutdown()
        server.stop()
