"""decide / judge: the two model steps of a test run (merge contract §3.2). Ports of 1→100 runner/{talk,judge}.ts and browser/actions.ts planAction.

No state is kept here. The backend stores the messages, orders the turns and answers repeats; it passes them back in unchanged.
  decide: start(input) → (decide → store decision.content → answer(...) with the tool result) repeated
  judge:  judge(input, screenshots) → store .content → judge(..., follow_up=(content, problems)) if the tester found wrong citations

Models: one attempt's decide calls all use the model of the first (pass it as `model`), never escalated. judge: Haiku, corrected once by Haiku. Which models: routes.py."""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Optional

from ..common import llm, llm_tools
from . import contracts
from .asking import Checked, OutputInvalid, _masked, ask, image, render
from .routes import route

AGENT = "testing"
DECIDE, JUDGE = "action-decision", "outcome-judgment"
MAX_INVALID = 3                 # limits.maxInvalidModelOutputs default


def _step(prompt_id: str) -> dict:
    return next(s for s in contracts.load("model-tools/model-steps.v1.json")["steps"] if s["promptId"] == prompt_id)


def _checked(prompt_id: str, inputs: dict) -> dict:
    """Exactly the inputs of the contract: decide must never see success criteria, limits, addresses or stop labels."""
    want = {i["name"]: i["schema"] for i in _step(prompt_id)["inputs"]}
    if set(inputs) != set(want):
        raise ValueError(f"{prompt_id} 的輸入與契約不同")
    for name, schema in want.items():
        wrong = contracts.errors(schema, inputs[name], 1)
        if wrong:
            raise ValueError(f"{prompt_id} 的輸入 {name} 不符合契約：{wrong[0]}")
    return inputs


# ------------------------------------------------------------------ decide
def tools() -> list[dict]:
    return [t["definition"] for t in contracts.load("model-tools/tools.v1.json")["tools"]]


_PARAMS = {"click": "clickParams", "type_text": "typeTextParams", "press_key": "pressKeyParams", "scroll": "scrollParams", "hover": "hoverParams",
           "select_option": "selectOptionParams", "navigate": "navigateParams", "respond_dialog": "respondDialogParams"}


def usable(name: str, i: Any, viewport: dict) -> bool:
    """Can the tester carry this call out? The same checks as its planAction, after the tool's own schema."""
    from jsonschema import Draft202012Validator
    schema = next((t["input_schema"] for t in tools() if t["name"] == name), None)
    if schema is None or not Draft202012Validator(schema).is_valid(i):
        return False
    if name == "wait_and_observe":
        return True
    if name == "finish_task":
        return bool(i["explanation"].strip())
    element = i.get("elementId")
    if element is not None and contracts.errors("common.schema.json#/$defs/elementId", element, 1):
        return False
    if name in ("type_text", "select_option") and element is None:
        return False
    params = {k: v for k, v in i.items() if k not in ("elementId", "x", "y", "reason")}
    if name in ("click", "hover"):
        point = None if element is not None else {"x": i["x"], "y": i["y"]}
        if point and (None in point.values() or not (0 <= point["x"] < viewport["width"] and 0 <= point["y"] < viewport["height"])):
            return False
        params.update(targeting="element" if point is None else "point", requestedPoint=point)
    elif name == "type_text":
        sensitive = i["credentialField"] is not None
        params = {"sensitive": sensitive, "text": None if sensitive else i["text"], "credentialRef": None, "credentialField": i["credentialField"], "clearFirst": i["clearFirst"]}
    return not contracts.errors(f"action-event.schema.json#/$defs/{_PARAMS[name]}", params, 1)


@dataclass
class Decision:
    name: str
    input: dict
    content: list[dict]         # the whole reply, thinking included: store it and give it to answer() unchanged
    model: str
    model_turns: int            # replies received, dropped ones included
    retry_count: int
    cost_usd: float
    dropped: list[dict]         # the replies thrown away before this one: {reason, stop_reason, tool_call, excerpt}


def start(inputs: dict) -> tuple[str, list[dict]]:
    """Turn 1: (system, messages). No screen: page content only ever arrives as a tool result."""
    system, user = render(DECIDE, _checked(DECIDE, inputs))
    return system, [{"role": "user", "content": user}]


def answer(messages: list[dict], content: list[dict], tool_result: dict, screenshot: Optional[bytes]) -> None:
    """Later turns: adds the stored reply and what came of it. Both or neither."""
    wrong = contracts.errors("observation.schema.json#/$defs/toolResult", tool_result, 1)
    if wrong:
        raise ValueError(f"toolResult 不符合契約：{wrong[0]}")
    calls = [llm_tools.ToolCall(b["id"], b["name"], b.get("input")) for b in content if b.get("type") == "tool_use"]
    out = [{"type": "text", "text": json.dumps(_masked(tool_result), ensure_ascii=False, separators=(",", ":"))}] + ([image(screenshot)] if screenshot else [])
    llm_tools.append_results(messages, llm_tools.Reply(content, "tool_use", "", 0.0, {}, 0, calls), out)


def decide(system: str, messages: list[dict], *, viewport: dict, model: Optional[str] = None, max_invalid: int = MAX_INVALID, state: Optional[dict] = None) -> Decision:
    """Does not change messages. An LLMError says what was used in .turns / .retries (modelTurns / retryCount of the error reply), and the replies thrown away in .dropped."""
    step = _step(DECIDE)
    if not model or model == llm.MOCK_MODEL:
        model = route(DECIDE)[0][1]
    reply, turns, retries, cost = llm_tools.ask_until_usable(
        messages, tools=tools(), accept=lambda c: usable(c.name, c.input, viewport), max_invalid=max_invalid, system=system, model=model,
        effort=step["effort"], max_tokens=step["maxTokens"], agent=AGENT, state=state, tag=DECIDE, mock_reply=_mock_decide)
    call = reply.calls[0]
    return Decision(call.name, call.input, reply.content, reply.model, turns, retries, cost, reply.dropped)


