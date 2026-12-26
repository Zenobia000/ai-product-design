"""The closing PRD. The model writes the prose; the program (app/iteration/closing_text.py) decides what counts as evidence, names every source, writes every number
and says what was not tested."""
from __future__ import annotations

from typing import Any, Optional

from backend.app.iteration import closing_text
from backend.app.testing import ai

from .analysis import overclaims
from .asking import Checked, ask, fill, prompt
from .revise import _TEXT, _list, _obj, shape_errors

AGENT, PROMPT = "testing", "closing-prd"
_BASIS = _obj(**{k: _list(_TEXT) for k in closing_text.KINDS})
SCHEMA = _obj(problem=_TEXT, problemBasis=_BASIS, users=_TEXT, solution=_TEXT, unverified=_list(_TEXT),
              requirements=_list(_obj(text=_TEXT, acceptance=_list(_TEXT), basis=_BASIS)))


def accept(draft: Any, known: dict) -> Checked:
    wrong = shape_errors(SCHEMA, draft)
    if wrong:
        return Checked(problems=wrong)
    problems, soft = [], []
    if not all(draft[k].strip() for k in ("problem", "users", "solution")):
        problems.append("problem、users、solution 都要有內容")
    if not 1 <= len(draft["requirements"]) <= 12:
        problems.append("需求要 3 到 12 項")
    for n, r in enumerate(draft["requirements"], 1):
        if not r["text"].strip() or not 1 <= sum(bool(x.strip()) for x in r["acceptance"]) <= 5:
            problems.append(f"第 {n} 項需求：要有說明與 1 到 5 條驗收條件")
    for where, basis in [("problem", draft["problemBasis"]), *((f"第 {n} 項需求", r["basis"]) for n, r in enumerate(draft["requirements"], 1))]:
        if odd := closing_text.unknown(basis, known):
            soft.append(f"{where}引用了不存在的編號：{'、'.join(odd)[:200]}")
    if overclaims(draft["problem"], draft["users"], draft["solution"], *draft["unverified"], *(t for r in draft["requirements"] for t in (r["text"], *r["acceptance"]))):
        problems.append("文字推論了真人的比例、注意力、感受、時間或轉換率，請拿掉")
    return Checked(problems=problems + soft) if problems else Checked(draft, soft)      # a made-up number never becomes a source: closing_text drops it


def _rounds(i: ai.ClosingIn) -> list[dict]:
    """The same numbers as closing_text.index: R2-P1 is problem 1 of round 2."""
    return [{"round": r["round"], "targetVersion": r["target_version"],
             "attempts": [{"id": f"R{r['round']}-A{n}", "task": x.get("task_name"), "outcome": closing_text.OUTCOME[x["outcome"]]}
                          for n, x in enumerate((x for x in r.get("results") or [] if x.get("outcome") in closing_text.OUTCOME), 1)],
             "issues": [{"id": f"R{r['round']}-P{n}", **{k: x.get(k) for k in ("severity", "title", "observed_fact", "impact")}} for n, x in enumerate(r.get("issues") or [], 1)]} for r in i.runs]


def generate_closing(i: ai.ClosingIn, *, project_brief: str, state: Optional[dict] = None) -> ai.ClosingOut:
    """i.human_testimonies: every one the project has; those that may not be sent are left out here and counted."""
    version, _, template = prompt(PROMPT)
    known = closing_text.index(i)
    made = [{"fromVersion": r["base_version"], "toVersion": r.get("to_version"), "userNote": r.get("note"), "changes": [c["text"] for c in r.get("changes") or []],
             "notDone": [x["text"] for x in r.get("not_done") or []], "unverified": r.get("unverified") or []} for r in closing_text.completed(i)]
    text = fill(template, {"project_brief": project_brief, "acceptance_criteria": [{"id": c["id"], "description": c["description"]} for c in i.product.acceptance_criteria],
                           "features": i.features, "revisions": made, "runs": _rounds(i), "user_note": i.note.strip() or None,
                           "human_testimonies": [{"id": t["id"], "quote": t["quote"]} for t in i.human_testimonies if closing_text.may_send(t)]})
    asked = ask(PROMPT, [{"type": "text", "text": text}], SCHEMA, lambda d: accept(d, known), agent=AGENT, state=state, mock=_MOCK)
    return closing_text.build(i, asked.value, models=asked.models, prompt_version=f"{PROMPT}-{version}")


_NO = {k: [] for k in closing_text.KINDS}
_MOCK = {"problem": "（示意資料，未呼叫模型）", "problemBasis": _NO, "users": "示意", "solution": "示意", "unverified": [],
         "requirements": [{"text": "示意需求", "acceptance": ["示意驗收條件"], "basis": _NO}]}
