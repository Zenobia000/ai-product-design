"""04-redesign-proposal-approval.feature：REDS-1 綁定「設計師提交改版方案」「PM 核可複測版本」。

用真正的 RedesignProposal 與 REDS service（CORE-2 的 test_04_redesign_proposal_approval.py
以 PrototypeVersion 代替方案驗決策紀錄，其中「PM 核可複測版本」與這裡重複，見回報）。
未綁：「設計師編輯 AI 草擬的建議」（REDS-2）、「修改已核可版本須重審」（REDS-3）。
"""

import pytest
from pytest_bdd import given, scenario, then, when

from insightdock.core.contracts import PrototypeVersion
from insightdock.modules.reds.service import NewPrototype, RedsService, Submission
from insightdock.modules.tria.service import TriaService

from ...support import make_prototype, make_supported_issue

FEATURE = "04-redesign-proposal-approval.feature"


@scenario(FEATURE, "設計師提交改版方案")
def test_designer_submits_a_redesign_proposal():
    pass


@scenario(FEATURE, "PM 核可複測版本")
def test_pm_approves_the_retest_version_of_a_real_proposal():
    pass


@pytest.fixture
def reds(env):
    tria = TriaService(env.core.objects, env.core.access)
    return RedsService(env.core.objects, env.core.access, env.core.decisions, tria)


SUBMISSION = Submission(
    change_summary="把年繳方案入口放到首頁",
    expected_improvement="任務完成率提高",
    new_prototype=NewPrototype(label="v4", url="https://demo.example/subscribe-v4"),
)


@given("已有判定為「支持」的問題與其證據")
def _supported_issue(env, two_projects, ctx):
    pid = two_projects["甲"]
    base = make_prototype(env, "alice", pid, key="base")
    issue, evidence = make_supported_issue(env, "alice", pid, base)
    ctx.update(pid=pid, issue=issue, evidence=evidence)


@when("設計師提交改版方案")
def _submit(reds, ctx):
    ctx["view"], _ = reds.submit("alice", ctx["pid"], ctx["issue"].id, SUBMISSION, "submit-1")


@then("方案列出對應問題、證據、改動內容、預期改善與新版原型")
def _proposal_lists_everything(env, ctx):
    p = ctx["view"].proposal
    assert p.issue_ref == ctx["issue"].ref
    assert p.evidence_ids == [ctx["evidence"].ref]
    assert p.change_summary == SUBMISSION.change_summary
    assert p.expected_improvement == SUBMISSION.expected_improvement
    proto = env.core.objects.resolve_as(
        "bob", ctx["pid"], p.new_prototype_version_ref, PrototypeVersion
    )
    assert proto.url == SUBMISSION.new_prototype.url


@then("方案進入待 PM 核可狀態")
def _pending(ctx):
    assert ctx["view"].status.value == "pending_approval"
    assert ctx["view"].retest_ready is False  # 核可前不可進入複測（FR-REDS-03）


@given("改版方案待核可")
def _proposal_pending(reds, env, two_projects, ctx):
    _supported_issue(env, two_projects, ctx)
    _submit(reds, ctx)
    assert ctx["view"].status.value == "pending_approval"


@when("PM 核可該方案")
def _approve(reds, ctx):
    ctx["approved"] = reds.decide(
        "bob", ctx["pid"], ctx["view"].proposal.id, "approved", idempotency_key="pm-approval"
    )


@then("該版本成為可進入複測的版本")
def _retest_ready(ctx):
    assert ctx["approved"].status.value == "approved" and ctx["approved"].retest_ready is True


@then("核可者與時間被記錄")
def _who_and_when(ctx):
    d = ctx["approved"].decision
    assert d.decided_by == "bob" and d.decided_at is not None
    assert d.target_ref == ctx["view"].proposal.ref and d.outcome == "approved"
