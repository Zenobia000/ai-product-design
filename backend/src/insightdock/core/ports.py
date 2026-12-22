"""Port：core 依賴的抽象介面，具體實作在 platform/（docs/08）。"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from .contracts import (
    AuditRecord,
    Envelope,
    ExportRecord,
    ModelCallRecord,
    ProjectMember,
    RetractionRecord,
    Route,
    Run,
    TaskType,
)


@dataclass(frozen=True)
class ModelResponse:
    text: str
    tokens: int
    latency_ms: int
    cost: float


class ModelClient(Protocol):
    def complete(
        self, route: Route, prompt: str, *, system: str | None = None, schema: dict | None = None
    ) -> ModelResponse:
        """失敗時丟 LocalModelUnavailable（地端不可用）；不得自行改走其他路徑。

        system：系統提示（可選）。schema：JSON schema，給了就要求模型的輸出符合它（結構化輸出）。
        兩者預設都沒有，行為與只收 prompt 時相同。
        """
        ...


class JobQueue(Protocol):
    def enqueue(self, run_id: str) -> None: ...

    def dequeue(self) -> str | None: ...

    def pending_run_ids(self) -> set[str]:
        """目前還在佇列裡（尚未被取走）的 run。"""
        ...


class Repository(Protocol):
    """所有查詢都帶 project_id，隔離由 Repository 層強制過濾。"""

    # 成員（非版本化）
    def add_member(self, member: ProjectMember) -> None: ...

    def get_member(self, project_id: str, user_id: str) -> ProjectMember | None: ...

    def project_ids_of(self, user_id: str) -> list[str]: ...

    # 版本化物件：只新增，沒有更新與刪除
    def append_version(self, obj: Envelope) -> None:
        """(id, version) 已存在時丟 VersionConflict。"""
        ...

    def create_once(
        self, scope: str, payload_hash: str, build: Callable[[], Envelope]
    ) -> tuple[Envelope, bool]:
        """建立層冪等：同 scope 同 hash 回傳既有物件（reused=True）；不同 hash 丟 VersionConflict。"""
        ...

    def find_created(self, scope: str) -> Envelope | None:
        """依建立層／節點層鍵找已建立的物件（不存在回 None）。"""
        ...

    def get(self, project_id: str, obj_id: str, version: int | None = None) -> Envelope | None: ...

    def list_latest(self, project_id: str, kind: str | None = None) -> list[Envelope]: ...

    def list_versions(self, project_id: str, obj_id: str) -> list[Envelope]: ...

    # run
    def create_run_once(
        self, project_id: str, key: str, build: Callable[[], Run]
    ) -> tuple[Run, bool]: ...

    def get_run(self, run_id: str) -> Run | None: ...

    def save_run(self, run: Run) -> None: ...

    def list_runs(self, project_id: str, task_type: TaskType | None = None) -> list[Run]: ...

    def list_running_runs(self) -> list[Run]:
        """所有專案中狀態為 RUNNING 的 run（Worker 啟動時找卡住的 run 用）。"""
        ...

    # 匯出紀錄（含被拒的嘗試）
    def add_export_once(
        self, project_id: str, scope: str, payload_hash: str, build: Callable[[], ExportRecord]
    ) -> tuple[ExportRecord, bool]:
        """scope 含專案＋操作者＋鍵：同 scope 同內容回既有紀錄；同 scope 不同內容丟 VersionConflict。"""
        ...

    def list_exports(self, project_id: str) -> list[ExportRecord]: ...

    # 被拒絕請求的紀錄（只新增）
    def add_audit(self, record: AuditRecord) -> None: ...

    def list_audit(self, project_id: str) -> list[AuditRecord]: ...

    # 撤回紀錄：同一個證據物件只會有一筆（再撤回回傳既有）
    def add_retraction_once(
        self, project_id: str, evidence_id: str, build: Callable[[], RetractionRecord]
    ) -> tuple[RetractionRecord, bool]: ...

    def list_retractions(self, project_id: str) -> list[RetractionRecord]: ...

    # 模型呼叫紀錄（內容不入紀錄）
    def add_model_call(self, record: ModelCallRecord) -> None: ...

    def list_model_calls(
        self, project_id: str | None = None, run_id: str | None = None
    ) -> list[ModelCallRecord]: ...
