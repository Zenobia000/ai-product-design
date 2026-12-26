"""backend → 內測執行器（契約 §3.1）。只有這個檔知道執行器在哪、怎麼驗證。"""
from __future__ import annotations

import base64
import http.client
import json
import os
import socket
import threading
import urllib.error
import urllib.request
from urllib.parse import quote, urlsplit
from uuid import uuid4
from typing import Any, Optional

from .. import db, test_grants, uploads
from ..site_preview import host_label
from . import ai
from .ai import Image
from .schemas import VIEWPORTS, Device

MAX_BODY = 40_000_000


class TesterError(RuntimeError):
    """code 沿用內部 API 的錯誤碼；訊息可以直接給使用者看。"""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code, self.message = code, message


PLAIN = {"site_unreachable": "打不開受測的頁面，請確認這一版的原型可以正常開啟", "browser_crashed": "測試用的瀏覽器中途關閉，請再試一次",
         "run_already_active": "上一輪還沒完全停下，請等幾秒再試。一直這樣的話，請重新啟動內測執行器",
         "result_too_large": "這一輪的紀錄太大，取不回報告。請減少人設或任務後再測一次"}
TOO_LARGE_SITE = "這個網站太大，無法自動修改，重試也不會成功。請自行改好後上傳新版本"
OFFLINE = TesterError("tester_unavailable", "內測執行器沒有啟動，請先啟動它再試一次")
SLOW = TesterError("tester_unavailable", "內測執行器回應太慢，這次沒有等到結果，請再試一次")


def fake() -> bool:
    """沒接執行器、AI 也是假的：用程式裡的假執行器。真 AI 一定要有執行器，不可以拿假畫面當測試結果。"""
    return not configured() and not ai.get("decide")[1]


def available() -> None:
    if not configured() and not fake():
        raise OFFLINE


def configured() -> bool:
    return bool(os.environ.get("UXT_TESTER_URL"))


def _fake(*args: Any) -> Any:
    from . import fake_tester
    try:
        return fake_tester.call(*args)
    except fake_tester.NotFound:
        raise TesterError("not_found", "執行器沒有這一筆") from None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """轉址會把 token 帶到別的網址；一律當成錯誤。"""

    def redirect_request(self, *a: Any) -> None:
        return None


class _Whole(urllib.request.HTTPHandler):
    """urllib 的逾時只管每一次讀取；一次回一個位元組就能一直拖。這裡另外限制整個請求的時間，到了就切斷連線。"""

    def __init__(self) -> None:
        super().__init__()
        self.sock: Optional[socket.socket] = None
        self.late = False

    def http_open(self, req: Any) -> Any:
        me = self

        class Conn(http.client.HTTPConnection):
            def connect(self) -> None:
                super().connect()
                me.sock = self.sock
                if me.late:
                    me.cut()
        return self.do_open(Conn, req)

    def cut(self) -> None:
        self.late = True
        try:
            if self.sock:
                self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:                        # 已經關了
            pass


def call(method: str, path: str, body: Optional[dict] = None, timeout: float = 120, raw: bool = False) -> Any:
    """timeout 是整個請求的總時間。"""
    available()
    if fake():
        return _fake(method, path, body)
    req = urllib.request.Request(os.environ["UXT_TESTER_URL"].rstrip("/") + path, method=method,
                                 data=json.dumps(body, ensure_ascii=False).encode() if body is not None else None,
                                 headers={**({"Content-Type": "application/json"} if body is not None else {}), "X-Internal-Token": os.environ.get("UXT_INTERNAL_TOKEN", "")})
    whole = _Whole()
    timer = threading.Timer(timeout, whole.cut)
    timer.daemon = True
    timer.start()
    try:
        with urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect(), whole).open(req, timeout=timeout) as r:      # 內部網路，不走代理
            data = r.read(MAX_BODY + 1)
            if whole.late:
                raise SLOW
            if len(data) > MAX_BODY:            # 沒讀完的 JSON 不可以當成執行器沒開
                raise TesterError("result_too_large", PLAIN["result_too_large"])
            return data if raw else json.loads(data)
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read(100_000))["error"]
            raise TesterError(err["code"], PLAIN.get(err["code"], "內測執行器無法完成這個動作，請再試一次")) from None
        except (ValueError, KeyError, TypeError):
            raise TesterError("internal_error", "內測執行器發生問題，請再試一次") from None
    except (OSError, ValueError, http.client.HTTPException) as e:
        slow = whole.late or isinstance(e, TimeoutError) or isinstance(getattr(e, "reason", None), TimeoutError)
        raise (SLOW if slow else OFFLINE) from None
    finally:
        timer.cancel()


