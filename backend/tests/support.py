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
    rnd, _ = env.core.objects.create_v1(user, Round, project_id, key, round_no=1)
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
        result = env.core.gateway.complete(
            project_id=run.project_id, run_id=run.run_id,
            sensitivity=src.sensitivity, prompt=src.content,
        )
        out, _ = env.core.objects.create_v1_by_module(
            "onpr", Evidence, run.project_id, f"{run.run_id}:result",
            kind=EvidenceKind.ai_observation, content=result.text,
            question_or_task_ref=src.question_or_task_ref, round_ref=src.round_ref,
            consent_scope=src.consent_scope, reviewer_id=src.reviewer_id,
            prototype_version_ref=src.prototype_version_ref, sensitivity=src.sensitivity,
            analysis_mode=AnalysisMode(result.analysis_mode.value),
            analysis_source=f"gateway:{result.route.value}:{result.call_id}",
        )
        return [out.ref]

    return handle
