"""timer（計時）與 group_summary（依群組彙總比較）的設計檢查與修正（格式見 poc-runtime/README.md）。

兩個元件都靠集合與欄位名稱串起來：名稱對不上，畫面不會報錯，只會空白或少算，所以在設計階段就擋下（problems）或修好（fix）。
不寫任何特定點子的字。pages 可以是 LLMDesign 的頁面物件或 spec 的 dict。
"""
from __future__ import annotations

import re

TYPES = {"timer", "group_summary"}
UNITS = {"seconds": 1, "minutes": 60, "hours": 3600}
_AGGS = {"sum", "count", "avg"}
_PER = [(re.compile(r"每小時|時薪|／小時|/小時|/hr|per hour", re.I), 3600), (re.compile(r"每分鐘|／分鐘|/分鐘|/min\b", re.I), 60)]
_TIME_FIELD = re.compile(r"minute|hour|second|duration|elapsed|spent|耗時|時長|時數|分鐘|秒數|小時", re.I)
# custom 占位其實是這兩個元件做得到的事
_IS_TIMER = re.compile(r"(?<!倒數)計時(?!炸)|碼表|經過時間")
_IS_SUMMARY = re.compile(r"(?:各|每個|每間|每家|每種|依|按).{0,10}(?:比較|排行|加總|彙總|合計|平均)|每(?:小時|分鐘).{0,6}(?:收益|收入|效率|比較|排行)|(?:比較|排行|彙總)表")


def _get(pg, key):
    return pg.get(key) if isinstance(pg, dict) else getattr(pg, key, None)


def _comps(pages) -> list[tuple[object, dict]]:
    return [(pg, c) for pg in pages or [] for c in _get(pg, "components") or [] if isinstance(c, dict)]


def _rows(data, col) -> list[dict]:
    v = (data or {}).get(col) if isinstance(col, str) else None
    return [r for r in ((v.get("rows") if isinstance(v, dict) else getattr(v, "rows", None)) or []) if isinstance(r, dict)]


def _dicts(x) -> list[dict]:
    return [i for i in x if isinstance(i, dict)] if isinstance(x, list) else []


def writes(c: dict) -> set[str]:
    """計時結束時寫進集合的欄位。"""
    return {str(f["name"]) for f in _dicts(c.get("fields")) if f.get("name")} | {str(c[k]) for k in ("field", "date_field") if c.get(k)} \
        | set(c.get("values") if isinstance(c.get("values"), dict) else {})


def known(pages, data, col, timers: bool = True) -> set[str]:
    out = {k for r in _rows(data, col) for k in r}
    for _, c in _comps(pages):
        if c.get("collection") == col and c.get("type") == "form":
            out |= {str(f["name"]) for f in _dicts(c.get("fields")) if f.get("name")} | set(c.get("derive") if isinstance(c.get("derive"), dict) else {})
        elif timers and c.get("collection") == col and c.get("type") == "timer":
            out |= writes(c)
    return out


def columns(c: dict) -> list[dict]:
    return _dicts(c.get("columns"))


def collections(c: dict) -> set[str]:
    """這個元件讀或寫的集合。"""
    if c.get("type") == "group_summary":
        return {x["collection"] for x in columns(c) if isinstance(x.get("collection"), str)}
    return {c["collection"]} if isinstance(c.get("collection"), str) else set()


def labels(c: dict) -> list[str]:
    """按得到的字（按鈕、可以排序的欄名）。"""
    if c.get("type") == "timer":
        return [str(c.get("start_label") or "開始"), str(c.get("stop_label") or "結束")]
    return [str(x.get("label") or "") for x in [{"label": c.get("group_label")}, *columns(c)]] if c.get("type") == "group_summary" else []


# ---------------------------------------------------------------- 檢查
def _timer(c, pages, data) -> list[str]:
    out, col = [], c.get("collection")
    if col not in (data or {}):
        return [f"collection={col!r} 不在 data_model（結束計時要新增到哪個集合）"]
    have, rows = known(pages, data, col, timers=False), _rows(data, col)
    if c.get("unit") not in UNITS:
        out.append(f"unit 只能是 {'、'.join(UNITS)}（耗時欄位用的單位）")
    f = c.get("field")
    if not f or (rows and f not in have):
        out.append(f"field={f!r} 不是 {col} 的欄位（耗時要寫進哪一欄；{col} 有 {sorted(have)}）")
    elif any(r.get(f) not in (None, "") and not re.fullmatch(r"-?[\d,]+(\.\d+)?", str(r[f]).strip()) for r in rows):
        out.append(f"field={f!r} 在示範資料裡不是純數字：改成數字，單位用 unit 表示")
    if c.get("date_field") and rows and c["date_field"] not in have:
        out.append(f"date_field={c['date_field']!r} 不是 {col} 的欄位")
    if not isinstance(c.get("fields") or [], list):
        out.append("fields 要是清單")
    for x in _dicts(c.get("fields")):
        if not x.get("name") or not x.get("label"):
            out.append("fields 每項都要有 name 和 label")
            continue
        if rows and x["name"] not in have:
            out.append(f"fields 的「{x['label']}」name={x['name']!r} 不是 {col} 的欄位（有 {sorted(have)}）")
        src = x.get("options_from")
        if src is not None and not (isinstance(src, dict) and src.get("collection") in (data or {}) and src.get("field") in known(pages, data, src.get("collection"))):
            out.append(f"fields 的「{x['label']}」options_from 要寫 {{\"collection\":\"<集合>\",\"field\":\"<欄位>\"}}，而且兩個都要存在")
        elif x.get("type") == "select" and not x.get("options") and not src:
            out.append(f"fields 的「{x['label']}」是 select，要有 options 或 options_from，不然沒有東西可以選")
    return out