def waiting_trial(p: dict) -> Optional[dict]:
    """專案現在就停在這張試用卡。只看卡片狀態不夠：退回前面步驟、或改從別的版本出發後，舊卡仍是 pending。"""
    cid = (p["waiting_for"] or {}).get("checkpoint_id") if p["status"] == "waiting" else None
    cp = db.get_checkpoint(cid) if cid else None
    return cp if cp and cp["kind"] == "trial" and cp["status"] == "pending" and not cp["superseded"] else None


def testable(p: dict, version: int) -> bool:
    """這一版存在，而且現在可以測：0→1 要停在試用關卡。"""
    if p["mode"] == "1to100":
        return 0 < version <= current_version(p)
    return bool(waiting_trial(p)) and db.get_artifact(p["id"], "poc_build", version) is not None


def target(p: dict, version: int, start_path: str = "/") -> dict:
    """受測版本在內部網路的位置。原型與上傳的網站同一個預覽伺服器、同一個埠，依主機名稱分開（契約 §3.4）；一律是我們自己的預覽，所以 network 固定是 preview；UXT_SITE_URL 只在上傳網站另外架時才設。"""
    if fake():
        return {"network": "preview", "startUrl": f"http://preview.invalid/{start_path.lstrip('/')}", "allowedOrigins": ["http://preview.invalid"], "pathPrefix": "/"}
    if p["mode"] == "1to100":
        site, a = (os.environ.get("UXT_SITE_URL") or os.environ.get("UXT_PREVIEW_URL") or "").rstrip("/"), db.get_artifact(p["id"], uploads.ARTIFACT, version)
        if "{host}" not in site or not a:
            raise TesterError("upload_preview_missing", "上傳的檔案目前還不能開啟來測試")
        site = site.replace("{host}", f"{p['id']}-v{version}")
        page = start_path.lstrip("/") or ("" if a["entry"] == "index.html" else quote(a["entry"]))
        return {"network": "preview", "startUrl": f"{site}/{page}", "allowedOrigins": [site], "pathPrefix": "/"}
    base = os.environ.get("UXT_PREVIEW_URL", "").rstrip("/")
    if "{host}" not in base:                  # 每個版本要有自己的來源；路徑前綴不能當成專案之間的隔離
        raise OFFLINE
    a = db.get_artifact(p["id"], "poc_build", version) or {}
    folder = (a.get("preview_url") or "").rstrip("/").rsplit("/", 1)[-1] or f"v{version}"
    base, prefix = base.replace("{host}", f"{p['id']}-{folder}"), f"/preview/{p['id']}/{folder}/"
    return {"network": "preview", "startUrl": f"{base}{prefix}" + (f"#{start_path}" if start_path != "/" else ""), "allowedOrigins": [base], "pathPrefix": prefix}


def current_version(p: dict) -> int:
    """目前要測的版本；還沒有就是 0。"""
    if p["mode"] == "1to100":
        return uploads.latest(p["id"]) or 0
    return (db.current_artifact(p["id"], "poc_build") or {}).get("version") or 0


def preview_label(start_url: str) -> str:
    """內測埠登記用的版本名稱：網址主機名稱的 `<專案>-v<N>`。"""
    return host_label(urlsplit(start_url).netloc) or (urlsplit(start_url).hostname or "")


def observe(p: dict, version: int, device: Device = "desktop") -> tuple[dict, Optional[Image], bool]:
    """（畫面觀察, 截圖, 要不要先登入）。"""
    v = VIEWPORTS[device]
    t = target(p, version)
    with test_grants.held(f"observe:{uuid4().hex}", preview_label(t["startUrl"])):
        r = call("POST", "/internal/observe", {"target": t, "viewport": {"width": v.width, "height": v.height, "deviceScaleFactor": 1}})
    login = (r.get("access") or {}).get("status") == "login_required"
    shot = r.get("screenshot")
    return r.get("observation") or {}, Image(id="start", data=base64.b64decode(shot["data"])) if shot else None, login


def fetch(path: str, limit: int, timeout: float = 60) -> bytes:
    """不是 JSON 的回應（截圖）。"""
    return call("GET", path, timeout=timeout, raw=True)[:limit]