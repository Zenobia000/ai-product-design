"""#1／#2／#3 的示範實作（假資料，不呼叫模型）。

這些只是佔位，讓 #0 的流程能從頭跑到尾。完成自己的 Agent 後，
在 registry.AGENT_HANDLERS 換成自己的函式即可，#0 的流程、路由與預算控管不用改。
"""
from .router import AgentContext
from .schemas import TASKS
from .state import next_prototype_version

# ---------------------- #1 研究（0→1） ----------------------

def mock_pain_points(ctx: AgentContext) -> dict:
    return {"summary": "使用者可能難以找到下一步操作。",
            "items": [{"pain": "找不到下一步操作", "mentions": 3, "source": "示範資料（社群匯入）"}],
            "evidence_type": "market_data"}

def mock_scenarios(ctx: AgentContext) -> dict:
    return {"summary": "新手在第一次操作時，可能需要更多提示。",
            "personas": [{"name": "第一次使用的新手", "finding": "需要逐步提示"}],
            "evidence_type": "ai_simulation"}

def mock_competitors(ctx: AgentContext) -> dict:
    return {"summary": "可比較引導步驟較少的替代方案。",
            "comparison": [{"name": "競品 A（示範）", "strength": "引導步驟少", "weakness": "功能較少"}],
            "evidence_type": "market_data"}

def mock_questionnaire(ctx: AgentContext) -> dict:
    return {"gaps": ["AI 無法判斷哪個情境最常發生"],
            "questions": ["根據目前的研究，哪個使用情境應優先驗證？請說明理由。"]}

def mock_concept(ctx: AgentContext) -> dict:
    state = ctx.state
    evidence = []
    for task in state.get("research_tasks") or []:
        if task.get("status") != "done":
            continue
        evidence.append({
            "id": f"ev-{len(evidence) + 1}", "claim": task.get("result") or "",
            "type": "ai_simulation" if task["kind"] == "scenario_simulation" else "market_data",
            "stance": "support", "source": f"#1 {TASKS[task['kind']].label}",
        })
    answer = state.get("questionnaire_answer")
    if answer:
        evidence.append({"id": f"ev-{len(evidence) + 1}", "claim": answer,
                         "type": "human_observation", "stance": "unknown", "source": "專家問卷"})
    return {
        "summary": f"針對「{state['question']}」設計一個簡化操作引導的原型。",
        "audience": "第一次使用產品的新手",
        "problem": state["question"],
        "hypotheses": ["減少引導步驟能提高首次完成率"],
        "success_criteria": ["新手首次任務成功率 ≥ 80%"],
        "roadmap": [
            {"step": "定義成功條件", "verification": "和 PM 確認指標"},
            {"step": "製作低擬真原型", "verification": "5 位新手走查"},
            {"step": "安排真人驗證", "verification": "易用性測試＋SUS"},
        ],
        "evidence": evidence,
        "expert_input": answer,
    }

# ---------------------- 1→100 做測試 ----------------------

def mock_demo(ctx: AgentContext) -> dict:
    version = next_prototype_version(ctx.state)
    return {"summary": "示範：用假資料（mock API）串起完整流程",
            "preview_url": f"mock://{ctx.run_id}/prototype/{version}", "mock_api": True}

def mock_internal_test(ctx: AgentContext) -> dict:
    return {"summary": "AI 內測找到 2 個顯眼問題", "label": "AI 觀察",
            "issues": [{"title": "首頁入口不明顯", "severity": "high"},
                       {"title": "表單欄位說明不足", "severity": "medium"}]}

def mock_test_plan(ctx: AgentContext) -> dict:
    issues = (ctx.state.get("internal_test") or {}).get("issues") or []
    return {"summary": "3 個任務、5 位新手",
            "tasks": ["從首頁完成第一次預約"],
            "success_path": ["首頁", "預約入口", "選時段", "送出"],
            "rating_scale": "SEQ 1–7",
            "sample_criteria": "第一次使用的新手 5 位",
            "success_criteria": "任務成功率 ≥ 80%",
            "retest_threshold": "成功率比前一版高 20 個百分點",
            "observation_sheet": [issue["title"] for issue in issues]}

def mock_analysis(ctx: AgentContext) -> dict:
    state = ctx.state
    observations = (state.get("usability_results") or {}).get("observations", "")
    ai_issues = (state.get("internal_test") or {}).get("issues") or []
    return {"summary": "介面整體清楚，但首次預約入口不容易發現。",
            "strengths": ["視覺層級清楚"],
            "issues": [{"title": issue["title"], "severity": issue["severity"], "count": 1,
                        "category": "導覽", "quote": observations[:80]} for issue in ai_issues],
            "similarity": {"ai_issue_count": len(ai_issues), "confirmed_by_humans": None,
                           "note": "示範資料：真人確認率需由 #1 比對逐字稿後計算（目標 ≥ 70%）"},
            "recommendations": ["把預約入口移到首頁第一屏"]}

# ---------------------- 1→100 做改版 ----------------------

def mock_plans(ctx: AgentContext) -> dict:
    issues = [issue["title"] for issue in (ctx.state.get("analysis_report") or {}).get("issues") or []]
    return {"summary": "3 個改版方案", "plans": [
        {"id": "plan-A", "title": "強化首頁入口", "addresses": issues[:1], "evidence": ["分析報告"],
         "changes": "首頁加上明顯的預約按鈕", "expected_improvement": "首次找到入口的時間減半"},
        {"id": "plan-B", "title": "精簡引導步驟", "addresses": issues, "evidence": ["分析報告"],
         "changes": "預約流程從 4 步改成 2 步", "expected_improvement": "任務成功率提高"},
        {"id": "plan-C", "title": "加入首次操作提示", "addresses": issues[1:], "evidence": ["分析報告"],
         "changes": "第一次進入時顯示提示", "expected_improvement": "減少卡關"},
    ]}

def mock_difficulty(ctx: AgentContext) -> dict:
    return {"summary": "依改動範圍粗估", "ratings": {"plan-A": "low", "plan-B": "medium", "plan-C": "low"}}

def mock_revise_ui(ctx: AgentContext) -> dict:
    plan = ctx.state.get("selected_plan") or {}
    return {"summary": f"依「{plan.get('title', '選定方案')}」修改介面",
            "changes": [plan.get("changes", "")], "figma": None}

def mock_html_prototype(ctx: AgentContext) -> dict:
    version = next_prototype_version(ctx.state)
    return {"summary": "依修改後的介面產出可點 HTML 原型",
            "preview_url": f"mock://{ctx.run_id}/prototype/{version}"}

def mock_retest(ctx: AgentContext) -> dict:
    sessions = (ctx.state.get("usability_results") or {}).get("sessions", 0)
    return {"summary": "示範：新版達到成功條件", "verdict": "met", "sample_size": sessions,
            "limitations": ["示範資料，未實際複測"]}

# ---------------------- 成果交付 ----------------------

def mock_final_report(ctx: AgentContext) -> dict:
    plan = ctx.state.get("selected_plan") or {}
    return {"summary": f"採用「{plan.get('title', '選定方案')}」，複測達標。",
            "sections": ["做得好的地方", "問題與原因", "改了什麼", "複測結果"],
            "prd": [{"id": "REQ-1", "text": plan.get("changes", ""),
                     "evidence": [ctx.state.get("concept", {}).get("version")],
                     "acceptance": "任務成功率 ≥ 80%"}]}

def mock_decision_report(ctx: AgentContext) -> dict:
    return {"summary": "不採用本輪改版，保留結果與限制供下一輪參考。",
            "limitations": ["示範資料"]}
