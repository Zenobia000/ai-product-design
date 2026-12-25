"""上傳的介面檔案：檢查、解壓、保存。上傳內容一律視為不可信（契約 §2.1）。

原則：先在記憶體裡檢查完，全部合格才寫檔；有任何一項不合格就整包拒收，不挑好的留下。
"""
from __future__ import annotations

import base64
import binascii
import errno
import io
import logging
import os
import re
import shutil
import stat
import tempfile
import threading
import zipfile
import zlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from . import db

EXTENSIONS = (".html", ".zip")
MAX_UPLOAD_BYTES = 20_000_000
MAX_FILE_BYTES = 25_000_000             # 解壓後的單檔
MAX_UNPACKED_BYTES = 100_000_000        # 解壓後的總量
MAX_FILES = 2000                        # 與 tester 相同
MAX_DEPTH = 32                          # 路徑層數；深層路徑的每一層都要記下來，會放大記憶體用量
MAX_PATH = 240                          # Windows 路徑總長約 260
MIN_FREE_BYTES = 1_000_000_000          # 存檔後磁碟至少要剩這麼多
MAX_PARALLEL = 2                        # 同時解壓的份數；每份最多佔用約 100 MB
MAX_FOLDERS = 5000                      # 建資料夾比寫檔慢；少量檔案配很深的路徑可以變出好幾萬個
MAX_WAITING = 4                         # 等處理名額的份數；每份等待都佔住一個執行緒，太多會拖慢其他請求
SLOT_WAIT = 20.0                        # 最多等幾秒
MAX_ENTRIES = 20_000                    # 含資料夾與會略過的項目
MAX_BODY_BYTES = MAX_UPLOAD_BYTES * 4 // 3 + 100_000
ARTIFACT = "site_version"
_SKIP = {"__macosx", ".git", "node_modules"}
_SKIP_FILES = {".ds_store", "thumbs.db"}
_DEVICE = re.compile(r"^(con|prn|aux|nul|conin\$|conout\$|com[0-9¹²³]|lpt[0-9¹²³])(\.|$)", re.I)   # Windows 會當成裝置
_BAD_CHAR = re.compile(r'[\\:*?"<>|\x00-\x1f\x7f]')
_lock = threading.Lock()
_slots = threading.BoundedSemaphore(MAX_PARALLEL)
_line = threading.BoundedSemaphore(MAX_PARALLEL + MAX_WAITING)
log = logging.getLogger(__name__)


class UploadError(ValueError):
    """code 對應 routers/common.py 的 CODES。"""
    def __init__(self, code: str, **extra: Any) -> None:
        super().__init__(code)
        self.code, self.extra = code, extra


@dataclass(frozen=True)
class Site:
    files: dict[str, bytes]
    entry: str


def root() -> Path:
    return Path(os.environ.get("UPLOADS_DIR") or Path(db.db_path()).parent / "uploads")


def version_dir(pid: str, version: int) -> Path:
    return root() / pid / f"v{int(version)}"


def accept(pid_for, name: str, data: str) -> tuple[str, dict]:
    """檢查並保存；pid_for() 在檔案合格之後才呼叫，所以不合格不會留下空專案。同時處理的份數有上限，少數幾份可以排隊，其餘請使用者稍後再試。"""
    if not _line.acquire(blocking=False):
        raise UploadError("upload_busy")
    try:
        if not _slots.acquire(timeout=SLOT_WAIT):
            raise UploadError("upload_busy")
        try:
            site = read(name, decode(data))
            pid = pid_for()
            saved = save(pid, site)
            from .testing import site_support          # site_support → tester → uploads，所以在這裡才載入
            site_support.check_later(pid, saved["version"])
            return pid, saved
        finally:
            _slots.release()
    finally:
        _line.release()


