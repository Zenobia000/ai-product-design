"""Preview server: http://<project_id>-<version>.localhost:4173/preview/<project_id>/<version>/  (serves versions/*/*/dist).

The host name decides what a page may touch: a version host serves that version only and speaks for that project only.
The old address on 127.0.0.1 redirects there. An uploaded website (no /preview/ path) is answered by the `site` hook on the same port."""
from __future__ import annotations
import json, os, re, sys, threading, urllib.error, urllib.request
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from .paths import PREVIEW_HOST, PREVIEW_PORT, VERSIONS_DIR, preview_binds, preview_origin
from .ttsd import DynamicTts
from .fillproxy import FillProxy, MAX_BODY
from .askproxy import AskProxy, MAX_BODY as ASK_MAX

# Pages here are AI-made: they may talk to this server only, never to the product's API (contract 3.4).
CSP = "connect-src 'self' data: blob:; form-action 'self'; base-uri 'self'; object-src 'none'"


def host_ok(host: str) -> bool:
    """Loopback, *.localhost, or IDEA2POC_ALLOWED_HOSTS: a rebound foreign domain is refused."""
    try:
        name = (urlsplit(f"//{host}").hostname or "").rstrip(".")
    except ValueError:
        return False
    extra = {h.strip().lower() for h in os.environ.get("IDEA2POC_ALLOWED_HOSTS", "").split(",") if h.strip()}
    return name in {"127.0.0.1", "localhost", "::1"} | extra or name.endswith(".localhost")


# Sent on every answer, so a new process only reuses a listener that runs this same kind of server (not an older one left behind).
# The port for the AI tester says so itself: it must never be mistaken for the product's port, or the other way round.
MARKER, VERSION, TEST_VERSION = "X-Insightdock-Preview", "2", "2-test"


def frame_ancestors() -> str:
    """Only the product's own pages may put a prototype in a frame."""
    raw = os.environ.get("IDEA2POC_ALLOWED_ORIGINS") or "http://127.0.0.1:5173,http://localhost:5173"
    origins = sorted({o.strip().rstrip("/").lower() for o in raw.split(",") if o.strip()})
    return "frame-ancestors " + (" ".join(origins) or "'none'")


class _Server(ThreadingHTTPServer):
    # On Windows SO_REUSEADDR lets two processes listen on one port and either may answer.
    allow_reuse_address = sys.platform != "win32"


class _TestServer(_Server):
    """The tester's port: a page under test may open as many connections as it likes, so the number answered at once is limited."""
    most = 32

    def __init__(self, *a):
        self.places = threading.BoundedSemaphore(self.most)
        super().__init__(*a)

    def process_request(self, request, client_address):
        if not self.places.acquire(blocking=False):
            return self.shutdown_request(request)                    # closed at once, no thread and no answer
        try:
            super().process_request(request, client_address)
        except BaseException:                                        # no thread was started to give the place back
            self.places.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.places.release()


_ROUTE = re.compile(r"^/preview/([A-Za-z0-9_.-]+)/(v\d+)(/.*)?$")


def preview_url(project_id: str, version: str, port=PREVIEW_PORT) -> str:
    return f"{preview_origin(project_id, version, port)}/preview/{project_id}/{version}/"


def host_label(host: str) -> str:
    """The `<project>-<version>` part of a version host name; "" for any other host. IDEA2POC_SITE_SUFFIX adds a second suffix for containers."""
    try:
        name = (urlsplit(f"//{host}").hostname or "").rstrip(".")
    except ValueError:
        return ""
    extra = (os.environ.get("IDEA2POC_SITE_SUFFIX") or "").strip().strip(".").lower()
    return next((name[:-len(s) - 1] for s in ("localhost", extra) if s and name.endswith("." + s)), "")


def owner(root: Path, label: str) -> tuple[str, str] | None:
    """(project, version) of a built prototype that a host label names. Browsers lower-case host names; the folder keeps its own case."""
    head, _, version = label.rpartition("-")
    if not head or not re.fullmatch(r"v[1-9][0-9]{0,5}", version) or not root.is_dir():
        return None
    return next(((p.name, version) for p in root.iterdir() if p.name.lower() == head and (p / version / "dist").is_dir()), None)


