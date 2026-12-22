"""LiteLLM 版客戶端：不連真的模型，注入 completion 替身驗錯誤對應與閘道整合。"""

import os
import types

import pytest

pytest.importorskip("litellm", reason="未安裝 litellm（pip install -e '.[llm]'）")
import litellm  # noqa: E402

from insightdock.core.contracts import Route, RunStatus, Sensitivity, TaskType  # noqa: E402
from insightdock.core.errors import DomainError, LocalModelUnavailable  # noqa: E402
from insightdock.platform.llm.litellm_client import LiteLLMClient  # noqa: E402

from ..conftest import ROUTES, make_env, seed_two_projects  # noqa: E402
from ..support import make_human_evidence, make_issue, make_round, onprem_analysis_handler  # noqa: E402


def _resp(text="分析結果", tokens=42):
    msg = types.SimpleNamespace(content=text)
    return types.SimpleNamespace(
        choices=[types.SimpleNamespace(message=msg)],
        usage=types.SimpleNamespace(total_tokens=tokens),
    )


def _client(completion):
    return LiteLLMClient(model="ollama/qwen3-vl:8b", api_base="http://localhost:11434", completion=completion)


def test_success_maps_text_tokens_latency_and_cost():
    seen = {}

    def completion(**kwargs):
        seen.update(kwargs)
        return _resp()

    out = _client(completion).complete(Route.onprem, "請分析")
    assert (out.text, out.tokens, out.cost) == ("分析結果", 42, 0.0)
    assert out.latency_ms >= 0
    assert seen["model"] == "ollama/qwen3-vl:8b" and seen["api_base"] == "http://localhost:11434"
    assert seen["messages"] == [{"role": "user", "content": "請分析"}]


@pytest.mark.parametrize(
    "exc",
    [
        litellm.exceptions.APIConnectionError(message="refused", llm_provider="ollama", model="m"),
        litellm.exceptions.Timeout(message="slow", model="m", llm_provider="ollama"),
        litellm.exceptions.ServiceUnavailableError(message="down", llm_provider="ollama", model="m"),
    ],
)
def test_connection_problems_become_local_model_unavailable(exc):
    def completion(**_):
        raise exc

    with pytest.raises(LocalModelUnavailable):
        _client(completion).complete(Route.onprem, "x")


def test_a_bad_request_is_not_reported_as_the_local_model_being_down():
    def completion(**_):
        raise litellm.exceptions.BadRequestError(message="bad", model="m", llm_provider="ollama")

    with pytest.raises(DomainError) as exc:
        _client(completion).complete(Route.onprem, "x")
    assert not isinstance(exc.value, LocalModelUnavailable)


def test_external_route_is_refused_without_calling_anything():
    called = []
    with pytest.raises(DomainError):
        _client(lambda **kw: called.append(kw)).complete(Route.external, "x")
    assert called == []


def test_gateway_with_the_litellm_client_never_goes_external_when_the_model_is_down():
    from insightdock.core.container import build_core
    from insightdock.core.model_gateway import RoutingTable
    from insightdock.platform.memory.jobs import InMemoryJobQueue
    from insightdock.platform.memory.repository import InMemoryRepository

    def down(**_):
        raise litellm.exceptions.APIConnectionError(message="refused", llm_provider="ollama", model="m")

    calls = []
    env = make_env()
    core = build_core(
        repo=env.repo, queue=InMemoryJobQueue(), model_client=_client(lambda **kw: calls.append(kw) or down()),
        routing=RoutingTable(ROUTES), clock=env.core.gateway._clock, new_id=env.core.gateway._new_id,
    )
    env.core = core  # 同一個 repo，換成 LiteLLM 客戶端的閘道
    pid = seed_two_projects(env)["甲"]
    src = make_human_evidence(
        env, "alice", pid, key="s", round_ref=make_round(env, "alice", pid),
        question_ref=make_issue(env, "alice", pid), sensitivity=Sensitivity.sensitive,
    )
    run, _ = core.runs.create_run("alice", pid, TaskType.onprem_analysis, [src.ref])
    failed = core.runs.execute_next({TaskType.onprem_analysis: onprem_analysis_handler(env)})
    assert failed.run_id == run.run_id and failed.status == RunStatus.ERROR and "地端" in failed.error_reason
    assert len(calls) == 1 and all(r.route == Route.onprem for r in env.repo.list_model_calls())
    assert InMemoryRepository  # keep import used


def test_main_switches_clients_by_configuration(monkeypatch):
    from insightdock import main
    from insightdock.platform.memory.model import FakeModelClient

    monkeypatch.delenv("INSIGHTDOCK_MODEL_CLIENT", raising=False)
    assert isinstance(main._model_client(), FakeModelClient)  # 預設替身
    monkeypatch.setenv("INSIGHTDOCK_MODEL_CLIENT", "litellm")
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://host.docker.internal:11434")
    client = main._model_client()
    assert isinstance(client, LiteLLMClient) and client._api_base == "http://host.docker.internal:11434"
    monkeypatch.setenv("INSIGHTDOCK_MODEL_CLIENT", "bogus")
    with pytest.raises(ValueError):
        main._model_client()


@pytest.mark.local_model
@pytest.mark.skipif(not os.environ.get("RUN_LOCAL_MODEL"), reason="需要本機 Ollama：設 RUN_LOCAL_MODEL=1")
def test_real_local_model_round_trip():
    client = LiteLLMClient(
        model=os.environ.get("OLLAMA_MODEL", "ollama/qwen3-vl:8b"),
        api_base=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434"),
    )
    out = client.complete(Route.onprem, "用一句話說：你好")
    assert out.text and out.tokens > 0


# ---- system＋schema（結構化輸出）----
def test_request_without_system_or_schema_is_unchanged():
    seen = {}
    _client(lambda **kw: seen.update(kw) or _resp()).complete(Route.onprem, "請分析")
    assert seen["messages"] == [{"role": "user", "content": "請分析"}]
    assert "response_format" not in seen and "temperature" not in seen


def test_system_message_comes_first_and_schema_becomes_strict_json_schema():
    seen = {}
    schema = {"type": "object", "properties": {"x": {"type": "string"}}, "required": ["x"]}
    _client(lambda **kw: seen.update(kw) or _resp('{"x":"a"}')).complete(
        Route.onprem, "請分析", system="你是預檢助手", schema=schema
    )
    assert seen["messages"] == [
        {"role": "system", "content": "你是預檢助手"},
        {"role": "user", "content": "請分析"},
    ]
    assert seen["response_format"] == {
        "type": "json_schema", "json_schema": {"name": "output", "schema": schema, "strict": True},
    }
    assert seen["temperature"] == 0
