"""Multi-turn tool use on Claude: tool calls, prompt caching, thinking blocks sent back unchanged. Companion of llm.py.

`converse()`       one request on a conversation the caller keeps (the tester asks for one browser step per HTTP request)
`append_results()` adds the reply and its tool results to that conversation
`ask_until_usable()` the same, asking again when the reply cannot be used
`run_tool_loop()`  the whole loop, for agents whose tools run in this process

Why the anthropic SDK and not LiteLLM (1.113.4; evidence: docs/ai/llm-tool-calls.md): its chat path (llm.complete) reorders thinking
blocks, drops `strict` and reports schema_enforcement_failed as "stop". Its native Messages path sends the body as given, but on some
400 answers it removes all thinking blocks, or `strict` from every tool, sends again and reports success; the first cannot be
switched off. Here a request goes out unchanged or fails. Messages, system and tools are in Anthropic's own format.

Shared with llm.py, not copied: model names per tier, budget cap, quota ledger, concurrency cap, step time limit, usage records.
On purpose different from llm.complete(): no backup model. Thinking blocks belong to the model that wrote them, and a run whose
model changes halfway cannot be compared.

Failures are LLMErrors; `reason_of(e)` gives the 1→100 reason code (contracts/schemas/common.schema.json executionErrorReason,
plus budget_exceeded from the merge contract).
"""
from __future__ import annotations

import json
import os
import random
import re
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Iterable, Iterator, Optional, Union
from urllib.parse import urlsplit

from . import llm
from .llm import (AuthFailed, BudgetExceeded, CreditExhausted, LLMError, ModelRefused, ModelUnavailable, QuotaExceeded, RateLimited, SpendLimit, StepDeadline)

MAX_RETRY_WAIT_S = 60      # told to wait longer than this: report it instead of looking frozen (same as the Node version)
NOT_RUN = "一次只能做一個動作，這個沒有執行。"
EXCERPT = 500              # characters kept of a reply that was dropped


# ------------------------------------------------------------------ failures
class OutputInvalid(LLMError):
    """The reply cannot be used: cut off at max_tokens, schema_enforcement_failed, no usable tool call. `stop_reason` says which."""
    reason = "model_output_invalid"
    stop_reason: str = ""
    content: Any = None                 # the reply's blocks, when there was one


class OutputCut(OutputInvalid, llm.OutputCut):
    """The reply reached max_tokens and stops halfway. No part of it is used. (Raised for every cut-off reply: asking again is asking.ask's job.)"""
    error_kind = "truncated"


class ContextExceeded(LLMError):
    """The conversation is too long (rejected as too long, or the reply filled the context window)."""
    error_kind = "context"
    reason = "model_context_exceeded"


class CallTimeout(LLMError):
    """No reply in time on every attempt. Anthropic may still bill the request; the usage record cannot show that cost."""
    error_kind = "timeout"
    reason = "model_timeout"


_REASONS: tuple[tuple[type[LLMError], str], ...] = (
    (BudgetExceeded, "budget_exceeded"), (QuotaExceeded, "model_quota_exceeded"),      # CreditExhausted is a QuotaExceeded
    (StepDeadline, "model_timeout"), (RateLimited, "model_unavailable"), (ModelUnavailable, "model_unavailable"))


def reason_of(e: BaseException) -> str:
    """The 1→100 reason code of a failure from this module or llm.py."""
    own = getattr(e, "reason", None)
    if isinstance(own, str) and isinstance(e, LLMError):
        return own
    return next((code for cls, code in _REASONS if isinstance(e, cls)), "model_unavailable")


_TOO_LONG = re.compile(r"prompt is too long|request_too_large", re.I)


def _error_code(e: Exception) -> str:
    """error.details.error_code of Anthropic's error body, "" without one."""
    at: Any = getattr(e, "body", None)
    for key in ("error", "details", "error_code"):
        at = at.get(key) if isinstance(at, dict) else None
    return at if isinstance(at, str) else ""


