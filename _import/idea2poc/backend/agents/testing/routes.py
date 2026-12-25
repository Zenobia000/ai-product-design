"""Which model each 1→100 step asks, in order (user decision 2026-12-25: operating and judging on Haiku, the report on Sonnet; never Opus).

An entry is a tier of common/llm.py ("default", "strong") or a model name. More than one entry: the next is asked when the reply fails the program's check.
Change a step without code: LLM_ROUTE_<STEP>, e.g. LLM_ROUTE_OUTCOME_JUDGMENT="default,default,strong"."""
from __future__ import annotations

import os

from ..common import llm

HAIKU, SONNET = "anthropic/claude-haiku-5-5", "anthropic/claude-sonnet-5-6"
ESCALATE = ("default", "default", "strong")
ROUTES = {
    "action-decision": (HAIKU,),                        # one model per attempt, or the attempts cannot be compared
    "outcome-judgment": (HAIKU, HAIKU),                 # named, not "default": LLM_MODEL_DEFAULT is there for the other steps
    "issue-analysis": (SONNET, SONNET),                 # no cheaper model behind it: when Sonnet is not available the analysis fails and can be run again
}


def _is_haiku(model: str) -> bool:
    return "haiku" in model.lower()


def check() -> None:
    """Called when the backend starts: operating and judging only ever use Haiku."""
    for step in ("action-decision", "outcome-judgment"):
        other = next((m for _, m in route(step) if not _is_haiku(m)), None)
        if other:
            raise llm.BadModelSetting(f"設定錯誤：操作與判定只能用 Haiku，LLM_ROUTE_{step.upper().replace('-', '_')} 不能用 {other}")


def route(prompt_id: str) -> list[tuple[str, str]]:
    """[(tier, model)]. "strong" is left out when it is not set to a model of its own; if nothing is left, that is a wrong setting, never a quiet downgrade."""
    name = "LLM_ROUTE_" + prompt_id.upper().replace("-", "_")
    entries = [x.strip() for x in os.getenv(name, "").split(",") if x.strip()] or list(ROUTES.get(prompt_id, ESCALATE))
    out = []
    for entry in entries:
        if "/" in entry:
            out.append(("default" if _is_haiku(entry) else "strong", llm._allowed(entry)))
        elif entry not in ("default", "strong"):
            raise llm.BadModelSetting(f"設定錯誤：{name} 只能填 default、strong 或模型名稱，不能是 {entry}")
        elif entry == "default" or llm._strong_differs("default"):
            out.append((entry, llm.model_for(entry)))
    if not out:
        raise llm.BadModelSetting(f"設定錯誤：{name} 要用 strong，但沒有設定 LLM_MODEL_STRONG")
    return out
