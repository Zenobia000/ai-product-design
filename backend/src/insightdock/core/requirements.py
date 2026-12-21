"""需求回查鏈：標為正式的條件與問題→版本→證據→決策的走查（FR-CORE-04）。"""

from __future__ import annotations

from dataclasses import dataclass, field

from .access import AccessService
from .contracts import (
    Decision,
    Deliverable,
    Evidence,
    Issue,
    PrototypeVersion,
    Ref,
    RequirementItem,
)
from .errors import NotFound, ReferenceNotFound, ValidationFailed
from .versioning import ObjectService


@dataclass(frozen=True)
class RequirementTrace:
    """四類回查：問題、版本、測試證據、核可決策。取不到的列在 broken，不假裝完整。"""

    item: RequirementItem
    issue: Issue | None
    prototype_version: PrototypeVersion | None
    evidence: list[Evidence] = field(default_factory=list)
    decision: Decision | None = None
    broken: list[str] = field(default_factory=list)


class RequirementService:
    def __init__(self, access: AccessService, objects: ObjectService) -> None:
        self._access = access
        self._objects = objects

    def mark_official(
        self,
        user_id: str,
        project_id: str,
        deliverable_id: str,
        expected_prev_version: int,
        item_id: str,
        evidence_ids: list[Ref],
        decision_ref: Ref | None,
    ) -> Deliverable:
        """缺 evidence_ids 或 decision_ref 任一者：拒絕並逐項列出缺項，需求維持草稿。"""
        self._access.require_member(user_id, project_id)
        current = self._objects.get(user_id, project_id, deliverable_id)
        if not isinstance(current, Deliverable):
            raise NotFound("找不到交付草稿")
        item = next((r for r in current.requirements if r.item_id == item_id), None)
        if item is None:
            raise NotFound(f"找不到需求項目 {item_id}")
        probe = item.model_copy(update={"evidence_ids": evidence_ids, "decision_ref": decision_ref})
        missing = probe.missing_for_formal()
        if missing:
            raise ValidationFailed("缺少：" + "、".join(missing) + "，不得標為正式需求", param=missing)
        assert decision_ref is not None
        for ref in evidence_ids:
            self._objects.resolve_as(user_id, project_id, ref, Evidence)
        self._objects.resolve_as(user_id, project_id, decision_ref, Decision)
        formal = RequirementItem(
            item_id=item.item_id, issue_ref=item.issue_ref, evidence_ids=evidence_ids,
            decision_ref=decision_ref, is_formal=True,
        )
        updated = [formal if r.item_id == item_id else r for r in current.requirements]
        new = self._objects.new_version(
            user_id, project_id, deliverable_id, expected_prev_version, requirements=updated
        )
        assert isinstance(new, Deliverable)
        return new

    def trace(
        self, user_id: str, project_id: str, deliverable_ref: Ref, item_id: str
    ) -> RequirementTrace:
        deliverable = self._objects.resolve_as(user_id, project_id, deliverable_ref, Deliverable)
        item = next((r for r in deliverable.requirements if r.item_id == item_id), None)
        if item is None:
            raise NotFound(f"找不到需求項目 {item_id}")
        broken: list[str] = []

        def fetch(ref: Ref | None, cls: type, label: str):
            if ref is None:
                broken.append(label)
                return None
            try:
                return self._objects.resolve_as(user_id, project_id, ref, cls)
            except ReferenceNotFound:
                broken.append(label)
                return None

        issue = fetch(item.issue_ref, Issue, "issue")
        version = fetch(issue.prototype_version_ref if issue else None, PrototypeVersion, "version")
        evidence = [e for r in item.evidence_ids if (e := fetch(r, Evidence, "evidence"))]
        if not item.evidence_ids:
            broken.append("evidence")
        decision = fetch(item.decision_ref, Decision, "decision")
        return RequirementTrace(item, issue, version, evidence, decision, sorted(set(broken)))
