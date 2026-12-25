"""專案目前在哪一段。由資料推算，不另存一份，免得兩邊不一致（契約 §2.1）。"""
from __future__ import annotations

from typing import Literal, Optional

Phase = Literal["discovery", "testing", "iteration", "closed"]


def compute(mode: str, status: str, *, finished: bool = False, revision_open: bool = False, at_trial: bool = False,
            last_step: Optional[Literal["testing", "iteration"]] = None) -> Phase:
    """revision_open：改版還沒結束，包含等決定、失敗待重試與因上限暫停；last_step：最後做的步驟屬於哪一段。"""
    upload = mode == "1to100"
    if finished or (not upload and status == "delivered"):
        return "closed"
    if revision_open:
        return "iteration"
    if not upload and not at_trial:
        return "discovery"
    if last_step == "iteration":
        return "iteration"
    return "testing" if upload or last_step == "testing" else "discovery"