def _failure(e: Exception, model: str) -> tuple[LLMError, bool]:
    """(what to raise, may it be retried). Status codes first; the text only where Anthropic gives no code."""
    if isinstance(e, LLMError):
        return e, False
    import anthropic
    full = llm.redact(str(e))           # compared in full, shown short
    text = full[:300]
    name = llm._short(model)
    if isinstance(e, anthropic.APITimeoutError):
        return CallTimeout(f"{name}：等不到回覆：{text}"), True
    if isinstance(e, anthropic.APIConnectionError):
        return ModelUnavailable(f"{name}：連不上：{text}"), True
    status = getattr(e, "status_code", None)
    if status is None:
        return LLMError(f"{type(e).__name__}: {text}"), False
    if status == 413 or (status == 400 and _TOO_LONG.search(full)):
        return ContextExceeded(f"{name}：對話太長：{text}"), False
    if status == 402 or (status == 400 and llm._CREDIT.search(full)):
        return CreditExhausted(f"{llm.CREDIT_MSG}｜{name}：{text}"), False
    if _error_code(e).endswith("spend_limit_reached") or (status == 400 and llm._SPEND.search(full)):
        return SpendLimit(f"{name}：已達 Anthropic 設定的花費上限：{text}"), False
    if status in (401, 403, 404):
        return AuthFailed(f"{name}：金鑰無效或沒有這個模型的權限（{status}）：{text}"), False
    if status in (408, 504):
        return CallTimeout(f"{name}：等不到回覆：{text}"), True
    if status == 429:
        return RateLimited(f"{name}：被限速：{text}"), True
    if status == 409 or status >= 500:                                  # 529 = overloaded
        return ModelUnavailable(f"{name}：暫時無法使用（{status}）：{text}"), True
    return LLMError(f"{name}：請求被拒絕（{status}）：{text}"), False


def _retry_after(e: Exception) -> Optional[float]:
    try:
        return max(0.0, float(e.response.headers["retry-after"]))
    except (AttributeError, KeyError, TypeError, ValueError):
        return None


# ------------------------------------------------------------------ transport
_clients: dict[tuple[str, str], Any] = {}
_clients_lock = threading.Lock()


def _client() -> Any:
    """Shared client (thread-safe, keeps connections). Same variables as llm.py; the SDK's other sign-in methods are not used."""
    import anthropic                    # here, so that llm.py's users do not need the package
    key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if not key:
        raise AuthFailed("沒有設定 ANTHROPIC_API_KEY")
    if not re.fullmatch(r"[\x21-\x7e]+", key):         # cannot be a header; the HTTP library's own error would print the key
        raise AuthFailed("ANTHROPIC_API_KEY 含有換行或不能使用的字元")
    base = os.getenv("ANTHROPIC_API_BASE") or os.getenv("ANTHROPIC_BASE_URL") or "https://api.anthropic.com"
    if os.getenv("PYTEST_CURRENT_TEST") and os.getenv("LLM_ALLOW_REAL_IN_TESTS") != "1" and urlsplit(base).hostname not in ("127.0.0.1", "localhost"):
        raise LLMError("pytest must not make real LLM calls: point ANTHROPIC_API_BASE at a local fake server")
    with _clients_lock:
        if (key, base) not in _clients:
            # max_retries=0: retries are done in converse(), where the budget and the step time limit are checked again.
            _clients[key, base] = anthropic.Anthropic(api_key=key, base_url=base, max_retries=0)
        return _clients[key, base]


def _send(*, model: str, timeout: float, **request: Any) -> dict:
    """The only place that sends. Returns the reply's JSON as received, not the SDK's typed copy, so it can go back unchanged."""
    raw = _client().messages.with_raw_response.create(model=model.split("/", 1)[1], timeout=timeout, **request)
    try:
        msg = raw.http_response.json()
    except ValueError:
        msg = None
    if not isinstance(msg, dict):
        raise OutputInvalid("Claude 的回覆不是可以解讀的內容")
    return msg


def _cost_unknown(e: Exception) -> bool:
    """The request may have been answered and billed without us seeing the usage: a timeout or a connection lost after sending,
    or a 200 that cannot be read. Not when no connection was made at all."""
    import anthropic
    if isinstance(e, anthropic.APIConnectionError):         # APITimeoutError is one
        return type(e.__cause__).__name__ not in ("ConnectError", "ConnectTimeout")     # by name: which HTTP library is the SDK's business
    return isinstance(e, OutputInvalid)


