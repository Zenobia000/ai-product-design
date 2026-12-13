"""Human-in-the-loop：真人把關點的暫停、提示內容、回覆驗證與寫回 state。

把關點（GateKind）：expert_questionnaire、roadmap_decision、usability_test、
plan_selection、adoption_decision、launch_outcome。
"""
from typing import Any, Callable, Optional, get_args

from langgraph.types import interrupt
from pydantic import BaseModel

from ...pipeline.redact import redact
from .exceptions import InvalidSubmission
from .schemas import AdoptionChoice, RoadmapChoice
from .state import Update

def gate_id(kind: str, state: dict) -> str:
    """把關點編號，例如 roadmap_decision:2；迴圈中每一輪都不一樣。"""
    if kind in ("expert_questionnaire", "roadmap_decision"):
        number = state.get("discovery_round", 1)
    elif kind == "usability_test":
        number = sum(1 for r in state.get("test_rounds") or [] if r["kind"] == "usability")
    elif kind in ("plan_selection", "adoption_decision"):
        number = state.get("revision_round", 0)
    else:
        number = 1
    return f"{kind}:{number}"

def latest_verdict(state: dict) -> Optional[str]:
    """最近一次複測的結論（met／not_met／inconclusive），還沒複測回 None。"""
    retests = state.get("retests") or []
    return retests[-1]["verdict"] if retests else None

def gate_request(kind: str, state: dict) -> dict:
    """暫停時給前端看的內容：要問什麼、有哪些選項、相關資料。"""
    if kind == "expert_questionnaire":
        questions = (state.get("questionnaire") or {}).get("questions") or []
        return {"prompt": "請真人專家回覆以下問題", "options": [],
                "context": {"questions": questions,
                            "gaps": (state.get("questionnaire") or {}).get("gaps") or []}}
    if kind == "roadmap_decision":
        concept = state.get("concept") or {}
        return {"prompt": "要依這份產品概念與 roadmap 往下做嗎？請選擇並寫下理由",
                "options": list(get_args(RoadmapChoice)),
                "context": {"concept_version": concept.get("version"),
                            "evidence_matrix": concept.get("evidence_matrix")}}
    if kind == "usability_test":
        rnd = [r for r in state.get("test_rounds") or [] if r["kind"] == "usability"][-1]
        return {"prompt": (f"請用原型 {rnd['prototype_version']}、測試條件 {rnd['test_conditions_version']}"
                           " 進行真人易用性測試，完成後回填結果；測試條件有改請一併說明，會另存新版"),
                "options": [],
                "context": {**rnd, "observation_sheet": (state.get("test_plan") or {}).get("observation_sheet")}}
    if kind == "plan_selection":
        plans = state.get("plans") or []
        return {"prompt": "請選定一個改版方案並寫下理由", "options": [plan["id"] for plan in plans],
                "context": {"plans": plans}}
    if kind == "adoption_decision":
        verdict = latest_verdict(state)
        options = ["revise", "abandon"] if verdict == "not_met" else list(get_args(AdoptionChoice))
        return {"prompt": "複測完成，請決定是否採用這一版", "options": options,
                "context": {"verdict": verdict, "retest": (state.get("retests") or [None])[-1]}}
    return {"prompt": "上線後請回填成效與回饋，會連回這次的採用決策", "options": [], "context": {}}

def apply_gate(kind: str, gate: str, answer: dict, state: dict) -> Update:
    """把真人的回覆寫回 state，並留下一筆決策紀錄。"""
    payload, by, at = answer["payload"], answer["answered_by"], answer["answered_at"]
    decision: dict[str, Any] = {"gate_id": gate, "kind": kind, "decided_by": by, "decided_at": at,
                                "stage": state.get("stage", "discovery"),
                                "reason": payload.get("reason"), "version": None}
    update: Update = {"gates": {gate: {"kind": kind, "payload": payload,
                                       "answered_by": by, "answered_at": at}}}
    if kind == "expert_questionnaire":
        update["questionnaire_answer"] = payload["answer"]
        decision["decision"] = "answered"
    elif kind == "roadmap_decision":
        choice = payload["decision"]
        update["roadmap_decision"] = choice
        decision.update(decision=choice, version=(state.get("concept") or {}).get("version"))
        if choice in ("pivot", "gather_evidence"):
            update["discovery_round"] = state.get("discovery_round", 1) + 1
            if payload.get("new_question"):
                update["question"] = payload["new_question"]
    elif kind == "usability_test":
        rnd = [r for r in state.get("test_rounds") or [] if r["kind"] == "usability"][-1]
        conditions = state["test_conditions"][-1]
        version = conditions["version"]
        if payload.get("test_conditions_changes"):
            version = f"tc-{len(state['test_conditions']) + 1}"
            update["test_conditions"] = [{**conditions, "version": version, "based_on": conditions["version"],
                                          "changes": payload["test_conditions_changes"]}]
        update["usability_results"] = {"round_id": rnd["round_id"], "prototype_version": rnd["prototype_version"],
                                       "test_conditions_version": version, "sessions": payload["sessions"],
                                       "observations": payload["observations"]}
        decision.update(decision="submitted", version=rnd["prototype_version"])
    elif kind == "plan_selection":
        plan = next(p for p in state["plans"] if p["id"] == payload["plan_id"])
        update["selected_plan"] = {**plan, "reason": payload["reason"]}
        decision["decision"] = payload["plan_id"]
    elif kind == "adoption_decision":
        update["adoption"] = payload["decision"]
        decision.update(decision=payload["decision"], version=state["prototypes"][-1]["version"])
    else:  # launch_outcome
        adoption = [d for d in state.get("decisions") or [] if d["kind"] == "adoption_decision"]
        update.update(outcome={**payload, "recorded_at": at,
                               "linked_decision": adoption[-1]["gate_id"] if adoption else None},
                      stage="closed", closed_reason="completed")
        decision["decision"] = "recorded"
    update["decisions"] = [decision]
    return update

def gate_node(kind: str) -> Callable[[dict], Update]:
    """建立真人把關點的流程節點：在這裡暫停，等 API 送回答案後續跑。"""
    def node(state: dict) -> Update:
        gate = gate_id(kind, state)
        # 暫停點：resume 時 LangGraph 會從頭重跑這個節點，所以 interrupt 前不能有副作用
        answer = interrupt({"id": gate, "kind": kind, **gate_request(kind, state)})
        return apply_gate(kind, gate, answer, state)
    return node

def validate_submission(kind: str, payload: dict, state: dict) -> None:
    """檢查回覆和目前流程是否對得上；對不上丟 InvalidSubmission（422）。"""
    if kind == "plan_selection" and payload["plan_id"] not in {p["id"] for p in state.get("plans") or []}:
        raise InvalidSubmission("找不到這個方案，請從 pending_gate.options 選一個")
    if kind == "adoption_decision" and payload["decision"] == "adopt" and latest_verdict(state) == "not_met":
        raise InvalidSubmission("複測未達標，只能退回改版（revise）或不採用並產出決策報告（abandon）")

def mask_pii(text: str) -> str:
    """遮蔽個資後的文字。研究員、專家輸入的內容送進流程前都要先經過這裡。"""
    return redact(text)[0]

def clean_payload(body: BaseModel) -> dict:
    """送進流程前先遮蔽個資；比對重複送出也用遮蔽後的內容。"""
    payload = body.model_dump(exclude={"gate_id"})
    return {key: mask_pii(value) if isinstance(value, str) else value for key, value in payload.items()}
