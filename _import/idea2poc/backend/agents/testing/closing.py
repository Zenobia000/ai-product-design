"""The closing PRD. The model writes the prose; the program (app/iteration/closing_text.py) decides what counts as evidence, names every source, writes every number
and says what was not tested."""
from __future__ import annotations

import re
from typing import Any, Optional

from backend.app.iteration import closing_text
from backend.app.testing import ai

from .asking import Checked, ask, fill, prompt
from .revise import _TEXT, _list, _obj, shape_errors

AGENT, PROMPT = "testing", "closing-prd"
_BASIS = _obj(**{k: _list(_TEXT) for k in closing_text.KINDS})
SCHEMA = _obj(problem=_TEXT, problemBasis=_BASIS, users=_TEXT, solution=_TEXT, unverified=_list(_TEXT),
              requirements=_list(_obj(text=_TEXT, acceptance=_list(_TEXT), basis=_BASIS)))


# Conclusions a simulated test cannot give. Not the report's rules (analysis.overclaims): a PRD also describes the product, which may well be about attention or sales.
_CLAIMS = [re.compile(p) for p in (
    r"\d\s*[%％]\s*的?\s*(真實|實際)?(使用者|用戶|真人|訪客|人)", r"([\d一二兩三四五六七八九十半]\s*成|分之[一二三四五六七八九十]+)\s*的?(使用者|用戶|真人|訪客)",
    r"(使用者|用戶|真人|人們)(都|也)?(沒有|沒|不會|未)注意到", r"真人(平均|大約|約|通常|會(?!不會)|也會|需要|感到|覺得)")]
_TERMS = re.compile(r"注意力|視線|(?:提高|提升|降低|影響|預測|增加|減少)[^，。；]{0,6}(轉換率|滿意度)")

# A result nobody measured ("version 3 raised conversion"). Never allowed, whatever the project says about itself. A feature about the subject ("tips for raising conversion") is not a result.
_T, _V, _THING = r"(?:轉換率|滿意度|注意力)", r"(?:提高|提升|降低|增加|減少|改善|上升|下降|變好)", r"(?:建議|功能|方法|工具|教學|技巧|問卷|文案)"
_ABOUT = rf"(?!{_THING}|的[^，。；與和]{{0,4}}{_THING})"
_RESULT = re.compile(rf"(?:第\s*\d+\s*版|這一?版|新版|最終版本|改版後|修改後|調整後|已經?|成功|明顯|大幅)[^。；\n]{{0,20}}(?:{_V}[^，。；]{{0,8}}{_T}{_ABOUT}|{_T}[^，。；]{{0,8}}{_V}{_ABOUT})"
                     rf"|{_V}了[^，。；]{{0,8}}{_T}|{_T}[^，。；]{{0,8}}{_V}了|{_T}[^，。；]{{0,10}}(?:\d|[一二兩三四五六七八九]成)"
                     rf"|{_T}[^，。；]{{0,8}}(?:翻倍|倍增){_ABOUT}|(?:\d|[一二兩三四五六七八九]成)[^，。；]{{0,6}}{_T}的?{_V}{_ABOUT}")
# "Clearly raised conversion" is a result even when what follows is a feature ("the feature that clearly raised conversion is sharing").
_DONE = re.compile(rf"(?:已經?|成功|明顯|大幅)地?{_V}[^，。；]{{0,8}}{_T}")
_ACHIEVED = re.compile(r"(?:達成|達到|實現|做到)了?\s*$")


def claims(text: str, ours: str, *, quoting: bool = True) -> bool:
    """ours: what the project itself says. Its own subject (attention, conversion) may be named; a number or a statement about people only word for word; a result never,
    unless it quotes the project's own words (quoting) and does not say they were achieved. Quotation marks around anything else change nothing."""
    cited = lambda m: quoting and m[1] in ours and _RESULT.search(m[1]) and not _ACHIEVED.search(m.string[:m.start()])
    unquoted = re.sub(r"「([^」]*)」", lambda m: "「」" if cited(m) else m[1], text)
    if _RESULT.search(unquoted) or _DONE.search(unquoted):
        return True
    text = re.sub(r"「[^」]*」", "「」", text)
    return any(m[0] not in ours for p in _CLAIMS for m in p.finditer(text)) or any((m[1] or m[0]) not in ours for m in _TERMS.finditer(text))


