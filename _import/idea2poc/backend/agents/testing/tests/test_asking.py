"""Personas, plan and issue analysis over the wire: a fake Claude on 127.0.0.1 answers (the one of common/tests). No real calls."""
import copy
import json

import pytest

from backend.agents.common import llm
from backend.agents.common.tests.test_llm_tools import claude, err, ok  # noqa: F401  (fixture)
from backend.agents.persona import generate_personas
from backend.agents.testing import analysis, asking, contracts, plan, strategy
from backend.agents.testing.tests.test_analysis_review import BLOCKER, FULL, given
from backend.app.testing.schemas import ReviewItem, TestPersona as Persona, TestTask as Task

HAIKU, SONNET = "claude-haiku-5-5", "claude-sonnet-5-6"
OBSERVE = json.loads((contracts.root() / "examples/valid/internal/observe.response.json").read_text("utf-8"))["observation"]
DRAFT = json.loads((contracts.root() / "examples/valid/model/persona-draft.json").read_text("utf-8"))
PNG = b"\x89PNG fake"
STATE = {"project_id": "p1"}


@pytest.fixture(autouse=True)
def sonnet(claude, monkeypatch):  # noqa: F811
    monkeypatch.setenv("LLM_MODEL_STRONG", "anthropic/" + SONNET)


def says(value):
    return ok({"type": "text", "text": value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)}, stop="end_turn")


def models(claude):  # noqa: F811
    return [b["model"] for b in claude.sent]


def people(**kw):
    return generate_personas(**{"project_brief": "社區圖書館網站", "start_page": OBSERVE, "screenshot": PNG, "state": dict(STATE), **kw})


def task(**kw):
    return {"name": "預約一本書", "goal": "安排好在離你最近的地方取書。", "availableData": ["書名：海邊的一天"], "acceptanceRefs": ["AC-1"],
            "successCriteria": [{"description": "看得到取書地點", "check": "semantic", "expected": None}],
            "stopBoundaries": [{"description": "送出前停止", "blockedLabels": ["確認送出"]}], **kw}


def tasks_draft(*tasks, missing=(), leaks=()):
    return {"tasks": list(tasks) or [task()], "missingConditions": list(missing), "leakRisks": list(leaks)}


def make_plan(claude, *answers, **kw):  # noqa: F811
    confirmed = [Persona(**p).model_dump() for p in PERSONAS]
    claude.script += [says(a) for a in answers]
    return plan.generate_plan(**{"project_brief": "社區圖書館網站", "personas": confirmed, "start_page": OBSERVE, "screenshot": PNG,
                                 "acceptance_criteria": [{"id": "AC-1", "description": "可以預約", "type": "functional"}], "state": dict(STATE), **kw})


PERSONAS = [{"id": f"per_{i}", "source_persona_id": f"P{i}", "name": p["name"], "role": "店員", "age": 70, "background": "BACKGROUND-MARK", "grounded_in": [], "is_synthetic": True, "goal": p["goal"],
             "product_familiarity": p["productFamiliarity"], "operation_experience": p["operationExperience"], "exploration_patience": p["explorationPatience"],
             "strategy": strategy.strategy_out(p["strategy"]), "strategy_summary": p["strategySummary"]} for i, p in enumerate(DRAFT["personas"], 1)]


# ---------------------------------------------------------------- prompts
def test_prompts_match_the_manifest_and_v2_ones_are_the_1_to_100_files():
    for p in json.loads((asking.PROMPTS / "manifest.json").read_text("utf-8"))["prompts"]:
        version, _, template = asking.prompt(p["id"])
        assert version == p["version"] and "預期輸出" not in template
        theirs = contracts.root().parent / "prompts" / p["file"]
        if version.startswith("2.") and theirs.is_file():
            assert theirs.read_text("utf-8") == (asking.PROMPTS / p["file"]).read_text("utf-8")


