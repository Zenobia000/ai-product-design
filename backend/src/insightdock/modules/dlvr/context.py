"""交付草稿的輸入：採用決策往上走到的決策、方案、問題、證據與原型版本。

同一份輸入用在三個地方：啟動時決定 run 的 `input_refs`（任務層冪等鍵與 Worker 能讀的範圍）、
Worker 組提示詞與草稿、查詢時重算斷言（證據在產生之後被撤回也看得到）。
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass

from insightdock.core.contracts import (
    Decision,
    DecisionType,
    Envelope,
    Evidence,
    Issue,
    PrototypeVersion,
    RedesignProposal,
    Ref,
)
from insightdock.core.errors import ReferenceNotFound

from .checks import CheckContext


@dataclass(frozen=True)
class DraftInputs:
    adoption: Decision
    approval: Decision  # 方案核可：需求項的 decision_ref
    proposal: RedesignProposal
    issue: Issue
    evidence: tuple[Evidence, ...]  # 含已撤回的；只有可用且未撤回的會交給模型
    prototypes: tuple[PrototypeVersion, ...]  # 初測與複測的原型版本（L10 允許版本號）

    @property
    def live_evidence(self) -> list[Evidence]:
        return [e for e in self.evidence if e.usable and not e.retracted]

    def refs(self) -> list[Ref]:
        """run 的輸入，順序固定（冪等鍵會排序，順序不影響）。"""
        return [
            self.adoption.ref, self.approval.ref, self.proposal.ref, self.issue.ref,
            *(p.ref for p in self.prototypes), *(e.ref for e in self.evidence),
        ]

    def check_context(self) -> CheckContext:
        return CheckContext(
            adoption={
                "id": self.adoption.id, "version": self.adoption.version,
                "outcome": self.adoption.outcome, "reason": self.adoption.reason or "",
            },
            approval={
                "id": self.approval.id, "version": self.approval.version,
                "outcome": self.approval.outcome,
            },
            evidence={
                e.id: {
                    "version": e.version, "usable": e.usable, "retracted": e.retracted,
                    "content": e.content,
                }
                for e in self.evidence
            },
            issues={
                self.issue.id: {
                    "version": self.issue.version,
                    "evidence_ids": [{"id": r.id, "version": r.version} for r in self.issue.evidence_ids],
                    "prototype_version_ref": (
                        self.issue.prototype_version_ref.model_dump()
                        if self.issue.prototype_version_ref else None
                    ),
                }
            },
            prototype_versions=[{"id": p.id, "version": p.version} for p in self.prototypes],
        )


def load(read: Callable[[Ref], Envelope], refs: Iterable[Ref]) -> DraftInputs:
    """依 `refs` 讀出輸入並分類。`read` 在 Worker 端是 `read_run_input`，在 API 端是使用者身分的讀取。"""
    adoption = approval = proposal = issue = None
    evidence: list[Evidence] = []
    prototypes: list[PrototypeVersion] = []
    for ref in refs:
        obj = read(ref)
        if isinstance(obj, Decision):
            if obj.decision_type == DecisionType.adoption:
                adoption = obj
            elif obj.decision_type == DecisionType.approval:
                approval = obj
        elif isinstance(obj, RedesignProposal):
            proposal = obj
        elif isinstance(obj, Issue):
            issue = obj
        elif isinstance(obj, Evidence):
            evidence.append(obj)
        elif isinstance(obj, PrototypeVersion):
            prototypes.append(obj)
    if not (adoption and approval and proposal and issue):
        raise ReferenceNotFound("交付草稿的輸入必須含採用決策、方案核可、改版方案與問題")
    return DraftInputs(adoption, approval, proposal, issue, tuple(evidence), tuple(prototypes))
