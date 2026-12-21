"""FR-CORE-15：證據撤回——標待複核、阻擋受影響的匯出、留紀錄、未受影響的不誤擋。"""

import pytest

from insightdock.core.contracts import (
    DecisionType,
    Deliverable,
    DocType,
    ExportFormat,
    ExportOutcome,
    Issue,
    IssueOrigin,
    RequirementItem,
    ReviewFlag,
)
from insightdock.core.errors import (
    ExportBlocked,
    NotFound,
    ReferenceNotFound,
    StaleVersion,
)

from ..support import make_human_evidence, make_issue, make_prototype, make_round


@pytest.fixture
def world(env, two_projects):
    """兩組互不相干的資料：甲（證據 E1 → 問題 I1、決策 D1、交付 DL1）與乙（證據 E2 → 問題 I2、交付 DL2）。"""
    pid = two_projects["甲"]
    rnd = make_round(env, "alice", pid)
    anchor = make_issue(env, "alice", pid, key="anchor", round_ref=rnd)
    pv = make_prototype(env, "alice", pid)

    def chain(tag):
        ev = make_human_evidence(
            env, "alice", pid, key=f"ev-{tag}", round_ref=rnd, question_ref=anchor,
            content=f"觀察{tag}", prototype_version_ref=pv.ref,
        )
        issue, _ = env.core.objects.create_v1(
            "alice", Issue, pid, f"issue-{tag}", title=f"問題{tag}", origin=IssueOrigin.human,
            round_ref=rnd, prototype_version_ref=pv.ref, evidence_ids=[ev.ref],
        )
        decision, _ = env.core.decisions.record_decision(
            "alice", pid, DecisionType.adoption, pv.ref, "adopt", reason="達標",
            evidence_ids=[ev.ref], idempotency_key=f"dec-{tag}",
        )
        deliverable, _ = env.core.objects.create_v1(
            "alice", Deliverable, pid, f"dl-{tag}", doc_type=DocType.requirements,
            source_decision_ref=decision.ref, body=f"需求{tag}",
            requirements=[RequirementItem(item_id="R1", issue_ref=issue.ref)],
        )
        formal = env.core.requirements.mark_official(
            "alice", pid, deliverable.id, 1, "R1", [ev.ref], decision.ref
        )
        return {"ev": ev, "issue": issue, "decision": decision, "deliverable": formal}

    return {"pid": pid, "a": chain("A"), "b": chain("B"), "pv": pv}


def _export(env, pid, ref, key):
    return env.core.exports.request_export("alice", pid, ref, ExportFormat.markdown, key)


def test_withdraw_marks_the_evidence_and_flags_every_conclusion_citing_it(env, world):
    pid, a = world["pid"], world["a"]
    record, reused = env.core.retractions.withdraw("bob", pid, a["ev"].ref, "受測者撤回同意")
    assert reused is False and record.actor_id == "bob" and record.reason == "受測者撤回同意"
    assert record.at is not None and record.evidence_ref == a["ev"].ref
    ev = env.core.objects.get("alice", pid, a["ev"].id)
    assert (ev.version, ev.retracted) == (2, True)
    assert env.core.objects.get("alice", pid, a["ev"].id, 1).retracted is False  # 原版不動
    flagged = {r.id for r in record.affected_refs}
    assert flagged == {a["issue"].id, a["decision"].id, a["deliverable"].id}
    before = {a[k].id: a[k].version for k in ("issue", "decision", "deliverable")}
    for obj_id in flagged:
        latest = env.core.objects.get("alice", pid, obj_id)
        assert latest.review_flag == ReviewFlag.pending_review
        assert latest.version == before[obj_id] + 1  # 新增一個狀態版本
        assert env.core.objects.get("alice", pid, obj_id, before[obj_id]).review_flag == ReviewFlag.none


def test_unrelated_conclusions_are_not_flagged(env, world):
    pid = world["pid"]
    env.core.retractions.withdraw("alice", pid, world["a"]["ev"].ref)
    for key in ("issue", "decision", "deliverable"):
        untouched = env.core.objects.get("alice", pid, world["b"][key].id)
        assert untouched.review_flag == ReviewFlag.none and untouched.version == world["b"][key].version


def test_export_touching_a_retracted_evidence_is_blocked_and_recorded(env, world):
    pid, a, b = world["pid"], world["a"], world["b"]
    assert _export(env, pid, a["deliverable"].ref, "before")[0].outcome == ExportOutcome.success
    env.core.retractions.withdraw("alice", pid, a["ev"].ref)
    with pytest.raises(ExportBlocked) as exc:
        _export(env, pid, a["deliverable"].ref, "after")
    assert exc.value.code == "export_blocked_pending_review" and exc.value.param
    denied = [r for r in env.repo.list_exports(pid) if r.outcome == ExportOutcome.denied]
    assert [(r.reason, r.actor_id) for r in denied] == [("export_blocked_pending_review", "alice")]
    # 沿引用鏈也擋：只匯出被標待複核的決策，一樣不行
    with pytest.raises(ExportBlocked):
        _export(env, pid, a["decision"].ref, "decision")
    # (d) 未受影響的匯出不被誤擋
    assert _export(env, pid, b["deliverable"].ref, "other")[0].outcome == ExportOutcome.success
    assert _export(env, pid, world["pv"].ref, "proto")[0].outcome == ExportOutcome.success


