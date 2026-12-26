"""LiteLLM wrapper: provider-agnostic model tiers, rate limiting / retries, usage logging (tokens / latency / cost), budget cap, JSON output.

Every agent calls the LLM only through `complete()` / `complete_json()` in this module.

Environment variables (see .env.example):
  Provider keys            ANTHROPIC_API_KEY or GEMINI_API_KEY (LiteLLM reads them); LLM_PROVIDER=anthropic|gemini forces one
  LLM_MODEL_CHEAP          simple tasks
  LLM_MODEL_DEFAULT        normal tasks
  LLM_MODEL_VISION         image reading (acceptance); defaults to LLM_MODEL_DEFAULT
  LLM_MODEL_STRONG         strong model, used only to escalate when lite fails a step's check (can_use("strong") checks quota first)
                           Defaults by provider: see PROVIDER_DEFAULTS (Gemini names are only filled in after a real call confirms them)
  LLM_REASONING_EFFORT     thinking effort for every tier (low|medium|high); LLM_REASONING_<TIER> (e.g. LLM_REASONING_DEFAULT) per tier
  Rate limits / daily quota: see quota.py (cross-process SQLite ledger; LLM_RPM_<MODEL> / LLM_RPD_<MODEL> / LLM_RPD_RESERVE_<MODEL>,
                           LLM_USE_RESERVE, LLM_QUOTA_DB, LLM_QUOTA_RESET_TZ). quota_status() returns today's usage.
  LLM_MAX_CONCURRENCY      global concurrent calls; default 4
  LLM_MAX_RETRIES          max retries on 429 / transient errors; default 5 (exponential backoff, honours Retry-After / retryDelay)
  Overload / quota fallback (503 / UNAVAILABLE, or the day's quota used up; see FALLBACK_DEFAULTS; PM 12/22: the backups have
                           their own daily quota, so a model out of quota moves on to them instead of ending the step):
  LLM_FALLBACK_<TIER>      comma list of backup models for that tier (e.g. LLM_FALLBACK_DEFAULT); "none" = no fallback (old long retries)
  LLM_FALLBACK_STRONG=0    do not add the strong model (Flash, 20/day) as the last backup; it is only used when can_use("strong") passes
  LLM_UNAVAILABLE_RETRIES  short retries on the same model before switching; default 2 (waits capped by LLM_UNAVAILABLE_MAX_WAIT, default 15 s)
  LLM_UNAVAILABLE_COOLDOWN seconds an overloaded model is tried after the others in this process; default 60 (0 = off)
                           complete(once=True) skips all of this; with overload_retry_s a quick 503 gets exactly one more try on
                           the first backup, inside the same timeout (poc_fill: 3 s window, 7 s in all)
  LLM_COST_MODE            equivalent (default: cost at the LiteLLM price list, keeps the budget meaningful even on the free tier) | zero
  LLM_BUDGET_USD           cost cap for standalone CLI runs only; 0 or unset means no cap.
                           Inside the backend the budget provider registered by set_budget_provider is the only standard
  LLM_USAGE_LOG            JSONL usage log path; default backend/agents/common/logs/llm_usage.jsonl
  LLM_MOCK=1               offline mode: no real model call, uses the mock text each call site provides
  LLM_MOCK_COST_USD        (tests) cost recorded per call in mock mode; default 0
  LLM_DEADLINE_MARGIN_S    seconds of the step's time limit kept for the agent's own work after a call; default 5
  LLM_DEADLINE_MIN_CALL_S  a call / retry is not started with less time than this left (after the margin); default 8
  LLM_DEADLINE_MIN_STRONG_S an escalation to the strong model is not started with less time than this left; default 30
                           (step time limit: set_deadline_provider (backend: runner.remaining) or state["_step_deadline"];
                           every call's timeout = min(timeout, time left - margin), recomputed for each retry / backup / escalation)

Error types (all subclass LLMError; error_kind lets the orchestrator classify them):
  BudgetExceeded  error_kind="budget"      project budget used up
  QuotaExceeded   error_kind="quota"       provider daily quota used up (e.g. Gemini free tier per-day); not retried
  CreditExhausted error_kind="billing"     (a QuotaExceeded) Claude account credit used up (400 "credit balance is too low");
                                            no backup, no retry, plain message CREDIT_MSG
  RateLimited     error_kind="rate_limit"  still rate limited after all retries
  ModelUnavailable error_kind="unavailable" provider overloaded (Gemini 503 / UNAVAILABLE, Claude 529 overloaded_error): the
                                            tier's model and every backup failed
                                            (each tried briefly; the message lists what happened to each model)
  StepDeadline    error_kind="timeout"     the step's time limit is (almost) up: no further call / retry / escalation was started; or a
                                            request ran out its own time (NoReply): not sent again and not given to a backup, the user tries again
  ModelRefused    error_kind="refused"     complete_json: the model declined to answer; not asked again, no escalation
  AuthFailed      error_kind="auth"        the key is missing, wrong, or may not use the model (401 / 403 / 404)
  ConnectionFailed error_kind="connection" the service could not be reached, or 5xx, on every attempt
  LLMError        error_kind="llm"         anything else (mostly: a reply that cannot be used)
"""
from __future__ import annotations

import contextvars
import json
import logging
import math
import os
import random
import re
import threading
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterator, Optional, TypeVar

from pydantic import BaseModel, ValidationError

from . import quota

try:  # load .env when present; missing dotenv is harmless
    from dotenv import find_dotenv, load_dotenv

    load_dotenv(find_dotenv(usecwd=True))
except ImportError:  # pragma: no cover
    pass

# Importing LiteLLM fetches its price list and its beta-header list from GitHub unless told not to: about 10 s of retries without a
# network, and a file outside this project would decide what the budget counts. Both settings are LiteLLM's own; set, not defaulted.
os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"
os.environ["LITELLM_LOCAL_ANTHROPIC_BETA_HEADERS"] = "True"
import litellm  # noqa: E402

_ORIGINAL_COMPLETION = litellm.completion   # tests that replace it with a fake are allowed; the original function is blocked under pytest
litellm.suppress_debug_info = True
litellm.drop_params = True  # new models reject some sampling params; drop them instead of failing
# LiteLLM counts a model it does not know as free, so the per-project budget (IDEA2POC_BUDGET_USD) would stop working: _need_price()
# refuses such a model. The two models this project uses are priced here, whatever LiteLLM's list says.
# USD per million tokens: input, 5-minute cache write, 1-hour cache write, cache read, output.
# Source: https://platform.claude.com/docs/en/about-claude/pricing (read 2026-12-25). Haiku 5.5 costs more when the prompt is over 100,000 tokens.
PRICES = {"claude-haiku-5-5": ((0.10, 0.125, 0.20, 0.01, 0.50), (0.50, 0.625, 1.00, 0.05, 2.50)),
          "claude-sonnet-5-6": ((2.00, 2.50, 4.00, 0.10, 10.00), None)}
_PRICE_KEYS = ("input_cost_per_token", "cache_creation_input_token_cost", "cache_creation_input_token_cost_above_1hr", "cache_read_input_token_cost", "output_cost_per_token")


def _register_prices() -> None:
    for name, (usual, long) in PRICES.items():
        # what else LiteLLM knows about a model (limits, abilities); Sonnet 5.6 is not in its list yet and takes 5.5's
        known = litellm.model_cost.get(name) or litellm.model_cost.get("claude-sonnet-5-5") or {}
        entry = {k: v for k, v in known.items() if "cost" not in k} | {"litellm_provider": "anthropic", "mode": "chat"}
        entry |= {k: v / 1e6 for k, v in zip(_PRICE_KEYS, usual)}
        if long:
            entry |= {f"{k}_above_100k_tokens": v / 1e6 for k, v in zip(_PRICE_KEYS, long)}
        litellm.register_model({name: entry})


_register_prices()

T = TypeVar("T", bound=BaseModel)
log = logging.getLogger(__name__)

_HERE = Path(__file__).resolve().parent

# Default model per provider and tier. None = not confirmed yet (set it via LLM_MODEL_* env vars).
PROVIDER_DEFAULTS: dict[str, dict[str, Optional[str]]] = {
    "anthropic": {"cheap": "anthropic/claude-haiku-5-5", "default": "anthropic/claude-haiku-5-5"},   # user 12/22: Haiku 5.5 for everyday steps
    "gemini": {"cheap": None, "default": None},
}
_KEY_ENV = {"anthropic": "ANTHROPIC_API_KEY", "gemini": "GEMINI_API_KEY"}

