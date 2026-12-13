"""結果彙整：把下屬 Agent 的輸出寫回流程 state，並組出對外的 ResearchRun。

每個 Applier 的形狀是 ``(state, content, meta) -> Update``：
  - content：Agent（或研究員人工補上）的輸出 dict
  - meta：#0 派工時記下的 generator／model／route
"""
from dataclasses import dataclass
from typing import Callable, Optional, Union

from langgraph.types import StateSnapshot

from .schemas import (
    ALL_RESEARCH_KINDS, Decision, LockedRound, PendingGate, Prototype, ResearchRun, ResearchTask, TaskFailure,
    UsageSummary,
)
from .state import Applier, RunMeta, Update, current_step, derive_status, next_prototype_version, now

@dataclass(frozen=True)
class AgentNode:
    """流程圖上的一個派工節點：要派哪個任務，以及結果怎麼寫回 state。"""
    task: Union[str, Callable[[dict], Optional[str]]]   # 任務名稱，或依 state 決定（None＝這輪不做）
    apply: Applier

    def task_for(self, state: dict) -> Optional[str]:
        """這一輪實際要派的任務；None 代表跳過。"""
        return self.task(state) if callable(self.task) else self.task

# ---------------------- 0→1 找方向 ----------------------

def apply_plan(state: dict, content: dict, meta: dict) -> Update:
    kinds = [kind for kind in ALL_RESEARCH_KINDS if kind in (content.get("tasks") or [])]
    return {
        "stage": "discovery",
        "research_plan": {"round": state.get("discovery_round", 1), "tasks": kinds or list(ALL_RESEARCH_KINDS),
                          "reason": content.get("reason", ""), **meta},
        "research_tasks": [{"kind": kind, "assigned_to": "#1", "status": "pending"}
                           for kind in (kinds or ALL_RESEARCH_KINDS)],
    }

def apply_research(kind: str) -> Applier:
    def apply(state: dict, content: dict, meta: dict) -> Update:
        tasks = [dict(item) for item in state.get("research_tasks") or []]
        for item in tasks:
            if item["kind"] == kind:
                item.update(status="done", result=content.get("summary", ""), detail=content, **meta)
        return {"research_tasks": tasks}
    return apply

def apply_questionnaire(state: dict, content: dict, meta: dict) -> Update:
    return {"questionnaire": {"round": state.get("discovery_round", 1), **content, **meta}}

def apply_concept(state: dict, content: dict, meta: dict) -> Update:
    evidence = content.get("evidence") or []
    matrix = {stance: [item["id"] for item in evidence if item.get("stance") == stance]
              for stance in ("support", "oppose", "unknown")}
    return {"concept": {**content, **meta, "evidence_matrix": matrix,
                        "version": f"concept-r{state.get('discovery_round', 1)}"}}

# ---------------------- 1→100 做測試／做改版 ----------------------

def apply_prototype(source: str) -> Applier:
    def apply(state: dict, content: dict, meta: dict) -> Update:
        previous = state.get("prototypes") or []
        return {"prototypes": [{
            "version": next_prototype_version(state), "preview_url": content.get("preview_url"),
            "source": source, "notes": content.get("summary", ""), "created_at": now(),
            "based_on": previous[-1]["version"] if previous else None, **meta,
        }]}
    return apply


def apply_internal_test(state: dict, content: dict, meta: dict) -> Update:
    return {"internal_test": {"label": "AI 觀察", "optional": True, "issues": [], **content, **meta}}


def apply_test_plan(state: dict, content: dict, meta: dict) -> Update:
    """規劃測試，並鎖定這一輪的原型版本與測試條件版本。"""
    conditions = state.get("test_conditions") or []
    rounds = state.get("test_rounds") or []
    version = f"tc-{len(conditions) + 1}"
    return {
        "test_plan": {**content, **meta},
        "test_conditions": [{"version": version, **{k: v for k, v in content.items() if k != "manual"}}],
        "test_rounds": [{"round_id": f"round-{len(rounds) + 1}", "kind": "usability",
                         "prototype_version": state["prototypes"][-1]["version"],
                         "test_conditions_version": version, "locked_at": now()}],
    }


def apply_analysis(state: dict, content: dict, meta: dict) -> Update:
    return {"analysis_report": {**content, **meta}, "stage": "revision"}


def apply_plans(state: dict, content: dict, meta: dict) -> Update:
    plans = [{**plan, "difficulty": None} for plan in content.get("plans") or []]
    return {"plans": plans, "revision_round": state.get("revision_round", 0) + 1,
            "stage": "revision", "selected_plan": {}}


def apply_difficulty(state: dict, content: dict, meta: dict) -> Update:
    ratings = content.get("ratings") or {}
    return {"plans": [{**plan, "difficulty": ratings.get(plan["id"], "unknown")}
                      for plan in state.get("plans") or []]}


