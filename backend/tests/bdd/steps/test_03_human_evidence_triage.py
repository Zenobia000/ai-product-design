"""03-human-evidence-triage.feature：TRIA-1 綁定三個 Scenario。

- 登錄可回查的真人證據（FR-TRIA-01~04）
- 對候選問題做判定（Outline，三組 Examples；FR-TRIA-05~07）
- 沒有真人觀察不可作真人判定（FR-TRIA-09，依 PM 決定提前到 TRIA-1）
「新增 AI 未找到的問題」屬 TRIA-2，本輪不綁。
"""

import pytest
from pytest_bdd import given, parsers, scenario, then, when

from insightdock.core.contracts import PrototypeVersion, Round, TestPlan
from insightdock.modules.tria.errors import HumanEvidenceRequired
from insightdock.modules.tria.seed import seed_candidate_issues
from insightdock.modules.tria.service import TriaService

FEATURE = "03-human-evidence-triage.feature"
VERDICTS = {"支持": "supported", "反駁": "refuted", "證據不足": "insufficient"}


@scenario(FEATURE, "登錄可回查的真人證據")
def test_register_traceable_human_evidence():
    pass


@scenario(FEATURE, "對候選問題做判定")
def test_judge_candidate_issue():
    pass


@scenario(FEATURE, "沒有真人觀察不可作真人判定")
def test_no_human_observation_cannot_support():
    pass


@pytest.fixture
def triage(env):
    return TriaService(env.core.objects, env.core.access)


@given("專案已有候選問題清單")
def _issues(env, two_projects, ctx):
    pid = two_projects["甲"]
    pv, _ = env.core.objects.create_v1(
        "alice", PrototypeVersion, pid, "pv", label="v3", url="https://demo.example/subscribe"
    )
    rnd, _ = env.core.objects.create_v1("alice", Round, pid, "round-1", round_no=1)
    plan, _ = env.core.objects.create_v1(
        "alice", TestPlan, pid, "plan-1", research_question="新手能否在 30 秒內找到入口？"
    )
    issues = seed_candidate_issues(env.core.objects, pid, pv.ref)
    ctx.update(
        pid=pid, prototype=pv, round=rnd, plan=plan, issues={i.title: i for i in issues}, seq=0
    )


@given("研究員已確認參與者的同意或授權範圍")
def _consent(ctx):
    ctx["consent_scope"] = "已簽署同意書"


def _register(triage, ctx, issue, with_version=True):
    ctx["seq"] += 1
    fields = {
        "content": "受測者在方案頁找了 30 秒才看到年繳入口",
        "question_or_task_ref": ctx["plan"].ref.model_dump(),  # 限定為 TestPlan（D9）
        "round_ref": ctx["round"].ref.model_dump(),
        "consent_scope": ctx["consent_scope"],
        "reviewer_id": "reviewer_1",
    }
    if with_version:
        fields["prototype_version_ref"] = ctx["prototype"].ref.model_dump()
    evidence, _ = triage.register_evidence("alice", ctx["pid"], fields, f"ev-{ctx['seq']}")
    return evidence


# ---- 登錄可回查的真人證據 ----
@when("研究員登錄一筆真人觀察")
def _register_one(triage, ctx):
    ctx["evidence"] = _register(triage, ctx, ctx["issues"]["找不到入口"])


@then("該證據可回查研究問題或任務、測試輪次、同意或授權範圍與審核人")
def _traceable(triage, ctx):
    seen = triage.get_evidence("bob", ctx["pid"], ctx["evidence"].id)  # 同專案他人也能回查
    lineage = triage.lineage("bob", ctx["pid"], seen)
    assert lineage["question_or_task_ref"]["research_question"].startswith("新手能否")
    assert lineage["round_ref"]["id"] == ctx["round"].id
    assert seen.consent_scope == "已簽署同意書" and seen.reviewer_id == "reviewer_1"
    assert seen.usable is True


@then("若有產品版本，證據記錄對應版本")
def _has_version(ctx):
    assert ctx["evidence"].prototype_version_ref == ctx["prototype"].ref


# ---- 對候選問題做判定 ----
@given(parsers.parse('候選問題 "{title}" 已有相關真人觀察'))
def _issue_with_human_evidence(triage, ctx, title):
    issue = ctx["issues"][title]
    evidence = _register(triage, ctx, issue)
    triage.link_evidence(
        "alice", ctx["pid"], issue.id, evidence.ref.model_dump(), issue.version
    )
    ctx.update(title=title, issue=issue, evidence=evidence)


@when(parsers.parse('研究員判定為 "{verdict}" 並填寫理由'))
def _judge(triage, ctx, verdict):
    ctx["reason"] = f"P1、P2 的觀察{verdict}此問題"
    ctx["judgment"], _ = triage.judge(
        "alice", ctx["pid"], ctx["issue"].id,
        {
            "verdict": VERDICTS[verdict],
            "reason": ctx["reason"],
            "evidence_ids": [ctx["evidence"].ref.model_dump()],
        },
        "judge-1",
    )


@then(parsers.parse('問題的狀態顯示 "{verdict}"'))
def _status_shown(triage, ctx, verdict):
    view = triage.get_issue("bob", ctx["pid"], ctx["issue"].id)
    assert view.verdict.value == VERDICTS[verdict]


@then("理由被保存")
def _reason_saved(triage, ctx):
    view = triage.get_issue("bob", ctx["pid"], ctx["issue"].id)
    assert view.latest_judgment.reason == ctx["reason"]
    assert view.latest_judgment.judged_by == "alice"  # 判定人與時間（FR-TRIA-07）


# ---- 沒有真人觀察不可作真人判定 ----
@given("某候選問題只有 AI 觀察、沒有真人觀察")
def _only_ai(ctx):
    issue = ctx["issues"]["找不到入口"]
    assert issue.origin.value == "ai_observation" and not issue.evidence_ids
    ctx["issue"] = issue


@when("研究員嘗試判定為「支持」")
def _try_support(triage, ctx):
    try:
        triage.judge(
            "alice", ctx["pid"], ctx["issue"].id,
            {"verdict": "supported", "reason": "我覺得支持"}, "judge-blocked",
        )
        ctx["blocked"] = None
    except HumanEvidenceRequired as exc:
        ctx["blocked"] = exc


@then("系統提示需先連結可回查的真人觀察")
def _prompt(triage, ctx):
    assert ctx["blocked"] is not None, "判定不應被寫入"
    assert "真人觀察" in ctx["blocked"].message
    # 沒有寫入判定，問題狀態維持原樣
    assert triage.list_judgments("bob", ctx["pid"], ctx["issue"].id) == []
    assert triage.get_issue("bob", ctx["pid"], ctx["issue"].id).verdict.value == "none"