def test_page_text_is_data_and_keys_do_not_leave():
    text = asking.fill("甲 {{a}} 乙 {{b}}", {"a": "{{b}} \\1 sk-ant-api03-abcdefghijklmnopqrstu", "b": [{"attemptId": "sk-aaaaaaaaaaaaaaaaaaaaaa"}]})
    assert text == '甲 "{{b}} \\\\1 〔已遮蔽〕" 乙 [{"attemptId":"sk-aaaaaaaaaaaaaaaaaaaaaa"}]'
    with pytest.raises(ValueError):
        asking.fill("{{a}}", {"a": 1, "secret": 2})


# ---------------------------------------------------------------- personas
def test_personas_request_and_result(claude):  # noqa: F811
    claude.script += [says(DRAFT)]
    out = people()
    body = claude.sent[0]
    assert (body["model"], body["max_tokens"], body["output_config"]["effort"]) == (HAIKU, 16000, "high")
    assert body["output_config"]["format"]["schema"] == contracts.output_schema("personaDraft")
    assert [c["type"] for c in body["messages"][0]["content"]] == ["image", "text"] and "tools" not in body and "cache_control" not in body
    assert [Persona(**p).name for p in out["personas"]] == [p["name"] for p in DRAFT["personas"]]
    assert len({p["id"] for p in out["personas"]}) == 6 and out["warnings"] == [] and out["prompt_version"] == "persona-strategy-3.1.0" and out["models"] == ["anthropic/" + HAIKU]


def test_debate_people_keep_who_they_are_and_age_is_not_sent(claude):  # noqa: F811
    base = [{"id": f"P{i}", "name": f"人物{i}", "role": "店長", "age": 6877 + i, "background": "開店三年", "grounded_in": [{"pain_index": 1, "quote": "很慢", "url": None}]} for i in (1, 2)]
    draft = {"personas": [{**DRAFT["personas"][i], "name": f"人物{i + 1}"} for i in (0, 1)], "assumptions": [" "]}
    swapped = {**draft, "personas": draft["personas"][::-1]}
    claude.script += [says(swapped), says(draft)]
    out = people(base=base, start_page=None, screenshot=None)
    assert "6878" not in json.dumps(claude.sent[0]) and len(claude.sent) == 2
    assert [(p["source_persona_id"], p["name"], p["age"], p["background"], p["grounded_in"]) for p in out["personas"]] == [(b["id"], b["name"], b["age"], b["background"], b["grounded_in"]) for b in base]
    assert out["assumptions"] == [] and all(p["is_synthetic"] for p in out["personas"])


def test_too_alike_is_asked_again_then_given_with_a_warning(claude):  # noqa: F811
    same = {**DRAFT, "personas": [{**DRAFT["personas"][0], "name": f"人設{i}"} for i in range(6)]}
    claude.script += [says(same)] * 3
    out = people()
    assert models(claude) == [HAIKU, HAIKU, SONNET] and len(out["personas"]) == 6 and out["warnings"]
    assert "太相似" in claude.sent[1]["messages"][2]["content"]
    assert claude.sent[2]["messages"] == claude.sent[0]["messages"]           # Sonnet: the original request


@pytest.mark.parametrize("n, problems", [(1, 0), (2, 0), (3, 1)])
def test_diversity_with_fewer_people(n, problems):
    a = DRAFT["personas"][0]["strategy"]
    b = {**a, "switchAfter": 2 if a["switchAfter"] != 2 else 1, "giveUpAfter": 4 if a["giveUpAfter"] != 4 else 6}
    c = {**a, "scanScope": "full_page_first", "reviewBeforeSubmit": not a["reviewBeforeSubmit"]}
    assert bool(strategy.diversity_problems([a, b, c][:n])) == bool(problems)


