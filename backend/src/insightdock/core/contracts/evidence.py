"""證據與候選問題（ADR-004 附錄 A.4）。"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import ClassVar

from pydantic import Field, model_validator

from .envelope import Envelope, Ref


class EvidenceKind(StrEnum):
    human_observation = "human_observation"
    ai_observation = "ai_observation"
    market = "market"
    competitor = "competitor"


class PrivacyStatus(StrEnum):
    raw = "raw"
    sanitized = "sanitized"


class AnalysisMode(StrEnum):
    onprem = "onprem"  # 地端
    external = "external"  # 外部
    manual = "manual"  # 人工


NO_ITEM = "無此項"


class Evidence(Envelope):
    object_kind: ClassVar[str] = "evidence"
    system_fields: ClassVar[frozenset[str]] = frozenset({"usable"})  # 模組算出的結果，走 computed=
    system_only_fields: ClassVar[frozenset[str]] = frozenset({"retracted"})  # 只有撤回流程能寫

    kind: EvidenceKind
    privacy_status: PrivacyStatus = PrivacyStatus.sanitized  # demo 只收去識別化文字（待確認）
    content: str = Field(min_length=1)
    question_or_task_ref: Ref
    round_ref: Ref
    consent_scope: str = Field(min_length=1)  # 無則填「無此項」
    reviewer_id: str = Field(min_length=1)  # 無則填「無此項」
    prototype_version_ref: Ref | None = None
    source_uri: str | None = None
    usable: bool = False
    analysis_mode: AnalysisMode | None = None
    analysis_source: str | None = None
    retracted: bool = False

    @model_validator(mode="after")
    def _model_output_needs_analysis_mode(self) -> Evidence:
        if self.kind == EvidenceKind.ai_observation and not (
            self.analysis_mode and self.analysis_source
        ):
            raise ValueError("AI 觀察必須標明 analysis_mode 與 analysis_source")
        return self


class IssueOrigin(StrEnum):
    ai_observation = "ai_observation"
    human = "human"


class Verdict(StrEnum):
    supported = "supported"
    refuted = "refuted"
    insufficient = "insufficient"
    none = "none"


class Issue(Envelope):
    """候選問題。`verdict` 不儲存：讀取時取該 Issue 最新一筆 Judgment（ADR-004 A.4，架構師 D4）。

    `origin=human` 時 `round_ref` 必填；AI 觀察以 `prototype_version_ref`＋`run_id` 定位。
    AI 觀察的條件必填（location、steps、trace_step_ids、run_id）由 PREC 切片檢查，這裡不強制。
    """

    object_kind: ClassVar[str] = "issue"

    title: str = Field(min_length=1)
    origin: IssueOrigin
    location: str | None = None
    steps: list[str] = Field(default_factory=list)
    trace_step_ids: list[str] = Field(default_factory=list)  # AI 操作軌跡，不是 Evidence
    prototype_version_ref: Ref | None = None
    run_id: str | None = None
    round_ref: Ref | None = None
    evidence_ids: list[Ref] = Field(default_factory=list)  # 只指 kind=human_observation 的證據

    @model_validator(mode="after")
    def _human_issue_needs_round(self) -> Issue:
        if self.origin == IssueOrigin.human and self.round_ref is None:
            raise ValueError("origin=human 的問題必須有 round_ref")
        return self


class JudgedVerdict(StrEnum):
    """研究員可下的判定（沒有 none；none 只是「尚無判定」的讀取結果）。"""

    supported = "supported"
    refuted = "refuted"
    insufficient = "insufficient"


class Judgment(Envelope):
    """研究員判定（人工把關點）：只能由人寫入（FR-TRIA-07）。

    `judged_by`／`judged_at` 就是 `created_by`／`created_at`，不另存一份。
    `evidence_ids` 每筆是否為 human_observation 要查庫，由 TRIA service 檢查。
    """

    object_kind: ClassVar[str] = "judgment"

    issue_ref: Ref
    verdict: JudgedVerdict
    reason: str = Field(min_length=1)
    evidence_ids: list[Ref] = Field(default_factory=list)

    @property
    def judged_by(self) -> str:
        return self.created_by

    @property
    def judged_at(self) -> datetime:
        return self.created_at

    @model_validator(mode="after")
    def _human_only_and_supported_needs_evidence(self) -> Judgment:
        if self.created_by.startswith("module:"):
            raise ValueError("判定只能由人寫入，不得是 module:*")
        if not self.reason.strip():
            raise ValueError("reason 不得為空白")
        if self.verdict == JudgedVerdict.supported and not self.evidence_ids:
            raise ValueError("verdict=supported 時 evidence_ids 至少一筆")
        return self
