"""decide / judge against the contract's internal examples, over a fake Claude on 127.0.0.1. No real calls."""
import base64
import copy
import json

import pytest

from backend.agents.common import llm
from backend.agents.common.tests.test_llm_tools import claude, err, ok, think, use  # noqa: F401  (fixture)
from backend.agents.testing import contracts, operate
from backend.agents.testing.tests.test_asking import HAIKU, SONNET, models, says, sonnet  # noqa: F401  (fixture)

VIEW = {"width": 1280, "height": 800, "deviceScaleFactor": 1}
PHONE = {"width": 390, "height": 844, "deviceScaleFactor": 1}


def example(name):
    return json.loads((contracts.root() / f"examples/valid/internal/{name}.json").read_text("utf-8"))


FIRST, NEXT, JUDGE = example("decide-first.request"), example("decide-next.request"), example("judge-first.request")
SHOT = base64.b64decode(NEXT["screenshot"]["data"])
SHOTS = [(s["evidenceId"], base64.b64decode(s["image"]["data"])) for s in JUDGE["screenshots"]]
LOOK = use("wait_and_observe", 1, reason="先看畫面。")


def verdict(**kw):
    return {"criteria": [{"criterionId": "crt_01-1", "verdict": "met", "rationale": "看得到", "quote": "開放時間", "evidenceIds": ["evd_full-001"], **kw}],
            "blockedReason": None, "blockedRationale": None, "blockedEvidenceIds": []}


# ---------------------------------------------------------------- decide
def test_the_two_turns_of_the_contract(claude):  # noqa: F811
    claude.script += [ok(think(), LOOK), ok(think(2), use("click", 2, elementId="e1", x=None, y=None, clickCount=1, reason="看到開放時間"))]
    system, messages = operate.start(FIRST["input"])
    one = operate.decide(system, messages, viewport=VIEW)
    contracts_reply = {"toolCall": {"name": one.name, "input": one.input}, "modelTurns": one.model_turns, "retryCount": one.retry_count}
    assert contracts_reply == example("decide.response") and len(messages) == 1
    operate.answer(messages, one.content, NEXT["toolResult"], SHOT)
    two = operate.decide(system, messages, viewport=VIEW, model=one.model)
    a, b = claude.sent
    assert (two.name, a["model"], a["output_config"], a["max_tokens"]) == ("click", HAIKU, {"effort": "medium"}, 8000)
    assert a["tools"] == b["tools"] == operate.tools() and a["system"] == b["system"] and "{{" not in a["system"] and "先看目前畫面，再捲動。" in a["system"]
    assert not any(isinstance(m["content"], list) for m in a["messages"])                 # no screen on turn 1
    assert b["messages"][:1] == a["messages"] and b["messages"][1]["content"] == one.content
    result = b["messages"][2]["content"][0]["content"]
    assert json.loads(result[0]["text"]) == NEXT["toolResult"] and result[1]["source"]["data"] == NEXT["screenshot"]["data"]


@pytest.mark.parametrize("extra", ["success_criteria", "action_limit", "page_url"])
def test_decide_refuses_an_input_it_must_not_see(extra):
    with pytest.raises(ValueError):
        operate.start({**FIRST["input"], extra: "x"})


CLICK = {"elementId": None, "x": 10, "y": 10, "clickCount": 1, "reason": "r"}
TYPE = {"elementId": "e1", "text": "海邊", "credentialField": None, "clearFirst": True, "reason": "r"}


@pytest.mark.parametrize("name, args, view, fine", [
    ("click", CLICK, VIEW, True), ("click", {**CLICK, "x": 1279.5}, VIEW, True), ("click", {**CLICK, "x": 1280}, VIEW, False), ("click", {**CLICK, "x": 400}, PHONE, False),
    ("click", {**CLICK, "y": 820}, PHONE, True), ("click", {**CLICK, "y": 820}, VIEW, False), ("click", {**CLICK, "x": -1}, VIEW, False), ("click", {**CLICK, "y": None}, VIEW, False),
    ("click", {**CLICK, "elementId": "e7", "x": None, "y": None}, VIEW, True), ("click", {**CLICK, "elementId": "button"}, VIEW, False), ("click", {**CLICK, "clickCount": 3}, VIEW, False),
    ("type_text", TYPE, VIEW, True), ("type_text", {**TYPE, "text": None}, VIEW, False), ("type_text", {**TYPE, "text": "長" * 2001}, VIEW, False), ("type_text", {**TYPE, "elementId": ""}, VIEW, False),
    ("scroll", {"elementId": None, "direction": "down", "amountPx": 3200, "reason": "r"}, VIEW, True), ("scroll", {"elementId": None, "direction": "down", "amountPx": 0, "reason": "r"}, VIEW, False),
    ("select_option", {"elementId": "e2", "optionLabel": " ", "reason": "r"}, VIEW, False), ("press_key", {"key": "Enter", "reason": "r"}, VIEW, True), ("press_key", {"key": "F5", "reason": "r"}, VIEW, False),
    ("navigate", {"destination": "back", "reason": "r"}, VIEW, True), ("respond_dialog", {"response": "accept", "text": None, "reason": "r"}, VIEW, True),
    ("hover", {"elementId": None, "x": 5, "y": 5, "reason": "r"}, VIEW, True), ("finish_task", {"claim": "completed", "explanation": " "}, VIEW, False),
    ("finish_task", {"claim": "done", "explanation": "x"}, VIEW, False), ("open_url", {}, VIEW, False), ("click", None, VIEW, False)])
