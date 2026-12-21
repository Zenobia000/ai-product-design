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
from .ports import Repository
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
    def __init__(self, repo: Repository, access: AccessService, objects: ObjectService) -> None:
        self._repo = repo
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
        current = self._repo.get(project_id, deliverable_id)
        if not isinstance(current, Deliverable):
            raise NotFound("找不到交付草稿")
        item = next((r for r in current.requirements if r.item_id == item_id), None)
        if item is None:
            raise NotFound(f"找不到需求項目 {item_id}")
        probe = item.model_copy(update={"evidence_ids": evidence_ids, "decision_ref": decision_ref})
        missing = probe.missing_for_formal()
        if missing:
            raise ValidationFailed("缺少：" + "、".join(missing) + "，不得標為正式需求", param=missing)
        for ref in evidence_ids:
            if not isinstance(self._repo.get(project_id, ref.id, ref.version), Evidence):
                raise ReferenceNotFound(f"證據不存在：{ref.key()}", param=["evidence_ids"])
        if not isinstance(self._repo.get(project_id, decision_ref.id, decision_ref.version), Decision):  # type: ignore[union-attr]
            raise ReferenceNotFound("核可決策不存在", param=["decision_ref"])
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
        deliverable = self._objects.resolve(user_id, project_id, deliverable_ref)
        if not isinstance(deliverable, Deliverable):
            raise NotFound("找不到交付草稿")
        item = next((r for r in deliverable.requirements if r.item_id == item_id), None)
        if item is None:
            raise NotFound(f"找不到需求項目 {item_id}")
        broken: list[str] = []

        def fetch(ref: Ref | None, cls: type, label: str):
            if ref is None:
                broken.append(label)
                return None
            obj = self._repo.get(project_id, ref.id, ref.version)
            if not isinstance(obj, cls):
                broken.append(label)
                return None
            return obj

        issue = fetch(item.issue_ref, Issue, "issue")
        version = fetch(issue.prototype_version_ref if issue else None, PrototypeVersion, "version")
        evidence = [e for r in item.evidence_ids if (e := fetch(r, Evidence, "evidence"))]
        if not item.evidence_ids:
            broken.append("evidence")
        decision = fetch(item.decision_ref, Decision, "decision")
        return RequirementTrace(item, issue, version, evidence, decision, sorted(set(broken)))