# ---------------------------------------------------------------- 檢查
def decode(data: str) -> bytes:
    raw = data.partition(",")[2] if data.startswith("data:") else data
    if len(raw) > MAX_BODY_BYTES:
        raise UploadError("upload_too_large", max_bytes=MAX_UPLOAD_BYTES)
    try:
        out = base64.b64decode(raw, validate=True)
    except (binascii.Error, ValueError):
        raise UploadError("upload_bad_format") from None
    if len(out) > MAX_UPLOAD_BYTES:
        raise UploadError("upload_too_large", max_bytes=MAX_UPLOAD_BYTES)
    if not out:
        raise UploadError("upload_bad_format")
    return out


def read(name: str, data: bytes) -> Site:
    """檢查並讀出全部檔案，不寫任何東西。"""
    if name.lower().endswith(".html"):
        if data.startswith(b"PK\x03\x04") or b"\x00" in data[:4096]:
            raise UploadError("upload_bad_format")
        return Site({"index.html": data}, "index.html")
    if not name.lower().endswith(".zip"):
        raise UploadError("upload_bad_format")
    files = _strip_top(_unzip(data))
    return Site(files, _entry(files))


def _name(info: zipfile.ZipInfo) -> str:
    """沒標 UTF-8 的檔名，zipfile 會用 cp437 解讀；中文 Windows 壓的檔其實是 cp950。安全檢查一律在還原之後做。
    用 orig_filename：filename 會在 NUL 處截斷，看不出原本的內容。"""
    name = info.orig_filename
    if info.flag_bits & 0x800:
        return name
    raw = name.encode("cp437", "surrogateescape")
    for enc in ("utf-8", "cp950"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return name


def _check_path(name: str) -> list[str]:
    parts = name.removesuffix("/").split("/")
    if len(name) > MAX_PATH or len(parts) > MAX_DEPTH or any(
            p in ("", ".", "..") or _BAD_CHAR.search(p) or p[-1] in ". " or _DEVICE.match(p) or len(p.encode("utf-8", "surrogatepass")) > 200
            or any(0xD800 <= ord(c) <= 0xDFFF for c in p) for p in parts):
        raise UploadError("upload_unsafe_path")
    return parts


def _unzip(data: bytes) -> dict[str, bytes]:
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
        infos = z.infolist()
    except (zipfile.BadZipFile, ValueError, OSError, NotImplementedError):
        raise UploadError("upload_bad_format") from None
    if len(infos) > MAX_ENTRIES:
        raise UploadError("upload_too_many_files")
    files: dict[str, bytes] = {}
    seen: set[str] = set()
    folders: set[str] = set()
    left = MAX_UNPACKED_BYTES
    for info in infos:
        name = _name(info)
        parts = _check_path(name)                       # 會略過的項目也要檢查，不讓不安全的包混過去
        kind = stat.S_IFMT(info.external_attr >> 16)
        if kind not in (0, stat.S_IFREG, stat.S_IFDIR):         # 符號連結、裝置檔、管線
            raise UploadError("upload_unsafe_path")
        if name.endswith("/") or kind == stat.S_IFDIR:
            folders.add("/".join(parts).casefold())
            if len(folders) > MAX_FOLDERS:
                raise UploadError("upload_too_many_files")
            continue
        key = "/".join(parts).casefold()
        if key in seen:                                 # 只差大小寫也算重複：在不分大小寫的系統上會互相覆蓋
            raise UploadError("upload_unsafe_path")
        seen.add(key)
        if any(p.lower() in _SKIP for p in parts[:-1]) or parts[-1].lower() in _SKIP_FILES or parts[-1].startswith("._"):
            continue
        if len(files) >= MAX_FILES:
            raise UploadError("upload_too_many_files")
        folders.update("/".join(parts[:i]).casefold() for i in range(1, len(parts)))      # 只記會留下的檔案，而且在檔案數檢查之後
        if len(folders) > MAX_FOLDERS:
            raise UploadError("upload_too_many_files")
        if info.flag_bits & 0x1 or info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):   # 加密或少見的壓縮法
            raise UploadError("upload_bad_format")
        cap = min(MAX_FILE_BYTES, left)
        try:
            with z.open(info) as f:                     # 以實際讀到的量為準，不信任標頭宣稱的大小
                body = f.read(cap + 1)
        except (zipfile.BadZipFile, zlib.error, EOFError, OSError, RuntimeError, NotImplementedError, ValueError):
            raise UploadError("upload_bad_format") from None
        if len(body) > cap:
            raise UploadError("upload_too_many_files")
        left -= len(body)
        files["/".join(parts)] = body
    if seen & folders:                                  # 同一個名稱又是檔案又是資料夾
        raise UploadError("upload_unsafe_path")
    return files


