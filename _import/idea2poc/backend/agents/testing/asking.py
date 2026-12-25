"""Prompts and the asking rule shared by the 1→100 steps that are one independent request (personas, plan, issue analysis).

Models per step: routes.py. The usual rule (merge contract §2.3): Haiku → Haiku once more, told what was wrong → Sonnet from the original request.
Overloaded Haiku → the next model of the step, if there is one. A refusal, the budget, a bad key: no second model.
Never escalated because of what a test found: that is the result, not a failure."""
from __future__ import annotations

import base64
import hashlib
import json
import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable, Optional

from ..common import llm, llm_tools
from ..common.llm_tools import OutputInvalid
from .routes import route

PROMPTS = Path(__file__).with_name("prompts")
MAX_PROBLEMS = 50
LONGEST = 32_000                 # tokens, thinking included: the second and last try after a cut-off reply
LONG_TIMEOUT = 300                # seconds, for a request that may write more than the usual limit


@lru_cache(maxsize=None)
def prompt(prompt_id: str) -> tuple[str, str, str]:
    """(version, system, template). A file that is not the one in the manifest is an error: the version is stored with every result."""
    entry = next((p for p in json.loads((PROMPTS / "manifest.json").read_text("utf-8"))["prompts"] if p["id"] == prompt_id), None)
    if entry is None:
        raise RuntimeError(f"沒有提示 {prompt_id}")
    text = (PROMPTS / entry["file"]).read_text("utf-8").replace("\r\n", "\n")
    if hashlib.sha256(text.encode()).hexdigest() != entry["sha256"]:
        raise RuntimeError(f"提示 {prompt_id} 與 manifest 的雜湊不同：改內容要升版本")
    parts = {p.split("\n", 1)[0].strip(): p.split("\n", 1)[1].strip() for p in re.split(r"^## ", text, flags=re.M)[1:]}
    names = re.findall(r"\{\{(\w+)\}\}", parts["系統提示"] + parts["使用者訊息範本"])
    if sorted(names) != sorted(entry["inputs"]):
        raise RuntimeError(f"提示 {prompt_id} 的輸入與 manifest 不同")
    return entry["version"], parts["系統提示"], parts["使用者訊息範本"]


# The version under test runs at <project>-v<n>.localhost (app/site_preview.py)
_OWN_HOST = re.compile(r"(?<![A-Za-z0-9_])prj_[a-z0-9_]{1,60}-v[1-9][0-9]{0,5}\.localhost(?::\d{1,5})?", re.I)
SITE = "site.test"


def _masked(value: Any) -> Any:
    """Key-like text on a page or typed by the user does not leave. Ids stay as they are, or the model could not cite them."""
    if isinstance(value, str):
        return llm._KEYLIKE.sub("〔已遮蔽〕", value)
    if isinstance(value, list):
        return [_masked(v) for v in value]
    if isinstance(value, dict):
        return {k: v if re.search(r"Ids?$", k) else _masked(v) for k, v in value.items()}
    return value


def neutral_hosts(value: Any) -> Any:
    """The host of the version under test under a neutral name, so that our numbers do not end up in an issue. Only for the analysis: what operating,
    judging and planning quote is compared with the tester's own record, where the page may show its address."""
    if isinstance(value, str):
        return _OWN_HOST.sub(SITE, value)
    if isinstance(value, list):
        return [neutral_hosts(v) for v in value]
    return {k: neutral_hosts(v) for k, v in value.items()} if isinstance(value, dict) else value


def fill(template: str, inputs: dict[str, Any]) -> str:
    """Every field once and at the same time: a page that says {{evidence}} is not expanded. A missing or extra input is a bug."""
    if set(inputs) != set(re.findall(r"\{\{(\w+)\}\}", template)):
        raise ValueError("提示的輸入多了或少了")
    return re.sub(r"\{\{(\w+)\}\}", lambda m: json.dumps(_masked(inputs[m[1]]), ensure_ascii=False, separators=(",", ":")), template)


def render(prompt_id: str, inputs: dict[str, Any]) -> tuple[str, str]:
    """(system, user text). For prompts that also have fields in the system part (action-decision)."""
    _, system, template = prompt(prompt_id)
    both = fill(system + "\0" + template, inputs).split("\0")         # a NUL in a value is escaped by JSON, so there is only this one
    return both[0], both[1]


def image(png: bytes) -> dict:
    """PNG, or JPEG by its first bytes. Too large is an error, not a silently smaller picture."""
    return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg" if png[:3] == b"\xff\xd8\xff" else "image/png", "data": base64.b64encode(png).decode()},
            "transformations": {"oversized_image": "error"}}


@dataclass
class Checked:
    """What the program makes of one reply. value None = nothing usable; problems = what the model is told."""
    value: Any = None
    problems: list[str] = field(default_factory=list)
    kept: int = 0               # how much of the reply survived the check, where that can differ (issues of the report)

    def better_than(self, other: Optional["Checked"]) -> bool:
        """A correction may throw away what was right the first time. Equal: the later one."""
        return other is None or (self.kept, -len(self.problems)) >= (other.kept, -len(other.problems))


