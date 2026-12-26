"""2026-12-26 real run: the people in the debate talked like researchers, and two last turns were lost to 「大部分人」. No model calls."""
import pytest

from backend.agents.common.llm import LLMError
from backend.agents.research import zero_to_one as Z
from backend.agents.research.eval import debate_compare as dc


def build(turns, **q):
    return Z.build_debate({"personas": [{"id": "P1", "name": "小安", "role": "上班族"}, {"id": "P2", "name": "阿豪", "role": "店員"}],
                           "questions": [{"id": "D1", "text": "要先列價格嗎？", "pro_label": "先列價格", "con_label": "先列距離", "turns": [{"round": r, "persona_id": p, "stance": s, "text": t} for r, p, s, t in turns], **q}]}, {})


TURNS = [(1, "P1", "pro", "我要先看價格，月底錢很緊"), (1, "P2", "con", "我要先看距離，午休很短")]


@pytest.mark.parametrize("text", ["我還是覺得大部分人不會看那麼仔細", "大多數人看完就走", "過半小時就沒位子了", "我每天吃的一成不變", "我百分之百支持", "十分好吃", "這家做成早午餐"])
def test_people_may_say_most_people(text):
    d = build([(3, "P1", "pro", text)])
    assert [t["text"] for t in d["questions"][0]["turns"]] == [text] and not d["dropped"]


@pytest.mark.parametrize("text", ["八成的人都這樣", "60% 的人", "有三分之二的人", "百分之三十會買", "十個人裡有八個不看", "過半的人不看", "3 成會買"])
def test_a_stated_share_is_still_kept_out(text):
    d = build([(3, "P1", "pro", text)], pro_concern=text)
    assert not d["questions"][0]["turns"] and d["dropped"][0]["kind"] == "turn" and d["questions"][0]["pro_concern"] == ""


def test_what_each_side_cares_about():
    q = build(TURNS, pro_concern="P1 怕月底沒錢", con_concern="主張「先列距離」的人在意：午休時間很短")["questions"][0]
    assert (q["pro_concern"], q["con_concern"]) == ("小安 怕月底沒錢", "午休時間很短")


@pytest.mark.parametrize("value", [None, "", 5, ["x"], {"a": 1}])
def test_a_side_without_a_line_is_empty(value):
    assert build(TURNS, pro_concern=value)["questions"][0]["pro_concern"] == ""


def test_nobody_on_a_side_means_no_line_for_it():
    q = build(TURNS[:1], pro_concern="月底錢很緊", con_concern="硬寫的")["questions"][0]
    assert (q["pro_concern"], q["con_concern"]) == ("月底錢很緊", "")


# ---------------------------------------------------------------- the comparison
def test_the_score_finds_what_went_wrong():
    bad = dc.score(build([(1, "P1", "pro", "樣本太少，要先驗證"), (1, "P2", "con", "我要先看距離"), (2, "P1", "con", "距離比較重要"), (3, "P1", "con", "我本來想看價格，現在想看距離"), (3, "P2", "con", "八成的人不看")]))
    assert len(bad["study"]) == 1 and len(bad["unexplained"]) == 1 and len(bad["dropped"]) == 1 and len(bad["silent"]) == 2 and bad["one_side_gone"] and len(bad["no_concern"]) == 2


def test_the_comparison_can_be_rehearsed_and_costs_nothing_without_pay(monkeypatch, capsys):
    calls, usd = dc.estimate(2)
    assert calls == 8 and 0.01 < usd < 0.10
    assert dc.main([]) == 0 and "沒有送出任何請求" in capsys.readouterr().out
    monkeypatch.setenv("LLM_MOCK", "1")
    new = Z.DEBATE_SYSTEM
    assert dc.main(["--pay", "--repeat", "1"]) == 0 and "預演" in capsys.readouterr().out and Z.DEBATE_SYSTEM == new


def test_each_arm_sends_its_own_prompt_and_a_failure_is_not_a_clean_run(monkeypatch, capsys):
    sent = []
    monkeypatch.setattr(Z, "complete_json", lambda m, **k: sent.append(m[0]["content"]) or {})
    for arm in ("before", "after"):
        dc.one(arm, dc.CASES[0])
    assert sent == [dc.debate_before.DEBATE_SYSTEM, Z.DEBATE_SYSTEM] and sent[0] != sent[1]

    def fail(*a, **k):
        raise LLMError("x")
    monkeypatch.setattr(Z, "complete_json", fail)
    dc.main(["--pay", "--repeat", "1"])
    assert "舊（0 次）　新（0 次）" in capsys.readouterr().out
