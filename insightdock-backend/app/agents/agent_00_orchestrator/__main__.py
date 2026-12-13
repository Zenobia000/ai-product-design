"""示範整條流程（示範資料，不呼叫模型）。

請在 insightdock-backend 資料夾執行：
    python -m app.agents.agent_00_orchestrator
"""
from . import research_workflow
from .agent import ResearchWorkflow
from .schemas import (
    AdoptionDecisionSubmission, ExpertQuestionnaireSubmission, GateSubmission, LaunchOutcomeSubmission,
    PlanSelectionSubmission, ResearchRun, ResearchRunCreate, RoadmapDecisionSubmission, UsabilityTestSubmission,
)

def main() -> None:
    """用示範資料從 0→1 一路跑到上線後登錄成效，印出每一步的狀態。"""
    demo = ResearchWorkflow()
    user = "demo-researcher"

    def show(run: ResearchRun) -> None:
        waiting = run.pending_gate.kind if run.pending_gate else "-"
        print(f"[{run.stage:<9}] {run.status:<17} 等待：{waiting}")

    run = demo.start(ResearchRunCreate(question="如何讓初次使用者更快找到預約入口？"), user_id=user)
    show(run)
    steps: list[tuple[str, GateSubmission]] = [
        ("expert_questionnaire", ExpertQuestionnaireSubmission(answer="優先驗證手機上的首次預約")),
        ("roadmap_decision", RoadmapDecisionSubmission(decision="advance", reason="證據足夠")),
        ("usability_test", UsabilityTestSubmission(sessions=5, observations="5 位都找不到預約入口")),
        ("plan_selection", PlanSelectionSubmission(plan_id="plan-B", reason="改動小、影響大")),
        ("adoption_decision", AdoptionDecisionSubmission(decision="adopt", reason="複測達標")),
        ("launch_outcome", LaunchOutcomeSubmission(metrics="預約完成率 +15%", observation_period="2 週",
                                                   feedback_source="客服紀錄")),
    ]
    for kind, body in steps:
        run = demo.submit(run.id, kind, body, user_id=user)
        show(run)
    print("原型版本：", [p.version for p in run.prototypes])
    print("決策紀錄：", [(d.kind, d.decision) for d in run.decisions])
    print("模型呼叫：", len(run.usage.calls), "次，花費", run.usage.spent_usd, "美元")
    demo.close()
    research_workflow.close()

if __name__ == "__main__":
    main()
