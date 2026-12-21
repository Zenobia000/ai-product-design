"""決策報告匯出成 Markdown：引用 `[ev:ID@版本]` 確定性轉成註腳（DLVR AI 輸出規格 §2.2、UIUX R7）。

同一個版本重複匯出逐字相同：註腳編號依「首次出現的順序」，不依任何時間或隨機值。
"""

from __future__ import annotations

import re
from collections.abc import Callable

CITE = re.compile(r"\[ev:([^\]@]+)@(\d+)\]")


def to_markdown(body: str, describe: Callable[[str, int], str]) -> str:
    """`describe(證據ID, 版本)` 回傳註腳內容（證據原文）。找不到的證據由呼叫端決定怎麼描述。"""
    order: list[tuple[str, int]] = []

    def number(m: re.Match[str]) -> str:
        key = (m[1], int(m[2]))
        if key not in order:
            order.append(key)
        return f"[^{order.index(key) + 1}]"

    text = CITE.sub(number, body).rstrip("\n")
    if not order:
        return text + "\n"
    notes = "\n".join(
        f"[^{n}]: {ev_id}@{version} — {describe(ev_id, version)}"
        for n, (ev_id, version) in enumerate(order, 1)
    )
    return f"{text}\n\n{notes}\n"
