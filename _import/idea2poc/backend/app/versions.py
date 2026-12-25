"""某一版原型當時的需求、設計與驗收報告。

從舊版改起之後，資料庫裡最新的一份可能屬於別的版本；流程在那一版試用關卡留下的快照才是當時真正用的內容。
"""
from __future__ import annotations

import logging
from typing import Optional

from . import db

log = logging.getLogger(__name__)
TYPES = ("idea_brief", "research_report", "design_spec", "acceptance_report", "lookup_data")


def materials(pid: str, version: Optional[int]) -> dict[str, dict]:
    """類型 → 內容，沒有的是空的。找不到那一版的快照（例如匯入的專案）時，用流程目前的那一份。"""
    then = _snapshot(pid, version) if version else None
    return {t: (then.get(t) if then is not None else db.current_artifact(pid, t)) or {} for t in TYPES}


def _snapshot(pid: str, version: int) -> Optional[dict]:
    from . import main
    orch = getattr(main.app.state, "orch", None)
    try:
        for cp in reversed(db.list_checkpoints(pid)) if orch else ():
            if cp["kind"] == "trial" and (cp.get("context") or {}).get("poc_version") == version and (lg := db.get_checkpoint_lg_id(cp["id"])):
                s = orch.state_at(pid, lg)
                if s and (s.get("poc_build") or {}).get("version") == version:
                    return s
    except Exception:  # noqa: BLE001      讀不到快照不影響主要流程
        log.exception("讀不到第 %s 版當時的內容：%s", version, pid)
    return None
