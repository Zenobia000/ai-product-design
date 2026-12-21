"""Pydantic 資料契約（ADR-004 附錄 A）。只依賴標準庫與 pydantic。"""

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
from .ops import CallOutcome, Fallback, ModelCallRecord, Route, Run, RunStatus, TaskType
from .plan import PrototypeVersion, TestPlan
from .project import Project, ProjectMember, ProjectPath, ProjectStatus, Round

OBJECT_KINDS: dict[str, type[Envelope]] = {
    cls.object_kind: cls
    for cls in (Project, Round, PrototypeVersion, TestPlan, Evidence, Issue, Judgment)
}

__all__ = [
    "OBJECT_KINDS",
    "AnalysisMode",
    "CallOutcome",
    "Envelope",
    "Evidence",
    "EvidenceKind",
    "Fallback",
    "Issue",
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
    "Ref",
    "ReviewFlag",
    "Round",
    "Route",
    "Run",
    "RunStatus",
    "Sensitivity",
    "TaskType",
    "TestPlan",
    "Verdict",
    "collect_refs",
]