def _bad_column(x, c, pages, data) -> str:
    """不能算的原因；ratio 欄不在這裡看。"""
    col = x.get("collection")
    if col not in (data or {}):
        return f"collection={col!r} 不在 data_model"
    have = known(pages, data, col)
    if (x.get("group_by") or c.get("group_by")) not in have:
        return f"分組欄位 {(x.get('group_by') or c.get('group_by'))!r} 不是 {col} 的欄位（有 {sorted(have)}；兩邊名稱不同時，這一欄另寫 group_by）"
    if x.get("agg") not in _AGGS:
        return "agg 只能是 sum、count、avg"
    if x["agg"] != "count" and x.get("field") not in have:
        return f"field={x.get('field')!r} 不是 {col} 的欄位（有 {sorted(have)}）"
    vals = [str(r[x["field"]]).strip() for r in _rows(data, col) if r.get(x["field"]) not in (None, "")] if x["agg"] != "count" else []
    if vals and not any(re.fullmatch(r"-?[\d,]+(\.\d+)?", v) for v in vals):
        return f"field={x['field']!r} 的示範資料都不是數字，算不出來"
    bad = sorted(set(x.get("where") if isinstance(x.get("where"), dict) else {}) - have)
    return f"where 的欄位 {bad} 不存在" if bad else ""


def _summary(c, pages, data) -> list[str]:
    cols = columns(c)
    if not cols:
        return ["要有 columns（每欄一個加總、筆數、平均，或兩欄相除的 ratio）"]
    out, keys = [], [x.get("key") for x in cols]
    if any(not k or not re.fullmatch(r"\w+", str(k)) for k in keys) or len(set(map(str, keys))) < len(keys) or any(not x.get("label") for x in cols):
        out.append("columns 每項都要有不重複的 key（英數字）和 label")
    plain = {x.get("key") for x in cols if not x.get("ratio")}
    for x in cols:
        r = x.get("ratio")
        why = _bad_column(x, c, pages, data) if not r else "" if isinstance(r, dict) and r.get("num") in plain and r.get("den") in plain \
            else f"ratio 的 num、den 要是同一個元件裡其他欄的 key（可用 {sorted(map(str, plain))}）"
        if why:
            out.append(f"欄「{x.get('label') or x.get('key')}」{why}")
    if len(collections(c)) > 2:
        out.append("最多用兩個集合")
    if c.get("sort") and c["sort"] not in keys:
        out.append(f"sort={c['sort']!r} 不是任何一欄的 key")
    return out


def check(c: dict, pages, data) -> list[str]:
    return _timer(c, pages, data) if c.get("type") == "timer" else _summary(c, pages, data) if c.get("type") == "group_summary" else []


def not_a_gap(c: dict) -> str:
    """custom 占位要做的事其實有元件：回傳該用哪一個。"""
    text = f"{c.get('name') or ''} {c.get('description') or ''}"
    return "timer" if _IS_TIMER.search(text) else "group_summary" if _IS_SUMMARY.search(text) else ""


