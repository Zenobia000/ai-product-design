"""API 進入點：掛 router、組裝依賴。

目前組裝記憶體實作（platform/memory）；PostgreSQL 版（platform/db）待 Docker 就緒後接上。
啟動：uvicorn insightdock.main:app
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from fastapi import FastAPI

from insightdock import settings
from insightdock.core.api import build_router, install_error_handlers
from insightdock.core.container import CoreServices, build_core
from insightdock.core.model_gateway import RoutingTable
from insightdock.demo import build_demo_router
from insightdock.modules.cmpr.api import build_router as build_cmpr_router
from insightdock.modules.cmpr.service import ComparisonService
from insightdock.modules.plan.api import build_router as build_plan_router
from insightdock.modules.plan.service import PlanService
from insightdock.modules.reds.api import build_router as build_reds_router
from insightdock.modules.reds.service import RedsService
from insightdock.modules.tria.api import build_router as build_tria_router
from insightdock.modules.tria.service import TriaService
from insightdock.platform.memory.jobs import InMemoryJobQueue
from insightdock.platform.memory.model import FakeModelClient
from insightdock.platform.memory.repository import InMemoryRepository


def _now() -> datetime:
    return datetime.now(UTC)


def _new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def build_services() -> CoreServices:
    return build_core(
        repo=InMemoryRepository(),
        queue=InMemoryJobQueue(),
        model_client=FakeModelClient(),
        routing=RoutingTable(settings.load_routing()),
        clock=_now,
        new_id=_new_id,
    )


def seed_demo(core: CoreServices) -> None:
    """兩個專案、三個帳號（見 configs/demo-accounts.yaml）。"""
    from insightdock.core.contracts import ProjectPath

    owners: dict[str, str] = {}  # 專案名 → 建立者；其餘帳號由建立者邀請加入
    ids: dict[str, str] = {}
    for acct in settings.load_demo_accounts():
        for name in acct.get("projects", []):
            if name not in ids:
                project, _ = core.projects.create_project(
                    acct["user_id"], name, ProjectPath.zero_to_one, f"seed:{name}"
                )
                ids[name], owners[name] = project.id, acct["user_id"]
            elif acct["user_id"] != owners[name]:
                core.projects.add_member(owners[name], ids[name], acct["user_id"])


def create_app() -> FastAPI:
    core = build_services()
    seed_demo(core)
    app = FastAPI(title="InsightDock demo API")
    install_error_handlers(app)
    app.include_router(build_router(core))
    app.include_router(build_demo_router(settings.load_demo_accounts()))
    app.include_router(build_plan_router(PlanService(core.objects, core.access)))
    tria = TriaService(core.objects, core.access)
    app.include_router(build_tria_router(tria))
    reds = RedsService(core.objects, core.access, core.decisions, tria)
    app.include_router(build_reds_router(reds))
    app.include_router(
        build_cmpr_router(
            ComparisonService(core.objects, core.access, core.decisions, reds, tria)
        )
    )
    return app


app = create_app()
