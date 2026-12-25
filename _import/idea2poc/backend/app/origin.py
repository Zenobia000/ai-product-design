"""擋下其他網頁借使用者的瀏覽器操作本工具（契約 §3.4）。本工具沒有登入，所以來源檢查就是唯一的一道門。

- Host 必須是本機或設定的主機名稱：防 DNS rebinding（惡意網域改解析到 127.0.0.1，對瀏覽器來說就成了同源）。
- 帶了 Origin 就必須在清單內，讀取也一樣：前端的開發伺服器會代轉 /api，只靠 CORS 標頭擋不住經過代轉的讀取。
- 會改資料的請求沒有 Origin 時：瀏覽器送的（有 Sec-Fetch-Site）拒絕；curl、tester、預覽伺服器的代轉、健康檢查放行。
  瀏覽器跨來源送出的 POST 一定帶 Origin，網頁程式也不能自己改掉這兩個標頭。
"""
from __future__ import annotations

import json
import os
from urllib.parse import urlsplit

from starlette.middleware.cors import CORSMiddleware

DEFAULT_ORIGINS = "http://127.0.0.1:5173,http://localhost:5173"
LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}
_SAFE = {"GET", "HEAD", "OPTIONS"}
_BODY = json.dumps({"detail": {"code": "request_not_allowed", "message": "不接受這個來源的請求"}}, ensure_ascii=False).encode()


def _list(name: str, default: str = "") -> set[str]:
    return {x.strip().rstrip("/").lower() for x in (os.environ.get(name) or default).split(",") if x.strip()}


def allowed_origins() -> set[str]:
    """每次都重讀環境變數：.env 在應用程式建立之後才載入。「*」不是萬用字元，不會符合任何來源。"""
    return _list("IDEA2POC_ALLOWED_ORIGINS", DEFAULT_ORIGINS)


def allowed_hosts() -> set[str]:
    return LOCAL_HOSTS | _list("IDEA2POC_ALLOWED_HOSTS")


def hostname(host: str) -> str:
    try:
        u = urlsplit(f"//{host}")
        return "" if u.username is not None or u.path or u.query or u.fragment else (u.hostname or "").rstrip(".")
    except ValueError:
        return ""


def refused(method: str, path: str, headers: list[tuple[bytes, bytes]]) -> bool:
    def get(name: bytes) -> list[str]:
        return [v.decode("latin-1").strip() for k, v in headers if k.lower() == name]
    host, origin, site = get(b"host"), get(b"origin"), get(b"sec-fetch-site")
    if len(host) != 1 or hostname(host[0]) not in allowed_hosts():
        return True
    if origin:                                      # /internal/* 只給 tester，任何網頁都不行
        return len(origin) != 1 or origin[0].lower() not in allowed_origins() or path.startswith("/internal/")
    return method not in _SAFE and any(s.lower() != "none" for s in site)


class LocalOriginGuard:
    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] == "websocket" and refused("GET", scope["path"], scope["headers"]):
            await send({"type": "websocket.close", "code": 1008})
            return
        if scope["type"] == "http" and refused(scope["method"], scope["path"], scope["headers"]):
            await send({"type": "http.response.start", "status": 403, "headers": [
                (b"content-type", b"application/json"), (b"content-length", str(len(_BODY)).encode()), (b"connection", b"close")]})
            await send({"type": "http.response.body", "body": _BODY})
            return
        await self.app(scope, receive, send)


class LocalCORS(CORSMiddleware):
    """只對清單內的來源回 CORS 標頭；清單每次重讀。"""
    def is_allowed_origin(self, origin: str) -> bool:
        return origin.lower() in allowed_origins()
