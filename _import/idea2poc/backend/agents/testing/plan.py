"""Test plan: 1–5 tasks every persona does. Returns the public fields of app/testing/schemas.py TestTask / ReviewItem."""
from __future__ import annotations

import re
import uuid
from typing import Any, Optional

from . import contracts, strategy
from .asking import Asked, Checked, ask, fill, image, prompt

AGENT, PROMPT = "testing", "test-plan"
DEFAULT_TASKS, MAX_TASKS = 1, 5
MAX_ACTIONS, NO_PROGRESS_LIMIT = 30, 4          # same defaults as TestTask


def _schema() -> dict:
    """taskDraft of the contract without what this version does not have: login, order between tasks, scope text."""
    full = contracts.output_schema("taskDraft")
    item = full["properties"]["tasks"]["items"]
    keep = {k: item["properties"][k] for k in ("name", "goal", "availableData", "successCriteria", "stopBoundaries")}
    criterion = keep["successCriteria"]["items"]
    check = {"type": "string", "enum": ["visible_text", "semantic"]}            # the model must not guess addresses
    keep["successCriteria"] = {**keep["successCriteria"], "items": {**criterion, "properties": {**criterion["properties"], "check": check}}}
    keep["acceptanceRefs"] = {"type": "array", "items": {"type": "string"}}
    return {**full, "properties": {**full["properties"], "tasks": {"type": "array", "minItems": 1, "items":
            {**item, "required": list(keep), "properties": keep}}}}


def _clean(xs: list[str]) -> list[str]:
    return [x.strip() for x in xs if x.strip()]


def _id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4()}"


def _task(t: dict, n: int, refs: set[str], problems: list[str]) -> dict:
    """One task in the public form; whatever breaks a rule is written to problems."""
    def bad(what: str) -> None:
        problems.append(f"第 {n} 個任務：{what}")
    for key, most in (("name", 200), ("goal", 4000)):
        if not 0 < len(t[key].strip()) <= most:
            bad(f"{key} 是空的或超過 {most} 字")
    criteria = []
    for c in t["successCriteria"]:
        expected = (c["expected"] or "").strip() or None
        if (c["check"] == "semantic") != (expected is None):
            bad("semantic 的 expected 要填 null；visible_text 一定要填 expected")
        if not 0 < len(c["description"].strip()) <= 4000 or len(expected or "") > 4000:
            bad("成功條件是空的或太長")
        criteria.append({"id": _id("crt"), "description": c["description"].strip(), "check": c["check"], "expected": expected})
    if not 1 <= len(criteria) <= 5:
        bad("成功條件要 1 到 5 條")
    unknown = [r for r in t["acceptanceRefs"] if r not in refs]
    if unknown:
        bad(f"acceptanceRefs 的 {'、'.join(unknown)[:200]} 不在驗收條件裡")
    boundaries = [{"id": _id("bnd"), "description": b["description"].strip(), "blocked_labels": list(dict.fromkeys(_clean(b["blockedLabels"])))} for b in t["stopBoundaries"]]
    if len(boundaries) > 10 or any(not b["description"] or not 1 <= len(b["blocked_labels"]) <= 20 or any(len(x) > 200 for x in b["blocked_labels"]) for b in boundaries):
        bad("stopBoundaries 最多 10 條，每條要有說明與 1 到 20 個按鈕文字")
    data = _clean(t["availableData"])
    if len(data) > 20 or any(len(x) > 4000 for x in data):
        bad("availableData 最多 20 項")
    return {"id": _id("tsk"), "name": t["name"].strip(), "goal": t["goal"].strip(), "available_data": data, "start_path": "/", "success_criteria": criteria,
            "acceptance_refs": list(dict.fromkeys(t["acceptanceRefs"])), "max_actions": MAX_ACTIONS, "no_progress_limit": NO_PROGRESS_LIMIT, "stop_boundaries": boundaries}


def accept(draft: Any, *, count: int, refs: set[str], start_text: str = "", data_counts: Optional[dict[str, int]] = None) -> Checked:
    from jsonschema import Draft202012Validator
    wrong = [f"{'/'.join(map(str, e.absolute_path))}：{e.message[:200]}" for e in Draft202012Validator(_schema()).iter_errors(draft)]
    if wrong:
        return Checked(problems=wrong)
    problems: list[str] = []
    if len(draft["tasks"]) != count:
        problems.append(f"任務要剛好 {count} 個，現在是 {len(draft['tasks'])} 個")
    tasks = [_task(t, i, refs, problems) for i, t in enumerate(draft["tasks"], 1)]
    items = []
    for kind, key, text in (("missing_condition", "missingConditions", lambda x: f"{x['condition'].strip()}（需要你提供：{x['neededFromUser'].strip()}）"),
                            ("leak_risk", "leakRisks", lambda x: x["text"].strip())):
        for x in draft[key]:
            if not 1 <= x["taskNumber"] <= len(tasks):
                problems.append(f"{key} 的 taskNumber {x['taskNumber']} 不存在")
            else:
                items.append({"kind": kind, "task_id": tasks[x["taskNumber"] - 1]["id"], "message": text(x)[:4000]})
    if problems:
        return Checked(problems=problems)
    # Usable, but asked again; what is still there afterwards is shown to the user.
    weak = weak_criteria(tasks, start_text) + too_many(tasks, data_counts or {}, start_text) + unchecked_amounts(tasks)
    return Checked({"tasks": tasks, "review_items": items + [x for x, _ in weak]}, [x for _, x in weak])


