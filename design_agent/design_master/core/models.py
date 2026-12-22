"""設計大師領域資料模型（版本化、可序列化）。

LLM 產出的結構先以寬鬆模型解析，再由一般程式正規化 ID 與驗證；
不相信 LLM 自評。
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

SCHEMA_VERSION = "1.0"


def utcnow() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def content_hash(obj: Any) -> str:
    """穩定雜湊：用於綁定審核、選擇與版本。"""
    if isinstance(obj, BaseModel):
        obj = obj.model_dump(mode="json")
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


class InfoStatus(str, Enum):
    CONFIRMED = "CONFIRMED"
    INFERRED = "INFERRED"
    PROPOSED = "PROPOSED"
    UNKNOWN = "UNKNOWN"
    CONFLICT = "CONFLICT"
    INFEASIBLE = "INFEASIBLE"


#: 資料分級（docs ADR-003）：exportable＝可外送；sensitive＝機敏；unknown＝未知。只有 exportable 可走雲端模型
Sensitivity = Literal["exportable", "sensitive", "unknown"]
SENSITIVITY_RANK = {"exportable": 0, "unknown": 1, "sensitive": 2}


def strictest(*levels: str) -> str:
    """取最嚴分級（docs PROT §2.3：sensitivity 取輸入最嚴）。"""
    vals = [lv for lv in levels if lv in SENSITIVITY_RANK] or ["unknown"]
    return max(vals, key=lambda lv: SENSITIVITY_RANK[lv])


#: 系統（非人）寫入者標記；人工決定（審核、選定、登錄、交接）不得使用此前綴（docs ADR-004 created_by）
MODULE_ACTOR = "module:design"


def is_module_actor(name: str) -> bool:
    return (name or "").strip().lower().startswith("module:")


class Lenient(BaseModel):
    """LLM 輸出用：忽略多餘欄位。"""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)


# --------------------------------------------------------------------------
# 共同規格
# --------------------------------------------------------------------------


class SpecItem(Lenient):
    id: str = ""
    text: str
    status: InfoStatus = InfoStatus.INFERRED
    source_ids: list[str] = Field(default_factory=list)


class Requirement(SpecItem):
    priority: Literal["must", "should", "could"] = "must"


class ForbiddenItem(SpecItem):
    keywords: list[str] = Field(default_factory=list)


class Constraint(SpecItem):
    category: Literal["technical", "budget", "deadline", "platform", "legal", "other"] = "other"
    hard: bool = True


class Term(Lenient):
    term: str
    english: str = ""
    definition: str = ""
    aliases: list[str] = Field(default_factory=list)
    source_ids: list[str] = Field(default_factory=list)


class MissingItem(BaseModel):
    field: str
    severity: Literal["critical", "normal"]
    message: str


class ConflictItem(BaseModel):
    topic: str
    detail: str
    source_ids: list[str] = Field(default_factory=list)


class CommonSpec(BaseModel):
    schema_version: str = SCHEMA_VERSION
    project_id: str
    task_id: str
    research_version: str
    spec_version: int
    product_goals: list[SpecItem] = Field(default_factory=list)
    target_users: list[SpecItem] = Field(default_factory=list)
    requirements: list[Requirement] = Field(default_factory=list)
    optional_features: list[SpecItem] = Field(default_factory=list)
    forbidden_features: list[ForbiddenItem] = Field(default_factory=list)
    constraints: list[Constraint] = Field(default_factory=list)
    glossary: list[Term] = Field(default_factory=list)
    research_findings: list[SpecItem] = Field(default_factory=list)
    open_issues: list[SpecItem] = Field(default_factory=list)
    missing: list[MissingItem] = Field(default_factory=list)
    conflicts: list[ConflictItem] = Field(default_factory=list)
    source_ids: list[str] = Field(default_factory=list)
    #: 資料分級：取研究包分級（未標示視為 unknown → 只走地端模型）
    sensitivity: Sensitivity = "unknown"
    #: 真人證據來源（訪談、觀察、問卷等），二次確認時列出
    human_evidence_ids: list[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=utcnow)

    @property
    def critical_missing(self) -> list[MissingItem]:
        return [m for m in self.missing if m.severity == "critical"]

    def fingerprint(self) -> str:
        # 新增欄位取預設值時不納入指紋，舊版存檔的審核綁定不因升級而失效
        data = self.model_dump(mode="json", exclude={"created_at", "spec_version", "human_evidence_ids"})
        if data.get("sensitivity") == "unknown":
            data.pop("sensitivity")
        return content_hash(data)


# --------------------------------------------------------------------------
# 設計方案（LLM 分階段產出）
# --------------------------------------------------------------------------


class Strategy(Lenient):
    key: str = ""
    name: str
    strategy: str
    rationale: str = ""
    tradeoffs: list[str] = Field(default_factory=list)
    differentiators: list[str] = Field(default_factory=list)
    best_for: str = ""


class StrategySet(Lenient):
    strategies: list[Strategy]


class Feature(Lenient):
    id: str = ""
    title: str
    description: str = ""
    req_ids: list[str] = Field(default_factory=list)
    priority: Literal["must", "should", "could"] = "must"
    kind: Literal["ui", "background"] = "ui"
    status: InfoStatus = InfoStatus.PROPOSED


class Acceptance(Lenient):
    id: str = ""
    feature_id: str
    given: str
    when: str
    then: str


class NFR(Lenient):
    id: str = ""
    category: str
    scenario: str
    metric: str = ""
    target: str = ""
    verification: str = ""
    status: InfoStatus = InfoStatus.PROPOSED


class Module(Lenient):
    id: str = ""
    name: str
    responsibility: str = ""
    feature_ids: list[str] = Field(default_factory=list)


class Phase(Lenient):
    order: int = 0
    name: str
    feature_ids: list[str] = Field(default_factory=list)
    goal: str = ""


class ConstraintCompliance(Lenient):
    constraint_id: str
    approach: str


class CoreStage(Lenient):
    overview: str
    goals: list[str] = Field(default_factory=list)
    target_users: list[str] = Field(default_factory=list)
    features: list[Feature] = Field(default_factory=list)
    acceptance: list[Acceptance] = Field(default_factory=list)
    nfrs: list[NFR] = Field(default_factory=list)
    modules: list[Module] = Field(default_factory=list)
    roadmap: list[Phase] = Field(default_factory=list)
    out_of_scope: list[str] = Field(default_factory=list)
    constraint_compliance: list[ConstraintCompliance] = Field(default_factory=list)


class LayoutRegion(Lenient):
    name: str
    x: int = 0
    y: int = 0
    w: int = 12
    h: int = 1
    component_ids: list[str] = Field(default_factory=list)
    note: str = ""


class Screen(Lenient):
    id: str = ""
    name: str
    purpose: str = ""
    feature_ids: list[str] = Field(default_factory=list)
    component_ids: list[str] = Field(default_factory=list)
    layout: list[LayoutRegion] = Field(default_factory=list)
    states: dict[str, str] = Field(default_factory=dict)
    viewport: str = "desktop 1440x900"


class Component(Lenient):
    id: str = ""
    name: str
    type: str = ""
    description: str = ""
    states: list[str] = Field(default_factory=list)
    interactions: list[str] = Field(default_factory=list)
    tokens: list[str] = Field(default_factory=list)


class DesignTokens(Lenient):
    colors: dict[str, str] = Field(default_factory=dict)
    typography: dict[str, str] = Field(default_factory=dict)
    spacing: dict[str, str] = Field(default_factory=dict)
    radius: dict[str, str] = Field(default_factory=dict)
    shadow: dict[str, str] = Field(default_factory=dict)
    style_notes: str = ""


class FlowStep(Lenient):
    id: str = ""
    actor: str = "使用者"
    action: str
    screen_id: str = ""
    next: list[str] = Field(default_factory=list)


class Flow(Lenient):
    id: str = ""
    name: str
    feature_ids: list[str] = Field(default_factory=list)
    steps: list[FlowStep] = Field(default_factory=list)


class UXStage(Lenient):
    screens: list[Screen] = Field(default_factory=list)
    components: list[Component] = Field(default_factory=list)
    design_tokens: DesignTokens = Field(default_factory=DesignTokens)
    flows: list[Flow] = Field(default_factory=list)


class ArchComponent(Lenient):
    name: str
    responsibility: str = ""
    technology: str = ""
    status: InfoStatus = InfoStatus.PROPOSED


class Architecture(Lenient):
    summary: str = ""
    components: list[ArchComponent] = Field(default_factory=list)
    data_flows: list[str] = Field(default_factory=list)


class DataField(Lenient):
    name: str
    type: str = "string"
    required: bool = False
    description: str = ""


class DataEntity(Lenient):
    id: str = ""
    name: str
    description: str = ""
    fields: list[DataField] = Field(default_factory=list)
    feature_ids: list[str] = Field(default_factory=list)


class TechChoice(Lenient):
    area: str
    choice: str
    reason: str = ""
    status: InfoStatus = InfoStatus.PROPOSED


class Risk(Lenient):
    id: str = ""
    description: str
    likelihood: str = "medium"
    impact: str = "medium"
    mitigation: str = ""
    status: InfoStatus = InfoStatus.INFERRED


class Estimate(Lenient):
    cost_range: str = "UNKNOWN"
    duration_range: str = "UNKNOWN"
    team: str = ""
    basis: str = ""
    status: InfoStatus = InfoStatus.UNKNOWN


class Decision(Lenient):
    id: str = ""
    decision: str
    reason: str = ""
    alternatives: list[str] = Field(default_factory=list)
    req_ids: list[str] = Field(default_factory=list)


class SystemStage(Lenient):
    architecture: Architecture = Field(default_factory=Architecture)
    data_entities: list[DataEntity] = Field(default_factory=list)
    tech_stack: list[TechChoice] = Field(default_factory=list)
    risks: list[Risk] = Field(default_factory=list)
    estimates: Estimate = Field(default_factory=Estimate)
    decisions: list[Decision] = Field(default_factory=list)


class VisualSummary(BaseModel):
    """視覺提案摘要（docs F08：名稱、版面、色票、元件、取捨），由程式從方案內容整理，不另呼叫模型。"""

    name: str
    layout: str = ""
    palette: list[str] = Field(default_factory=list)  # #RRGGBB
    components: list[str] = Field(default_factory=list)
    tradeoff: str = ""


class Proposal(BaseModel):
    proposal_id: str  # A / B / C / M1 ...
    version: int = 1
    strategy: Strategy
    core: CoreStage
    ux: UXStage
    system: SystemStage
    origin: str = "generated"  # generated / revised / mixed
    derived_from: list[str] = Field(default_factory=list)
    #: 標示為 AI 產生（docs FR-PROT-08）
    ai_generated: bool = True

    def fingerprint(self) -> str:
        return content_hash(self.model_dump(mode="json", exclude={"ai_generated"}))


class ProposalSet(BaseModel):
    schema_version: str = SCHEMA_VERSION
    task_id: str
    set_version: int
    research_version: str
    spec_version: int
    spec_fingerprint: str
    proposals: list[Proposal]
    llm_model: str = ""
    #: 模型路由：local_gpu（地端）／cloud（雲端），docs ADR-006
    route: str = "local_gpu"
    created_by: str = MODULE_ACTOR
    is_test: bool = False
    created_at: str = Field(default_factory=utcnow)

    def fingerprint(self) -> str:
        return content_hash([p.model_dump(mode="json", exclude={"ai_generated"}) for p in self.proposals])

    def get(self, proposal_id: str) -> Proposal:
        for p in self.proposals:
            if p.proposal_id == proposal_id:
                return p
        raise KeyError(proposal_id)


# --------------------------------------------------------------------------
# 驗證報告
# --------------------------------------------------------------------------


class ValidationIssue(BaseModel):
    code: str
    severity: Literal["error", "warning"]
    message: str
    proposal_id: str = ""
    refs: list[str] = Field(default_factory=list)


class ValidationReport(BaseModel):
    passed: bool
    issues: list[ValidationIssue] = Field(default_factory=list)
    diversity: dict[str, float] = Field(default_factory=dict)

    def errors(self, proposal_id: str | None = None) -> list[ValidationIssue]:
        return [
            i
            for i in self.issues
            if i.severity == "error" and (proposal_id is None or i.proposal_id == proposal_id)
        ]


# --------------------------------------------------------------------------
# 互動原型（docs PROT：選定後產出可在瀏覽器操作的單檔 HTML）
# --------------------------------------------------------------------------


class Hotspot(BaseModel):
    hotspot_id: str
    screen_id: str
    label: str
    goes_to: str


class CoverageItem(BaseModel):
    """覆蓋對照：共同規格每條需求對應的畫面與狀態（系統計算，不接受模型自報）。"""

    req_id: str
    text: str = ""
    feature_ids: list[str] = Field(default_factory=list)
    screen_ids: list[str] = Field(default_factory=list)
    status: Literal["點得動", "只有畫面", "沒有對應畫面"]


class HtmlCheck(BaseModel):
    rule: Literal["H1", "H2", "H3", "H4", "H5"]
    passed: bool
    reasons: list[str] = Field(default_factory=list)


class PrototypeVersion(BaseModel):
    """一版互動原型。內容寫入後不改；修改＝新版本，登錄＝人寫的新版本（confirmed_by／confirmed_at）。"""

    prototype_id: str
    version: int
    selection_id: str
    proposal_id: str
    proposal_fingerprint: str
    based_on_version: int | None = None
    round: int = 1
    origin: Literal["ai_draft", "designer_edit"] = "ai_draft"
    generator: str = "template"
    stage: Literal["interactive"] = "interactive"
    instruction: str = ""
    idempotency_key: str = ""
    bundle_path: str = ""
    bundle_sha256: str = ""
    screens: list[str] = Field(default_factory=list)
    hotspots: list[Hotspot] = Field(default_factory=list)
    demo_data_marked: bool = True
    coverage: list[CoverageItem] = Field(default_factory=list)
    checks: list[HtmlCheck] = Field(default_factory=list)
    ux_snapshot: dict = Field(default_factory=dict)
    sensitivity: str = "unknown"
    route: str = "local_gpu"
    created_by: str = MODULE_ACTOR
    created_at: str = Field(default_factory=utcnow)
    confirmed_by: str = ""
    confirmed_at: str = ""
    is_test: bool = False

    @property
    def coverage_missing(self) -> list[CoverageItem]:
        return [c for c in self.coverage if c.status == "沒有對應畫面"]
