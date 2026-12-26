"""The 1→100 steps behind app/testing/ai.py: one input object in, one output object out. Only adapts; the work is in persona/, plan, operate, analysis, revise, closing."""
from __future__ import annotations

import json
from typing import Any, Optional

from backend.app import usage
from backend.app.testing import ai

from ..persona import generate_personas
from . import analysis, asking, closing, operate, revise, strategy
from .plan import generate_plan

_VIEWPORTS = {"desktop": {"width": 1280, "height": 800}, "mobile": {"width": 390, "height": 844}}


def _state() -> dict:
    """Which project pays; the run and the step are in the usage context the caller has set."""
    return {"project_id": usage.context().get("project_id", "")}


def _brief(p: ai.Product) -> str:
    limits = "".join(f"\n- {x}" for x in p.known_limits)
    return f"名稱：{p.title}\n說明：{p.summary}" + (f"\n已知限制：{limits}" if limits else "")


def _data(i: Optional[ai.Image]) -> Optional[bytes]:
    return i.data if i else None


def _version(prompt_id: str) -> str:
    return f"{prompt_id}-{asking.prompt(prompt_id)[0]}"


def personas(i: ai.PersonasIn) -> ai.PersonasOut:
    r = generate_personas(project_brief=_brief(i.product), base=i.debate_personas, count=i.count, start_page=i.observation, screenshot=_data(i.screenshot),
                          note=i.note or None, previous=[p.model_dump() for p in i.previous], state=_state())
    return ai.PersonasOut(personas=r["personas"], assumptions=r["assumptions"], warnings=r["warnings"], models=r["models"], prompt_version=r["prompt_version"])


def plan(i: ai.PlanIn) -> ai.PlanOut:
    r = generate_plan(project_brief=_brief(i.product), personas=[p.model_dump() for p in i.personas], start_page=i.observation, screenshot=_data(i.screenshot),
                      acceptance_criteria=i.product.acceptance_criteria, count=i.count, note=i.note or None, previous=[t.model_dump() for t in i.previous], state=_state())
    return ai.PlanOut(tasks=r["tasks"], review_items=r["review_items"], models=r["models"], prompt_version=r["prompt_version"])


# ------------------------------------------------------------------ decide
def _with_images(x: Any, load: ai.LoadImage) -> Any:
    """Stored history → what was sent, to the byte: an earlier turn that changes makes its thinking invalid. So a lost picture is an error."""
    if isinstance(x, list):
        return [_with_images(v, load) for v in x]
    if not isinstance(x, dict):
        return x
    if x.get("type") == "image_ref":
        found = load(x["id"])
        if found is None:
            raise ValueError(f"找不到歷史裡的截圖 {x['id']}，不能接續這次嘗試")
        return asking.image(found.data)
    # a tool call's input is the model's own: nothing in it is a picture of ours
    return x if x.get("type") in ("tool_use", "thinking", "redacted_thinking") else {k: _with_images(v, load) for k, v in x.items()}


def _with_refs(x: Any, ref: Optional[str]) -> Any:
    if isinstance(x, list):
        return [_with_refs(v, ref) for v in x]
    if not isinstance(x, dict):
        return x
    return {"type": "image_ref", "id": ref} if x.get("type") == "image" else {k: _with_refs(v, ref) for k, v in x.items()}


def decide(i: ai.DecideIn) -> ai.DecideOut:
    system, first = operate.start(i.input)
    viewport = _VIEWPORTS[i.device]
    if not i.history:                       # no screen yet: page content only ever arrives as a tool result
        messages = sent = first
    else:
        if i.tool_result is None or not i.model:
            raise ValueError("第 2 次起要有 tool_result 與第 1 次用的 model")
        messages = _with_images(i.history, i.load_image)
        last = messages.pop()
        kept = len(messages) + 1
        operate.answer(messages, last["content"], i.tool_result, _data(i.screenshot))
        sent = messages[kept:]
        viewport = (i.tool_result.get("observation") or {}).get("viewport") or viewport
    d = operate.decide(system, messages, viewport=viewport, model=i.model, state=_state())
    return ai.DecideOut(tool_call={"name": d.name, "input": d.input}, append=_with_refs(sent, i.screenshot.id if i.screenshot else None) + [{"role": "assistant", "content": d.content}],
                        model=d.model, models=[d.model], model_turns=d.model_turns, retry_count=d.retry_count, prompt_version=_version(operate.DECIDE))


def judge(i: ai.JudgeIn) -> ai.JudgeOut:
    if (i.round == 2) != (i.previous is not None):
        raise ValueError("第 2 次判定要有第 1 次的內容，第 1 次不可以有")
    again = ([{"type": "text", "text": json.dumps(i.previous, ensure_ascii=False)}], i.problems) if i.previous is not None else None
    r = operate.judge(i.input, [(s.id, s.data) for s in i.screenshots], follow_up=again, state=_state())
    return ai.JudgeOut(judgment=r.judgment, retry_count=r.retry_count, models=r.models, prompt_version=_version(operate.JUDGE))


def analyze(i: ai.AnalyzeIn) -> ai.AnalyzeOut:
    r = analysis.analyze_run(project_brief=_brief(i.product), personas=[strategy.persona_in(p.model_dump(), with_id=True) for p in i.personas],
                             tasks=[strategy.task_in(t.model_dump()) for t in i.tasks], result={"attempts": i.attempts, "actions": i.actions, "evidence": i.evidence},
                             read_png=lambda e: _data(i.load_image(e)), state=_state(), preview_ai=i.preview_ai.model_dump())
    # the numbers are the caller's to give
    found = {"issues": [{k: v for k, v in x.items() if k != "issueId"} for x in r["issues"]],
             "observations": [{k: v for k, v in x.items() if k != "observationId"} for x in r["observations"]]}
    return ai.AnalyzeOut(analysis=found, message=r["message"], models=r["models"], prompt_version=r["prompt_version"])


# ------------------------------------------------------------------ revision and closing
def proposals(i: ai.ProposalsIn) -> ai.ProposalsOut:
    r = revise.generate_proposals(project_brief=_brief(i.product), issues=i.issues, source_files=i.source_files if i.editable else [], previous=[p.model_dump() for p in i.previous],
                                  note=i.note or None, state=_state())
    return ai.ProposalsOut(proposals=r["proposals"], models=r["models"], prompt_version=r["prompt_version"])


def edits(i: ai.EditsIn) -> ai.EditsOut:
    """Apply them with revise.apply_edits: it is what they were checked with (one place per edit, Windows line ends)."""
    r = revise.generate_edits(plan_items=i.plan_items, source_files=i.source_files, note=i.note or None, problem=i.problem or None, previous_edits=i.previous_edits, state=_state())
    return ai.EditsOut(edits=r["edits"], models=r["models"], prompt_version=r["prompt_version"])


def closing_prd(i: ai.ClosingIn) -> ai.ClosingOut:
    r = closing.generate_closing(title=i.product.title, project_brief=_brief(i.product), acceptance_criteria=i.product.acceptance_criteria, final_version=i.final_version, run=i.run,
                                 revisions=i.revisions, testimonies=i.human_testimonies, state=_state())
    return ai.ClosingOut(title=r["title"], sections=r["sections"], requirements=r["requirements"], testimonies_left_out=r["testimonies_left_out"], models=r["models"], prompt_version=r["prompt_version"])