@dataclass
class Asked:
    value: Any
    problems: list[str]             # left over: the caller has already dealt with them in `value`
    models: list[str]               # every model asked, in order of first use
    cost_usd: float
    content: list[dict] = field(default_factory=list)       # the reply `value` came from, as the API needs it back
    retries: int = 0


SHORT = {"outcome-judgment"}      # may be sent once more after a timeout; reports, plans, changed files and the closing PRD may not (converse)


def correction(problems: list[str]) -> dict:
    return {"role": "user", "content": "程式核對後，下列內容不符合要求：\n" + json.dumps(problems[:MAX_PROBLEMS], ensure_ascii=False)
            + "\n請修正後重新輸出完整結果。沒有根據的內容請移除，不要編造。"}


def ask(prompt_id: str, content: list[dict], schema: dict, check: Callable[[Any], Checked], *, agent: str, state: Optional[dict] = None,
        effort: str = "high", max_tokens: int = 16000, timeout: float = 180, check_budget: bool = True,
        follow_up: Optional[tuple[list[dict], list[str]]] = None, mock: Any = None, longest: int = LONGEST) -> Asked:
    """max_tokens: the whole reply, thinking included (the contract's maxTokens). longest: the room for one more try after a reply that was cut off.
    Cut off again → OutputCut at once: not a third time, and not on the next model. A cut-off reply is never used, not even in part.
    follow_up: (an earlier reply, what was wrong with it): start at the correction instead of the first question.
    An LLMError raised here says how many request retries there were in `.retries`. check() must not raise on odd content. The best reply so far is kept: when a later request fails, a usable one is not thrown away."""
    system = prompt(prompt_id)[1]
    original = [{"role": "user", "content": content}]
    best: Optional[Checked] = None
    models: list[str] = []
    kept: list[dict] = []
    cost, retries, messages = 0.0, 0, original
    steps = route(prompt_id)
    first = steps[0][1]
    failure: Optional[llm.LLMError] = None
    step = 0
    if follow_up:
        step, messages = 1, original + [{"role": "assistant", "content": follow_up[0]}, correction(follow_up[1])]
    while step < len(steps):
        tier, model = steps[step]
        step += 1
        escalated = model != first
        if escalated and model != steps[step - 2][1]:
            if tier == "strong" and not (llm.can_use("strong") and llm.time_for("strong", state)):
                break
            messages = original
        name = llm.MOCK_MODEL if llm.is_mock() else model
        if name not in models:
            models.append(name)
        try:
            reply = llm_tools.converse(messages, system=system, json_schema=schema, tier=tier, model=model, effort=effort, max_tokens=max_tokens, timeout=timeout,
                                       agent=agent, state=state, tag=prompt_id + (":escalated" if escalated else ""), cache=False, check_budget=check_budget,
                                       resend_timeout=prompt_id in SHORT,
                                       mock_reply=None if mock is None else {"stop_reason": "end_turn", "content": [{"type": "text", "text": json.dumps(mock, ensure_ascii=False)}]})
        except llm.LLMError as e:
            cost += getattr(e, "call_cost_usd", 0.0)
            retries += getattr(e, "call_retries", 0)
            e.retries, e.cost_usd = retries, cost
            failure = e
            if isinstance(e, OutputInvalid):
                if e.stop_reason == "max_tokens":
                    if max_tokens >= longest:
                        if best is not None:
                            break
                        raise
                    max_tokens, timeout = longest, max(timeout, LONG_TIMEOUT)
                    step -= 1                           # the same model once more: the room was too small, not the model
                messages = original                     # cut off or off-schema: there is no reply to correct
                continue
            if isinstance(e, (llm.ModelUnavailable, llm.RateLimited)):      # not after a timeout: the dearer model may take as long (PM 12/26)
                other = next((i for i in range(step, len(steps)) if steps[i][1] != model), None)
                if other is not None:
                    step = other
                    continue
            if best is not None:
                break
            raise
        cost, retries = cost + reply.cost_usd, retries + reply.retries
        try:
            result = check(json.loads(reply.text))
        except json.JSONDecodeError:
            result = Checked(problems=["回覆不是一份完整的 JSON"])
        if result.value is not None:
            if result.better_than(best):
                best, kept = result, reply.content
            if not result.problems:
                break
        failure = OutputInvalid("；".join(result.problems)[:500] or "回覆不能使用")
        failure.retries, failure.cost_usd = retries, cost
        messages = original + [{"role": "assistant", "content": reply.content}, correction(result.problems)]
    if best is None:
        raise failure or OutputInvalid("沒有可以使用的回覆")
    return Asked(best.value, best.problems, models, cost, kept, retries)
