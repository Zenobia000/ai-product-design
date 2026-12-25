"""backend → 內測執行器（契約 §3.1）。只有這個檔知道執行器在哪、怎麼驗證。"""
from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from typing import Any, Optional

from .. import db, uploads
from .ai import Image
from .schemas import VIEWPORTS, Device

MAX_BODY = 40_000_000


class TesterError(RuntimeError):
    """code 沿用內部 API 的錯誤碼；訊息可以直接給使用者看。"""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code, self.message = code, message


PLAIN = {"site_unreachable": "打不開受測的頁面，請確認這一版的原型可以正常開啟", "browser_crashed": "測試用的瀏覽器中途關閉，請再試一次"}
OFFLINE = TesterError("tester_unavailable", "內測執行器沒有啟動，請先啟動它再試一次")


def configured() -> bool:
    return bool(os.environ.get("UXT_TESTER_URL"))


def call(method: str, path: str, body: Optional[dict] = None, timeout: float = 120) -> Any:
    if not configured():
        raise OFFLINE
    req = urllib.request.Request(os.environ["UXT_TESTER_URL"].rstrip("/") + path, method=method,
                                 data=json.dumps(body, ensure_ascii=False).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json", "X-Internal-Token": os.environ.get("UXT_INTERNAL_TOKEN", "")})
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=timeout) as r:      # 內部網路，不走代理
            return json.loads(r.read(MAX_BODY))
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read(100_000))["error"]
            raise TesterError(err["code"], PLAIN.get(err["code"], "內測執行器無法完成這個動作，請再試一次")) from None
        except (ValueError, KeyError, TypeError):
            raise TesterError("internal_error", "內測執行器發生問題，請再試一次") from None
    except (OSError, ValueError):
        raise OFFLINE from None


def target(p: dict, version: int, start_path: str = "/") -> dict:
    """受測版本在內部網路的位置。上傳的網站要等獨立預覽伺服器做好（契約 §3.4），在那之前開不了。"""
    if p["mode"] == "1to100":
        raise TesterError("upload_preview_missing", "上傳的檔案目前還不能開啟來測試")
    base = os.environ.get("UXT_PREVIEW_URL", "").rstrip("/")
    if not base:
        raise OFFLINE
    a = db.get_artifact(p["id"], "poc_build", version) or {}
    folder = (a.get("preview_url") or "").rstrip("/").rsplit("/", 1)[-1] or f"v{version}"
    prefix = f"/preview/{p['id']}/{folder}/"
    return {"startUrl": f"{base}{prefix}" + (f"#{start_path}" if start_path != "/" else ""), "allowedOrigins": [base], "pathPrefix": prefix}


def current_version(p: dict) -> int:
    """目前要測的版本；還沒有就是 0。"""
    if p["mode"] == "1to100":
        return uploads.latest(p["id"]) or 0
    return (db.current_artifact(p["id"], "poc_build") or {}).get("version") or 0


def observe(p: dict, version: int, device: Device = "desktop") -> tuple[dict, Optional[Image], bool]:
    """（畫面觀察, 截圖, 要不要先登入）。"""
    v = VIEWPORTS[device]
    r = call("POST", "/internal/observe", {"target": target(p, version), "viewport": {"width": v.width, "height": v.height, "deviceScaleFactor": 1}})
    login = (r.get("access") or {}).get("status") == "login_required"
    shot = r.get("screenshot")
    return r.get("observation") or {}, Image(id="start", data=base64.b64decode(shot["data"])) if shot else None, login
