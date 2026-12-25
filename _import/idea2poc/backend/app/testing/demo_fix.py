"""示範原型「書換書」與示範靜態網站的搜尋修正：固定內容，不呼叫模型。只在劇本模式使用（LLM_MOCK=1、UXT_FAKE_AI=scripted）。

問題：搜尋框要整串文字完全符合，「微積分 數學系」就找不到書。兩個改版方案各有一種做法：
- 整串找不到時，改用其中找得到的最長一段來找，並說明用了什麼（closest）
- 整串找不到時，列出「改找…」的建議，點一下就重新找（suggest）
方案的文字、實際改的、再測時看到的都從這裡來。使用者要的不是搜尋時不硬套，直接說做不到。
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import NamedTuple, Optional


class Fix(NamedTuple):
    title: str
    summary: str
    changes: tuple[str, ...]
    expected_effect: str
    tradeoff: str
    unverified: tuple[str, ...]


# title 與 changes 會送進回饋分流（pm/triage.py）：要有「找不到」才算修正；不能有「字、按鈕、畫面」等詞，否則會改走重新設計。
CLOSEST = Fix("整串找不到時，改列最接近的書", "書名和科系一起輸入也能找到書，不必自己重打。",
              ("依課程／書名搜尋：書名和科系一起輸入時找不到書，改用其中找得到的最長一段來找", "改用較短的說法時，在結果上方說明實際用什麼來找"),
              "輸入「微積分 數學系」會列出微積分，並說明是用「微積分」找到的。", "使用者想找的如果不是最長的那一段，會先看到別的書。",
              ("還不知道真人會不會注意到上方的說明",))
SUGGEST = Fix("找不到時，給可以直接點的建議", "維持原本的比對方式，但不讓人停在沒有結果的地方。",
              ("依課程／書名搜尋：書名和科系一起輸入時找不到書，就列出「改找…」的建議，點一下就重新找",),
              "輸入「微積分 數學系」會先看到沒有結果，再點「改找「微積分」」找到書。", "比另一案多點一次，但由使用者自己決定要找什麼。",
              ("還不知道真人會不會點建議，或直接離開",))

COMPONENT = "src/generated/components/BookSearch.jsx"
_BAR = re.compile(r'<SearchBar placeholder=("(?:[^"\\]|\\.)*") buttonLabel=\{undefined\} />')
_OURS = re.compile(r"<BookSearch\b[^>]*\bsuggest=\{(true|false)\}")
_IMPORT = "import BookSearch from '../components/BookSearch.jsx'\n"

_SOURCE = """import React, { useState } from 'react'
import { usePage } from '../../lib/ui.jsx'
import { useStore } from '../../lib/store.jsx'

const has = (row, text) => Object.keys(row).some((k) => String(row[k] ?? '').toLowerCase().includes(text))

/** 每個詞裡找得到書的最長一段（至少兩個字），長的在前。整串就找得到時是空的。 */
function pieces(typed, rows) {
  const text = typed.trim().toLowerCase()
  if (!text || rows.some((r) => has(r, text))) return []
  const out = []
  for (const word of text.split(/\\s+/)) {
    let hit = ''
    for (let n = word.length; n > 1 && !hit; n--) {
      for (let i = 0; i + n <= word.length && !hit; i++) {
        const part = word.slice(i, i + n)
        if (rows.some((r) => has(r, part))) hit = part
      }
    }
    if (hit && !out.includes(hit)) out.push(hit)
  }
  return out.sort((a, b) => b.length - a.length)
}

