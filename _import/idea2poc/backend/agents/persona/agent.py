"""Test personas: gives the people of the debate (0→1), or new ones (uploaded site), a way of working.

Who a person is (name, role, age, background, quotes) is copied by the program and never written by the model. Returns the public fields of
app/testing/schemas.py TestPersona."""
from __future__ import annotations

import uuid
from typing import Any, Optional

from ..testing import contracts, strategy
from ..testing.asking import Checked, ask, fill, image, prompt

AGENT, PROMPT = "persona", "persona-strategy"
DEFAULT_COUNT, MAX_COUNT = 6, 8


def accept(draft: Any, *, count: int, base: list[dict]) -> Checked:
    wrong = contracts.errors("model-outputs.schema.json#/$defs/personaDraft", draft)
    if wrong:
        return Checked(problems=wrong)
    if len(draft["personas"]) != count:
        return Checked(problems=[f"要剛好 {count} 位，現在是 {len(draft['personas'])} 位"])
    out, problems = [], []
    for i, p in enumerate(draft["personas"]):
        who = base[i] if base else {}
        if base and p["name"].strip() != who["name"].strip():
            # a strategy written for one person must not end up on another
            problems.append(f"第 {i + 1} 位應該是「{who['name'][:100]}」，現在是「{p['name'][:100]}」；請照既有人物的順序與名稱")
            continue
        full = {"personaId": f"per_{uuid.uuid4()}", **p}
        problems += [f"第 {i + 1} 位 {e}" for e in contracts.errors("persona-set.schema.json#/$defs/persona", full)]
        out.append({"id": full["personaId"], "source_persona_id": who.get("id"), "name": p["name"].strip(), "role": who.get("role") or "", "age": who.get("age"),
                    "background": who.get("background") or "", "grounded_in": who.get("grounded_in") or [], "is_synthetic": True, "goal": p["goal"].strip(),
                    "product_familiarity": p["productFamiliarity"], "operation_experience": p["operationExperience"], "exploration_patience": p["explorationPatience"],
                    "strategy": strategy.strategy_out(p["strategy"]), "strategy_summary": p["strategySummary"].strip()})
    if problems:
        return Checked(problems=problems)
    # Too alike is worth asking again, but a draft the user can edit is better than none.
    return Checked({"personas": out, "assumptions": [a.strip() for a in draft["assumptions"] if a.strip()]}, strategy.diversity_problems([p["strategy"] for p in draft["personas"]]))


def generate_personas(*, project_brief: str, base: Optional[list[dict]] = None, count: int = DEFAULT_COUNT, start_page: Optional[dict] = None,
                      screenshot: Optional[bytes] = None, note: Optional[str] = None, previous: Optional[list[dict]] = None, state: Optional[dict] = None) -> dict:
    """base: the debate personas (shared.schemas Persona as dicts); they decide the number, the first 8 are used. Without them, `count` new ones.
    → {personas, assumptions, warnings, prompt_version, models, cost_usd}. warnings: still too alike, for the user to adjust."""
    base = list(base or [])[:MAX_COUNT]
    count = len(base) or count
    if not 1 <= count <= MAX_COUNT:
        raise ValueError(f"人數要是 1 到 {MAX_COUNT}")
    if start_page is not None and (wrong := contracts.errors("observation.schema.json", start_page)):
        raise ValueError(f"起始頁內容不符合契約：{wrong[0]}")
    version, _, template = prompt(PROMPT)
    # No age: the prompt forbids using it, so it is not sent.
    people = [{"name": p["name"], "role": p.get("role") or "", "background": p.get("background") or ""} for p in base]
    text = fill(template, {"project_brief": project_brief, "persona_count": count, "base_personas": people, "user_note": note, "previous_personas": [strategy.persona_in(p) for p in previous or []], "start_page_observation": start_page})
    asked = ask(PROMPT, ([image(screenshot)] if screenshot else []) + [{"type": "text", "text": text}], contracts.output_schema("personaDraft"),
                lambda d: accept(d, count=count, base=base), agent=AGENT, state=state, mock=_mock(count, base))
    return {**asked.value, "warnings": asked.problems, "prompt_version": f"{PROMPT}-{version}", "models": asked.models, "cost_usd": asked.cost_usd}


def _mock(count: int, base: list[dict]) -> dict:
    """Offline: ways of working that pass the diversity check for any count."""
    ways = [("viewport_first", "search_first", "literal", 1, 2, False), ("full_page_first", "navigation_first", "inferential", 2, 6, True),
            ("viewport_first", "content_first", "inferential", 3, 4, True), ("full_page_first", "search_first", "literal", 3, 6, False),
            ("viewport_first", "navigation_first", "literal", 2, 4, False), ("full_page_first", "content_first", "inferential", 1, 2, False),
            ("viewport_first", "search_first", "inferential", 2, 6, True), ("full_page_first", "navigation_first", "literal", 1, 4, True)]
    keys = ("scanScope", "entryPreference", "labelMatching", "switchAfter", "giveUpAfter", "reviewBeforeSubmit")
    level = {2: "low", 4: "medium", 6: "high"}
    return {"personas": [{"name": base[i]["name"] if base else f"示意人設 {i + 1}", "goal": "（示意資料，未呼叫模型）完成這個網站最主要的一件事", "productFamiliarity": "medium",
                          "operationExperience": "medium", "explorationPatience": level[w[4]], "strategy": dict(zip(keys, w)), "strategySummary": "示意資料：用來檢查流程"}
                         for i, w in enumerate(ways[:count])], "assumptions": []}
