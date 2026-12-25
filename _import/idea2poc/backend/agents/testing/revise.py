"""Improvement proposals (two, A and B) and the file edits of an uploaded static site.

apply_edits() is the one place that says whether edits fit: a port of 1→100 src/server/revision/edits.ts. The step checks with it before it
answers, and the backend applies with it, so the two cannot disagree."""
from __future__ import annotations

import re
import uuid
from typing import Any, Iterable, Optional

from . import contracts
from .analysis import overclaims
from .asking import Checked, ask, fill, prompt

AGENT, PROPOSALS, EDITS = "testing", "improvement-proposals", "static-change-edits"
_TEXT = {"type": "string"}


def _obj(**props: Any) -> dict:
    return {"type": "object", "additionalProperties": False, "required": list(props), "properties": props}


def _list(items: dict) -> dict:
    return {"type": "array", "items": items}


PROPOSALS_SCHEMA = _obj(proposals=_list(_obj(title=_TEXT, summary=_TEXT, changes=_list(_obj(text=_TEXT, issueIds=_list(_TEXT))),
                                             expectedEffect=_TEXT, unverified=_list(_TEXT), tradeoff=_TEXT)))


def shape_errors(schema: dict, value: Any) -> list[str]:
    from jsonschema import Draft202012Validator
    return [f"{'/'.join(map(str, e.absolute_path)) or '(root)'}：{e.message[:200]}" for _, e in zip(range(10), Draft202012Validator(schema).iter_errors(value))]


# ------------------------------------------------------------------ proposals
def _plain(x: str) -> str:
    return re.sub(r"[\W_]+", "", x).lower()


def _same(a: dict, b: dict) -> bool:
    return {_plain(c["text"]) for c in a["changes"]} == {_plain(c["text"]) for c in b["changes"]}


def accept_proposals(draft: Any, *, issues: set[str], previous: list[dict]) -> Checked:
    wrong = shape_errors(PROPOSALS_SCHEMA, draft)
    if wrong:
        return Checked(problems=wrong)
    if len(draft["proposals"]) != 2:
        return Checked(problems=[f"要剛好兩個方案，現在是 {len(draft['proposals'])} 個"])
    out, problems = [], []
    for label, p in zip("AB", draft["proposals"]):
        def bad(what: str) -> None:
            problems.append(f"方案 {label}：{what}")
        if not all(p[k].strip() for k in ("title", "summary", "expectedEffect", "tradeoff")):
            bad("title、summary、expectedEffect、tradeoff 都要有內容")
        if not 1 <= len(p["changes"]) <= 3:
            bad("修改要 1 到 3 項")
        changes = []
        for c in p["changes"]:
            ids = list(dict.fromkeys(c["issueIds"]))
            if not 0 < len(c["text"].strip()) <= 4000:
                bad("修改的說明是空的或太長")
            if not ids or not set(ids) <= issues:
                bad(f"「{c['text'][:40]}」要對應至少一個清單裡的問題編號，不能用其他編號")
            changes.append({"text": c["text"].strip(), "issue_ids": ids})
        if overclaims(p["title"], p["summary"], p["expectedEffect"], p["tradeoff"], *(c["text"] for c in p["changes"])):
            bad("文字推論了真人的比例、注意力、感受、時間或轉換率，請只寫重新測試時看得到的結果")
        out.append({"id": f"prp_{uuid.uuid4()}", "label": label, "title": p["title"].strip(), "summary": p["summary"].strip(), "changes": changes,
                    "expected_effect": p["expectedEffect"].strip(), "unverified": [x.strip() for x in p["unverified"] if x.strip()], "tradeoff": p["tradeoff"].strip()})
    if not problems and _same(*out):
        problems.append("兩個方案的修改完全相同，做法要真的不同")
    if problems:
        return Checked(problems=problems)
    again = [p["label"] for p in out if any(_same(p, old) for old in previous)]
    shared = {_plain(c["text"]) for c in out[0]["changes"]} & {_plain(c["text"]) for c in out[1]["changes"]}
    # usable, but asked again
    return Checked(out, [f"方案 {x} 和之前提過的相同，請換一個做法" for x in again] + (["兩個方案有相同的修改，請換成不同的做法"] if shared else []))


_ISSUE = ("id", "severity", "title", "observed_fact", "impact", "possible_cause", "recommendation")


