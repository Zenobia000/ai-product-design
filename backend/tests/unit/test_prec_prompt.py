"""預檢的提示詞與輸出 schema。"""

from insightdock.core.contracts import StepResult, TraceStep
from insightdock.modules.prec import prompt


def steps() -> list[TraceStep]:
    return [
        TraceStep(step_id="step-01", location="/plans", action="開啟方案頁", result=StepResult.ok,
                  note="年繳在頁面下方"),
        TraceStep(step_id="step-02", location="https://pay.example.test/c", action="跳轉付款頁",
                  result=StepResult.blocked_out_of_scope),
        TraceStep(step_id="step-03", location="/confirm", action="開啟確認頁", result=StepResult.timeout),
        TraceStep(step_id="step-04", location="/form", action="填表", result=StepResult.ok),
    ]


def test_schema_only_lets_the_model_cite_steps_that_succeeded():
    schema = prompt.output_schema(steps())
    enum = schema["properties"]["issues"]["items"]["properties"]["trace_step_ids"]["items"]["enum"]
    assert enum == ["step-01", "step-04"]  # 被擋與逾時的步驟選不到


def test_schema_asks_only_for_the_four_fields_the_model_may_decide():
    issue = prompt.output_schema(steps())["properties"]["issues"]["items"]
    assert sorted(issue["properties"]) == ["location", "steps", "title", "trace_step_ids"]
    assert issue["additionalProperties"] is False


def test_the_prompt_contains_the_trace_and_the_scope_but_no_ids_the_model_must_not_use():
    parts = prompt.build("訂閱流程原型 v3", ["demo.example"], steps())
    assert "step-01｜/plans｜開啟方案頁｜結果：ok｜備註：年繳在頁面下方" in parts.user
    assert "demo.example" in parts.user and "訂閱流程原型 v3" in parts.user
    assert "結果：blocked_out_of_scope" in parts.user
    assert "evidence" not in parts.user.lower()  # 模型沒有權限連結真人證據


def test_the_system_prompt_keeps_the_hard_constraints():
    system = prompt.build("v3", ["demo.example"], steps()).system
    for must in ("result 為 ok", "已證實", "繁體中文", "JSON"):
        assert must in system


def good() -> dict:
    return {"issues": [{
        "title": "年繳入口不明顯", "location": "/plans", "steps": ["開啟方案頁"],
        "trace_step_ids": ["step-01"],
    }]}


def test_a_valid_output_passes_and_empty_issues_is_valid():
    schema = prompt.output_schema(steps())
    assert prompt.validate(good(), schema) == []
    assert prompt.validate({"issues": []}, schema) == []


def test_a_step_outside_the_enum_is_rejected():
    schema = prompt.output_schema(steps())
    bad = good()
    bad["issues"][0]["trace_step_ids"] = ["step-02"]
    assert any("不在允許清單" in e for e in prompt.validate(bad, schema))


def test_extra_fields_missing_fields_and_wrong_types_are_rejected():
    schema = prompt.output_schema(steps())
    extra = good()
    extra["issues"][0]["origin"] = "verified"  # 模型沒有權限填 origin
    assert any("不允許的欄位" in e for e in prompt.validate(extra, schema))
    assert prompt.validate({}, schema)
    assert prompt.validate({"issues": "x"}, schema)
    short = good()
    short["issues"][0]["steps"] = []
    assert any("至少 1 項" in e for e in prompt.validate(short, schema))