# Backups when a model stays overloaded (503 / UNAVAILABLE), keyed by the primary model's provider prefix and tier.
# Each one is a different model from gemini-3.5-flash-lite and was checked with one real #2 design call on 2026-12-20:
#   gemini-3.1-flash-lite 3.6 s, gemini-3.1-flash-lite-preview 4.4 s (both valid DesignSpec JSON, only content issues the rewrite fixes),
#   gemma-4-26b-a4b-it 31.7 s (valid JSON but wrapped in a one-item list; complete() unwraps it).
#   Not usable: gemini-2.5-flash-lite (404 "no longer available to new users"), gemini-2.5-flash / gemini-flash-lite-latest
#   (route to or may alias gemini-3.5-flash-lite), gemini-3.7-flash (routes to gemini-3.8-flash), gemma-4-31b-it (503 when checked).
# Gemma is left out of vision (image input not checked). The strong model (Flash, 20/day) is added after these as the very last
# backup, only when can_use("strong") passes at that moment (its reserve is never touched). LLM_FALLBACK_<TIER> overrides.
FALLBACK_DEFAULTS: dict[str, dict[str, list[str]]] = {
    "gemini": {
        "cheap": ["gemini/gemini-3.1-flash-lite", "gemini/gemini-3.1-flash-lite-preview", "gemini/gemma-4-26b-a4b-it"],
        "default": ["gemini/gemini-3.1-flash-lite", "gemini/gemini-3.1-flash-lite-preview", "gemini/gemma-4-26b-a4b-it"],
        "vision": ["gemini/gemini-3.1-flash-lite", "gemini/gemini-3.1-flash-lite-preview"],
        "strong": [],
    },
    # Claude (user 12/22: Haiku 5.5 everyday, Sonnet 5.6 for analysis / design): one account, no daily quota, so the only backup
    # is the other model. Haiku overloaded (529) → Sonnet 5.6 (same images, pricier, rarely needed). Sonnet itself has no backup:
    # analysis_tier / design_tier fall back to Haiku themselves after the short retries.
    "anthropic": {
        "cheap": ["anthropic/claude-sonnet-5-6"],
        "default": ["anthropic/claude-sonnet-5-6"],
        "vision": ["anthropic/claude-sonnet-5-6"],
        "strong": [],
    },
}


class LLMError(RuntimeError):
    error_kind = "llm"


class BudgetExceeded(LLMError):
    error_kind = "budget"


class QuotaExceeded(LLMError):
    error_kind = "quota"


class RateLimited(LLMError):
    error_kind = "rate_limit"


class CreditExhausted(QuotaExceeded):
    """Claude: the account's prepaid credit is used up (Anthropic answers 400 invalid_request_error "Your credit balance is too
    low"). Anthropic has no daily quota; every model on the account fails the same way, so no backup is tried and a retry only
    helps after someone adds credit. A QuotaExceeded, so callers that stop on a used-up quota stop on it too."""
    error_kind = "billing"


class OutputCut(LLMError):
    """The reply reached its limit twice, the second time with twice the room. Not asked a third time, and no part of it is used."""
    error_kind = "truncated"


class SpendLimit(QuotaExceeded):
    """The spending limit set in the Anthropic Console is reached. Not a daily quota: tomorrow it may still be."""
    error_kind = "spend_limit"


CREDIT_MSG = "Claude 帳戶的預付額度（credit）用完了，所有模型都不能用；重試也沒用，要先到 Anthropic Console 的 Plans & Billing 加值"


class ModelUnavailable(LLMError):
    """Provider temporarily overloaded (503 / UNAVAILABLE / "high demand") and still failing after all retries."""
    error_kind = "unavailable"


class StepDeadline(LLMError):
    """The step's time limit is (almost) up: the next call, retry or escalation was not started (PM 2026-12-21: a slow escalation
    must never take the whole step down; the caller keeps what it already has)."""
    error_kind = "timeout"


class NoReply(StepDeadline):
    """A request was sent and its whole time limit passed without an answer. Not sent again and not given to a backup: the user decides to try again."""


class AuthFailed(LLMError):
    """The key is missing, wrong, or may not use this model (401 / 403 / 404). Trying again does not help."""
    error_kind = "auth"
    reason = "model_auth_failed"


class ConnectionFailed(LLMError):
    """The AI service could not be reached, the line was cut, or it answered with an internal error, on every attempt."""
    error_kind = "connection"


def _as_llm_error(e: BaseException) -> type[LLMError]:
    """Which of the three "anything else" errors this is: the person is told something different for each."""
    if getattr(e, "status_code", None) in (401, 403, 404) or isinstance(e, tuple(t for t in (getattr(litellm, n, None) for n in (
            "AuthenticationError", "PermissionDeniedError", "NotFoundError")) if isinstance(t, type))):
        return AuthFailed
    return ConnectionFailed if isinstance(e, Exception) and _classify(e) in ("transient", "unavailable") else LLMError


class ModelRefused(LLMError):
    """The model declined to answer (Claude stop_reason "refusal", HTTP 200). The same request on a stronger model is not a repair,
    so nothing is sent again. `category` is known only on the llm_tools.py route and may be None there too."""
    error_kind = "refused"
    reason = "model_refused"
    category: Optional[str] = None


class BudgetUnknown(LLMError):
    """The spending limit could not be read. Nothing is sent: an unknown limit is not "no limit"."""
    error_kind = "budget_unknown"


class BadModelSetting(LLMError):
    """A model this project does not use is set in the environment. Never hidden as "no quota" or "not configured"."""
    error_kind = "model_setting"


class PriceUnknown(LLMError):
    """The model has no known price, so its cost cannot be counted. Nothing is sent."""
    error_kind = "price_unknown"


REFUSED_MSG = "模型拒絕回答這個請求（拒答），已停止，沒有重送。可以按重試；如果仍被拒絕，請改寫輸入內容"


def raise_if_refused(meta: dict) -> None:
    """meta: what complete(meta=...) filled in. LiteLLM reports Claude's "refusal" as "content_filter"."""
    if meta.get("finish_reason") in ("content_filter", "refusal"):
        raise ModelRefused(REFUSED_MSG)


# ------------------------------------------------------------------ provider / model
def provider() -> str:
    p = (os.getenv("LLM_PROVIDER") or "").strip().lower()
    if p in PROVIDER_DEFAULTS:
        return p
    if os.getenv("ANTHROPIC_API_KEY"):
        return "anthropic"
    if os.getenv("GEMINI_API_KEY"):
        return "gemini"
    return "anthropic"


def has_api_key() -> bool:
    """Whether any provider key is set (used by the eval scripts)."""
    return any(os.getenv(k) for k in _KEY_ENV.values())


def is_configured() -> bool:
    """Can a model be called? True in LLM_MOCK, or when the current provider's key and the cheap/default model names are both set.
    (For Dev B's dev/llm.py and the precheck; never makes a real call.)"""
    if is_mock():
        return True
    if not os.getenv(_KEY_ENV[provider()]):
        return False
    try:
        model_for("cheap")
        model_for("default")
        return True
    except BadModelSetting:
        raise
    except LLMError:
        return False


def _allowed(model: str) -> str:
    """The user's rule (2026-12-25): Haiku 5.5 first, Sonnet 5.6 when needed, nothing above it. A setting that breaks it is an error."""
    if re.search(r"opus|fable|mythos", model, re.I):
        raise BadModelSetting(f"設定錯誤：本專案不使用 {model}（只用 Haiku，必要時升到 Sonnet）。請改 LLM_MODEL_* 或 LLM_FALLBACK_*")
    return model


def check_models() -> None:
    """Called when the backend starts: every LLM_MODEL_* / LLM_FALLBACK_* that is set, whether or not anything uses it yet."""
    for name, value in sorted(os.environ.items()):
        if name.startswith(("LLM_MODEL_", "LLM_FALLBACK_")):
            try:
                _allowed(value)
            except BadModelSetting as e:
                raise BadModelSetting(f"{name}：{e}") from None


def model_for(tier: str) -> str:
    """Tier -> model name. LLM_MODEL_* env vars win; otherwise the current provider's defaults.
    cheap / default / vision: everyday (lite-first on the free tier); strong: escalation only when lite fails a step's check (defaults to default)."""
    if tier == "vision":
        return _allowed(os.getenv("LLM_MODEL_VISION") or model_for("default"))
    if tier == "strong":
        return _allowed(os.getenv("LLM_MODEL_STRONG") or model_for("default"))
    env = os.getenv("LLM_MODEL_CHEAP" if tier == "cheap" else "LLM_MODEL_DEFAULT")
    if env:
        return _allowed(env)
    name = PROVIDER_DEFAULTS[provider()]["cheap" if tier == "cheap" else "default"]
    if name:
        return name
    if is_mock():  # offline: any model name LiteLLM recognizes will do (mock_response never really calls it)
        return PROVIDER_DEFAULTS["anthropic"]["cheap" if tier == "cheap" else "default"] or "anthropic/mock"
    raise LLMError(f"{provider()} has no confirmed default model yet: set LLM_MODEL_CHEAP / LLM_MODEL_DEFAULT in .env")


def fallback_chain(tier: str, primary: Optional[str] = None) -> list[str]:
    """Backup models tried in order when `primary` (default: the tier's model) stays overloaded. Never contains `primary`.
    LLM_FALLBACK_<TIER> wins ("none" = no backups); otherwise FALLBACK_DEFAULTS for the primary's provider prefix.
    The strong model is not listed here: complete() adds it last, and only after can_use("strong")."""
    primary = primary or model_for(tier)
    env = (os.getenv(f"LLM_FALLBACK_{tier.upper()}") or "").strip()
    if env:
        names = [] if env.lower() in ("none", "0", "off") else [x.strip() for x in env.split(",") if x.strip()]
    else:
        names = FALLBACK_DEFAULTS.get(primary.split("/", 1)[0], {}).get(tier, [])
    return [_allowed(n) for i, n in enumerate(names) if n != primary and n not in names[:i]]


