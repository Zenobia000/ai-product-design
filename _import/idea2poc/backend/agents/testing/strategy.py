"""Program checks on personas and tasks (1→100 rules R05 and the review items). Values are camelCase, as in the contract."""
from __future__ import annotations

import re
from typing import Any, Iterable, Optional

from . import contracts


def diversity_problems(strategies: list[dict]) -> list[str]:
    """How the personas' ways of working are too alike. 1→100 checked exactly six; here 1–8, so with two people a field may be equal
    (both rules together would ask them to differ in all six)."""
    cat = contracts.catalog()
    fields = [(f["field"], f["label"]) for f in cat["fields"]]
    out = [f"第 {i + 1} 位與第 {j + 1} 位的做事方式太相似，至少要有 {cat['minDifferentFieldsPerPair']} 項不同"
           for i, a in enumerate(strategies) for j, b in enumerate(strategies) if i < j
           and sum(a[f] != b[f] for f, _ in fields) < cat["minDifferentFieldsPerPair"]]
    if len(strategies) >= 3:
        out += [f"「{label}」每一位都相同" for f, label in fields if len({s[f] for s in strategies}) < cat["minValuesPerField"]]
    return out


_STEPS = re.compile(r"(左|右)(上|下)角|點(擊|選)?.*(按鈕|選單|「)|按下|再按|網址列|頁尾|導覽列")


def leak_lint(goal: str, visible_labels: Iterable[str]) -> Optional[str]:
    """Does the goal give away steps, positions or names on the screen? A hint for the user; it blocks nothing."""
    if _STEPS.search(goal):
        return "任務目標像是在說明位置或操作步驟，可能透露答案。請只寫要達成什麼。"
    # one-character labels turn up in ordinary sentences by chance
    label = max((x.strip() for x in visible_labels if len(x.strip()) > 1 and x.strip() in goal), key=len, default=None)
    return f"任務目標提到畫面上的「{label[:200]}」，可能透露入口。請改用意思相同的一般說法。" if label else None


def visible_labels(observation: Optional[dict]) -> list[str]:
    return [e["visibleLabel"] for e in (observation or {}).get("elements", []) if (e.get("visibleLabel") or "").strip()]


def review_items(tasks: list[dict], personas: list[dict], labels: Iterable[str]) -> list[dict]:
    """The items the program adds; computed again on every save. tasks / personas: the public (snake_case) form."""
    labels, out = list(labels), []
    for t in tasks:
        leak = leak_lint(t["goal"], labels)
        if leak:
            out.append({"kind": "leak_risk", "task_id": t["id"], "message": leak})
        # equal is too late as well: the attempt stops at the N-th time, before the persona may switch
        late = [p["name"] for p in personas if p["strategy"]["switch_after"] >= t["no_progress_limit"]]
        if late:
            out.append({"kind": "strategy_limit_conflict", "task_id": t["id"], "message":
                        f"這個任務連續 {t['no_progress_limit']} 次沒有進展就會停止，但{'、'.join(f'「{n}」' for n in late)}也要至少這麼多次沒反應才換方法，這項做事方式來不及生效。"})
    return out


_SNAKE = {"scanScope": "scan_scope", "entryPreference": "entry_preference", "labelMatching": "label_matching", "switchAfter": "switch_after",
          "giveUpAfter": "give_up_after", "reviewBeforeSubmit": "review_before_submit"}


def strategy_out(s: dict) -> dict:
    return {_SNAKE[k]: v for k, v in s.items()}


def persona_in(p: dict[str, Any], with_id: bool = False) -> dict:
    """The public persona → what a model may see: how they work, never age, role or background."""
    out = {"name": p["name"], "goal": p["goal"], "productFamiliarity": p["product_familiarity"], "operationExperience": p["operation_experience"],
           "explorationPatience": p["exploration_patience"], "strategy": {k: p["strategy"][v] for k, v in _SNAKE.items()}}
    return {"personaId": p["id"], **out} if with_id else out


def task_in(t: dict[str, Any], with_ids: bool = True) -> dict:
    """The public task → what a model may see. No address: the public form only has a path, and nothing is made up for it."""
    out = {"taskId": t["id"], "name": t["name"], "goal": t["goal"], "availableData": t["available_data"], "startPath": t["start_path"],
           "successCriteria": [{"criterionId": c["id"], "description": c["description"], "check": c["check"], "expected": c["expected"]} for c in t["success_criteria"]],
           "maxActions": t["max_actions"], "noProgressLimit": t["no_progress_limit"],
           "stopBoundaries": [{"boundaryId": b["id"], "description": b["description"], "blockedLabels": b["blocked_labels"]} for b in t["stop_boundaries"]]}
    if with_ids:
        return out
    return {**{k: out[k] for k in ("name", "goal", "availableData")}, "successCriteria": [{k: c[k] for k in ("description", "check", "expected")} for c in out["successCriteria"]],
            "stopBoundaries": [{k: b[k] for k in ("description", "blockedLabels")} for b in out["stopBoundaries"]]}
