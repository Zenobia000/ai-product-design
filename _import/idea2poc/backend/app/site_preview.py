"""預覽伺服器（契約 §3.4）：`python -m backend.app.site_preview`。原型與上傳網站同一個程序、同一個埠，依主機名稱分派；
這個檔案管上傳網站那一邊，原型那一邊在 pocrt/preview.py。

上傳內容一律視為惡意，所以和 API、前端、其他版本都不同來源：每個版本一個主機名稱 `<專案>-v<N>.localhost`。
只讀那一個版本資料夾；沒有任何代轉（/_fill、/_ask、/_tts 都沒有）。
放行條件全部通過之前預設關閉，`IDEA2POC_SITE_PREVIEW=1` 才提供內容。
"""
from __future__ import annotations

import ipaddress
import logging
import os
import re
import socket
import sys
import time
from pathlib import Path
from threading import Thread
from typing import Optional
from urllib.parse import quote, unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "poc-runtime"))
from pocrt import preview as pocrt_preview                  # noqa: E402
from pocrt.paths import preview_binds, preview_origin       # noqa: E402
from pocrt.preview import PreviewServer, ensure_preview_server, host_label  # noqa: E402

from . import db, test_grants, uploads
from .origin import allowed_origins

log = logging.getLogger(__name__)

TYPES = {
    ".html": "text/html", ".htm": "text/html", ".css": "text/css", ".js": "text/javascript", ".mjs": "text/javascript",
    ".json": "application/json", ".webmanifest": "application/manifest+json", ".svg": "image/svg+xml", ".xml": "application/xml",
    ".txt": "text/plain", ".vtt": "text/vtt", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
    ".webp": "image/webp", ".avif": "image/avif", ".ico": "image/x-icon", ".bmp": "image/bmp", ".woff": "font/woff",
    ".woff2": "font/woff2", ".ttf": "font/ttf", ".otf": "font/otf", ".mp4": "video/mp4", ".webm": "video/webm",
    ".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".wav": "audio/wav", ".pdf": "application/pdf", ".wasm": "application/wasm",
}
CSP = "connect-src 'self' data: blob:; form-action 'self'; base-uri 'self'; object-src 'none'"
_LABEL = re.compile(r"^([a-z0-9_]{1,64})-v([1-9][0-9]{0,5})$")


def enabled() -> bool:
    return os.environ.get("IDEA2POC_SITE_PREVIEW") == "1"


def url(pid: str, version: int) -> Optional[str]:
    """這個上傳版本的預覽網址；沒開放或沒有這一版回 None。"""
    a = db.get_artifact(pid, uploads.ARTIFACT, version) if enabled() and version else None
    if not a:
        return None
    entry = "" if a["entry"] == "index.html" else quote(a["entry"])
    return f"{preview_origin(pid, f'v{int(version)}')}/{entry}"


def site_root(host: str) -> Optional[Path]:
    """Host 必須對應一個真實存在的上傳版本。網址裡不帶專案或版本，所以讀不到別人的。"""
    m = _LABEL.match(host_label(host))
    if not m or not db.get_artifact(m[1], uploads.ARTIFACT, int(m[2])):
        return None
    folder = uploads.version_dir(m[1], int(m[2]))
    return folder if folder.is_dir() else None


def find(base: Path, path: str) -> Optional[Path]:
    """網址路徑（只解碼這一次）→ 版本資料夾裡的檔案或資料夾。任何一層是連結就找不到。"""
    try:
        rel = unquote(path, errors="strict")[1:].removesuffix("/")
        if not rel:
            return base
        uploads._check_path(rel)                       # 和上傳時同一套：..、反斜線、冒號、控制字元、裝置名
        base = base.resolve()
        target = base.joinpath(*rel.split("/"))
        return target if target.resolve() == target and target.exists() else None
    except (OSError, ValueError):                      # UploadError 是 ValueError
        return None


def headers() -> dict[str, str]:
    """每一個回應都要有，包含 404。"""
    return {"Content-Security-Policy": f"{CSP}; frame-ancestors {' '.join(sorted(allowed_origins())) or chr(39) + 'none' + chr(39)}",
            "X-Content-Type-Options": "nosniff",
            "Cross-Origin-Resource-Policy": "same-origin",          # 別的版本不能用 <script>、<img> 載這裡的檔案
            "Cache-Control": "no-store"}


def respond(host: str, request_path: str) -> tuple[int, bytes, str, dict[str, str], dict[str, str]]:
    """一個讀取請求 →（狀態, 內容, 類型, 固定標頭, 這次的標頭）。"""
    def reply(status: int, body: bytes = b"", kind: str = "text/plain; charset=utf-8", **extra: str):
        return status, body, kind, headers(), extra

    base = site_root(host) if enabled() else None
    parts = urlsplit(request_path) if request_path.startswith("/") and not request_path.startswith("//") else None
    target = find(base, parts.path) if base and parts else None
    if target and target.is_dir():
        if not parts.path.endswith("/"):
            return reply(307, Location=parts.path + "/" + (f"?{parts.query}" if parts.query else ""))
        target = find(base, parts.path + "index.html")
    if not target or not target.is_file():
        return reply(404, "這個版本沒有這個檔案。".encode())
    return reply(200, target.read_bytes(), TYPES.get(target.suffix.lower(), "application/octet-stream"))


def server(**options) -> PreviewServer:
    """原型與上傳網站共用的預覽伺服器。"""
    return PreviewServer(site=respond, **options)