# ---------------------------------------------------------------- plan
def test_plan_request_and_result(claude):  # noqa: F811
    draft = tasks_draft(missing=[{"taskNumber": 1, "condition": "還沒看到按鈕文字", "neededFromUser": "確認名稱"}])
    out = make_plan(claude, draft)
    sent = json.dumps(claude.sent[0], ensure_ascii=False)
    assert "BACKGROUND-MARK" not in sent and "source_persona_id" not in sent and "login" not in json.dumps(claude.sent[0]["output_config"])
    t = Task(**out["tasks"][0])
    assert (t.start_path, t.max_actions, t.no_progress_limit, t.acceptance_refs) == ("/", 30, 4, ["AC-1"])
    items = [ReviewItem(**i) for i in out["review_items"]]
    assert items[0].kind == "missing_condition" and items[0].task_id == t.id and "確認名稱" in items[0].message


@pytest.mark.parametrize("bad", [
    tasks_draft(task(), task()), tasks_draft(task(acceptanceRefs=["AC-9"])), tasks_draft(task(goal=" ")),
    tasks_draft(task(successCriteria=[{"description": "x", "check": "visible_text", "expected": None}])),
    tasks_draft(task(successCriteria=[{"description": "x", "check": "url_contains", "expected": "/ok"}])),
    tasks_draft(task(successCriteria=[{"description": "x", "check": "semantic", "expected": None}] * 6)),
    tasks_draft(leaks=[{"taskNumber": 2, "text": "x"}])])
def test_a_plan_that_breaks_a_rule_is_corrected_by_haiku(claude, bad):  # noqa: F811
    out = make_plan(claude, bad, tasks_draft())
    assert models(claude) == [HAIKU, HAIKU] and len(out["tasks"]) == 1
    assert claude.sent[1]["messages"][0] == claude.sent[0]["messages"][0] and claude.sent[1]["messages"][1]["role"] == "assistant"


def test_a_criterion_an_old_record_would_meet_is_asked_again_then_shown(claude):  # noqa: F811
    weak = tasks_draft(task(availableData=["寵物名字：咪咪"], successCriteria=[{"description": "紀錄中有咪咪", "check": "visible_text", "expected": "咪咪"}]))
    out = make_plan(claude, weak, tasks_draft())
    assert models(claude) == [HAIKU, HAIKU] and "不能證明這次有完成" in claude.sent[1]["messages"][2]["content"] and "舊資料" not in str(out["review_items"])
    out = make_plan(claude, weak, weak, weak)
    assert len(out["tasks"]) == 1 and [ReviewItem(**i).kind for i in out["review_items"] if "舊資料" in i["message"]] == ["missing_condition"]
    seen = OBSERVE["visibleText"].split()[0]
    assert "起始頁" in plan.weak_criteria([{"id": "tsk_1", "available_data": [], "success_criteria": [{"expected": seen}]}], OBSERVE["visibleText"])[0][1]


def test_the_program_adds_its_own_review_items(claude):  # noqa: F811
    out = make_plan(claude, tasks_draft(task(goal="點右上角的按鈕找到開放時間")))
    assert "leak_risk" in {i["kind"] for i in out["review_items"]}
    personas = [{**PERSONAS[0], "strategy": {**PERSONAS[0]["strategy"], "switch_after": 3}}]
    tight = [{**out["tasks"][0], "goal": "知道週六幾點開", "no_progress_limit": 3}]
    assert [i["kind"] for i in strategy.review_items(tight, personas, [])] == ["strategy_limit_conflict"]
    assert strategy.review_items([{**tight[0], "no_progress_limit": 4}], personas, []) == []


# ---------------------------------------------------------------- the asking rule
def test_nothing_usable_in_three_tries_is_an_error(claude):  # noqa: F811
    claude.script += [says({"personas": []}), says("不是 JSON"), says({"x": 1})]
    with pytest.raises(llm.LLMError):
        people()
    assert models(claude) == [HAIKU, HAIKU, SONNET]


