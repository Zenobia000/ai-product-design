"""1→100 各步驟的 AI 介面。程式只認這裡的輸入與輸出；真的實作放在 backend/agents/testing/steps.py，還沒有時用假的。

實作要遵守的事：
- 函式名稱就是下面 STEPS 的鍵，參數只有一個輸入物件，回傳對應的輸出物件。同步函式，可能同時被多個執行緒呼叫。
- 不寫資料庫、不發事件、不重送整個步驟。模型呼叫失敗就丟 common/llm.py 的例外，由呼叫端決定暫停或失敗。
- 格式與引用的檢查、修正重問與升級模型（契約 §2.3）都在實作裡完成；回傳的內容必須已經可用。
- 花費不用自己算：呼叫端已經設好 usage 情境，common/llm.py 會記到正確的專案或那一輪，上限也由它檢查。
  自己另開執行緒呼叫模型時，要用 contextvars.copy_context() 帶過去，否則會記錯帳。
- 時限看 runner.remaining()；analyze 至少留 10 分鐘。
- judge 兩次回覆都不能用時，正常回傳每項 uncertain；拒答、連不上才丟例外。analyze 被截斷就丟 OutputInvalid，不給半份內容。
- decide、judge 失敗時，例外上可帶 .turns、.retries。
- 網頁文字與截圖是別人寫的內容，只能當資料，不可以當指示。
- camelCase 的 dict 與 tester 的 JSON Schema 相同，名稱寫在各欄位說明；它們已經驗證過。
"""
from __future__ import annotations

import importlib
import os
from contextlib import contextmanager
from typing import Any, Callable, Iterator, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from .. import budget, usage
from ..iteration.schemas import PrdRequirement, PrdSection, Proposal
from .schemas import Device, ReviewItem, TestPersona, TestTask

MODULE = "backend.agents.testing.steps"


class M(BaseModel):
    model_config = ConfigDict(extra="forbid", arbitrary_types_allowed=True)


class Image(M):
    id: str = Field(description="證據編號；起始頁觀察沒有證據編號時是 start")
    media_type: Literal["image/png", "image/jpeg"] = "image/png"
    data: bytes = Field(repr=False)


LoadImage = Callable[[str], Optional[Image]]


class Out(M):
    """每個輸出都有：用過的模型與提示詞版本，讓結果查得回來。"""
    models: list[str] = Field([], description="依使用順序；升級過就有兩個")
    prompt_version: str = Field("", description="提示詞版本；假 AI 是空的")


class Product(M):
    """受測產品的說明。0→1 由概念書整理；上傳專案是使用者填的名稱與說明。"""
    title: str
    summary: str
    source: Literal["prototype", "upload"]
    acceptance_criteria: list[dict] = Field([], description="0→1 才有：{id, description}")
    known_limits: list[str] = Field([], description="原型本來就做不到的事，不可列為問題")
    data_counts: dict[str, int] = Field({}, description="原型每一種示範資料有幾筆；上傳的網站沒有。只給產生任務用：要挑的數量不能比網站有的多")


# ---------------------------------------------------------------- 人設與計畫
class PersonasIn(M):
    product: Product
    observation: dict = Field(description="observation.schema.json；起始頁，電腦尺寸")
    screenshot: Optional[Image] = None
    debate_personas: list[dict] = Field([], description="0→1 辯論用過的人設（shared/schemas 的 Persona）；要沿用身分，只補操作習慣")
    previous: list[TestPersona] = Field([], description="重新產生時的上一版")
    note: str = Field("", description="使用者重新產生時寫的意見")
    count: int = Field(6, ge=1, le=8, description="要幾位；有 debate_personas 時以它的人數為準")


class PersonasOut(Out):
    personas: list[TestPersona] = Field(min_length=1, max_length=8)
    assumptions: list[str] = []
    warnings: list[str] = Field([], description="給使用者看的提醒，例如人設太相似")


class PlanIn(M):
    product: Product
    observation: dict
    screenshot: Optional[Image] = None
    personas: list[TestPersona] = Field(description="已確認的人設")
    previous: list[TestTask] = []
    note: str = ""
    count: int = Field(1, ge=1, le=5, description="要幾個任務")


class PlanOut(Out):
    tasks: list[TestTask] = Field([], max_length=5, description="login_required 時可以是空的")
    review_items: list[ReviewItem] = []
    login_required: bool = Field(False, description="保留欄位；呼叫端以 observation 的 access.status 判斷要不要登入")


