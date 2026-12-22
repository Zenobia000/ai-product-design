"""CMPR 測試的共用場景：1→100 專案、事前標準、REDS 核可的複測版本、兩輪與真人證據。"""

from __future__ import annotations

from dataclasses import dataclass, field

from insightdock.core.contracts import Ref, RoundResult, TestPlan
from insightdock.core.contracts.project import ProjectPath, Round
from insightdock.modules.cmpr.service import ComparisonDraft, ComparisonService
from insightdock.modules.reds.service import NewPrototype, RedsService, Submission
from insightdock.modules.tria.service import TriaService

from .conftest import Env
from .support import make_complete_plan, make_prototype, make_supported_issue

Counts = tuple[int, int, int]  # (有效樣本, 完成數, 有效嘗試數)


@dataclass
class CmprWorld:
    pid: str
    plan: TestPlan
    retest_plan: TestPlan
    baseline_round: Round
    retest_round: Round
    cmpr: ComparisonService
    reds: RedsService
    tria: TriaService
    extra: dict = field(default_factory=dict)

    def draft(
        self, baseline: Counts = (5, 2, 5), retest: Counts = (5, 4, 5), observation: str | None = "v2 入口更好找"
    ) -> ComparisonDraft:
        return ComparisonDraft(
            baseline_round_ref=self.baseline_round.ref,
            retest_round_ref=self.retest_round.ref,
            rounds=[
                RoundResult(
                    round_ref=self.baseline_round.ref, valid_samples=baseline[0],
                    completed=baseline[1], valid_attempts=baseline[2],
                ),
                RoundResult(
                    round_ref=self.retest_round.ref, valid_samples=retest[0],
                    completed=retest[1], valid_attempts=retest[2],
                ),
            ],
            observation=observation,
        )


def make_cmpr_world(
    env: Env,
    *,
    approve: bool = True,
    retest_plan_changes: dict | None = None,
    baseline_plan_complete: bool = True,
) -> CmprWorld:
    """alice＝設計師／研究員，bob＝PM。`approve=False` 時複測版本尚未核可。"""
    core = env.core
    proj, _ = core.projects.create_project(
        "alice", "專案丙", ProjectPath.one_to_hundred, "proj-cmpr"
    )
    core.projects.add_member("alice", proj.id, "bob")
    pid = proj.id
    base = make_prototype(env, "alice", pid, key="base")
    if baseline_plan_complete:
        plan = make_complete_plan(env, "alice", pid, base)
    else:
        plan, _ = core.objects.create_v1(
            "alice", TestPlan, pid, "plan", target_segment="新手", research_question="找得到入口嗎"
        )
    retest_plan = (
        core.objects.new_version("alice", pid, plan.id, 1, **retest_plan_changes)
        if retest_plan_changes
        else plan
    )
    tria = TriaService(core.objects, core.access)
    reds = RedsService(core.objects, core.access, core.decisions, tria)
    issue, _ = make_supported_issue(env, "alice", pid, base)
    view, _ = reds.submit(
        "alice", pid, issue.id,
        Submission(
            change_summary="把年繳方案入口放到首頁", expected_improvement="完成率提高",
            new_prototype=NewPrototype(label="v2", url="https://demo.example/v2"),
        ),
        "proposal",
    )
    if approve:
        reds.decide("bob", pid, view.proposal.id, "approved", idempotency_key="approve")
    baseline_round, _ = core.rounds.create_round(
        "alice", pid, 2, prototype_version_ref=base.ref, test_plan_ref=plan.ref,
        idempotency_key="round-v1",
    )
    retest_round, _ = core.rounds.create_round(
        "alice", pid, 3, prototype_version_ref=view.proposal.new_prototype_version_ref,
        test_plan_ref=retest_plan.ref, idempotency_key="round-v2",
    )
    for rnd, key in ((baseline_round, "ev-v1"), (retest_round, "ev-v2")):
        tria.register_evidence(
            "alice", pid,
            {
                "content": f"受測者在第 {rnd.round_no} 輪的觀察",
                "question_or_task_ref": plan.ref.model_dump(),
                "round_ref": rnd.ref.model_dump(),
                "consent_scope": "已簽署同意書", "reviewer_id": "reviewer_1",
            },
            key,
        )
    return CmprWorld(
        pid=pid, plan=plan, retest_plan=retest_plan, baseline_round=baseline_round,
        retest_round=retest_round, cmpr=ComparisonService(
            core.objects, core.access, core.decisions, reds, tria
        ),
        reds=reds, tria=tria, extra={"proposal": view, "base": base},
    )


def ref_dict(ref: Ref) -> dict:
    return {"id": ref.id, "version": ref.version}
