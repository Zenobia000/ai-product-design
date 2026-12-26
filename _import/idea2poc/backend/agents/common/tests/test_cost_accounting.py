"""What a request costs is never booked as nothing when it is not known, and the spending limit holds. No real calls: LiteLLM itself talks to a
fake server on 127.0.0.1 that really cuts the connection, or litellm.completion is replaced."""
import json
import socket
import struct
import threading
import time
from types import SimpleNamespace as NS

import pytest

from backend.agents.common import llm, llm_tools as lt
from backend.agents.common.tests.test_llm_guards import HI, answers
from backend.agents.common.tests.test_llm_tools import H, ask, claude, ok, use  # noqa: F401  (fixture)

GOOD = {"id": "m", "type": "message", "role": "assistant", "model": "claude-haiku-5-5", "content": [{"type": "text", "text": "ok"}], "stop_reason": "end_turn"}


# ---------------------------------------------------------------- answers lost on the way, through the real LiteLLM
@pytest.fixture
def wire(claude, monkeypatch):  # noqa: F811
    """serve(mode, …): what the server does with each request in turn, the last one for all that follow. Returns the count of requests."""
    socks = []

    def serve(*modes):
        srv, seen = socket.create_server(("127.0.0.1", 0)), []
        socks.append(srv)

        def reply(c, status, body, length=None):
            c.sendall(f"HTTP/1.1 {status} X\r\nContent-Type: application/json\r\nContent-Length: {length or len(body)}\r\nConnection: close\r\n\r\n".encode() + body)

        def one(c):
            f = c.makefile("rb")
            size = 0
            while (line := f.readline()) not in (b"\r\n", b""):
                if line.lower().startswith(b"content-length:"):
                    size = int(line.split(b":")[1])
            f.read(size)                                    # the request has arrived in full: Anthropic would be working on it
            mode = modes[min(len(seen), len(modes) - 1)]
            seen.append(mode)
            if mode == "part":
                reply(c, 200, b'{"id":', 900)
            elif mode == "reset":
                c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
            elif mode == "hang":
                time.sleep(1.5)
            elif mode == "garbage":
                reply(c, 200, b"<html>")
            elif isinstance(mode, int):
                reply(c, mode, b'{"type":"error","error":{"type":"api_error","message":"x"}}')
            elif isinstance(mode, dict):
                reply(c, 200, json.dumps(mode).encode())
            f.close()
            c.close()

        def loop():
            while True:
                try:
                    c, _ = srv.accept()
                except OSError:
                    return
                threading.Thread(target=one, args=(c,), daemon=True).start()
        threading.Thread(target=loop, daemon=True).start()
        monkeypatch.setenv("ANTHROPIC_API_BASE", f"http://127.0.0.1:{srv.getsockname()[1]}")
        monkeypatch.setenv("ANTHROPIC_BASE_URL", f"http://127.0.0.1:{srv.getsockname()[1]}")
        return seen
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key-not-real")
    monkeypatch.setenv("LLM_ALLOW_REAL_IN_TESTS", "1")      # "real" = LiteLLM is not replaced; the address is ours
    monkeypatch.setenv("LLM_FALLBACK_DEFAULT", "none")
    pause = time.sleep
    monkeypatch.setattr(llm.time, "sleep", lambda s: pause(min(s, 0.01)) if threading.current_thread() is threading.main_thread() else pause(s))
    yield serve
    for x in socks:
        x.close()


def text(**kw):
    return llm.complete(HI, state={"project_id": "p1"}, max_tokens=4000, **kw)


@pytest.mark.parametrize("mode", ["close", "part", "reset", "hang", "garbage"])
def test_a_lost_answer_is_booked_and_asked_for_once_more_only(wire, claude, mode):  # noqa: F811
    seen = wire(mode)
    with pytest.raises(llm.LLMError):
        text(timeout=0.5)
    n = 1 if mode == "hang" else 2                # waited out: not sent again as it was (2026-12-26); a cut connection: once more
    assert len(seen) == n
    rec = claude.records[-1]
    assert rec["cost_unknown"] == n and rec["cost_usd"] >= n * 4000 * 0.5e-6


