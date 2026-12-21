"""共同信封與 Ref 型別（ADR-004 附錄 A.1）。

寫入即不可變：所有契約物件 frozen；修改一律產生新版本。
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import ClassVar

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Sensitivity(StrEnum):
    exportable = "exportable"  # 可外送
    sensitive = "sensitive"  # 機敏
    unknown = "unknown"  # 未知，視同機敏


class ReviewFlag(StrEnum):
    none = "none"
    pending_review = "pending_review"


class Ref(BaseModel):
    """引用：JSON 形狀 {"id", "version"}（架構師定案）。"""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str = Field(min_length=1)
    version: int = Field(ge=1)

    def key(self) -> str:
        return f"{self.id}@{self.version}"


def collect_refs(value: object) -> list[Ref]:
    """遞迴收集任意值中的 Ref（含清單與巢狀模型）。"""
    if isinstance(value, Ref):
        return [value]
    if isinstance(value, BaseModel):
        out: list[Ref] = []
        for name in type(value).model_fields:
            out.extend(collect_refs(getattr(value, name)))
        return out
    if isinstance(value, (list, tuple)):
        return [r for item in value for r in collect_refs(item)]
    return []


class Envelope(BaseModel):
    """所有版本化研究物件共有的欄位。子類別以 object_kind 登錄。"""

    model_config = ConfigDict(frozen=True, extra="forbid")

    object_kind: ClassVar[str] = ""
    # 引用是否須在同一專案內可解析（Project 的跨專案來源引用除外）
    check_refs_in_project: ClassVar[bool] = True
    # 是否允許產生新版本（Decision 與 Round 寫入後固定；改判／修改另建新物件或改其來源物件）
    allow_new_version: ClassVar[bool] = True
    # 系統產生、不納入「同冪等鍵是否同內容」比對的額外欄位（例：Decision.decided_at）
    idempotency_exclude: ClassVar[frozenset[str]] = frozenset()
    # 只能由服務計算、不得由 API 呼叫者直接填的欄位（例：Evidence.usable、retracted）
    system_fields: ClassVar[frozenset[str]] = frozenset()
    # 「系統事件」欄位：連 computed 也不能寫，只有 core 內部的 system_version 能改（例：Evidence.retracted，
    # 撤回一定要走撤回流程，才會留 RetractionRecord、把引用它的結論標待複核）
    system_only_fields: ClassVar[frozenset[str]] = frozenset()

    schema_version: str = "1"
    id: str = Field(min_length=1)
    version: int = Field(ge=1)
    prev_version: int | None = None
    project_id: str = Field(min_length=1)
    created_by: str = Field(min_length=1)  # 使用者 ID 或 module:<代號>
    created_at: datetime
    idempotency_key: str | None = None
    sensitivity: Sensitivity = Sensitivity.unknown
    review_flag: ReviewFlag = ReviewFlag.none

    @model_validator(mode="after")
    def _check_version_chain(self) -> Envelope:
        if self.version == 1 and self.prev_version is not None:
            raise ValueError("version=1 時 prev_version 必須為空")
        if self.version > 1 and self.prev_version != self.version - 1:
            raise ValueError("version>1 時 prev_version 必須為 version-1")
        return self

    @property
    def ref(self) -> Ref:
        return Ref(id=self.id, version=self.version)

    def refs(self) -> list[Ref]:
        return collect_refs(self)
