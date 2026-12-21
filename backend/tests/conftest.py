"""共用 fixture：記憶體實作＋固定時鐘與 ID（可重現）。"""

from __future__ import annotations

import itertools
import os
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

# 一般測試一律用記憶體實作：即使開發者環境設了 DATABASE_URL，也不能讓測試去碰真的資料庫。
# PostgreSQL 契約測試另用 TEST_DATABASE_URL（見 pg_pool）。
os.environ.pop("DATABASE_URL", None)

from insightdock.core.container import CoreServices, build_core
from insightdock.core.contracts import ProjectMember, ProjectPath
from insightdock.core.model_gateway import BudgetPolicy, RoutingTable
from insightdock.platform.memory.jobs import InMemoryJobQueue
from insightdock.platform.memory.model import FakeModelClient
from insightdock.platform.memory.repository import InMemoryRepository

ROUTES = {"sensitive": "onprem", "unknown": "onprem", "exportable": "onprem"}


@dataclass
class Env:
    core: CoreServices
    queue: InMemoryJobQueue
    model: FakeModelClient
    repo: InMemoryRepository


def make_env(*, budget_limit: float | None = None, cost_per_call: float = 0.0) -> Env:
    counter = itertools.count(1)
    start = datetime(2026, 12, 21, 9, 0, tzinfo=UTC)
    repo, queue, model = InMemoryRepository(), InMemoryJobQueue(), FakeModelClient()
    model.cost_per_call = cost_per_call
    core = build_core(
        repo=repo, queue=queue, model_client=model, routing=RoutingTable(ROUTES),
        clock=lambda: start + timedelta(seconds=next(counter)),
        new_id=lambda prefix: f"{prefix}_{next(counter):04d}",
        budget=BudgetPolicy(budget_limit),
    )
    return Env(core=core, queue=queue, model=model, repo=repo)


@pytest.fixture
def env() -> Env:
    return make_env()


def seed_two_projects(env: Env) -> dict[str, str]:
    """專案甲（alice、bob）、專案乙（carol）。回傳專案名→project_id。"""
    jia, _ = env.core.projects.create_project("alice", "專案甲", ProjectPath.zero_to_one, "k-jia")
    yi, _ = env.core.projects.create_project("carol", "專案乙", ProjectPath.one_to_hundred, "k-yi")
    env.repo.add_member(ProjectMember(project_id=jia.id, user_id="alice"))
    env.repo.add_member(ProjectMember(project_id=jia.id, user_id="bob"))
    env.repo.add_member(ProjectMember(project_id=yi.id, user_id="carol"))
    return {"甲": jia.id, "乙": yi.id}


@pytest.fixture
def two_projects(env: Env) -> dict[str, str]:
    return seed_two_projects(env)


# ---- PostgreSQL（透過 docker compose 的 db）----
def _test_dsn() -> str | None:
    """TEST_DATABASE_URL 指向「伺服器」即可（帳密同 compose 的 db）；測試會自建 insightdock_test。"""
    return os.environ.get("TEST_DATABASE_URL")


@pytest.fixture(scope="session")
def pg_url():
    """建好 insightdock_test、跑 migrations，回傳連線字串。沒設定或連不上就整組跳過（並說明原因）。"""
    dsn = _test_dsn()
    if not dsn:
        pytest.skip("未設定 TEST_DATABASE_URL：PostgreSQL 契約測試略過（docker compose up -d db 後設定）")
    import psycopg
    from alembic import command
    from alembic.config import Config

    base = dsn.rsplit("/", 1)[0]
    try:
        with psycopg.connect(f"{base}/postgres", autocommit=True, connect_timeout=5) as conn:
            # 每次測試 session 都重建，確保 migrations 從頭跑一遍（也驗 migrations 本身）
            conn.execute("DROP DATABASE IF EXISTS insightdock_test WITH (FORCE)")
            conn.execute("CREATE DATABASE insightdock_test")
    except psycopg.OperationalError as exc:
        pytest.skip(f"連不上 PostgreSQL：{exc}")
    test_url = f"{base}/insightdock_test"
    cfg = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    cfg.set_main_option("script_location", str(Path(__file__).resolve().parents[1] / "migrations"))
    old = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = test_url
    try:
        command.upgrade(cfg, "head")
    finally:
        if old is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = old
    return test_url


@pytest.fixture(scope="session")
def pg_pool(pg_url):
    from insightdock.platform.db.pool import make_pool

    pool = make_pool(pg_url, max_size=12)
    yield pool
    pool.close()
