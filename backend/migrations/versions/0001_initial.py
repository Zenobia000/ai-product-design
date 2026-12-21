"""初始結構：物件、建立層鍵、成員、run、匯出紀錄、模型呼叫紀錄、任務表。

唯一性一律由資料庫約束保證（ADR-004 規則 6；T43 審查）：
- objects PRIMARY KEY (id, version)               寫入層
- creations PRIMARY KEY (scope) ＋ payload_hash    建立層（scope = 專案＋物件種類＋鍵；同鍵不同內容比對 hash）
- uq_round_no  (project_id, round_no)             同專案輪次不重號
- uq_runs_task_key (project_id, idempotency_key)  任務層
- exports PRIMARY KEY (scope = 專案＋操作者＋鍵) ＋ payload_hash  匯出紀錄：他人不能借用別人的鍵

Revision ID: 0001
Revises:
"""
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE members (
            project_id text NOT NULL,
            user_id    text NOT NULL,
            role       text,
            PRIMARY KEY (project_id, user_id)
        )""")
    op.execute("CREATE INDEX ix_members_user ON members (user_id)")

    op.execute("""
        CREATE TABLE objects (
            id         text        NOT NULL,
            version    integer     NOT NULL CHECK (version >= 1),
            project_id text        NOT NULL,
            kind       text        NOT NULL,
            created_at timestamptz NOT NULL,
            data       jsonb       NOT NULL,
            PRIMARY KEY (id, version)
        )""")
    op.execute("CREATE INDEX ix_objects_project_kind ON objects (project_id, kind)")
    op.execute("""
        CREATE UNIQUE INDEX uq_round_no
        ON objects (project_id, ((data->>'round_no')::integer))
        WHERE kind = 'round'""")

    op.execute("""
        CREATE TABLE creations (
            scope        text    PRIMARY KEY,
            payload_hash text    NOT NULL,
            obj_id       text    NOT NULL,
            version      integer NOT NULL
        )""")

    op.execute("""
        CREATE TABLE runs (
            run_id          text        PRIMARY KEY,
            project_id      text        NOT NULL,
            task_type       text        NOT NULL,
            idempotency_key text        NOT NULL,
            status          text        NOT NULL,
            created_at      timestamptz NOT NULL,
            updated_at      timestamptz NOT NULL,
            data            jsonb       NOT NULL,
            CONSTRAINT uq_runs_task_key UNIQUE (project_id, idempotency_key)
        )""")
    op.execute("CREATE INDEX ix_runs_project_type ON runs (project_id, task_type)")

    op.execute("""
        CREATE TABLE model_calls (
            seq        bigserial   PRIMARY KEY,
            call_id    text        NOT NULL UNIQUE,
            project_id text        NOT NULL,
            run_id     text        NOT NULL,
            called_at  timestamptz NOT NULL,
            data       jsonb       NOT NULL
        )""")
    op.execute("CREATE INDEX ix_model_calls_run ON model_calls (run_id)")
    op.execute("CREATE INDEX ix_model_calls_project ON model_calls (project_id)")

    op.execute("""
        CREATE TABLE exports (
            scope        text        PRIMARY KEY,   -- 專案＋操作者＋Idempotency-Key
            project_id   text        NOT NULL,
            payload_hash text        NOT NULL,      -- 同鍵不同內容要擋（VersionConflict）
            at           timestamptz NOT NULL,
            data         jsonb       NOT NULL
        )""")
    op.execute("CREATE INDEX ix_exports_project ON exports (project_id, at)")

    op.execute("""
        CREATE TABLE jobs (
            id          bigserial   PRIMARY KEY,
            run_id      text        NOT NULL,
            enqueued_at timestamptz NOT NULL DEFAULT now()
        )""")


def downgrade() -> None:
    for table in ("jobs", "exports", "model_calls", "runs", "creations", "objects", "members"):
        op.execute(f"DROP TABLE IF EXISTS {table}")