@pytest.mark.parametrize("answer", [
    ok({"type": "text", "text": ""}, stop="refusal"), err(401, "authentication_error"), err(400, "invalid_request_error")])
def test_refusal_and_bad_requests_do_not_reach_sonnet(claude, answer):  # noqa: F811
    claude.script += [answer]
    with pytest.raises(llm.LLMError):
        people()
    assert models(claude) == [HAIKU]


def test_an_overloaded_haiku_goes_to_sonnet(claude):  # noqa: F811
    claude.script += [err(529, "overloaded_error")] * 3 + [says(DRAFT)]
    assert people()["models"] == ["anthropic/" + HAIKU, "anthropic/" + SONNET]
    assert models(claude) == [HAIKU] * 3 + [SONNET]


def test_a_usable_answer_survives_a_failure_afterwards(claude):  # noqa: F811
    same = {**DRAFT, "personas": [{**DRAFT["personas"][0], "name": f"人設{i}"} for i in range(6)]}
    claude.script += [says(same), err(400, "invalid_request_error")]
    assert people()["warnings"]


def test_mock_mode_needs_no_model(monkeypatch, claude):  # noqa: F811
    monkeypatch.setenv("LLM_MOCK", "1")
    for n in range(1, 9):
        out = people(count=n)
        assert len(out["personas"]) == n and out["warnings"] == []
    assert len(make_plan(claude, count=5)["tasks"]) == 5
    assert analysis.analyze_run(**given(FULL), read_png=lambda _: PNG)["issues"] == [] and claude.sent == []


# ---------------------------------------------------------------- analysis
def test_analysis_is_corrected_once_and_counts_to_the_run(claude):  # noqa: F811
    wrong = {"issues": [{**copy.deepcopy(BLOCKER), "evidenceIds": ["evd_fake"]}], "observations": []}
    claude.script += [says(wrong), says({"issues": [BLOCKER], "observations": []})]
    out = analysis.analyze_run(**given(FULL), read_png=lambda _: PNG, state={"project_id": "p1", "run_id": "run_full"})
    assert out["issues"] == [FULL["analysis"]["issues"][0]] and models(claude) == [SONNET, SONNET] and out["models"] == ["anthropic/" + SONNET]
    assert "evd_fake" in claude.sent[1]["messages"][2]["content"]
    content = claude.sent[0]["messages"][0]["content"]
    assert content[0]["type"] == "text" and sum(c["type"] == "image" for c in content) == len(analysis.relevant_screens(FULL))
    assert out["cost_usd"] > 0


@pytest.mark.parametrize("strong", ["anthropic/" + SONNET, None])
def test_the_report_is_never_written_by_haiku_when_sonnet_is_not_available(claude, monkeypatch, strong):  # noqa: F811
    if strong is None:
        monkeypatch.delenv("LLM_MODEL_STRONG")
    claude.script += [err(529, "overloaded_error")] * 8
    with pytest.raises(llm.LLMError):
        analysis.analyze_run(**given(FULL), read_png=lambda _: None)
    assert set(models(claude)) == {SONNET}


def test_the_models_of_a_step_are_a_setting(claude, monkeypatch):  # noqa: F811
    monkeypatch.setenv("LLM_ROUTE_ISSUE_ANALYSIS", "default")
    claude.script += [says({"issues": [], "observations": []})]
    assert analysis.analyze_run(**given(FULL), read_png=lambda _: None)["models"] == ["anthropic/" + HAIKU]
    for wrong in ("sonnet", "anthropic/claude-opus-5-6"):
        monkeypatch.setenv("LLM_ROUTE_ISSUE_ANALYSIS", wrong)
        with pytest.raises(llm.BadModelSetting):
            analysis.analyze_run(**given(FULL), read_png=lambda _: None)


