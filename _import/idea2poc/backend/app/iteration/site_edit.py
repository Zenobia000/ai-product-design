"""上傳的靜態網站：AI 出修改、執行器在隔離的瀏覽器裡套用與檢查、通過才存成新的一版（契約 §3.1 files/apply）。原本的版本不會被改。"""
from __future__ import annotations

import base64
import logging
import re
from pathlib import Path
from typing import Optional

from .. import db, uploads
from ..testing import ai, shots, site_support, tester

EDITABLE = (".html", ".htm", ".css", ".js", ".mjs")
MAX_SOURCE = 600_000                # 一次交給 AI 的原始碼總字數
TRIES = 2
BOM = b"\xef\xbb\xbf"
UNKNOWN = {"editable": False, "reason_code": "not_checked", "reason": "還沒能判斷這份檔案能不能自動修改，請確認內測執行器已啟動，再重新產生方案"}
log = logging.getLogger(__name__)


class EditFailed(RuntimeError):
    """可以直接給使用者看的原因。"""


def support(pid: str, version: int) -> dict:
    return site_support.of(pid, version) or site_support.check(pid, version) or UNKNOWN


def sources(pid: str, version: int) -> list[dict]:
    """AI 能改的文字檔。讀不成文字或加起來太大的不給，也就不會被改。"""
    folder, out, left = uploads.version_dir(pid, version), [], MAX_SOURCE
    for f in sorted(folder.rglob("*"), key=lambda f: (f.suffix.lower() not in (".html", ".htm"), f.as_posix())):
        if f.is_file() and not f.is_symlink() and f.suffix.lower() in EDITABLE and f.stat().st_size <= left:
            try:
                text = f.read_bytes().decode("utf-8")
            except UnicodeDecodeError:
                continue
            out.append({"path": f.relative_to(folder).as_posix(), "content": text})
            left -= len(text.encode())
    return out


def edit(p: dict, r: dict, stage) -> dict:
    """回傳要記在改版紀錄的內容。stage(name)：目前做到哪裡。"""
    pid, d = p["id"], r["data"]
    base = d["base_version"]
    site, files = db.get_artifact(pid, uploads.ARTIFACT, base), sources(pid, base)
    if not site or not files:
        raise EditFailed("這一版沒有 AI 能改的檔案，請改好後上傳新版本")
    names = [f["path"] for f in files]
    items = [{"planItemId": f"pit_{n}", "issueIds": c["issue_ids"], "purpose": c["text"], "files": names, "approach": d.get("summary") or c["text"], "expectedEffect": d.get("expected_effect") or c["text"]}
             for n, c in enumerate(d["changes"], 1)]
    problem, edits, archive = "", [], site_support.pack(pid, base)
    for _ in range(TRIES):
        stage("editing")
        edits = ai.call("edits", pid, ai.EditsIn(plan_items=items, source_files=files, note=d.get("note") or "", problem=problem, previous_edits=edits)).edits
        allowed = {(i["planItemId"], f) for i in items for f in i["files"]}
        if any((e["planItemId"], e["path"]) not in allowed for e in edits):      # 執行器看不到計畫，所以在這裡核對
            raise EditFailed("AI 想改方案以外的檔案，已停止，沒有產生新版本")
        stage("checking")
        try:
            done = tester.call("POST", "/internal/files/apply", {"archive": archive, "entryHtml": site["entry"], "edits": edits}, timeout=600)
        except tester.TesterError as e:
            if e.code == "result_too_large":
                raise EditFailed(tester.TOO_LARGE_SITE) from None
            raise
        if done["status"] == "ready":
            return _save(pid, r["id"], site["entry"], archive, edits, done, stage, d.get("unverified") or [])
        problem = "\n".join(c["message"] for c in done["checks"] if c["status"] == "failed") or "修改後的檢查沒有通過"
    for i in items:
        problem = problem.replace(i["planItemId"], i["purpose"])
    raise EditFailed(f"修改後的檢查沒有通過，沒有產生新版本：{problem[:400]}")


