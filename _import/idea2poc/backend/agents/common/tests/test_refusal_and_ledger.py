"""A refusal stops complete_json at once (PM 2026-12-25), and the quota ledger can be created by several calls at the same time.
No real calls: litellm.completion is replaced by a scripted fake."""
import json
import os
import threading
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace as NS

import pytest

os.environ.setdefault("LLM_MOCK", "1")

from backend.agents.common import llm, llm_tools, quota  # noqa: E402

H, S = "anthropic/claude-haiku-5-5", "anthropic/claude-sonnet-5-6"
HI = [{"role": "user", "content": "hi"}]


@pytest.fixture
def replies(monkeypatch, tmp_path):
    """replies([(text, finish_reason), ...]) -> list of the models called"""
    monkeypatch.delenv("LLM_MOCK", raising=False)
    for k, v in {"LLM_PROVIDER": "anthropic", "LLM_MODEL_CHEAP": H, "LLM_MODEL_DEFAULT": H, "LLM_MODEL_STRONG": S,
                 "LLM_COST_MODE": "zero", "LLM_RPM": "0", "LLM_QUOTA_DB": str(tmp_path / "q.db")}.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(llm, "_budget_provider", None)
    monkeypatch.setattr(llm, "_spent", {})

    def script(items):
        models = []

        def fake(**kw):
            models.append(kw["model"])
            text, stop = items.pop(0)
            return NS(choices=[NS(message=NS(content=text), finish_reason=stop)], usage=NS(prompt_tokens=10, completion_tokens=5))
        monkeypatch.setattr(llm.litellm, "completion", fake)
        return models
    return script


def test_litellm_reports_a_claude_refusal_as_content_filter():
    from litellm.litellm_core_utils.core_helpers import map_finish_reason
    assert map_finish_reason("refusal") == "content_filter"


@pytest.mark.parametrize("text", ["", '{"a": ', json.dumps({"a": 1})], ids=["empty", "half JSON", "complete JSON"])
def test_a_refusal_is_not_sent_again_nor_used(replies, text):
    models, st = replies([(text, "content_filter")]), {"project_id": "r1"}
    with pytest.raises(llm.ModelRefused, match="拒答") as e:
        llm.complete_json(HI, state=st)
    assert models == [H]                                      # one call: no rewrite, no Sonnet
    assert e.value.error_kind == "refused" and llm_tools.reason_of(e.value) == "model_refused"
    assert len(st["llm_usage"]) == 1                          # the refused call is still on the books


def test_other_bad_json_is_still_repaired(replies):
    models = replies([("not json", "stop"), ('{"a": 1}', "stop")])
    assert llm.complete_json(HI) == {"a": 1} and models == [H, H]


@pytest.mark.parametrize("tier, model", [("default", H), ("strong", S)])
def test_the_design_step_stops_on_a_refusal_too(replies, tier, model):
    from backend.agents.uiux import agent
    models = replies([('{"pages": []}', "content_filter")])
    with pytest.raises(llm.ModelRefused):
        agent._call(HI, {"project_id": "r2"}, tier=tier)
    assert models == [model]


@pytest.mark.parametrize("what", ["競品分析", "差異化分析"])
@pytest.mark.parametrize("tier", ["cheap", "strong"])
def test_a_refused_analysis_says_which_one_and_does_not_change_models(replies, monkeypatch, what, tier):
    from backend.agents.research import agent
    monkeypatch.setenv("IDEA2POC_ANALYSIS_TIER", tier)
    models = replies([('{"competitors": []}', "content_filter")])
    ctx = agent._Ctx({"project_id": "r3"}, None)
    with pytest.raises(llm.ModelRefused, match=f"{what}：.*拒答"):
        agent._analysis(ctx, what, lambda t, n: llm.complete_json(HI, tier=t, retries=n, state=ctx.state))
    assert models == [S if tier == "strong" else H]


def test_ask_ai_does_not_use_a_refused_answer(replies):
    from backend.agents.common import poc_ask
    replies([(json.dumps({"answer": "多喝水", "needs_lookup": False}), "content_filter")])
    out = poc_ask.answer("最近睡不好怎麼辦？")
    assert out["source"] == "off" and "多喝水" not in json.dumps(out, ensure_ascii=False)


