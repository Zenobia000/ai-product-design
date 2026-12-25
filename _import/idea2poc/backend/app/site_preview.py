"""上傳網站的預覽伺服器（契約 §3.4）：`python -m backend.app.site_preview`。

上傳內容一律視為惡意，所以和 API、前端、原型預覽都不同來源，而且每個版本一個主機名稱 `<專案>-v<N>.localhost`。
只讀那一個版本資料夾；沒有任何代轉（/_fill、/_ask、/_tts 都沒有）。
放行條件全部通過之前預設關閉，`IDEA2POC_SITE_PREVIEW=1` 才提供內容。
"""
from __future__ import annotations

import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional
from urllib.parse import quote, unquote, urlsplit

from . import db, uploads
from .origin import allowed_origins, hostname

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


def port() -> int:
    return int(os.environ.get("IDEA2POC_SITE_PORT") or 4174)


def suffixes() -> tuple[str, ...]:
    """容器裡的瀏覽器會把 *.localhost 固定連到自己，所以可以多設一個尾碼。"""
    extra = (os.environ.get("IDEA2POC_SITE_SUFFIX") or "").strip().strip(".").lower()
    return ("localhost", extra) if extra else ("localhost",)


def url(pid: str, version: int) -> Optional[str]:
    """這個上傳版本的預覽網址；沒開放或沒有這一版回 None。"""
    a = db.get_artifact(pid, uploads.ARTIFACT, version) if enabled() and version else None
    if not a:
        return None
    entry = "" if a["entry"] == "index.html" else quote(a["entry"])
    return f"http://{pid}-v{int(version)}.localhost:{port()}/{entry}"


def site_root(host: str) -> Optional[Path]:
    """Host 必須對應一個真實存在的上傳版本。網址裡不帶專案或版本，所以讀不到別人的。"""
    name = hostname(host)
    label = next((name[:-len(s) - 1] for s in suffixes() if name.endswith("." + s)), "")
    m = _LABEL.match(label)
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


class Handler(BaseHTTPRequestHandler):
    server_version, sys_version = "site-preview", ""
    timeout = 30

    def end_headers(self) -> None:
        # 每一個回應都要有，包含 404、405 和內建的錯誤頁
        self.send_header("Content-Security-Policy", f"{CSP}; frame-ancestors {' '.join(sorted(allowed_origins())) or chr(39) + 'none' + chr(39)}")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")      # 別的版本不能用 <script>、<img> 載這裡的檔案
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def reply(self, status: int, body: bytes = b"", kind: str = "text/plain; charset=utf-8", **headers: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        for k, v in headers.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self) -> None:
        if self.headers.get("Service-Worker") is not None:      # 瀏覽器留下 service worker，之後開別版會看到舊內容
            return self.reply(403)
        hosts = self.headers.get_all("Host") or []
        base = site_root(hosts[0]) if enabled() and len(hosts) == 1 else None
        parts = urlsplit(self.path) if self.path.startswith("/") and not self.path.startswith("//") else None
        target = find(base, parts.path) if base and parts else None
        if target and target.is_dir():
            if not parts.path.endswith("/"):
                return self.reply(307, Location=parts.path + "/" + (f"?{parts.query}" if parts.query else ""))
            target = find(base, parts.path + "index.html")
        if not target or not target.is_file():
            return self.reply(404, "這個版本沒有這個檔案。".encode())
        self.reply(200, target.read_bytes(), TYPES.get(target.suffix.lower(), "application/octet-stream"))

    do_HEAD = do_GET

    def refuse(self) -> None:
        self.close_connection = True                             # 不讀請求內容
        self.reply(405, Allow="GET, HEAD")

    do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = refuse

    def log_message(self, *args) -> None:
        pass


def serve() -> ThreadingHTTPServer:
    return ThreadingHTTPServer((os.environ.get("IDEA2POC_SITE_BIND") or "127.0.0.1", port()), Handler)


if __name__ == "__main__":
    try:                                                        # 和後端讀同一份 .env，才會看到同一個資料庫
        from dotenv import find_dotenv, load_dotenv
        load_dotenv(find_dotenv(usecwd=True))
    except ImportError:
        pass
    serve().serve_forever()