def test_a_report_that_was_cut_off_gets_more_room_once_and_is_never_kept_in_part(claude):  # noqa: F811
    half = ok({"type": "text", "text": '{"issues": [], "observations": []}'}, stop="max_tokens")     # even if what arrived can be read
    claude.script += [half, says({"issues": [BLOCKER], "observations": []})]
    out = analysis.analyze_run(**given(FULL), read_png=lambda _: None)
    assert len(out["issues"]) == 1 and [b["max_tokens"] for b in claude.sent] == [16000, 32000] and claude.sent[0]["messages"] == claude.sent[1]["messages"]
    claude.script += [half, half]
    with pytest.raises(asking.OutputInvalid) as e:
        analysis.analyze_run(**given(FULL), read_png=lambda _: None)
    from backend.app.testing import agent_steps, documents
    status, error = documents.explain(e.value)                              # what the user reads: not the same as for a reply in a wrong format
    assert status == "failed" and "太長" in error["message"] and error["message"] != documents.explain(asking.OutputInvalid("x"))[1]["message"]
    assert agent_steps._error(e.value).code == "model_output_invalid"
    assert e.value.stop_reason == "max_tokens" and e.value.cost_usd > 0 and len(claude.sent) == 4


def test_analysis_without_screens_or_with_huge_ones(claude):  # noqa: F811
    claude.script += [says({"issues": [], "observations": []})] * 2
    analysis.analyze_run(**given(FULL), read_png=lambda _: None)
    assert len(claude.sent[0]["messages"][0]["content"]) == 1
    analysis.analyze_run(**given(FULL), read_png=lambda _: bytes(9_000_000))
    assert sum(c["type"] == "image" for c in claude.sent[1]["messages"][0]["content"]) == 2


def test_a_date_not_seen_on_the_site_is_flagged_for_the_user():
    from backend.agents.testing.plan import unseen_dates
    task = {"id": "tsk_1", "available_data": ["寵物名字：咪咪", "日期：2026-12-24"]}
    assert "2026-12-24" in unseen_dates([task], "可托育日期 12/18 12/20")[0]["message"]
    assert unseen_dates([task], "可托育日期 12/20 12/24") == [] and unseen_dates([task], "12月24日") == []


def _plan_task(goal, data=(), criteria=()):
    return {"id": "tsk_1", "goal": goal, "available_data": list(data), "success_criteria": [{"description": c, "expected": None} for c in criteria]}


@pytest.mark.parametrize("t", [_plan_task("從食譜裡挑出大約 20 道想煮的"), _plan_task("整理想煮的菜", ["要選的數量：20 道"]), _plan_task("整理想煮的菜", criteria=["看得到已挑選 20 道"])])
def test_a_task_that_needs_more_than_the_site_has_is_sent_back(t):
    items = plan.too_many([t], {"recipes": 12, "tags": 4}, "")
    assert len(items) == 1 and "20 道" in items[0][0]["message"] and "12" in items[0][0]["message"] and "12" in items[0][1]
    assert plan.too_many([t], {"recipes": 20}, "") == []


@pytest.mark.parametrize("goal", ["挑出 3 道想煮的", "預約 20 位客人的座位", "選一個 20 分鐘內能煮好的", "把預算設成 200 元", "找 2026 年的食譜"])
def test_other_numbers_are_not_amounts_of_data(goal):
    assert plan.too_many([_plan_task(goal)], {"recipes": 12}, "") == []


def test_without_the_data_the_page_itself_says_how_many_there_are():
    t = _plan_task("挑出 20 道想煮的")
    assert "12" in plan.too_many([t], {}, "全部食譜 共 12 道")[0][0]["message"]
    assert plan.too_many([t], {}, "共 25 道") == [] and plan.too_many([t], {}, "已選 0 / 20 道") == []       # a target on the page is not proof either way
    assert "20 道" in plan.unseen_amounts([t], {}, "已選 0 / 20 道")[0]["message"]
    assert plan.unseen_amounts([t], {}, "共 25 道") == [] and plan.unseen_amounts([t], {"recipes": 30}, "") == [] and plan.unseen_amounts([_plan_task("挑出 3 道")], {}, "") == []


