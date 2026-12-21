"""階段與下一步的規則（純函式，不做 I/O、不用模型、不存結果）。FR-GUIDE-01～04。

階段名稱用 PRD US-012；完成判準沿用 ADR-010 §2.4（SRS 06-GUIDE §3.2）。
目前階段＝第一個未完成的階段；下一步＝該階段尚缺的動作清單。
模型在 guide 模式只能從這份清單挑選（`action_id`），label 與 route 由這裡決定。
"""

from __future__ import annotations

import importlib.util
from collections.abc import Callable
from dataclasses import dataclass, field

from insightdock.core.contracts import ProjectPath

# 階段 key → 擁有該階段畫面的模組。模組的 service 還沒有，畫面就還沒開放（標「尚未開放」）。
STAGE_MODULE = {
    "kickoff": "kick", "plan": "plan", "precheck": "prec", "triage": "tria",
    "redesign": "reds", "compare": "cmpr", "deliver": "dlvr", "direction": "dirc",
    "handoff": "hndf",
}


def stage_available(key: str) -> bool:
    return importlib.util.find_spec(f"insightdock.modules.{STAGE_MODULE[key]}.service") is not None


@dataclass(frozen=True)
class Snapshot:
    """從專案現況讀出來的事實（由 service 組，規則只看這個）。"""

    path: ProjectPath
    # 0→1
    kickoff_exists: bool = False
    kickoff_gaps: int = 0
    kickoff_ready: bool = False
    direction_decided: bool = False
    handoff_opened: bool = False
    # 1→100
    plan_exists: bool = False
    plan_complete: bool = False
    plan_missing: int = 0
    precheck_started: bool = False
    # 兩條路徑共用
    issues_total: int = 0
    issues_judged: int = 0
    supported_issues: int = 0
    human_evidence: int = 0
    proposals_pending: int = 0
    proposals_approved: int = 0
    comparison_exists: bool = False
    comparison_decided: bool = False
    deliverable_exists: bool = False
    deliverable_exported: bool = False


@dataclass(frozen=True)
class Action:
    action_id: str
    label: str
    route: str
    detail: str
    who: str  # 誰該做（demo 不分角色，只是說明用語）
    what: str


@dataclass(frozen=True)
class StageDef:
    key: str
    label: str
    route: str
    done: Callable[[Snapshot], bool]
    actions: Callable[[Snapshot], list[Action]]
    summary: Callable[[Snapshot], str] = field(default=lambda s: "")


def _triage_actions(s: Snapshot) -> list[Action]:
    acts: list[Action] = []
    if s.human_evidence == 0:
        acts.append(Action(
            "act-triage-evidence", "登錄真人觀察", "evidence",
            "還沒有真人觀察；判定要有可回查的真人證據", "研究員", "登錄真人觀察",
        ))
    unjudged = s.issues_total - s.issues_judged
    if unjudged > 0:
        acts.append(Action(
            "act-triage-judge", "前往判定候選問題", "evidence",
            f"還有 {unjudged} 個候選問題未判定", "研究員", "判定候選問題",
        ))
    if not acts:
        acts.append(Action(
            "act-triage-judge", "前往判定區", "evidence",
            "至少要有一個候選問題完成判定", "研究員", "判定候選問題",
        ))
    return acts


def _kickoff_actions(s: Snapshot) -> list[Action]:
    if not s.kickoff_exists:
        return [Action("act-kickoff-create", "建立研究設定", "kickoff",
                       "還沒有研究設定", "研究員", "登錄研究設定")]
    if s.kickoff_gaps > 0:
        return [Action("act-kickoff-fill", "補齊研究設定", "kickoff",
                       f"研究設定還缺 {s.kickoff_gaps} 項", "研究員", "補齊研究設定")]
    return [Action("act-kickoff-confirm", "確認判定條件", "kickoff",
                   "研究設定已齊備，等研究員確認判定條件", "研究員", "確認判定條件")]


def _redesign_actions(s: Snapshot) -> list[Action]:
    if s.proposals_pending > 0:
        return [Action("act-redesign-approve", "前往核可改版方案", "redesign",
                       f"有 {s.proposals_pending} 份改版方案待核可", "PM", "核可改版方案")]
    if s.supported_issues > 0:
        return [Action("act-redesign-submit", "提交改版方案", "redesign",
                       "有判定為「支持」的問題，可以針對它提交改版方案", "設計師", "提交改版方案")]
    return [Action("act-triage-judge", "回到證據判定", "evidence",
                   "還沒有判定為「支持」的問題，不能提交改版方案", "研究員", "判定候選問題")]


