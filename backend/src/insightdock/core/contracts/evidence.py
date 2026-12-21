"""證據與候選問題（ADR-004 附錄 A.4）。"""

from __future__ import annotations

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
    system_fields: ClassVar[frozenset[str]] = frozenset({"usable", "retracted"})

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
    object_kind: ClassVar[str] = "issue"

    title: str = Field(min_length=1)
    origin: IssueOrigin
    location: str | None = None
    step: str | None = None
    prototype_version_ref: Ref | None = None
    run_id: str | None = None
    evidence_ids: list[Ref] = Field(default_factory=list)
    verdict: Verdict = Verdict.none