def _strip_top(files: dict[str, bytes]) -> dict[str, bytes]:
    """整包只有一個最上層資料夾時去掉它：網站要放在根路徑，/assets/… 才讀得到。"""
    while files and all("/" in n for n in files) and len({n.split("/", 1)[0] for n in files}) == 1:
        files = {n.split("/", 1)[1]: b for n, b in files.items()}
    return files


def _entry(files: dict[str, bytes]) -> str:
    pages = [n for n in files if n.lower().endswith((".html", ".htm"))]
    homes = [n for n in pages if n.rsplit("/", 1)[-1].lower() in ("index.html", "index.htm")]
    if homes:
        return min(homes, key=lambda n: (n.count("/"), n))
    if len(pages) == 1:
        return pages[0]
    raise UploadError("upload_no_entry_html", candidates=sorted(pages)[:20])


# ---------------------------------------------------------------- 保存
def unpack(data: bytes) -> dict[str, bytes]:
    """同樣的檢查，但不去掉最上層資料夾，也不重新找首頁：內容來自已經收下的版本。"""
    if len(data) > MAX_UNPACKED_BYTES:
        raise UploadError("upload_too_large", max_bytes=MAX_UNPACKED_BYTES)
    return _unzip(data)


def save(pid: str, site: Site, revision_id: str = "") -> dict:
    """存成下一版。先寫到暫存資料夾再改名，所以不會出現寫到一半的版本；失敗時不留紀錄也不留檔案。"""
    base = root() / pid
    base.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(base).free < MIN_FREE_BYTES + sum(map(len, site.files.values())):
        raise UploadError("storage_full")
    tmp = Path(tempfile.mkdtemp(prefix=".tmp-", dir=base))
    try:
        for name, body in site.files.items():
            target = tmp / name
            if tmp.resolve() not in target.resolve().parents:       # 前面已檢查過；這是最後一道
                raise UploadError("upload_unsafe_path")
            target.parent.mkdir(parents=True, exist_ok=True)
            with open(target, "xb") as f:                           # x：不覆寫、不跟隨既有連結
                f.write(body)
        tmp.chmod(0o755)
        with _lock:                                                 # 後端是單一行程
            final = version_dir(pid, latest(pid) + 1)
            shutil.rmtree(final, ignore_errors=True)                # 上次當機留下、沒有紀錄的資料夾
            os.replace(tmp, final)
            try:
                return db.save_artifact(pid, ARTIFACT, {"entry": site.entry, "file_count": len(site.files), "bytes": sum(map(len, site.files.values())), "revision_id": revision_id},
                                        "ai" if revision_id else "user", unless_closed=True)
            except Exception:
                shutil.rmtree(final, ignore_errors=True)
                raise
    except OSError as e:
        log.warning("upload save failed: project=%s %s errno=%s", pid, type(e).__name__, errno.errorcode.get(e.errno or 0, e.errno))      # 下面會換成給使用者看的代碼；不記檔名
        if e.errno in (errno.ENOSPC, errno.EDQUOT):
            raise UploadError("storage_full") from None
        if e.errno in (errno.ENAMETOOLONG, errno.EEXIST, errno.ENOENT, errno.ENOTDIR, errno.EISDIR, errno.EINVAL, errno.EILSEQ):
            raise UploadError("upload_unsafe_path") from None      # 這台電腦存不下的名稱：路徑太長、Windows 短檔名相撞
        raise
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def latest(pid: str) -> int:
    return (db.get_artifact(pid, ARTIFACT) or {}).get("version", 0)


def delete(pid: str) -> None:
    shutil.rmtree(root() / pid, ignore_errors=True)