@contextmanager
def _slot(state: Optional[dict]) -> Iterator[None]:
    """One of the process's request slots. Waiting may take all that is left of the step, not just one request's timeout:
    waiting costs nothing, and giving up early would fail a step that still has time."""
    slots = llm._semaphore()
    left = llm.remaining(state)
    if left is None:
        slots.acquire()
    elif not slots.acquire(timeout=max(0.0, left - llm._env_s("LLM_DEADLINE_MARGIN_S", 5) - llm._env_s("LLM_DEADLINE_MIN_CALL_S", 8))):
        raise StepDeadline("步驟時限快到，還在等其他呼叫結束，沒有送出")
    try:
        yield
    finally:
        slots.release()


# ------------------------------------------------------------------ one request
@dataclass
class ToolCall:
    id: str
    name: str
    input: dict


@dataclass
class Reply:
    content: list[dict]                 # exactly as returned, thinking included: send it back unchanged
    stop_reason: str                    # end_turn | tool_use
    model: str
    cost_usd: float
    usage: dict
    retries: int
    calls: list[ToolCall] = field(default_factory=list)
    dropped: list[dict] = field(default_factory=list)       # ask_until_usable(): the replies thrown away before this one, see _dropped()

    @property
    def text(self) -> str:
        return "".join(b.get("text", "") for b in self.content if b.get("type") == "text")


def _raw(content: Any) -> str:
    """What may be stored: text and tool calls. Thinking blocks are left out (their signatures are only useful to the API)."""
    blocks = [b for b in content or [] if isinstance(b, dict) and b.get("type") not in ("thinking", "redacted_thinking")]
    return llm.redact(json.dumps(blocks, ensure_ascii=False)) if blocks else ""


def _dropped(reason: str, stop_reason: str, content: Any) -> dict:
    """What is kept of a reply nobody will see: it was billed, and without this nobody can tell later what was wrong with it."""
    blocks = content if isinstance(content, list) else []
    return {"reason": reason[:300], "stop_reason": stop_reason, "tool_call": any(isinstance(b, dict) and b.get("type") == "tool_use" for b in blocks),
            "excerpt": _raw(blocks)[:EXCERPT]}               # masked first, shortened afterwards


def can_force(model: str) -> bool:
    """tool_choice "any": Haiku 5.5 takes it; Opus and Sonnet 5.5/5.6 answer 400."""
    return "haiku" in model.lower()


def _check_stop(msg: dict) -> None:
    stop, content = msg.get("stop_reason") or "", msg.get("content")
    if stop in ("end_turn", "tool_use") and isinstance(content, list):
        return
    if stop == "refusal":
        err: LLMError = ModelRefused("Claude 拒絕回答這個請求")
        err.category = (msg.get("stop_details") or {}).get("category")
    elif stop == "model_context_window_exceeded":
        err = ContextExceeded("回覆把模型的長度上限用完了")
    else:
        what = {"max_tokens": "輸出達到 max_tokens，被截斷", "schema_enforcement_failed": "輸出不符合指定格式"}.get(stop, f"無法使用的回覆（{stop or '沒有停止原因'}）")
        err = (OutputCut if stop == "max_tokens" else OutputInvalid)(what)
        err.stop_reason, err.content = stop, content
    raise err


