"""上傳的版本 AI 能不能直接改：問內測執行器（契約 §3.1 files/inspect），結果按版本存。"""
from __future__ import annotations

import base64
import io
import logging
import threading
import zipfile
from typing import Optional

from .. import db, uploads
from . import tester

ARTIFACT = "source_support"
REASONS = {
    "framework_source": "你上傳的是框架原始碼，AI 不能直接改。可以依方案自行修改後重新上傳。",
    "bundled_output": "你上傳的是編譯後的檔案，AI 不能直接改。可以依方案自行修改後重新上傳。",
}
OTHER = "這份檔案 AI 不能直接改。可以依方案自行修改後重新上傳。"
log = logging.getLogger(__name__)


def of(pid: str, version: int) -> Optional[dict]:
    """{editable, reason_code, reason}；還沒判斷回 None。"""
    for row in reversed(db.list_artifact_rows(pid)):
        if row["type"] == ARTIFACT:
            a = db.get_artifact(pid, ARTIFACT, row["version"]) or {}
            if a.get("site_version") == version:
                return {k: a.get(k) for k in ("editable", "reason_code", "reason")}
    return None


def pack(pid: str, version: int) -> str:
    """這一版的全部檔案，base64 的 zip。"""
    folder, packed = uploads.version_dir(pid, version), io.BytesIO()
    with zipfile.ZipFile(packed, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(folder.rglob("*")):
            if f.is_file() and not f.is_symlink():
                z.write(f, f.relative_to(folder).as_posix())
    return base64.b64encode(packed.getvalue()).decode()


def check(pid: str, version: int) -> Optional[dict]:
    """判斷並存起來，可以重做。執行器沒開或回不出結果就回 None，不存。"""
    site = db.get_artifact(pid, uploads.ARTIFACT, version)
    if not site:
        return None
    try:
        support = tester.call("POST", "/internal/files/inspect",
                              {"archive": pack(pid, version), "entryHtml": site["entry"]})["support"]
        status, reasons = support["status"], support["reasons"]
    except (tester.TesterError, OSError, KeyError, TypeError) as e:
        log.warning("source inspection unavailable: project=%s version=%s %s", pid, version, type(e).__name__)
        return None
    code = None if status == "supported" else next((r for r in reasons if r in REASONS), reasons[0] if reasons else None)
    out = {"editable": status == "supported", "reason_code": code, "reason": None if status == "supported" else REASONS.get(code, OTHER)}
    try:
        db.save_artifact(pid, ARTIFACT, {"site_version": version, **out}, "system", unless_closed=True)
    except db.ProjectClosed:
        pass
    return out


def check_later(pid: str, version: int) -> None:
    """上傳不等判斷結果。"""
    if tester.configured():
        threading.Thread(target=check, args=(pid, version), daemon=True).start()
