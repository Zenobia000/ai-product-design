"""任務規劃：#0 依使用者的問題，拆解這一輪 0→1 要做哪些研究。"""
from .prompts import PLAN_SYSTEM
from .router import AgentContext
from .schemas import ALL_RESEARCH_KINDS

def plan_research(ctx: AgentContext) -> dict:
    """從痛點收集／情境推演／競品分析中挑出這一輪要做的研究。

    fake 模式或模型沒挑出合法項目時，三項都做。
    """
    decisions = ctx.state.get("decisions") or []
    reply = ctx.ask(PLAN_SYSTEM, {
        "question": ctx.state["question"],
        "allowed_tasks": list(ALL_RESEARCH_KINDS),
        "round": ctx.state.get("discovery_round", 1),
        "previous_decision": decisions[-1] if decisions else None,
    })
    if reply is None:
        return {"tasks": list(ALL_RESEARCH_KINDS), "reason": "示範資料：三項研究都做"}
    raw = reply.get("tasks")
    picked = [str(item) for item in raw] if isinstance(raw, list) else []
    tasks = [kind for kind in ALL_RESEARCH_KINDS if kind in picked] or list(ALL_RESEARCH_KINDS)
    return {"tasks": tasks, "reason": str(reply.get("reason", ""))[:500]}