@pytest.mark.parametrize("status", [500, 529])
def test_an_error_from_the_provider_is_not_a_lost_answer(wire, claude, monkeypatch, status):  # noqa: F811
    monkeypatch.setenv("LLM_MAX_RETRIES", "2")
    seen = wire(status)
    with pytest.raises(llm.LLMError):
        text()
    assert len(seen) == 3 and (claude.records[-1]["cost_unknown"], claude.records[-1]["cost_usd"]) == (0, 0.0)


def test_no_connection_costs_nothing(wire, claude, monkeypatch):  # noqa: F811
    monkeypatch.setenv("LLM_MAX_RETRIES", "0")
    with socket.create_server(("127.0.0.1", 0)) as free:
        port = free.getsockname()[1]
    monkeypatch.setenv("ANTHROPIC_API_BASE", f"http://127.0.0.1:{port}")
    with pytest.raises(llm.LLMError):
        text()
    assert (claude.records[-1]["cost_unknown"], claude.records[-1]["cost_usd"]) == (0, 0.0)


def test_the_answer_after_a_lost_one_is_used_and_both_are_booked(wire, claude):  # noqa: F811
    wire("close", {**GOOD, "usage": {"input_tokens": 1000, "output_tokens": 100}})
    assert text() == "ok"
    rec = claude.records[-1]
    assert rec["cost_unknown"] == 1 and rec["cost_usd"] == pytest.approx(llm._worst_cost(H, HI, llm.out_limit(H, 4000)) + 1000 * 0.1e-6 + 100 * 0.5e-6)


# ---------------------------------------------------------------- replies that do not say what they used
@pytest.mark.parametrize("usage", [None, {}, {"input_tokens": 0, "output_tokens": 0}])
def test_a_tool_reply_without_usage_is_not_free(claude, usage):  # noqa: F811
    status, headers, body = ok(use())
    msg = json.loads(body) if isinstance(body, (bytes, str)) else dict(body)
    msg.pop("usage", None)
    if usage is not None:
        msg["usage"] = usage
    claude.script.append((status, headers, json.dumps(msg).encode() if isinstance(body, bytes) else json.dumps(msg) if isinstance(body, str) else msg))
    ask()
    assert claude.records[-1]["cost_unknown"] == 1 and claude.records[-1]["cost_usd"] >= 0.004


def test_a_text_reply_without_usage_is_not_free(claude, monkeypatch):  # noqa: F811
    monkeypatch.setattr(llm.litellm, "completion", lambda **_kw: NS(choices=[NS(message=NS(content="ok"), finish_reason="stop")], usage=None))
    assert text() == "ok"
    assert claude.records[-1]["cost_unknown"] == 1 and claude.records[-1]["cost_usd"] >= 0.002


# ---------------------------------------------------------------- records that cannot be written
def test_nothing_more_is_sent_until_the_record_is_written(claude, monkeypatch):  # noqa: F811
    db, broken = [], [True]

    def sink(rec):
        if broken[0]:
            raise OSError("disk full")
        db.append(rec)
    monkeypatch.setattr(llm, "_sinks", [sink])
    monkeypatch.setattr(llm, "_unwritten", {})
    monkeypatch.setattr(llm, "_budget_provider", lambda _p: (5.0, sum(r["cost_usd"] for r in db)))
    asked = answers(monkeypatch, ("one", "stop"), ("two", "stop"))
    assert text() == "one"                                  # paid for: the answer is not thrown away
    for call in (text, ask):
        with pytest.raises(llm.BudgetUnknown, match="寫不進"):
            call()
    assert len(asked) == 1 and claude.sent == [] and len(llm._unwritten["p1"]) == 1
    broken[0] = False
    assert text() == "two" and len(db) == 2 and not llm._unwritten


def test_the_backend_really_refuses_when_its_table_is_gone(claude, monkeypatch, tmp_path):  # noqa: F811
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "t.db"))
    from backend.app import budget, db, usage
    db.init_db()
    pid = db.create_project("想法", "標題", {"budget_usd": 1.0})["id"]
    monkeypatch.setattr(llm, "_sinks", [usage.sink])
    monkeypatch.setattr(llm, "_unwritten", {})
    monkeypatch.setattr(llm, "_budget_provider", budget.provider)
    answers(monkeypatch, ("one", "stop"), ("two", "stop"))
    add = db.add_usage
    monkeypatch.setattr(db, "add_usage", lambda *a, **k: (_ for _ in ()).throw(OSError("disk full")))
    llm.complete(HI, state={"project_id": pid})
    with pytest.raises(llm.BudgetUnknown):
        llm.complete(HI, state={"project_id": pid})
    monkeypatch.setattr(db, "add_usage", add)
    llm.complete(HI, state={"project_id": pid})
    assert len(db.usage_summary(pid)["calls"]) == 2