def _ours(i: ai.ClosingIn) -> str:
    """Not the user's note: an opinion about the document is no source."""
    return "\n".join([i.product.title, i.product.summary, *(c["description"] for c in i.product.acceptance_criteria), *(x for v in (i.features or {}).values() for x in v),
                      *(t["quote"] for t in closing_text.sent_testimonies(i))])


def accept(draft: Any, known: dict, ours: str = "", criteria: tuple[str, ...] = ()) -> Checked:
    """criteria: the project's own acceptance criteria. A requirement may repeat one word for word, targets included: that is the user's wish, not a finding."""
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
    if claims(draft["solution"], ours, quoting=False) or any(claims(t, ours) for t in (draft["problem"], draft["users"], *(t for r in draft["requirements"] for t in (r["text"], *r["acceptance"]) if t.strip() not in criteria))):      # solution says what was built: nothing to quote there. unverified says what is not known
        problems.append("文字推論了真人的比例、注意力、感受、時間或轉換率，或把轉換率、滿意度、注意力寫成已經改變的結果，請拿掉")
    return Checked(problems=problems + soft) if problems else Checked(draft, soft)      # a made-up number never becomes a source: closing_text drops it


def _rounds(i: ai.ClosingIn) -> list[dict]:
    """The same numbers as closing_text.index: R2-P1 is problem 1 of round 2."""
    return [{"round": r["round"], "targetVersion": r["target_version"],
             "attempts": [{"id": f"R{r['round']}-A{n}", "task": x.get("task_name"), "outcome": closing_text.OUTCOME[x["outcome"]]}
                          for n, x in enumerate((x for x in r.get("results") or [] if x.get("outcome") in closing_text.OUTCOME), 1)],
             "issues": [{"id": f"R{r['round']}-P{n}", **{k: x.get(k) for k in ("severity", "title", "observed_fact", "impact")}} for n, x in enumerate(r.get("issues") or [], 1)]} for r in closing_text.sent_runs(i)]


def generate_closing(i: ai.ClosingIn, *, project_brief: str, state: Optional[dict] = None) -> ai.ClosingOut:
    """i.human_testimonies: every one the project has; those that may not be sent are left out here and counted."""
    version, _, template = prompt(PROMPT)
    known = closing_text.index(i)
    made = [{"fromVersion": r["base_version"], "toVersion": r.get("to_version"), "userNote": r.get("note"), "changes": [c["text"] for c in r.get("changes") or []],
             "notDone": [x["text"] for x in r.get("not_done") or []], "unverified": r.get("unverified") or []} for r in closing_text.sent_revisions(i)]
    text = fill(template, {"project_brief": project_brief, "acceptance_criteria": [{"id": c["id"], "description": c["description"]} for c in i.product.acceptance_criteria],
                           "features": i.features, "revisions": made, "runs": _rounds(i), "user_note": i.note.strip() or None,
                           "human_testimonies": closing_text.sent_testimonies(i)})
    asked = ask(PROMPT, [{"type": "text", "text": text}], SCHEMA, lambda d: accept(d, known, _ours(i), tuple(c["description"].strip() for c in i.product.acceptance_criteria)), agent=AGENT, state=state, mock=_MOCK)
    return closing_text.build(i, asked.value, models=asked.models, prompt_version=f"{PROMPT}-{version}")


_NO = {k: [] for k in closing_text.KINDS}
_MOCK = {"problem": "（示意資料，未呼叫模型）", "problemBasis": _NO, "users": "示意", "solution": "示意", "unverified": [],
         "requirements": [{"text": "示意需求", "acceptance": ["示意驗收條件"], "basis": _NO}]}
