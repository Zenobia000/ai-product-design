"""2026-12-26 real run: quotes about levelling up were counted for "which map earns most". A quote has to hold the pain point up by itself. No model calls."""
import json

import pytest

from backend.agents.common.llm import BudgetExceeded, LLMError
from backend.agents.research import agent, prompts
from backend.agents.research.eval import pain_compare as pc
from shared.schemas import Evidence, PainPoint

GAME = pc.CASES[0]
OWN = GAME["brief"]["pain_points"][0]


def opinions(case=GAME):
    return [{"n": n, "complaint": f"整理{n}", "quote": p["text"], "url": f"https://example.com/{case['id']}/{n - 1}", "source_type": "搜尋", "platform": "web"} for n, p in enumerate(case["posts"], 1)]


def run(monkeypatch, groups, checks, note="", **out):
    """checks: ids that hold, or an error, or the raw reply."""
    asked = []

    def fake(msgs, *a, **k):
        asked.append(msgs)
        if msgs[0]["content"] != prompts.SUPPORT_SYSTEM:
            return {"clusters": groups, **out}
        if isinstance(checks, Exception):
            raise checks
        if isinstance(checks, dict):
            return checks
        return {"checks": [{"id": json.loads(x)["id"], "ok": json.loads(x)["id"] in checks} for x in msgs[1]["content"].splitlines()]}
    monkeypatch.setattr(agent, "complete_json", fake)
    ctx = agent._Ctx({"project_id": "p1", **({"regenerate_note": note} if note else {})}, None)
    return agent.cluster(opinions(), pc.brief_of(GAME), ctx), ctx, asked


def test_only_quotes_that_hold_the_claim_up_are_counted(monkeypatch):
    pains, ctx, asked = run(monkeypatch, [{"summary": "不知道哪張圖最賺", "members": [1, 2, 6, 7], "covers": [1]}], {"g0-6", "g0-7", "u1-6"})
    assert [e.quote for e in pains[0].evidence] == [GAME["posts"][5]["text"], GAME["posts"][6]["text"]] and pains[0].frequency == 2
    assert len(pains) == 1                                                     # the user's own one is answered, not listed twice
    assert any("2 則意見的原文和痛點說的不是同一件事" in w and GAME["posts"][0]["text"] in w and "整理" not in w for w in ctx.warnings)
    assert GAME["posts"][0]["text"] in asked[0][1]["content"]                     # grouping sees the words themselves, not only the paraphrase


def test_what_the_user_came_with_is_never_dropped_in_silence(monkeypatch):
    pains, _, _ = run(monkeypatch, [{"summary": "掉落資料不完整", "guess": "所以無法判斷該刷哪張圖", "members": [5], "covers": [1]}], {"g0-5"})
    assert [(p.summary, p.unsupported, len(p.evidence)) for p in pains] == [("掉落資料不完整", False, 1), (OWN, True, 0)]
    assert pains[0].rationale == "AI 推測：所以無法判斷該刷哪張圖" and "沒有找到佐證" in pains[1].rationale and "AI 推測" not in pains[1].rationale


def test_a_pain_point_whose_quotes_all_fail_says_so(monkeypatch):
    pains, _, _ = run(monkeypatch, [{"summary": "不知道哪裡練等快", "members": [3], "covers": []}, {"summary": "哪張圖最賺", "members": [1], "covers": [1]}], set())
    assert [(p.summary, p.unsupported, p.frequency) for p in pains] == [(OWN, True, 0), ("不知道哪裡練等快", True, 0)]


@pytest.mark.parametrize("reply", [LLMError("x"), {"checks": []}, {"nope": 1}, {"checks": [{"id": "g9-9", "ok": True}, {"id": 5}, "x"]}])
def test_without_a_check_the_quotes_stay_and_the_reader_is_told(monkeypatch, reply):
    pains, ctx, _ = run(monkeypatch, [{"summary": "甲", "members": [1, 2], "covers": []}], reply)
    assert len(pains[0].evidence) == 2 and any("沒有核對完引用" in w for w in ctx.warnings)


def test_an_answer_left_out_does_not_count_and_the_limit_is_not_swallowed(monkeypatch):
    pains, _, _ = run(monkeypatch, [{"summary": "甲", "members": [1, 2], "covers": []}], {"checks": [{"id": "g0-1", "ok": True}, {"id": "g0-2", "ok": "yes"}]})
    assert len(pains[0].evidence) == 1
    with pytest.raises(BudgetExceeded):
        run(monkeypatch, [{"summary": "甲", "members": [1], "covers": []}], BudgetExceeded("x"))


def test_a_regeneration_that_finds_nothing_still_fails(monkeypatch):
    with pytest.raises(LLMError, match="沒有整理出任何痛點"):
        run(monkeypatch, [], set(), note="只看賺錢")


