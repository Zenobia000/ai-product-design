"""版本化資料交換契約。

這些模型是設計大師與外部（研究大師、管理大師、人類、開發大師）交換的唯一格式。
暫時 Adapter 與正式 Adapter 都必須產生／接受同一組契約；更換傳輸方式時契約不變。
"""

from __future__ import annotations

import uuid
from typing import Literal

from pydantic import BaseModel, Field

from design_master.core.models import (
    Constraint,
    ForbiddenItem,
    Requirement,
    SpecItem,
    Term,
    utcnow,
)

CONTRACT_VERSION = "1.0"


def new_id(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:12]}"


# --------------------------------------------------------------------------
# 研究輸入／補件（研究大師 → 設計大師）
# --------------------------------------------------------------------------


class SourceDocument(BaseModel):
    source_id: str
    title: str = ""
    kind: str = ""  # BRD / PRD / interview / dataset ...
    location: str = ""  # 來源位置（供追溯，非傳輸路徑依賴）
    sha256: str = ""
    media_type: str = "text/markdown"
    text: str = ""


class ResearchFeatures(BaseModel):
    required: list[Requirement] = Field(default_factory=list)
    optional: list[SpecItem] = Field(default_factory=list)
    forbidden: list[ForbiddenItem] = Field(default_factory=list)


class StructuredResearch(BaseModel):
    """SRS §6.1 的結構化欄位。研究大師可直接提供；未提供時由設計大師從文件抽取並標 INFERRED。"""

    product_goals: list[SpecItem] = Field(default_factory=list)
    target_users: list[SpecItem] = Field(default_factory=list)
    business_requirements: list[Requirement] = Field(default_factory=list)
    features: ResearchFeatures = Field(default_factory=ResearchFeatures)
    constraints: list[Constraint] = Field(default_factory=list)
    research_findings: list[SpecItem] = Field(default_factory=list)
    open_issues: list[SpecItem] = Field(default_factory=list)
    glossary: list[Term] = Field(default_factory=list)


class ResearchPackage(BaseModel):
    contract_version: str = CONTRACT_VERSION
    message_id: str = Field(default_factory=lambda: new_id("RP"))
    project_id: str = ""
    task_id: str = ""
    research_version: str = ""
    produced_by: str = ""  # 應為 research_master
    sources: list[SourceDocument] = Field(default_factory=list)
    structured: StructuredResearch | None = None
    mapping_problems: list[str] = Field(default_factory=list)
    received_via: str = ""
    #: 資料分級（研究大師標示；未標示＝unknown，只走地端模型）
    sensitivity: Literal["exportable", "sensitive", "unknown"] = "unknown"
    is_test: bool = False
    received_at: str = Field(default_factory=utcnow)


class PackageRef(BaseModel):
    package_id: str
    project_id: str = ""
    task_id: str = ""
    research_version: str = ""
    location: str = ""


class PackageListing(BaseModel):
    status: Literal["ok", "empty", "not_configured"]
    packages: list[PackageRef] = Field(default_factory=list)
    problems: list[str] = Field(default_factory=list)


class SupplementRequest(BaseModel):
    contract_version: str = CONTRACT_VERSION
    request_id: str = Field(default_factory=lambda: new_id("SUP"))
    task_id: str
    project_id: str = ""
    research_version: str = ""
    reason: str
    items: list[str] = Field(default_factory=list)
    origin: Literal["validation", "gate1", "gate2", "human"] = "validation"
    created_at: str = Field(default_factory=utcnow)


class SupplementAck(BaseModel):
    request_id: str
    status: Literal["sent", "recorded_waiting_manual", "not_configured"]
    detail: str = ""


# --------------------------------------------------------------------------
# 管理審核（設計大師 ↔ 管理大師）
# --------------------------------------------------------------------------

ReviewerKind = Literal["formal", "human_proxy", "test_double"]


class ReviewRequest(BaseModel):
    contract_version: str = CONTRACT_VERSION
    request_id: str = Field(default_factory=lambda: new_id("REV"))
    task_id: str
    project_id: str = ""
    gate: Literal[1, 2]
    research_version: str
    spec_version: int
    spec_fingerprint: str
    set_version: int | None = None
    set_fingerprint: str | None = None
    summary_markdown: str = ""
    document_locations: list[str] = Field(default_factory=list)
    is_test: bool = False
    created_at: str = Field(default_factory=utcnow)


class ReviewSubmission(BaseModel):
    request_id: str
    status: Literal["submitted", "not_configured"]
    detail: str = ""


class ReviewResult(BaseModel):
    contract_version: str = CONTRACT_VERSION
    request_id: str
    gate: Literal[1, 2]
    decision: Literal["approve", "reject"]
    score: float | None = None
    critical_issues: list[str] = Field(default_factory=list)
    revision_instructions: list[str] = Field(default_factory=list)
    supplement_requests: list[str] = Field(default_factory=list)
    comments: str = ""
    reviewer_kind: ReviewerKind
    reviewer: str = ""
    is_test: bool = False
    decided_at: str = Field(default_factory=utcnow)


# --------------------------------------------------------------------------
# 設計輸出／交接（設計大師 → 外部、開發大師）
# --------------------------------------------------------------------------


class PublishRequest(BaseModel):
    contract_version: str = CONTRACT_VERSION
    task_id: str
    set_version: int
    stage: Literal["internal_draft", "for_selection", "prototype"]
    status_label: str
    documents: dict[str, bytes]
    is_test: bool = False


class PublishResult(BaseModel):
    status: Literal["written", "sent", "not_configured"]
    location: str = ""
    files: list[str] = Field(default_factory=list)
    detail: str = ""


class HandoffPackage(BaseModel):
    contract_version: str = CONTRACT_VERSION
    handoff_id: str = Field(default_factory=lambda: new_id("HO"))
    task_id: str
    project_id: str = ""
    selection_id: str
    proposal_id: str
    set_version: int
    proposal_fingerprint: str
    documents: dict[str, bytes]
    prototype_id: str = ""
    prototype_version: int | None = None
    prototype_sha256: str = ""
    decided_by: str = ""
    is_test: bool = False
    created_at: str = Field(default_factory=utcnow)


class HandoffResult(BaseModel):
    handoff_id: str
    status: Literal["pending_receipt", "accepted", "rejected", "not_configured"]
    receipt_id: str = ""
    location: str = ""
    detail: str = ""


# --------------------------------------------------------------------------
# LLM
# --------------------------------------------------------------------------


class LLMResult(BaseModel):
    content: str
    model: str = ""
    prompt_tokens: int = 0
    completion_tokens: int = 0