# ---------------------------------------------------------------- the prototype's own AI helpers
def test_the_helpers_of_the_prototype_obey_the_project_limit(claude, monkeypatch):  # noqa: F811
    from backend.agents.common import poc_ask, poc_fill
    monkeypatch.setattr(llm, "_budget_provider", lambda p: (1.0, 1.0 if p == "p1" else 0.0))
    monkeypatch.setattr(llm.litellm, "completion", lambda **_kw: pytest.fail("it was sent"))
    with pytest.raises(llm.BudgetExceeded):
        poc_fill.fill_fields("明天下午三點", [{"id": "when", "label": "時間", "type": "text"}], "2026-12-25", "zh-TW", project_id="p1")
    with pytest.raises(llm.BudgetExceeded):
        poc_ask._call(HI, "x", 5.0, project_id="p1")


def test_the_route_passes_the_project_on(monkeypatch):
    from backend.app import poc_fill as route
    got = {}
    monkeypatch.setattr("backend.agents.common.poc_fill.fill_fields", lambda *a, **k: got.update(k) or {})
    route._call_ai(route.FillRequest(text="x", fields=[], today="2026-12-25", lang="zh-TW", project_id="p1"))
    assert got["project_id"] == "p1"


# ---------------------------------------------------------------- start-up and prices
def test_importing_never_goes_out_and_uses_our_own_prices():
    """In a fresh process, with settings that ask for the remote files: any attempt to connect or look up a name fails the test."""
    import os
    import subprocess
    import sys
    code = """
import socket, json
tried = []
def no(*a, **k):
    tried.append(str(a)[:200]); raise OSError("no network in this test")
socket.getaddrinfo = socket.create_connection = no
socket.socket.connect = socket.socket.connect_ex = no
from backend.agents.common import llm
import litellm
cost = lambda m, **k: litellm.cost_per_token(model="anthropic/" + m, **k)
print(json.dumps([tried, cost("claude-haiku-5-5", prompt_tokens=100000, completion_tokens=1000), cost("claude-haiku-5-5", prompt_tokens=200000, completion_tokens=1000),
                  cost("claude-sonnet-5-6", prompt_tokens=200000, completion_tokens=1000)]))"""
    env = {**os.environ, "LITELLM_LOCAL_MODEL_COST_MAP": "False", "LITELLM_LOCAL_ANTHROPIC_BETA_HEADERS": "False"}
    p = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stderr[-2000:]
    tried, short, long, sonnet = json.loads(p.stdout.strip().splitlines()[-1])
    assert tried == []
    assert short == pytest.approx([0.01, 0.0005]) and long == pytest.approx([0.1, 0.0025]) and sonnet == pytest.approx([0.4, 0.01])


def test_our_prices_win_over_the_list(monkeypatch):
    import litellm
    monkeypatch.setitem(litellm.model_cost, "claude-haiku-5-5", {**litellm.model_cost["claude-haiku-5-5"], "input_cost_per_token": 0.0, "output_cost_per_token": 0.0})
    llm._register_prices()
    assert litellm.model_cost["claude-haiku-5-5"]["output_cost_per_token"] == pytest.approx(0.5e-6)


@pytest.mark.parametrize("broken", [lambda _p: 1 / 0, lambda _p: (None, 0), lambda _p: (float("nan"), 0)])
def test_an_unreadable_limit_stops_the_call(claude, monkeypatch, broken):  # noqa: F811
    monkeypatch.setattr(llm, "_budget_provider", broken)
    monkeypatch.setattr(llm.litellm, "completion", lambda **_kw: pytest.fail("it was sent"))
    for call in (ask, lambda: llm.complete([{"role": "user", "content": "x"}], state={"project_id": "p"})):
        with pytest.raises(llm.BudgetUnknown):
            call()
    assert claude.sent == []