def generate_proposals(*, project_brief: str, issues: list[dict], source_files: Iterable[dict] = (), previous: Iterable[dict] = (), note: Optional[str] = None,
                       state: Optional[dict] = None) -> dict:
    version, _, template = prompt(PROPOSALS)
    previous = list(previous)
    text = fill(template, {"project_brief": project_brief, "issues": [{k: x[k] for k in _ISSUE if k in x} for x in issues], "source_files": {f["path"]: f["content"] for f in source_files},
                           "previous_proposals": [{"title": p["title"], "changes": [c["text"] for c in p["changes"]]} for p in previous], "user_note": note})
    ids = [x["id"] for x in issues]
    asked = ask(PROPOSALS, [{"type": "text", "text": text}], PROPOSALS_SCHEMA, lambda d: accept_proposals(d, issues=set(ids), previous=previous), agent=AGENT, state=state, mock=_mock(ids[0]))
    return {"proposals": asked.value, "prompt_version": f"{PROPOSALS}-{version}", "models": asked.models, "cost_usd": asked.cost_usd}


def _mock(issue: str) -> dict:
    return {"proposals": [{"title": f"示意方案 {x}", "summary": "（示意資料，未呼叫模型）", "changes": [{"text": f"示意修改 {x}", "issueIds": [issue]}], "expectedEffect": "示意", "unverified": [], "tradeoff": "示意"}
                          for x in ("一", "二")]}


# ------------------------------------------------------------------ edits
# The same rule as 1→100 src/server/revision/edits.ts. It reads what a browser would: \/ and \ as /, escapes and entities decoded, the part
# before @ not a host. An address put together at run time cannot be seen here; the tester's network rules stop those.
_ESCAPED = re.compile(r"\\u\{([0-9a-f]{1,6})\}|\\u([0-9a-f]{4})|\\x([0-9a-f]{2})|&#x([0-9a-f]{1,6});?|&#([0-9]{1,7});?|&(sol|bsol|colon|commat|period|quot|apos|tab|newline);", re.I)
_ENTITY = {"sol": "/", "bsol": "\\", "colon": ":", "commat": "@", "period": ".", "quot": '"', "apos": "'", "tab": "\t", "newline": "\n"}
_WITH_SCHEME = re.compile(r"""\b(?:https?|wss?|ftp):((?:[\t\r\n]*[\\/])*)[\t\r\n]*([^\s"'`<>()\\/?#,;]+)""", re.I)
_WITHOUT_SCHEME = re.compile(r"""["'`(=]\s*[\\/]{2,}([^\s"'`<>()\\/?#,;]+)""")
_NAME = re.compile(r"[^\s.]+(?:\.[^\s.]+)+\.?|localhost|\[.*\]?", re.I)


def _decoded(text: str) -> str:
    def one(m: re.Match) -> str:
        if m[6]:
            return _ENTITY[m[6].lower()]
        code = int(m[5]) if m[5] else int(m[1] or m[2] or m[3] or m[4], 16)
        return chr(code) if code < 0x110000 else ""
    return _ESCAPED.sub(one, text)


def _host(authority: str) -> str:
    """Without the user part and the port."""
    return re.sub(r":\d*$", "", authority.rsplit("@", 1)[-1]).lower()


def _hosts(text: str) -> list[str]:
    text = _decoded(text)
    found = [(_host(m[2]), len(re.sub(r"\s", "", m[1])) >= 2) for m in _WITH_SCHEME.finditer(text)]
    found += [(_host(m[1]), False) for m in _WITHOUT_SCHEME.finditer(text)]
    return [h for h, sure in found if h and (sure or _NAME.fullmatch(h))]


def _crlf(text: str) -> bool:
    return "\r\n" in text and not re.search(r"(^|[^\r])\n", text)


def for_model(text: str) -> str:
    """A file that uses Windows line ends throughout is shown with plain ones and written back as it was."""
    return text.replace("\r\n", "\n") if _crlf(text) else text


def _short(text: str) -> str:
    return text if len(text) <= 60 else text[:60] + "…"


