"""記憶體版 Repository：行為對齊 PostgreSQL（唯一約束、冪等、只新增），給單元測試與無 Docker 環境。"""

from __future__ import annotations

import threading
from collections.abc import Callable

from insightdock.core.contracts import (
    AuditRecord,
    Envelope,
    ExportRecord,
    ModelCallRecord,
    ProjectMember,
    RetractionRecord,
    Run,
    TaskType,
)
from insightdock.core.errors import ValidationFailed, VersionConflict


class InMemoryRepository:
    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._members: dict[tuple[str, str], ProjectMember] = {}
        self._objects: dict[tuple[str, int], Envelope] = {}  # (id, version) 唯一約束
        self._creations: dict[str, tuple[str, str, int]] = {}  # scope -> (hash, id, version)
        self._runs: dict[str, Run] = {}
        self._run_keys: dict[tuple[str, str], str] = {}  # (project_id, key) -> run_id
        self._calls: list[ModelCallRecord] = []
        self._exports: dict[str, tuple[str, ExportRecord]] = {}  # scope -> (hash, record)
        self._retractions: dict[tuple[str, str], RetractionRecord] = {}
        self._audit: list[AuditRecord] = []

    # 成員
    def add_member(self, member: ProjectMember) -> None:
        with self._lock:
            self._members[(member.project_id, member.user_id)] = member

    def get_member(self, project_id: str, user_id: str) -> ProjectMember | None:
        return self._members.get((project_id, user_id))

    def project_ids_of(self, user_id: str) -> list[str]:
        return [pid for (pid, uid) in self._members if uid == user_id]

    # 版本化物件
    def append_version(self, obj: Envelope) -> None:
        with self._lock:
            if (obj.id, obj.version) in self._objects:
                raise VersionConflict(f"{obj.id}@{obj.version} 已存在")
            if obj.object_kind == "round":  # 對應 PostgreSQL 的 uq_round_no
                no = obj.model_dump()["round_no"]
                if any(
                    o.object_kind == "round" and o.project_id == obj.project_id and o.id != obj.id
                    and o.model_dump()["round_no"] == no
                    for o in self._objects.values()
                ):
                    raise ValidationFailed(f"第 {no} 輪已存在", param=["round_no"])
            self._objects[(obj.id, obj.version)] = obj

    def create_once(
        self, scope: str, payload_hash: str, build: Callable[[], Envelope]
    ) -> tuple[Envelope, bool]:
        with self._lock:
            hit = self._creations.get(scope)
            if hit is not None:
                stored_hash, obj_id, version = hit
                if stored_hash != payload_hash:
                    raise VersionConflict("相同的 Idempotency-Key 但內容不同")
                return self._objects[(obj_id, version)], True
            obj = build()
            self.append_version(obj)
            self._creations[scope] = (payload_hash, obj.id, obj.version)
            return obj, False

    def find_created(self, scope: str) -> Envelope | None:
        with self._lock:
            hit = self._creations.get(scope)
            return self._objects[(hit[1], hit[2])] if hit else None

    def get(self, project_id: str, obj_id: str, version: int | None = None) -> Envelope | None:
        with self._lock:
            if version is None:
                versions = [v for (i, v) in self._objects if i == obj_id]
                if not versions:
                    return None
                version = max(versions)
            obj = self._objects.get((obj_id, version))
        return obj if obj is not None and obj.project_id == project_id else None

    def list_latest(self, project_id: str, kind: str | None = None) -> list[Envelope]:
        with self._lock:
            latest: dict[str, Envelope] = {}
            for (obj_id, _), obj in self._objects.items():
                if obj.project_id != project_id:
                    continue
                if kind is not None and obj.object_kind != kind:
                    continue
                if obj_id not in latest or obj.version > latest[obj_id].version:
                    latest[obj_id] = obj
            return list(latest.values())

    def list_versions(self, project_id: str, obj_id: str) -> list[Envelope]:
        with self._lock:
            found = [
                o for (i, _), o in self._objects.items() if i == obj_id and o.project_id == project_id
            ]
        return sorted(found, key=lambda o: o.version, reverse=True)

    # run
    def create_run_once(
        self, project_id: str, key: str, build: Callable[[], Run]
    ) -> tuple[Run, bool]:
        with self._lock:
            existing = self._run_keys.get((project_id, key))
            if existing is not None:
                return self._runs[existing], True
            run = build()
            self._runs[run.run_id] = run
            self._run_keys[(project_id, key)] = run.run_id
            return run, False

    def get_run(self, run_id: str) -> Run | None:
        return self._runs.get(run_id)

    def save_run(self, run: Run) -> None:
        with self._lock:
            self._runs[run.run_id] = run

    def list_runs(self, project_id: str, task_type: TaskType | None = None) -> list[Run]:
        return [
            r for r in self._runs.values()
            if r.project_id == project_id and (task_type is None or r.task_type == task_type)
        ]

    def list_running_runs(self) -> list[Run]:
        return [r for r in self._runs.values() if r.status.value == "RUNNING"]

    # 匯出紀錄
    def add_export_once(
        self, project_id: str, scope: str, payload_hash: str, build: Callable[[], ExportRecord]
    ) -> tuple[ExportRecord, bool]:
        with self._lock:
            existing = self._exports.get(scope)
            if existing is not None:
                if existing[0] != payload_hash:
                    raise VersionConflict("相同的 Idempotency-Key 但內容不同")
                return existing[1], True
            rec = build()
            self._exports[scope] = (payload_hash, rec)
            return rec, False

    def list_exports(self, project_id: str) -> list[ExportRecord]:
        return [r for _, r in self._exports.values() if r.project_id == project_id]

    # 被拒絕請求的紀錄
    def add_audit(self, record: AuditRecord) -> None:
        with self._lock:
            self._audit.append(record)

    def list_audit(self, project_id: str) -> list[AuditRecord]:
        return [r for r in self._audit if r.project_id == project_id]

    # 撤回紀錄
    def add_retraction_once(
        self, project_id: str, evidence_id: str, build: Callable[[], RetractionRecord]
    ) -> tuple[RetractionRecord, bool]:
        with self._lock:
            existing = self._retractions.get((project_id, evidence_id))
            if existing is not None:
                return existing, True
            rec = build()
            self._retractions[(project_id, evidence_id)] = rec
            return rec, False

    def list_retractions(self, project_id: str) -> list[RetractionRecord]:
        return sorted(
            (r for (pid, _), r in self._retractions.items() if pid == project_id),
            key=lambda r: r.at,
        )

    # 模型呼叫
    def add_model_call(self, record: ModelCallRecord) -> None:
        with self._lock:
            self._calls.append(record)

    def list_model_calls(
        self, project_id: str | None = None, run_id: str | None = None
    ) -> list[ModelCallRecord]:
        return [
            c for c in self._calls
            if (project_id is None or c.project_id == project_id)
            and (run_id is None or c.run_id == run_id)
        ]
