"""對話欄的字，存檔前最後整理一次：內部代號、路徑、項數、重複的標點。

只動 AI 說的話，而且不動「」裡的引用（多半是使用者原話），唯一例外是整段引用就是一個路徑，換成頁面名稱。
"""
from __future__ import annotations

import re

_QUOTE = re.compile(r"(「[^「」]*」)")
_ROUTE = re.compile(r"/[\w\-/:]*")
_WHO = {"PM": "產品", "UIUX": "設計", "設計": "設計", "研究": "研究", "開發": "開發"}


def _outside(t: str, n: int) -> str:
    t = re.sub(r"\s?(?:#\d+\s*)?(PM|UIUX|設計|研究|開發)\s*Agent\s?", lambda m: _WHO[m[1]], t)
    t = re.sub(r"\s?UIUX\s?", "設計", t)
    t = re.sub(r"\s?\bAC-(\d+)\b\s?", r"第 \1 條驗收條件", t, flags=re.A)
    t = re.sub(r"(你選的)\s*\d+\s*[項個]\s*(?:MVP|功能)(?:\s*功能)?\s?", rf"\1 {n} 項功能" if n else r"\1功能", t)      # 項數由程式算，不信文字裡的
    t = re.sub(r"\s?MVP\s?(?:功能)?(?=範圍)", "功能", t)
    t = re.sub(r"\s?MVP\s?(?:功能)?", "功能", t)
    return re.sub(r"\s?(?<![A-Za-z])POC(?![A-Za-z])\s?", "原型", t)


def clean(text: str, state: dict | None = None) -> str:
    s = state or {}
    names = {p.get("route"): p.get("name") for p in (s.get("design_spec") or {}).get("pages") or [] if isinstance(p, dict) and p.get("name")}
    n = sum(1 for m in s.get("selected_mvp") or [] if not (isinstance(m, dict) and m.get("user_note")))

    def page(route: str) -> str:
        return names.get(route) or ("首頁" if route == "/" else "這一頁")
    out = []
    for part in _QUOTE.split(str(text or "")):
        if not _QUOTE.fullmatch(part):
            out.append(_outside(part, n))
        elif _ROUTE.fullmatch(part[1:-1]):
            out.append(f"「{page(part[1:-1])}」")
        else:
            out.append(part)
    return re.sub(r"[。；，](?=[；，。])", "", "".join(out))
