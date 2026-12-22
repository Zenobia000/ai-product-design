"""Canonical Specification：PDF 與 Markdown 的唯一結構化來源（FR-DM-11、13、14）。"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from design_master.core.models import CommonSpec, Proposal, ProposalSet, ValidationReport, utcnow
from design_master.core.prototype import visual_summary
from design_master.core.validation import check_core, trace_chain

DocStage = Literal["internal_draft", "for_selection", "approved", "test"]

STAGE_LABELS = {
    "internal_draft": "內部草案：尚未通過第二道管理審核，僅供內部審查，不得提供使用者選擇",
    "for_selection": "已通過兩道管理審核，可供使用者審核與挑選",
    "approved": "使用者已選定並確認、原型已登錄，待開發大師接收",
}

REVIEWER_LABELS = {
    "formal": "管理大師",
    "human_proxy": "人工暫代管理大師審核",
    "test_double": "測試替身（非正式審核）",
}


class GateStatus(BaseModel):
    gate: int
    status: str  # 未送審 / 待審 / 通過 / 退回 / 已失效
    reviewer_kind: str = ""
    reviewer_label: str = ""
    score: float | None = None
    request_id: str = ""
    decided_at: str = ""
    comments: str = ""


class ComparisonRow(BaseModel):
    aspect: str
    values: dict[str, str]


class CanonicalSpec(BaseModel):
    document_title: str = "產品設計預案"
    stage: DocStage
    stage_label: str
    is_test: bool
    generated_at: str = Field(default_factory=utcnow)
    project_id: str
    task_id: str
    research_version: str
    spec_version: int
    spec_fingerprint: str
    set_version: int
    set_fingerprint: str
    llm_model: str = ""
    gates: list[GateStatus]
    common_spec: CommonSpec
    proposals: list[Proposal]
    comparison: list[ComparisonRow]
    traceability: dict[str, list[dict]]
    validation: ValidationReport
    decision_items: list[str] = Field(default_factory=list)
    selection: dict | None = None
    #: 已登錄的互動原型（只在 approved 文件出現）
    prototype: dict | None = None
    #: 視覺提案摘要（docs F08：名稱、版面、色票、元件、取捨）
    visuals: dict[str, dict] = Field(default_factory=dict)
    #: 模型路由與資料分級
    route: str = ""
    sensitivity: str = ""


def _ids_unique(p: Proposal, others: list[Proposal]) -> list[str]:
    mine = {f.title for f in p.core.features}
    theirs = {f.title for o in others for f in o.core.features}
    return sorted(mine - theirs)


def build_comparison(proposals: list[Proposal]) -> list[ComparisonRow]:
    def row(aspect: str, fn) -> ComparisonRow:
        return ComparisonRow(aspect=aspect, values={p.proposal_id: fn(p) for p in proposals})

    rows = [
        row("方案名稱", lambda p: p.strategy.name),
        row("核心策略", lambda p: p.strategy.strategy),
        row("最適合情境", lambda p: p.strategy.best_for or "—"),
        row("主要取捨", lambda p: "；".join(p.strategy.tradeoffs) or "—"),
        row("功能數（must）", lambda p: f"{len(p.core.features)}（{sum(f.priority == 'must' for f in p.core.features)}）"),
        row("畫面數", lambda p: str(len(p.ux.screens))),
        row("使用者流程數", lambda p: str(len(p.ux.flows))),
        row("系統元件", lambda p: "、".join(c.name for c in p.system.architecture.components) or "—"),
        row("資料實體數", lambda p: str(len(p.system.data_entities))),
        row("高風險數", lambda p: str(sum(r.likelihood == "high" or r.impact == "high" for r in p.system.risks))),
        row("成本估算", lambda p: f"{p.system.estimates.cost_range}［{p.system.estimates.status.value}］"),
        row("工期估算", lambda p: f"{p.system.estimates.duration_range}［{p.system.estimates.status.value}］"),
        row("獨有功能", lambda p: "、".join(_ids_unique(p, [o for o in proposals if o is not p])) or "—"),
    ]
    return rows


def decision_items(spec: CommonSpec, proposals: list[Proposal]) -> list[str]:
    items = [f"待決議題 {i.id}：{i.text}" for i in spec.open_issues]
    items += [f"矛盾 {c.topic}：{c.detail}" for c in spec.conflicts]
    items += [f"缺失（{m.severity}）{m.field}：{m.message}" for m in spec.missing]
    for p in proposals:
        # 疑似違反禁止功能（修法二 ③）：程式只能確定「疑似」，最後判定由審核者做
        for i in check_core(p.proposal_id, p.core, spec, forbidden_as_suspect=True):
            if i.code == "FORBIDDEN_SUSPECT":
                items.append(f"方案 {p.proposal_id}：{i.message}")
    for p in proposals:
        if p.system.estimates.status.value in ("UNKNOWN", "INFERRED"):
            items.append(f"方案 {p.proposal_id} 的成本／工期為 {p.system.estimates.status.value}，需補資料確認")
    return items


def build_canonical(
    stage: DocStage,
    spec: CommonSpec,
    pset: ProposalSet,
    gates: list[GateStatus],
    report: ValidationReport,
    selection: dict | None = None,
    only: list[str] | None = None,
) -> CanonicalSpec:
    proposals = [p for p in pset.proposals if only is None or p.proposal_id in only]
    label = "測試產物（隔離測試，非正式結果）：" + STAGE_LABELS.get(stage, stage) if pset.is_test else STAGE_LABELS.get(stage, stage)
    return CanonicalSpec(
        stage=stage,
        stage_label=label,
        is_test=pset.is_test,
        project_id=spec.project_id,
        task_id=spec.task_id,
        research_version=spec.research_version,
        spec_version=spec.spec_version,
        spec_fingerprint=spec.fingerprint(),
        set_version=pset.set_version,
        set_fingerprint=pset.fingerprint(),
        llm_model=pset.llm_model,
        gates=gates,
        common_spec=spec,
        proposals=proposals,
        comparison=build_comparison(proposals) if len(proposals) > 1 else [],
        traceability={p.proposal_id: trace_chain(p, spec) for p in proposals},
        validation=report,
        decision_items=decision_items(spec, proposals),
        selection=selection,
        visuals={p.proposal_id: visual_summary(p).model_dump() for p in proposals},
        route=pset.route,
        sensitivity=spec.sensitivity,
    )