def _strong_backup(tier: str, chain: list[str]) -> Optional[str]:
    """The strong model as the very last backup (Flash, 20/day), when there are backups at all and it is a different model."""
    if tier == "strong" or len(chain) < 2 or (os.getenv("LLM_FALLBACK_STRONG") or "1").strip() == "0":
        return None
    try:
        s = model_for("strong")
    except BadModelSetting:
        raise
    except LLMError:
        return None
    return None if s in chain or s.split("/", 1)[0] != chain[0].split("/", 1)[0] else s


_overloaded: dict[str, float] = {}       # model -> time until which it is tried after the others (this process only)
_overloaded_lock = threading.Lock()


def _mark_overloaded(model: str) -> None:
    secs = float(os.getenv("LLM_UNAVAILABLE_COOLDOWN") or 60)
    if secs > 0:
        with _overloaded_lock:
            _overloaded[model] = time.time() + secs


_spent: dict[str, str] = {}             # model -> quota day on which the provider said its daily quota is used up (this process only)
_spent_lock = threading.Lock()


def _mark_spent(model: str) -> None:
    with _spent_lock:
        _spent[model] = quota.day_key()


def _reset_local() -> str:
    """The next quota reset in Taiwan time for messages ("16:00"; 15:00 during US daylight saving time)."""
    try:
        from zoneinfo import ZoneInfo
        return quota.reset_at().astimezone(ZoneInfo("Asia/Taipei")).strftime("%H:%M")
    except Exception:  # noqa: BLE001
        return "明天"


def spent_today(model: str) -> bool:
    """True when the provider already answered "daily quota used up" for this model today (the local ledger may not know:
    other keys' / tools' use is not in it). Cleared by the quota day rolling over."""
    with _spent_lock:
        return _spent.get(model) == quota.day_key()


def _order(chain: list[str]) -> list[str]:
    """Models that recently stayed overloaded go after the others (they are still tried, last)."""
    now = time.time()
    with _overloaded_lock:
        hot = {m for m, t in _overloaded.items() if t > now}
    return [m for m in chain if m not in hot] + [m for m in chain if m in hot]


def _short(model: str) -> str:
    return model.split("/", 1)[-1]


MOCK_MODEL = "mock"          # recorded as the model when LLM_MOCK answered, so it never looks as if a real one did


def is_mock() -> bool:
    return os.getenv("LLM_MOCK", "").strip().lower() in {"1", "true", "yes"}


# ------------------------------------------------------------------ progress (rate-limit waits etc. are shown to the user)
_progress_sink: Optional[Callable[[str, str, str], None]] = None
_progress_handlers: dict[str, Callable[[str], None]] = {}


def set_progress_sink(fn: Optional[Callable[[str, str, str], None]]) -> None:
    """Registered by the backend: fn(project_id, agent, message) → SSE agent_progress. Used when no per-project handler exists."""
    global _progress_sink
    _progress_sink = fn


@contextmanager
def progress_handler(project_id: str, fn: Optional[Callable[[str], None]]) -> Iterator[None]:
    """While an agent runs, route LLM notices for this project (e.g. "model rate limited, waiting 20s") to its on_progress."""
    if fn is None:
        yield
        return
    _progress_handlers[project_id] = fn
    try:
        yield
    finally:
        _progress_handlers.pop(project_id, None)


def notify(project_id: str, agent: str, msg: str) -> None:
    """Push a progress message for an agent that has no on_progress (e.g. #0): per-project handler first, else the backend's global sink."""
    _notify(project_id, agent, msg)


def _notify(project_id: str, agent: str, msg: str) -> None:
    fn = _progress_handlers.get(project_id)
    try:
        if fn:
            fn(msg)
        elif _progress_sink:
            _progress_sink(project_id, agent, msg)
    except Exception:
        pass


# ------------------------------------------------------------------ rate limiting: RPM / RPD go through the cross-process ledger quota.py; concurrency is capped per process
_sem_lock = threading.Lock()
_sem: Optional[threading.BoundedSemaphore] = None
_sem_size = 0


def _semaphore() -> threading.BoundedSemaphore:
    global _sem, _sem_size
    n = max(1, int(os.getenv("LLM_MAX_CONCURRENCY") or 4))
    with _sem_lock:
        if _sem is None or n != _sem_size:
            _sem, _sem_size = threading.BoundedSemaphore(n), n
        return _sem


def _no_wait(wait: float) -> None:
    raise RateLimited(f"這一分鐘的呼叫次數已滿（要等 {wait:.0f} 秒），這次不等")


def _acquire(model: str, project_id: str, agent: str, wait: bool = True) -> float:
    """Every real attempt: wait for RPM, check RPD, record one attempt in the ledger. Mock mode skips it all.
    wait=False: a full minute raises RateLimited instead of sleeping (nothing is recorded)."""
    if is_mock():
        return 0.0
    try:
        return quota.acquire(model, agent=agent, project_id=project_id, on_wait=lambda m: _notify(project_id, agent, m),
                             sleep=time.sleep if wait else _no_wait)
    except quota.QuotaUnavailable as e:
        raise QuotaExceeded(str(e)) from e


def can_use(tier: str) -> bool:
    """Can this tier be called now (today's quota for general work is not used up)? For escalation decisions; always True in mock."""
    if is_mock():
        return True
    try:
        left = quota.remaining(model_for(tier))
    except BadModelSetting:
        raise
    except Exception:
        return False
    return left is None or left > 0


def quota_status() -> dict:
    """Today's usage / remaining / reset time per model (for the architect's demo_check and the front end). Never makes a call.
    {"day", "reset_at", "reset_at_utc", "use_reserve", "db",
     "tiers": {tier: model}, "fallbacks": {tier: [backup models, in order]},
     "models": {model: {used_today, rpd, reserve, remaining, remaining_general, rpm, used_last_minute}}}"""
    tiers = {}
    for t in ("cheap", "default", "vision", "strong"):
        try:
            tiers[t] = model_for(t)
        except LLMError:
            pass
    st = quota.status(list(dict.fromkeys(tiers.values())))
    st["tiers"] = tiers
    st["fallbacks"] = {}
    for t, m in tiers.items():
        chain = fallback_chain(t, m)
        strong = _strong_backup(t, [m] + chain)
        st["fallbacks"][t] = chain + ([strong] if strong else [])
    return st


_RETRY_DELAY = re.compile(r"(?:retryDelay\"?\s*[:=]\s*\"?|retry in |try again in )(\d+(?:\.\d+)?)\s*s", re.I)
_DAILY = re.compile(r"PerDay|per[ _-]day|daily", re.I)
_CREDIT = re.compile(r"credit balance|purchase credits|plans\s*(?:&|and)\s*billing", re.I)

_SPEND = re.compile(r"you have reached your specified|spend_limit_reached", re.I)      # a 400 with only this text, or a 429 with error_code


def _classify(e: Exception) -> str:
    msg = str(e)
    if _SPEND.search(msg):
        return "spend"
    if isinstance(e, getattr(litellm, "RateLimitError", ())) or "429" in msg or "RESOURCE_EXHAUSTED" in msg:
        return "quota" if _DAILY.search(msg) else "rate"   # Claude 429s are per minute (requests / tokens) → "rate"
    if _CREDIT.search(msg):
        return "billing"       # Claude credit used up: a 400, after the 429 check (Gemini's quota 429 also says "billing details")
    if (isinstance(e, getattr(litellm, "ServiceUnavailableError", ())) or "503" in msg or "UNAVAILABLE" in msg
            or 529 in (getattr(e, "status_code", None), getattr(e, "provider_status_code", None))
            or "high demand" in msg.lower() or "overloaded" in msg.lower()):
        return "unavailable"   # overloaded (Gemini 503, Claude 529 overloaded_error): retried like 429
    transient = tuple(t for t in (getattr(litellm, n, None) for n in
                                  ("APIConnectionError", "InternalServerError", "ServiceUnavailableError", "Timeout")) if t)
    if transient and isinstance(e, transient):
        return "transient"
    return "fatal"


def _retry_after(e: Exception) -> Optional[float]:
    resp = getattr(e, "response", None)
    try:
        h = resp.headers.get("retry-after") if resp is not None else None
        if h:
            return float(h)
    except Exception:
        pass
    m = _RETRY_DELAY.search(str(e))
    return float(m.group(1)) if m else None


# ------------------------------------------------------------------ usage records
_sink_lock = threading.Lock()
_sinks: list[Callable[[dict], None]] = []
_project_cost: dict[str, float] = {}


def set_usage_sink(fn: Callable[[dict], None]) -> None:
    """Register a usage callback (e.g. one that writes to the DB llm_usage table).

    Record fields: project_id, agent, model, tier, prompt_tokens, completion_tokens, cost_usd, latency_ms, ok, error,
    error_kind, retries, rate_limited_ms, cost_basis, created_at, fallback_from, fallback_tried. The first ten match backend.app.db.add_usage.
    model is the model really called (a backup after an overload); fallback_from is the tier's own model then ("" otherwise);
    fallback_tried lists what happened to each model given up on (e.g. "gemini-3.5-flash-lite：過載 503（重試 2 次）").
    raw_output (sinks only, not the JSONL log or state["llm_usage"]): the model's reply text, masked by redact() and capped at
    RAW_MAX; present for every call that got a reply, including one whose JSON fails later in complete_json (each retry is its
    own record). Absent when the call got no reply (an API error).
    """
    with _sink_lock:
        if fn not in _sinks:          # the backend registers at every startup; twice would record every cost twice
            _sinks.append(fn)


