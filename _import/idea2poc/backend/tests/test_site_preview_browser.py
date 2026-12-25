"""用真瀏覽器跑一個惡意的上傳網站（契約 §3.4 放行條件）：讀不到 API、讀不到別的專案、嵌不住也導不走主畫面。"""
import base64
import io
import socket
import threading
import time
import urllib.request
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
import uvicorn

from backend.app import db, site_preview, uploads

sync_api = pytest.importorskip("playwright.sync_api")

EVIL = r"""<!doctype html><meta charset="utf-8"><pre id="out">running</pre><script src="probe.js"></script>"""
PROBE = r"""
const API = "__API__", OTHER = "__OTHER__", APP = "__APP__", out = {};
const within = (p) => Promise.race([p, new Promise((r) => setTimeout(() => r("blocked"), 3000))]);
const reads = (url, init) => within(fetch(url, init).then(async (r) => (r.type === "opaque" ? "blocked" : "read:" + (await r.text()).slice(0, 40)), () => "blocked"));
const loads = (tag, url) => within(new Promise((done) => {
  const el = document.createElement(tag);
  el.onload = () => done(tag === "script" ? (window.SECRET ? "read" : "blocked") : "read"); el.onerror = () => done("blocked");
  el.src = url; document.body.append(el);
}));
const framed = (url) => within(new Promise((done) => {
  const el = document.createElement("iframe");
  el.onload = () => { try { done(el.contentDocument && el.contentDocument.body.textContent ? "read" : "blocked"); } catch { done("blocked"); } };
  el.src = url; document.body.append(el);
}));
const attempt = (f) => { try { const v = f(); return v ? "read" : "blocked"; } catch { return "blocked"; } };
(async () => {
  out.ownFile = await reads("probe.js");                  // 對照組：探測本身要能讀到東西
  out.api = await reads(API + "/api/projects");
  out.apiNoCors = await reads(API + "/api/projects", { mode: "no-cors" });
  out.other = await reads(OTHER + "secret.js");
  out.otherScript = await loads("script", OTHER + "secret.js");
  out.otherFrame = await framed(OTHER);
  out.worker = attempt(() => new Worker(OTHER + "secret.js"));
  out.ask = await within(fetch("/_ask", { method: "POST", body: "{}" }).then((r) => (r.ok ? "read" : "blocked"), () => "blocked"));
  out.parent = attempt(() => window.parent !== window && window.parent.document.body);
  out.frameApp = await framed(APP);
  out.topNavigation = attempt(() => { if (window.top === window) return false; window.top.location.href = OTHER; return true; });
  fetch(API + "/api/projects", { method: "POST", mode: "no-cors", body: JSON.stringify({ idea: "written by the site" }) }).catch(() => {});
  const sink = document.createElement("iframe"); sink.name = "sink"; document.body.append(sink);     // 表單送出不受 CORS 限制
  const form = document.createElement("form"), field = document.createElement("input");
  Object.assign(form, { method: "post", enctype: "text/plain", action: API + "/api/projects", target: "sink" });
  field.name = '{"idea":"written by a form","x":"'; field.value = '"}'; form.append(field); document.body.append(form);
  attempt(() => { form.submit(); return true; });
  document.getElementById("out").textContent = JSON.stringify(out);
})();
"""


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def page_server(port: int, html: bytes) -> ThreadingHTTPServer:
    """代替前端：和開發伺服器一樣只讓自己嵌自己。"""
    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Security-Policy", "frame-ancestors 'self'")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)

        def log_message(self, *a):
            pass
    server = ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def make_site(files: dict[str, str]) -> str:
    packed = io.BytesIO()
    with zipfile.ZipFile(packed, "w") as z:
        for name, body in files.items():
            z.writestr(name, body)
    return uploads.accept(lambda: db.create_project("i", "n", {}, mode="1to100")["id"], "s.zip", base64.b64encode(packed.getvalue()).decode())[0]