def _ips(host: str) -> set:
    try:
        return {ipaddress.ip_address(a[4][0].split("%")[0]) for a in socket.getaddrinfo(host, None)}
    except (OSError, ValueError):
        return set()


def _test_address() -> Optional[tuple[str, int]]:
    """內測專用埠的（位址, 埠）；沒設回 None，設錯就報錯。"""
    port, host = os.environ.get("POC_PREVIEW_TEST_PORT", "").strip(), os.environ.get("POC_PREVIEW_TEST_BIND", "").strip()
    if not port:
        return None
    if not port.isascii() or not port.isdigit() or not 0 < int(port) < 65536:
        raise RuntimeError("POC_PREVIEW_TEST_PORT 要是 1 到 65535 的數字")
    # 一定要指定位址：和產品用的埠分在不同網路，綁全部位址就白分了。
    ips = _ips(host) if host else set()
    if not ips or any(ip.is_unspecified for ip in ips):
        raise RuntimeError("POC_PREVIEW_TEST_BIND 要指定執行器那個網路上的位址，不可以空著或用 0.0.0.0")
    return host, int(port)


def test_server() -> Optional[PreviewServer]:
    """內測專用埠：只給執行器，只開得到登記中的版本。沒設 POC_PREVIEW_TEST_PORT 就沒有。"""
    at = _test_address()
    return server(host=at[0], port=at[1], test=test_grants) if at else None


WAIT_SECONDS = 60.0                                   # 預覽是獨立程序時會和後端同時啟動，要等它開好


def _connects(host: str, port: int) -> bool:
    try:
        with socket.create_connection((host, port), 2):
            return True
    except OSError:
        return False


def test_port_problem(wait: float) -> Optional[str]:
    """內測的隔離少了什麼（白話）；都對回 None。除了看設定，也實際連連看：預覽可能是另一個程序，設定不一定和後端相同。"""
    try:
        at = _test_address()
    except RuntimeError as e:
        return str(e)
    if not at:
        return "沒有設定內測專用的預覽埠：請設 POC_PREVIEW_TEST_PORT 與 POC_PREVIEW_TEST_BIND"
    host, port = at
    mine = _ips(host)
    for bind in preview_binds():
        ips = _ips(bind)
        if any(ip.is_unspecified for ip in ips):
            return f"產品預覽聽所有位址（POC_PREVIEW_BIND={bind}），執行器也連得到：請改成只列產品要用的位址"
        if ips & mine or any(ip.is_loopback for ip in ips) and any(ip.is_loopback for ip in mine):
            return f"產品預覽（POC_PREVIEW_BIND 的 {bind}）和內測埠（POC_PREVIEW_TEST_BIND={host}）在同一個位址，執行器也連得到產品預覽：請分在不同網路的位址"
    end = time.monotonic() + wait
    while pocrt_preview._listening(host, port, pocrt_preview.TEST_VERSION) is None:
        if time.monotonic() >= end:
            return f"內測專用的預覽埠 {host}:{port} 開不到，或被別的程式佔用：請確認預覽程序已啟動，設定也和後端相同"
        time.sleep(0.5)
    product = pocrt_preview.PREVIEW_PORT
    if port != product and _connects(host, product):
        return f"從執行器的網路連得到產品預覽（{host}:{product}）：請檢查預覽程序的 POC_PREVIEW_BIND"
    return None


def _check_test_port(wait: float) -> None:
    """接了執行器又用真的 AI：內測的隔離沒有做好就不啟動。示範模式只警告，不擋也不等。"""
    from .testing import ai
    has_tester = bool(os.environ.get("UXT_TESTER_URL"))
    if has_tester and not ai.mocked():
        if why := test_port_problem(wait):
            raise RuntimeError(f"用真的 AI 內測之前，要先把執行器和產品預覽隔開。{why}")
    elif has_tester or os.environ.get("POC_PREVIEW_TEST_PORT"):
        def warn() -> None:
            if why := test_port_problem(wait):
                log.warning("內測的隔離沒有做好，只能用在示範。%s", why)
        Thread(target=warn, daemon=True, name="test-port-check").start()


def ensure(port: Optional[int] = None) -> None:
    """後端啟動時呼叫：重啟後不必等做新原型，舊版本就打得開。"""
    ensure_preview_server(port=port, site=respond)
    here = os.environ.get("IDEA2POC_PREVIEW_AUTOSTART") != "0"
    if here:
        try:                                                    # 已經有同類的在聽就沿用；開不起來由下面的檢查說明
            if (at := _test_address()) and pocrt_preview._listening(*at, pocrt_preview.TEST_VERSION) is None:
                test_server().start()
        except (OSError, RuntimeError) as e:
            log.warning("內測專用的預覽埠沒有開：%s", e)
    _check_test_port(3.0 if here else WAIT_SECONDS)


if __name__ == "__main__":
    try:                                                        # 和後端讀同一份 .env，才會看到同一個資料庫
        from dotenv import find_dotenv, load_dotenv
        load_dotenv(find_dotenv(usecwd=True))
    except ImportError:
        pass
    # 可以用逗號列多個位址（例如對外那個網路＋127.0.0.1，後端的截圖要用後者）。
    # 內測埠最後開：後端看到它開好，就知道產品用的都開好了，可以檢查執行器連不連得到。
    *more, last = [server(host=h) for h in preview_binds()] + [s for s in [test_server()] if s]
    for s in more:
        s.start()
    last.start(background=False)