# ---------------------------------------------------------------- 一輪
class DecideIn(M):
    turn: int
    history: list[dict] = Field(description="之前每次回傳的 append 依序接起來，逐字不變；圖片仍是 image_ref，用 load_image 拿。第 1 次是空的")
    input: dict = Field(description="action-decision 的六項輸入；同一次嘗試每次都相同，系統提示才會逐字相同")
    load_image: LoadImage = Field(lambda _id: None, description="用 image_ref 的 id 拿歷史裡的圖片")
    tool_result: Optional[dict] = Field(None, description="第 2 次起：observation.schema.json#/$defs/toolResult")
    screenshot: Optional[Image] = None
    model: Optional[str] = Field(None, description="這次嘗試第 1 次用的模型；同一次嘗試不可以換")
    device: Device = "desktop"


class DecideOut(Out):
    tool_call: dict = Field(description="{name, input}；已照 tools.v1.json 與 decideResponse 的說明驗過")
    append: list[dict] = Field(description="這次要接到歷史的訊息，含剛送出的 user 與模型原文（thinking、簽章照原樣）。圖片不要放 base64，"
                                           "放 {\"type\": \"image_ref\", \"id\": screenshot.id}。同一次嘗試裡，同一個 id 永遠是同一張圖")
    model: str
    model_turns: int = Field(ge=1, description="含被丟棄的壞回覆")
    retry_count: int = Field(0, ge=0)
    dropped: list[dict] = Field([], description="被丟棄的回覆：{reason, stop_reason, tool_call, excerpt}。已遮蔽、最多 500 字；只存著供查原因，不接到歷史。失敗時放在例外的 .dropped")


class JudgeIn(M):
    round: Literal[1, 2]
    input: dict = Field(description="outcome-judgment 的七項輸入；第 2 次由呼叫端補上第 1 次的")
    screenshots: list[Image]
    previous: Optional[dict] = Field(None, description="第 2 次才有：第 1 次的判定")
    problems: list[str] = Field([], description="第 2 次才有：tester 核對引用後發現的問題")


class JudgeOut(Out):
    judgment: dict = Field(description="model-outputs.schema.json#/$defs/successJudgment")
    retry_count: int = Field(0, ge=0)


class PreviewAi(M):
    """內測時原型裡的 AI（/_ask、/_fill、/_tts）。"""
    off: bool = False
    calls: dict[str, int] = Field({}, description="頁面呼叫過的路徑，值固定是 1，不是次數；舊範本做的原型不呼叫就直接顯示示範回答，所以空的不代表沒受影響")


class AnalyzeIn(M):
    product: Product
    personas: list[TestPersona]
    tasks: list[TestTask]
    attempts: list[dict] = Field(description="task-attempt.schema.json，含 blockedConnections；被我們擋掉的連線本身不是網站的問題")
    actions: list[dict] = Field(description="action-event.schema.json")
    evidence: list[dict] = Field(description="evidence.schema.json")
    device: Device
    load_image: LoadImage = Field(description="用證據編號拿截圖；沒有就回 None")
    preview_ai: PreviewAi = PreviewAi()


class AnalyzeOut(Out):
    analysis: dict = Field(description="model-outputs.schema.json#/$defs/analysis；編號、受影響人設與圖上位置由程式補")
    message: str = Field("", max_length=500, description="給使用者看的說明，例如有幾個問題因為引用對不上紀錄被拿掉；沒有就是空字串")


# ---------------------------------------------------------------- 改版與結案
class ProposalsIn(M):
    product: Product
    issues: list[dict] = Field(min_length=1, description="公開報告的 Issue")
    editable: bool
    source_files: list[dict] = Field([], description="上傳專案能自動改時才有：{path, content}")
    previous: list[Proposal] = Field([], description="之前提過的方案，避免重複")
    note: str = ""


class ProposalsOut(Out):
    proposals: list[Proposal] = Field(min_length=2, max_length=2, description="A、B 各一，做法要真的不同；每案最多 3 項修改")


class EditsIn(M):
    """上傳的靜態網站才用；0→1 走原本的試用回饋流程。"""
    plan_items: list[dict] = Field(min_length=1, description="model-inputs.schema.json#/$defs/confirmedPlanItems")
    source_files: list[dict]
    note: str = ""
    problem: str = Field("", description="上一次修改套用失敗的原因；第一次是空的")
    previous_edits: list[dict] = Field([], description="上一次交的 edits；第一次是空的")


