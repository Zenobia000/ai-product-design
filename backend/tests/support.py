"""測試用的消費者替身：代替 PREC／ONPR 的任務處理器與資料建立。

CORE 沒有自己的 Feature，BDD 取自各模組 Scenario（SRS 00-CORE §1.5 註記），
CORE 階段以替身消費者驗同一組 Then 斷言。
"""

from __future__ import annotations

from insightdock.core.contracts import (
    AnalysisMode,
    Evidence,
    EvidenceKind,
    Issue,
    IssueOrigin,
    Ref,
    Round,
    Sensitivity,
)
from insightdock.core.runs import RunContext

from .conftest import Env


def make_round(env: Env, user: str, project_id: str, key: str = "round-1") -> Ref:
    """輪次號碼在同專案內不得重複（DB 約束 uq_round_no），所以依現有輪次數往後編。"""
    again = env.core.objects.existing_by_key(user, Round, project_id, key)
    if again is not None:  # 同一個 key 重複呼叫＝同一個輪次
        return again.ref
    taken = len(env.repo.list_latest(project_id, "round"))
    rnd, _ = env.core.objects.create_v1(user, Round, project_id, key, round_no=taken + 1)
    return rnd.ref


def make_issue(
    env: Env, user: str, project_id: str, key: str = "issue-1", round_ref: Ref | None = None
) -> Ref:
    """origin=human 的問題必須有 round_ref（ADR-004 A.4）；未給時建立一個輪次。"""
    if round_ref is None:
        round_ref = make_round(env, user, project_id, key=f"{key}-round")
    issue, _ = env.core.objects.create_v1(
        user, Issue, project_id, key, title="找不到入口", origin=IssueOrigin.human,
        round_ref=round_ref,
    )
    return issue.ref


def make_human_evidence(
    env: Env,
    user: str,
    project_id: str,
    *,
    key: str,
    round_ref: Ref,
    question_ref: Ref,
    sensitivity: Sensitivity = Sensitivity.unknown,
    content: str = "受測者在首頁找了 30 秒才看到入口",
    prototype_version_ref: Ref | None = None,
) -> Evidence:
    ev, _ = env.core.objects.create_v1(
        user, Evidence, project_id, key,
        kind=EvidenceKind.human_observation, content=content,
        question_or_task_ref=question_ref, round_ref=round_ref,
        consent_scope="已簽署同意書", reviewer_id="reviewer_1",
        prototype_version_ref=prototype_version_ref, sensitivity=sensitivity,
    )
    return ev


def onprem_analysis_handler(env: Env):
    """替身處理器：讀輸入證據 → 經模型閘道分析一次 → 寫一筆帶血緣的結果證據。"""

    def handle(ctx: RunContext) -> list[Ref]:
        run = ctx.run
        src = env.repo.get(run.project_id, run.input_refs[0].id, run.input_refs[0].version)
        assert isinstance(src, Evidence)
        # 被中斷後重跑：該節點已有結果就直接沿用，不再呼叫一次模型（節點層冪等）
        done = env.core.objects.node_result(
            "onpr", Evidence, run.project_id, via_run=run.run_id, node_id="result"
        )
        if done is not None:
            return [done.ref]
        result = env.core.gateway.complete(
            project_id=run.project_id, run_id=run.run_id,
            sensitivity=src.sensitivity, prompt=src.content,
        )
        out, _ = env.core.objects.create_v1_by_module(
            "onpr", Evidence, run.project_id, via_run=run.run_id, node_id="result",
            kind=EvidenceKind.ai_observation, content=result.text,
            question_or_task_ref=src.question_or_task_ref, round_ref=src.round_ref,
            consent_scope=src.consent_scope, reviewer_id="無此項",  # AI 結果沒有審核人
            prototype_version_ref=src.prototype_version_ref, sensitivity=src.sensitivity,
            analysis_mode=AnalysisMode(result.analysis_mode.value),
            analysis_source=f"gateway:{result.route.value}:{result.call_id}",
        )
        return [out.ref]

    return handle


# ---- CORE-2 helpers ----
from insightdock.core.contracts import (  # noqa: E402
    DecisionType,
    Deliverable,
    DocType,
    JudgedVerdict,
    Judgment,
    PrototypeVersion,
    RequirementItem,
    TestPlan,
)


def make_prototype(env: Env, user: str, project_id: str, key: str = "pv", url: str = "https://demo.example/v1") -> PrototypeVersion:
    pv, _ = env.core.objects.create_v1(
        user, PrototypeVersion, project_id, key, label="v1", url=url
    )
    return pv


def make_complete_plan(env: Env, user: str, project_id: str, prototype: PrototypeVersion, key: str = "plan") -> TestPlan:
    plan, _ = env.core.objects.create_v1(
        user, TestPlan, project_id, key, target_segment="新手", research_question="找得到入口嗎",
        prototype_version_ref=prototype.ref, core_tasks=["註冊"], sample_criteria="5 人",
        success_criteria="成功率 80%", retest_threshold="低於 60%", completeness="complete",
    )
    return plan


def make_supported_issue(env: Env, user: str, project_id: str, prototype: PrototypeVersion):
    """被判定為「支持」的問題與其真人證據（Issue 帶原型版本；判定存成 Judgment，Issue 不存 verdict）。"""
    rnd = make_round(env, user, project_id)
    placeholder = make_issue(env, user, project_id, key="issue-seed", round_ref=rnd)
    ev = make_human_evidence(
        env, user, project_id, key="ev-supported", round_ref=rnd, question_ref=placeholder,
        prototype_version_ref=prototype.ref,
    )
    issue, _ = env.core.objects.create_v1(
        user, Issue, project_id, "issue-supported", title="找不到入口",
        origin=IssueOrigin.human, round_ref=rnd, prototype_version_ref=prototype.ref,
        evidence_ids=[ev.ref],
    )
    env.core.objects.create_v1(
        user, Judgment, project_id, "judgment-supported", issue_ref=issue.ref,
        verdict=JudgedVerdict.supported, reason="多位受測者找不到入口", evidence_ids=[ev.ref],
    )
    return issue, ev


def make_adoption(env: Env, user: str, project_id: str, target: Ref, evidence: Ref, key: str = "adopt"):
    decision, _ = env.core.decisions.record_decision(
        user, project_id, DecisionType.adoption, target, "adopt",
        reason="複測達標", evidence_ids=[evidence], idempotency_key=key,
    )
    return decision


def make_requirements_deliverable(env: Env, user: str, project_id: str, issue: Ref, decision: Ref, item_ids=("R1", "R2"), key: str = "deliv") -> Deliverable:
    d, _ = env.core.objects.create_v1(
        user, Deliverable, project_id, key, doc_type=DocType.requirements,
        source_decision_ref=decision, body="需求草稿",
        requirements=[RequirementItem(item_id=i, issue_ref=issue) for i in item_ids],
    )
    return d
