"""PM 2026-12-25, after the recheck of 8b9e941: refusals in dev / lookup, model settings at start-up, requests whose answer is lost, waiting for a slot.
No real calls: a fake Claude on 127.0.0.1 or a scripted litellm.completion."""
import json
import threading
import time
from types import SimpleNamespace as NS

import pytest

from backend.agents.common import llm, llm_tools as lt
from backend.agents.common.tests.test_llm_tools import H, START, S, ask, claude, err, ok, use  # noqa: F401  (fixture)

HI = [{"role": "user", "content": "hi"}]


def answers(monkeypatch, *items):
    """litellm.completion gives these in order: (text, finish_reason) or an exception. Returns the models asked."""
    asked, items = [], list(items)

    def fake(**kw):
        asked.append(kw["model"])
        item = items.pop(0)
        if isinstance(item, Exception):
            raise item
        return NS(choices=[NS(message=NS(content=item[0]), finish_reason=item[1])], usage=NS(prompt_tokens=10, completion_tokens=5))
    monkeypatch.setattr(llm.litellm, "completion", fake)
    return asked


# ---------------------------------------------------------------- refusals
def test_a_refusal_never_becomes_source_code(claude, monkeypatch, tmp_path):  # noqa: F811
    from backend.agents.dev import agent
    asked = answers(monkeypatch, ("I can't help with that.", "content_filter"))
    page = tmp_path / "src/generated/pages/Page0.jsx"
    page.parent.mkdir(parents=True)
    page.write_text("broken", encoding="utf-8")
    written, notes = {}, []
    store = NS(write_file=lambda info, rel, text: written.__setitem__(rel, text))
    assert agent._fix(NS(path=tmp_path), store, {"pages": [{"name": "首頁", "sections": []}]}, "error in src/generated/pages/Page0.jsx", {}, 1, notes, state={"project_id": "p1"})
    assert len(asked) == 1 and "can't help" not in str(written) and "拒答" in notes[0] and list(written) == ["src/generated/pages/Page0.jsx"]


def test_the_dev_layer_passes_a_refusal_on(claude, monkeypatch):  # noqa: F811
    from backend.agents.dev import llm as dev
    answers(monkeypatch, ('{"files": []}', "content_filter"))
    with pytest.raises(llm.ModelRefused) as e:
        dev.complete("x", state={"project_id": "p1"})
    assert e.value.error_kind == "refused"               # what the fix loop of dev/agent.py stops on


def test_lookup_does_not_use_json_that_comes_with_a_refusal(claude, monkeypatch):  # noqa: F811
    from backend.agents.research import lookup
    plan = [{"id": "L1", "subjects": ["甲"], "topics": [{"key": "price", "label": "價格"}]}]
    monkeypatch.setattr(lookup, "plan_of", lambda _spec: plan)
    monkeypatch.setattr(lookup, "domain_of", lambda _p: "")
    monkeypatch.setattr(lookup, "pick_pages", lambda *a: [{"id": "P1", "title": "t", "url": "https://example.com", "text": "價格 100 元"}])
    asked = answers(monkeypatch, ('{"topics": {"price": {"text": "價格 100 元", "page": "P1"}}}', "content_filter"))
    out = lookup.lookup({"project_id": "p1"}, search=lambda q: [], fetch=lambda u: "")
    assert len(asked) == 1 and out["searched_at"] is None and "拒答" in out["dropped"][0]["reason"]


# ---------------------------------------------------------------- model settings
@pytest.mark.parametrize("name, value", [("LLM_MODEL_STRONG", "anthropic/claude-opus-5-6"), ("LLM_MODEL_VISION", "anthropic/claude-fable-5-2"),
                                         ("LLM_FALLBACK_CHEAP", f"{H},anthropic/claude-Opus-5-5")])
def test_start_up_names_the_setting_that_is_not_allowed(monkeypatch, name, value):
    llm.check_models()
    monkeypatch.setenv(name, value)
    with pytest.raises(llm.BadModelSetting, match=name):
        llm.check_models()


def test_a_bad_strong_model_is_not_reported_as_no_quota(claude, monkeypatch):  # noqa: F811
    monkeypatch.setenv("LLM_MODEL_STRONG", "anthropic/claude-opus-5-6")
    for f in (lambda: llm.can_use("strong"), lambda: llm._strong_differs("default")):
        with pytest.raises(llm.BadModelSetting, match="不使用"):
            f()