@pytest.mark.parametrize("text, shown", [
    ("5 提到想知道效率", "「整理5」提到想知道效率"), ("編號 3、4 都提到太慢", "「整理3」、「整理4」都提到太慢"), ("找不到地圖（5、7）", "找不到地圖"), ("抱怨 2 顯示很慢", "「整理2」顯示很慢"),
    ("有 5 則提到太貴", "有 5 則提到太貴"), ("71 等的人說太慢", "71 等的人說太慢"), ("2024 提到過", "2024 提到過"), ("每天花 3 小時", "每天花 3 小時"), ("只有 v2.5 說得通", "只有 v2.5 說得通"), (None, "")])
def test_our_numbers_never_reach_the_reader(text, shown):
    assert agent._no_numbers(text, {c["n"]: {**c, "quote": c["complaint"]} for c in opinions()}) == shown


def test_numbers_are_taken_out_of_every_text(monkeypatch):
    pains, _, _ = run(monkeypatch, [{"summary": "太慢（1）", "guess": "2 提到想換圖", "members": [1], "covers": []}], {"g0-1"}, ai_inferred=[{"summary": "怕買貴", "reason": "5 提到喵Z"}])
    assert (pains[0].summary, pains[0].rationale, pains[-1].rationale) == ("太慢", f"AI 推測：「{GAME['posts'][1]['text']}」提到想換圖", f"AI 推測：「{GAME['posts'][4]['text']}」提到喵Z")


# ---------------------------------------------------------------- the comparison
def pain(summary, *ns, rationale=""):
    return PainPoint(summary=summary, frequency=len(ns), evidence=[Evidence(url=f"https://example.com/game/{n}", quote=GAME["posts"][n]["text"], source_type="搜尋") for n in ns], unsupported=not ns, rationale=rationale)


def test_the_score_finds_what_went_wrong_in_the_real_run():
    bad = pc.score([pain("不知道刷哪張地圖最賺", 0, 1, 2), pain("經驗沒有被計算", 3), pain("掉寶資料不完整，無法判斷該刷哪張圖", 4), pain("想知道效率", rationale="AI 推測：5 提到效率")], GAME)
    assert len(bad["wrong_quotes"]) == 1 and len(bad["overreach"]) >= 2 and len(bad["leaked"]) == 1 and bad["own_missing"] == [OWN] and len(bad["lost"]) == 2
    good = pc.score([pain("不知道哪張圖最賺", 5, 6, 2), pain("不知道去哪練等快", 0, 1), pain("掉落資料不完整", 4)], GAME)
    assert not any(good.values())


def test_a_comparison_can_be_rehearsed_and_costs_nothing_without_pay(monkeypatch, capsys):
    calls, usd = pc.estimate(3)
    assert calls == 42 and 0.01 < usd < 0.10
    assert pc.main([]) == 0 and "沒有送出任何請求" in capsys.readouterr().out
    monkeypatch.setenv("LLM_MOCK", "1")
    before = prompts.EXTRACT_SYSTEM
    assert pc.main(["--pay", "--repeat", "1"]) == 0
    out = capsys.readouterr().out
    assert "預演" in out and "新（2 次）" in out and "✗" not in out.split("lunch 第 1 次 after")[1].split("合計")[0] and prompts.EXTRACT_SYSTEM == before


def test_a_long_opinion_is_cut_and_still_the_authors_words():
    assert agent._said({"quote": "很長" * 30, "complaint": "整理"}) == f"「{'很長' * 20}…」" and agent._said({"quote": "短\n句", "complaint": "整理"}) == "「短 句」"


def test_every_note_says_which_page_it_belongs_to(monkeypatch):
    _, ctx, _ = run(monkeypatch, [{"summary": "甲", "members": [1, 2], "covers": []}], {"g0-1"}, off_topic=[3])
    assert len(ctx.warnings) == 3 and {ctx.warning_kinds[w] for w in ctx.warnings} == {"pains"}
    monkeypatch.setenv(agent.ANALYSIS_ENV, "strong")
    monkeypatch.setattr(agent, "can_use", lambda tier: False)
    agent._analysis(ctx, "差異化分析", lambda tier, retries: {})
    assert ctx.warning_kinds[ctx.warnings[-1]] == "differentiators"


def test_the_contract_sorts_its_own_notes_and_drops_what_does_not_fit():
    from backend.app import contracts
    s = {"idea_brief": {"must_have": ["甲"], "pain_points": ["乙"]}, "research_report": {"warnings": ["舊的", "痛點句"], "warning_kinds": {"痛點句": "pains", "不在": "pains", "舊的": "other"}}}
    contracts.degrade("research", None, s, 0)
    r = s["research_report"]
    assert "舊的" in r["warnings"] and "舊的" not in r["warning_kinds"] and set(r["warning_kinds"]) < set(r["warnings"]) and r["warning_kinds"]["痛點句"] == "pains"
    assert sorted(r["warning_kinds"].values()) == ["competitors", "differentiators", "pains", "pains"]
    for odd in (None, [], "x"):
        s = {"research_report": {"warnings": ["a"], "warning_kinds": odd}}
        contracts.degrade_research(s)
        assert "a" not in s["research_report"]["warning_kinds"]
