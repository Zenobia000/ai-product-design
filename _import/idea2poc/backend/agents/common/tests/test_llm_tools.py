"""llm_tools: what really goes over the wire. A fake Claude on 127.0.0.1 answers; the SDK is not mocked, because
the point is that nothing is changed on the way. No real calls."""
import copy
import json
import os
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

os.environ.setdefault("LLM_MOCK", "1")

from backend.agents.common import llm, llm_tools as lt  # noqa: E402

H, S = "anthropic/claude-haiku-5-5", "anthropic/claude-sonnet-5-6"
SYSTEM = "你是人設"
CLICK = {"name": "click", "description": "Click.", "strict": True, "input_schema": {
    "type": "object", "additionalProperties": False, "required": ["elementId", "reason"],
    "properties": {"elementId": {"type": ["string", "null"], "description": "Use when listed."}, "reason": {"type": "string"}}}}
FINISH = {"name": "finish_task", "description": "End.", "strict": True, "input_schema": {
    "type": "object", "additionalProperties": False, "required": ["claim"], "properties": {"claim": {"type": "string", "enum": ["completed", "gave_up"]}}}}
TOOLS = [CLICK, FINISH]
START = [{"role": "user", "content": "開始"}]
SCREEN = [{"type": "text", "text": '{"ok":true}'},
          {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": "iVBORw0KGgo="}, "transformations": {"oversized_image": "error"}}]
USAGE = {"input_tokens": 100, "output_tokens": 200, "cache_creation_input_tokens": 1000, "cache_read_input_tokens": 5000}


def use(name="click", n=1, **args):
    return {"type": "tool_use", "id": f"toolu_{n}", "name": name, "input": args or {"elementId": "e1", "reason": "看到按鈕"}}


def think(n=1):
    return {"type": "thinking", "thinking": "", "signature": f"sig-{n}=="}


def ok(*content, stop="tool_use", **more):
    return 200, {}, {"id": "msg_1", "type": "message", "role": "assistant", "model": "claude-haiku-5-5", "content": list(content),
                     "stop_reason": stop, "stop_sequence": None, "usage": USAGE, **more}


def err(status, kind, message="x", headers=None, **more):
    return status, headers or {}, {"type": "error", "error": {"type": kind, "message": message, **more}}


@pytest.fixture
def claude(monkeypatch, tmp_path):
    """Leaves mock mode; claude.script holds the answers in order, claude.sent the bodies received."""
    class Fake:
        script: list = []
        sent: list = []
        sleeps: list = []
        records: list = []
        dated = ""          # added to the model name in replies
        delay = 0.0
    fake = Fake()
    fake.script, fake.sent, fake.sleeps, fake.records = [], [], [], []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            fake.sent.append(json.loads(self.rfile.read(int(self.headers["content-length"]))))
            answer = fake.script.pop(0) if fake.script else err(400, "invalid_request_error", "script is empty")
            if answer == "hang":
                time.sleep(1.5)
                return
            status, headers, body = answer
            if status == 200:
                body = body if not isinstance(body, dict) else {**body, "model": fake.sent[-1]["model"] + fake.dated}
            if fake.delay:
                time.sleep(fake.delay)
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(status)
            for k, v in {"content-type": "application/json", "content-length": str(len(data)), **headers}.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True).start()
    for k in ("LLM_MOCK", "LLM_MODEL_STRONG", "LLM_COST_MODE", "LLM_BUDGET_USD", "ANTHROPIC_BASE_URL"):
        monkeypatch.delenv(k, raising=False)
    for k, v in {"LLM_PROVIDER": "anthropic", "LLM_MODEL_CHEAP": H, "LLM_MODEL_DEFAULT": H, "LLM_RPM": "0", "ANTHROPIC_API_KEY": "sk-ant-FAKE-0000000000000001",
                 "ANTHROPIC_API_BASE": f"http://127.0.0.1:{server.server_port}", "LLM_QUOTA_DB": str(tmp_path / "q.db"), "LLM_USAGE_LOG": str(tmp_path / "u.jsonl")}.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(llm, "_budget_provider", None)
    monkeypatch.setattr(llm, "_deadline_provider", None)
    monkeypatch.setattr(llm, "_project_cost", {})
    monkeypatch.setattr(llm, "_sinks", [fake.records.append])
    monkeypatch.setattr(lt, "time", type("T", (), {"sleep": staticmethod(fake.sleeps.append), "perf_counter": staticmethod(time.perf_counter)}))
    yield fake
    server.shutdown()
    server.server_close()


def ask(messages=START, **kw):
    return lt.converse(messages, **{"system": SYSTEM, "tools": TOOLS, "agent": "testing", "state": {"project_id": "p1"}, **kw})


# ---------------------------------------------------------------- the request
@pytest.mark.parametrize("model", [H, S])
def test_the_body_arrives_exactly_as_the_node_version_sends_it(claude, model):
    first = [think(1), {"type": "text", "text": "看一下。"}, think(2), {"type": "redacted_thinking", "data": "R=="}, use()]
    claude.script += [ok(*first), ok(think(3), use("finish_task", 2, claim="completed"))]
    messages = copy.deepcopy(START)
    reply = ask(messages, model=model)
    assert reply.content == first and [c.name for c in reply.calls] == ["click"]
    lt.append_results(messages, reply, SCREEN)
    ask(messages, model=model)
    expected = {"model": model.split("/")[1], "max_tokens": 8000, "system": SYSTEM, "tools": TOOLS,
                "tool_choice": {"type": "auto", "disable_parallel_tool_use": True}, "output_config": {"effort": "medium"}, "cache_control": {"type": "ephemeral"}}
    assert claude.sent[0] == {**expected, "messages": START}
    assert claude.sent[1] == {**expected, "messages": START + [
        {"role": "assistant", "content": first},                                  # same blocks, same order, empty thinking kept
        {"role": "user", "content": [{"type": "tool_result", "tool_use_id": "toolu_1", "content": SCREEN}]}]}


def test_structured_output_goes_through_output_config(claude):
    schema = {"type": "object", "additionalProperties": False, "required": ["a"], "properties": {"a": {"type": ["string", "null"]}}}
    claude.script.append(ok(think(), {"type": "text", "text": '{"a":null}'}, stop="end_turn"))
    assert ask(tools=None, json_schema=schema, effort="high").text == '{"a":null}'
    assert claude.sent[0]["output_config"] == {"effort": "high", "format": {"type": "json_schema", "schema": schema}}
    assert "tools" not in claude.sent[0] and "tool_choice" not in claude.sent[0]


# ---------------------------------------------------------------- usage and cost
@pytest.mark.parametrize("model,cost", [(H, 0.000285), (S, 0.0052)])
def test_usage_is_recorded_with_cache_prices(claude, model, cost):
    claude.script.append(ok(think(), use()))
    state = {"project_id": "p1"}
    assert ask(model=model, state=state).cost_usd == pytest.approx(cost)
    rec = claude.records[0]
    assert (rec["prompt_tokens"], rec["completion_tokens"], rec["cache_read_tokens"], rec["cache_write_tokens"]) == (6100, 200, 5000, 1000)
    assert rec["cost_usd"] == pytest.approx(cost) == llm.project_cost("p1") and rec["ok"] and rec["model"] == model
    assert "raw_output" not in rec and rec["cost_unknown"] == 0      # a good reply must not push 0→1's replies out of llm_raw


def test_an_unusable_reply_is_kept_for_debugging_without_its_thinking(claude):
    claude.script.append(ok(think(), use(), stop="max_tokens"))
    state = {"project_id": "p1"}
    with pytest.raises(lt.OutputInvalid):
        ask(state=state)
    raw = claude.records[0]["raw_output"]
    assert "click" in raw and "sig-1" not in raw and "raw_output" not in state["llm_usage"][0]


@pytest.mark.parametrize("model,cost", [(H, 0.000285), (S, 0.0052)])
def test_a_dated_model_name_in_the_reply_is_still_priced(claude, model, cost):
    claude.dated = "-20261101"
    claude.script.append(ok(use()))
    assert ask(model=model).cost_usd == pytest.approx(cost)


def test_a_model_without_a_price_is_not_called(claude, monkeypatch):
    unknown = "anthropic/claude-new-9"
    with pytest.raises(llm.LLMError, match="單價"):
        ask(model=unknown)
    monkeypatch.setenv("LLM_MODEL_DEFAULT", unknown)
    called = []
    monkeypatch.setattr(llm.litellm, "completion", lambda **kw: called.append(kw))
    with pytest.raises(llm.LLMError, match="單價"):
        llm.complete(START)
    assert claude.sent == [] and called == []
    monkeypatch.setenv("LLM_COST_MODE", "zero")             # money is not being counted: allowed
    claude.script.append(ok(use()))
    assert ask(model=unknown).cost_usd == 0


def test_complete_prices_the_model_it_asked_for(claude, monkeypatch):
    def fake(**kw):
        r = llm.litellm.ModelResponse(model=kw["model"].split("/")[1] + "-20261101", choices=[{"message": {"content": "ok"}, "finish_reason": "stop"}])
        r.usage = llm.litellm.Usage(prompt_tokens=size[0], completion_tokens=1000, total_tokens=size[0] + 1000)
        return r
    size = [0]
    monkeypatch.setattr(llm.litellm, "completion", fake)
    for model, size[0], cost in ((S, 1000, 0.012), (H, 1000, 0.0006), (H, 150_000, 0.0775)):      # Haiku: ×5 above 100k prompt tokens
        monkeypatch.setenv("LLM_MODEL_DEFAULT", model)
        st = {"project_id": "p2"}
        llm.complete(START, state=st)
        assert st["llm_usage"][0]["cost_usd"] == pytest.approx(cost)


@pytest.mark.parametrize("model", ["anthropic/claude-opus-5-6", "anthropic/claude-Opus-5-5", "anthropic/claude-fable-5-2"])
def test_models_above_sonnet_are_refused_wherever_they_are_set(claude, monkeypatch, model):
    """The user's rule (2026-12-25): Haiku 5.5 first, Sonnet 5.6 when needed, never Opus."""
    with pytest.raises(llm.LLMError, match="不使用"):
        ask(model=model)
    monkeypatch.setenv("LLM_FALLBACK_DEFAULT", model)
    with pytest.raises(llm.LLMError, match="不使用"):
        llm.fallback_chain("default", H)
    for name, tier in (("LLM_MODEL_DEFAULT", "default"), ("LLM_MODEL_STRONG", "strong")):
        monkeypatch.setenv(name, model)
        monkeypatch.setenv("LLM_MOCK", "1")                 # a wrong setting shows up in mock mode too
        with pytest.raises(llm.LLMError, match="不使用"):
            llm.model_for(tier)
    assert claude.sent == []


def test_waiting_calls_see_what_the_running_ones_spent(claude, monkeypatch):
    """12 threads, 4 slots, a budget that one reply uses up: only the first gets through, the others wait for it."""
    monkeypatch.setenv("LLM_MAX_CONCURRENCY", "4")
    monkeypatch.setenv("LLM_BUDGET_USD", "0.0002")
    claude.delay = 0.3
    claude.script += [ok(use()) for _ in range(12)]

    def one(_):
        try:
            return ask().stop_reason
        except llm.BudgetExceeded:
            return "budget"
    with ThreadPoolExecutor(12) as pool:
        got = list(pool.map(one, range(12)))
    assert len(claude.sent) == 1 and got.count("budget") == 11


def test_judge_ignores_the_budget_and_the_cache(claude, monkeypatch):
    monkeypatch.setenv("LLM_BUDGET_USD", "0.0002")
    claude.script += [ok(use()), ok(use())]
    ask()
    assert ask(check_budget=False, cache=False).cost_usd > 0
    assert "cache_control" in claude.sent[0] and "cache_control" not in claude.sent[1]


def test_waiting_for_a_slot_counts_against_the_step(claude, monkeypatch):
    monkeypatch.setenv("LLM_MAX_CONCURRENCY", "1")
    monkeypatch.setenv("LLM_DEADLINE_MARGIN_S", "0")
    monkeypatch.setenv("LLM_DEADLINE_MIN_CALL_S", "0.1")
    slot = llm._semaphore()
    slot.acquire()
    try:
        t = time.time()
        with pytest.raises(llm.StepDeadline):
            ask(state={"project_id": "p1", "_step_deadline": t + 0.6})
        assert time.time() - t < 2 and claude.sent == []
    finally:
        slot.release()


def test_haiku_costs_more_above_100k_prompt_tokens(claude):
    status, headers, body = ok(use())
    claude.script.append((status, headers, {**body, "usage": {"input_tokens": 1000, "output_tokens": 100, "cache_read_input_tokens": 150_000, "cache_creation_input_tokens": 0}}))
    assert ask().cost_usd == pytest.approx(1000 * 5e-7 + 150_000 * 5e-8 + 100 * 2.5e-6)


def test_the_budget_stops_the_next_call(claude, monkeypatch):
    monkeypatch.setenv("LLM_BUDGET_USD", "0.0002")
    claude.script.append(ok(use()))
    messages = copy.deepcopy(START)
    lt.append_results(messages, ask(messages), "ok")
    with pytest.raises(llm.BudgetExceeded) as e:
        ask(messages)
    assert lt.reason_of(e.value) == "budget_exceeded" and len(claude.sent) == 1


# ---------------------------------------------------------------- replies that cannot be used
@pytest.mark.parametrize("stop,cls,reason", [
    ("refusal", lt.ModelRefused, "model_refused"), ("max_tokens", lt.OutputInvalid, "model_output_invalid"),
    ("schema_enforcement_failed", lt.OutputInvalid, "model_output_invalid"), ("model_context_window_exceeded", lt.ContextExceeded, "model_context_exceeded"),
    ("pause_turn", lt.OutputInvalid, "model_output_invalid")])
def test_refusal_truncation_and_too_long_are_told_apart(claude, stop, cls, reason):
    claude.script.append(ok(use(), stop=stop, stop_details={"type": "refusal", "category": "cyber"} if stop == "refusal" else None))
    with pytest.raises(cls) as e:
        ask()
    assert lt.reason_of(e.value) == reason and len(claude.sent) == 1             # an answer was received: not retried here
    rec = claude.records[0]
    assert rec["cost_usd"] > 0 and rec["reason"] == reason and rec["stop_reason"] == stop and not rec["ok"]     # still paid for
    assert getattr(e.value, "category", None) == ("cyber" if stop == "refusal" else None)
    assert getattr(e.value, "stop_reason", stop) == stop


# ---------------------------------------------------------------- failed requests
@pytest.mark.parametrize("answer,cls,reason", [
    (err(401, "authentication_error", "invalid x-api-key"), lt.AuthFailed, "model_auth_failed"),
    (err(403, "permission_error"), lt.AuthFailed, "model_auth_failed"),
    (err(404, "not_found_error", "model: x"), lt.AuthFailed, "model_auth_failed"),
    (err(402, "billing_error"), llm.CreditExhausted, "model_quota_exceeded"),
    (err(400, "invalid_request_error", "Your credit balance is too low to access the Anthropic API."), llm.CreditExhausted, "model_quota_exceeded"),
    (err(400, "invalid_request_error", "You have reached your specified API usage limits."), llm.QuotaExceeded, "model_quota_exceeded"),
    (err(429, "rate_limit_error", details={"error_code": "workspace_spend_limit_reached"}), llm.QuotaExceeded, "model_quota_exceeded"),
    (err(429, "rate_limit_error", "x" * 400, details={"error_code": "org_spend_limit_reached"}), llm.QuotaExceeded, "model_quota_exceeded"),
    (err(400, "invalid_request_error", "x" * 400 + " prompt is too long"), lt.ContextExceeded, "model_context_exceeded"),
    (err(400, "invalid_request_error", "prompt is too long: 1000001 tokens > 1000000 maximum"), lt.ContextExceeded, "model_context_exceeded"),
    (err(413, "request_too_large"), lt.ContextExceeded, "model_context_exceeded"),
    # LiteLLM would answer the next two by removing `strict` / the thinking blocks and trying again
    (err(400, "invalid_request_error", "tools.0.custom.strict: Extra inputs are not permitted"), llm.LLMError, "model_unavailable"),
    (err(400, "invalid_request_error", "messages.1.content.0: Invalid `signature` in `thinking` block"), llm.LLMError, "model_unavailable"),
    (err(429, "rate_limit_error", headers={"retry-after": "61"}), llm.RateLimited, "model_unavailable")])
def test_failures_that_a_retry_cannot_fix_are_not_retried(claude, answer, cls, reason):
    claude.script.append(answer)
    with pytest.raises(cls) as e:
        ask()
    assert lt.reason_of(e.value) == reason and len(claude.sent) == 1 and claude.sleeps == []
    assert claude.records[0]["reason"] == reason and "FAKE" not in claude.records[0]["error"]


def test_temporary_failures_are_retried_and_retry_after_is_obeyed(claude):
    claude.script += [err(429, "rate_limit_error", headers={"retry-after": "7"}), err(529, "overloaded_error", "Overloaded"), ok(use())]
    reply = ask()
    assert reply.retries == 2 and len(claude.sent) == 3 and claude.sent[0] == claude.sent[2]
    assert 7 <= claude.sleeps[0] < 8 and 4 <= claude.sleeps[1] < 5
    assert len(claude.records) == 1 and claude.records[0]["retries"] == 2


@pytest.mark.parametrize("answer,cls,reason", [
    (err(529, "overloaded_error", "Overloaded"), llm.ModelUnavailable, "model_unavailable"), (err(500, "api_error"), llm.ModelUnavailable, "model_unavailable"),
    (err(409, "conflict_error"), llm.ModelUnavailable, "model_unavailable"), (err(504, "timeout_error"), lt.CallTimeout, "model_timeout"), ("hang", lt.CallTimeout, "model_timeout")])
def test_retries_run_out_without_switching_models(claude, answer, cls, reason):
    claude.script += [answer] * 3
    with pytest.raises(cls) as e:
        ask(timeout=0.3 if answer == "hang" else 30)
    assert lt.reason_of(e.value) == reason and [b["model"] for b in claude.sent] == ["claude-haiku-5-5"] * (2 if answer == "hang" else 3)       # a lost answer may have been billed: once more only
    assert claude.records[0]["cost_unknown"] == (2 if answer == "hang" else 0)      # a timeout may have been billed


@pytest.mark.parametrize("body", [b"<html>", b"null", b"[]", b""])
def test_a_200_that_cannot_be_read_is_an_invalid_output(claude, body):
    claude.script += [(200, {}, body), ok(use())]
    with pytest.raises(lt.OutputInvalid) as e:
        ask()
    assert lt.reason_of(e.value) == "model_output_invalid" and claude.records[0]["cost_unknown"] == 1
    claude.script[:0] = [(200, {}, body)]
    assert lt.ask_until_usable(START, system=SYSTEM, tools=TOOLS, state={"project_id": "p1"})[1] == 2      # asked again, both are turns


def test_no_connection_is_unavailable(claude, monkeypatch):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    monkeypatch.setenv("ANTHROPIC_API_BASE", f"http://127.0.0.1:{port}")
    with pytest.raises(llm.ModelUnavailable):
        ask(max_retries=0)
    assert claude.records[0]["cost_unknown"] == 0            # nothing was sent


@pytest.mark.parametrize("key", ["sk-ant-FAKE-1\nsk-ant-FAKE-2", "sk-ant-FAKE-中文"])
def test_a_key_that_cannot_be_a_header_is_not_printed(claude, monkeypatch, key):
    monkeypatch.setenv("ANTHROPIC_API_KEY", key)
    with pytest.raises(lt.AuthFailed) as e:
        ask()
    assert lt.reason_of(e.value) == "model_auth_failed" and "FAKE" not in str(e.value) and claude.sent == []


def test_no_call_when_the_step_is_almost_over(claude):
    with pytest.raises(llm.StepDeadline) as e:
        ask(state={"project_id": "p1", "_step_deadline": time.time() + 6})
    assert lt.reason_of(e.value) == "model_timeout" and claude.sent == []


# ---------------------------------------------------------------- the loop
def loop(**kw):
    done = []
    args = {"system": SYSTEM, "tools": TOOLS, "execute": lambda c: done.append(c.input) or SCREEN, "final_tools": ["finish_task"], "require_tool": True, "state": {"project_id": "p1"}}
    return lt.run_tool_loop(START, **{**args, **kw}), done


def test_the_loop_only_appends_and_stops_at_the_final_tool(claude):
    claude.script += [ok(think(i), use(n=i)) for i in (1, 2)] + [ok(think(3), use("finish_task", 3, claim="completed"))]
    out, done = loop()
    assert (out.stop, out.turns, out.call.input, len(done)) == ("final_tool", 3, {"claim": "completed"}, 2)
    assert out.cost_usd == pytest.approx(3 * 0.000285) == llm.project_cost("p1") and START == [{"role": "user", "content": "開始"}]
    for before, after in zip(claude.sent, claude.sent[1:]):
        assert after["messages"][:len(before["messages"])] == before["messages"]
        assert (after["system"], after["tools"]) == (before["system"], before["tools"])


def test_unusable_replies_are_dropped_and_asked_again(claude):
    claude.script += [ok(use(), stop="max_tokens"), ok({"type": "text", "text": "嗯"}, stop="end_turn"), ok(use(elementId="bad", reason="x")), ok(use()), ok(use("finish_task", 2, claim="gave_up"))]
    out, done = loop(accept=lambda c: c.input.get("elementId") != "bad", max_invalid=4)
    assert out.turns == 5 and len(done) == 1 and out.cost_usd == pytest.approx(5 * 0.000285)
    assert [b.pop("max_tokens") for b in claude.sent[:4]] == [8000, 16000, 16000, 16000]
    assert [b.pop("tool_choice")["type"] for b in claude.sent[:4]] == ["auto", "auto", "any", "any"]     # text instead of a call: from then on a call is required
    assert claude.sent[0] == claude.sent[1] == claude.sent[2] == claude.sent[3]   # nothing unusable enters the history
    assert llm.project_cost("p1") == pytest.approx(5 * 0.000285)                 # but every one is paid for


def test_too_many_unusable_replies_in_a_row(claude):
    claude.script += [ok(use("unknown_tool"))] * 3
    with pytest.raises(lt.OutputInvalid) as e:
        loop()
    assert len(claude.sent) == 3 and e.value.progress.turns == 3 and e.value.progress.messages == START


def test_a_step_cut_off_twice_is_not_asked_a_third_time(claude):
    claude.script += [ok(use(), stop="max_tokens")] * 2
    with pytest.raises(lt.OutputCut) as e:
        lt.ask_until_usable(START, system=SYSTEM, tools=TOOLS, state={"project_id": "p1"})
    assert (len(claude.sent), e.value.turns) == (2, 2)


def test_one_step_reports_replies_and_retries(claude):
    """What the tester's decide needs: modelTurns and retryCount, on success and on failure."""
    claude.script += [err(529, "overloaded_error"), ok(use(), stop="max_tokens"), ok(use("unknown_tool")), ok(use())]
    kw = {"system": SYSTEM, "tools": TOOLS, "state": {"project_id": "p1"}}
    reply, turns, retries, cost = lt.ask_until_usable(START, **kw)
    assert (reply.calls[0].name, turns, retries) == ("click", 3, 1) and cost == pytest.approx(3 * 0.000285)
    claude.script += [ok(use("unknown_tool"))] * 2 + [err(401, "authentication_error")]
    with pytest.raises(lt.AuthFailed) as e:
        lt.ask_until_usable(START, **kw)
    assert (e.value.turns, e.value.retries) == (2, 0)
    claude.script += [ok(use("unknown_tool"))]
    assert lt.ask_until_usable(START, max_turns=1, **kw)[:2] == (None, 1)


def test_a_failure_keeps_the_conversation_so_far(claude):
    claude.script += [ok(use()), ok(stop="refusal")]
    with pytest.raises(lt.ModelRefused) as e:
        loop()
    p = e.value.progress
    assert p.turns == 2 and len(p.messages) == 3 and p.cost_usd == pytest.approx(2 * 0.000285)     # the refusal is paid for too


def test_turn_limit_and_plain_answer(claude):
    claude.script += [ok(use())] * 2
    assert loop(max_turns=2)[0].stop == "turn_limit" and len(claude.sent) == 2
    claude.script += [ok({"type": "text", "text": "好了"}, stop="end_turn")]
    out, _ = loop(require_tool=False)
    assert (out.stop, out.text) == ("end_turn", "好了")


def test_only_the_first_of_several_calls_runs(claude):
    claude.script += [ok(use(n=1), use(n=2)), ok(use("finish_task", 3, claim="completed"))]
    _, done = loop()
    results = claude.sent[1]["messages"][-1]["content"]
    assert len(done) == 1 and [r["tool_use_id"] for r in results] == ["toolu_1", "toolu_2"]
    assert results[1]["is_error"] and "is_error" not in results[0]


# ---------------------------------------------------------------- surroundings
def test_calls_from_several_threads(claude):
    claude.script += [ok(use())] * 4
    with ThreadPoolExecutor(4) as pool:
        assert [r.stop_reason for r in pool.map(lambda _: ask(), range(4))] == ["tool_use"] * 4


def test_a_missing_key_is_reported_and_nothing_is_sent(claude, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    with pytest.raises(lt.AuthFailed):
        ask()
    assert claude.sent == []


def test_pytest_cannot_reach_the_real_api(claude, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_BASE")
    with pytest.raises(llm.LLMError, match="must not make real LLM calls"):
        ask()
    assert claude.sent == []


def test_mock_mode_sends_nothing(claude, monkeypatch):
    monkeypatch.setenv("LLM_MOCK", "1")
    monkeypatch.setenv("LLM_MOCK_COST_USD", "0.01")
    out, done = loop(mock_reply=lambda m: {"content": [use() if len(m) == 1 else use("finish_task", 2, claim="completed")]})
    assert out.stop == "final_tool" and len(done) == 1 and claude.sent == [] and llm.project_cost("p1") == pytest.approx(0.02)


def test_other_providers_are_refused(claude):
    with pytest.raises(llm.LLMError, match="only supports Claude"):
        ask(model="gemini/gemini-3.8-flash")


# ---------------------------------------------------------------- a reply without a tool call
def says(text, *more):
    return ok(think(), {"type": "text", "text": text}, *more, stop="end_turn")


def test_text_instead_of_a_call_is_asked_again_with_a_call_required(claude):
    """The same request again gets the same answer (run of 2026-12-28: three in a row, all billed). tool_choice is not part of what thinking is bound to."""
    claude.script += [says("我決定放棄。"), ok(use("finish_task", 2, claim="gave_up"))]
    kw = {"system": SYSTEM, "tools": TOOLS, "state": {"project_id": "p1"}, "model": H}
    reply, turns, *_ = lt.ask_until_usable(START, **kw)
    assert (reply.calls[0].name, turns) == ("finish_task", 2)
    choices = [b.pop("tool_choice") for b in claude.sent]
    assert choices == [{"type": t, "disable_parallel_tool_use": True} for t in ("auto", "any")] and claude.sent[0] == claude.sent[1]
    claude.script += [ok(use())]                                                  # only for this step
    lt.ask_until_usable(START, **kw)
    assert claude.sent[-1]["tool_choice"]["type"] == "auto"


def test_a_model_that_refuses_forcing_is_never_sent_it(claude):
    claude.script += [says("好的。"), ok(use())]
    lt.ask_until_usable(START, system=SYSTEM, tools=TOOLS, state={"project_id": "p1"}, model=S)
    assert [b["tool_choice"]["type"] for b in claude.sent] == ["auto", "auto"]


def test_every_dropped_reply_says_why(claude):
    key = "sk-ant-api03-abcdefghijklmnopqrstu"
    claude.script += [says("金鑰 " + key + " " + "長" * 900), ok(use("unknown_tool")), ok(use(), stop="max_tokens"), ok(use())]
    kw = {"system": SYSTEM, "tools": TOOLS, "state": {"project_id": "p1"}, "model": H}
    reply, turns, *_ = lt.ask_until_usable(START, max_invalid=4, **kw)
    assert turns == 4 and [(d["stop_reason"], d["tool_call"]) for d in reply.dropped] == [("end_turn", False), ("tool_use", True), ("max_tokens", True)]
    first = reply.dropped[0]
    assert "沒有工具呼叫" in first["reason"] and first["excerpt"].count("長") > 300 and len(first["excerpt"]) == 500
    assert "abcdefghijkl" not in str(reply.dropped) and "sig-" not in str(reply.dropped) and "unknown_tool" in reply.dropped[1]["excerpt"]
    claude.script += [says("不")] * 3
    with pytest.raises(lt.OutputInvalid) as e:
        lt.ask_until_usable(START, **kw)
    assert len(e.value.dropped) == 3