def apply_edits(items: list[dict], files: dict[str, str], edits: list[dict]) -> tuple[dict[str, str], list[str]]:
    """(changed files, problems). All or nothing: with any problem the first value is {}. items: confirmedPlanItems; files: path → content."""
    work = {p: for_model(t) for p, t in files.items()}
    by_id = {i["planItemId"]: i for i in items}
    known = set(_hosts("\n".join([*files.values(), *(i[k] for i in items for k in ("purpose", "approach", "expectedEffect"))])))
    problems: list[str] = []
    done: dict[str, set[str]] = {}
    for n, e in enumerate(edits, 1):
        item, path = by_id.get(e["planItemId"]), e["path"]
        if item is None or path not in work or path not in item["files"]:
            problems.append(f"第 {n} 筆：不是已確認的項目或檔案（{_short(e['planItemId'])}、{_short(path)}）")
            continue
        old, new = (e[k].replace("\r\n", "\n") if _crlf(files[path]) else e[k] for k in ("oldText", "newText"))
        added = next((h for h in _hosts(new) if h not in known), None)
        if added:
            problems.append(f"第 {n} 筆：加入了計畫沒有寫明的外部網址（{_short(added)}）")
            continue
        at = work[path].find(old) if old else -1
        if at < 0:
            problems.append(f"第 {n} 筆：在 {path} 找不到 oldText「{_short(old)}」")
        elif work[path].find(old, at + 1) >= 0:
            problems.append(f"第 {n} 筆：oldText「{_short(old)}」在 {path} 出現不只一次")
        elif old != new:
            edited = work[path][:at] + new + work[path][at + len(old):]
            added = next((h for h in _hosts(edited) if h not in known), None)       # half of the address may have been there already
            if added:
                problems.append(f"第 {n} 筆：改完後多出計畫沒有寫明的外部網址（{_short(added)}）")
                continue
            work[path] = edited
            done.setdefault(path, set()).add(e["planItemId"])
    changed = {p: t for p, t in work.items() if t != for_model(files[p])}
    finished = set().union(*(done.get(p, set()) for p in changed))
    problems += [f"「{_short(i['purpose'])}」沒有完成任何修改" for i in items if i["planItemId"] not in finished]
    return ({} if problems else {p: t.replace("\n", "\r\n") if _crlf(files[p]) else t for p, t in changed.items()}), problems


def accept_edits(draft: Any, *, items: list[dict], files: dict[str, str]) -> Checked:
    wrong = contracts.errors("model-outputs.schema.json#/$defs/fileEdits", draft)
    if wrong:
        return Checked(problems=wrong)
    _, problems = apply_edits(items, files, draft["edits"])
    return Checked(problems=problems) if problems else Checked(draft["edits"])


def generate_edits(*, plan_items: list[dict], source_files: list[dict], note: Optional[str] = None, problem: Optional[str] = None, previous_edits: Iterable[dict] = (),
                   state: Optional[dict] = None) -> dict:
    wrong = contracts.errors("model-inputs.schema.json#/$defs/confirmedPlanItems", plan_items, 1)
    if wrong:
        raise ValueError(f"計畫項目不符合契約：{wrong[0]}")
    listed = {p for i in plan_items for p in i["files"]}
    files = {f["path"]: f["content"] for f in source_files if f["path"] in listed}
    if listed - set(files):
        raise ValueError(f"計畫列出沒有提供的檔案：{sorted(listed - set(files))[0]}")
    version, _, template = prompt(EDITS)
    text = fill(template, {"confirmed_plan_items": plan_items, "source_files": {p: for_model(t) for p, t in files.items()}, "user_note": note, "previous_edits": list(previous_edits), "problem": problem})
    asked = ask(EDITS, [{"type": "text", "text": text}], contracts.output_schema("fileEdits"), lambda d: accept_edits(d, items=plan_items, files=files), agent=AGENT, state=state,
                mock=_mock_edits(plan_items, files), longest=32_000)
    return {"edits": asked.value, "prompt_version": f"{EDITS}-{version}", "models": asked.models, "cost_usd": asked.cost_usd}


def _mock_edits(items: list[dict], files: dict[str, str]) -> dict:
    """Offline: a comment at a place that is there only once, one per item."""
    out = []
    for i in items:
        for p in i["files"]:
            spot = next((t for t in ("</title>", "</body>") if files[p].count(t) == 1), None)
            if spot:
                out.append({"planItemId": i["planItemId"], "path": p, "oldText": spot, "newText": f"{spot}<!-- 示意修改 -->"})
                break
    return {"edits": out}