@pytest.mark.parametrize("goal, criteria, missing", [
    ("挑出 6 道想煮的", ["畫面顯示已挑選完成"], True), ("挑出 6 道想煮的", ["已選的有 16 道"], True), ("挑出 6 道想煮的", ["清單裡剛好有 6 道"], False), ("挑出 6 道想煮的", ["清單裡剛好有六道"], False),
    ("挑出 1 道想煮的", ["畫面顯示已挑選完成"], False), ("找到週六的開放時間", ["看得到時間"], False)])
def test_an_amount_in_the_goal_needs_a_criterion(goal, criteria, missing):
    found = plan.unchecked_amounts([_plan_task(goal, criteria=criteria)])
    assert bool(found) == missing and (not found or "6 道" in found[0][0]["message"] and "6 道" in found[0][1])


def test_an_amount_nobody_checks_is_asked_again_then_shown(claude):  # noqa: F811
    loose, strict = (tasks_draft(task(goal="挑出 3 本想借的書", successCriteria=[{"description": x, "check": "semantic", "expected": None}])) for x in ("畫面顯示已經挑好", "清單裡剛好有 3 本書"))
    out = make_plan(claude, loose, strict)
    assert "3 本" in claude.sent[1]["messages"][2]["content"] and "沒有核對數量" not in str(out["review_items"])
    out = make_plan(claude, loose, loose, loose)
    assert [ReviewItem(**i).kind for i in out["review_items"] if "沒有核對數量" in i["message"]] == ["missing_condition"]


def test_an_impossible_amount_is_corrected_or_shown_to_the_user(claude):  # noqa: F811
    big, small = (tasks_draft(task(goal=f"挑出 {n} 本想借的書", successCriteria=[{"description": f"清單裡剛好有 {n} 本書", "check": "semantic", "expected": None}])) for n in (20, 5))
    out = make_plan(claude, big, small, data_counts={"books": 12})
    assert "挑出 5 本" in out["tasks"][0]["goal"] and "做不到" not in str(out["review_items"])
    out = make_plan(claude, big, big, big, data_counts={"books": 12})
    assert [ReviewItem(**i).kind for i in out["review_items"] if "做不到" in i["message"]] == ["missing_condition"]


def test_the_host_of_the_version_under_test_has_a_neutral_name_in_the_analysis():
    given = {"url": "http://prj_0a1b2c3d4e-v12.localhost:4173/books?q=1", "visibleText": "連到 PRJ_0a1b2c3d4e-v12.localhost 與 https://shop.example/prj_x", "n": 3}
    sent = asking.neutral_hosts(given)
    assert sent == {"url": "http://site.test/books?q=1", "visibleText": "連到 site.test 與 https://shop.example/prj_x", "n": 3}
    assert given["url"].startswith("http://prj_")                     # the caller's own record, with the address that is really opened, stays
    assert json.loads(asking.fill("{{page}}", {"page": given})) == given         # the other steps quote the page as it is


# ---------------------------------------------------------------- a request that ran out of time
@pytest.mark.parametrize("prompt_id, expected", [("outcome-judgment", [HAIKU, HAIKU]), ("issue-analysis", [SONNET]), ("closing-prd", [HAIKU])])
def test_only_short_requests_are_sent_again_after_a_timeout(claude, monkeypatch, prompt_id, expected):  # noqa: F811
    monkeypatch.setattr(asking.llm_tools.time, "sleep", lambda s: None)
    claude.script += ["hang"] * 6
    with pytest.raises(llm.LLMError) as e:
        asking.ask(prompt_id, [{"type": "text", "text": "x"}], {"type": "object"}, lambda v: asking.Checked(value=v), agent="t", state=dict(STATE), max_tokens=100, timeout=0.3)
    assert models(claude) == expected and e.value.error_kind == "timeout"