def apply_revise_ui(state: dict, content: dict, meta: dict) -> Update:
    return {"ui_revision": {**content, **meta,
                            "plan_id": (state.get("selected_plan") or {}).get("id")}}


def apply_retest(state: dict, content: dict, meta: dict) -> Update:
    """同條件複測：沿用最新的測試條件版本，測最新的原型。"""
    prototypes = state["prototypes"]
    conditions = state["test_conditions"][-1]["version"]
    rounds = state.get("test_rounds") or []
    new_version = prototypes[-1]["version"]
    return {
        "retests": [{"round_id": f"round-{len(rounds) + 1}",
                     "verdict": content.get("verdict", "inconclusive"),
                     "sample_size": content.get("sample_size", 0),
                     "limitations": content.get("limitations") or [],
                     "baseline_version": prototypes[-2]["version"] if len(prototypes) > 1 else None,
                     "new_version": new_version, "test_conditions_version": conditions,
                     "summary": content.get("summary", ""), **meta}],
        "test_rounds": [{"round_id": f"round-{len(rounds) + 1}", "kind": "retest",
                         "prototype_version": new_version, "test_conditions_version": conditions,
                         "locked_at": now()}],
    }


# ---------------------- 成果交付 ----------------------

def deliver_task(state: dict) -> str:
    """採用 → 結案報告＋PRD；不採用 → 決策報告。"""
    return "final_report" if state.get("adoption") == "adopt" else "decision_report"


def apply_deliver(state: dict, content: dict, meta: dict) -> Update:
    adopted = state.get("adoption") == "adopt"
    update: Update = {"deliverable": {"kind": deliver_task(state), **content, **meta,
                                      "prototype_version": state["prototypes"][-1]["version"]},
                      "stage": "delivered" if adopted else "closed"}
    if not adopted:
        update["closed_reason"] = "not_adopted"
    return update


# ---------------------- 人工處理 ----------------------

def manual_content(task: str, text: str, state: dict) -> dict:
    """研究員人工補上的結果，整理成和 Agent 輸出相同的形狀，讓流程能接著跑。"""
    base = {"summary": text, "manual": True}
    if task == "plan_research":
        return {**base, "tasks": list(ALL_RESEARCH_KINDS), "reason": text}
    if task == "questionnaire":
        return {**base, "gaps": [], "questions": [text]}
    if task == "concept":
        return {**base, "audience": "", "problem": state.get("question", ""), "hypotheses": [],
                "success_criteria": [], "roadmap": [], "evidence": []}
    if task == "plans":
        return {**base, "plans": [{"id": "plan-manual", "title": text[:60], "addresses": [],
                                   "evidence": [], "changes": text, "expected_improvement": ""}]}
    if task == "retest":
        return {**base, "verdict": "inconclusive", "sample_size": 0,
                "limitations": ["人工補上，未經同條件複測"]}
    return base


# ---------------------- 對外檢視 ----------------------

def build_run_view(run_id: str, meta: RunMeta, snapshot: StateSnapshot, *, running: bool,
                   failure: Optional[dict], pending: Optional[dict], usage: UsageSummary) -> ResearchRun:
    """把流程 state、執行狀態與用量彙整成 API 回傳的 ResearchRun。"""
    state = {**meta.initial, **snapshot.values}
    status = derive_status(running=running, failure=failure, pending=pending, values=snapshot.values,
                           next_nodes=snapshot.next, closed_reason=state.get("closed_reason"))
    return ResearchRun(
        id=run_id, question=state["question"], entry=state["entry"], data_level=state["data_level"],
        parent_run_id=state.get("parent_run_id"), stage=state["stage"], status=status,
        current_step=current_step(pending, failure, snapshot.next),
        pending_gate=PendingGate.model_validate(pending) if pending else None,
        failure=TaskFailure.model_validate(failure) if failure else None,
        discovery_round=state.get("discovery_round", 1), revision_round=state.get("revision_round", 0),
        research_tasks=[ResearchTask.model_validate(task) for task in state.get("research_tasks") or []],
        questionnaire=state.get("questionnaire"), concept=state.get("concept"),
        handoff=state.get("handoff"),
        prototypes=[Prototype.model_validate(p) for p in state.get("prototypes") or []],
        test_conditions=state.get("test_conditions") or [],
        test_rounds=[LockedRound.model_validate(r) for r in state.get("test_rounds") or []],
        internal_test=state.get("internal_test"), test_plan=state.get("test_plan"),
        usability_results=state.get("usability_results"), analysis_report=state.get("analysis_report"),
        plans=state.get("plans") or [], selected_plan=state.get("selected_plan") or None,
        ui_revision=state.get("ui_revision"), retests=state.get("retests") or [],
        deliverable=state.get("deliverable"), outcome=state.get("outcome"),
        decisions=[Decision.model_validate(d) for d in state.get("decisions") or []],
        usage=usage, created_at=meta.created_at,
    )
