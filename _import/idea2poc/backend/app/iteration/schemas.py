"""改版 `/iteration`、專案流程與上傳的公開契約（docs/06_api/MVP-merge-contract.md §2.1、§2.4～2.6）。"""
from __future__ import annotations

from typing import Annotated, Any, Literal, Optional, Union

from pydantic import Field, StrictBool

from shared.schemas.models import LostFix

from ..testing.schemas import DEVICE, Device, ErrorDetail, Job, Model, Run, RunId, ShortText, StaleReason, Text, Versioned

Phase = Literal["discovery", "testing", "iteration", "closed"]


# ---------------------------------------------------------------- 專案
class UploadFileIn(Model):
    name: ShortText
    data: str = Field(min_length=1, description="檔案內容的 base64（可帶 data: 前綴）")


class UploadProject(Model):
    name: ShortText
    description: Text
    external_ok: StrictBool = Field(description="使用者確認內容可送往外部模型。false 回 409；不是布林值（例如 \"yes\"、1）回 422")
    file: UploadFileIn


class UploadVersion(Model):
    external_ok: StrictBool
    file: UploadFileIn


class UploadLimits(Model):
    max_bytes: int = Field(description="上傳檔本身的大小")
    max_file_bytes: int = Field(description="zip 解開後單一檔案的大小")
    max_unpacked_bytes: int = Field(description="zip 解開後的總大小")
    max_files: int
    extensions: list[str]


class Version(Model):
    """一個可以看、可以測的版本。網址由後端給，前端不要自己組；null＝還不能用。"""
    version: int
    source: Literal["prototype", "upload", "revision"]
    revision_id: Optional[str] = None
    preview_url: Optional[str] = None
    download_url: Optional[str] = None
    stale: bool = Field(False, description="上游決定被撤回，舊版仍可看")
    created_at: str


class UploadedVersion(Model):
    version: int
    editable: Optional[bool] = Field(None, description="AI 能不能直接改；null＝還沒判斷")
    reason_code: Optional[str] = None


class BudgetBody(Model):
    limit_usd: float = Field(gt=0, le=100)


class BudgetState(Model):
    limit_usd: float
    spent_usd: float
    remaining_usd: float
    exceeded: bool
    resumed: bool = Field(description="true＝原本因上限暫停，已從停下的步驟繼續")


Action = Literal["generate_personas", "generate_plan", "start_run", "resume_run", "stop_run", "propose", "select_proposal",
                 "decide_checkpoint", "retest", "revise", "back", "finish", "reopen"]


class BackTarget(Model):
    step: Literal["personas", "plan", "proposals", "checkpoint"]
    label: str
    checkpoint_id: Optional[str] = None
    needs_cost_ack: bool = False


class ImpactItem(Model):
    item: Literal["discovery", "personas", "plan", "report", "proposals", "revision", "closing_prd"]
    label: str
    version: Optional[int] = None


class Impact(Model):
    """重做某一步之前的提示：哪些內容會標過期。內測與改版段一律不自動重跑。"""
    step: Literal["personas", "plan", "proposals", "checkpoint"]
    will_stale: list[ImpactItem]
    reruns: list[str] = Field([], description="會自動重跑的 0→1 階段；只有退回把關點才有")
    estimated_cost_usd: Optional[float] = Field(None, description="重跑階段上一次的實際花費；沒有紀錄或不會重跑時為 null")
    blocked: Optional[ErrorDetail] = None


class LifecycleEntry(Model):
    action: Literal["closed", "reopened"]
    at: str


class Flow(Model):
    phase: Phase
    last_event_id: int = Field(description="先讀這裡，再用 ?last_event_id= 連 SSE，避免重播全部歷史")
    current_version: Optional[int] = None
    active_run_id: Optional[RunId] = None
    paused_run_id: Optional[RunId] = None
    default_run_budget_usd: float = Field(description="開始內測前顯示的每輪花費上限")
    blockers: list[ErrorDetail] = Field([], description="現在不能開始內測的原因，代碼與 POST /testing/runs 的 409 相同")
    actions: list[Action] = []
    back_targets: list[BackTarget] = []
    history: list[LifecycleEntry] = Field([], description="每次結案與重新打開的時間，舊的在前")


# ---------------------------------------------------------------- 方案
class ProposedChange(Model):
    text: Text
    issue_ids: list[str] = []


class Proposal(Model):
    id: str
    label: Literal["A", "B"]
    title: str
    summary: str
    changes: list[ProposedChange] = Field(min_length=1, max_length=3, description="0→1 的回饋流程一次只驗收前 3 項")
    expected_effect: str
    unverified: list[str] = Field([], description="還沒驗證的事")
    tradeoff: str


class ProposalSet(Versioned):
    status: Literal["none", "ready"]
    run_id: Optional[RunId] = None
    base_version: Optional[int] = None
    note: Optional[str] = None
    editable: bool = True
    reason_code: Optional[str] = None
    reason: Optional[str] = None
    selected_ids: list[str] = Field([], description="選過的方案，依時間順序；可再選另一案")
    selectable_base_versions: list[int] = []
    proposals: list[Proposal] = Field([], max_length=2)