# 內測埠上的三條 AI 路徑：不呼叫後端，回頁面本來就看得懂的「沒開」（語音和沒有引擎時一樣回 200，避免主控台錯誤）。
_OFF_REASON = "內測時不連 AI，顯示示範回答"
# 內測埠送出的原型首頁多這一行：範本看到它，就給 AI 測試者和使用者一樣的畫面（表單維持收起來）。上傳的網站不加。
TEST_MARK = b'<meta name="insightdock-ai-test" content="1" />'
_TEST_OFF = {"/_ask": {"source": "off", "reason": _OFF_REASON},
             "/_fill": {"values": {}, "records": [], "missing": [], "heard": "", "source": "off", "reason": _OFF_REASON},
             "/_tts": {"ok": False, "fallback": "browser", "why": _OFF_REASON}}


def make_handler(root: Path, tts: DynamicTts | None = None, fill: FillProxy | None = None, ask: AskProxy | None = None, site=None, test=None):
    """site(host, path) -> (status, body, content type, headers) answers for uploaded websites; None = there are none.
    test (the port the AI tester uses): test.allow(label) says whether that version is being tested right now, test.record(label, route)
    notes that a page asked for AI. Such a server serves GET/HEAD of registered versions only and never calls the backend."""
    class H(SimpleHTTPRequestHandler):
        site_headers: dict | None = None
        timeout = 30                                                  # a silent connection does not keep its thread

        def translate_path(self, path):
            path = path.split("?", 1)[0].split("#", 1)[0]
            m = _ROUTE.match(path)
            if not m:
                return str(root / "__none__")
            pid, ver, rest = m.group(1), m.group(2), (m.group(3) or "/")
            if "\\" in rest or "\0" in rest:                            # same refusal as for uploaded websites
                return str(root / "__none__")
            dist = (root / pid / ver / "dist").resolve()
            target = (dist / rest.lstrip("/")).resolve()
            if dist not in target.parents and target != dist:
                return str(root / "__none__")
            return str(target / "index.html" if target.is_dir() else target)

        def reply(self, status: int, body: bytes = b"", kind: str = "", **headers: str):
            self.send_response(status)
            if kind:
                self.send_header("Content-Type", kind)
            for k, v in headers.items():
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def refuse(self, status: int = 403, **headers: str):
            self.close_connection = True                              # the request body is not read
            self.reply(status, **headers)

        def refused(self, post=False):
            host, origin = self.headers.get("Host") or "", self.headers.get("Origin")
            # A page may only post to its own origin. "null" is not accepted: any sandboxed page on any site can produce it.
            if (host_ok(host) or host_label(host)) and len(self.headers.get_all("Host") or []) == 1 and not (post and origin not in (None, f"http://{host}")):
                return False
            self.refuse()
            return True

        def not_under_test(self) -> bool:
            """True = already answered. Unregistered is 404; a registry that cannot be read is our fault, 503, and nothing is served."""
            if test is None:
                return False
            label = host_label(self.headers.get("Host") or "")
            try:
                if label and test.allow(label):
                    return False
                self.refuse(404)
            except Exception as e:
                print(f"test preview: cannot read the registry: {type(e).__name__}: {e}", file=sys.stderr)
                self.refuse(503)
            return True

        def is_site(self, label: str) -> bool:
            return bool(label) and site is not None and owner(root, label) is None

        def do_GET(self):
            self.site_headers = None
            if self.refused() or self.not_under_test():
                return
            if self.headers.get("Service-Worker") is not None:       # a service worker would keep serving old content
                return self.refuse()
            label = host_label(self.headers.get("Host") or "")
            path, _, query = self.path.partition("?")
            if self.is_site(label):
                status, body, kind, headers, extra = site(self.headers.get("Host"), self.path)
                self.site_headers = headers
                return self.reply(status, body, kind, **extra)
            m = _ROUTE.match(path)
            if not label:                                            # the old address: send the browser to the version's own host
                if not m or not (root / m.group(1) / m.group(2) / "dist").is_dir():
                    return self.reply(404)
                there = preview_origin(m.group(1), m.group(2), self.server.server_address[1])
                return self.reply(302, Location=there + path + ("" if m.group(3) else "/") + (f"?{query}" if query else ""))
            if not m or f"{m.group(1)}-{m.group(2)}".lower() != label:
                return self.reply(404)
            if not m.group(3):                                        # /preview/p/v1  -> add trailing slash
                return self.reply(301, Location=path + "/")
            if test is not None:
                page = Path(self.translate_path(self.path))
                if page.name == "index.html" and page.is_file():
                    return self.reply(200, page.read_bytes().replace(b"<head>", b"<head>" + TEST_MARK, 1), "text/html; charset=utf-8")
            return super().do_HEAD() if self.command == "HEAD" else super().do_GET()

        do_HEAD = do_GET

        def do_PUT(self):
            host = self.headers.get("Host") or ""
            # an uploaded website's answers carry its own headers, refusals included
            self.site_headers = site(host, "")[3] if self.is_site(host_label(host)) else None
            self.refuse(405, Allow="GET, HEAD")

        do_PATCH = do_DELETE = do_TRACE = do_PUT

        def do_POST(self):
            # POST /_tts {text, lang} -> audio/wav | 503 {fallback}; see pocrt/ttsd.py. Nothing else accepts POST.
            self.site_headers = None
            if self.refused(post=True) or self.not_under_test():
                return
            route = self.path.split("?", 1)[0]
            label = host_label(self.headers.get("Host") or "")
            if self.is_site(label):                                   # uploaded websites get files and nothing else
                return self.do_PUT()
            mine = owner(root, label) if label else None
            if label and not mine:
                return self.refuse(404)
            if test is not None:
                if route not in _TEST_OFF:
                    return self.refuse(405, Allow="GET, HEAD")
                try:
                    test.record(label, route)                         # path and count only, never the content
                except Exception as e:
                    print(f"test preview: AI call not recorded: {type(e).__name__}: {e}", file=sys.stderr)
                self.close_connection = True                          # the request body is not read
                return self.reply(200, json.dumps(_TEST_OFF[route], ensure_ascii=False).encode(), "application/json; charset=utf-8")
            if route in ("/_fill", "/_ask") and not mine:             # the old address cannot say which project is asking
                return self.refuse()
            if route == "/_fill" and fill is not None:                # POST /_fill -> backend POST /api/poc/fill (see pocrt/fillproxy.py); always 200, source "off" when it cannot be answered
                try:
                    n = int(self.headers.get("Content-Length") or 0)
                except ValueError:
                    n = 0
                if n > MAX_BODY:
                    self.close_connection = True                       # the oversized body is not read
                    status, headers, data = fill.too_big()
                else:
                    status, headers, data = fill.handle(self.rfile.read(n) if n > 0 else b"", project_id=mine[0])
                self.send_response(status)
                for k, v in headers.items():
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            if route == "/_ask" and ask is not None:                  # POST /_ask -> backend POST /api/poc/ask (see pocrt/askproxy.py); always 200, source "off" when it cannot be answered
                try:
                    n = int(self.headers.get("Content-Length") or 0)
                except ValueError:
                    n = 0
                if n > ASK_MAX:
                    self.close_connection = True
                    status, headers, data = ask.too_big()
                else:
                    status, headers, data = ask.handle(self.rfile.read(n) if n > 0 else b"", project_id=mine[0])
                self.send_response(status)
                for k, v in headers.items():
                    self.send_header(k, v)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return
            if route != "/_tts" or tts is None:
                self.send_response(404); self.end_headers(); return
            try:
                n = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                n = 0
            body = self.rfile.read(n) if 0 < n <= 4096 else b""
            status, headers, data = tts.handle(body)
            self.send_response(status)
            for k, v in headers.items():
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_OPTIONS(self):
            self.site_headers = None
            if test is not None:
                return self.do_PUT()
            if self.refused():
                return
            if self.is_site(host_label(self.headers.get("Host") or "")):
                return self.do_PUT()
            self.reply(204)

        def end_headers(self):
            self.send_header(MARKER, VERSION if test is None else TEST_VERSION)
            if self.site_headers is not None:
                for k, v in self.site_headers.items():
                    self.send_header(k, v)
            else:
                # Style thumbnails are the one thing the product shows from here with <img>; everything else stays with its own version.
                thumbnail = re.search(r"-style-[^/]+/v\d+/_style/\d+\.png$", self.path.split("?", 1)[0])
                self.send_header("Cache-Control", "no-store")
                self.send_header("Cross-Origin-Resource-Policy", "cross-origin" if thumbnail else "same-origin")
                self.send_header("Content-Security-Policy", f"{CSP}; {frame_ancestors()}")
                self.send_header("X-Content-Type-Options", "nosniff")
                # allow embedding in the main product's iframe
            super().end_headers()

        def log_message(self, *a):
            pass
    return H


