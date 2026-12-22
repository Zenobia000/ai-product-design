"""Alembic 環境：連線字串取自環境變數 DATABASE_URL（或 alembic -x url=… 覆寫），不寫進版控。"""

from __future__ import annotations

import os

from alembic import context
from sqlalchemy import create_engine

config = context.config


def _url() -> str:
    url = context.get_x_argument(as_dictionary=True).get("url") or os.environ.get("DATABASE_URL")
    if not url:
        raise SystemExit("請設定環境變數 DATABASE_URL（例：postgresql://user:***@host:5432/db）")
    # SQLAlchemy 要明確指定 psycopg 3 驅動
    return url.replace("postgresql://", "postgresql+psycopg://", 1) if url.startswith(
        "postgresql://"
    ) else url


def run_migrations_online() -> None:
    engine = create_engine(_url())
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=None)
        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()
