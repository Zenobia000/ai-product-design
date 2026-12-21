"""打真的本機模型（Ollama）：只有設了 RUN_LOCAL_MODEL=1 才執行，不進預設 CI。

前置：本機有 Ollama，且已 `ollama pull qwen3-vl:8b-instruct`（見 docs/ai/local-model-recommendation.md）。
驗的是「結構化輸出真的把模型限制在輸入的步驟內」與「處理器接得上真模型」，不是模型品質（品質見 evals/）。
"""

import os

import pytest

from insightdock.core.container import build_core
from insightdock.core.contracts import RunStatus
from insightdock.core.model_gateway import RoutingTable
from insightdock.modules.prec.checks import check_issue
from insightdock.platform.llm.litellm_client import LiteLLMClient
from insightdock.platform.memory.jobs import InMemoryJobQueue
from insightdock.platform.memory.repository import InMemoryRepository

from ..conftest import ROUTES, Env
from ..prec_support import make_prec_world

pytestmark = pytest.mark.skipif(
    os.environ.get("RUN_LOCAL_MODEL") != "1", reason="需要本機 Ollama：設 RUN_LOCAL_MODEL=1"
)


def test_the_real_local_model_returns_candidates_that_only_cite_steps_that_succeeded():
    import itertools
    from datetime import UTC, datetime, timedelta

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
    world = make_prec_world(env)
    view, _ = world.start()
    world.run_worker()
    out = world.service.get("alice", world.pid, view.run.run_id)
    assert out.run.status in (RunStatus.DONE, RunStatus.PARTIAL), out.run.error_reason
    trace = [s.model_dump(mode="json") for s in out.report.trace]
    for c in out.candidates:
        fails = check_issue(
            {**c.issue.model_dump(mode="json")}, trace, world.prototype.ref.model_dump(), view.run.run_id
        )
        assert fails == [], fails  # 結構化輸出把模型限制在成功的步驟內，斷言全過
        assert c.default_selected
    (call,) = repo.list_model_calls(run_id=view.run.run_id)  # 真的呼叫過一次，路徑是本機模型
    assert call.route.value == "onprem" and call.outcome.value == "ok" and call.tokens > 0
    assert out.report.status.value == "PARTIAL"  # 種子操作紀錄有被擋與逾時的步驟，狀態由程式判定