class ProposalCreate(Model):
    run_id: RunId
    base_version: Optional[int] = Field(None, ge=1, description="從哪個版本出發；不填＝目前版本")
    note: Optional[Text] = None


class ProposalSelect(Model):
    base_version: Optional[int] = Field(None, ge=1)
    note: Optional[Text] = None


# ---------------------------------------------------------------- 改版
class Comparison(Model):
    page: str
    before_url: Optional[str] = None
    after_url: Optional[str] = None


class NotDone(Model):
    text: str
    reason: str


class Revision(Model):
    id: str
    status: Literal["running", "needs_decision", "completed", "no_change", "paused_budget", "failed"]
    stage: Optional[Literal["editing", "checking", "capturing"]] = Field(None, description="running 才有值")
    source: Literal["proposal", "direct"] = Field("proposal", description="direct＝在原型頁直接寫修改說明，沒有經過方案")
    proposal_id: Optional[str] = Field(None, description="source=direct 時是 null")
    note: Optional[str] = Field(None, description="使用者寫的說明；source=direct 時一定有")
    base_version: int
    to_version: Optional[int] = None
    changes: list[ProposedChange] = []
    not_done: list[NotDone] = Field([], description="這次沒有做到的項目；changes 只列有做到的")
    lost_fixes: list[LostFix] = Field([], description="先前修好、但這次改版重新產生頁面時沒有保留的修正；不是這次要求的項目，所以不在 not_done。可能又壞了，建議重測")
    unverified: list[str] = []
    comparisons: list[Comparison] = []
    checkpoint_id: Optional[str] = Field(None, description="needs_decision 時，用既有的決定端點作答")
    acceptance_verdict: Optional[Literal["pass", "fail"]] = None
    error: Optional[ErrorDetail] = None
    created_at: str


class NextRetest(Model):
    action: Literal["retest"]
    target_version: Optional[int] = Field(None, ge=1)
    device: Device = DEVICE
    budget_usd: float = Field(5.0, gt=0, le=100)


class NextRevise(ProposalCreate):
    action: Literal["revise"]


class NextBackStep(Model):
    action: Literal["back"]
    step: Literal["personas", "plan", "proposals"]


class NextBackCheckpoint(Model):
    """退回 0→1 的把關點：會重跑下游並產生費用。"""
    action: Literal["back"]
    step: Literal["checkpoint"]
    checkpoint_id: str
    acknowledge_cost: Literal[True]
    reason: str = ""


class NextFinish(Model):
    action: Literal["finish"]
    note: Optional[Text] = Field(None, description="產生結案 PRD 時加註的意見")


# back 有兩種參數，不能只用 action 分辨，所以先分 step
NextBack = Annotated[Union[NextBackStep, NextBackCheckpoint], Field(discriminator="step")]
NextBody = Union[NextRetest, NextRevise, NextBack, NextFinish]


class NextResult(Model):
    action: Literal["retest", "revise", "back", "finish"]
    phase: Phase
    run: Optional[Run] = None


class ReopenBody(Model):
    reason: str = ""


# ---------------------------------------------------------------- 結案
class ClosingOutcome(Model):
    """上線成效：由人填寫，AI 不產生。"""
    released_on: Optional[str] = Field(None, pattern=r"^\d{4}-\d{2}-\d{2}$")
    metric: str = ""
    period: str = Field("", description="觀察期間")
    before: str = ""
    after: str = ""
    notes: str = ""


class PrdRequirement(Model):
    id: str
    text: str
    source: Literal["ai_test", "human_evidence", "ai_inference"] = Field(description="只有已核可的真人證言可標 human_evidence")
    acceptance: list[str] = []
    version: Optional[int] = None
    run_id: Optional[RunId] = None
    evidence_ids: list[str] = []
    basis: str = Field("", description="依據哪一輪、哪一版、哪個問題；由程式寫，不是 AI 寫的")


class PrdSection(Model):
    title: str
    body: str


class ClosingEdition(Model):
    """每結案產生一次算一份；存成效會多一個 version，但仍是同一份。"""
    number: int
    version: int = Field(description="這一份最新的內容，用 ?version= 讀")
    generated_at: str


class ClosingPrd(Versioned):
    status: Literal["none", "ready"]
    run_id: Optional[RunId] = None
    target_version: Optional[int] = None
    title: str = ""
    sections: list[PrdSection] = []
    requirements: list[PrdRequirement] = []
    outcome: Optional[ClosingOutcome] = None
    outcome_filled_at: Optional[str] = Field(None, description="成效是什麼時候填的；帶到新版時不變")
    outcome_version: Optional[int] = Field(None, description="填成效時，那份 PRD 寫的是產品第幾版")
    editions: list[ClosingEdition] = Field([], description="產生過的每一份，舊的在前")


class ClosingPrdPut(Model):
    base_version: int = Field(ge=1)
    outcome: ClosingOutcome


class IterationUpdated(Model):
    item: Literal["proposals", "revision", "closing_prd", "project"]
    ref: str = Field(description="方案組或 PRD 的版本、改版編號；project 時為 phase")
    status: str
    stage: Optional[str] = None


EVENTS: dict[str, Any] = {"iteration_updated": IterationUpdated}