def _compare_actions(s: Snapshot) -> list[Action]:
    if not s.comparison_exists:
        return [Action("act-compare-run", "記錄複測並比較", "compare",
                       "改版方案已核可，下一步是複測並和第 1 輪比較", "研究員", "記錄複測並比較")]
    return [Action("act-adoption", "前往採用決策", "adoption",
                   "比較已完成，等 PM 記錄採用決策", "PM", "記錄採用決策")]


def _deliver_actions(s: Snapshot) -> list[Action]:
    if not s.deliverable_exists:
        return [Action("act-deliver-generate", "產生交付物", "deliverables",
                       "採用決策已記錄，可以產生主管摘要、決策報告與需求草稿", "PM", "產生交付物")]
    return [Action("act-deliver-export", "匯出交付物", "deliverables",
                   "交付物已產生，審核後匯出", "PM", "審核並匯出交付物")]


STAGES: dict[ProjectPath, list[StageDef]] = {
    ProjectPath.zero_to_one: [
        StageDef("kickoff", "研究設定", "kickoff", lambda s: s.kickoff_ready, _kickoff_actions),
        StageDef("triage", "證據判定", "evidence", lambda s: s.issues_judged >= 1, _triage_actions),
        StageDef(
            "direction", "方向決策", "direction", lambda s: s.direction_decided,
            lambda s: [Action("act-direction", "前往方向決策", "direction",
                              "證據已判定，等 PM 做方向決策（推進／轉向／補證／停止）", "PM", "做方向決策")],
        ),
        StageDef(
            "handoff", "交接", "handoff", lambda s: s.handoff_opened,
            lambda s: [Action("act-handoff", "前往交接", "handoff",
                              "方向決策為推進後，把研究帶進 1→100", "PM", "開啟 1→100 專案")],
        ),
    ],
    ProjectPath.one_to_hundred: [
        StageDef(
            "plan", "測試計畫", "plan", lambda s: s.plan_complete,
            lambda s: (
                [Action("act-plan-create", "建立測試計畫", "plan",
                        "還沒有測試計畫（七欄）", "研究員", "登錄測試計畫")]
                if not s.plan_exists else
                [Action("act-plan-complete", "補齊測試計畫", "plan",
                        f"測試計畫還缺 {s.plan_missing} 欄", "研究員", "補齊測試計畫")]
            ),
        ),
        StageDef(
            "precheck", "AI 預檢", "precheck", lambda s: s.precheck_started,
            lambda s: [Action("act-precheck-run", "啟動 AI 預檢", "precheck",
                              "AI 預檢可以先列出候選問題；也可以略過，直接做人工測試", "研究員", "啟動 AI 預檢")],
        ),
        StageDef("triage", "證據判定", "evidence", lambda s: s.issues_judged >= 1, _triage_actions),
        StageDef("redesign", "改版方案", "redesign", lambda s: s.proposals_approved >= 1, _redesign_actions),
        StageDef("compare", "複測對照", "compare", lambda s: s.comparison_decided, _compare_actions),
        StageDef("deliver", "交付", "deliverables", lambda s: s.deliverable_exported, _deliver_actions),
    ],
}


@dataclass(frozen=True)
class StageView:
    key: str
    label: str
    route: str
    status: str  # done | current | upcoming
    available: bool


@dataclass(frozen=True)
class StageResult:
    path: ProjectPath
    stages: list[StageView]
    current_stage: str | None
    summary: str
    waiting_for: dict[str, str] | None
    next_actions: list[Action]


def compute_stage(snapshot: Snapshot) -> StageResult:
    """同一份事實永遠得到同一個結果；不看模型，也不存結果。"""
    defs = STAGES[snapshot.path]
    current_idx = next((i for i, d in enumerate(defs) if not d.done(snapshot)), None)
    views = [
        StageView(
            d.key, d.label, d.route,
            "done" if current_idx is None or i < current_idx else "current" if i == current_idx else "upcoming",
            stage_available(d.key),
        )
        for i, d in enumerate(defs)
    ]
    if current_idx is None:
        return StageResult(snapshot.path, views, None, "所有階段都已完成。", None, [])
    current = defs[current_idx]
    # 畫面還沒做的階段：不給入口（避免導向不存在的頁面），只說明
    actions = current.actions(snapshot) if views[current_idx].available else []
    if actions:
        first = actions[0]
        summary = f"目前在「{current.label}」：{first.detail}。"
        waiting = {"who": first.who, "what": first.what}
    else:
        summary = f"目前在「{current.label}」：這個階段的畫面本輪尚未開放。"
        waiting = None
    return StageResult(snapshot.path, views, current.key, summary, waiting, actions)