def converse(
    messages: list[dict],
    *,
    system: str,
    tools: Optional[list[dict]] = None,
    json_schema: Optional[dict] = None,
    tier: str = "default",
    model: Optional[str] = None,
    effort: str = "medium",
    max_tokens: int = 8000,
    timeout: float = 120,
    max_retries: int = 2,
    agent: str = "unknown",
    state: Optional[dict] = None,
    tag: str = "",
    cache: bool = True,
    check_budget: bool = True,
    resend_timeout: bool = True,
    force_tool: bool = False,
    mock_reply: Union[dict, Callable[[list[dict]], dict], None] = None,
) -> Reply:
    """One request, one usage record (retries included). Returns only end_turn / tool_use replies; everything else is raised.

    messages / tools: Anthropic format. Within one conversation only ever append to messages and keep system and tools the same:
        an edit makes earlier thinking blocks invalid (Sonnet 5.6 answers 400) and misses the cache.
    json_schema: structured output instead of tools (output_config.format).
    resend_timeout: False for long requests: one that ran out its time is not sent again as it was (it would take as long and be billed again).
    model: pin the model of a conversation (default: the tier's model). Must be an Anthropic model.
    cache: False for a request nothing follows (judge): writing the cache costs extra and would never be read.
    check_budget: False: the budget does not stop this call. No step uses it.
    force_tool: the reply has to be a tool call (tool_choice "any"); it is then written without thinking. Ignored for models that reject it (can_force).
        Not part of what earlier thinking is bound to, so it may differ between requests of one conversation; the cached messages are written again.
    At most one tool call per reply is asked for (disable_parallel_tool_use); tool_choice is otherwise auto, so that Claude can think first.
    mock_reply (LLM_MOCK=1): {"content": [...], "stop_reason": ...} or a function of the messages."""
    model = model or llm.model_for(tier)
    if not model.startswith("anthropic/"):
        raise LLMError(f"converse() only supports Claude models, got {model}")
    llm._need_price(llm._allowed(model))
    output_config: dict[str, Any] = {"effort": effort}
    if json_schema is not None:
        output_config["format"] = {"type": "json_schema", "schema": json_schema}
    request: dict[str, Any] = {"model": model, "max_tokens": max_tokens, "system": system, "messages": list(messages),
                               "output_config": output_config}
    if cache:
        request["cache_control"] = {"type": "ephemeral"}
    if tools:
        request["tools"] = tools
        request["tool_choice"] = {"type": "any" if force_tool and can_force(model) else "auto", "disable_parallel_tool_use": True}

    project_id = (state or {}).get("project_id", "") or ""
    mock, t0 = llm.is_mock(), time.perf_counter()
    rec: dict[str, Any] = {
        "project_id": project_id, "agent": agent, "model": llm.MOCK_MODEL if mock else model, "tier": tier, "prompt_tokens": 0, "completion_tokens": 0,
        "cost_usd": 0.0, "latency_ms": 0, "ok": True, "error": "", "error_kind": "", "retries": 0, "rate_limited_ms": 0,
        "cost_basis": "mock" if mock else llm._cost_mode(), "tag": tag, "mock": mock,
        "created_at": datetime.now(timezone.utc).isoformat(), "fallback_from": "", "fallback_tried": [],
        "cache_read_tokens": 0, "cache_write_tokens": 0, "stop_reason": "", "reason": "",
        "cost_unknown": 0}              # attempts Anthropic may have billed without us seeing it: cost_usd holds the worst case for each
    received = booked = sent = False
    hold = llm.Hold(state, gate=check_budget, rec=rec)

    def book() -> None:
        nonlocal booked
        if not booked:
            booked = True
            rec["latency_ms"] = int((time.perf_counter() - t0) * 1000)
            # stopped by the budget before anything was sent: not a call, so no usage record
            hold.done(lambda: llm._record(rec, state, hold.key) if sent or rec["error_kind"] not in ("budget", "budget_unknown") else None)

    def count(msg: dict) -> None:
        """The reply is paid for whatever its stop_reason: count it before judging it."""
        usage = msg.get("usage") or {}
        rec["cache_read_tokens"] = int(usage.get("cache_read_input_tokens") or 0)
        rec["cache_write_tokens"] = int(usage.get("cache_creation_input_tokens") or 0)
        rec["prompt_tokens"] = int(usage.get("input_tokens") or 0) + rec["cache_read_tokens"] + rec["cache_write_tokens"]
        rec["completion_tokens"] = int(usage.get("output_tokens") or 0)
        if llm._says_usage(usage):
            cost = llm._cost(msg, model)
        else:                               # not free: only unknown
            rec["cost_unknown"] += 1
            cost = llm._worst_cost(model, [system, tools, json_schema, request["messages"]], max_tokens)
        rec["cost_usd"] += cost             # on top of the worst case of earlier attempts that were lost
        rec["stop_reason"] = msg.get("stop_reason") or ""
        try:
            _check_stop(msg)
        except LLMError as e:
            # Kept for debugging only when unusable: llm_raw holds 20 replies per project and a round has hundreds.
            rec.update(ok=False, error=str(e), error_kind=e.error_kind, reason=reason_of(e), raw_output=_raw(msg.get("content")))
            raise
        finally:
            book()

    try:
        while True:
            llm._call_timeout(timeout, state, "呼叫模型" if not rec["retries"] else "重試")
            before = rec["cost_usd"]
            try:
                hold.before(llm._may_cost(model, [system, tools, json_schema, request["messages"]], max_tokens))
                if mock:
                    given = mock_reply(request["messages"]) if callable(mock_reply) else mock_reply
                    if given is None:
                        raise LLMError(f"LLM_MOCK=1 but this call ({agent}/{tier}) has no mock_reply")
                    msg = {"stop_reason": "tool_use", "usage": {}, **given}
                    received = sent = True
                    count(msg)
                else:
                    rec["rate_limited_ms"] += int(llm._acquire(model, project_id, agent) * 1000)
                    llm._call_timeout(timeout, state, "呼叫模型（等待限速後時間不夠）")
                    with _slot(state):
                        left = llm._call_timeout(timeout, state, "呼叫模型（等待其他呼叫後時間不夠）")
                        sent = True
                        msg = _send(timeout=left, **request)
                        received = True
                        count(msg)                          # booked before the slot is given up, so the next one sees it
                break
            except Exception as e:
                if not received and _cost_unknown(e):
                    rec["cost_unknown"] += 1
                    rec["cost_usd"] += llm._worst_cost(model, [system, tools, json_schema, request["messages"]], max_tokens)
                hold.after(rec["cost_usd"] - before)
                received = received or isinstance(e, OutputInvalid)
                failure, again = _failure(e, model)
                again = again and rec["cost_unknown"] <= llm.MAX_LOST_RETRIES and (resend_timeout or not isinstance(failure, CallTimeout))
                told = _retry_after(e)
                wait = (told if told is not None else 2.0 * 2 ** rec["retries"]) + random.uniform(0, 0.5)
                if not again or rec["retries"] >= max_retries or (told or 0) > MAX_RETRY_WAIT_S or not llm._can_wait(wait, state):
                    raise failure from (None if failure is e or llm.hides(e) else e)
                rec["retries"] += 1
                llm._notify(project_id, agent, f"模型暫時沒有回應，等待 {wait:.0f} 秒後重試（第 {rec['retries']} 次）")
                if isinstance(failure, RateLimited):
                    rec["rate_limited_ms"] += int(wait * 1000)
                time.sleep(wait)
        content = msg["content"]
        calls = [ToolCall(b["id"], b["name"], b.get("input")) for b in content if b.get("type") == "tool_use"]
        return Reply(content, msg["stop_reason"], rec["model"], rec["cost_usd"], dict(msg.get("usage") or {}), rec["retries"], calls)
    except LLMError as e:
        rec.update(ok=False, error=llm.scrub_images(str(e))[:500], error_kind=e.error_kind, reason=reason_of(e))
        e.call_retries, e.call_cost_usd, e.received = rec["retries"], rec["cost_usd"], received
        raise
    finally:
        book()