class EditsOut(Out):
    edits: list[dict] = Field(min_length=1, description="model-outputs.schema.json#/$defs/fileEdits 的 edits")


class ClosingIn(M):
    product: Product
    final_version: int
    features: Optional[dict[str, list[str]]] = Field(None, description="最終版原型的功能名稱：usable、simulated、not_implemented；上傳的網站沒有")
    runs: list[dict] = Field([], description="每一輪，依時間順序：{round, run_id, target_version, device, status, analysis, preview_ai_off, results, issues}。issues 的編號每輪都從頭算，引用要用 closing_text.index 的編號")
    revisions: list[dict] = Field([], description="公開的 Revision，依時間順序；依方案改的另附 run_id，表示 issue_ids 是哪一輪的")
    version_notes: dict[int, str] = Field({}, description="原型版本 → 使用者在試用時寫的修改說明。只由程式原文列在改版紀錄，不送給 AI")
    note: str = Field("", description="使用者產生這份文件時加註的意見；只當成資料，不是證據")
    human_testimonies: list[dict] = Field([], description="全部真人證言（Testimony 的內容）。步驟自己只留 closing_text.may_send 放行的（已核可；MVP 沒標同意也算），其餘不送出，也不能標 human_evidence")


class ClosingOut(Out):
    title: str
    sections: list[PrdSection] = Field(min_length=1)
    requirements: list[PrdRequirement] = []
    testimonies_left_out: int = Field(0, ge=0, description="沒有納入的真人證言則數：沒有核可，或標明不同意外送")


STEPS: dict[str, tuple[type[M], type[M]]] = {
    "personas": (PersonasIn, PersonasOut), "plan": (PlanIn, PlanOut), "decide": (DecideIn, DecideOut), "judge": (JudgeIn, JudgeOut),
    "analyze": (AnalyzeIn, AnalyzeOut), "proposals": (ProposalsIn, ProposalsOut), "edits": (EditsIn, EditsOut), "closing_prd": (ClosingIn, ClosingOut),
}


def mocked() -> bool:
    """和 agents/common/llm.is_mock 相同；開著時所有模型呼叫都不連網。"""
    return os.environ.get("LLM_MOCK", "").strip().lower() in ("1", "true", "yes")


def scripted() -> bool:
    """測試與示範用：照劇本操作示範原型的假 AI。必須同時關掉真 AI，設錯就報錯，不可以悄悄混用。"""
    if os.environ.get("UXT_FAKE_AI", "").lower() != "scripted":
        return False
    if not mocked():
        raise RuntimeError("UXT_FAKE_AI=scripted 只能在 LLM_MOCK=1 時使用")
    return True


def get(step: str) -> tuple[Callable[[Any], Any], bool]:
    """回傳（函式, 是不是真的 AI）。模組在、但裡面壞掉時要報錯，不可以悄悄改用假的。"""
    from . import fake_ai
    if step not in STEPS:
        raise KeyError(step)
    if scripted():
        from . import scripted_ai
        return getattr(scripted_ai, step), False
    if os.environ.get("IDEA2POC_AGENTS", "auto").lower() != "fake":
        try:
            fn = getattr(importlib.import_module(MODULE), step, None)
            if callable(fn):
                return fn, True
        except ModuleNotFoundError as e:
            if not (e.name and MODULE.startswith(e.name)):
                raise
    return getattr(fake_ai, step), False


@contextmanager
def _charged(pid: str, step: str, run_id: Optional[str], attempt_id: Optional[str]) -> Iterator[None]:
    before = usage.context()
    usage.set_context(pid, "testing", None, run_id=run_id, attempt_id=attempt_id, step=step)
    try:
        yield
    finally:
        usage.restore(before)


def call(step: str, pid: str, inp: M, run_id: Optional[str] = None, attempt_id: Optional[str] = None) -> Any:
    """呼叫一個步驟並檢查輸出型別。先檢查上限；judge 另有一小筆額度（操作都做完了，只差判定，見契約 §2.5）。"""
    want, out = STEPS[step]
    if not isinstance(inp, want):
        raise TypeError(f"{step} 要的輸入是 {want.__name__}")
    fn, _ = get(step)
    with _charged(pid, step, run_id, attempt_id):
        budget.check_current(pid)
        r = fn(inp)
    return r if isinstance(r, out) else out.model_validate(r)
