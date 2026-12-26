"""2026-12-25 real run: a regeneration note took the searches away from the product; and what the user reads must not show the inside of the design. No model calls."""
import json

import pytest

from backend.agents.common.tests.test_llm_tools import claude  # noqa: F401  (fixture)
from backend.agents.research import agent, prompts
from shared.schemas import IdeaBrief

BRIEF = {"title": "社區工具共享", "one_liner": "住戶把很少用到的電鑽、梯子借給鄰居", "target_users": ["社區住戶"], "pain_points": ["借出去忘了還"], "must_have": ["登記工具借出與歸還"],
         "acceptance_criteria": [{"id": "AC-1", "description": "可以借用電鑽", "type": "functional", "maps_to_feature": "登記工具借出與歸還"}]}


@pytest.fixture
def brief():
    from backend.agents.pm.mock import BRIEF as whole
    return IdeaBrief.model_validate({**whole, **BRIEF})


def plan_with(monkeypatch, brief, **reply):
    seen = []
    monkeypatch.setattr(agent, "complete_json", lambda msgs, *a, **k: seen.append(msgs) or reply)
    ctx = agent._Ctx({"project_id": "p1", "regenerate_note": "多找租屋族的意見，加上「歸還逾期」"}, None)
    return agent.expand_keywords(brief, ctx), seen


def test_every_search_carries_the_subject(monkeypatch, brief):
    plan, seen = plan_with(monkeypatch, brief, topic_words=["工具", "電鑽", "押金"], keywords=["工具共享", "歸還逾期"], pain_queries=["租屋族 困擾 dcard", "借電鑽 沒還"],
                           ptt_boards=["Rent"], ptt_queries=["逾期", "借工具"], app_terms=["工具"], competitor_queries=["租屋 平台"])
    assert plan["keywords"] == ["工具共享", "工具 歸還逾期"] and plan["pain_queries"] == ["工具 租屋族 困擾 dcard", "借電鑽 沒還"]
    assert plan["ptt_queries"] == ["借工具"] and plan["competitor_queries"] == ["工具 租屋 平台"]
    assert "主題詞" in seen[0][0]["content"]


def test_without_subject_words_from_the_brief_nothing_changes(monkeypatch, brief):
    plan, _ = plan_with(monkeypatch, brief, topic_words=["押金"], keywords=["歸還逾期"], pain_queries=["租屋族 困擾"], ptt_queries=["逾期"])
    assert (plan["keywords"], plan["pain_queries"], plan["ptt_queries"]) == (["歸還逾期"], ["租屋族 困擾"], ["逾期"])


def test_what_is_left_out_is_said(monkeypatch, brief):
    said = ["借出的工具沒還", "押金被扣", "租屋審查太嚴", "共用冰箱被拔插頭", "工具壞了沒人說"]
    items = [{"n": n, "complaint": c, "quote": c * 2, "url": f"https://example.com/{n}", "source_type": "搜尋", "platform": "dcard"} for n, c in enumerate(said, 1)]
    monkeypatch.setattr(agent, "complete_json", lambda *a, **k: {"clusters": [{"summary": "借了沒還", "members": [1]}], "off_topic": [1, 2, 3, 4, "x", True, 99]})
    ctx = agent._Ctx({"project_id": "p1"}, None)
    pains = agent.cluster(items, brief, ctx)
    assert [(p.summary, p.unsupported) for p in pains] == [("借了沒還", False), ("借出去忘了還", True)]      # the user's own: nothing was said to answer it
    assert "5 則" in ctx.warnings[0] and "3 則和這個產品無關" in ctx.warnings[0] and "「押金被扣押金被扣」" in ctx.warnings[0] and "1 則" in ctx.warnings[1]
    assert "off_topic" in prompts.CLUSTER_SYSTEM.format(product="x")


