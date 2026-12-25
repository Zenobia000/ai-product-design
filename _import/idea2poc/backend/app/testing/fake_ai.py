"""假 AI：不呼叫模型、結果固定，讓流程與畫面不必等真的實作。內容沿用虛構的圖書館預約網站。"""
from __future__ import annotations

import os

from .. import usage
from ..iteration import stubs as iteration_stubs
from . import ai, stubs


def personas(i: ai.PersonasIn) -> ai.PersonasOut:
    known = {p.get("id"): p for p in i.debate_personas}
    out = []
    for p in stubs.personas():
        src = p.source_persona_id if p.source_persona_id in known else None
        out.append(p.model_copy(update={"source_persona_id": src, **({"name": known[src]["name"]} if src and known[src].get("name") else {})}))
    return ai.PersonasOut(models=["fake"], personas=out, assumptions=["假設使用者都有借書證"])


def plan(i: ai.PlanIn) -> ai.PlanOut:
    known = {a.get("id") for a in i.product.acceptance_criteria}
    return ai.PlanOut(models=["fake"], tasks=[t.model_copy(update={"acceptance_refs": [a for a in t.acceptance_refs if a in known]}) for t in stubs.tasks()])


def decide(i: ai.DecideIn) -> ai.DecideOut:
    """先看畫面，再說做完了。對接執行器時可用環境變數多點一下（IDEA2POC_FAKE_CLICK=1）、每次記一筆假花費（IDEA2POC_FAKE_USD=0.5）。"""
    usd = float(os.environ.get("IDEA2POC_FAKE_USD") or 0)
    if usd:
        usage.record_usage("fake", 0, 0, usd)
    seen = ((i.tool_result or {}).get("observation") or {}).get("elements") or []
    button = next((e for e in seen if e["enabled"] and e["role"] in ("button", "link", "clickable")), None) if i.turn == 2 and os.environ.get("IDEA2POC_FAKE_CLICK") == "1" else None
    call = ({"name": "wait_and_observe", "input": {"reason": "先看看畫面"}} if i.turn == 1 else
            {"name": "click", "input": {"elementId": button["elementId"], "x": None, "y": None, "clickCount": 1, "reason": "點第一個可以按的"}} if button else
            {"name": "finish_task", "input": {"claim": "completed", "explanation": "畫面上已經看到結果"}})
    sent = {"role": "user", "content": [{"type": "text", "text": f"第 {i.turn} 次"}] + ([{"type": "image_ref", "id": i.screenshot.id}] if i.screenshot else [])}
    return ai.DecideOut(tool_call=call, append=[sent, {"role": "assistant", "content": [{"type": "tool_use", "id": f"fake-{i.turn}", **call}]}], model=i.model or "fake", models=[i.model or "fake"], model_turns=1)


def judge(i: ai.JudgeIn) -> ai.JudgeOut:
    """有畫面文字就算符合，並引用原文；沒有就是無法確認。"""
    seen = next((e for e in reversed(i.input["evidence"]) if e["visibleText"].strip()), None)
    quote = seen["visibleText"].strip().splitlines()[0][:80] if seen else None
    return ai.JudgeOut(models=["fake"], judgment={"blockedReason": None, "blockedRationale": None, "blockedEvidenceIds": [], "criteria": [
        {"criterionId": c["criterionId"], "verdict": "met" if seen else "uncertain", "rationale": "假 AI 的固定判定", "quote": quote,
         "evidenceIds": [seen["evidenceId"]] if seen else []} for c in i.input["success_criteria"]]})


def analyze(i: ai.AnalyzeIn) -> ai.AnalyzeOut:
    """沒完成的嘗試合成一個問題；都完成就沒有問題。"""
    bad = [a for a in i.attempts if a.get("outcome") == "not_completed"]
    acts = [x for x in i.actions if x["attemptId"] in {a["attemptId"] for a in bad}]
    shots = list(dict.fromkeys(x["beforeEvidenceId"] for x in acts))[:5]
    issues = [{"severity": "major", "title": "找不到入口", "observedFact": f"{len(bad)} 次嘗試沒有完成任務", "impact": "任務沒有完成", "possibleCause": None,
               "affectedAttemptIds": list(dict.fromkeys(x["attemptId"] for x in acts)), "relatedActionIds": [x["actionId"] for x in acts][:5],
               "reproductionSteps": [{"text": "照紀錄操作", "actionId": acts[0]["actionId"]}], "evidenceIds": shots, "recommendation": "把入口放在首頁"}] if acts else []
    return ai.AnalyzeOut(models=["fake"], analysis={"issues": issues, "observations": []})


def proposals(i: ai.ProposalsIn) -> ai.ProposalsOut:
    ids = [i.issues[0]["id"]]
    return ai.ProposalsOut(models=["fake"], proposals=[p.model_copy(update={"changes": [c.model_copy(update={"issue_ids": ids}) for c in p.changes]})
                                      for p in iteration_stubs.proposals().proposals])


def edits(i: ai.EditsIn) -> ai.EditsOut:
    """在每個項目的第一個網頁標題後面加上「（已修改）」。"""
    page = next(f for f in i.source_files if "</title>" in f["content"])
    old = page["content"][page["content"].index("<title>"):page["content"].index("</title>") + len("</title>")]
    return ai.EditsOut(models=["fake"], edits=[{"planItemId": i.plan_items[0]["planItemId"], "path": page["path"], "oldText": old, "newText": old.replace("</title>", "（已修改）</title>")}])


def closing_prd(i: ai.ClosingIn) -> ai.ClosingOut:
    d = iteration_stubs.closing_prd()
    run = (i.run or {}).get("run_id")
    return ai.ClosingOut(models=["fake"], title=i.product.title, sections=d.sections,
                         requirements=[r.model_copy(update={"version": i.final_version, "run_id": run, "evidence_ids": [], "source": "ai_test" if run else "ai_inference"}) for r in d.requirements])