class PreviewServer:
    def __init__(self, root: Path | None = None, host: str | None = None, port=PREVIEW_PORT, tts_cache: Path | None = None, fill_backend: str | None = None, site=None, test=None):
        self.root, self.host, self.port, self.site, self.test = Path(root or VERSIONS_DIR), host or preview_binds()[0], port, site, test
        # The project comes from the host name; this check keeps a proxy from forwarding for a project that has no build.
        known = lambda pid: isinstance(pid, str) and bool(re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*", pid)) and any((self.root / pid).glob("v*/dist"))      # noqa: E731
        self.fill, self.ask = FillProxy(fill_backend, known), AskProxy(fill_backend, known)
        self.httpd = None
        # sentence-speech cache: <root>/.tts-cache/ — inside the (git-ignored) versions root but outside every <project>/<version> directory
        default = self.root / ".tts-cache"
        self.tts = DynamicTts(Path(os.environ.get("TTS_DYNAMIC_CACHE") or tts_cache or default))

    def start(self, background=True):
        self.root.mkdir(parents=True, exist_ok=True)
        self.httpd = (_Server if self.test is None else _TestServer)((self.host, self.port), make_handler(self.root, self.tts, self.fill, self.ask, self.site, self.test))
        self.port = self.httpd.server_address[1]          # real port when started with port=0
        if background:
            threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        else:
            self.httpd.serve_forever()
        return self

    def stop(self):
        if self.httpd:
            self.httpd.shutdown(); self.httpd.server_close()
        self.tts.close()


def _listening(host, port, version=VERSION):
    """The answer headers of a preview server of this version listening there; None = there is none."""
    try:                             # never through a proxy: the address may be one of this machine's other networks
        headers = urllib.request.build_opener(urllib.request.ProxyHandler({})).open(f"http://{host}:{port}/preview/_/v0/", timeout=1).headers
    except urllib.error.HTTPError as e:
        headers = e.headers          # it answered (404)
    except Exception:
        return None
    return headers if headers.get(MARKER) == version else None


def _alive(host, port) -> bool:
    return _listening(host, port) is not None


def ensure_preview_server(root: Path | None = None, port: int | None = None, site=None) -> str:
    """Start the preview server in this process unless this version of it is already listening. Returns base url.
    IDEA2POC_PREVIEW_AUTOSTART=0 turns it off (tests open the backend many times)."""
    port = PREVIEW_PORT if port is None else port
    if os.environ.get("IDEA2POC_PREVIEW_AUTOSTART") == "0":
        return f"http://{PREVIEW_HOST}:{port}"
    # A wrong value only shows up as a blank frame in the browser, so say at startup what is in force.
    where = "IDEA2POC_ALLOWED_ORIGINS" if os.environ.get("IDEA2POC_ALLOWED_ORIGINS") else "IDEA2POC_ALLOWED_ORIGINS not set, using the default"
    print(f"prototype preview on :{port}: only these front ends may embed it ({where}): {frame_ancestors().removeprefix('frame-ancestors ')}. "
          "A page at any other address shows a blank preview.", file=sys.stderr)
    for host in preview_binds():
        there = _listening(PREVIEW_HOST if host == "0.0.0.0" else host, port)
        if there is not None and frame_ancestors() not in (there.get("Content-Security-Policy") or ""):
            print(f"WARNING: a preview server is already running on {host}:{port} with a different IDEA2POC_ALLOWED_ORIGINS; stop it and start the backend again.", file=sys.stderr)
        if there is None:
            try:
                PreviewServer(root, host=host, port=port, site=site).start()
            except OSError as e:      # something else holds the port: say so, the backend still starts
                print(f"preview server not started on {host}:{port}: {e}", file=sys.stderr)
    return f"http://{PREVIEW_HOST}:{port}"


if __name__ == "__main__":
    print(f"serving {VERSIONS_DIR} on http://<project>-<vN>.localhost:{PREVIEW_PORT}/preview/<project>/<vN>/ (listening on {', '.join(preview_binds())})")
    *more, last = preview_binds()
    for h in more:
        PreviewServer(host=h).start()
    PreviewServer(host=last).start(background=False)