def test_two_efforts_are_compared_on_the_same_kept_input(monkeypatch, brief, tmp_path, capsys):
    from backend.agents.research.eval import cluster_compare as cc
    items = [{"n": n, "complaint": f"意見{n}", "quote": "很長的一段原文", "url": f"https://example.com/{n}", "source_type": "搜尋", "platform": "dcard"} for n in (1, 2, 3)]
    asked = []

    def fake(*a, **k):
        asked.append(k["effort"])
        return {"clusters": [{"summary": "甲", "members": [1, 2] if k["effort"] == "low" else [1]}], "off_topic": [] if k["effort"] == "low" else [2]}
    monkeypatch.setattr(agent, "complete_json", fake)
    monkeypatch.delenv("IDEA2POC_CLUSTER_EFFORT", raising=False)
    monkeypatch.setenv("IDEA2POC_CLUSTER_DUMP", str(tmp_path))
    agent.cluster(items, brief, agent._Ctx({"project_id": "p1"}, None))
    dump, = tmp_path.glob("cluster-*.json")
    assert asked == ["low", "low"]                                      # grouping, then the check of the quotes; low until the comparison says otherwise
    assert cc.main([str(dump)]) == 0 and asked == ["low", "low"]          # without --pay nothing is asked
    (tmp_path / "marks.json").write_text("[2]", "utf-8")
    capsys.readouterr()
    cc.main([str(dump), "--pay", "--off-topic", str(tmp_path / "marks.json")])
    out = capsys.readouterr().out
    assert asked == ["low", "low", "low", "low", "medium", "low"] and "離題卻留下 [2]　切題卻排除或沒歸群 [3]　合計錯 2" in out and "離題卻留下 []　切題卻排除或沒歸群 [3]　合計錯 1" in out
    assert len(list(tmp_path.glob("cluster-*.json"))) == 1


def test_the_paid_script_takes_one_value_and_never_shows_it(monkeypatch, tmp_path, capsys):
    from backend.agents.research.eval import run_paid
    env = tmp_path / "keys"
    env.write_text("OTHER_SECRET=other-value\nexport ANTHROPIC_API_KEY='made-up-value'\n", "utf-8")
    ran = []
    monkeypatch.setattr(run_paid.subprocess, "run", lambda cmd, env: ran.append((cmd, env)) or type("R", (), {"returncode": 0}))
    monkeypatch.setattr(run_paid, "SOURCE", tmp_path)
    assert run_paid.main([str(tmp_path / "d.json"), str(tmp_path / "m.json"), "--key-file", str(env)]) == 0
    cmd, given = ran[0]
    assert given["ANTHROPIC_API_KEY"] == "made-up-value" and "other-value" not in str(given) and "OTHER_SECRET" not in given
    assert "made-up-value" not in " ".join(cmd) and cmd[cmd.index("ANTHROPIC_API_KEY") - 1] == "-e" and "made-up-value" not in capsys.readouterr().out
    monkeypatch.setattr(run_paid, "key_of", lambda p: pytest.fail("the rehearsal opened the key file"))
    run_paid.main([str(tmp_path / "d.json"), str(tmp_path / "m.json"), "--fake", "--key-file", str(env)])
    run_paid.main(["--pains", "--fake", "--repeat", "2"])
    assert "backend.agents.research.eval.pain_compare" in ran[2][0] and ran[2][0][-1] == "2" and "ANTHROPIC_API_KEY" not in ran[2][0]
    run_paid.main(["--debate", "--fake"])
    assert "backend.agents.research.eval.debate_compare" in ran[3][0] and ran[3][0][-1] == "2"
    for wrong in ([], ["--pains", "a.json", "b.json"], ["a.json"], ["--pains", "--debate"]):
        with pytest.raises(SystemExit):
            run_paid.main([*wrong, "--fake"])
    assert "ANTHROPIC_API_KEY" not in ran[1][0] and "ANTHROPIC_API_KEY" not in ran[1][1] and "none" in ran[1][0]


# ---------------------------------------------------------------- the messages of the design step
STATE = {"idea": "工具共享，用 LINE 登入", "idea_brief": {**BRIEF, "acceptance_criteria": [{"id": "AC-5", "description": "在借出清單頁可看到借出日期"}, {"id": "AC-8", "description": "卡片顯示目前狀態"}]}}
SPEC = {"pages": [{"name": "工具列表", "route": "/"}, {"name": "借出清單", "route": "/loans"}]}


@pytest.mark.parametrize("raw, shown", [
    ('AC-8：工具列表 tools list 的 meta 由空陣列改為 [{"field":"status","label":"目前狀態"}]，使卡片文字顯示目前狀態', "調整「工具列表」，讓這一條做得到：「卡片顯示目前狀態」"),
    ("AC-5：借出清單的借出日期改用獨立欄位 lent_on（預設 today）", "調整「借出清單」，讓這一條做得到：「在借出清單頁可看到借出日期」"),
    ("驗收退回修正：工具列表頁新增按鈕連到 /find", "調整「工具列表」"),
    ("AC-5：借出清單的每一筆加上「借出日期」", "借出清單的每一筆加上「借出日期」"),
    ("首頁的 App 下載說明改短（AC-8）", "首頁的 App 下載說明改短"),
])
def test_a_change_is_told_without_the_inside_of_the_design(raw, shown):
    from backend.agents.uiux.agent import plain_changes
    assert plain_changes([raw], json.loads(json.dumps(STATE)), SPEC) == [shown]