# ------------------------------------------------------------------ conversation
@dataclass
class ToolOutput:
    """What a tool gives back. content: text, or Anthropic content blocks (text / image)."""
    content: Union[str, list[dict]]
    is_error: bool = False


def append_results(messages: list[dict], reply: Reply, output: Union[ToolOutput, str, list[dict]]) -> None:
    """Add the reply (unchanged) and the result of its first tool call, both or neither. Further calls are answered "not run":
    the API needs one result per call."""
    if not reply.calls:
        raise ValueError("this reply has no tool call to answer")
    out = output if isinstance(output, ToolOutput) else ToolOutput(output)
    results = [{"type": "tool_result", "tool_use_id": c.id, "content": NOT_RUN if i else out.content,
                **({"is_error": True} if i or out.is_error else {})} for i, c in enumerate(reply.calls)]
    messages += [{"role": "assistant", "content": reply.content}, {"role": "user", "content": results}]


def ask_until_usable(
    messages: list[dict],
    *,
    tools: list[dict],
    accept: Optional[Callable[[ToolCall], bool]] = None,
    require_tool: bool = True,
    max_invalid: int = 3,
    max_turns: Optional[int] = None,
    **kw: Any,
) -> tuple[Optional[Reply], int, int, float]:
    """One step: ask until the reply can be used. Returns (reply, replies received, request retries, cost).
    This is what the tester's "decide" needs: the replies received are its `modelTurns`.

    A reply cut off or off-schema, naming an unknown tool, refused by `accept`, or (with require_tool) without a tool call is dropped
    and the same conversation is sent again; `max_invalid` in a row raise OutputInvalid (same as 1→100). reply is None if max_turns ran out.
    What changes the second time: after a cut-off reply twice the room (cut off again raises OutputCut); after one without a tool call, a call is
    required for the rest of this step (force_tool), because the same request got the same answer three times in a row. Nothing is added to the
    conversation, so nothing has to be stored for later turns.
    The replies thrown away are in `reply.dropped`; an LLMError raised here has them in `.dropped`, and replies and retries in `.turns` / `.retries`."""
    names = {t["name"] for t in tools}
    turns, retries, invalid, cost, cut = 0, 0, 0, 0.0, False
    dropped: list[dict] = []
    try:
        while max_turns is None or turns < max_turns:
            try:
                reply = converse(messages, tools=tools, **kw)
            except LLMError as e:               # converse() says what the failed request used
                turns, retries = turns + getattr(e, "received", False), retries + getattr(e, "call_retries", 0)
                cost += getattr(e, "call_cost_usd", 0.0)
                if not isinstance(e, OutputInvalid):
                    raise
                if isinstance(e, OutputCut):    # the same limit would cut it off again: twice the room, once
                    if cut:
                        raise
                    cut, kw["max_tokens"] = True, min(kw.get("max_tokens", 8000) * 2, llm.MAX_OUT)
                    kw["timeout"] = max(kw.get("timeout", 120), llm.out_timeout(kw["max_tokens"]))
                problem = e
                dropped.append(_dropped(str(e), e.stop_reason, e.content))
            else:
                turns, retries, cost = turns + 1, retries + reply.retries, cost + reply.cost_usd
                reply.dropped = dropped
                call = reply.calls[0] if reply.calls else None
                if call is None and not require_tool:
                    return reply, turns, retries, cost
                if call is not None and call.name in names and isinstance(call.input, dict) and (accept is None or accept(call)):
                    return reply, turns, retries, cost
                problem = OutputInvalid("回覆沒有工具呼叫" if call is None else f"工具呼叫不能用（{call.name}）")
                dropped.append(_dropped(str(problem), reply.stop_reason, reply.content))
                if call is None:
                    kw["force_tool"] = True
            invalid += 1
            if invalid >= max_invalid:
                raise problem
        return None, turns, retries, cost
    except LLMError as e:
        e.turns, e.retries, e.cost_usd, e.dropped = turns, retries, cost, dropped
        raise


