"""打真的本機模型（Ollama）：只有設了 RUN_LOCAL_MODEL=1 才執行，不進預設 CI。

前置：本機有 Ollama，且已 `ollama pull qwen3-vl:8b-instruct`（見 docs/ai/local-model-recommendation.md）。
驗的是「結構化輸出真的把需求項限制在輸入的證據內」與「處理器接得上真模型」，不是模型品質（品質見 evals/）。
L10（數字照抄）是啟發式，真模型偶爾會算出新數字，所以這裡不當硬斷言，只印出來。
"""

import itertools
import os
from datetime import UTC, datetime, timedelta

import pytest

from insightdock.core.container import build_core
from insightdock.core.contracts import DocType, RunStatus
from insightdock.core.model_gateway import RoutingTable
from insightdock.platform.llm.litellm_client import LiteLLMClient
from insightdock.platform.memory.jobs import InMemoryJobQueue
from insightdock.platform.memory.repository import InMemoryRepository

from ..conftest import ROUTES, Env
from ..dlvr_support import make_dlvr_world

pytestmark = pytest.mark.skipif(
    os.environ.get("RUN_LOCAL_MODEL") != "1", reason="需要本機 Ollama：設 RUN_LOCAL_MODEL=1"
)


def test_the_real_local_model_produces_three_drafts_with_valid_citations():
    counter = itertools.count(1)
    start = datetime(2026, 12, 21, 9, 0, tzinfo=UTC)
    repo, queue = InMemoryRepository(), InMemoryJobQueue()
    client = LiteLLMClient(
        model=os.environ.get("INSIGHTDOCK_MODEL", "ollama_chat/qwen3-vl:8b-instruct"),
        api_base=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434"),
        timeout=float(os.environ.get("INSIGHTDOCK_MODEL_TIMEOUT", "300")),
    )
    core = build_core(
        repo=repo, queue=queue, model_client=client, routing=RoutingTable(ROUTES),
        clock=lambda: start + timedelta(seconds=next(counter)),
        new_id=lambda prefix: f"{prefix}_{next(counter):04d}",
    )
    env = Env(core=core, queue=queue, model=None, repo=repo)  # type: ignore[arg-type]
    world = make_dlvr_world(env)
    view, _ = world.start()
    world.run_worker()
    out = world.service.get_delivery("alice", world.pid, view.run.run_id)
    assert out.run.status == RunStatus.DONE, out.run.error_reason
    assert {d.deliverable.doc_type for d in out.drafts} == set(DocType)
    for d in out.drafts:
        assert d.deliverable.origin.value == "ai_draft"
        assert d.deliverable.review_status.value == "unreviewed"  # 模型沒有權限改
        assert not [f for f in d.failures if f.startswith(("L3", "L4", "L5"))], d.failures
        print(d.deliverable.doc_type.value, ascii(d.label), ascii(d.failures))  # L10 只印出，不當硬斷言
    requirements = next(d for d in out.drafts if d.deliverable.doc_type == DocType.requirements)
    assert all(c.traceable and not c.failures for c in requirements.item_checks)
    (call,) = repo.list_model_calls(run_id=view.run.run_id)
    assert call.route.value == "onprem" and call.outcome.value == "ok" and call.tokens > 0