# ---------------------------------------------------------------- 修正
def fix(pages, data) -> list[str]:
    """規則就能確定答案的：比值的倍數照計時單位、計時前要先選比較用的那一欄、列表標題欄有值、排序欄存在。重跑不會再改。"""
    done: list[str] = []
    comps = _comps(pages)
    timers = [c for _, c in comps if c.get("type") == "timer" and c.get("collection") in (data or {})]
    for c in timers:
        c.setdefault("unit", "minutes")
        if not isinstance(c.get("fields"), list):
            c["fields"] = []
        for x in _dicts(c["fields"]):
            if x.get("type") not in ("select", "number"):
                x["type"] = "select" if x.get("options") or x.get("options_from") else "text"
    for _, c in comps:
        if c.get("type") != "group_summary":
            continue
        cols = columns(c)
        if c.get("sort") and c["sort"] not in [x.get("key") for x in cols]:
            c.pop("sort")
            done.append("分組比較：排序欄不存在，改用最後一欄")
        for x in cols:
            r = x.get("ratio")
            if not isinstance(r, dict):
                x.setdefault("agg", "sum" if x.get("field") else "count")
                continue
            den = next((y for y in cols if y.get("key") == r.get("den") and not y.get("ratio")), {})
            t = next((t for t in timers if t["collection"] == den.get("collection") and t.get("field") == den.get("field") and t.get("unit") in UNITS), None)
            size = next((n for pat, n in _PER if pat.search(str(x.get("label") or ""))), 0)
            if t and size and den.get("agg") == "sum" and r.get("scale") != (want := size / UNITS[t["unit"]]):
                r["scale"] = int(want) if want == int(want) else want
                done.append(f"分組比較「{x.get('label')}」的倍數改成符合計時單位")
        for t in timers:
            for x in cols:
                g = x.get("group_by") or c.get("group_by")
                if x.get("collection") == t["collection"] and isinstance(g, str) and g and g not in writes(t):
                    t["fields"].insert(0, {"name": g, "label": str(c.get("group_label") or "項目"), "type": "select", "required": True, "options_from": _source(pages, data, t["collection"], g)})
                    done.append("計時前先選要比較的項目，結束後才算得進去")
                # 沒有這一欄的紀錄不會出現在比較裡，所以一定要先選
                for f in t["fields"]:
                    if isinstance(f, dict) and f.get("name") == g and x.get("collection") == t["collection"]:
                        f["required"] = True
    for t in timers:
        shown = next((c.get("title_field") for _, c in comps if c.get("type") in ("list", "card_grid") and c.get("collection") == t["collection"] and c.get("title_field")), None)
        first = next((f["name"] for f in _dicts(t["fields"]) if f.get("name")), None)
        if shown and first and shown not in writes(t):
            t["values"] = {**(t.get("values") if isinstance(t.get("values"), dict) else {}), shown: "{" + str(first) + "}"}
            done.append("計時新增的紀錄補上標題")
    return done


def _source(pages, data, col, field) -> dict:
    """選項從哪裡來：別的集合有同名欄位就用那個（通常是主檔），不然用紀錄本身。"""
    other = next((k for k in data or {} if k != col and field in {x for r in _rows(data, k) for x in r}), col)
    return {"collection": other, "field": field}


def salvage(pages, data, max_custom: int = 2) -> list[str]:
    """最後一次嘗試還對不上：拿掉算不出來的欄；整個做不到就老實標成缺口，不留一個空白的元件。"""
    done = []
    for pg, c in _comps(pages):
        if c.get("type") not in TYPES or not check(c, pages, data):
            continue
        if c["type"] == "timer" and c.get("collection") in (data or {}):
            col = c["collection"]
            have = known(pages, data, col, timers=False)
            c["unit"] = c.get("unit") if c.get("unit") in UNITS else "minutes"
            if _rows(data, col):
                if c.get("field") not in have:
                    same = [k for k in sorted(have) if _TIME_FIELD.search(k)]
                    c["field"] = same[0] if len(same) == 1 else c.get("field")
                if c.get("date_field") not in have:
                    c.pop("date_field", None)
                c["fields"] = [f for f in _dicts(c.get("fields")) if f.get("name") in have]
            for f in _dicts(c.get("fields")):
                f["label"] = f.get("label") or "項目"
                src = f.get("options_from")
                if src is not None and not (isinstance(src, dict) and src.get("field") in known(pages, data, src.get("collection"))):
                    f["options_from"] = {"collection": col, "field": f.get("name")}
                elif f.get("type") == "select" and not f.get("options") and not src:
                    f["options_from"] = {"collection": col, "field": f.get("name")}
        elif c["type"] == "group_summary":
            keep = [x for x in columns(c) if x.get("key") and x.get("label") and (x.get("ratio") or not _bad_column(x, c, pages, data))]
            two = list(dict.fromkeys(x["collection"] for x in keep if not x.get("ratio")))[:2]
            keep = [x for x in keep if x.get("ratio") or x["collection"] in two]
            plain = {x["key"] for x in keep if not x.get("ratio")}
            c["columns"] = [x for x in keep if not x.get("ratio") or (isinstance(x["ratio"], dict) and x["ratio"].get("num") in plain and x["ratio"].get("den") in plain)]
            if c.get("sort") not in [x["key"] for x in c["columns"]]:
                c.pop("sort", None)
        what = str(c.get("title") or ("計時" if c["type"] == "timer" else "分組比較"))
        if check(c, pages, data):
            full = sum(x.get("type") == "custom" for _, x in _comps(pages)) >= max_custom
            new = {"type": "text", "text": f"「{what}」這一版還沒做"} if full else \
                {"type": "custom", "name": what, "description": "設計裡指定的資料對不上，這一版先用文字說明代替", "acceptance_ids": []}
            c.clear()
            c.update(new)
        done.append(what)
    return done
