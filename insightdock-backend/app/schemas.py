"""API 的輸入／輸出格式（前端照 /docs 上的格式串接）。"""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field

Role = Literal["researcher", "team", "client"]          # 研究員／團隊／客戶
JobStatus = Literal["queued", "running", "done", "failed"]
FindingStatus = Literal["pending", "accepted", "edited", "rejected"]
Generator = Literal["llm", "rule"]                       # 結果由模型產生，或由關鍵字規則產生


# ---------- 訪談 ----------
class InterviewCreate(BaseModel):
    title: str
    outline: list[str] = Field(default_factory=list, description="訪談大綱的核心題目，漏問檢核會用到")
    participant_names: list[str] = Field(default_factory=list, description="同意書上的受測者姓名，遮蔽時一定會遮掉")
    retention_days: Optional[int] = Field(default=None, description="保存天數，沒填就用預設值")


class Interview(BaseModel):
    id: str
    title: str
    outline: list[str]
    participant_names: list[str]
    recording_path: Optional[str] = None
    status: Literal["created", "processing", "ready", "failed"] = "created"
    created_at: datetime
    expires_at: datetime


# ---------- 逐字稿 ----------
class PiiSpan(BaseModel):
    type: Literal["姓名", "電話", "身分證", "Email", "地址", "其他"]
    start: int          # 在原文中的位置
    end: int
    source: str         # 規則或模型名稱，方便算遮蔽召回率時除錯


class Segment(BaseModel):
    id: str
    start: float        # 秒
    end: float
    speaker: str        # 例如 主訪、受訪者，或 SPEAKER_00
    text: str           # 依角色決定給原文或遮蔽後的文字
    pii: list[PiiSpan] = Field(default_factory=list)


# ---------- AI 分析結果 ----------
class Finding(BaseModel):
    id: str
    interview_id: str
    kind: Literal["summary", "topic"]
    text: str
    topic: Optional[str] = None
    segment_ids: list[str]              # 出處：連回逐字稿段落
    status: FindingStatus = "pending"   # 研究員確認後才算數
    generator: Generator = Field(default="rule", description="llm＝模型產生；rule＝關鍵字規則產生（fake 模式或模型呼叫失敗時）")


class ReviewAction(BaseModel):
    action: Literal["accept", "edit", "reject"]
    text: Optional[str] = Field(default=None, description="action=edit 時填修改後的文字")


# ---------- 背景工作 ----------
class Job(BaseModel):
    id: str
    interview_id: str
    status: JobStatus = "queued"
    step: Optional[str] = None          # 目前跑到哪一步，前端可顯示進度
    error: Optional[str] = None
    warnings: list[str] = Field(default_factory=list,
                                description="流程有跑完但需要注意的事，例如模型呼叫失敗而改用規則版")


# ---------- 漏問檢核 ----------
class CoverageRequest(BaseModel):
    transcript: Optional[str] = Field(default=None, description="訪談中的即時逐字稿（Web Speech API）；沒給就用已處理的逐字稿")


class CoverageItem(BaseModel):
    question: str
    covered: bool
    score: float
    evidence: Optional[str] = None


class CoverageResponse(BaseModel):
    missing: list[str]
    items: list[CoverageItem]
    generator: Generator = Field(default="rule", description="llm＝模型判斷；rule＝雙字組比對（fake 模式或模型呼叫失敗時）")


# ---------- 個資遮蔽 ----------
class RedactRequest(BaseModel):
    text: str
    known_names: list[str] = Field(default_factory=list)


class RedactResponse(BaseModel):
    redacted: str
    spans: list[PiiSpan]


# ---------- 客戶報告 ----------
class ReportFinding(BaseModel):
    text: str
    topic: Optional[str]
    quotes: list[str]                   # 遮蔽後的逐字稿片段


class ClientReportSection(BaseModel):
    heading: str
    text: str
    quotes: list[str]                   # 遮蔽後的逐字稿片段；不含段落 ID 等內部欄位


class ClientReport(BaseModel):
    interview_id: str
    title: str
    findings: list[ReportFinding]       # 研究員確認過的結論（一律提供，舊前端照用）
    source: Literal["approved_draft", "findings"] = Field(
        default="findings", description="approved_draft＝有研究員核准的報告稿，前端優先顯示 sections")
    executive_summary: Optional[str] = None
    sections: list[ClientReportSection] = Field(default_factory=list)
    approved_at: Optional[datetime] = None


class User(BaseModel):
    id: str
    role: Role