def test_what_the_tester_can_carry_out(name, args, view, fine):
    assert operate.usable(name, args, view) is fine


def test_bad_replies_are_asked_again_and_counted_never_escalated(claude):  # noqa: F811
    system, messages = operate.start(FIRST["input"])
    bad = ok(use("click", 1, **{**CLICK, "x": 5000}))
    claude.script += [bad, ok(LOOK)]
    assert operate.decide(system, messages, viewport=VIEW).model_turns == 2 and claude.sent[0] == claude.sent[1]
    claude.script += [bad] * 3
    with pytest.raises(llm.LLMError) as e:
        operate.decide(system, messages, viewport=VIEW)
    assert e.value.turns == 3 and set(models(claude)) == {HAIKU}


# ---------------------------------------------------------------- judge
def test_judge_request_and_round_two(claude):  # noqa: F811
    wrong = verdict(quote="星期六 09:00")
    claude.script += [says(wrong), says(verdict())]
    one = operate.judge(JUDGE["input"], SHOTS)
    assert one.judgment == wrong                                            # citations are the tester's to judge
    two = operate.judge(JUDGE["input"], SHOTS, follow_up=(one.content, example("judge-again.request")["problems"]))
    assert two.judgment == verdict() and models(claude) == [HAIKU, HAIKU]
    a, b = claude.sent
    assert a["output_config"]["effort"] == "high" and "tools" not in a and "cache_control" not in a
    assert [c["type"] for c in a["messages"][0]["content"]] == ["text", "text", "image"]
    assert b["messages"][:2] == a["messages"] + [{"role": "assistant", "content": one.content}] and "引用的文字不在" in b["messages"][2]["content"]


def test_sonnet_judges_after_a_wrong_correction_only_when_set(claude, monkeypatch):  # noqa: F811
    monkeypatch.setenv("LLM_ROUTE_OUTCOME_JUDGMENT", "default,default,strong")
    wrong = verdict(evidenceIds=["evd_fake"])
    claude.script += [says(wrong), says(wrong), says(verdict())]
    one = operate.judge(JUDGE["input"], SHOTS)
    two = operate.judge(JUDGE["input"], SHOTS, follow_up=(one.content, ["x"]))
    assert two.judgment == verdict() and models(claude) == [HAIKU, HAIKU, SONNET] and claude.sent[2]["messages"] == claude.sent[0]["messages"]


def test_judge_and_decide_both_stop_at_the_limit_they_are_given(claude, monkeypatch):  # noqa: F811
    """The backend gives judge a little more than decide (budget.provider); past that nothing is sent."""
    state, given = {"project_id": "p1"}, {"limit": 2.4}
    monkeypatch.setattr(llm, "_budget_provider", lambda _pid: (given["limit"], 2.0))      # (limit, spent)
    claude.script += [says(verdict())]
    operate.judge(JUDGE["input"], SHOTS, state=state)
    given["limit"] = 2.0
    with pytest.raises(llm.BudgetExceeded):
        operate.judge(JUDGE["input"], SHOTS, state=state)
    system, messages = operate.start(FIRST["input"])
    with pytest.raises(llm.BudgetExceeded):
        operate.decide(system, messages, viewport=VIEW, state=state)


def test_nothing_to_judge_and_failures(claude):  # noqa: F811
    empty = {**verdict(), "criteria": []}
    claude.script += [says(empty)]
    j = operate.judge({**copy.deepcopy(JUDGE["input"]), "success_criteria": []}, SHOTS).judgment
    assert contracts.errors("model-outputs.schema.json#/$defs/successJudgment", j) == [] and j["criteria"][0]["criterionId"] == "none"
    claude.script += [err(529, "overloaded_error")] * 6
    with pytest.raises(llm.LLMError) as e:
        operate.judge(JUDGE["input"], SHOTS)
    assert e.value.retries == 2


@pytest.mark.parametrize("bad", [says("不是 JSON"), ok({"type": "text", "text": "{"}, stop="max_tokens")], ids=["not json", "cut off"])
def test_two_unusable_judgments_mean_undecided(claude, bad):  # noqa: F811
    claude.script += [bad, bad]
    j = operate.judge(JUDGE["input"], SHOTS)
    assert contracts.errors("model-outputs.schema.json#/$defs/successJudgment", j.judgment) == []
    assert {c["verdict"] for c in j.judgment["criteria"]} == {"uncertain"} and len(j.judgment["criteria"]) == len(JUDGE["input"]["success_criteria"])
    assert models(claude) == [HAIKU, HAIKU] == [m.split("/")[1] for m in j.models * 2] and j.cost_usd > 0