# ---------------------------------------------------------------- answers that never came
def test_lost_answers_are_booked_at_the_worst_case_and_reach_the_cap(claude, monkeypatch):  # noqa: F811
    monkeypatch.setenv("LLM_BUDGET_USD", "0.01")
    claude.script += ["hang"] * 20
    calls = 0
    with pytest.raises(llm.BudgetExceeded):
        for calls in range(20):
            with pytest.raises(lt.CallTimeout):
                ask(timeout=0.2, max_retries=0)
    # 8000 output tokens of Haiku are US$0.004: the third or an earlier one crosses US$0.01
    assert 1 < calls <= 3 and all(r["cost_unknown"] == 1 and r["cost_usd"] >= 0.004 for r in claude.records)


def test_the_real_cost_is_added_to_the_lost_one(claude):  # noqa: F811
    claude.script += ["hang", ok(use())]
    reply = ask(timeout=0.3)
    assert reply.cost_usd == claude.records[0]["cost_usd"] > 0.004 and claude.records[0]["cost_unknown"] == 1


def test_an_image_counts_as_tokens_not_as_its_base64(monkeypatch, claude):  # noqa: F811
    img = {"type": "image", "source": {"type": "base64", "data": "A" * 1_000_000}}
    assert llm._worst_cost(H, [img], 0) == pytest.approx(llm.IMAGE_TOKENS * 0.1e-6 * 1.25)


def test_complete_books_them_too_but_not_a_failed_connection(claude, monkeypatch):  # noqa: F811
    monkeypatch.setenv("LLM_MAX_RETRIES", "0")
    timeout = llm.litellm.Timeout(message="timed out", model=H, llm_provider="anthropic")
    answers(monkeypatch, timeout)
    with pytest.raises(llm.LLMError):
        llm.complete(HI, state={"project_id": "p1"}, max_tokens=4000)
    assert claude.records[-1]["cost_unknown"] == 1 and claude.records[-1]["cost_usd"] >= 0.002
    refused = llm.litellm.APIConnectionError(message="refused", model=H, llm_provider="anthropic")
    refused.__cause__ = ConnectionRefusedError()
    answers(monkeypatch, refused)
    with pytest.raises(llm.LLMError):
        llm.complete(HI, state={"project_id": "p1"})
    assert (claude.records[-1]["cost_unknown"], claude.records[-1]["cost_usd"]) == (0, 0.0)


def test_the_database_keeps_the_count(monkeypatch, tmp_path):
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "t.db"))
    from backend.app import db, usage
    db.init_db()
    pid = db.create_project("想法", "標題", {})["id"]
    usage.sink({"project_id": pid, "agent": "testing", "model": H, "cost_usd": 0.004, "cost_unknown": 2, "ok": False})
    usage.sink({"project_id": pid, "agent": "pm", "model": H, "cost_usd": 0.001})
    s = db.usage_summary(pid)
    assert [c["cost_unknown"] for c in s["calls"]] == [2, 0] and s["total"]["cost_usd"] == 0.005


# ---------------------------------------------------------------- waiting for a slot
def test_waiting_for_a_slot_may_outlast_one_request_timeout(claude, monkeypatch):  # noqa: F811
    monkeypatch.setenv("LLM_MAX_CONCURRENCY", "1")
    monkeypatch.setenv("LLM_DEADLINE_MARGIN_S", "0")
    monkeypatch.setenv("LLM_DEADLINE_MIN_CALL_S", "0.1")
    claude.script += [ok(use())]
    slots = llm._semaphore()
    slots.acquire()
    threading.Timer(1.0, slots.release).start()
    assert ask(timeout=0.5, state={"project_id": "p1", "_step_deadline": time.time() + 20}).stop_reason == "tool_use"      # waited 1 s > 0.5 s


# ---------------------------------------------------------------- where the quota ledger lives
@pytest.fixture
def moved(monkeypatch, tmp_path):
    """The real rules (not the test path), with backend/data and the database folder both under tmp_path."""
    from backend.agents.common import quota
    monkeypatch.setattr(quota, "_in_test", lambda: False)
    monkeypatch.delenv("LLM_QUOTA_DB", raising=False)
    monkeypatch.setenv("LLM_RPM", "0")
    monkeypatch.setenv("LLM_RPD", "5")
    monkeypatch.setattr(quota, "_DEFAULT_DB", tmp_path / "old" / "llm_quota.db")
    monkeypatch.delenv("IDEA2POC_DB", raising=False)
    return quota, tmp_path


def test_the_ledger_follows_the_database_and_can_be_set(moved, monkeypatch):
    quota, tmp = moved
    assert quota.db_path() == tmp / "old" / "llm_quota.db"
    monkeypatch.setenv("IDEA2POC_DB", str(tmp / "vol" / "app.db"))
    assert quota.db_path() == tmp / "vol" / "llm_quota.db"
    quota.acquire(H)
    assert not (tmp / "old").exists()                        # nothing is written next to the source any more
    monkeypatch.setenv("LLM_QUOTA_DB", str(tmp / "x.db"))
    assert quota.db_path() == tmp / "x.db"