def test_ai_fill_does_not_use_a_refused_answer(replies):
    from backend.agents.common import poc_fill
    replies([(json.dumps({"values": {"name": "王小明"}}), "content_filter")])
    with pytest.raises(llm.ModelRefused):                     # the route turns any error into source "off"
        poc_fill.fill_fields("我是王小明", [{"id": "name", "label": "姓名", "type": "text"}], "2026-12-25", "zh-TW")


def test_a_refused_picture_is_not_read(replies):
    from backend.agents.common import image_notes
    replies([(json.dumps({"readable": True, "kind": "截圖", "text": "不該採用"}), "content_filter")])
    out = image_notes.read_one({}, "pm", "image/png", b"x")
    assert out["ok"] is False and out["text"] == "" and out["why"] == "讀圖失敗"


def test_a_refused_step_can_be_retried():
    from backend.app import failure
    assert "refused" in failure.PLAIN and "refused" not in failure.NOT_RETRYABLE


def test_parallel_first_calls_on_a_new_ledger(monkeypatch, tmp_path):
    """Before the fix 30 of 150 rounds failed with "database is locked"."""
    monkeypatch.setenv("LLM_RPM", "0")
    for i in range(60):
        monkeypatch.setenv("LLM_QUOTA_DB", str(tmp_path / f"{i}.db"))
        start = threading.Barrier(4)

        def one(_):
            start.wait()
            quota.acquire(H)
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(one, range(4)))
        c = quota._conn()
        assert c.execute("SELECT COUNT(*) FROM attempts").fetchone()[0] == 4      # every call counted, none lost
        c.close()


def test_the_backend_creates_the_ledger_at_startup(monkeypatch, tmp_path):
    from backend.app import usage
    for f in ("set_usage_sink", "set_progress_sink", "set_deadline_provider", "set_budget_provider"):
        monkeypatch.setattr(llm, f, lambda *_: None)
    monkeypatch.setenv("LLM_QUOTA_DB", str(tmp_path / "new" / "q.db"))
    usage.try_register_sink()
    assert (tmp_path / "new" / "q.db").exists()


# ---------------------------------------------------------------- what was found before a timeout is kept (PM 2026-12-26)
def _ctx_and_brief(**state):
    from backend.agents.pm.mock import BRIEF
    from backend.agents.research import agent
    from shared.schemas import IdeaBrief
    return agent, agent._Ctx({"project_id": "t1", **state}, None), IdeaBrief.model_validate(BRIEF)


def _two_then_silence(monkeypatch, agent, reply):
    def ask(msgs, model, **k):
        if reply is not None:
            with pytest.raises(Exception):
                model.model_validate(reply)
        raise llm.NoReply("AI 等太久沒有回覆，沒有再送")
    monkeypatch.setattr(agent, "complete_json", ask)
    monkeypatch.delenv("IDEA2POC_ANALYSIS_TIER", raising=False)


def test_two_competitors_survive_a_timeout_of_the_rewrite(monkeypatch):
    agent, ctx, brief = _ctx_and_brief()
    _two_then_silence(monkeypatch, agent, {"competitors": [{"name": "甲"}, {"name": "乙"}]})
    assert [c.name for c in agent.competitors([], [], [], brief, ctx)] == ["甲", "乙"]
    assert any("沒有回覆" in w and "2 家" in w for w in ctx.warnings)


def test_no_competitor_yet_or_a_regeneration_still_fails(monkeypatch):
    agent, ctx, brief = _ctx_and_brief()
    _two_then_silence(monkeypatch, agent, None)
    with pytest.raises(llm.NoReply):
        agent.competitors([], [], [], brief, ctx)
    agent, ctx, brief = _ctx_and_brief(regenerate_note="多找一點")
    _two_then_silence(monkeypatch, agent, {"competitors": [{"name": "甲"}, {"name": "乙"}]})
    with pytest.raises(llm.NoReply):
        agent.competitors([], [], [], brief, ctx)


def test_pains_with_sources_survive_a_timeout_of_the_last_part(monkeypatch):
    from shared.schemas import Evidence, PainPoint
    agent, ctx, brief = _ctx_and_brief()
    _two_then_silence(monkeypatch, agent, None)
    found = PainPoint(summary="借了沒還", frequency=1, evidence=[Evidence(url="https://example.com/1", quote="沒還", source_type="搜尋")])
    assert agent.synthesize(brief, [found], [], ctx)[1] == [] and any("沒有整理完" in w for w in ctx.warnings)
    with pytest.raises(llm.NoReply):
        agent.synthesize(brief, [PainPoint(summary="猜的", frequency=0, evidence=[], unsupported=True)], [], ctx)

