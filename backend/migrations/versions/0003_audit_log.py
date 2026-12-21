"""被拒絕請求的紀錄表（M1 的非匯出部分；NFR-CORE-05：重啟後可查）。

Revision ID: 0003
Revises: 0002
"""
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("""
        CREATE TABLE audit_log (
            seq        bigserial   PRIMARY KEY,
            project_id text        NOT NULL,
            at         timestamptz NOT NULL,
            data       jsonb       NOT NULL
        )""")
    op.execute("CREATE INDEX ix_audit_log_project ON audit_log (project_id, seq)")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS audit_log")