def project_cost(project_id: str) -> float:
    return _project_cost.get(project_id or "", 0.0)


def _usage_log_path() -> Path:
    return Path(os.getenv("LLM_USAGE_LOG") or (_HERE / "logs" / "llm_usage.jsonl"))


RAW_MAX = 20000
# key-like text that must never be stored with a model reply (architect's llm_raw table masks too; this is the first line)
_KEYLIKE = re.compile(r"AIza[0-9A-Za-z_\-]{20,}|tvly-[0-9A-Za-z_\-]{8,}|sk-(?:ant-)?[0-9A-Za-z_\-]{16,}|gh[pousr]_[0-9A-Za-z]{20,}"
                      r"|BSA[0-9A-Za-z_\-]{20,}|(?i:bearer)\s+[0-9A-Za-z._\-]{12,}")
_HEADERLIKE = re.compile(r"(?im)^\s*(?:authorization|x-goog-api-key|x-api-key|api[_-]?key|cookie|set-cookie)\s*[:=].*$")


_DATA_URL = re.compile(r"data:[\w.+-]+/[\w.+-]+;base64,[A-Za-z0-9+/=\s]{16,}|[A-Za-z0-9+/]{400,}={0,2}")


def scrub_images(text: str) -> str:
    """A pasted image (data URL, or a long base64 run) never goes into an error, a log or llm_raw (PM 12/22)."""
    return _DATA_URL.sub("〔圖片〕", str(text or ""))


def mask(text: str) -> str:
    """Key-like strings, header lines, pasted images and the values of this process's *_KEY / *_TOKEN environment variables masked. Never
    logs or returns the values it masks. Mask first, shorten afterwards: half a key no longer looks like one."""
    t = str(text or "")
    for name, value in os.environ.items():
        if value and len(value) >= 12 and re.search(r"(?:KEY|TOKEN|SECRET)$", name, re.I) and value in t:
            t = t.replace(value, "〔已遮蔽〕")
    t = _HEADERLIKE.sub("〔已遮蔽的標頭〕", t)
    return scrub_images(_KEYLIKE.sub("〔已遮蔽〕", t))


def redact(text: str) -> str:
    """The model's reply as it may be stored: masked, then capped at RAW_MAX characters."""
    return mask(text)[:RAW_MAX]


def hides(e: Optional[BaseException]) -> bool:
    """Would a traceback of e show something that must not be stored (a key, a pasted image)? Also looks at what caused it."""
    seen: set[int] = set()
    while e is not None and id(e) not in seen:
        seen.add(id(e))
        if redact(str(e)) != str(e):
            return True
        e = e.__cause__ or e.__context__
    return False


_unwritten: dict[str, list[tuple[contextvars.Context, Callable[[dict], None], dict, str]]] = {}      # project → records its database refused


def _write_down(pid: str) -> None:
    """Write what could not be written before. While that fails the money spent is not known, so nothing more is sent for this project."""
    with _sink_lock:
        waiting = _unwritten.pop(pid, [])
    for n, (ctx, fn, rec, key) in enumerate(waiting):
        try:
            ctx.copy().run(fn, rec)             # with the step, task and round it belongs to
        except Exception as e:  # noqa: BLE001
            with _sink_lock:
                _unwritten[pid] = waiting[n:] + _unwritten.get(pid, [])
            log.error("usage of project %s still cannot be written: %s", pid, type(e).__name__)
            raise BudgetUnknown("花費記錄寫不進資料庫，不知道已經花了多少，所以先停下，沒有再送出。請檢查磁碟空間與資料庫後重試") from None
        _erase(key)


# What is on its way, kept where a restart finds it: a process that dies in the middle of a request never writes the usage record.
_journal: Optional[tuple[Callable[[str, dict, float], None], Callable[[str], None]]] = None


def set_journal(write: Callable[[str, dict, float], None], erase: Callable[[str], None]) -> None:
    """Registered by the backend at startup. write(key, record so far, what it may have cost) before each request and after it;
    erase(key) once the usage record is written. What is still there at the next start was cut off: the backend books it."""
    global _journal
    _journal = (write, erase)


def _erase(key: str) -> None:
    if _journal and key:
        try:
            _journal[1](key)
        except Exception as e:  # noqa: BLE001 — left behind it is booked again at the next start: too much, not too little
            log.error("a finished request could not be taken off the list: %s", type(e).__name__)


def _record(rec: dict, state: Optional[dict], key: str = "") -> bool:
    """raw_output (the model's reply text) goes to the sinks only (architect: llm_raw table, kept on failure); the JSONL log and
    state["llm_usage"] never get it. A sink that fails does not lose the answer already paid for, but the record is kept and the next
    call of the project has to get it written first (_write_down). False: not written yet. key: its entry in the journal."""
    pid, written = rec["project_id"] or "", True
    slim = {k: v for k, v in rec.items() if k != "raw_output"}
    with _sink_lock:
        _project_cost[pid] = _project_cost.get(pid, 0.0) + rec["cost_usd"]
        sinks = list(_sinks)
        try:
            path = _usage_log_path()
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(slim, ensure_ascii=False) + "\n")
        except OSError:
            pass
        if state is not None:
            state.setdefault("llm_usage", []).append(slim)
    for fn in sinks:
        try:
            fn(rec)
        except Exception as e:  # noqa: BLE001 — a failing sink must not break the agent
            log.error("usage of project %s could not be written: %s", pid, type(e).__name__)
            if _budget_provider is not None:        # the backend counts what the project spent from these records
                with _sink_lock:
                    _unwritten.setdefault(pid, []).append((contextvars.copy_context(), fn, slim, key))
                written = False
    return written


def _record_invalid(text: str, err: Exception, *, project_id: str, agent: str, tier: str, tag: str) -> None:
    """complete_json: this reply did not parse / validate. Sinks only (architect's usage.sink keeps raw_output in llm_raw as FAILED,
    and never counts it as a call): not in the JSONL log, state["llm_usage"], the cost total or the quota ledger."""
    rec = {"project_id": project_id, "agent": agent, "model": model_for(tier), "tier": tier, "prompt_tokens": 0,
           "completion_tokens": 0, "cost_usd": 0.0, "latency_ms": 0, "ok": False, "error": f"{type(err).__name__}: {err}"[:300],
           "error_kind": "json_invalid", "retries": 0, "rate_limited_ms": 0, "cost_basis": "none", "tag": "json_invalid",
           "of_tag": tag, "mock": is_mock(), "created_at": datetime.now(timezone.utc).isoformat(), "fallback_from": "",
           "fallback_tried": [], "raw_output": redact(text)}
    with _sink_lock:
        sinks = list(_sinks)
    for fn in sinks:
        try:
            fn(rec)
        except Exception:  # a failing sink must not break the agent
            pass


def _cost_mode() -> str:
    return (os.getenv("LLM_COST_MODE") or "equivalent").lower()


# ------------------------------------------------------------------ how long a reply may be
# Claude 5 models think before they answer, and thinking counts toward max_tokens (platform.claude.com/docs/en/build-with-claude/effort). So a caller
# says how long its ANSWER may be, and the room for thinking is added here and nowhere else. The numbers are assumptions to be tuned: at medium one
# real design call (2026-12-25) used 8,000 on thinking alone. Effort is a tendency, not a cap: low can think for long too.
THINKING_ROOM = {"low": 4_000, "medium": 12_000, "high": 16_000, "xhigh": 32_000, "max": 32_000}
MAX_OUT = 48_000                # for one request, thinking included
TOKENS_PER_S = 110              # half of what those design calls really did (about 225 per second)
TIMEOUTS = (120.0, 300.0)       # seconds for one request, when the caller does not say
ONCE_MIN_S = 1.0                # a person is waiting: with less than this left a request cannot be answered, only billed


def _thinks(model: str) -> bool:
    """Claude 5: room for thinking is added. This does NOT mean other models do not think: Gemini and local reasoning models can, and theirs
    may count toward the limit too. They get no extra room yet (to do: docs/ai/llm-tool-calls.md)."""
    return bool(re.search(r"claude-(?:haiku|sonnet|opus|fable|mythos)-5", model))


def out_limit(model: str, answer: int, effort: Optional[str] = None, more: int = 1) -> int:
    """max_tokens of a request. more=2: after a reply that was cut off."""
    room = THINKING_ROOM.get(effort or "medium", THINKING_ROOM["medium"]) if _thinks(model) else 0
    return min((answer + room) * more, MAX_OUT)


def out_timeout(limit: int) -> float:
    return min(max(TIMEOUTS[0], limit / TOKENS_PER_S), TIMEOUTS[1])


def _need_price(model: str) -> None:
    """Refuse a model whose price is unknown: every call would be booked as $0 and the budget would never stop it."""
    if is_mock() or _cost_mode() == "zero":
        return
    try:
        listed = litellm.model_cost[litellm.get_model_info(model)["key"]]
    except Exception:  # noqa: BLE001 — not listed
        listed = {}
    if listed.get("input_cost_per_token") is None or listed.get("output_cost_per_token") is None:
        raise PriceUnknown(f"查不到 {model} 的單價，花費上限無法計算，所以沒有送出。請改用有單價的型號，或在 llm.py 登記單價")


