"""撤回紀錄（FR-CORE-15）。

retractions PRIMARY KEY (project_id, evidence_id)：同一個證據物件只會有一筆撤回紀錄，
重複撤回回傳既有的（由資料庫裁決，不靠先查再寫）。

Revision ID: 0002
Revises: 0001
"""
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    # 輪次的「狀態版本」（review_flag）與原版同號：唯一約束只管首版（v1），不同輪次不得重號
    op.execute("DROP INDEX uq_round_no")
    op.execute("""
        CREATE UNIQUE INDEX uq_round_no
        ON objects (project_id, ((data->>'round_no')::integer))
        WHERE kind = 'round' AND version = 1""")
    op.execute("""
        CREATE TABLE retractions (
            project_id  text        NOT NULL,
            evidence_id text        NOT NULL,
            at          timestamptz NOT NULL,
            data        jsonb       NOT NULL,
            PRIMARY KEY (project_id, evidence_id)
        )""")


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS retractions")
    op.execute("DROP INDEX uq_round_no")
    op.execute("""
        CREATE UNIQUE INDEX uq_round_no
        ON objects (project_id, ((data->>'round_no')::integer))
        WHERE kind = 'round'""")
