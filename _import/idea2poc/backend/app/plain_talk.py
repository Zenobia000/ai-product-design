"""對話欄裡 AI 說的話，存檔前整理內部代號、路徑、項數與「。；」。

原則：寧可漏改，不要改錯。分不出是不是使用者的字就不動：
- 引號（含巢狀）、反引號、網址裡的字不動；引號不成對就整句不動。唯一例外：整段引用就是設計裡有的路徑，換成頁面名稱。
- MVP、POC、UIUX、AC-n 只要出現在使用者的點子、回答或需求書裡，就不替換。
"""
from __future__ import annotations

import json
import re
import unicodedata

_OPEN, _CLOSE = "「『“", "」』”"
_SKIP = re.compile(r"[A-Za-z][A-Za-z0-9+.\-]*://[^\s「」『』“”，。；、（）]+|`[^`]*`")
_WHO = {"PM": "產品", "UIUX": "設計", "設計": "設計", "研究": "研究", "開發": "開發"}


def _split(text: str) -> list[tuple[bool, str]] | None:
    """[(引號外？, 文字)]，最外層引號連同裡面的一起算一段；引號不成對回 None。"""
    out: list[tuple[bool, str]] = []
    stack: list[str] = []
    cur = ""
    for ch in text:
        if ch in _OPEN:
            if not stack:
                out.append((True, cur))
                cur = ""
            stack.append(_CLOSE[_OPEN.index(ch)])
            cur += ch
        elif ch in _CLOSE:
            if not stack or stack.pop() != ch:
                return None
            cur += ch
            if not stack:
                out.append((False, cur))
                cur = ""
        else:
            cur += ch
    return None if stack else [*out, (True, cur)]


def _users_words(s: dict) -> str:
    brief = {k: v for k, v in (s.get("idea_brief") or {}).items() if k != "constraints"}      # constraints 是程式與 AI 寫的限制
    brief["acceptance_criteria"] = [c for c in brief.get("acceptance_criteria") or [] if not (isinstance(c, dict) and c.get("source") == "feedback")]      # 系統依回饋補的條件；原話在下面
    return _norm([_said(s), brief])


def _norm(x: object) -> str:
    """比對用：全形與半形、大小寫視為相同。"""
    return unicodedata.normalize("NFKC", json.dumps(x, ensure_ascii=False, default=str)).upper()


def _word(w: str) -> str:
    """獨立的一個詞：前後不接英數字、連字號、底線、斜線或點，也不接另一個英文詞（「NBA MVP」）。"""
    return rf"(?<![A-Za-z0-9_\-/.])(?<![A-Za-z0-9] ){w}(?![A-Za-z0-9_\-/.])(?! [A-Za-z0-9])"


def _outside(t: str, s: dict, users: str) -> str:
    n = sum(1 for m in s.get("selected_mvp") or [] if not (isinstance(m, dict) and m.get("user_note")))
    if n:
        t = re.sub(r"依你選的\s*\d+\s*項\s*(?:MVP|功能)(?:\s*功能)?\s*(?=設計了)", f"依你選的 {n} 項功能", t)       # 只認講全部功能的這一句；別句的數字可能本來就對
    t = re.sub(r"\s?#\d+\s*(PM|UIUX|設計|研究|開發)\s*Agent\s?", lambda m: _WHO[m[1]], t)
    for c in (s.get("idea_brief") or {}).get("acceptance_criteria") or []:
        cid = str(c.get("id") or "") if isinstance(c, dict) else ""
        if re.fullmatch(r"AC-\d+", cid) and not re.search(_word(cid), _norm(_said(s))):
            t = re.sub(r"\s?" + _word(cid) + r"\s?", f"第 {cid[3:]} 條驗收條件", t)
    if "UIUX" not in users:
        t = re.sub(r"\s?" + _word("UIUX") + r"\s?", "設計", t)
    if "MVP" not in users:
        t = re.sub(r"\s?" + _word("MVP") + r"\s?(?:功能)?", "功能", t)
    if "POC" not in users:
        t = re.sub(r"\s?" + _word("POC") + r"\s?", "原型", t)
    return re.sub(r"。(?=；)", "", t)


def _said(s: dict) -> list:
    """使用者自己打的字（不含需求書；需求書的條件編號本來就是 AC-n）。"""
    return [s.get("idea"), (s.get("pm") or {}).get("answers"), s.get("user_feedback"), s.get("pain_note"), s.get("style_note"), s.get("regenerate_note"),
            *[m.get("content") for m in s.get("messages") or [] if isinstance(m, dict) and m.get("role") == "user"]]


def clean(text: str, state: dict | None = None) -> str:
    text, s = str(text or ""), state or {}
    parts = _split(text)
    if parts is None:
        return text
    users = _users_words(s)
    names = {p.get("route"): p.get("name") for p in (s.get("design_spec") or {}).get("pages") or [] if isinstance(p, dict) and p.get("name")}
    names.setdefault("/", "首頁")
    out = []
    for outside, part in parts:
        if not outside:
            out.append(f"「{names[part[1:-1]]}」" if part[1:-1] in names else part)
            continue
        at = 0
        for m in _SKIP.finditer(part):
            out += [_outside(part[at:m.start()], s, users), m[0]]
            at = m.end()
        out.append(_outside(part[at:], s, users))
    return "".join(out)