def _cost(resp: Any, model: str) -> float:
    """model: the one that was asked for. The name in the reply may carry a date, which the price list does not know."""
    if is_mock():
        return float(os.getenv("LLM_MOCK_COST_USD") or 0)  # tests can inject a cost per call (e.g. budget tests)
    if _cost_mode() == "zero":
        return 0.0
    try:
        return float(litellm.completion_cost(completion_response=resp, model=model) or 0.0)
    except Exception:  # noqa: BLE001 — the price is known (_need_price), the reply is odd: do not lose a paid answer over it
        log.warning("cost of a %s reply could not be calculated from the reply; taken from its token counts", model)
    usage = resp.get("usage") if isinstance(resp, dict) else getattr(resp, "usage", None)
    count = (lambda k: usage.get(k)) if isinstance(usage, dict) else (lambda k: getattr(usage, k, None))
    try:
        return float(sum(litellm.cost_per_token(model=model, prompt_tokens=int(count("prompt_tokens") or count("input_tokens") or 0),
                                                completion_tokens=int(count("completion_tokens") or count("output_tokens") or 0))))
    except Exception:  # noqa: BLE001
        log.error("cost of a %s reply could not be calculated; booked as 0", model)
        return 0.0


def _says_usage(usage: Any) -> bool:
    """Does the reply say how many tokens it used? Without that its price is not known, and it is not free."""
    count = (lambda k: usage.get(k)) if isinstance(usage, dict) else (lambda k: getattr(usage, k, None))
    return is_mock() or any(isinstance(count(k), int) and count(k) > 0 for k in ("completion_tokens", "output_tokens", "prompt_tokens", "input_tokens"))


IMAGE_TOKENS = 5000         # assumed upper limit for one image; ours (1280x800) should be well below it


def _worst_cost(model: str, sent: Any, max_tokens: int) -> float:
    """What a request may have cost when its answer never arrived: every byte of text a token (it cannot be more), all written to the
    cache (x1.25), and the whole output limit used. Too high on purpose: the budget has to stop at some point."""
    if is_mock() or _cost_mode() == "zero":
        return 0.0
    images = 0

    def size(x: Any) -> int:
        nonlocal images
        if isinstance(x, dict):
            if x.get("type") in ("image", "image_url"):
                images += 1
                return 0
            return sum(len(str(k)) + size(v) for k, v in x.items())
        if isinstance(x, (list, tuple)):
            return sum(map(size, x))
        return len(str(x).encode("utf-8", "replace"))
    text = size(sent)
    try:
        given, written = litellm.cost_per_token(model=model, prompt_tokens=text + images * IMAGE_TOKENS, completion_tokens=max_tokens)
        return float(given) * 1.25 + float(written)
    except Exception:  # noqa: BLE001
        log.warning("worst cost of a %s request could not be calculated; booked as 0", model)
        return 0.0


def _answer_lost(e: Exception) -> bool:
    """complete(): no answer came (timeout, connection lost), so it may have been billed. Not when no connection was made at all, and not
    when the provider answered with an error. LiteLLM 1.113.4 reports a lost connection as InternalServerError, the same as a real 500:
    only the causes tell them apart (by name: which HTTP library is LiteLLM's business)."""
    seen: list[str] = []
    at: Optional[BaseException] = e
    while at is not None and len(seen) < 10:
        seen.append(type(at).__name__)
        at = at.__cause__ or at.__context__
    names = set(seen)
    if names & {"ConnectError", "ConnectTimeout", "PoolTimeout", "ConnectionRefusedError", "gaierror"} or any("HTTPStatusError" in n for n in names):
        return False
    lost = tuple(t for t in (getattr(litellm, n, None) for n in ("Timeout", "APIConnectionError")) if isinstance(t, type))
    return isinstance(e, lost) or bool(names & {"RemoteProtocolError", "ReadError", "WriteError", "CloseError", "ReadTimeout", "WriteTimeout",
                                                "ConnectionResetError", "ConnectionAbortedError", "BrokenPipeError", "IncompleteRead", "DecodingError"})


def _waited_out(e: BaseException) -> bool:
    """The request was sent and its whole time limit passed. A connection that was never made or was cut is not this: that one may be sent again."""
    return isinstance(e, getattr(litellm, "Timeout", ())) and _answer_lost(e)


# ------------------------------------------------------------------ budget
_budget_provider: Optional[Callable[[str], tuple[float, float]]] = None
_budget_scope: Optional[Callable[[str], str]] = None


def set_budget_provider(fn: Optional[Callable[[str], tuple[float, float]]], scope: Optional[Callable[[str], str]] = None) -> None:
    """Registered by the backend at startup: fn(project_id) -> (limit_usd, spent_usd) (backend.app.budget.provider).
    Once registered, it is the only standard (options.budget_usd > IDEA2POC_BUDGET_USD > default) and LLM_BUDGET_USD is ignored entirely.
    scope(project_id) names the limit that applies right now, when a project has more than one (a test round has its own)."""
    global _budget_provider, _budget_scope
    _budget_provider, _budget_scope = fn, scope


def budget_status(state: Optional[dict]) -> tuple[float, float, str]:
    """Return (limit, spent, source). limit<=0 means no cap. Raises BudgetUnknown when the provider cannot tell.
    - provider registered (backend) → use the provider
    - none (standalone CLI) → LLM_BUDGET_USD + in-memory spend (resets when the process restarts)"""
    pid = (state or {}).get("project_id", "") or ""
    if _budget_provider is not None:
        try:
            limit, spent = _budget_provider(pid)
            limit, spent = float(limit), float(spent)
        except Exception as e:  # noqa: BLE001 — whatever it was, the limit is not known
            log.error("the spending limit of project %s could not be read: %s", pid, type(e).__name__)
            raise BudgetUnknown("讀不到這個專案的花費上限，所以沒有送出") from None
        if math.isnan(limit) or math.isnan(spent):
            raise BudgetUnknown("讀不到這個專案的花費上限，所以沒有送出")
        return limit, spent, "backend"
    return float(os.getenv("LLM_BUDGET_USD") or 0), project_cost(pid), "cli"


# ------------------------------------------------------------------ step time limit
_deadline_provider: Optional[Callable[[], Optional[float]]] = None


def set_deadline_provider(fn: Optional[Callable[[], Optional[float]]]) -> None:
    """Registered by the backend at startup (usage.try_register_sink → runner.remaining): fn() -> seconds left in the current step,
    or None outside a step."""
    global _deadline_provider
    _deadline_provider = fn


def _env_s(name: str, default: float) -> float:
    try:
        return float(os.getenv(name) or default)
    except ValueError:
        return default


def remaining(state: Optional[dict] = None) -> Optional[float]:
    """Seconds left in the current step, or None when there is no limit (CLI, tests). The smaller of the backend's provider (a
    contextvar of the step's thread) and state["_step_deadline"] (epoch seconds; also reaches threads an agent starts itself)."""
    left: list[float] = []
    fn = _deadline_provider
    if fn is not None:
        try:
            r = fn()
            if isinstance(r, (int, float)) and not isinstance(r, bool):
                left.append(float(r))
        except Exception:  # noqa: BLE001 — a broken provider must not block calls
            pass
    dl = state.get("_step_deadline") if isinstance(state, dict) else None
    if isinstance(dl, (int, float)) and not isinstance(dl, bool):
        left.append(float(dl) - time.time())
    return min(left) if left else None


def time_for(tier: str, state: Optional[dict] = None) -> bool:
    """Is there time left in this step for one more call on this tier (strong needs LLM_DEADLINE_MIN_STRONG_S)? True without a limit."""
    rem = remaining(state)
    if rem is None:
        return True
    need = _env_s("LLM_DEADLINE_MIN_STRONG_S", 30) if tier == "strong" else _env_s("LLM_DEADLINE_MIN_CALL_S", 8)
    return rem - _env_s("LLM_DEADLINE_MARGIN_S", 5) >= need


def _call_timeout(want: float, state: Optional[dict], what: str, strong: bool = False) -> float:
    """The timeout for the next attempt: min(want, time left - margin). Too little left → StepDeadline (nothing is sent)."""
    rem = remaining(state)
    if rem is None:
        return want
    left = rem - _env_s("LLM_DEADLINE_MARGIN_S", 5)
    need = _env_s("LLM_DEADLINE_MIN_STRONG_S", 30) if strong else _env_s("LLM_DEADLINE_MIN_CALL_S", 8)
    if left < need:
        raise StepDeadline(f"步驟時限快到（剩 {max(0.0, rem):.0f} 秒），未再{what}")
    return min(float(want), left)


def _can_wait(wait: float, state: Optional[dict], strong: bool = False) -> bool:
    """Is there still time for a retry after sleeping `wait` seconds?"""
    rem = remaining(state)
    if rem is None:
        return True
    need = _env_s("LLM_DEADLINE_MIN_STRONG_S", 30) if strong else _env_s("LLM_DEADLINE_MIN_CALL_S", 8)
    return rem - wait - _env_s("LLM_DEADLINE_MARGIN_S", 5) >= need


def _guard_tests() -> None:
    """Under pytest, never really call a model (it would spend the free quota). Only allowed in mock mode, when
    litellm.completion has been replaced with a fake, or when LLM_ALLOW_REAL_IN_TESTS=1 is set explicitly."""
    if (os.getenv("PYTEST_CURRENT_TEST") and not is_mock() and litellm.completion is _ORIGINAL_COMPLETION
            and os.getenv("LLM_ALLOW_REAL_IN_TESTS") != "1"):
        raise LLMError("pytest must not make real LLM calls (they would spend the free quota): set LLM_MOCK=1 or monkeypatch litellm.completion")


