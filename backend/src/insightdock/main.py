"""API 進入點：掛 router、組裝依賴。

組裝依賴：設了 DATABASE_URL 用 PostgreSQL（platform/db），否則用記憶體（platform/memory）。
啟動：uvicorn insightdock.main:app
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from fastapi import FastAPI

from insightdock import seed_loader, settings
from insightdock.core.api import build_router, install_error_handlers
from insightdock.core.container import CoreServices, build_core
from insightdock.core.model_gateway import BudgetPolicy, RoutingTable
from insightdock.demo import build_demo_router
from insightdock.modules.cmpr.api import build_router as build_cmpr_router
from insightdock.modules.cmpr.service import ComparisonService
from insightdock.modules.dlvr.api import build_router as build_dlvr_router
from insightdock.modules.dlvr.service import DeliverableService
from insightdock.modules.kick.api import build_router as build_kick_router
from insightdock.modules.kick.service import KickService
from insightdock.modules.plan.api import build_router as build_plan_router
from insightdock.modules.plan.service import PlanService
from insightdock.modules.prec.api import build_router as build_prec_router
from insightdock.modules.prec.service import PrecheckService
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


def _model_client():
    """依 configs/model-routing.yaml 的 model.client 切換：fake（替身，預設）或 litellm（Ollama）。"""
    cfg = settings.load_model_config()
    if cfg["client"] == "litellm":
        from insightdock.platform.llm.litellm_client import LiteLLMClient

        return LiteLLMClient(
            model=cfg["model"], api_base=cfg.get("api_base"), timeout=float(cfg.get("timeout", 120))
        )
    if cfg["client"] != "fake":
        raise ValueError(f"model.client 只能是 fake 或 litellm，收到：{cfg['client']}")
    return FakeModelClient()  # 不呼叫任何模型


def build_services() -> CoreServices:
    """有 DATABASE_URL 就用 PostgreSQL（連線池、資料表任務佇列），否則用記憶體（測試與無 Docker 的本機開發）。"""
    url = settings.database_url()
    if url:
        from insightdock.platform.db.jobs import PostgresJobQueue
        from insightdock.platform.db.pool import make_pool
        from insightdock.platform.db.repository import PostgresRepository

        pool = make_pool(url)
        repo, queue = PostgresRepository(pool), PostgresJobQueue(pool)
    else:
        repo, queue = InMemoryRepository(), InMemoryJobQueue()
    return build_core(
        repo=repo,
        queue=queue,
        model_client=_model_client(),
        routing=RoutingTable(settings.load_routing()),
        budget=BudgetPolicy(settings.load_budget_limit()),
        clock=_now,
        new_id=_new_id,
    )


def seed_demo(core: CoreServices) -> None:
    """載入 demo 種子（冪等）。內容與帳號見 configs/demo-accounts.yaml、backend/seed/。"""
    seed_loader.seed_demo(
        core, settings.load_demo_projects(), settings.load_demo_accounts(), settings.seed_dir()
    )


def create_app() -> FastAPI:
    core = build_services()
    seed_demo(core)
    app = FastAPI(title="InsightDock demo API")
    install_error_handlers(app, core.audit)
    app.include_router(build_router(core))
    app.include_router(build_demo_router(settings.load_demo_accounts()))
    app.include_router(build_plan_router(PlanService(core.objects, core.access)))
    app.include_router(
        build_kick_router(KickService(core.objects, core.access, core.projects, _now))
    )
    app.include_router(build_prec_router(PrecheckService(core.objects, core.access, core.runs)))
    tria = TriaService(core.objects, core.access)
    app.include_router(build_tria_router(tria))
    reds = RedsService(core.objects, core.access, core.decisions, tria)
    app.include_router(build_reds_router(reds))
    app.include_router(
        build_dlvr_router(
            DeliverableService(
                core.objects, core.access, core.runs, core.decisions, core.exports
            )
        )
    )
    app.include_router(
        build_cmpr_router(
            ComparisonService(core.objects, core.access, core.decisions, reds, tria)
        )
    )
    return app


app = create_app()
