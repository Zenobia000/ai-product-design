"""How long a reply may be: the caller gives the length of the answer, llm.py adds the room for thinking; cut off → twice the room once, then stop.
No real calls: a scripted litellm.completion, or the fake Claude on 127.0.0.1."""
import json
import threading
import time
from types import SimpleNamespace as NS

import pytest

from backend.agents.common import llm
from backend.agents.common.tests.test_llm_tools import H, S, claude, ok  # noqa: F401  (fixture)

HI = [{"role": "user", "content": "hi"}]
ONLY_THINKING, HALF = ("", "length"), ('{"a": [1, 2', "length")
WHOLE = ('{"a": [1, 2]}', "stop")
P = {"project_id": "p1"}


@pytest.fixture
def said(claude, monkeypatch):  # noqa: F811
    """said.replies: what comes back, in order. said: the requests."""
    class Said(list):
        replies: list = []
    seen = Said()
    seen.replies = []

    def fake(**kw):
        seen.append(dict(kw))
        text, finish = seen.replies.pop(0)
        return NS(choices=[NS(message=NS(content=text), finish_reason=finish)], usage=NS(prompt_tokens=10, completion_tokens=5))
    monkeypatch.setattr(llm.litellm, "completion", fake)
    for k in ("LLM_REASONING_EFFORT", "LLM_REASONING_DEFAULT", "LLM_REASONING_CHEAP"):
        monkeypatch.delenv(k, raising=False)
    return seen


def limits(said):
    return [k["max_tokens"] for k in said]


def test_the_limit_is_the_answer_and_the_room_for_thinking():
    low, medium = llm.THINKING_ROOM["low"], llm.THINKING_ROOM["medium"]
    assert llm.out_limit(H, 800, "low") == 800 + low and llm.out_limit(H, 800) == 800 + medium and llm.out_limit(S, 800, more=2) == 2 * (800 + medium)
    assert llm.out_limit("gemini/gemini-2.5-flash", 800, "low") == 800                 # no room added yet; it may think all the same (to do)
    assert llm.out_limit(H, 40_000, "max", more=2) == llm.MAX_OUT
    assert llm.out_timeout(1_000) == 120 and 120 < llm.out_timeout(24_000) < 300 and llm.out_timeout(llm.MAX_OUT) == 300


@pytest.mark.parametrize("first", [ONLY_THINKING, HALF], ids=["only thinking", "half an answer"])
def test_cut_off_then_twice_the_room(said, first):
    said.replies = [first, WHOLE]
    assert llm.complete_json(HI, state=P, max_tokens=3000, effort="low") == {"a": [1, 2]}
    room = 3000 + llm.THINKING_ROOM["low"]
    assert limits(said) == [room, 2 * room] and said[0]["reasoning_effort"] == "low"


@pytest.mark.parametrize("first", [ONLY_THINKING, HALF], ids=["only thinking", "half an answer"])
@pytest.mark.parametrize("then", [ONLY_THINKING, HALF], ids=["only thinking", "half an answer"])
def test_cut_off_twice_stops_there(said, first, then):
    said.replies = [first, then]
    with pytest.raises(llm.OutputCut) as e:
        llm.complete_json(HI, state=P, max_tokens=3000)
    assert len(said) == 2 and e.value.error_kind == "truncated"


def test_a_rewrite_after_a_cut_keeps_the_room(said):
    said.replies = [HALF, ("no json here", "stop"), WHOLE]
    assert llm.complete_json(HI, state=P, max_tokens=3000) == {"a": [1, 2]}
    assert limits(said)[1] == limits(said)[2] == 2 * limits(said)[0]


def test_a_caller_that_parses_the_text_itself_never_gets_half(said):
    said.replies = [HALF, WHOLE]
    assert llm.complete(HI, state=P, max_tokens=900, whole=True) == WHOLE[0]
    said.replies = [HALF, HALF]
    with pytest.raises(llm.OutputCut):
        llm.complete(HI, state=P, max_tokens=900, whole=True)
    assert len(said) == 4


def test_half_a_file_is_never_written(said):
    from backend.agents.dev import llm as dev
    said.replies = [HALF, HALF]
    with pytest.raises(llm.OutputCut):
        dev.complete("x", state=P)
    assert len(said) == 2


def test_the_design_step_stops_after_two(said, monkeypatch):
    from backend.agents.uiux import agent
    monkeypatch.setattr(agent, "_mock", lambda state: None)
    said.replies = [ONLY_THINKING, HALF]
    with pytest.raises(llm.OutputCut):
        agent._complete_lite(llm, HI, dict, 2, P)
    assert len(said) == 2 and limits(said)[0] == agent.ANSWER_TOKENS + llm.THINKING_ROOM["medium"]


def test_once_is_not_sent_with_no_time_to_answer(said, monkeypatch):
    monkeypatch.setattr(llm.Hold, "before", lambda self, *a, **k: time.sleep(0.3))
    with pytest.raises(llm.StepDeadline):
        llm.complete(HI, state=P, once=True, timeout=1.2)
    assert said == []


def test_the_user_reads_that_it_was_too_long():
    from backend.app import failure
    assert "太長" in failure.PLAIN[llm.OutputCut.error_kind] and "truncated" not in failure.NOT_RETRYABLE


def test_four_requests_at_once_near_the_limit_wait_and_are_not_refused(claude, monkeypatch):  # noqa: F811
    """The larger limits reserve more. Close to US$1.2 the parallel research calls may wait for each other, but none is told the budget is used up."""
    monkeypatch.setenv("LLM_BUDGET_USD", "1.2")
    monkeypatch.setitem(llm._project_cost, "p1", 1.19)
    one_may_cost = llm._may_cost(H, HI, llm.out_limit(H, 2500, "low"))
    assert one_may_cost < 0.01 < 4 * one_may_cost
    done, wrong = [], []

    def fake(**kw):
        time.sleep(0.05)
        return NS(choices=[NS(message=NS(content=json.dumps({"a": 1})), finish_reason="stop")], usage=NS(prompt_tokens=10, completion_tokens=5))
    monkeypatch.setattr(llm.litellm, "completion", fake)

    def one():
        try:
            done.append(llm.complete_json(HI, tier="cheap", state=dict(P), max_tokens=2500, effort="low"))
        except Exception as e:  # noqa: BLE001
            wrong.append(e)
    threads = [threading.Thread(target=one) for _ in range(4)]
    [t.start() for t in threads]
    [t.join(30) for t in threads]
    assert wrong == [] and len(done) == 4