MAX_LOST_RETRIES = 1        # an answer that never came may have been billed: ask again once at most, however many retries are left
_holds_changed = threading.Condition()
_holds: dict[str, set["Hold"]] = {}


class Hold:
    """What one call has spent and may still spend, while its usage record is not written yet. Requests sent at the same time see each
    other through it: near the limit they go one after another, so the limit can be passed by one request at most, not by a whole batch.
    Within this process only. Use: before() each attempt, after() it, then done() with the usage record."""

    def __init__(self, state: Optional[dict], gate: bool = True, rec: Optional[dict] = None) -> None:
        """rec: the call's usage record as it fills up; with it, the request is also in the journal while it is on its way."""
        self.rec, self.key, self.listed = rec, uuid.uuid4().hex, False
        pid = (state or {}).get("project_id", "") or ""
        self.state, self.gate, self.paid, self.may_cost = state, gate, 0.0, 0.0
        self.scope = f"{pid}/{_budget_scope(pid) if _budget_provider and _budget_scope else ''}"
        with _holds_changed:
            _holds.setdefault(self.scope, set()).add(self)

    def before(self, may_cost: float, timeout: float = math.inf) -> None:
        """Wait until this attempt fits under the limit or no other request is on its way. BudgetExceeded when the limit is reached."""
        until = time.monotonic() + timeout
        with _holds_changed:
            self.may_cost = 0.0
            while self.gate:
                others = _holds[self.scope] - {self}
                paid, on_the_way = self.paid + sum(h.paid for h in others), sum(h.may_cost for h in others)
                limit, spent = _check_budget(self.state, paid)
                if limit <= 0 or not on_the_way or spent + paid + on_the_way + may_cost <= limit:
                    break
                left = min(until - time.monotonic(), math.inf if remaining(self.state) is None else _call_timeout(math.inf, self.state, "呼叫模型"))
                if left <= 0:
                    raise StepDeadline("花費快到上限，等其他呼叫結束等太久，未再呼叫模型")
                _holds_changed.wait(min(left, 5.0))     # the time left is looked at again now and then
            self._list(self.paid + may_cost)
            self.may_cost = may_cost

    def _list(self, cost: float) -> None:
        if _journal is None or self.rec is None or not (cost > 0 or self.listed):
            return
        try:
            _journal[0](self.key, self.rec, cost)
            self.listed = True
        except Exception as e:  # noqa: BLE001
            log.error("a request could not be written down before sending: %s", type(e).__name__)
            raise BudgetUnknown("花費記錄寫不進資料庫，所以沒有送出。請檢查磁碟空間與資料庫後重試") from None

    def after(self, cost: float) -> None:
        """The attempt is over and cost this much."""
        with _holds_changed:
            self.paid, self.may_cost = self.paid + cost, 0.0
            _holds_changed.notify_all()
            try:
                self._list(self.paid)
            except BudgetUnknown:           # still listed with the higher amount; the usage record comes next
                pass

    def done(self, record: Callable[[], Optional[bool]] = lambda: None) -> None:
        """Write the usage record and let go in one move, so the cost is never counted twice or missed. record() → False: could not be written."""
        with _holds_changed:
            try:
                if record() is not False and self.listed:
                    _erase(self.key)
            finally:
                _holds.get(self.scope, set()).discard(self)
                if not _holds.get(self.scope):
                    _holds.pop(self.scope, None)
                _holds_changed.notify_all()


def _may_cost(model: str, sent: Any, max_tokens: int) -> float:
    return float(os.getenv("LLM_MOCK_COST_USD") or 0) if is_mock() else _worst_cost(model, sent, max_tokens)


def _check_budget(state: Optional[dict], unbooked: float = 0.0) -> tuple[float, float]:
    """(limit, spent as booked). unbooked: paid already, but not in a usage record yet."""
    _write_down((state or {}).get("project_id", "") or "")
    limit, spent, src = budget_status(state)
    booked, spent = spent, spent + unbooked
    if limit > 0 and spent >= limit:
        hint = "調高專案 options.budget_usd 或 IDEA2POC_BUDGET_USD" if src == "backend" else "調高 LLM_BUDGET_USD"
        raise BudgetExceeded(f"已花費 ${spent:.4f}，達預算上限 ${limit}，停止呼叫 LLM（{hint}）")
    return limit, booked


