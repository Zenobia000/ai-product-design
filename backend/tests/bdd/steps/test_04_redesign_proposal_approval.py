"""04-redesign-proposal-approval.feature：CORE-2 只綁「修改已核可版本須重審」（核可與舊版核可不適用新版是 core 的契約）。

「PM 核可複測版本」由 REDS-1 用真正的 RedesignProposal 綁定（feat/reds-1），這裡不重複綁。

RedesignProposal 契約與提交流程屬 REDS，CORE-2 尚未建；這裡以 PrototypeVersion（新版原型）
代替「待核可的方案」，驗 CORE 的決策紀錄與舊版核可阻擋（FR-CORE-06、07）。
未綁：「設計師提交改版方案」「設計師編輯 AI 草擬的建議」屬 REDS。
"""

import pytest
from pytest_bdd import given, scenario, then, when

from insightdock.core.contracts import DecisionType
from insightdock.core.errors import StaleVersion

from ...support import make_prototype, make_supported_issue

FEATURE = "04-redesign-proposal-approval.feature"


@scenario(FEATURE, "修改已核可版本須重審")
def test_editing_an_approved_version_needs_reapproval():
    pass


@given("已有判定為「支持」的問題與其證據")
def _supported_issue(env, two_projects, ctx):
    pid = two_projects["甲"]
    base = make_prototype(env, "alice", pid, key="base")
    issue, evidence = make_supported_issue(env, "alice", pid, base)
    ctx.update(pid=pid, issue=issue, evidence=evidence)


def _pending_proposal(env, ctx):
    ctx["proposal"] = make_prototype(
        env, "alice", ctx["pid"], key="redesign", url="https://demo.example/redesign"
    )
    assert not env.core.decisions.approval_state("bob", ctx["pid"], ctx["proposal"].ref).approved


def _pm_approves(env, ctx):
    ctx["decision"], _ = env.core.decisions.record_decision(
        "bob", ctx["pid"], DecisionType.approval, ctx["proposal"].ref, "approved",
        idempotency_key="pm-approval",
    )


@given("方案已被核可")
def _already_approved(env, ctx):
    _pending_proposal(env, ctx)
    _pm_approves(env, ctx)


@when("設計師修改該方案的原型")
def _designer_edits(env, ctx):
    ctx["old_ref"] = ctx["proposal"].ref
    ctx["new_proposal"] = env.core.objects.new_version(
        "alice", ctx["pid"], ctx["proposal"].id, 1, url="https://demo.example/redesign-v2"
    )


@then("新版本需要 PM 重新核可")
def _needs_reapproval(env, ctx):
    assert not env.core.decisions.approval_state(
        "bob", ctx["pid"], ctx["new_proposal"].ref
    ).approved


@then("舊版的核可不適用於新版")
def _old_approval_does_not_apply(env, ctx):
    with pytest.raises(StaleVersion):  # 對舊版再核可被拒
        env.core.decisions.record_decision(
            "bob", ctx["pid"], DecisionType.approval, ctx["old_ref"], "approved",
            idempotency_key="stale-try",
        )
    old = env.core.decisions.approval_state("bob", ctx["pid"], ctx["old_ref"])
    assert old.approved  # 舊版核可紀錄仍可查
    assert old.decision_ref != env.core.decisions.approval_state(
        "bob", ctx["pid"], ctx["new_proposal"].ref
    ).decision_ref
