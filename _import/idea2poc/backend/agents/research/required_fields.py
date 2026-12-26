"""Before a plan runs: every required field of a form gets a value before the step that submits it.

A plan that types only 「A」 for 「輸入 A 和 B 後儲存」 is stopped by the form's own check, and the criterion ends up unknown for a reason
that says nothing about the POC. The DesignSpec says which fields are required, so the missing ones are added by code.

The added step has only_if_empty (shot.mjs): it does nothing when the field already has something or is not on screen, so it can
never overwrite what the plan typed. Values come from the action part of the criterion, never from its expected result (that would
let the check fulfil itself); otherwise a demo value of the field's type. A criterion that is about leaving something empty, or
about the form refusing, is left alone.
"""
from __future__ import annotations

import re
from typing import Optional

from .locators import _route_at, label_of, spec_page

DEMO = {"text": "示範資料", "textarea": "示範說明", "number": "1", "date": "2026-01-15", "time": "09:00",
        "email": "demo@example.com", "tel": "0900000000"}
_PER_STEP = 2                                     # FormView's stepped variant shows two fields at a time
_ABOUT_EMPTY = re.compile(r"必填|未填|沒填|沒有填|不填|漏填|空白|留空|缺少|不完整|請填寫|請輸入|請選擇|"
                          r"(?:不會|無法|不能|不可)[^，。；]{0,4}(?:送出|儲存|新增|建立|登記)")
# 「輸入 A 後按儲存」 is still the action; 「…後，列表出現」 starts the result
_RESULT_FROM = re.compile(r"後(?![，,、]?\s*(?:再|並)?(?:按|點|輸入|填|選))|顯示|出現|看到")
_NEXT = re.compile(r"form-next|下一步")
_QUOTE = re.compile(r"「([^「」]{1,40})」")
_NUMBER = re.compile(r"\d+(?:\.\d+)?")


def _action_part(description: str, labels: list[str]) -> str:
    """Up to where the expected result begins. The same characters inside a field's own name (運動後體重, 顯示名稱) do not count."""
    text = description or ""
    names = [m.span() for label in labels if label for m in re.finditer(re.escape(label), text)]
    for m in _RESULT_FROM.finditer(text):
        if not any(a <= m.start() < b for a, b in names):
            return text[:m.start()]
    return text


def _fits(value: str, field: dict) -> bool:
    kind = field.get("type") or "text"
    if kind == "select":
        return value in [str(o) for o in field.get("options") or []]
    if kind == "number":
        return bool(_NUMBER.fullmatch(value))
    if kind in ("date", "time", "email", "tel"):
        return bool(re.fullmatch({"date": r"\d{4}-\d\d-\d\d", "time": r"\d\d:\d\d", "email": r"\S+@\S+", "tel": r"[\d\-+ ]{6,}"}[kind], value))
    return True


def _value(field: dict, action: str) -> tuple[Optional[str], bool]:
    """(value, taken from the criterion). Only a value written right after the field's own name counts as the criterion's."""
    label = str(field.get("label") or field.get("name") or "")
    if label:
        for pattern in (re.escape(label) + r"[^「」，。；、和與及]{0,6}?「([^「」]{1,40})」",
                        re.escape(label) + r"\s*(?:為|是|填|輸入|[:：=＝])?\s*(\d+(?:\.\d+)?)"):
            m = re.search(pattern, action)
            if m and _fits(m[1].strip(), field):
                return m[1].strip(), True
    if (field.get("type") or "text") == "select":
        named = [str(o) for o in field.get("options") or [] if f"「{o}」" in action]
        if named:
            return named[0], True
        return (str(field["options"][0]), False) if field.get("options") else (None, False)
    return DEMO.get(field.get("type") or "text", DEMO["text"]), False


def _submits(step: dict, form: dict, wrapper: str) -> bool:
    if step.get("action") != "click":
        return False
    selector = str(step.get("selector") or "")
    name = str(form.get("submit_label") or "送出")
    css = re.search(r"""has-text\(\s*["']([^"']+)|name=["']?([^"'\]]+)""", selector)
    said = label_of(selector) or ((css[1] or css[2]) if css else "")
    return said.strip() == name or wrapper in selector or "type=submit" in selector


def complete(description: str, steps: list[dict], spec: Optional[dict]) -> tuple[list[dict], list[dict]]:
    """(steps, added): a fill / select step for each required field, placed before the click that submits its form (before the
    matching 下一步 in a stepped form). added: [{field, value, from_criterion}] in the order the steps were inserted."""
    if _ABOUT_EMPTY.search(description or ""):
        return steps, []
    out = [dict(st) for st in steps or [] if isinstance(st, dict)]
    added: list[dict] = []
    i = 0
    while i < len(out):
        route = _route_at(out, i)
        index, page = spec_page(spec, route)
        hit = None
        for n, comp in enumerate((page or {}).get("components") or []):
            if isinstance(comp, dict) and comp.get("type") == "form" and _submits(out[i], comp, f"-form-{n}"):
                hit = comp
                break
        if hit is None or out[i].get("required_done"):
            i += 1
            continue
        out[i]["required_done"] = True
        fields = [f for f in hit.get("fields") or [] if isinstance(f, dict)]
        action = _action_part(description, [str(f.get("label") or "") for f in fields])
        stepped = len(fields) > 2 and (hit.get("variant") or (((spec or {}).get("layout") or {}).get("variants") or {}).get("form")) == "stepped"
        scope = f'form[data-form="{hit["collection"]}"]' if hit.get("collection") else 'form[data-component="form"]'
        for k, field in enumerate(fields):
            name = str(field.get("name") or "")
            if not name or not field.get("required") or field.get("type") in ("state", "ref") or (field.get("derive") or {}).get("editable") is False:
                continue
            selector = f'{scope} [name="{name}"]'
            if any(st.get("selector") == selector for st in out[:i]):
                continue                                   # already planned (a plan reused from the last round)
            value, given = _value(field, action)
            if value is None:
                continue
            at = i
            if stepped and k // _PER_STEP < (len(fields) - 1) // _PER_STEP:
                nexts = [j for j in range(i) if out[j].get("action") == "click" and _NEXT.search(str(out[j].get("selector") or ""))]
                if len(nexts) <= k // _PER_STEP:
                    continue
                at = nexts[k // _PER_STEP]
            out.insert(at, {"action": "select" if field.get("type") == "select" else "fill", "selector": selector, "value": value,
                            "only_if_empty": True, "note": f"auto: 必填欄位「{field.get('label') or name}」送出前要有值"})
            added.append({"field": str(field.get("label") or name), "selector": selector, "value": value, "from_criterion": given})
            i += 1
        i += 1
    for st in out:
        st.pop("required_done", None)
    return (out, added) if added else (steps, [])


def filled_note(added: list[dict], steps: list[dict], res: dict) -> str:
    """What the run really had to type (a step skipped because the field had a value is not mentioned), in words for the report."""
    ran = res.get("steps") or []
    off = len(ran) - len(steps)                            # the tool prepends a goto when the plan has none
    used = {st.get("selector") for k, st in enumerate(steps)
            if st.get("only_if_empty") and 0 <= k + off < len(ran) and ran[k + off].get("ok") and not ran[k + off].get("skipped")}
    said = [f"{a['field']}＝{a['value']}（{'條件裡的值' if a['from_criterion'] else '示範值'}）" for a in added if a["selector"] in used]
    return f"｜驗收時另外補填了必填欄位：{'、'.join(said)}" if said else ""
