"""固定網址 /live/<專案>/：只轉到目前版本的預覽網址，本身不送任何網站內容（契約 §3.4）。"""
from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import RedirectResponse

from .. import db, site_preview, untrusted
from ..testing import tester
from .common import need

router = APIRouter(include_in_schema=False)
_HEADERS = {"Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'", "X-Content-Type-Options": "nosniff", "Cache-Control": "no-store"}


@router.api_route("/live/{pid}/", methods=["GET", "HEAD"])
def live(pid: str):
    p = need(pid)
    v = tester.current_version(p)
    # 網址一律由這裡重新組出，不沿用資料庫裡存的字串
    if p["mode"] == "1to100":
        url = site_preview.url(p["id"], v)
    else:
        url = untrusted.preview_url(p["id"], db.get_artifact(p["id"], "poc_build", v) or {}) if v else ""
    if not url:
        from fastapi.responses import PlainTextResponse
        return PlainTextResponse("目前沒有可以看的版本", 404, headers=_HEADERS)
    return RedirectResponse(url, 302, headers=_HEADERS)
