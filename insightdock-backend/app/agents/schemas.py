"""三個模型流程的 API／儲存用資料結構（schema）。

這些 schema 是額外新增的，不會改動既有定義。整合這份草稿時，可以把這些 model
併入 app/schemas.py，或從新的 router 匯入。
"""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

from ..schemas import Generator


ModelKind = Literal["respondent", "interviewer"]
SessionStatus = Literal["active", "closed"]
MessageRole = Literal["user", "assistant"]
ReportStatus = Literal["draft", "approved", "rejected"]
GENERATOR_HELP = "llm＝模型產生；rule＝規則版（fake 模式或模型呼叫失敗時），前端應提示研究員"


class ModelSessionCreate(BaseModel):
    model_kind: ModelKind
    title: str = Field(min_length=1, max_length=200)
    # model_kind=respondent 時必填；內容應描述一個虛構的合成角色。
    persona: Optional[str] = Field(default=None, max_length=4000)
    # model_kind=interviewer 時必填。
    outline: list[str] = Field(default_factory=list, max_length=50)


class ModelSession(BaseModel):
    id: str
    model_kind: ModelKind
    title: str
    persona: Optional[str] = None  # 遮蔽個資後才儲存／回傳
    outline: list[str] = Field(default_factory=list)
    created_by: str
    status: SessionStatus = Field(default="active", description="closed 後仍可讀取，但不能再送新回合")
    created_at: datetime
    closed_at: Optional[datetime] = None


class ModelTurnRequest(BaseModel):
    message: str = Field(min_length=1, max_length=8000)


class ModelMessage(BaseModel):
    id: str
    role: MessageRole
    content: str  # 儲存與回傳前都已遮蔽個資
    created_at: datetime
    generator: Optional[Generator] = Field(default=None, description="只有 assistant 訊息有值。" + GENERATOR_HELP)


class ModelSessionDetail(BaseModel):
    session: ModelSession
    messages: list[ModelMessage]


class ModelTurnResponse(BaseModel):
    session_id: str
    model_kind: ModelKind
    message: ModelMessage
    warnings: list[str] = Field(default_factory=list, description="例如模型呼叫失敗而改用規則版")


class ReportSection(BaseModel):
    heading: str
    text: str
    source_segment_ids: list[str] = Field(min_length=1)
    source_finding_ids: list[str] = Field(default_factory=list,
                                          description="這段依據的已核准 findings，由後端依段落 ID 對回")


class ReportDraft(BaseModel):
    id: str
    interview_id: str
    status: ReportStatus = "draft"
    title: str
    executive_summary: str
    sections: list[ReportSection]
    generator: Generator = Field(default="rule", description=GENERATOR_HELP)
    warnings: list[str] = Field(default_factory=list,
                                description="需要研究員注意的事，例如有已核准結論沒被引用")
    created_by: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None


class ReportSectionEdit(BaseModel):
    heading: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=1, max_length=8000)
    source_segment_ids: list[str] = Field(min_length=1)


class ReportReviewRequest(BaseModel):
    action: Literal["approve", "reject", "edit"]
    # action=edit 時至少填一項；沒填的維持原樣
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    executive_summary: Optional[str] = Field(default=None, min_length=1, max_length=8000)
    sections: Optional[list[ReportSectionEdit]] = Field(
        None, min_length=1, description="整份段落清單；來源只能是已核准 findings 引用的段落")