def test_withdrawing_twice_is_idempotent_and_keeps_one_record(env, world):
    pid, a = world["pid"], world["a"]
    first, r1 = env.core.retractions.withdraw("alice", pid, a["ev"].ref)
    again, r2 = env.core.retractions.withdraw("bob", pid, a["ev"].ref)
    assert (r1, r2) == (False, True) and again == first
    assert len(env.core.retractions.list_retractions("alice", pid)) == 1
    assert env.core.objects.get("alice", pid, a["ev"].id).version == 2  # 沒有再多寫版本


def test_an_interrupted_withdrawal_is_completed_by_withdrawing_again(env, world):
    pid, a = world["pid"], world["a"]
    env.core.objects.system_version(pid, a["ev"].id, 1, retracted=True)  # 只做完第一步就中斷
    assert env.core.objects.get("alice", pid, a["issue"].id).review_flag == ReviewFlag.none
    record, _ = env.core.retractions.withdraw("alice", pid, a["ev"].ref)
    assert {r.id for r in record.affected_refs} == {a["issue"].id, a["decision"].id, a["deliverable"].id}
    assert env.core.objects.get("alice", pid, a["issue"].id).review_flag == ReviewFlag.pending_review


def test_withdraw_checks_membership_version_and_kind(env, world):
    pid, a = world["pid"], world["a"]
    with pytest.raises(NotFound):
        env.core.retractions.withdraw("carol", pid, a["ev"].ref)
    stale = a["ev"].ref.model_copy(update={"version": 5})
    with pytest.raises(StaleVersion):
        env.core.retractions.withdraw("alice", pid, stale)
    with pytest.raises(ReferenceNotFound):  # 不是證據
        env.core.retractions.withdraw("alice", pid, a["issue"].ref)
    assert env.core.retractions.list_retractions("alice", pid) == []  # 失敗不留紀錄


def test_cross_project_retraction_is_not_found(env, two_projects, world):
    other = make_prototype(env, "carol", two_projects["乙"], key="other")
    with pytest.raises(NotFound):
        env.core.retractions.withdraw("carol", world["pid"], world["a"]["ev"].ref)
    assert other is not None


def test_resolved_references_still_point_at_the_original_versions(env, world):
    """撤回是新增狀態版本：既有引用（含舊版 ref）照樣解得開，血緣不斷。"""
    pid, a = world["pid"], world["a"]
    env.core.retractions.withdraw("alice", pid, a["ev"].ref)
    trace = env.core.requirements.trace("bob", pid, a["deliverable"].ref, "R1")
    assert trace.broken == [] and [e.id for e in trace.evidence] == [a["ev"].id]


def test_withdrawing_evidence_cited_by_a_judgment_works_and_keeps_the_judge(env, two_projects):
    """工程開發2 回報：被 Judgment 引用的證據撤回會失敗（system_version 署名成 module:core 被契約擋下）。"""
    from insightdock.core.contracts import JudgedVerdict, Judgment

    pid = two_projects["甲"]
    rnd = make_round(env, "alice", pid)
    anchor = make_issue(env, "alice", pid, key="anchor", round_ref=rnd)
    ev = make_human_evidence(env, "alice", pid, key="ev", round_ref=rnd, question_ref=anchor)
    issue, _ = env.core.objects.create_v1(
        "alice", Issue, pid, "i", title="問題", origin=IssueOrigin.human, round_ref=rnd,
        evidence_ids=[ev.ref],
    )
    judgment, _ = env.core.objects.create_v1(
        "bob", Judgment, pid, "j", issue_ref=issue.ref, verdict=JudgedVerdict.supported,
        reason="多位受測者找不到入口", evidence_ids=[ev.ref],
    )
    record, _ = env.core.retractions.withdraw("alice", pid, ev.ref, "撤回同意")
    assert judgment.id in {r.id for r in record.affected_refs}
    flagged = env.core.objects.get("alice", pid, judgment.id)
    assert flagged.review_flag == ReviewFlag.pending_review and flagged.version == 2
    assert (flagged.created_by, flagged.created_at) == ("bob", judgment.created_at)  # 判定人沒被改掉
    assert flagged.judged_by == "bob"
    assert (flagged.verdict, flagged.reason) == (judgment.verdict, judgment.reason)  # 內容不變
    assert record.actor_id == "alice"  # 誰撤回的，看撤回紀錄