# ------------------------------------------------------------------ calls
def complete(
    messages: list[dict],
    *,
    tier: str = "default",
    agent: str = "unknown",
    state: Optional[dict] = None,
    max_tokens: int = 4096,
    mock_response: Optional[str] = None,
    timeout: Optional[float] = None,
    json_mode: bool = False,
    meta: Optional[dict] = None,
    tag: str = "",
    once: bool = False,
    overload_retry_s: float = 0.0,
    effort: Optional[str] = None,
    more: int = 1,
    whole: bool = False,
) -> str:
    """Call the model and return its text. Every call (including its internal retries) writes one usage record.
    meta: pass a dict to get back {"finish_reason": ...} (complete_json uses it to detect truncation).
    max_tokens: how long the ANSWER may be. The room for thinking is added per model and effort (out_limit); never count it in here.
    timeout: per request; left out, it follows from the limit (out_timeout).
    more: 2 = ask with twice the room, because the caller's last reply was cut off.
    whole: a reply that was cut off is of no use to the caller (it parses or saves it). An empty one never is. Either way the call asks once more with
          twice the room, then raises OutputCut. Without `whole` a cut-off text is returned and meta["finish_reason"] says "length"
          (complete_json asks again itself, with a prompt to be shorter). meta["more"] = the room this call ended up using.
    tag: written into the usage record (e.g. "pm_escalate"), so evaluations can count it.
    once: one attempt on the tier's own model and nothing else — no retries, no backup models, no waiting for the per-minute
          limit (RateLimited instead), no second try with more tokens. For a person waiting on a screen (poc_fill, 8 s).
    overload_retry_s (with once): when that attempt is an overload (503 / UNAVAILABLE) that came back within this many seconds of
          the start, one more attempt on the tier's first backup model (the same model when there is none), given only what is left
          of `timeout`, so the whole call still ends within `timeout`. The day's quota used up moves on to that backup too (it has
          its own quota; PM 478790f). Nothing else is tried again: a timeout, the per-minute limit, a reply cut short or not JSON,
          a second failure. (PM 12/22: 2 of 10 real poc_fill calls were a 503 in 0.8 s.) No progress notices and no cooldown mark
          in once mode.
    effort: reasoning effort for this call only (low|medium|high), instead of LLM_REASONING_<TIER> / LLM_REASONING_EFFORT.
          On Claude 5 models LiteLLM sends adaptive thinking with output_config.effort; "low" cuts the hidden thinking that made
          Haiku 5.5 take 4–5 s on poc_fill (12/22 real calls). Never "none": Sonnet 5.6 answers 400 to thinking "disabled"."""
    project_id = (state or {}).get("project_id", "") if state is not None else ""
    _guard_tests()
    _check_budget(state)
    model = model_for(tier)
    _need_price(model)
    kwargs: dict[str, Any] = {"model": model, "messages": messages}
    asked_effort = effort if _thinks(model) else None       # what a step asks for is meant for Claude; the environment applies to every model
    effort = asked_effort or os.getenv(f"LLM_REASONING_{tier.upper()}") or os.getenv("LLM_REASONING_EFFORT") or ("medium" if _thinks(model) else None)
    if effort and not is_mock():              # medium is Claude's default today; sent anyway, so the room reserved for thinking stays right if that changes
        kwargs["reasoning_effort"] = effort   # low|medium|high (LiteLLM maps it to Gemini thinking); unsupported models drop it
    if is_mock():
        if mock_response is None:
            raise LLMError(f"LLM_MOCK=1 but this call ({agent}/{tier}) has no mock_response")
        kwargs["mock_response"] = mock_response

    t0 = time.perf_counter()
    rec: dict[str, Any] = {
        "project_id": project_id, "agent": agent, "model": model, "tier": tier,
        "prompt_tokens": 0, "completion_tokens": 0, "cost_usd": 0.0, "latency_ms": 0,
        "ok": True, "error": "", "error_kind": "", "retries": 0, "rate_limited_ms": 0,
        "cost_basis": "mock" if is_mock() else _cost_mode(),
        "tag": tag, "mock": is_mock(), "created_at": datetime.now(timezone.utc).isoformat(),
        "fallback_from": "", "fallback_tried": [],
        "cost_unknown": 0,              # attempts whose answer was lost: cost_usd holds the worst case for each
    }
    max_retries = 0 if once else int(os.getenv("LLM_MAX_RETRIES") or 5)
    chain = [model] + ([] if once else fallback_chain(tier, model))
    strong = None if once else _strong_backup(tier, chain)
    order = _order(chain) + ([strong] if strong else [])      # Flash: very last, and only after can_use("strong")
    if once and overload_retry_s > 0:                         # the one more try after a quick overload / used-up quota: first backup, else itself
        order = [model] + (_order(fallback_chain(tier, model))[:1] or [model])
    short_n = 0 if once else int(os.getenv("LLM_UNAVAILABLE_RETRIES") or 2)
    short_cap = float(os.getenv("LLM_UNAVAILABLE_MAX_WAIT") or 15)
    tried: list[str] = rec["fallback_tried"]                  # what happened to each model given up on (for the error and the log)
    out_of_quota = 0                                          # how many of those were given up for the day's quota
    sent = False
    hold = Hold(state, rec=rec)
    try:
        for i, cur in enumerate(order):
            backup = cur != model
            if spent_today(cur) and i + 1 < len(order):          # the provider already said "used up today": go straight on
                tried.append(f"{_short(cur)}：今日額度已用完（略過）")
                out_of_quota += 1
                continue
            if backup:
                try:
                    _need_price(cur)
                except LLMError:
                    tried.append(f"{_short(cur)}：查不到單價，未使用")
                    continue
                if cur == strong and not can_use("strong"):
                    tried.append(f"{_short(cur)}：今日一般額度不足，未使用（保留額度不動）")
                    out_of_quota += 1
                    continue
                if not time_for("strong" if cur == strong else tier, state):
                    tried.append(f"{_short(cur)}：步驟時限快到，未使用")
                    continue
                if not once:
                    _notify(project_id, agent, f"改用備援模型 {_short(cur)}（{tried[-1] if tried else _short(model) + ' 稍後再試'}）")
            rec["model"], rec["fallback_from"] = cur, (model if backup else "")
            kwargs["model"], kwargs["max_tokens"] = cur, out_limit(cur, max_tokens, effort, more)
            kwargs.pop("response_format", None)
            if json_mode and cur.startswith("gemini/"):
                kwargs["response_format"] = {"type": "json_object"}  # Gemini JSON mode (response_mime_type); other providers rely on extract_json
            attempt, waited = 0, 0.0
            heavy = tier == "strong" or cur == strong
            while True:
                want = timeout or out_timeout(kwargs["max_tokens"])
                if once and i:                              # the retry gets only what is left
                    want -= time.perf_counter() - t0
                kwargs["timeout"] = _call_timeout(want, state, "呼叫模型" if attempt == 0 else "重試", heavy)   # each attempt
                before = rec["cost_usd"]
                hold.before(_may_cost(cur, messages, int(kwargs["max_tokens"])), kwargs["timeout"] if once else math.inf)
                if once:                                    # a person is waiting: what the wait took comes off this attempt
                    left = (timeout or out_timeout(kwargs["max_tokens"])) - (time.perf_counter() - t0)
                    if left < ONCE_MIN_S:
                        raise StepDeadline("剩下的時間不夠得到回覆，沒有送出")
                    kwargs["timeout"] = min(kwargs["timeout"], left)
                try:
                    rec["rate_limited_ms"] += int(_acquire(cur, project_id, agent, wait=not once) * 1000)   # every attempt (retries included) is counted
                except QuotaExceeded:
                    if i + 1 >= len(order):
                        raise
                    tried.append(f"{_short(cur)}：額度帳本顯示今日已用完")
                    out_of_quota += 1
                    break
                if remaining(state) is not None:            # the RPM wait above may have used part of the step's time
                    kwargs["timeout"] = _call_timeout(want, state, "呼叫模型（等待限速後時間不夠）", heavy)
                sent = True
                try:
                    if is_mock():
                        resp = litellm.completion(num_retries=0, **kwargs)
                    else:
                        with _semaphore():
                            resp = litellm.completion(num_retries=0, **kwargs)
                except Exception as e:
                    kind = _classify(e)
                    if _answer_lost(e):
                        rec["cost_unknown"] += 1
                        rec["cost_usd"] += _worst_cost(cur, messages, int(kwargs["max_tokens"]))
                    hold.after(rec["cost_usd"] - before)
                    if _waited_out(e) and not once:     # neither the same request again nor the dearer backup: it may take as long, and is billed (PM 12/26)
                        tried.append(f"{_short(cur)}：等了 {kwargs['timeout']:.0f} 秒沒有回覆")
                        raise NoReply("AI 等太久沒有回覆，沒有再送：" + "；".join(tried)) from e
                    if rec["cost_unknown"] > MAX_LOST_RETRIES:
                        raise
                    if kind == "spend":                 # same account for every model: no backup, no retry
                        raise SpendLimit(f"已達 Anthropic 帳戶設定的花費上限，重試也沒用，要先到 Anthropic Console 調整｜{_short(cur)}：{str(e)[:300]}") from e
                    if kind == "billing":               # same account for every model: no backup, no retry
                        if not once:
                            _notify(project_id, agent, CREDIT_MSG)
                        raise CreditExhausted(f"{CREDIT_MSG}｜{_short(cur)}：{str(e)[:300]}") from e
                    if once:                            # PM 12/22: only a quick overload gets the one more try; nothing else does
                        spent = time.perf_counter() - t0
                        if kind == "unavailable" and i + 1 < len(order) and spent < min(overload_retry_s, timeout - 1):
                            rec["retries"] += 1
                            tried.append(f"{_short(cur)}：過載 503（{spent:.1f} 秒就回來，再試 1 次）")
                            break
                        if kind == "quota":
                            _mark_spent(cur)
                            if i + 1 < len(order) and timeout - (time.perf_counter() - t0) > 1:   # its backup has its own quota
                                tried.append(f"{_short(cur)}：今日額度用完（429），改用備援")
                                out_of_quota += 1
                                break
                            raise QuotaExceeded(f"daily quota exhausted (per day / PerDay)｜{_short(cur)} 每日額度用完：{str(e)[:300]}") from e
                        if kind == "rate":
                            raise RateLimited(f"{_short(cur)} 被限速，這次不重試：{str(e)[:300]}") from e
                        if kind == "unavailable":
                            raise ModelUnavailable("；".join(tried + [f"{_short(cur)}：過載 503，這次不再試：{str(e)[:300]}"])) from e
                        raise
                    if kind == "quota":
                        _mark_spent(cur)
                        if i + 1 < len(order):          # out of quota: the next model has its own daily quota
                            tried.append(f"{_short(cur)}：今日額度用完（429）")
                            out_of_quota += 1
                            break
                        _notify(project_id, agent, f"模型今日免費額度已用完（備援模型也是），請在 {_reset_local()} 額度重置後再按重試")
                        raise QuotaExceeded(f"daily quota exhausted (per day / PerDay)｜每日額度用完：{'；'.join(tried + [str(e)[:300]])}") from e
                    # Overloaded and there is somewhere else to go: short retries only. The strong tier counts too: its callers
                    # (IDEA2POC_ANALYSIS_TIER / IDEA2POC_DESIGN_TIER) fall back to lite themselves; long retries on an overloaded
                    # Flash used up a whole step's time limit (PM 12/22 real run: 198 s + 298 s of 503s, then the step timed out).
                    if kind == "unavailable" and (len(order) > 1 or tier == "strong"):
                        wait = (_retry_after(e) or 2.0 * 2 ** attempt) + random.uniform(0, 0.5)
                        if attempt < short_n and waited + wait <= short_cap and _can_wait(wait, state):   # a wait past the cap: switch now
                            attempt += 1
                            rec["retries"] += 1
                            _notify(project_id, agent, f"模型目前負載過高，等待 {math.ceil(wait)} 秒後重試（第 {attempt} 次）")
                            rec["rate_limited_ms"] += int(wait * 1000)
                            time.sleep(wait)
                            waited += wait
                            continue
                        _mark_overloaded(cur)
                        tried.append(f"{_short(cur)}：過載 503（重試 {attempt} 次）")
                        break
                    if kind in ("rate", "unavailable", "transient") and attempt < max_retries:   # network blips / 5xx also get the full backoff (a DNS blip took down a whole run)
                        attempt += 1
                        rec["retries"] += 1
                        wait = _retry_after(e) or min(60.0, 2.0 * 2 ** (attempt - 1))
                        wait += random.uniform(0, 0.5)
                        if not _can_wait(wait, state, heavy):
                            raise StepDeadline(f"步驟時限快到（剩 {max(0.0, remaining(state) or 0):.0f} 秒），"
                                               f"未再重試（上一次：{type(e).__name__}：{str(e)[:160]}）") from e
                        if kind == "rate":
                            _notify(project_id, agent, f"模型限速，等待 {math.ceil(wait)} 秒後重試（第 {attempt} 次）")
                            rec["rate_limited_ms"] += int(wait * 1000)
                        elif kind == "unavailable":
                            _notify(project_id, agent, f"模型目前負載過高，等待 {math.ceil(wait)} 秒後重試（第 {attempt} 次）")
                            rec["rate_limited_ms"] += int(wait * 1000)
                        time.sleep(wait)
                        continue
                    if backup and kind in ("fatal", "transient"):  # a misconfigured / unreachable backup must not end the call
                        tried.append(f"{_short(cur)}：{type(e).__name__}：{str(e)[:120]}")
                        break
                    if kind == "rate":
                        raise RateLimited(f"重試 {attempt} 次仍被限速：{str(e)[:300]}") from e
                    if kind == "unavailable":                   # no backups configured (LLM_FALLBACK_<TIER>=none): old behaviour
                        _notify(project_id, agent, "雲端模型暫時過載，請稍後重試或改看預錄")
                        raise ModelUnavailable(f"重試 {attempt} 次仍過載（503 UNAVAILABLE）：{str(e)[:300]}") from e
                    raise
                usage = getattr(resp, "usage", None)
                rec["prompt_tokens"] += int(getattr(usage, "prompt_tokens", 0) or 0)
                rec["completion_tokens"] += int(getattr(usage, "completion_tokens", 0) or 0)
                if _says_usage(usage):
                    rec["cost_usd"] += _cost(resp, cur)
                else:
                    rec["cost_unknown"] += 1
                    rec["cost_usd"] += _worst_cost(cur, messages, int(kwargs["max_tokens"]))
                hold.after(rec["cost_usd"] - before)
                choice = resp.choices[0]
                text = choice.message.content or ""
                rec["raw_output"] = redact(text)       # the reply only (no request, no headers); a JSON that fails later is kept too
                if meta is not None:
                    meta["finish_reason"], meta["more"] = getattr(choice, "finish_reason", "") or "", more
                # thinking can use up the whole limit and leave no answer, or half of one
                if (whole or not text.strip()) and getattr(choice, "finish_reason", "") in ("length", "max_tokens") and not once:
                    if more > 1:
                        raise OutputCut("AI 的回覆太長，加大長度上限後仍沒有寫完，沒有使用任何部分")
                    more = 2
                    kwargs["max_tokens"] = out_limit(cur, max_tokens, effort, more)
                    continue
                return _unwrap_gemma(text) if json_mode and "gemma" in cur else text
        if out_of_quota and out_of_quota >= len(tried):      # every model was given up for the day's quota, none for overload
            _notify(project_id, agent, f"模型今日免費額度已用完（備援模型也是），請在 {_reset_local()} 額度重置後再按重試")
            raise QuotaExceeded("daily quota exhausted (per day / PerDay)｜每日額度用完（含備援）：" + "；".join(tried))
        _notify(project_id, agent, "雲端模型全部過載，請稍後重試或改看預錄")
        raise ModelUnavailable(f"{_short(model)} 和所有備援模型都過載或不能用（503 UNAVAILABLE）：" + "；".join(tried))
    except LLMError as e:
        rec["ok"], rec["error"], rec["error_kind"] = False, redact(str(e))[:500], e.error_kind
        if hides(e):                    # an error that echoed a pasted image or a key: re-raised without it, nor its cause
            raise type(e)(redact(str(e))) from None
        raise
    except Exception as e:
        kind = _as_llm_error(e)
        rec["ok"], rec["error"], rec["error_kind"] = False, redact(f"{type(e).__name__}: {e}")[:500], kind.error_kind
        if hides(e):
            raise kind(rec["error"]) from None
        raise kind(rec["error"]) from e
    finally:
        rec["latency_ms"] = int((time.perf_counter() - t0) * 1000)
        # stopped by the budget before anything was sent: not a call, so no usage record
        hold.done(lambda: _record(rec, state, hold.key) if sent or rec["error_kind"] not in ("budget", "budget_unknown") else None)


