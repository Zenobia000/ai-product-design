"""專案匯出／匯入（Demo 保險）：把跑完的專案打成單一 .i2p.zip，可在另一台機器乾淨匯入重播。

  python -m backend.app.bundle export <project_id> -o out.i2p.zip [--no-graph]
  python -m backend.app.bundle import a.i2p.zip [b.i2p.zip …] [--force | --new-id]
  python -m backend.app.bundle list

安全：匯入把 zip 視為不可信輸入——拒收絕對路徑／.. ／反斜線／symlink 項目、限制項目數與解壓總量、
每個檔案 sha256 必須與 manifest 一致（不符整包拒收）、manifest 外的多餘檔案整包拒收。
匯出不帶任何機密：不含環境變數／.env；llm_usage 只留 token、耗時、成本；打包後掃描疑似金鑰，命中就中止。
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import logging
import os
import re
import shutil
import sqlite3
import stat
import sys
import uuid
import zipfile
from contextlib import nullcontext
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, ContextManager, Optional

from shared.schemas import SCHEMA_VERSION

from . import budget, db, files, images, snapshots, untrusted, uploads, validation

log = logging.getLogger(__name__)
FORMAT = "idea2poc-bundle"
FORMAT_VERSION = 1
MAX_UNPACKED_BYTES = int(os.environ.get("IDEA2POC_BUNDLE_MAX_BYTES", 50 * 1024 * 1024))
MAX_FILES = 5000
PRJ_ID = re.compile(r"prj_[A-Za-z0-9_-]{1,60}")
DEMO_SHA256 = {      # 隨附的示範專案；換檔案時要一起改
    "d6daee48c294146955ed7e19d3d3883fede6e6258cacc0a24a6b7350c1ecda5e": "textbook.i2p.zip",
}
IMPORT_OFF = "匯入功能沒有開啟，目前只能載入隨附的示範專案"
CP_ID = re.compile(r"cp_[A-Za-z0-9]{1,40}")
BUSY = "這個專案正在執行，請等它停下來再匯入"
SAFE_ID = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")
TABLES = ("messages", "artifacts", "tasks", "checkpoints", "llm_usage", "events")
SKIP_DIRS = {"node_modules", ".git"}
SECRET_PATTERNS = [re.compile(p) for p in (
    r"sk-[A-Za-z0-9_\-]{20,}", r"AIza[0-9A-Za-z_\-]{30,}", r"gh[pousr]_[A-Za-z0-9]{30,}",
    r"AKIA[0-9A-Z]{16}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"xox[baprs]-[A-Za-z0-9-]{10,}")]
BINARY_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".woff", ".woff2", ".ttf"}
LG_COLUMNS = {
    "checkpoints": ["thread_id", "checkpoint_ns", "checkpoint_id", "parent_checkpoint_id", "type", "checkpoint", "metadata"],
    "writes": ["thread_id", "checkpoint_ns", "checkpoint_id", "task_id", "idx", "channel", "type", "value"],
}


class BundleError(ValueError):
    pass


class ProjectBusy(BundleError):
    """同編號的專案正在執行，現在覆蓋會被舊工作污染。"""


def import_on() -> bool:
    """打開之前還有待辦（契約 §6）：匯入的內容是別人寫的，還有沒檢查到的地方。"""
    return os.environ.get("IDEA2POC_ALLOW_IMPORT") == "1"


def check_allowed(data: bytes) -> None:
    if not import_on() and hashlib.sha256(data).hexdigest() not in DEMO_SHA256:
        raise BundleError(IMPORT_OFF)


def versions_dir() -> Path:
    return Path(os.environ.get("POC_VERSIONS_DIR") or Path(__file__).resolve().parents[2] / "poc-runtime" / "versions")


def preview_base() -> str:
    """舊式位址：預覽伺服器會把它轉到版本自己的主機名稱。只用在改寫匯入內容裡的舊網址。"""
    return f"http://127.0.0.1:{os.environ.get('POC_PREVIEW_PORT', '4173')}"


def preview_url(pid: str, version: str) -> str:
    runtime = str(Path(__file__).resolve().parents[2] / "poc-runtime")
    if runtime not in sys.path:
        sys.path.insert(0, runtime)
    from pocrt.paths import preview_origin
    return f"{preview_origin(pid, version)}/preview/{pid}/{version}/"


def langgraph_db() -> str:
    return db.db_path() + ".langgraph"


def safe_id(pid: str) -> str:
    if not SAFE_ID.match(pid) or pid in (".", ".."):
        raise BundleError(f"unsafe project id: {pid!r}")
    return pid


# ================================================================ 匯出
def _jsonl(rows: list[dict]) -> bytes:
    return "".join(json.dumps(r, ensure_ascii=False, default=str) + "\n" for r in rows).encode("utf-8")


def _table(pid: str, table: str) -> list[dict]:
    with db.conn() as c:
        rows = [dict(r) for r in c.execute(f"SELECT * FROM {table} WHERE project_id=? ORDER BY id" if table != "checkpoints"
                                           else "SELECT * FROM checkpoints WHERE project_id=? ORDER BY created_at", (pid,))]
    if table == "llm_usage":                      # 只留 token／耗時／成本，不留錯誤文字
        for r in rows:
            r["error"] = ""
    return rows


def _graph_rows(pid: str) -> dict[str, list[dict]]:
    path = langgraph_db()
    out: dict[str, list[dict]] = {"checkpoints": [], "writes": []}
    if not Path(path).exists():
        return out
    c = sqlite3.connect(path, timeout=30)
    c.row_factory = sqlite3.Row
    try:
        for t, cols in LG_COLUMNS.items():
            try:
                for r in c.execute(f"SELECT {','.join(cols)} FROM {t} WHERE thread_id=?", (pid,)):
                    out[t].append({k: (base64.b64encode(v).decode() if isinstance(v, (bytes, bytearray)) else v)
                                   for k, v in dict(r).items()} | {"__blobs": [k for k, v in dict(r).items() if isinstance(v, (bytes, bytearray))]})
            except sqlite3.OperationalError:
                pass
    finally:
        c.close()
    return out


def _walk(root: Path):
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not (Path(dirpath) / d).is_symlink()]
        for f in filenames:
            p = Path(dirpath) / f
            if p.is_symlink() or not p.is_file():
                continue
            yield p


def scan_secrets(members: dict[str, bytes]) -> list[str]:
    hits = []
    for name, data in members.items():
        if Path(name).suffix.lower() in BINARY_EXT:
            continue
        text = data.decode("utf-8", errors="ignore")
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                hits.append(f"{name}: {pat.pattern}")
    return hits


def export_project(pid: str, out: Optional[str] = None, with_graph: bool = True, with_attachments: bool = False) -> bytes:
    safe_id(pid)
    p = db.get_project(pid)
    if not p:
        raise BundleError(f"project {pid} not found")
    if p.get("mode") == "1to100":
        raise BundleError("上傳的專案目前不支援匯出專案包")
    if p["status"] == "running":
        raise BundleError("專案正在執行，請等它暫停後再匯出")
    members: dict[str, bytes] = {}
    members["db/project.json"] = json.dumps(p, ensure_ascii=False, default=str).encode()
    counts = {}
    adir = images.attach_dir() / pid
    for t in TABLES:
        rows = _table(pid, t)
        if t == "messages" and not with_attachments:      # 使用者貼的截圖可能有個資：預設不帶，訊息只留檔名等描述並標 omitted
            for r in rows:
                m = json.loads(r["meta"]) if isinstance(r.get("meta"), str) else (r.get("meta") or {})
                if m.get("images") or m.get("files") or m.get("urls"):
                    for key in ("images", "files", "urls"):     # 圖片、文件、網頁文字：只留描述，標 omitted，不留可取檔的網址／id
                        if m.get(key):
                            m[key] = [{k: v for k, v in i.items() if k not in ("url", "attach_url", "id") or (key == "urls" and k == "url")} | {"omitted": True} for i in m[key]]
                    r["meta"] = json.dumps(m, ensure_ascii=False)
        counts[t] = len(rows)
        members[f"db/{t}.jsonl"] = _jsonl(rows)
    pdir = versions_dir() / pid
    poc_versions = []
    if pdir.is_dir():
        for f in _walk(pdir):
            rel = f.relative_to(pdir).as_posix()
            members[f"poc/{rel}"] = f.read_bytes()
        poc_versions = sorted({m.split("/")[1] for m in members if m.startswith("poc/") and "/" in m[4:]})
    edir = files.base_dir() / pid
    if edir.is_dir():
        for f in _walk(edir):
            members[f"evidence/{f.relative_to(edir).as_posix()}"] = f.read_bytes()
    n_att = 0
    if with_attachments and adir.is_dir():
        for f in _walk(adir):
            members[f"attachments/{f.relative_to(adir).as_posix()}"] = f.read_bytes()
            n_att += 1
    if with_graph:
        g = _graph_rows(pid)
        for t, rows in g.items():
            members[f"graph/{t}.jsonl"] = _jsonl(rows)
    total = sum(len(v) for v in members.values())
    if total > MAX_UNPACKED_BYTES:
        raise BundleError(f"解壓後 {total} bytes 超過上限 {MAX_UNPACKED_BYTES}")
    hits = scan_secrets(members)
    if hits:
        raise BundleError("偵測到疑似金鑰，中止匯出：" + "；".join(hits[:5]))
    manifest = {"format": FORMAT, "format_version": FORMAT_VERSION, "schema_version": SCHEMA_VERSION,
                "exported_at": datetime.now(timezone.utc).isoformat(), "project_id": pid, "title": p["title"],
                "status": p["status"], "stage": p["stage"], "round": p["round"], "counts": counts,
                "poc_versions": poc_versions, "with_graph": with_graph,
                "attachments": "included" if with_attachments else "excluded", "attachment_count": n_att,   # 問答截圖：預設不帶（可能有個資）
                # 預錄方式：live＝真 LLM；mock＝LLM_MOCK 佔位檔（Demo 前必須全部是 live，demo_check 會檢查）
                "recorded_with": "mock" if os.environ.get("LLM_MOCK", "").lower() in ("1", "true", "yes") else "live",
                "llm_cost_usd": round(sum(r["cost_usd"] or 0 for r in _table(pid, "llm_usage") if r["tier"] != "fake"), 6),      # 示範用的假費用不算
                "files": {k: hashlib.sha256(v).hexdigest() for k, v in members.items()}}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=1))
        for k, v in members.items():
            z.writestr(k, v)
    data = buf.getvalue()
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_bytes(data)
    return data


# ================================================================ 匯入
def read_bundle(data: bytes) -> tuple[dict, dict[str, bytes]]:
    """驗證並讀出 zip（不寫任何東西）。任何異常都整包拒收。"""
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as e:
        raise BundleError(f"不是有效的 zip：{e}") from None
    infos = z.infolist()
    if len(infos) > MAX_FILES:
        raise BundleError(f"項目過多（{len(infos)} > {MAX_FILES}）")
    if sum(i.file_size for i in infos) > MAX_UNPACKED_BYTES:
        raise BundleError(f"解壓後總量超過上限 {MAX_UNPACKED_BYTES} bytes")
    members: dict[str, bytes] = {}
    budget = MAX_UNPACKED_BYTES
    for i in infos:
        n = i.filename
        parts = n.split("/")
        if (n.startswith("/") or "\\" in n or ".." in parts or re.match(r"^[A-Za-z]:", n) or "\x00" in n
                or any(p == "" for p in parts[:-1])):
            raise BundleError(f"不安全的路徑：{n!r}")
        if stat.S_ISLNK(i.external_attr >> 16):
            raise BundleError(f"不接受 symlink：{n!r}")
        if i.is_dir():
            continue
        with z.open(i) as f:                       # 以實際讀到的量為準，不信任標頭
            buf = f.read(budget + 1)
        budget -= len(buf)
        if budget < 0:
            raise BundleError(f"解壓後總量超過上限 {MAX_UNPACKED_BYTES} bytes")
        if n in members:
            raise BundleError(f"重複的項目：{n!r}")
        members[n] = buf
    if "manifest.json" not in members:
        raise BundleError("缺少 manifest.json")
    try:
        man = json.loads(members.pop("manifest.json"))
    except ValueError:
        raise BundleError("manifest.json 不是有效 JSON") from None
    if man.get("format") != FORMAT or not isinstance(man.get("format_version"), int) or man["format_version"] > FORMAT_VERSION:
        raise BundleError(f"不支援的格式：{man.get('format')} v{man.get('format_version')}")
    if str(man.get("schema_version", "")).split(".")[0] != SCHEMA_VERSION.split(".")[0]:
        raise BundleError(f"schema 版本不相容：bundle={man.get('schema_version')} 本機={SCHEMA_VERSION}")
    listed = man.get("files")
    if not isinstance(listed, dict):
        raise BundleError("manifest 缺少 files")
    if set(listed) != set(members):
        extra, missing = sorted(set(members) - set(listed)), sorted(set(listed) - set(members))
        raise BundleError(f"內容與 manifest 不符（多出 {extra[:3]}、缺少 {missing[:3]}）")
    for n, h in listed.items():
        if hashlib.sha256(members[n]).hexdigest() != h:
            raise BundleError(f"sha256 不符，整包拒收：{n}")
    safe_id(man.get("project_id", ""))
    return man, members


def _rows(members: dict, name: str) -> list[dict]:
    raw = members.get(name, b"").decode("utf-8")
    return [json.loads(line) for line in raw.splitlines() if line.strip()]


def _put(root: Path, rel: str, data: bytes) -> None:
    root = root.resolve()
    dest = (root / rel).resolve()
    if root not in dest.parents:
        raise BundleError(f"寫入路徑逃出目錄：{rel!r}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)


def delete_project(pid: str) -> None:
    safe_id(pid)
    with db.conn() as c:
        for t in (*TABLES, "llm_in_flight"):
            c.execute(f"DELETE FROM {t} WHERE project_id=?", (pid,))
        c.execute("DELETE FROM projects WHERE id=?", (pid,))
    for d in (versions_dir() / pid, files.base_dir() / pid, images.attach_dir() / pid, uploads.root() / pid):
        shutil.rmtree(d, ignore_errors=True)
    from .testing import store                # 用到才載入：testing 也會用到這一層
    store.delete_project(pid)
    if Path(langgraph_db()).exists():
        c = sqlite3.connect(langgraph_db(), timeout=30)
        try:
            for t in LG_COLUMNS:
                try:
                    c.execute(f"DELETE FROM {t} WHERE thread_id=?", (pid,))
                except sqlite3.OperationalError:
                    pass
            c.commit()
        finally:
            c.close()


def import_bundle(data: bytes, force: bool = False, new_id: bool = False,
                  exclusive: Callable[[str], ContextManager[bool]] = lambda pid: nullcontext(True)) -> dict:
    """匯入專案包。force=True 才會覆蓋同編號的專案（包含已結案的）。

    新檔案先寫到暫存資料夾，資料庫（含流程快照）全在同一個交易裡，最後才換資料夾並提交；任何一步失敗，舊專案原封不動。
    exclusive：後端執行時傳 orchestrator 的專案鎖；命令列沒有流程在跑，只靠資料庫的狀態判斷。"""
    man, members = read_bundle(data)
    old = man["project_id"]
    pid = db.new_id("prj") if new_id else old
    if new_id:
        pass
    elif db.get_project(pid):
        if not force:
            return {"project_id": pid, "status": "skipped", "reason": "已存在（--force 覆蓋、--new-id 換新 id）"}
    with exclusive(pid) as free, validation.LOCK:
        if not free or validation.extracting(pid):
            raise ProjectBusy(BUSY)
        return _replace(man, members, pid, new_id)


def _replace(man: dict, members: dict[str, bytes], pid: str, new_id: bool) -> dict:
    swap = _Swap(pid)
    try:
        out = _import(man, members, pid, new_id, swap)
    except BaseException as e:
        swap.undo()
        if isinstance(e, (KeyError, TypeError, ValueError, AttributeError, sqlite3.IntegrityError)) and not isinstance(e, BundleError):
            raise BundleError(f"專案包的內容不完整或互相衝突，沒有匯入（{type(e).__name__}）") from e
        raise
    swap.finish()
    return out


class _Swap:
    """一個專案的資料夾：新的先放旁邊，全部備妥才對調，失敗就換回來。"""

    def __init__(self, pid: str):
        self.tag = f".import-{uuid.uuid4().hex[:12]}"
        self.live = [d / pid for d in (versions_dir(), files.base_dir(), images.attach_dir(), uploads.root())]
        self.moved: list[tuple[Path, Path]] = []            # (搬去哪裡, 原本在哪裡)

    def _side(self, live: Path, kind: str) -> Path:
        return live.parent / self.tag / kind

    def put(self, k: int, rel: str, data: bytes) -> None:
        _put(self._side(self.live[k], f"new{k}"), rel, data)

    def _move(self, src: Path, dst: Path) -> None:
        dst.parent.mkdir(parents=True, exist_ok=True)
        os.replace(src, dst)
        self.moved.append((dst, src))

    def go(self) -> None:
        for k, live in enumerate(self.live):
            if live.exists():
                self._move(live, self._side(live, f"old{k}"))
            if self._side(live, f"new{k}").exists():
                self._move(self._side(live, f"new{k}"), live)

    def undo(self) -> None:
        ok = True
        for now, before in reversed(self.moved):
            try:
                os.replace(now, before)
            except OSError:
                ok = False
                log.exception("匯入失敗後，資料夾沒有換回來：%s 應該搬回 %s", now, before)
        if ok:                                              # 有東西沒換回來時不清，舊檔案還在暫存資料夾
            self.finish()

    def finish(self) -> None:
        for live in self.live:
            shutil.rmtree(live.parent / self.tag, ignore_errors=True)


def _cost(v) -> float:
    """花費不可為負，否則等於放大花費上限。"""
    return float(v) if type(v) in (int, float) and v > 0 else 0.0


def _import(man: dict, members: dict[str, bytes], pid: str, new_id: bool, swap: _Swap) -> dict:
    old = man["project_id"]
    # 決定的編號全站唯一：換新編號匯入時也要換，否則會搶走原專案的決定
    ids = [r["id"] for r in _rows(members, "db/checkpoints.jsonl")]
    if not all(isinstance(x, str) and CP_ID.fullmatch(x) for x in ids) or not PRJ_ID.fullmatch(old):
        raise BundleError("專案或決定的編號格式不對，整包拒收")       # 太短的編號會到處命中，取代後記憶體暴增
    swapped = {old: pid, **{x: db.new_id("cp") for x in ids}}
    any_id = re.compile(rf"{re.escape(old)}|cp_[A-Za-z0-9]+")
    for name, blob in members.items():
        if name.startswith("poc/"):
            swap.put(0, name[4:], blob)
        elif name.startswith("evidence/"):
            swap.put(1, name[9:], blob)
        elif name.startswith("attachments/") and images.ANY_NAME_RE.match(name[12:]):
            swap.put(2, name[12:], blob)
    # LangGraph 快照（--new-id 時快照內嵌舊 id，不匯入 → 只能展示、不能續跑／撤回）
    graph_ok = bool(man.get("with_graph")) and not new_id
    if graph_ok:
        lc = sqlite3.connect(langgraph_db(), timeout=30, check_same_thread=False)
        try:
            snapshots.saver(lc).setup()
        finally:
            lc.close()

    def fix(text: str) -> str:
        text = re.sub(r"http://(?:127\.0\.0\.1|[A-Za-z0-9_.-]+\.localhost):\d+/preview/", preview_base() + "/preview/", text)
        if new_id:
            text = any_id.sub(lambda m: swapped.get(m[0], m[0]), text)
        return text

    project = json.loads(fix(members["db/project.json"].decode()))
    project["id"] = pid
    opts = project["options"] if isinstance(project.get("options"), dict) else {}
    opts["imported"] = True
    want, cap = opts.pop("budget_usd", None), budget.limit_for(None)
    if type(want) in (int, float) and 0 < want:                       # 包裡的花費上限只能比預設低；NaN 也會被擋下
        opts["budget_usd"] = min(want, cap)
    if project["status"] not in ("waiting", "delivered", "failed"):   # 匯出時不可能在執行；照收會變成永遠執行中
        project["status"], project["error"] = "failed", "匯入時狀態不完整，按「重試」可以繼續"
    task_map: dict[int, int] = {}
    with db.conn() as c:
        c.execute("ATTACH DATABASE ? AS lg", (langgraph_db(),))
        c.execute("BEGIN IMMEDIATE")                                   # 先拿寫入鎖再看狀態：之後別的請求改不了
        now = c.execute("SELECT status FROM projects WHERE id=?", (pid,)).fetchone()
        if now and now["status"] == "running":
            raise ProjectBusy(BUSY)
        for t in (*TABLES, "llm_in_flight"):
            c.execute(f"DELETE FROM {t} WHERE project_id=?", (pid,))
        c.execute("DELETE FROM projects WHERE id=?", (pid,))
        c.execute("INSERT INTO projects(id,title,idea,status,stage,round,waiting_for,options,error,created_at,updated_at)"
                  " VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                  (pid, project["title"], project["idea"], project["status"], project["stage"], project["round"],
                   json.dumps(project["waiting_for"], ensure_ascii=False) if project.get("waiting_for") else None,
                   json.dumps(opts, ensure_ascii=False), project.get("error"), project["created_at"], project["updated_at"]))
        for r in _rows(members, "db/messages.jsonl"):
            r = json.loads(fix(json.dumps(r, ensure_ascii=False)))
            c.execute("INSERT INTO messages(project_id,role,agent,content,meta,created_at) VALUES(?,?,?,?,?,?)",
                      (pid, r["role"], r["agent"], r["content"], untrusted.clean_json(r["meta"], pid), r["created_at"]))
        for r in _rows(members, "db/artifacts.jsonl"):
            r = json.loads(fix(json.dumps(r, ensure_ascii=False)))
            c.execute("INSERT INTO artifacts(project_id,type,version,data,created_by,created_at,stale) VALUES(?,?,?,?,?,?,?)",
                      (pid, r["type"], r["version"], untrusted.clean_json(r["data"], pid), r["created_by"], r["created_at"], r.get("stale") or 0))
        for r in _rows(members, "db/tasks.jsonl"):
            r = json.loads(fix(json.dumps(r, ensure_ascii=False)))
            cur = c.execute("INSERT INTO tasks(project_id,agent,task,stage,round,status,error,error_kind,started_at,finished_at)"
                            " VALUES(?,?,?,?,?,?,?,?,?,?)",
                            (pid, r["agent"], r["task"], r["stage"], r["round"], r["status"], r["error"],
                             r.get("error_kind"), r["started_at"], r["finished_at"]))
            task_map[r["id"]] = cur.lastrowid
        for r in _rows(members, "db/llm_usage.jsonl"):
            c.execute("INSERT INTO llm_usage(project_id,task_id,agent,model,tier,prompt_tokens,completion_tokens,cost_usd,"
                      "latency_ms,ok,error,created_at,run_id) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (pid, task_map.get(r["task_id"]), r["agent"], r["model"], r["tier"], r["prompt_tokens"],
                       r["completion_tokens"], _cost(r["cost_usd"]), r["latency_ms"], r["ok"], "", r["created_at"], r.get("run_id")))      # 內測的花費匯入後仍不算專案上限
        for r in _rows(members, "db/checkpoints.jsonl"):
            r = json.loads(fix(json.dumps(r, ensure_ascii=False)))
            c.execute("INSERT INTO checkpoints(id,project_id,stage,kind,seq,question,options,multi_select,allow_text,"
                      "status,context,decision,created_at,decided_at,applied,lg_checkpoint_id,superseded,reopened_from)"
                      " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (r["id"], pid, r["stage"], r["kind"], r["seq"], r["question"], untrusted.clean_json(r["options"], pid), r["multi_select"],
                       r["allow_text"], r["status"], untrusted.clean_json(r["context"], pid), untrusted.clean_json(r["decision"], pid), r["created_at"], r["decided_at"],
                       r.get("applied") or 0, None if new_id else r.get("lg_checkpoint_id"), r.get("superseded") or 0,
                       r.get("reopened_from")))
        for r in _rows(members, "db/events.jsonl"):
            r = json.loads(fix(json.dumps(r, ensure_ascii=False)))
            c.execute("INSERT INTO events(project_id,type,data,created_at) VALUES(?,?,?,?)",
                      (pid, r["type"], untrusted.clean_json(r["data"], pid), r["created_at"]))
        have = {r[0] for r in c.execute("SELECT name FROM lg.sqlite_master WHERE type='table'")}
        for t, cols in LG_COLUMNS.items():
            if t in have:
                c.execute(f"DELETE FROM lg.{t} WHERE thread_id=?", (pid,))
            for r in _rows(members, f"graph/{t}.jsonl") if graph_ok else []:
                if r["thread_id"] != pid:
                    raise BundleError("流程快照不屬於這個專案，整包拒收")
                if r["type"] not in snapshots.TYPES:
                    raise BundleError("流程快照的格式不支援，整包拒收")
                r = {**r, **{k: base64.b64decode(r[k]) for k in r.get("__blobs", []) if r[k] is not None}}
                body = "checkpoint" if t == "checkpoints" else "value"
                if r["type"] == "msgpack":      # 用安全設定讀出來、清掉不可信的網址與路徑，再重新寫：包裡夾帶的函式呼叫不會進資料庫
                    r["type"], r[body] = snapshots.SERDE.dumps_typed(untrusted.clean(snapshots.SERDE.loads_typed(("msgpack", r[body])), pid))
                vals = [r[k] for k in cols]
                c.execute(f"INSERT INTO lg.{t}({','.join(cols)}) VALUES({','.join('?' * len(cols))})", vals)
        swap.go()                                           # 放在提交之前：換資料夾失敗時，資料庫也不會變
    return {"project_id": pid, "status": "imported", "title": man["title"], "project_status": project["status"],
            "poc_versions": man.get("poc_versions", []), "graph": graph_ok}


# ================================================================ CLI
def _main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="python -m backend.app.bundle")
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("export"); e.add_argument("project_id"); e.add_argument("-o", "--out", required=True)
    e.add_argument("--no-graph", action="store_true")
    e.add_argument("--with-attachments", action="store_true", help="連同使用者在問答貼上的截圖一起打包（可能含個資，預設不帶）")
    i = sub.add_parser("import"); i.add_argument("files", nargs="+"); i.add_argument("--force", action="store_true")
    i.add_argument("--new-id", action="store_true")
    sub.add_parser("list")
    a = ap.parse_args(argv)
    db.init_db()
    try:
        if a.cmd == "export":
            data = export_project(a.project_id, a.out, with_graph=not a.no_graph, with_attachments=a.with_attachments)
            print(f"exported {a.project_id} -> {a.out} ({len(data) / 1024:.0f} KB)")
        elif a.cmd == "import":
            for f in a.files:
                data = Path(f).read_bytes()
                check_allowed(data)
                r = import_bundle(data, force=a.force, new_id=a.new_id)
                print(f"{Path(f).name}: {r['status']} {r['project_id']}" + (f" ({r['reason']})" if r.get("reason") else ""))
        else:
            for p in db.list_projects():
                print(f"{p['id']}  {p['status']:<9} {p['title']}")
    except BundleError as ex:
        print(f"錯誤：{ex}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