def _expected(archive: str, edits: list[dict]) -> dict[str, bytes]:
    """原檔照核准的 edits 改完應有的內容。規則和執行器相同：整份用 Windows 換行的檔案，比對時當成一般換行。"""
    files = uploads.unpack(base64.b64decode(archive))
    for path in {e["path"] for e in edits}:
        text = files[path].decode("utf-8-sig")
        crlf = "\r\n" in text and not re.search(r"(?<!\r)\n", text)
        if crlf:
            text = text.replace("\r\n", "\n")
        for e in (e for e in edits if e["path"] == path):
            old, new = ((t.replace("\r\n", "\n") if crlf else t) for t in (e["oldText"], e["newText"]))
            if not old or text.count(old) != 1:
                raise ValueError("edit does not apply once")
            text = text.replace(old, new)
        files[path] = (text.replace("\n", "\r\n") if crlf else text).encode()
    return files


def _pictures(done: dict) -> list[tuple[str, dict[str, Optional[bytes]]]]:
    """（頁面, 前後圖）。格式不對就丟例外；圖不能用只是沒有圖。"""
    out = []
    for c in done["comparisons"]:
        if not isinstance(c["pagePath"], str):
            raise TypeError("pagePath")
        out.append((c["pagePath"], {k: _image(c[k]) for k in ("before", "after")}))
    return out


def _image(image: Optional[dict]) -> Optional[bytes]:
    data = base64.b64decode(image["data"], validate=True) if image else b""
    return data if shots.is_png(data) else None


def _save(pid: str, rid: str, entry: str, archive: str, edits: list[dict], done: dict, stage, known: list[str]) -> dict:
    stage("capturing")
    try:                                        # 執行器會開別人寫的網頁，回來的東西全部驗完才存：存了就是新版，之後不可以再失敗
        files, want = uploads.unpack(base64.b64decode(done["archive"], validate=True)), _expected(archive, edits)
        if entry not in files:
            raise uploads.UploadError("upload_no_entry_html")
        changed = {e["path"] for e in edits}
        if files.keys() != want.keys() or any((b.removeprefix(BOM) if n in changed else b) != want[n] for n, b in files.items()):
            raise ValueError("returned site is not the original plus the approved edits")
        pictures = _pictures(done)
        saved = uploads.save(pid, uploads.Site(files, entry), revision_id=rid)
    except (uploads.UploadError, ValueError, KeyError, TypeError) as e:
        log.warning("edited site rejected: project=%s %s", pid, type(e).__name__)
        raise EditFailed("修改後的檔案不能使用，沒有產生新版本") from None
    out = []
    for n, (page, images) in enumerate(pictures, 1):
        urls = {k: keep(pid, rid, f"{n}-{k}", b) for k, b in images.items()}
        out.append({"page": page, "before_url": urls["before"], "after_url": urls["after"]})
    site_support.check_later(pid, saved["version"])
    return {"to_version": saved["version"], "comparisons": out,
            **({"unverified": [*known, "前後對照圖太大，沒有保留，請自行比較兩個版本"]} if done.get("imagesOmitted") else {})}


def keep(pid: str, rid: str, name: str, data: Optional[bytes]) -> Optional[str]:
    """存一張前後對照圖；回傳網址。存不了就沒有圖，新版仍然有效。"""
    f = path(pid, rid, name)
    if not f or not data:
        return None
    try:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    except OSError:
        log.exception("前後對照圖沒有存成：%s", rid)
        return None
    return f"/api/projects/{pid}/iteration/revisions/{rid}/{name}.png"


def path(pid: str, rid: str, name: str) -> Optional[Path]:
    """和內測截圖放在同一個專案資料夾，刪除專案時一起刪。"""
    return shots.revision_file(pid, rid, name)
