"""專案、成員、輪次（ADR-004 附錄 A.2）。"""

from __future__ import annotations

from enum import StrEnum
from typing import ClassVar

from pydantic import BaseModel, ConfigDict, Field

from .envelope import Envelope, Ref


class ProjectPath(StrEnum):
    zero_to_one = "zero_to_one"
    one_to_hundred = "one_to_hundred"


class ProjectStatus(StrEnum):
    draft = "draft"
    awaiting_confirmation = "awaiting_confirmation"
    ready = "ready"


class Project(Envelope):
    object_kind: ClassVar[str] = "project"
    check_refs_in_project: ClassVar[bool] = False  # source_project_ref 可跨專案（HNDF）
    # status 由各路徑的服務依內容計算（KICK 的 draft／awaiting_confirmation／ready），不得直接填
    system_fields: ClassVar[frozenset[str]] = frozenset({"status"})

    path: ProjectPath
    name: str = Field(min_length=1)
    status: ProjectStatus = ProjectStatus.draft
    source_project_ref: Ref | None = None


class ProjectMember(BaseModel):
    """非版本化。demo 不分角色（role 選填，真案才用）。"""

    model_config = ConfigDict(frozen=True, extra="forbid")

    project_id: str
    user_id: str
    role: str | None = None


class CarriedItem(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    kind: str
    source_ref: Ref


class Round(Envelope):
    """開始即固定（FR-CORE-05 (c)）：變更測試條件是另存測試計畫新版，輪次本身不再改。"""

    object_kind: ClassVar[str] = "round"
    allow_new_version: ClassVar[bool] = False

    round_no: int = Field(ge=1)
    prototype_version_ref: Ref | None = None
    test_plan_ref: Ref | None = None
    carried_items: list[CarriedItem] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)
