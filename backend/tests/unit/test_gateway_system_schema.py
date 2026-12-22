"""閘道的 system／schema 轉傳與假客戶端的固定回應（PREC 提示詞設計用）。"""

from insightdock.core.contracts import Route, Sensitivity

SCHEMA = {"type": "object", "properties": {"trace_step_ids": {"type": "array"}}}


def test_gateway_passes_system_and_schema_through_unchanged(env):
    env.model.queue_response({"trace_step_ids": ["step-01"]})
    result = env.core.gateway.complete(
        project_id="p", run_id="r", sensitivity=Sensitivity.sensitive, prompt="操作紀錄",
        system="你是預檢助手", schema=SCHEMA,
    )
    assert result.text == '{"trace_step_ids": ["step-01"]}'
    (req,) = env.model.requests
    assert (req["system"], req["schema"], req["prompt"], req["route"]) == (
        "你是預檢助手", SCHEMA, "操作紀錄", Route.onprem,
    )


def test_defaults_keep_the_old_behaviour(env):
    out = env.core.gateway.complete(
        project_id="p", run_id="r", sensitivity=Sensitivity.unknown, prompt="x"
    )
    assert out.text == "[fake:onprem] 已分析"
    assert env.model.requests[0]["system"] is None and env.model.requests[0]["schema"] is None
    assert env.model.calls == [(Route.onprem, "x")]  # 原本的 calls 形狀沒變


def test_queued_responses_are_fifo_and_then_fall_back_to_the_default(env):
    env.model.queue_response("第一個")
    env.model.queue_response(["a", "b"])  # list 會轉成 JSON
    texts = [
        env.core.gateway.complete(
            project_id="p", run_id="r", sensitivity=Sensitivity.unknown, prompt="x"
        ).text
        for _ in range(3)
    ]
    assert texts == ["第一個", '["a", "b"]', "[fake:onprem] 已分析"]


def test_call_records_still_never_contain_the_prompt_system_or_response(env):
    secret_system, secret_prompt = "系統提示ZZZ", "受訪者說的機敏內容QQQ"
    env.model.queue_response('{"leak":"回應內容WWW"}')
    env.core.gateway.complete(
        project_id="p", run_id="r", sensitivity=Sensitivity.sensitive, prompt=secret_prompt,
        system=secret_system, schema=SCHEMA,
    )
    dumped = " ".join(c.model_dump_json() for c in env.repo.list_model_calls())
    assert not any(t in dumped for t in (secret_system, secret_prompt, "回應內容WWW"))


# ---- read_run_input：Worker 處理器讀 run 的輸入 ----
def test_handler_can_read_only_the_runs_own_inputs(env, two_projects):
    import pytest

    from insightdock.core.contracts import PrototypeVersion, Ref, TaskType, TestPlan
    from insightdock.core.errors import ReferenceNotFound

    from ..support import make_complete_plan, make_prototype

    pid = two_projects["甲"]
    pv = make_prototype(env, "alice", pid)
    other = make_prototype(env, "alice", pid, key="other")
    plan = make_complete_plan(env, "alice", pid, pv)
    run, _ = env.core.runs.create_run("alice", pid, TaskType.precheck, [plan.ref, pv.ref])
    assert env.core.objects.read_run_input(run, pv.ref, PrototypeVersion) == pv
    assert env.core.objects.read_run_input(run, plan.ref, TestPlan) == plan
    with pytest.raises(ReferenceNotFound):  # 專案內但不是這個 run 的輸入
        env.core.objects.read_run_input(run, other.ref, PrototypeVersion)
    with pytest.raises(ReferenceNotFound):  # 型別不符
        env.core.objects.read_run_input(run, pv.ref, TestPlan)
    with pytest.raises(ReferenceNotFound):  # 輸入列表裡沒有的版本
        env.core.objects.read_run_input(run, Ref(id=pv.id, version=2), PrototypeVersion)


def test_read_run_input_never_crosses_projects(env, two_projects):
    import pytest

    from insightdock.core.contracts import PrototypeVersion, TaskType
    from insightdock.core.errors import ReferenceNotFound

    from ..support import make_prototype

    pv_a = make_prototype(env, "alice", two_projects["甲"])
    run, _ = env.core.runs.create_run("alice", two_projects["甲"], TaskType.precheck, [pv_a.ref])
    forged = run.model_copy(update={"project_id": two_projects["乙"]})  # 竄改專案
    with pytest.raises(ReferenceNotFound):
        env.core.objects.read_run_input(forged, pv_a.ref, PrototypeVersion)