def _mock_decide(messages: list[dict]) -> dict:
    """Offline: look once, then report done."""
    n = len(messages) // 2 + 1
    name, i = ("wait_and_observe", {"reason": "（示意）先看畫面"}) if n == 1 else ("finish_task", {"claim": "completed", "explanation": "（示意資料，未呼叫模型）"})
    return {"stop_reason": "tool_use", "content": [{"type": "tool_use", "id": f"toolu_mock_{n}", "name": name, "input": i}]}


# ------------------------------------------------------------------ judge
@dataclass
class Judged:
    judgment: dict
    content: list[dict]         # store it: a second round needs it as follow_up
    models: list[str]
    retry_count: int
    cost_usd: float


def citation_problems(draft: dict, criteria: list[str], evidence: dict[str, str]) -> list[str]:
    """What the tester will object to (reviewJudgment). It stays the one that decides; this only tells whether Sonnet is needed."""
    def squash(s: str) -> str:
        return " ".join(s.split())

    def bad(ids: list[str]) -> bool:
        return len(set(ids)) > 20 or any(i not in evidence for i in ids)
    out = []
    for cid in criteria:
        found = [c for c in draft["criteria"] if c["criterionId"] == cid]
        if len(found) != 1:
            out.append(f"{cid}：必須恰好核對一次")
            continue
        c = found[0]
        quote = c["quote"] if (c["quote"] or "").strip() else None
        problem = ("引用了不屬於本任務的證據" if bad(c["evidenceIds"]) else "沒有列出證據" if c["verdict"] == "met" and not c["evidenceIds"]
                   else "引用的文字不在所列證據的可見文字中" if quote and (len(quote) > 4000 or not any(squash(quote) in squash(evidence[i]) for i in c["evidenceIds"]))
                   else "沒有說明畫面上看到什麼" if not c["rationale"].strip() else None)
        if problem:
            out.append(f"{cid}：{problem}")
    if draft["blockedReason"] and not ((draft["blockedRationale"] or "").strip() and draft["blockedEvidenceIds"] and not bad(draft["blockedEvidenceIds"])):
        out.append("blockedReason：必須說明依據，並列出本任務的證據")
    return out


def judge(inputs: dict, screenshots: list[tuple[str, bytes]], *, follow_up: Optional[tuple[list[dict], list[str]]] = None, state: Optional[dict] = None) -> Judged:
    """screenshots: [(evidence id, PNG)]. Round 1 looks at the format only; the tester checks the citations and may ask for round 2 with follow_up =
    (content of round 1, its problems). There the citations count too.
    When no reply can be used, every criterion is uncertain (PM 2026-12-25: not decided, never a stronger model). Other failures (refusal, no connection) are raised.
    The limit here is the run's own plus a small extra for judging (backend.app.budget): the steps to judge are already paid for."""
    _, user = render(JUDGE, _checked(JUDGE, inputs))
    content = [{"type": "text", "text": user}]
    for evidence_id, png in screenshots:
        content += [{"type": "text", "text": f"畫面證據 {evidence_id} 的截圖（受測網站資料）："}, image(png)]
    criteria, evidence = [c["criterionId"] for c in inputs["success_criteria"]], {e["evidenceId"]: _masked(e["visibleText"]) for e in inputs["evidence"]}

    def check(draft: Any) -> Checked:
        if not criteria and isinstance(draft, dict) and draft.get("criteria") == []:
            # Nothing to judge but the preconditions: an empty list is right, yet the contract wants one entry. No criterion has this id.
            draft = {**draft, "criteria": [{"criterionId": "none", "verdict": "uncertain", "rationale": "沒有需要核對的條件。", "quote": None, "evidenceIds": []}]}
        wrong = contracts.errors("model-outputs.schema.json#/$defs/successJudgment", draft)
        return Checked(problems=wrong) if wrong else Checked(draft, citation_problems(draft, criteria, evidence) if follow_up else [])
    step = _step(JUDGE)
    try:
        asked = ask(JUDGE, content, contracts.output_schema("successJudgment"), check, agent=AGENT, state=state, effort=step["effort"], max_tokens=step["maxTokens"], timeout=120,
                    follow_up=follow_up, mock=_mock_judge(criteria))
    except OutputInvalid as e:
        undecided = {"blockedReason": None, "blockedRationale": None, "blockedEvidenceIds": [], "criteria": [
            {"criterionId": c, "verdict": "uncertain", "rationale": "AI 的判定兩次都不能使用，無法判定。", "quote": None, "evidenceIds": []} for c in criteria or ["none"]]}
        return Judged(undecided, [], list(dict.fromkeys(m for _, m in route(JUDGE))), e.retries, e.cost_usd)
    return Judged(asked.value, asked.content, asked.models, asked.retries, asked.cost_usd)


def _mock_judge(criteria: list[str]) -> dict:
    return {"criteria": [{"criterionId": c, "verdict": "uncertain", "rationale": "示意資料，未呼叫模型。", "quote": None, "evidenceIds": []} for c in criteria or ["none"]],
            "blockedReason": None, "blockedRationale": None, "blockedEvidenceIds": []}