export default function BookSearch({ collection, placeholder, suggest = false }) {
  const { setQuery } = usePage()
  const { list } = useStore()
  const [typed, setTyped] = useState('')
  const rows = list(collection)
  const found = pieces(typed, rows)
  const search = (text) => { setTyped(text); setQuery(suggest ? text : pieces(text, rows)[0] || text) }
  return (
    <div className="space-y-2">
      <input aria-label="搜尋" value={typed} onChange={(e) => search(e.target.value)} placeholder={placeholder}
        className="w-full border border-line bg-surface rounded-card px-4 py-2 focus:outline-none focus:ring-2 focus:ring-primary/40" />
      {!suggest && found.length > 0 && <p role="status" className="text-sm text-muted">沒有完全符合「{typed.trim()}」的書，先列出「{found[0]}」的結果。</p>}
      {suggest && found.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {found.map((x) => <button key={x} type="button" onClick={() => search(x)} className="poc-btn rounded-card border border-line bg-surface px-3 py-1 text-sm">改找「{x}」</button>)}
        </div>
      )}
    </div>
  )
}
"""


class NotPrepared(ValueError):
    """示範沒有準備這種修改。訊息可以直接給使用者看。"""


def wanted(request: str) -> Fix:
    """使用者（或選定的方案）要的是哪一種做法。"""
    if "改找" in request:
        return SUGGEST
    if re.search(r"找不到|搜不到|搜尋不到", request):
        return CLOSEST
    raise NotPrepared("這是示範用的假 AI，只準備了「搜尋找不到書」的修改，做不到這一項")


def search_fix(source: Path, request: str = CLOSEST.changes[0]) -> Optional[dict]:
    """原型的修正，格式和模型回的修改相同。只讀 source，不寫檔。已經是這種做法 → None；不是這種要求或找不到要改的地方 → NotPrepared。"""
    fix = wanted(request)
    suggest = "true" if fix is SUGGEST else "false"
    for page in sorted((Path(source) / "src/generated/pages").glob("*.jsx")):
        text = page.read_text(encoding="utf-8")
        books = re.search(r'<(?:CardGrid|ListView) collection="([\w-]+)"', text)
        ours = _OURS.search(text)
        if ours:
            if ours[1] == suggest:
                return None
            new = text[:ours.start(1)] + suggest + text[ours.end(1):]
        elif books and len(_BAR.findall(text)) == 1:
            new = _BAR.sub(lambda m: f'<BookSearch collection="{books[1]}" placeholder={m[1]} suggest={{{suggest}}} />', text)
            new = new.replace("\nexport default function", "\n" + _IMPORT + "\nexport default function", 1)
        else:
            continue
        return {"summary": fix.summary, "files": [{"path": f"src/generated/pages/{page.name}", "content": new}, {"path": COMPONENT, "content": _SOURCE}]}
    raise NotPrepared("這是示範用的假 AI，在這個原型裡找不到它會改的搜尋框")


# ---------------------------------------------------------------- 上傳的靜態網站（scripts/link/book-site）
_FOUND = "  const found = BOOKS.filter((b) => matches(b, query));\n"
_LOAD = "function load() {\n"
_CLEAR = "  list.replaceChildren();\n"
_PIECES = """// 每個詞裡找得到書的最長一段（至少兩個字），長的在前。整串就找得到時是空的。
function pieces(query) {
  const text = query.trim();
  const some = (part) => BOOKS.some((b) => matches(b, part));
  if (!text || some(text)) return [];
  const out = [];
  for (const word of text.split(/\\s+/)) {
    let hit = "";
    for (let n = word.length; n > 1 && !hit; n--) {
      for (let i = 0; i + n <= word.length && !hit; i++) if (some(word.slice(i, i + n))) hit = word.slice(i, i + n);
    }
    if (hit && !out.includes(hit)) out.push(hit);
  }
  return out.sort((a, b) => b.length - a.length);
}

"""
_NOTICE = """  document.getElementById("near")?.remove();
  if (near.length) {
    const said = document.createElement("p");
    said.id = "near";
    said.textContent = `沒有完全符合「${query.trim()}」的書，先列出「${near[0]}」的結果。`;
    list.before(said);
  }
"""
_BUTTONS = """  document.getElementById("near")?.remove();
  if (near.length) {
    const box = document.createElement("p");
    box.id = "near";
    for (const part of near) {
      add(box, "button", `改找「${part}」`, { type: "button", onclick: () => {
        document.getElementById("q").value = part;
        showBooks(part);
      } });
    }
    list.before(box);
  }
"""


def site_edits(plan_items: list[dict], files: list[dict]) -> list[dict]:
    """靜態網站的同一個修正：(planItemId, path, oldText, newText)，每段 oldText 在檔案裡恰好一次。"""
    fix = wanted("\n".join(i["purpose"] for i in plan_items))
    if any("function pieces(query)" in f["content"] for f in files):
        raise NotPrepared("示範的修正已經在這一版裡，沒有其他可以改的")
    page = next((f for f in files if all(f["content"].replace("\r\n", "\n").count(t) == 1 for t in (_FOUND, _LOAD, _CLEAR))), None)
    if not page:
        raise NotPrepared("這是示範用的假 AI，在這個網站裡找不到它會改的搜尋程式")
    query = "query" if fix is SUGGEST else "near[0] || query"
    parts = [(_FOUND, f"  const near = pieces(query);\n  const found = BOOKS.filter((b) => matches(b, {query}));\n"), (_CLEAR, _CLEAR + (_BUTTONS if fix is SUGGEST else _NOTICE)), (_LOAD, _PIECES + _LOAD)]
    if len(plan_items) > len(parts) or any(page["path"] not in i["files"] for i in plan_items):
        raise NotPrepared("這是示範用的假 AI，做不到這麼多項修改")
    # 每一項計畫都要有對應的修改；多出來的算在第一項
    owner = [plan_items[n]["planItemId"] if n < len(plan_items) else plan_items[0]["planItemId"] for n in range(len(parts))]
    return [{"planItemId": o, "path": page["path"], "oldText": old, "newText": new} for o, (old, new) in zip(owner, parts)]
