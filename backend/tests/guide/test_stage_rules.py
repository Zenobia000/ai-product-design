"""階段規則（純函式）：兩條路徑各自的階段、完成判準、目前階段、下一步清單（FR-GUIDE-01～04）。"""

from dataclasses import replace

import pytest

from insightdock.core.contracts import ProjectPath
from insightdock.modules.guide.stage import STAGES, Snapshot, compute_stage

Z2O, O2H = ProjectPath.zero_to_one, ProjectPath.one_to_hundred


def labels(result):
    return [s.label for s in result.stages]


def test_each_path_shows_only_its_own_stages_in_prd_order():
    assert labels(compute_stage(Snapshot(path=Z2O))) == ["研究設定", "證據判定", "方向決策", "交接"]
    assert labels(compute_stage(Snapshot(path=O2H))) == [
        "測試計畫", "AI 預檢", "證據判定", "改版方案", "複測對照", "交付",
    ]
    assert len(STAGES[Z2O]) == 4 and len(STAGES[O2H]) == 6


@pytest.mark.parametrize("path", [Z2O, O2H])
def test_exactly_one_stage_is_current_until_everything_is_done(path):
    r = compute_stage(Snapshot(path=path))
    assert [s.status for s in r.stages].count("current") == 1
    assert r.current_stage == next(s.key for s in r.stages if s.status == "current")
    assert all(s.status == "upcoming" for s in r.stages[1:])


# 1→100：逐一補齊完成判準，目前階段依序前進
O2H_STEPS = [
    ("plan", {"plan_exists": True, "plan_complete": True}, "precheck"),
    ("precheck", {"precheck_started": True}, "triage"),
    ("triage", {"issues_total": 3, "issues_judged": 1, "supported_issues": 1, "human_evidence": 2}, "redesign"),
    ("redesign", {"proposals_approved": 1}, "compare"),
    ("compare", {"comparison_exists": True, "comparison_decided": True}, "deliver"),
    ("deliver", {"deliverable_exists": True, "deliverable_exported": True}, None),
]


def test_one_to_hundred_current_stage_advances_as_each_criterion_is_met():
    snap = Snapshot(path=O2H)
    assert compute_stage(snap).current_stage == "plan"
    for done_key, changes, expected_current in O2H_STEPS:
        snap = replace(snap, **changes)
        r = compute_stage(snap)
        assert r.current_stage == expected_current, done_key
        status = {s.key: s.status for s in r.stages}
        assert status[done_key] == "done"
    assert all(s.status == "done" for s in r.stages) and r.next_actions == []  # 全部完成


Z2O_STEPS = [
    ("kickoff", {"kickoff_exists": True, "kickoff_ready": True}, "triage"),
    ("triage", {"issues_total": 2, "issues_judged": 1}, "direction"),
    ("direction", {"direction_decided": True}, "handoff"),
    ("handoff", {"handoff_opened": True}, None),
]


def test_zero_to_one_current_stage_advances_as_each_criterion_is_met():
    snap = Snapshot(path=Z2O)
    assert compute_stage(snap).current_stage == "kickoff"
    for done_key, changes, expected_current in Z2O_STEPS:
        snap = replace(snap, **changes)
        assert compute_stage(snap).current_stage == expected_current, done_key


def test_result_is_a_pure_function_of_the_snapshot():
    snap = Snapshot(path=O2H, plan_exists=True, plan_complete=True)
    assert compute_stage(snap) == compute_stage(replace(snap))


def test_a_later_stage_cannot_pull_the_current_stage_forward():
    """目前階段＝第一個未完成的階段：後面的做完了也不會跳過前面沒做完的。"""
    snap = Snapshot(path=O2H, proposals_approved=1, comparison_decided=True)
    assert compute_stage(snap).current_stage == "plan"