@dataclass
class LoopResult:
    messages: list[dict]
    stop: str = ""                      # final_tool | end_turn | turn_limit
    turns: int = 0                      # replies received, unusable ones included
    cost_usd: float = 0.0               # every reply received, unusable ones included
    retries: int = 0
    call: Optional[ToolCall] = None     # the final tool's call
    text: str = ""


def run_tool_loop(
    messages: list[dict],
    *,
    system: str,
    tools: list[dict],
    execute: Callable[[ToolCall], Union[ToolOutput, str, list[dict]]],
    final_tools: Iterable[str] = (),
    require_tool: bool = False,
    max_turns: int = 30,
    **kw: Any,
) -> LoopResult:
    """Ask, run the tool, send its result, until a final tool is called, Claude answers without a tool, or max_turns is reached.

    execute: an exception from it ends the loop; return ToolOutput(..., is_error=True) to let Claude see a failure.
    The caller's list is not changed. An LLMError raised here has the state so far in `.progress` (a LoopResult).
    kw goes to ask_until_usable() (accept, max_invalid) and converse()."""
    kw["model"] = kw.get("model") or llm.model_for(kw.get("tier", "default"))      # one model for the whole conversation
    final = set(final_tools)
    out = LoopResult(list(messages))
    try:
        while out.turns < max_turns:
            reply, turns, retries, cost = ask_until_usable(out.messages, system=system, tools=tools, require_tool=require_tool,
                                                           max_turns=max_turns - out.turns, **kw)
            out.turns, out.retries, out.cost_usd = out.turns + turns, out.retries + retries, out.cost_usd + cost
            if reply is None:
                break
            if not reply.calls:
                out.stop, out.text = "end_turn", reply.text
                return out
            call = reply.calls[0]
            if call.name in final:
                out.stop, out.call, out.text = "final_tool", call, reply.text
                return out
            append_results(out.messages, reply, execute(call))
        out.stop = "turn_limit"
        return out
    except LLMError as e:
        out.turns, out.retries, out.cost_usd = (out.turns + getattr(e, "turns", 0), out.retries + getattr(e, "retries", 0),
                                                out.cost_usd + getattr(e, "cost_usd", 0.0))
        e.progress = out
        raise
