"""每一輪的截圖：從執行器取回、核對、存在本機。只收這個專案、這一輪自己的檔（路徑規則同成果包）。"""
from __future__ import annotations

import hashlib
import logging
import os
import re
import shutil
from pathlib import Path
from typing import Optional

from .. import db
from . import tester

MAX_BYTES = 10_000_000
_PNG = b"\x89PNG\r\n\x1a\n"
_PID, _RID, _EID = re.compile(r"prj_[A-Za-z0-9]{1,40}"), re.compile(r"run_[A-Za-z0-9-]{1,40}"), re.compile(r"evd_[A-Za-z0-9-]{1,40}")
log = logging.getLogger(__name__)


def root() -> Path:
    return Path(os.environ.get("RUN_SHOTS_DIR") or Path(db.db_path()).parent / "run_shots")


def _path(pid: str, rid: str, eid: str) -> Optional[Path]:
    if not (_PID.fullmatch(pid) and _RID.fullmatch(rid) and _EID.fullmatch(eid)):
        return None
    base = root().resolve()
    p = base / pid / rid / f"{eid}.png"
    return p if p.resolve() == p else None                  # 中間任何一層是連結就不認


def is_png(data: bytes) -> bool:
    return len(data) <= MAX_BYTES and data.startswith(_PNG)


def revision_file(pid: str, rid: str, name: str) -> Optional[Path]:
    """改版的前後對照圖：run_shots/<專案>/<改版>/<n>-before.png。"""
    if not (_PID.fullmatch(pid) and re.fullmatch(r"rev_[A-Za-z0-9]{1,40}", rid) and re.fullmatch(r"[1-9][0-9]?-(before|after)", name)):
        return None
    p = root().resolve() / pid / rid / f"{name}.png"
    return p if p.resolve() == p else None


def read(pid: str, rid: str, eid: str) -> Optional[bytes]:
    p = _path(pid, rid, eid)
    try:
        return p.read_bytes() if p and p.is_file() else None
    except OSError:
        return None


def save(pid: str, rid: str, evidence: dict, data: bytes) -> bool:
    """內容要和執行器記的大小與雜湊一致才存。"""
    p = _path(pid, rid, str(evidence.get("evidenceId")))
    if (not p or evidence.get("runId") != rid or len(data) > MAX_BYTES or not data.startswith(_PNG)
            or len(data) != evidence.get("byteLength") or hashlib.sha256(data).hexdigest() != evidence.get("sha256")):
        return False
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, p)
    return True


def collect(pid: str, rid: str, result: dict) -> set[str]:
    """把這一輪的截圖取回來；回傳本機有的編號。取不到的略過，可以重做。"""
    have: set[str] = set()
    for e in result.get("evidence") or []:
        eid = str(e.get("evidenceId"))
        if e.get("runId") != rid or not _path(pid, rid, eid):
            continue
        if read(pid, rid, eid):
            have.add(eid)
            continue
        try:
            if save(pid, rid, e, tester.fetch(f"/internal/runs/{rid}/evidence/{eid}/image", MAX_BYTES + 1)):
                have.add(eid)
        except (tester.TesterError, OSError) as ex:
            log.warning("evidence unavailable: run=%s %s %s", rid, eid, type(ex).__name__)
    return have


def stored(pid: str, rid: str, result: dict) -> set[str]:
    return {e["evidenceId"] for e in result.get("evidence") or [] if (p := _path(pid, rid, str(e["evidenceId"]))) and p.is_file()}


def delete(pid: str) -> None:
    if _PID.fullmatch(pid):
        shutil.rmtree(root() / pid, ignore_errors=True)
