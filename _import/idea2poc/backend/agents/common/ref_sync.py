"""ref_set: 「做完 A，對應的那一筆 B 也跟著改狀態」 (lend a tool → the tool is out; book a sitter → the sitter is booked).

    form        "ref_collection": "tools", "ref_set": {"field": "status", "value": "借出"}
                after submit, the row the form was opened for (?ref=:id) gets this value. The new record keeps its id in ref_id.
    row_actions {"kind": "delete" | "set_field", ..., "ref_set": {"collection": "tools", "field": "status", "value": "可借"}}
                the row with id = this row's ref_id gets the value. Never matched by name.

Shared by UIUX (a problem sends the design back) and codegen (what is still wrong is taken out, so a button never pretends to work).
Specs without ref_set are not touched."""
from __future__ import annotations

from typing import Any, Iterator

KINDS = {"set_field", "delete"}


def _parts(spec: dict) -> Iterator[tuple[dict, dict]]:
    for p in spec.get("pages") or []:
        for c in p.get("components") or []:
            if isinstance(c, dict):
                yield p, c


def _rows(spec: dict, col: Any) -> list[dict]:
    body = (spec.get("data_model") or {}).get(col) if isinstance(col, str) else None
    return [r for r in (body or {}).get("rows") or [] if isinstance(r, dict)]


def _links(c: dict) -> list[str]:
    return [str(a.get("to") or "") for a in (c.get("actions") or []) + (c.get("row_actions") or []) if isinstance(a, dict)] + [str(c.get("to") or "")]


def _values(spec: dict, col: str, field: str) -> set:
    """What this field can already be: sample rows, what a form writes, what a list tells apart. A value nothing knows is a typo (「已借出」 for 「借出」)."""
    out = {r[field] for r in _rows(spec, col) if isinstance(r.get(field), (str, int, float))}
    for _, c in _parts(spec):
        if c.get("collection") != col:
            continue
        if c.get("type") == "form" and field == "status" and c.get("default_status"):
            out.add(c["default_status"])
        tone = c.get("tone")
        if isinstance(tone, dict) and tone.get("field") == field and isinstance(tone.get("map"), dict):
            out |= set(tone["map"])
        for a in c.get("row_actions") or []:
            when = a.get("when") if isinstance(a, dict) else None
            if isinstance(when, dict) and when.get("field") == field:
                eq = when.get("equals")
                out |= {x for x in (eq if isinstance(eq, list) else [eq]) if isinstance(x, (str, int, float))}
    return out


def _target(spec: dict, col: Any, s: Any) -> str:
    if not isinstance(s, dict) or not isinstance(s.get("field"), str) or not s["field"] or not isinstance(s.get("value"), (str, int, float)):
        return "ref_set 要寫 field 和 value"
    if not isinstance(col, str) or col not in (spec.get("data_model") or {}):
        return f"ref_set 要改的集合 {col!r} 不在 data_model"
    if not any(s["field"] in r for r in _rows(spec, col)):
        return f"ref_set 的欄位 {s['field']!r} 在 {col} 的資料裡不存在"
    known = _values(spec, col, s["field"])
    if s["value"] not in known:
        return f"ref_set 的值 {s['value']!r} 不是 {col}.{s['field']} 會出現的值（只有 {sorted(map(str, known))}）"
    return ""


def problems(spec: dict) -> list[tuple[dict, dict, str]]:
    """[(page, the form or row action that holds the wrong ref_set, why)]."""
    out = []
    for p, c in _parts(spec):
        if "ref_set" in c:
            route = str(p.get("route") or "")
            ref = c.get("ref_collection")
            why = "ref_set 只能寫在 form，或 row_actions 的 delete／set_field" if c.get("type") != "form" else _target(spec, ref, c["ref_set"])
            if not why and not any(x.get("collection") == ref and any(to.split("?")[0] == route and "ref=:id" in to for to in _links(x)) for _, x in _parts(spec)):
                why = f"form 有 ref_set，但沒有任何 {ref} 的列表或詳情按鈕用 \"{route}?ref=:id\" 連過來，不知道要改哪一筆"
            if why:
                out.append((p, c, why))
        for a in c.get("row_actions") or []:
            if not isinstance(a, dict) or "ref_set" not in a:
                continue
            s = a["ref_set"]
            col = s.get("collection") if isinstance(s, dict) else None
            if a.get("kind") not in KINDS:
                why = "ref_set 只能搭配 kind=delete 或 set_field"
            else:
                why = _target(spec, col, s)
            if not why and not any(x.get("type") == "form" and x.get("collection") == c.get("collection") and x.get("ref_collection") == col for _, x in _parts(spec)):
                why = f"寫入 {c.get('collection')} 的 form 沒有 ref_collection={col!r}，紀錄裡沒有對應的編號"
            ids = {str(r.get("id")) for r in _rows(spec, col)}
            if not why and any(str(r.get("ref_id")) not in ids for r in _rows(spec, c.get("collection"))):
                why = f"{c.get('collection')} 的示範資料每一筆都要有 ref_id，填 {col} 裡存在的 id"
            if why:
                out.append((p, a, why))
    return out


def unsynced_saves(spec: dict) -> list[tuple[dict, dict]]:
    """[(page, ai_result)]: a spoken or typed sentence saved into a collection whose form changes the other side. It does not know which row is meant."""
    synced = {c.get("collection") for _, c in _parts(spec) if c.get("type") == "form" and c.get("ref_set")}
    return [(p, c) for p, c in _parts(spec) if c.get("type") == "ai_result" and c.get("save_to") in synced]
