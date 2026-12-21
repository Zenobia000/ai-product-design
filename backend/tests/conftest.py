"""共用 fixture：記憶體實作＋固定時鐘與 ID（可重現）。"""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import pytest

from insightdock.core.container import CoreServices, build_core
from insightdock.core.contracts import ProjectMember, ProjectPath
from insightdock.core.model_gateway import RoutingTable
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


@pytest.fixture
def env() -> Env:
    counter = itertools.count(1)
    start = datetime(2026, 12, 21, 9, 0, tzinfo=UTC)
    repo, queue, model = InMemoryRepository(), InMemoryJobQueue(), FakeModelClient()
    core = build_core(
        repo=repo, queue=queue, model_client=model, routing=RoutingTable(ROUTES),
        clock=lambda: start + timedelta(seconds=next(counter)),
        new_id=lambda prefix: f"{prefix}_{next(counter):04d}",
    )
    return Env(core=core, queue=queue, model=model, repo=repo)


@pytest.fixture
def two_projects(env: Env) -> dict[str, str]:
    """專案甲（alice 有匯出授權、bob 沒有）、專案乙（carol）。回傳專案名→project_id。"""
    jia, _ = env.core.projects.create_project("alice", "專案甲", ProjectPath.zero_to_one, "k-jia")
    yi, _ = env.core.projects.create_project("carol", "專案乙", ProjectPath.one_to_hundred, "k-yi")
    env.repo.add_member(ProjectMember(project_id=jia.id, user_id="alice", can_export_evidence=True))
    env.repo.add_member(ProjectMember(project_id=jia.id, user_id="bob"))
    env.repo.add_member(ProjectMember(project_id=yi.id, user_id="carol", can_export_evidence=True))
    return {"甲": jia.id, "乙": yi.id}
