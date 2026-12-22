"""二次確認（docs CORE 共用檢查 A.12 19.6）。

選定方案、登錄原型、送交開發大師都要二次確認：先列出要確認的對象、依據（真人證據來源）與
「還沒驗證」的項目（由規則計算，不由模型自報），產生確認碼；人帶著確認碼再下一次指令才算數。
確認碼綁定當下內容：內容在兩次指令之間變了，確認碼就對不上（confirmation_mismatch）。
"""

from __future__ import annotations

from pydantic import BaseModel, Field

from design_master.core.errors import ConfirmationMismatch, ConfirmationRequired
from design_master.core.models import CommonSpec, InfoStatus, Proposal, PrototypeVersion, content_hash
from design_master.core.validation import check_core

ACTION_LABELS = {"select": "選定方案並產生互動原型", "register": "登錄原型版本", "handoff": "送交開發大師"}


class ConfirmationSummary(BaseModel):
    action: str
    target: str
    target_label: str
    shown_evidence_refs: list[str] = Field(default_factory=list)
    unverified: list[str] = Field(default_factory=list)
    code: str = ""

    @property
    def unverified_count(self) -> int:
        return len(self.unverified)

    def text(self) -> str:
        L = [f"【二次確認】{ACTION_LABELS.get(self.action, self.action)}：{self.target_label}",
             f"- 依據（真人證據來源）：{'、'.join(self.shown_evidence_refs) or '無（目前沒有真人證據來源）'}",
             f"- 還沒驗證：{self.unverified_count} 項"]
        L += [f"  · {u}" for u in self.unverified[:30]]
        if self.unverified_count > 30:
            L.append(f"  · …另 {self.unverified_count - 30} 項")
        L.append(f"- 確認碼：{self.code}（確認無誤後，在同一指令加上 --confirm {self.code}）")
        return "\n".join(L)


def _spec_unverified(spec: CommonSpec) -> list[str]:
    out = []
    for label, items in (("目標", spec.product_goals), ("使用者", spec.target_users), ("需求", spec.requirements),
                         ("限制", spec.constraints)):
        for it in items:
            if it.status != InfoStatus.CONFIRMED:
                out.append(f"共同規格{label} {it.id} 為 {it.status.value}：{it.text[:40]}")
    out += [f"待決議題 {i.id}：{i.text[:40]}" for i in spec.open_issues]
    out += [f"矛盾 {c.topic}" for c in spec.conflicts]
    return out


def _finish(s: ConfirmationSummary) -> ConfirmationSummary:
    s.code = "CF-" + content_hash([s.action, s.target, s.shown_evidence_refs, s.unverified])[:8].upper()
    return s


def for_selection(spec: CommonSpec, set_version: int, p: Proposal) -> ConfirmationSummary:
    un = _spec_unverified(spec)
    un += [f"方案 {p.proposal_id}：{i.message}" for i in check_core(p.proposal_id, p.core, spec, forbidden_as_suspect=True)
           if i.code == "FORBIDDEN_SUSPECT"]
    if p.system.estimates.status.value != "CONFIRMED":
        un.append(f"方案 {p.proposal_id} 的成本／工期估算為 {p.system.estimates.status.value}")
    return _finish(ConfirmationSummary(
        action="select", target=f"set_v{set_version}:{p.proposal_id}:{p.fingerprint()}",
        target_label=f"方案組 v{set_version} 的方案 {p.proposal_id}「{p.strategy.name}」",
        shown_evidence_refs=list(spec.human_evidence_ids), unverified=un))


def for_prototype(action: str, spec: CommonSpec, proto: PrototypeVersion) -> ConfirmationSummary:
    un = _spec_unverified(spec)
    un += [f"覆蓋對照 {c.req_id} 沒有對應畫面：{c.text[:40]}" for c in proto.coverage_missing]
    un += [f"覆蓋對照 {c.req_id} 只有畫面、點不到：{c.text[:40]}" for c in proto.coverage if c.status == "只有畫面"]
    return _finish(ConfirmationSummary(
        action=action, target=f"{proto.prototype_id}:v{proto.version}:{proto.bundle_sha256}",
        target_label=f"互動原型 {proto.prototype_id} v{proto.version}（方案 {proto.proposal_id}）",
        shown_evidence_refs=list(spec.human_evidence_ids), unverified=un))


def require(summary: ConfirmationSummary, code: str | None) -> None:
    if not code:
        raise ConfirmationRequired("缺二次確認（confirmation_required）。\n" + summary.text())
    if code.strip().upper() != summary.code:
        raise ConfirmationMismatch(
            f"確認碼 {code} 與目前內容不符（confirmation_mismatch）：確認後內容已變動，請重新檢視。\n" + summary.text())