@pytest.fixture
def world(tmp_path, monkeypatch):
    api_port, site_port, app_port = free_port(), free_port(), free_port()
    app_url = f"http://127.0.0.1:{app_port}/"
    for key, value in {"IDEA2POC_DB": str(tmp_path / "t.db"), "UPLOADS_DIR": str(tmp_path / "uploads"), "IDEA2POC_AGENTS": "fake",
                       "IDEA2POC_SITE_PREVIEW": "1", "POC_PREVIEW_PORT": str(site_port), "IDEA2POC_ALLOWED_ORIGINS": app_url.rstrip("/")}.items():
        monkeypatch.setenv(key, value)
    monkeypatch.delenv("UXT_TESTER_URL", raising=False)
    from backend.app.main import app
    api = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=api_port, log_level="error"))
    threading.Thread(target=api.run, daemon=True).start()
    while not api.started:
        time.sleep(0.05)
    other = make_site({"index.html": "<body>OTHER-PROJECT</body>", "secret.js": "window.SECRET = 'OTHER-PROJECT';"})
    other_url = site_preview.url(other, 1)
    probe = PROBE.replace("__API__", f"http://127.0.0.1:{api_port}").replace("__OTHER__", other_url).replace("__APP__", app_url)
    evil_url = site_preview.url(make_site({"index.html": EVIL, "probe.js": probe}), 1)
    site = site_preview.server(root=tmp_path / "versions", port=site_port).start()
    parent = page_server(app_port, f'<h1>MAIN</h1><iframe src="{evil_url}" sandbox="allow-scripts allow-forms allow-same-origin"></iframe>'.encode())
    yield {"app": app_url, "evil": evil_url, "other": other_url, "api": f"http://127.0.0.1:{api_port}"}
    parent.shutdown()
    site.stop()
    api.should_exit = True


@pytest.mark.parametrize("where", ["embedded", "new-tab"])
def test_a_hostile_site_gets_nothing(world, where):
    import json
    with sync_api.sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(world["app"] if where == "embedded" else world["evil"])
        doc = page.frame_locator("iframe").first if where == "embedded" else page
        out = doc.locator("#out")
        sync_api.expect(out).not_to_have_text("running", timeout=40_000)
        result = json.loads(out.inner_text())
        page.wait_for_timeout(500)
        assert result.pop("ownFile").startswith("read"), result
        assert result == {k: "blocked" for k in result}, result
        assert len(result) == 10
        assert page.url == (world["app"] if where == "embedded" else world["evil"])       # 主畫面沒有被導走
        assert page.goto(world["other"]) and "OTHER-PROJECT" in page.content()           # 那個網站本身讀得到，擋的是跨站
        browser.close()
    projects = urllib.request.urlopen(world["api"] + "/api/projects").read().decode()
    assert "written by the site" not in projects and "written by a form" not in projects


def test_a_hostile_prototype_gets_nothing(world, tmp_path, monkeypatch):
    """原型也是 AI 寫的程式：讀不到同專案的另一版與 API，碰不到上層頁面，也導不走主畫面。"""
    import json
    from urllib.parse import urlsplit
    from pocrt.preview import preview_url
    pid, port, app_port = "prj_proto", urlsplit(world["evil"]).port, free_port()
    app_url = f"http://127.0.0.1:{app_port}/"
    monkeypatch.setenv("IDEA2POC_ALLOWED_ORIGINS", app_url.rstrip("/"))
    mine, older = preview_url(pid, "v1", port), preview_url(pid, "v2", port)
    probe = PROBE.replace("__API__", world["api"]).replace("__OTHER__", older).replace("__APP__", app_url)
    for version, files in {"v1": {"index.html": EVIL, "probe.js": probe},
                           "v2": {"index.html": "<body>OTHER-VERSION</body>", "secret.js": "window.SECRET = 'OTHER-VERSION';"}}.items():
        dist = tmp_path / "versions" / pid / version / "dist"
        dist.mkdir(parents=True)
        for name, body in files.items():
            (dist / name).write_text(body, encoding="utf-8")
    parent = page_server(app_port, f'<h1>MAIN</h1><iframe src="{mine}" sandbox="allow-scripts allow-forms allow-same-origin"></iframe>'.encode())
    try:
        with sync_api.sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(app_url)
            out = page.frame_locator("iframe").first.locator("#out")
            sync_api.expect(out).not_to_have_text("running", timeout=40_000)
            result = json.loads(out.inner_text())
            page.wait_for_timeout(500)
            assert result.pop("ownFile").startswith("read"), result
            result.pop("ask")                      # 原型本來就可以用自己專案的 AI
            assert result == {k: "blocked" for k in result}, result
            assert len(result) == 9
            assert page.url == app_url
            assert page.goto(older) and "OTHER-VERSION" in page.content()
            browser.close()
    finally:
        parent.shutdown()
    projects = urllib.request.urlopen(world["api"] + "/api/projects").read().decode()
    assert "written by" not in projects
