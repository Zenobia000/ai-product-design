"""#0 調度 Agent 的 API（研究任務 /api/research-runs）。

只 import #0 自己的套件 app/agents/agent_00_orchestrator，不碰 #1／#2／#3 的模型，
所以 #0 和其他模型可以各自修改、各自測試。實際邏輯都在 agent_00_orchestrator，
這裡只負責檢查權限、轉交，以及把錯誤轉成 HTTP 狀態碼。
"""
from fastapi import APIRouter, Depends, HTTPException

from ..agents import agent_00_orchestrator
from ..auth import require_roles
from ..schemas import User

router = APIRouter(prefix="/api", tags=["#0 調度 Agent"])

_RUNS = "/research-runs"
_agent0 = agent_00_orchestrator


def _run_call(fn, *args, **kwargs) -> agent_00_orchestrator.ResearchRun:
    """把 #0 的錯誤轉成 HTTP 狀態碼。每次都從模組讀 research_workflow，測試才能替換。"""
    try:
        return fn(_agent0.research_workflow, *args, **kwargs)
    except _agent0.RunNotFound as exc:
        raise HTTPException(404, "找不到這筆研究任務") from exc
    except _agent0.RunConflict as exc:
        raise HTTPException(409, str(exc)) from exc
    except _agent0.InvalidSubmission as exc:
        raise HTTPException(422, str(exc)) from exc


def _gate(kind: str):
    def call(workflow, run_id, body, user_id):
        return workflow.submit(run_id, kind, body, user_id=user_id)
    return call


@router.post(_RUNS, response_model=_agent0.ResearchRun, status_code=201)
def start_research_run(body: _agent0.ResearchRunCreate,
                       user: User = Depends(require_roles("researcher"))):
    """開案並派工：0→1 跑到專家問卷暫停；從既有產品開案則跑到真人易用性測試暫停。"""
    return _run_call(lambda wf: wf.start(body, user_id=user.id))


@router.get(_RUNS + "/{run_id}", response_model=_agent0.ResearchRun)
def get_research_run(run_id: str, user: User = Depends(require_roles("researcher"))):
    """查看進度、目前節點、等待中的把關點、失敗原因、用量與預算。"""
    return _run_call(lambda wf: wf.get(run_id, user_id=user.id))


@router.post(_RUNS + "/{run_id}/questionnaire", response_model=_agent0.ResearchRun)
def submit_expert_questionnaire(run_id: str, body: _agent0.ExpertQuestionnaireSubmission,
                                user: User = Depends(require_roles("researcher"))):
    """真人把關點 #4：專家問卷。同一份答案重送時，回傳這筆任務的結果。"""
    return _run_call(_gate("expert_questionnaire"), run_id, body, user.id)


@router.post(_RUNS + "/{run_id}/roadmap-decision", response_model=_agent0.ResearchRun)
def submit_roadmap_decision(run_id: str, body: _agent0.RoadmapDecisionSubmission,
                            user: User = Depends(require_roles("researcher"))):
    """真人把關點 #6：決定 roadmap 做不做（推進／轉向／補證／停止＋理由）。"""
    return _run_call(_gate("roadmap_decision"), run_id, body, user.id)


@router.post(_RUNS + "/{run_id}/usability-test", response_model=_agent0.ResearchRun)
def submit_usability_test(run_id: str, body: _agent0.UsabilityTestSubmission,
                          user: User = Depends(require_roles("researcher"))):
    """回填真人易用性測試結果；測試條件有改會另存新版。"""
    return _run_call(_gate("usability_test"), run_id, body, user.id)


@router.post(_RUNS + "/{run_id}/plan-selection", response_model=_agent0.ResearchRun)
def submit_plan_selection(run_id: str, body: _agent0.PlanSelectionSubmission,
                          user: User = Depends(require_roles("researcher"))):
    """真人把關點 #11：選定改版方案。"""
    return _run_call(_gate("plan_selection"), run_id, body, user.id)


@router.post(_RUNS + "/{run_id}/adoption-decision", response_model=_agent0.ResearchRun)
def submit_adoption_decision(run_id: str, body: _agent0.AdoptionDecisionSubmission,
                             user: User = Depends(require_roles("researcher"))):
    """複測後的採用決策：採用→結案報告＋PRD；退回改版；不採用→決策報告。"""
    return _run_call(_gate("adoption_decision"), run_id, body, user.id)


@router.post(_RUNS + "/{run_id}/outcome", response_model=_agent0.ResearchRun)
def submit_launch_outcome(run_id: str, body: _agent0.LaunchOutcomeSubmission,
                          user: User = Depends(require_roles("researcher"))):
    """上線後登錄成效與回饋，連回採用決策。"""
    return _run_call(_gate("launch_outcome"), run_id, body, user.id)


@router.post(_RUNS + "/{run_id}/retry", response_model=_agent0.ResearchRun)
def retry_research_run(run_id: str, user: User = Depends(require_roles("researcher"))):
    """從失敗的節點重跑（地端失敗不會改送雲端）。"""
    return _run_call(lambda wf: wf.retry(run_id, user_id=user.id))


@router.post(_RUNS + "/{run_id}/manual-result", response_model=_agent0.ResearchRun)
def submit_manual_result(run_id: str, body: _agent0.ManualResultSubmission,
                         user: User = Depends(require_roles("researcher"))):
    """人工處理：研究員補上失敗那一步的結果，流程接著往下跑。"""
    return _run_call(lambda wf: wf.submit_manual(run_id, body.result, user_id=user.id))


@router.put(_RUNS + "/{run_id}/budget", response_model=_agent0.ResearchRun)
def update_research_budget(run_id: str, body: _agent0.BudgetUpdate,
                           user: User = Depends(require_roles("researcher"))):
    """調整專案預算；被預算擋下的任務調高後可以重試。"""
    return _run_call(lambda wf: wf.set_budget(run_id, body.budget_usd, user_id=user.id))