# ---------------------------------------------------------------- requests sent at the same time, and asking again after a lost answer
def together(n, one):
    from concurrent.futures import ThreadPoolExecutor

    def guarded(_):
        try:
            one()
            return "ok"
        except llm.BudgetExceeded:
            return "stopped"
    with ThreadPoolExecutor(n) as pool:
        return list(pool.map(guarded, range(n)))


def test_a_batch_passes_the_limit_by_one_request_at_most(claude, monkeypatch):  # noqa: F811
    """Without holds all 12 are sent: they are checked before any of them is booked."""
    monkeypatch.setenv("LLM_BUDGET_USD", "0.01")
    monkeypatch.setenv("LLM_MAX_CONCURRENCY", "12")
    most, now, sent, lock = 0, 0, 0, threading.Lock()
    pair = threading.Barrier(2)                             # the first two wait for each other: no guessing how busy the machine is

    def slow(**kw):
        nonlocal most, now, sent
        with lock:
            now, sent = now + 1, sent + 1
            most, first = max(most, now), sent <= 2
        if first:
            pair.wait(30)
        with lock:
            now -= 1
        return NS(choices=[NS(message=NS(content="ok"), finish_reason="stop")], usage=NS(prompt_tokens=10, completion_tokens=5))
    monkeypatch.setattr(llm.litellm, "completion", slow)
    monkeypatch.setattr(llm, "_cost", lambda resp, model: 0.004)
    monkeypatch.setattr(llm, "_worst_cost", lambda *a: 0.004)
    out = together(12, lambda: llm.complete(HI, state={"project_id": "p-batch"}))
    assert out.count("ok") == 3 and llm.project_cost("p-batch") == pytest.approx(0.012)          # 0.008 < 0.01, so the third may go: alone
    assert most == 2 and not llm._holds
    assert len([r for r in claude.records if r["project_id"] == "p-batch"]) == 3                  # stopped ones are not calls


def test_the_tool_path_and_the_text_path_see_each_other(claude, monkeypatch):  # noqa: F811
    monkeypatch.setenv("LLM_BUDGET_USD", "0.01")
    hold = llm.Hold({"project_id": "p1"})
    hold.before(0.009)
    claude.script += [ok(use())]
    done = []
    t = threading.Thread(target=lambda: done.append(ask()))
    t.start()
    time.sleep(0.3)
    assert not done and not claude.records                                  # waits for the request on its way
    hold.after(0.001)
    hold.done()
    t.join(5)
    assert len(done) == 1


def test_what_a_call_paid_before_its_retry_counts(claude, monkeypatch):  # noqa: F811
    monkeypatch.setenv("LLM_BUDGET_USD", "0.003")
    claude.script += ["hang", ok(use())]
    with pytest.raises(llm.BudgetExceeded):
        ask(timeout=0.2)                                                    # the lost answer alone may have cost 0.004
    assert [r["cost_unknown"] for r in claude.records] == [1]


@pytest.mark.parametrize("path", ["tools", "text"])
def test_a_lost_answer_is_asked_for_once_more_and_no_further(claude, monkeypatch, path):  # noqa: F811
    if path == "tools":
        claude.script += ["hang"] * 5
        with pytest.raises(lt.CallTimeout):
            ask(timeout=0.2, max_retries=4)
    else:
        monkeypatch.setattr(time, "sleep", lambda s: None)
        asked = answers(monkeypatch, *[llm.litellm.Timeout(message="timed out", model=H, llm_provider="anthropic")] * 6)
        with pytest.raises(llm.LLMError):
            llm.complete(HI, state={"project_id": "p1"})
        assert len(asked) == 1                              # waited out: stops there (PM 2026-12-26)
    n = 2 if path == "tools" else 1
    assert claude.records[-1]["cost_unknown"] == n and claude.records[-1]["retries"] == n - 1


def test_judging_is_not_stopped_but_others_see_it(monkeypatch):
    monkeypatch.setattr(llm, "_budget_provider", lambda _p: (1.0, 0.0))
    judge, other = llm.Hold({"project_id": "p"}, gate=False), llm.Hold({"project_id": "p", "_step_deadline": time.time() + 5.2})
    judge.after(3.0)
    judge.before(1.0)
    with pytest.raises(llm.BudgetExceeded):
        other.before(0.1)
    judge.done(), other.done()