def weak_criteria(tasks: list[dict], start_text: str) -> list[tuple[dict, str]]:
    """[(review item, what the model is told)]: a fixed text that may be on the page without this task having done anything."""
    def plain(text: str) -> str:
        return re.sub(r"\s+", "", text)
    out = []
    for n, t in enumerate(tasks, 1):
        for c in t["success_criteria"]:
            text = plain(c["expected"] or "")
            why = "在起始頁就看得到" if text and text in plain(start_text) else "只是任務提供的資料，網站上可能本來就有" if text and any(text in plain(d) for d in t["available_data"]) else None
            if why:
                out.append(({"kind": "missing_condition", "task_id": t["id"], "message": f"成功條件的文字「{c['expected']}」{why}，舊資料也可能符合（需要你提供：能認出這次結果的條件，例如日期或狀態）"[:4000]},
                            f"第 {n} 個任務：expected「{c['expected'][:100]}」{why}，不能證明這次有完成；改用 semantic，寫出能認出這次結果的組合"))
    return out


DATE = re.compile(r"(?:(\d{4})\s*[-/.年]\s*)?(\d{1,2})\s*[-/月]\s*(\d{1,2})(?!\d)")


def _dates(text: str) -> set[tuple[int, int]]:
    return {(int(m), int(d)) for _, m, d in DATE.findall(text) if 1 <= int(m) <= 12 and 1 <= int(d) <= 31}


def unseen_dates(tasks: list[dict], known: str) -> list[dict]:
    """A date nobody has seen on the site may have nothing available, and then the test only shows that. Ask the user, do not reject."""
    seen, items = _dates(known), []
    for t in tasks:
        odd = [x for x in t["available_data"] if _dates(x) - seen]
        if odd:
            items.append({"kind": "missing_condition", "task_id": t["id"],
                          "message": f"「{'、'.join(odd)}」的日期沒有出現在簡介或起始頁（需要你提供：確認網站在這一天有符合條件的資料，否則任務做不到）"[:4000]})
    return items


# "挑出 20 道", "要選的數量：20 道". People, money and time are not amounts of what the site has.
_COUNTER = r"(?:張|筆|個(?!月|小時|星期|禮拜)|件|份|本|項|則|部|首|家|間|顆|組|支|隻|款|篇|道|集|封|堂|場|棟|台|輛|盒|包|種)"
_AMOUNT = re.compile(rf"(?:挑|選|勾|收藏|留下|保留|下載|匯出|整理|找出|找到|瀏覽)[^，。；！？\n]{{0,12}}?(?<!\d)(\d[\d,]*)\s*({_COUNTER})")
_TOTAL = re.compile(rf"(?:共|全部|總共|總計)\s*(?:有\s*)?(\d[\d,]*)\s*({_COUNTER})")
MANY = 5                    # up to this many: not worth a question when the page does not say how many there are


def _amounts(t: dict) -> list[tuple[int, str]]:
    texts = [t["goal"], *t["available_data"], *(x for c in t["success_criteria"] for x in (c["description"], c["expected"]) if x)]
    return list(dict.fromkeys((int(n.replace(",", "")), unit) for x in texts for n, unit in _AMOUNT.findall(x)))


def _has(unit: str, data_counts: dict[str, int], start_text: str) -> Optional[int]:
    """At most how many the site has: the prototype's own data, or a total the page states. None: nobody knows."""
    return max(data_counts.values()) if data_counts else max((int(n.replace(",", "")) for n, u in _TOTAL.findall(start_text) if u == unit), default=None)


def too_many(tasks: list[dict], data_counts: dict[str, int], start_text: str) -> list[tuple[dict, str]]:
    """[(review item, what the model is told)]: the task wants more than there is, so every persona can only give up."""
    out = []
    for n, t in enumerate(tasks, 1):
        for want, unit in _amounts(t):
            has = _has(unit, data_counts, start_text)
            if has is not None and want > has:
                out.append(({"kind": "missing_condition", "task_id": t["id"], "message": f"任務要 {want} {unit}，但網站最多只有 {has} 筆資料，做不到（需要你提供：把數量改成 {has} 以下，或先讓網站有足夠的資料）"},
                            f"第 {n} 個任務：要 {want} {unit}，但網站最多只有 {has} 筆資料，做不到；把數量改成做得到的，任務目標、資料與成功條件要一致"))
    return out