def test_an_old_ledger_is_carried_over_once(moved, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    quota, tmp = moved
    quota.record(H, 3)
    monkeypatch.setenv("IDEA2POC_DB", str(tmp / "vol" / "app.db"))
    with ThreadPoolExecutor(4) as pool:
        assert list(pool.map(lambda _: quota.remaining(H), range(4))) == [2] * 4     # not back to 5, not copied four times
    quota.acquire(H)
    assert quota.remaining(H) == 1


def test_an_old_ledger_that_cannot_be_read_is_not_ignored(moved, monkeypatch):
    quota, tmp = moved
    (tmp / "old").mkdir()
    (tmp / "old" / "llm_quota.db").write_bytes(b"not a database at all" * 50)
    monkeypatch.setenv("IDEA2POC_DB", str(tmp / "vol" / "app.db"))
    for _ in range(2):                                       # also not on the second try
        with pytest.raises(RuntimeError, match="LLM_QUOTA_DB"):
            quota.acquire(H)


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


# ---------------------------------------------------------------- what the user is told, and what the log may hold
def test_a_bad_key_and_a_long_conversation_have_their_own_message(claude):  # noqa: F811
    from backend.app.testing import agent_steps, documents
    for answer, kind, code in ((err(401, "authentication_error"), "auth", "model_auth_failed"), (err(413, "request_too_large"), "context", "model_context_exceeded")):
        claude.script.append(answer)
        with pytest.raises(llm.LLMError) as e:
            ask()
        assert e.value.error_kind == kind and agent_steps.KINDS[kind] == code
        assert documents.explain(e.value) == ("failed", {"code": f"model_{kind}", "message": documents.MODEL_ERRORS[kind]}) and "再試一次" not in documents.MODEL_ERRORS[kind]


def test_a_key_in_an_error_reaches_neither_the_traceback_nor_the_log(claude, monkeypatch, caplog):  # noqa: F811
    import traceback
    from backend.app.testing import documents
    key = "sk-ant-" + "FAKE0" * 6

    def fail(**_kw):
        raise ValueError("x" * 400 + key)
    monkeypatch.setattr(lt, "_send", fail)
    monkeypatch.setattr(llm.litellm, "completion", fail)
    for call in (ask, lambda: llm.complete([{"role": "user", "content": "x"}])):
        try:
            call()
        except llm.LLMError:
            assert key not in traceback.format_exc()
        else:
            raise AssertionError("it should have failed")
    try:
        raise ValueError(key)
    except ValueError:
        documents.log_failure("產生 plan 失敗", "p1")
    assert "產生 plan 失敗" in caplog.text and key not in caplog.text


# ---------------------------------------------------------------- each failure has its own words
def test_settings_and_the_anthropic_limit_are_not_a_bad_reply(claude, monkeypatch):  # noqa: F811
    from backend.app import failure
    from backend.app.testing import documents
    said = "You have reached your specified API usage limits. You will regain access later."
    found = []

    def kind(call):
        with pytest.raises(llm.LLMError) as e:
            call()
        found.append(e.value.error_kind)
    claude.script.append(err(400, "invalid_request_error", said))
    kind(ask)
    asked = answers(monkeypatch, *[llm.litellm.BadRequestError(message=said, model=H, llm_provider="anthropic")] * 3)
    kind(lambda: llm.complete(HI))
    assert len(asked) == 1                                          # not asked again, no backup model
    kind(lambda: llm._need_price("anthropic/claude-unheard-of"))
    monkeypatch.setenv("LLM_MODEL_STRONG", "anthropic/claude-opus-5-6")
    kind(lambda: llm.model_for("strong"))
    assert found == ["spend_limit", "spend_limit", "price_unknown", "model_setting"]
    words = [documents.MODEL_ERRORS[k] for k in (*dict.fromkeys(found), "llm", "quota", "truncated")]
    assert len(set(words)) == len(words) and all("再試也沒有用" in w for w in words[:3])
    assert all(k in failure.PLAIN and k in failure.NOT_RETRYABLE for k in found)


def test_a_key_at_the_cut_is_masked_before_shortening(monkeypatch, caplog):
    from backend.app.testing import agent_steps, documents
    key = "sk-ant-" + "FAKE0" * 6
    monkeypatch.setattr(llm, "RAW_MAX", 400)
    for tail in range(360, 440, 7):                                 # the cut falls before, inside and after the key
        try:
            raise ValueError(key + "y" * tail)
        except ValueError as e:
            documents.log_failure("失敗", "p1")
            agent_steps._error(e)
    assert "AI 步驟出錯" in caplog.text and "FAKE0" not in caplog.text
    assert "FAKE0" not in llm.redact("z" * 380 + key)