def test_a_test_round_and_the_project_have_separate_limits(monkeypatch):
    now = {"scope": "run1"}
    monkeypatch.setattr(llm, "_budget_provider", None)
    monkeypatch.setattr(llm, "_budget_scope", None)
    llm.set_budget_provider(lambda _p: (1.0, 0.0), lambda _p: now["scope"])
    run = llm.Hold({"project_id": "p"})
    run.after(2.0)
    now["scope"] = ""
    project = llm.Hold({"project_id": "p"})
    project.before(0.5)                                                     # not stopped by what the round spent
    run.done(), project.done()


def test_waiting_for_the_others_ends_with_the_step(monkeypatch):
    monkeypatch.setattr(llm, "_budget_provider", lambda _p: (1.0, 0.0))
    monkeypatch.setenv("LLM_DEADLINE_MARGIN_S", "0")
    monkeypatch.setenv("LLM_DEADLINE_MIN_CALL_S", "0.2")
    first, second = llm.Hold({"project_id": "p"}), llm.Hold({"project_id": "p", "_step_deadline": time.time() + 0.6})
    first.before(0.9)
    with pytest.raises(llm.StepDeadline):
        second.before(0.5)
    first.done(), second.done()


def test_a_person_waiting_does_not_wait_longer_because_of_the_limit(claude, monkeypatch):  # noqa: F811
    """once=True: what the wait for the others took comes off the time the request itself gets."""
    monkeypatch.setattr(llm, "_budget_provider", lambda _p: (1.0, 0.0))
    monkeypatch.setattr(llm, "_worst_cost", lambda *a: 0.5)
    asked = []

    def reply(**kw):
        asked.append(kw["timeout"])
        return NS(choices=[NS(message=NS(content="ok"), finish_reason="stop")], usage=NS(prompt_tokens=10, completion_tokens=5))
    monkeypatch.setattr(llm.litellm, "completion", reply)
    other = llm.Hold({"project_id": "p1"})
    other.before(0.9)
    threading.Timer(0.6, other.done).start()
    assert text(once=True, timeout=2) == "ok" and asked[0] < 1.6
    other = llm.Hold({"project_id": "p1"})
    other.before(0.9)
    with pytest.raises(llm.StepDeadline):
        text(once=True, timeout=0.3)
    other.done()
    assert len(asked) == 1


# ---------------------------------------------------------------- the backend is closed while a request is on its way
@pytest.fixture
def backend(claude, monkeypatch, tmp_path):  # noqa: F811
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "t.db"))
    from backend.app import budget, db, usage
    db.init_db()
    monkeypatch.setattr(llm, "_sinks", [usage.sink])
    monkeypatch.setattr(llm, "_unwritten", {})
    monkeypatch.setattr(llm, "_budget_provider", budget.provider)
    monkeypatch.setattr(llm, "_budget_scope", budget.scope)
    monkeypatch.setattr(llm, "_journal", (usage.in_flight, db.landed))

    def waiting():
        with db.conn() as c:
            return [dict(r) for r in c.execute("SELECT * FROM llm_in_flight")]
    return NS(db=db, usage=usage, waiting=waiting, pid=db.create_project("想法", "標題", {"budget_usd": 5.0})["id"])


class Killed(BaseException):
    """The process ends: nothing after this point runs."""


@pytest.mark.parametrize("path", ["text", "tools"])
def test_a_request_cut_off_by_closing_is_booked_at_the_next_start(backend, claude, monkeypatch, path):  # noqa: F811
    db, left = backend.db, []
    monkeypatch.setattr(llm, "_worst_cost", lambda *a: 0.25)

    def killed(**kw):
        left.extend(backend.waiting())                      # what is on disk at the moment the request is on its way
        raise Killed
    monkeypatch.setattr(llm.litellm, "completion", killed)
    monkeypatch.setattr(lt, "_client", lambda: NS(messages=NS(with_raw_response=NS(create=killed))))
    with pytest.raises(Killed):
        llm.complete(HI, state={"project_id": backend.pid}, agent="a") if path == "text" else ask(state={"project_id": backend.pid})
    assert [(r["cost_usd"], r["project_id"]) for r in left] == [(0.25, backend.pid)]
    with db.conn() as c:                                    # put the disk back to that moment
        c.execute("DELETE FROM llm_usage")
        c.execute("DELETE FROM llm_in_flight")
    r = left[0]
    db.in_flight(r["key"], r["project_id"], r["cost_usd"], r["agent"], r["model"], r["tier"])
    assert db.book_cut_off() == 1 and backend.waiting() == []
    call = db.usage_summary(backend.pid)["calls"][0]
    assert (call["cost_usd"], call["cost_unknown"], call["ok"]) == (0.25, 1, 0) and db.spent(backend.pid) == 0.25
    assert db.book_cut_off() == 0                           # once only


