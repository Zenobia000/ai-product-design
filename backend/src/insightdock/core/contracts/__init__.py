"""Pydantic 資料契約（ADR-004 附錄 A）。只依賴標準庫與 pydantic。"""

from .comparison import Comparison, ComparisonResult, RoundResult
from .decision import OUTCOMES, POSITIVE_OUTCOMES, Decision, DecisionType
from .delivery import (
    Deliverable,
    DocType,
    ExportFormat,
    ExportOutcome,
    ExportRecord,
    Origin,
    RequirementItem,
    ReviewStatus,
)
from .envelope import Envelope, Ref, ReviewFlag, Sensitivity, collect_refs
from .evidence import (
    AnalysisMode,
    Evidence,
    EvidenceKind,
    Issue,
    IssueOrigin,
    JudgedVerdict,
    Judgment,
    PrivacyStatus,
    Verdict,
)
from .kickoff import KICKOFF_SETUP_FIELDS, KickoffSetup, missing_kickoff_fields
from .ops import (
    AuditEntry,
    AuditKind,
    AuditRecord,
    CallOutcome,
    Fallback,
    ModelCallRecord,
    RetractionRecord,
    Route,
    Run,
    RunStatus,
    TaskType,
)
from .plan import ApprovalStatus, Completeness, PrototypeVersion, TestPlan
from .precheck import (
    CandidateCheck,
    IncompleteStep,
    PrecheckReport,
    PrecheckStatus,
    StepResult,
    TraceStep,
)
from .project import Project, ProjectMember, ProjectPath, ProjectStatus, Round
from .redesign import RedesignProposal

OBJECT_KINDS: dict[str, type[Envelope]] = {
    cls.object_kind: cls
    for cls in (
        Project, Round, PrototypeVersion, TestPlan, Evidence, Issue, Judgment, Decision, Deliverable,
        RedesignProposal, Comparison, KickoffSetup, PrecheckReport,
    )
}

__all__ = [
    "CandidateCheck",
    "IncompleteStep",
    "PrecheckReport",
    "PrecheckStatus",
    "StepResult",
    "TraceStep",
    "KICKOFF_SETUP_FIELDS",
    "OBJECT_KINDS",
    "OUTCOMES",
    "POSITIVE_OUTCOMES",
    "Decision",
    "DecisionType",
    "Deliverable",
    "DocType",
    "ExportFormat",
    "ExportOutcome",
    "ExportRecord",
    "Origin",
    "RequirementItem",
    "ReviewStatus",
    "AnalysisMode",
    "AuditEntry",
    "AuditKind",
    "AuditRecord",
    "ApprovalStatus",
    "CallOutcome",
    "Comparison",
    "ComparisonResult",
    "Completeness",
    "Envelope",
    "Evidence",
    "EvidenceKind",
    "Fallback",
    "Issue",
    "KickoffSetup",
    "IssueOrigin",
    "JudgedVerdict",
    "Judgment",
    "ModelCallRecord",
    "PrivacyStatus",
    "Project",
    "ProjectMember",
    "ProjectPath",
    "ProjectStatus",
    "PrototypeVersion",
    "RedesignProposal",
    "Ref",
    "RetractionRecord",
    "ReviewFlag",
    "Round",
    "RoundResult",
    "Route",
    "Run",
    "RunStatus",
    "Sensitivity",
    "TaskType",
    "TestPlan",
    "Verdict",
    "collect_refs",
    "missing_kickoff_fields",
]
