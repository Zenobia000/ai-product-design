"""TRIA 用例：登錄真人證據、連結到候選問題、下判定、查詢（FR-TRIA-01~07、09，TRIA-1）。

只透過 core 的 service 讀寫，不碰 Repository 與 platform。
判定檢查的順序（任一不過即不寫入）：判定人是人 → 理由非空 → 依據證據可用且已連結 →
判「支持」必須至少一筆真人證據。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pydantic import ValidationError

from insightdock.core.access import AccessService
from insightdock.core.contracts import (
    Evidence,
    EvidenceKind,
    Issue,
    JudgedVerdict,
    Judgment,
    PrototypeVersion,
    Ref,
    Round,
    Verdict,
)
from insightdock.core.errors import (
    NotFound,
    PermissionDenied,
    ReferenceNotFound,
    ValidationFailed,
)
from insightdock.core.versioning import ObjectService

from . import rules
from .errors import HumanEvidenceRequired


@dataclass(frozen=True)
class IssueView:
    """候選問題加讀取時推算的欄位（verdict 不儲存）。"""

    issue: Issue
    verdict: Verdict
    human_evidence_count: int
    latest_judgment: Judgment | None


class TriaService:
    def __init__(self, objects: ObjectService, access: AccessService) -> None:
        self._objects = objects
        self._access = access

    # ---- 證據 ----
    def register_evidence(
        self,
        user_id: str,
        project_id: str,
        fields: dict[str, Any],
        idempotency_key: str | None = None,
    ) -> tuple[Evidence, bool]:
        """登錄一筆真人觀察（FR-TRIA-01~04）。回傳 (證據, reused)。"""
        self._require_human_member(user_id, project_id)
        key = self._require_key(idempotency_key)
        self._reject_unknown(fields, rules.EVIDENCE_INPUT_FIELDS)
        missing = rules.missing_evidence_fields(fields)
        if missing:
            raise ValidationFailed("缺少必填欄位：" + "、".join(missing), param=missing)
        values = {k: v for k, v in fields.items() if v is not None}
        values["question_or_task_ref"] = self._existing_ref(
            user_id, project_id, values["question_or_task_ref"], "question_or_task_ref", None
        )
        values["round_ref"] = self._existing_ref(
            user_id, project_id, values["round_ref"], "round_ref", Round
        )
        if "prototype_version_ref" in values:
            values["prototype_version_ref"] = self._existing_ref(
                user_id, project_id, values["prototype_version_ref"],
                "prototype_version_ref", PrototypeVersion,
            )
        evidence, reused = self._objects.create_v1(
            user_id, Evidence, project_id, key,
            kind=EvidenceKind.human_observation, usable=rules.is_usable(values), **values,
        )
        return evidence, reused  # type: ignore[return-value]

    def get_evidence(
        self, user_id: str, project_id: str, evidence_id: str, version: int | None = None
    ) -> Evidence:
        obj = self._objects.get(user_id, project_id, evidence_id, version)
        if not isinstance(obj, Evidence):
            raise NotFound("找不到物件")
        return obj

    def list_evidence(
        self,
        user_id: str,
        project_id: str,
        kind: EvidenceKind | None = None,
        round_id: str | None = None,
    ) -> list[Evidence]:
        items = self._objects.list_latest(user_id, project_id, Evidence.object_kind)
        out = [e for e in items if isinstance(e, Evidence)]
        if kind is not None:
            out = [e for e in out if e.kind == kind]
        if round_id is not None:
            out = [e for e in out if e.round_ref.id == round_id]
        return sorted(out, key=lambda e: (e.created_at, e.id))

    def lineage(self, user_id: str, project_id: str, evidence: Evidence) -> dict[str, Any]:
        """沿引用回查：問題或任務、輪次、原型版本（FR-TRIA-01~04 的回查）。"""
        out: dict[str, Any] = {}
        for name in ("question_or_task_ref", "round_ref", "prototype_version_ref"):
            ref = getattr(evidence, name)
            out[name] = (
                self._objects.resolve(user_id, project_id, ref).model_dump(mode="json")
                if ref is not None
                else None
            )
        return out

    # ---- 候選問題 ----
    def link_evidence(
        self,
        user_id: str,
        project_id: str,
        issue_id: str,
        evidence_raw: Any,
        expected_prev_version: Any,
    ) -> tuple[Issue, bool]:
        """把真人證據連結到候選問題：寫入 Issue 新版本。回傳 (Issue, reused)。"""
        self._require_human_member(user_id, project_id)
        issue = self._get_issue(user_id, project_id, issue_id)
        ref = self._parse_ref(evidence_raw, "evidence_ref")
        evidence = self._evidence_of(user_id, project_id, ref, "evidence_ref")
        problems = rules.evidence_problems([self._facts(evidence)], [ref])
        bad = [p for _, p in problems if p is not rules.EvidenceProblem.not_linked]
        if bad:
            raise ValidationFailed(
                f"證據 {ref.key()} 不可連結（{bad[0].value}）：須為可用、未撤回的真人觀察",
                param=["evidence_ref"],
            )
        if any(r.id == ref.id and r.version == ref.version for r in issue.evidence_ids):
            return issue, True  # 重複送出：回傳既有版本，不產生新版
        if not isinstance(expected_prev_version, int) or isinstance(expected_prev_version, bool):
            raise ValidationFailed(
                "expected_prev_version 須為整數", param=["expected_prev_version"]
            )
        new = self._objects.new_version(
            user_id, project_id, issue_id, expected_prev_version,
            evidence_ids=[*issue.evidence_ids, ref],
        )
        return new, False  # type: ignore[return-value]

    def get_issue(self, user_id: str, project_id: str, issue_id: str) -> IssueView:
        issue = self._get_issue(user_id, project_id, issue_id)
        return self._view(issue, self._judgments_of(user_id, project_id, issue_id))

    def list_issues(self, user_id: str, project_id: str) -> list[IssueView]:
        items = self._objects.list_latest(user_id, project_id, Issue.object_kind)
        by_issue = self._judgments_by_issue(user_id, project_id)
        issues = sorted(
            (i for i in items if isinstance(i, Issue)), key=lambda i: (i.created_at, i.id)
        )
        return [self._view(i, by_issue.get(i.id, [])) for i in issues]

    # ---- 判定 ----
    def judge(
        self,
        user_id: str,
        project_id: str,
        issue_id: str,
        fields: dict[str, Any],
        idempotency_key: str | None = None,
    ) -> tuple[Judgment, bool]:
        """研究員對候選問題下判定（FR-TRIA-05、06、07、09）。不產生 Issue 新版本。"""
        self._require_human_member(user_id, project_id)
        key = self._require_key(idempotency_key)
        self._reject_unknown(fields, rules.JUDGMENT_INPUT_FIELDS)
        issue = self._get_issue(user_id, project_id, issue_id)
        issue_ref = self._judged_issue_ref(user_id, project_id, issue, fields.get("issue_ref"))
        verdict = self._parse_verdict(fields.get("verdict"))
        reason = fields.get("reason")
        if not isinstance(reason, str) or rules.is_blank(reason):
            raise ValidationFailed("理由不得為空", param=["reason"])
        refs = self._parse_ref_list(fields.get("evidence_ids"), "evidence_ids")
        facts = [
            self._facts(self._evidence_of(user_id, project_id, r, "evidence_ids")) for r in refs
        ]
        problems = rules.evidence_problems(facts, issue.evidence_ids)
        if problems:
            ref, why = problems[0]
            raise ValidationFailed(
                f"證據 {ref.key()} 不能作為判定依據（{why.value}）", param=["evidence_ids"]
            )
        if rules.supported_lacks_human_evidence(verdict.value, refs):
            raise HumanEvidenceRequired("需先連結可回查的真人觀察")
        judgment, reused = self._objects.create_v1(
            user_id, Judgment, project_id, key,
            issue_ref=issue_ref, verdict=verdict, reason=reason, evidence_ids=refs,
        )
        return judgment, reused  # type: ignore[return-value]

    def list_judgments(self, user_id: str, project_id: str, issue_id: str) -> list[Judgment]:
        """新到舊。"""
        self._get_issue(user_id, project_id, issue_id)
        items = self._judgments_of(user_id, project_id, issue_id)
        return sorted(items, key=lambda j: (j.created_at, j.id), reverse=True)

    # ---- 內部 ----
    @staticmethod
    def _require_key(idempotency_key: str | None) -> str:
        """建立 v1 一律必須帶 Idempotency-Key（PM 決定）。core 統一檢查後，這裡可移除。"""
        if not idempotency_key:
            raise ValidationFailed("缺少 Idempotency-Key", param=["Idempotency-Key"])
        return idempotency_key

    def _require_human_member(self, user_id: str, project_id: str) -> None:
        self._access.require_member(user_id, project_id)
        if user_id.startswith("module:"):
            raise PermissionDenied("判定與證據登錄只接受人為操作者")

    @staticmethod
    def _reject_unknown(fields: dict[str, Any], allowed: tuple[str, ...]) -> None:
        unknown = sorted(set(fields) - set(allowed))
        if unknown:
            raise ValidationFailed("不接受的欄位：" + "、".join(unknown), param=unknown)

    @staticmethod
    def _parse_ref(raw: Any, param: str) -> Ref:
        try:
            return Ref.model_validate(raw)
        except ValidationError as exc:
            raise ValidationFailed(f"{param} 格式須為 {{id, version}}", param=[param]) from exc

    def _parse_ref_list(self, raw: Any, param: str) -> list[Ref]:
        if raw is None:
            return []
        if not isinstance(raw, list):
            raise ValidationFailed(f"{param} 須為清單", param=[param])
        return [self._parse_ref(item, param) for item in raw]

    def _existing_ref(
        self, user_id: str, project_id: str, raw: Any, param: str, kind: type | None
    ) -> Ref:
        """引用必須存在於同專案；有指定種類時必須是該種類。"""
        ref = self._parse_ref(raw, param)
        try:
            target = self._objects.get(user_id, project_id, ref.id, ref.version)
        except NotFound as exc:
            raise ReferenceNotFound(f"引用的物件不存在：{ref.key()}", param=[param]) from exc
        if kind is not None and not isinstance(target, kind):
            raise ReferenceNotFound(f"{ref.key()} 不是 {kind.object_kind}", param=[param])
        return ref

    def _evidence_of(self, user_id: str, project_id: str, ref: Ref, param: str) -> Evidence:
        try:
            obj = self._objects.get(user_id, project_id, ref.id, ref.version)
        except NotFound as exc:
            raise ReferenceNotFound(f"引用的物件不存在：{ref.key()}", param=[param]) from exc
        if not isinstance(obj, Evidence):
            raise ReferenceNotFound(f"{ref.key()} 不是證據", param=[param])
        return obj

    @staticmethod
    def _facts(evidence: Evidence) -> rules.EvidenceFacts:
        return rules.EvidenceFacts(
            ref=evidence.ref, kind=evidence.kind, usable=evidence.usable,
            retracted=evidence.retracted,
        )

    def _get_issue(self, user_id: str, project_id: str, issue_id: str) -> Issue:
        obj = self._objects.get(user_id, project_id, issue_id)
        if not isinstance(obj, Issue):
            raise NotFound("找不到物件")
        return obj

    def _judged_issue_ref(
        self, user_id: str, project_id: str, issue: Issue, raw: Any
    ) -> Ref:
        """issue_ref 省略時取該問題最新版；有給時須指向同一個問題。

        判定不產生 Issue 版本，所以不要求 issue_ref 是最新版（TRIA 草案 D7，待架構師確認）。
        """
        if raw is None:
            return issue.ref
        ref = self._parse_ref(raw, "issue_ref")
        if ref.id != issue.id:
            raise ValidationFailed("issue_ref 與路徑的問題不一致", param=["issue_ref"])
        return self._existing_ref(user_id, project_id, raw, "issue_ref", Issue)

    @staticmethod
    def _parse_verdict(raw: Any) -> JudgedVerdict:
        try:
            return JudgedVerdict(raw)
        except ValueError as exc:
            raise ValidationFailed(
                "verdict 須為 supported、refuted 或 insufficient", param=["verdict"]
            ) from exc

    def _judgments_of(self, user_id: str, project_id: str, issue_id: str) -> list[Judgment]:
        return self._judgments_by_issue(user_id, project_id).get(issue_id, [])

    def _judgments_by_issue(self, user_id: str, project_id: str) -> dict[str, list[Judgment]]:
        grouped: dict[str, list[Judgment]] = {}
        for obj in self._objects.list_latest(user_id, project_id, Judgment.object_kind):
            if isinstance(obj, Judgment):
                grouped.setdefault(obj.issue_ref.id, []).append(obj)
        return grouped

    def _view(self, issue: Issue, judgments: list[Judgment]) -> IssueView:
        return IssueView(
            issue=issue,
            verdict=rules.verdict_of(judgments),
            human_evidence_count=len(issue.evidence_ids),
            latest_judgment=rules.latest_judgment(judgments),
        )