# ---- 下一步清單 ----
def test_waiting_for_pm_approval_names_who_and_what_and_only_links_to_the_page():
    snap = Snapshot(
        path=O2H, plan_complete=True, plan_exists=True, precheck_started=True, issues_total=3,
        issues_judged=1, supported_issues=1, human_evidence=2, proposals_pending=1,
    )
    r = compute_stage(snap)
    assert r.current_stage == "redesign"
    assert r.waiting_for == {"who": "PM", "what": "核可改版方案"}
    (action,) = r.next_actions
    assert (action.action_id, action.route) == ("act-redesign-approve", "redesign")
    assert "改版方案" in r.summary and "待核可" in r.summary


def test_no_action_writes_a_judgment_approval_or_decision():
    """判定、核可、決策只以「前往某頁」出現：每個動作都有 route，沒有任何寫入型的動作。"""
    states = [
        Snapshot(path=O2H, plan_complete=True, plan_exists=True, precheck_started=True, issues_total=2, human_evidence=1),
        Snapshot(path=O2H, plan_complete=True, plan_exists=True, precheck_started=True, issues_judged=1, issues_total=1, supported_issues=1, human_evidence=1, proposals_pending=1),
        Snapshot(path=O2H, plan_complete=True, plan_exists=True, precheck_started=True, issues_judged=1, issues_total=1, human_evidence=1, proposals_approved=1, comparison_exists=True),
        Snapshot(path=Z2O, kickoff_exists=True, kickoff_ready=True, issues_total=1, issues_judged=1),
    ]
    for snap in states:
        for a in compute_stage(snap).next_actions:
            assert a.route and a.action_id.startswith("act-")
            assert a.label.startswith(("前往", "登錄", "補齊", "建立", "提交", "啟動", "記錄", "產生", "匯出", "確認", "回到", "交接"))


def test_triage_actions_report_how_many_issues_are_unjudged():
    snap = Snapshot(path=O2H, plan_complete=True, plan_exists=True, precheck_started=True, issues_total=3, issues_judged=0, human_evidence=1)
    (a,) = compute_stage(snap).next_actions
    assert a.action_id == "act-triage-judge" and "3 個候選問題未判定" in a.detail


def test_plan_stage_says_how_many_fields_are_missing():
    r = compute_stage(Snapshot(path=O2H, plan_exists=True, plan_missing=2))
    assert r.next_actions[0].action_id == "act-plan-complete" and "2 欄" in r.next_actions[0].detail
    assert compute_stage(Snapshot(path=O2H)).next_actions[0].action_id == "act-plan-create"


def test_redesign_without_a_supported_issue_points_back_to_triage():
    snap = Snapshot(path=O2H, plan_complete=True, plan_exists=True, precheck_started=True, issues_total=1, issues_judged=1, human_evidence=1)
    (a,) = compute_stage(snap).next_actions
    assert (a.action_id, a.route) == ("act-triage-judge", "evidence")
    assert "支持" in a.detail


def test_kickoff_actions_follow_the_setup_state():
    assert compute_stage(Snapshot(path=Z2O)).next_actions[0].action_id == "act-kickoff-create"
    gaps = compute_stage(Snapshot(path=Z2O, kickoff_exists=True, kickoff_gaps=3)).next_actions[0]
    assert gaps.action_id == "act-kickoff-fill" and "3 項" in gaps.detail
    confirm = compute_stage(Snapshot(path=Z2O, kickoff_exists=True)).next_actions[0]
    assert confirm.action_id == "act-kickoff-confirm"


def test_a_stage_whose_screen_is_not_built_has_no_entry_and_says_so():
    snap = Snapshot(path=Z2O, kickoff_exists=True, kickoff_ready=True, issues_total=1, issues_judged=1, direction_decided=True)
    r = compute_stage(snap)
    assert r.current_stage == "handoff"
    handoff = next(s for s in r.stages if s.key == "handoff")
    if not handoff.available:  # HNDF 還沒做：不給導向不存在頁面的入口
        assert r.next_actions == [] and r.waiting_for is None and "尚未開放" in r.summary