_HAN = dict(zip(range(1, 11), "一二三四五六七八九十"))


def unchecked_amounts(tasks: list[dict]) -> list[tuple[dict, str]]:
    """[(review item, what the model is told)]: the goal names an amount and no criterion does, so doing part of it counts as done."""
    out = []
    for n, t in enumerate(tasks, 1):
        checked = " ".join(x for c in t["success_criteria"] for x in (c["description"], c["expected"]) if x)
        numbers = {int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", checked)}
        for amount, unit in dict.fromkeys((int(x.replace(",", "")), u) for x, u in _AMOUNT.findall(t["goal"])):
            if amount > 1 and amount not in numbers and not (amount in _HAN and _HAN[amount] in checked or amount == 2 and "兩" in checked):
                out.append(({"kind": "missing_condition", "task_id": t["id"], "message": f"任務要 {amount} {unit}，但成功條件沒有核對數量，少做幾{unit}也會算完成（需要你提供：在成功條件寫出「{amount} {unit}」）"},
                            f"第 {n} 個任務：目標要 {amount} {unit}，但沒有成功條件核對這個數量；請寫一條包含「{amount} {unit}」的成功條件"))
    return out


def unseen_amounts(tasks: list[dict], data_counts: dict[str, int], start_text: str) -> list[dict]:
    """Many are wanted and nothing says how many there are: ask the user, do not reject."""
    return [{"kind": "missing_condition", "task_id": t["id"], "message": f"看不出網站有沒有 {want} {unit}（需要你提供：確認資料夠多，否則任務做不到）"}
            for t in tasks for want, unit in _amounts(t) if want > MANY and _has(unit, data_counts, start_text) is None]


def generate_plan(*, project_brief: str, personas: list[dict], start_page: dict, screenshot: Optional[bytes] = None, acceptance_criteria: Optional[list[dict]] = None,
                  count: int = DEFAULT_TASKS, data_counts: Optional[dict[str, int]] = None, note: Optional[str] = None, previous: Optional[list[dict]] = None, state: Optional[dict] = None) -> dict:
    """personas: confirmed, public form. start_page / screenshot: tester's /internal/observe. acceptance_criteria: [{id, description}].
    data_counts: how many records of each kind the prototype starts with; empty for a site we did not build.
    → {tasks, review_items, prompt_version, models, cost_usd}; LLMError when nothing usable came back."""
    if not 1 <= count <= MAX_TASKS:
        raise ValueError(f"任務數要是 1 到 {MAX_TASKS}")
    wrong = contracts.errors("observation.schema.json", start_page)
    if wrong:
        raise ValueError(f"起始頁內容不符合契約：{wrong[0]}")
    criteria = [{"id": c["id"], "description": c["description"]} for c in acceptance_criteria or []]
    version, _, template = prompt(PROMPT)
    text = fill(template, {"project_brief": project_brief, "task_count": count, "acceptance_criteria": criteria,
                           "confirmed_personas": [strategy.persona_in(p) for p in personas], "user_note": note, "previous_tasks": [strategy.task_in(t, with_ids=False) for t in previous or []], "start_page_observation": start_page})
    asked: Asked = ask(PROMPT, ([image(screenshot)] if screenshot else []) + [{"type": "text", "text": text}], _schema(),
                       lambda d: accept(d, count=count, refs={c["id"] for c in criteria}, start_text=start_page["visibleText"], data_counts=data_counts), agent=AGENT, state=state, mock=_mock(count))
    tasks = asked.value["tasks"]
    known = "\n".join([project_brief, note or "", start_page["visibleText"], *(c["description"] for c in criteria)])
    return {"tasks": tasks, "review_items": asked.value["review_items"] + unseen_dates(tasks, known) + unseen_amounts(tasks, data_counts or {}, start_page["visibleText"]) + strategy.review_items(tasks, personas, strategy.visible_labels(start_page)),
            "prompt_version": f"{PROMPT}-{version}", "models": asked.models, "cost_usd": asked.cost_usd}


def _mock(count: int) -> dict:
    return {"tasks": [{"name": f"示意任務 {i}", "goal": "（示意資料，未呼叫模型）完成這個網站最主要的一件事。", "availableData": [], "acceptanceRefs": [], "stopBoundaries": [],
                       "successCriteria": [{"description": "畫面上看得到事情已經完成", "check": "semantic", "expected": None}]} for i in range(1, count + 1)],
            "missingConditions": [], "leakRisks": []}