_FENCE = re.compile(r"```[a-zA-Z]*\s*(.*?)```", re.S)
_TRAILING_COMMA = re.compile(r",\s*([}\]])")


def _loads_lenient(s: str) -> Any:
    s = s.strip().lstrip("﻿")
    try:
        return json.loads(s)
    except json.JSONDecodeError:
        return json.loads(_TRAILING_COMMA.sub(r"\1", s))  # trailing commas


def extract_json(text: str) -> Any:
    """Pull JSON out of model output: tolerates ```json fences (any one of several), surrounding text, trailing commas, BOM."""
    candidates = [m.group(1) for m in _FENCE.finditer(text)] + [text]
    last: Exception = ValueError("no JSON found in model output")
    for cand in candidates:
        try:
            return _loads_lenient(cand)
        except (json.JSONDecodeError, ValueError) as e:
            last = e
        starts = [i for i in (cand.find("{"), cand.find("[")) if i >= 0]
        if not starts:
            continue
        start = min(starts)
        end = max(cand.rfind("}"), cand.rfind("]"))
        if end > start:
            try:
                return _loads_lenient(cand[start: end + 1])
            except (json.JSONDecodeError, ValueError) as e:
                last = e
    raise ValueError(f"no parseable JSON in model output: {last}")


def _unwrap_gemma(text: str) -> str:
    """Gemma in JSON mode may wrap the requested object in a one-item list ([{...}], seen 2026-12-20): return the object itself."""
    try:
        data = extract_json(text)
    except ValueError:
        return text
    if isinstance(data, list) and len(data) == 1 and isinstance(data[0], dict):
        return json.dumps(data[0], ensure_ascii=False)
    return text


def _looks_truncated(text: str, finish_reason: str) -> bool:
    if finish_reason in ("length", "max_tokens"):
        return True
    body = text.strip()
    if body.startswith("```") and body.count("```") == 1:      # opening fence with no closing fence
        return True
    return body.count("{") > body.count("}") or body.count("[") > body.count("]")


TRUNCATED_MSG = ("你的輸出被截斷了（超過長度上限），JSON 不完整。請重新輸出「完整」的 JSON，並且精簡：縮短每個文字欄位、"
                 "減少說明性文字、不要重複，但不可省略必要欄位。只輸出 JSON。")


def complete_json(
    messages: list[dict],
    model_cls: Optional[type[T]] = None,
    *,
    retries: int = 1,
    mock_response: Any = None,
    escalate: bool = True,
    **kw: Any,
) -> Any:
    """Ask for JSON output. With model_cls, validate it with Pydantic; on failure, send the error back to the model and retry.

    Shared escalation rule (all agents): the 1st rewrite still uses the same tier; only the 2nd rewrite escalates to strong
    (when strong is a different model and can_use("strong") says quota is left). With retries<2 one strong attempt is
    added at the end so the rule still holds. Escalated calls are tagged escalated_from=<tier> in the usage log.
    No strong quota → push a progress message and fail with the lite result's error (LLMError).
    Truncation (finish_reason=length or unclosed brackets / fence): one extra retry on the SAME tier with a "keep it short" prompt and twice the
    room; it does not count toward `retries` and never escalates. The larger limit stays for later rewrites. Cut off by the limit again
    → OutputCut: never a third time, whichever call the first one was. max_tokens is the length of the answer (see complete).
    A refusal raises ModelRefused at once, even when it comes with complete JSON.
    The error text sent back to the model is capped at LLM_JSON_ERROR_CHARS (default 1500)."""
    if mock_response is not None and not isinstance(mock_response, str):
        mock_response = json.dumps(mock_response, ensure_ascii=False)
    base_tier = kw.pop("tier", "default")
    can_escalate = escalate and retries >= 1 and base_tier != "strong" and _strong_differs(base_tier)
    total_rewrites = max(retries, 2) if can_escalate else retries
    err_chars = int(os.getenv("LLM_JSON_ERROR_CHARS") or 1500)
    state, agent = kw.get("state"), kw.get("agent", "unknown")
    pid = (state or {}).get("project_id", "") if state is not None else ""
    msgs = list(messages)
    last_err: Exception | None = None
    truncation_retry_used = False
    tier, tag = base_tier, kw.pop("tag", "")
    attempt, no_time = 0, False
    while attempt <= total_rewrites:
        if attempt >= 2 and can_escalate and tier == base_tier:
            if not can_use("strong"):
                _notify(pid, agent, "強模型今日額度已用完，無法升級重試")
                break
            if not time_for("strong", state):
                _notify(pid, agent, "步驟時限快到，未升級強模型重試")
                no_time = True
                break
            _notify(pid, agent, "輕量模型兩次都沒通過檢查，改用強模型重試")
            tier, tag = "strong", f"escalated_from={base_tier}"
        meta: dict = {}
        text = complete(msgs, mock_response=mock_response, json_mode=True, meta=meta, tier=tier, tag=tag, **kw)
        raise_if_refused(meta)
        try:
            data = extract_json(text)
            if meta.get("finish_reason") in ("length", "max_tokens"):
                raise ValueError("output hit the length limit")    # parses but may be missing trailing items: treat as truncated
            return model_cls.model_validate(data) if model_cls else data
        except (ValueError, ValidationError) as e:
            last_err = e
            _record_invalid(text, e, project_id=pid, agent=agent, tier=tier, tag=tag)
            if meta.get("more", 1) > 1:             # complete() may have used the larger limit already, for a reply that was all thinking
                truncation_retry_used, kw["more"] = True, 2
                if meta.get("finish_reason") in ("length", "max_tokens"):
                    raise OutputCut("AI 的回覆太長，加大長度上限後仍沒有寫完，沒有使用任何部分") from None
            if not truncation_retry_used and _looks_truncated(text, meta.get("finish_reason", "")):
                truncation_retry_used, kw["more"] = True, 2
                msgs = list(messages) + [{"role": "user", "content": TRUNCATED_MSG}]   # do not resend the truncated half (saves tokens)
                continue
            attempt += 1
            msgs = msgs + [
                {"role": "assistant", "content": text},
                {"role": "user", "content": f"Your output could not be parsed or failed validation: {str(e)[:err_chars]}\nReturn only a corrected JSON object, with no other text."},
            ]
    raise LLMError(f"JSON output still invalid after {attempt} rewrites (tier {tier})"
                   + ("（步驟時限快到，未升級強模型）" if no_time else "") + f": {last_err}")


def _strong_differs(tier: str) -> bool:
    try:
        return model_for("strong") != model_for(tier)
    except BadModelSetting:
        raise
    except LLMError:
        return False