def test_a_finished_request_leaves_nothing_behind(backend, monkeypatch):
    answers(monkeypatch, ("one", "stop"))
    assert llm.complete(HI, state={"project_id": backend.pid}) == "one"
    assert backend.waiting() == [] and backend.db.book_cut_off() == 0 and len(backend.db.usage_summary(backend.pid)["calls"]) == 1


def test_an_answer_whose_record_could_not_be_written_stays_on_the_list(backend, monkeypatch):
    """Closed before it could be written after all: the next start still knows about it. Written later: it is taken off."""
    answers(monkeypatch, ("one", "stop"), ("two", "stop"))
    monkeypatch.setattr(llm, "_cost", lambda resp, model: 0.01)
    add = backend.db.add_usage
    monkeypatch.setattr(backend.db, "add_usage", lambda *a, **k: (_ for _ in ()).throw(OSError("disk full")))
    llm.complete(HI, state={"project_id": backend.pid})
    assert [r["cost_usd"] for r in backend.waiting()] == [pytest.approx(0.01)]        # what it really cost
    monkeypatch.setattr(backend.db, "add_usage", add)
    llm.complete(HI, state={"project_id": backend.pid})
    assert backend.waiting() == [] and backend.db.spent(backend.pid) == pytest.approx(0.02)


def test_nothing_is_sent_when_it_cannot_be_written_down_first(backend, monkeypatch):
    asked = answers(monkeypatch, ("one", "stop"))
    monkeypatch.setattr(backend.db, "in_flight", lambda *a, **k: (_ for _ in ()).throw(OSError("disk full")))
    with pytest.raises(llm.BudgetUnknown, match="沒有送出"):
        llm.complete(HI, state={"project_id": backend.pid})
    assert asked == [] and not llm._holds


def test_a_project_nobody_knows_is_not_sent_under_the_default_limit(backend, monkeypatch):
    asked = answers(monkeypatch, ("one", "stop"))
    with pytest.raises(llm.BudgetUnknown):
        llm.complete(HI, state={"project_id": "gone"})
    assert asked == []
    assert llm.complete(HI, state={}) == "one"               # without a project: only the daily count limits it


def test_a_cut_off_request_of_a_test_round_counts_for_that_round(backend):
    db, usage = backend.db, backend.usage
    from backend.app.testing import store
    run = store.create_run(backend.pid, device="desktop", target_version=1, persona_version=1, plan_version=1, budget_usd=0.15, snapshot={}, progress={})["id"]
    rec = {"project_id": backend.pid, "agent": "a", "model": H, "tier": "fast"}
    before = usage.context()
    usage.set_context(backend.pid, "a", None, run_id=run, step="decide")
    try:
        llm.Hold({"project_id": backend.pid}, rec=rec).before(0.1)
        llm._holds.clear()                                   # the process is gone; the next one starts
        db.book_cut_off()
        assert db.spent(backend.pid, run) == pytest.approx(0.1) and db.spent(backend.pid) == 0
        asked_again = llm.Hold({"project_id": backend.pid}, rec=rec)
        asked_again.before(0.1)                              # not refused: 0.1 of 0.15 is used
        asked_again.done(lambda: usage.record_usage(H, 1, 1, 0.1))
        assert db.spent(backend.pid, run) == pytest.approx(0.2) and db.book_cut_off() == 0           # counted once, for the same run
        with pytest.raises(llm.BudgetExceeded):
            llm.Hold({"project_id": backend.pid}, rec=rec).before(0.1)
    finally:
        usage.restore(before)
        llm._holds.clear()
