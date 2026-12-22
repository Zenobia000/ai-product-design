"""PostgreSQL 版 Repository：介面與記憶體版相同，唯一性由資料庫約束保證。

約束（見 migrations/versions/0001_initial.py）：
- objects PRIMARY KEY (id, version)          → 寫入層：撞到 VersionConflict
- creations PRIMARY KEY (scope)＋payload_hash → 建立層：同鍵同內容回既有、不同內容 VersionConflict
- uq_round_no (project_id, round_no)         → 撞到 ValidationFailed(param=round_no)
- runs UNIQUE (project_id, idempotency_key)  → 任務層：命中回既有 run

先查再寫會讓並行請求穿透；這裡一律「INSERT … ON CONFLICT／捕捉唯一約束」，由資料庫裁決。
物件以 jsonb 存契約的 JSON 形式（model_dump(mode="json")），讀回時依 kind 還原成契約類別。
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from psycopg.errors import UniqueViolation
from psycopg.types.json import Jsonb
from psycopg_pool import ConnectionPool

from insightdock.core.contracts import (
    OBJECT_KINDS,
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


def _obj(row: dict[str, Any]) -> Envelope:
    return OBJECT_KINDS[row["kind"]].model_validate(row["data"])


class PostgresRepository:
    def __init__(self, pool: ConnectionPool) -> None:
        self._pool = pool

    def _conn(self):
        return self._pool.connection()

    # ---- 成員 ----
    def add_member(self, member: ProjectMember) -> None:
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO members (project_id, user_id, role) VALUES (%s, %s, %s) "
                "ON CONFLICT (project_id, user_id) DO UPDATE SET role = EXCLUDED.role",
                (member.project_id, member.user_id, member.role),
            )

    def get_member(self, project_id: str, user_id: str) -> ProjectMember | None:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT project_id, user_id, role FROM members WHERE project_id=%s AND user_id=%s",
                (project_id, user_id),
            ).fetchone()
        return ProjectMember(project_id=row[0], user_id=row[1], role=row[2]) if row else None

    def project_ids_of(self, user_id: str) -> list[str]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT project_id FROM members WHERE user_id=%s ORDER BY project_id", (user_id,)
            ).fetchall()
        return [r[0] for r in rows]

    # ---- 版本化物件 ----
    @staticmethod
    def _insert_object(conn, obj: Envelope) -> None:
        try:
            conn.execute(
                "INSERT INTO objects (id, version, project_id, kind, created_at, data) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (obj.id, obj.version, obj.project_id, obj.object_kind, obj.created_at,
                 Jsonb(obj.model_dump(mode="json"))),
            )
        except UniqueViolation as exc:
            if exc.diag.constraint_name == "uq_round_no":
                no = obj.model_dump().get("round_no")
                raise ValidationFailed(f"第 {no} 輪已存在", param=["round_no"]) from exc
            raise VersionConflict(f"{obj.id}@{obj.version} 已存在") from exc

    def append_version(self, obj: Envelope) -> None:
        with self._conn() as conn:
            self._insert_object(conn, obj)

    def create_once(
        self, scope: str, payload_hash: str, build: Callable[[], Envelope]
    ) -> tuple[Envelope, bool]:
        obj = build()
        with self._conn() as conn:
            claimed = conn.execute(
                "INSERT INTO creations (scope, payload_hash, obj_id, version) "
                "VALUES (%s, %s, %s, %s) ON CONFLICT (scope) DO NOTHING RETURNING scope",
                (scope, payload_hash, obj.id, obj.version),
            ).fetchone()
            if claimed:
                self._insert_object(conn, obj)  # 失敗會連同上面的 creations 一起回滾
                return obj, False
            existing = conn.execute(
                "SELECT c.payload_hash, o.kind, o.data FROM creations c "
                "JOIN objects o ON o.id = c.obj_id AND o.version = c.version WHERE c.scope=%s",
                (scope,),
            ).fetchone()
        stored_hash, kind, data = existing
        if stored_hash != payload_hash:
            raise VersionConflict("相同的 Idempotency-Key 但內容不同")
        return OBJECT_KINDS[kind].model_validate(data), True

    def find_created(self, scope: str) -> Envelope | None:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT o.kind, o.data FROM creations c "
                "JOIN objects o ON o.id = c.obj_id AND o.version = c.version WHERE c.scope=%s",
                (scope,),
            ).fetchone()
        return OBJECT_KINDS[row[0]].model_validate(row[1]) if row else None

    def get(self, project_id: str, obj_id: str, version: int | None = None) -> Envelope | None:
        sql = "SELECT kind, data FROM objects WHERE id=%s AND project_id=%s"
        args: list[Any] = [obj_id, project_id]
        if version is not None:
            sql += " AND version=%s"
            args.append(version)
        sql += " ORDER BY version DESC LIMIT 1"
        with self._conn() as conn:
            row = conn.execute(sql, args).fetchone()
        return OBJECT_KINDS[row[0]].model_validate(row[1]) if row else None

    def list_latest(self, project_id: str, kind: str | None = None) -> list[Envelope]:
        sql = "SELECT DISTINCT ON (id) kind, data FROM objects WHERE project_id=%s"
        args: list[Any] = [project_id]
        if kind is not None:
            sql += " AND kind=%s"
            args.append(kind)
        sql += " ORDER BY id, version DESC"
        with self._conn() as conn:
            rows = conn.execute(sql, args).fetchall()
        return [OBJECT_KINDS[k].model_validate(d) for k, d in rows]

    def list_versions(self, project_id: str, obj_id: str) -> list[Envelope]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT kind, data FROM objects WHERE project_id=%s AND id=%s ORDER BY version DESC",
                (project_id, obj_id),
            ).fetchall()
        return [OBJECT_KINDS[k].model_validate(d) for k, d in rows]

    # ---- run ----
    def create_run_once(
        self, project_id: str, key: str, build: Callable[[], Run]
    ) -> tuple[Run, bool]:
        run = build()
        with self._conn() as conn:
            inserted = conn.execute(
                "INSERT INTO runs (run_id, project_id, task_type, idempotency_key, status, "
                "created_at, updated_at, data) VALUES (%s,%s,%s,%s,%s,%s,%s,%s) "
                "ON CONFLICT ON CONSTRAINT uq_runs_task_key DO NOTHING RETURNING run_id",
                (run.run_id, project_id, run.task_type.value, key, run.status.value,
                 run.created_at, run.updated_at, Jsonb(run.model_dump(mode="json"))),
            ).fetchone()
            if inserted:
                return run, False
            row = conn.execute(
                "SELECT data FROM runs WHERE project_id=%s AND idempotency_key=%s", (project_id, key)
            ).fetchone()
        return Run.model_validate(row[0]), True

    def get_run(self, run_id: str) -> Run | None:
        with self._conn() as conn:
            row = conn.execute("SELECT data FROM runs WHERE run_id=%s", (run_id,)).fetchone()
        return Run.model_validate(row[0]) if row else None

    def save_run(self, run: Run) -> None:
        with self._conn() as conn:
            conn.execute(
                "UPDATE runs SET status=%s, updated_at=%s, data=%s WHERE run_id=%s",
                (run.status.value, run.updated_at, Jsonb(run.model_dump(mode="json")), run.run_id),
            )

    def list_runs(self, project_id: str, task_type: TaskType | None = None) -> list[Run]:
        sql = "SELECT data FROM runs WHERE project_id=%s"
        args: list[Any] = [project_id]
        if task_type is not None:
            sql += " AND task_type=%s"
            args.append(task_type.value)
        sql += " ORDER BY created_at, run_id"
        with self._conn() as conn:
            rows = conn.execute(sql, args).fetchall()
        return [Run.model_validate(r[0]) for r in rows]

    def list_running_runs(self) -> list[Run]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT data FROM runs WHERE status = 'RUNNING' ORDER BY created_at, run_id"
            ).fetchall()
        return [Run.model_validate(r[0]) for r in rows]

    # ---- 匯出紀錄 ----
    def add_export_once(
        self, project_id: str, scope: str, payload_hash: str, build: Callable[[], ExportRecord]
    ) -> tuple[ExportRecord, bool]:
        rec = build()
        with self._conn() as conn:
            inserted = conn.execute(
                "INSERT INTO exports (scope, project_id, payload_hash, at, data) "
                "VALUES (%s,%s,%s,%s,%s) ON CONFLICT (scope) DO NOTHING RETURNING scope",
                (scope, project_id, payload_hash, rec.at, Jsonb(rec.model_dump(mode="json"))),
            ).fetchone()
            if inserted:
                return rec, False
            row = conn.execute(
                "SELECT payload_hash, data FROM exports WHERE scope=%s", (scope,)
            ).fetchone()
        if row[0] != payload_hash:
            raise VersionConflict("相同的 Idempotency-Key 但內容不同")
        return ExportRecord.model_validate(row[1]), True

    def list_exports(self, project_id: str) -> list[ExportRecord]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT data FROM exports WHERE project_id=%s ORDER BY at, scope",
                (project_id,),
            ).fetchall()
        return [ExportRecord.model_validate(r[0]) for r in rows]

    # ---- 被拒絕請求的紀錄 ----
    def add_audit(self, record: AuditRecord) -> None:
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO audit_log (project_id, at, data) VALUES (%s,%s,%s)",
                (record.project_id, record.at, Jsonb(record.model_dump(mode="json"))),
            )

    def list_audit(self, project_id: str) -> list[AuditRecord]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT data FROM audit_log WHERE project_id=%s ORDER BY seq", (project_id,)
            ).fetchall()
        return [AuditRecord.model_validate(r[0]) for r in rows]

    # ---- 撤回紀錄 ----
    def add_retraction_once(
        self, project_id: str, evidence_id: str, build: Callable[[], RetractionRecord]
    ) -> tuple[RetractionRecord, bool]:
        rec = build()
        with self._conn() as conn:
            inserted = conn.execute(
                "INSERT INTO retractions (project_id, evidence_id, at, data) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT (project_id, evidence_id) DO NOTHING RETURNING evidence_id",
                (project_id, evidence_id, rec.at, Jsonb(rec.model_dump(mode="json"))),
            ).fetchone()
            if inserted:
                return rec, False
            row = conn.execute(
                "SELECT data FROM retractions WHERE project_id=%s AND evidence_id=%s",
                (project_id, evidence_id),
            ).fetchone()
        return RetractionRecord.model_validate(row[0]), True

    def list_retractions(self, project_id: str) -> list[RetractionRecord]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT data FROM retractions WHERE project_id=%s ORDER BY at, evidence_id",
                (project_id,),
            ).fetchall()
        return [RetractionRecord.model_validate(r[0]) for r in rows]

    # ---- 模型呼叫紀錄（內容不入紀錄）----
    def add_model_call(self, record: ModelCallRecord) -> None:
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO model_calls (call_id, project_id, run_id, called_at, data) "
                "VALUES (%s,%s,%s,%s,%s)",
                (record.call_id, record.project_id, record.run_id, record.called_at,
                 Jsonb(record.model_dump(mode="json"))),
            )

    def list_model_calls(
        self, project_id: str | None = None, run_id: str | None = None
    ) -> list[ModelCallRecord]:
        sql, args = "SELECT data FROM model_calls WHERE TRUE", []
        if project_id is not None:
            sql += " AND project_id=%s"
            args.append(project_id)
        if run_id is not None:
            sql += " AND run_id=%s"
            args.append(run_id)
        sql += " ORDER BY seq"
        with self._conn() as conn:
            rows = conn.execute(sql, args).fetchall()
        return [ModelCallRecord.model_validate(r[0]) for r in rows]

    # ---- 測試用 ----
    def truncate_all(self) -> None:
        """清空全部資料表（只給測試用；正式環境不會呼叫）。"""
        with self._conn() as conn:
            conn.execute(
                "TRUNCATE members, objects, creations, runs, model_calls, exports, retractions, audit_log, jobs "
                "RESTART IDENTITY"
            )

