"""Proposals, file edits and the closing PRD through app/testing/ai.py, over a fake Claude on 127.0.0.1. No real calls."""
import copy
import json

import pytest

from backend.agents.common import llm
from backend.agents.common.tests.test_llm_tools import claude  # noqa: F401  (fixture)
from backend.agents.testing import revise
from backend.agents.testing.tests.test_asking import HAIKU, SONNET, models, says, sonnet  # noqa: F401
from backend.agents.testing.tests.test_steps import PRODUCT, real, sent_text  # noqa: F401
from backend.app.testing import ai

ISSUES = [{"id": f"iss_{n}", "severity": "major", "title": f"問題{n}", "observed_fact": "f", "impact": "i", "possible_cause": None, "recommendation": "r", "affected_persona_ids": ["per_SECRET"], "evidence_ids": [f"evd_{n}"]} for n in (1, 2)]


def prop(text, ids=("iss_1",), **kw):
    return {"title": f"做法：{text}", "summary": "s", "changes": [{"text": text, "issueIds": list(ids)}], "expectedEffect": "看得到入口", "unverified": [" "], "tradeoff": "t", **kw}


def propose(claude, *answers, **kw):  # noqa: F811
    claude.script += [says({"proposals": a}) for a in answers]
    return ai.call("proposals", "p1", ai.ProposalsIn(**{**dict(product=PRODUCT, issues=ISSUES, editable=False), **kw}))


# ---------------------------------------------------------------- proposals
def test_two_proposals(claude):  # noqa: F811
    out = propose(claude, [prop("加按鈕"), prop("改名稱", ["iss_2", "iss_2"])], note="不要動首頁", source_files=[{"path": "a.html", "content": "FILE-MARK"}])
    a, b = out.proposals
    assert (a.label, b.label, b.changes[0].issue_ids, a.unverified) == ("A", "B", ["iss_2"], []) and a.id != b.id and out.models == ["anthropic/" + HAIKU]
    text = sent_text(claude.sent[0])
    assert "不要動首頁" in text and "per_SECRET" not in text and "FILE-MARK" not in text                    # not editable: no files
    propose(claude, [prop("加按鈕"), prop("改名稱")], editable=True, source_files=[{"path": "a.html", "content": "FILE-MARK"}])
    assert "FILE-MARK" in sent_text(claude.sent[1])


@pytest.mark.parametrize("bad", [[prop("加按鈕")], [prop("加按鈕"), prop("加 按鈕。")], [prop("x", ["iss_9"]), prop("y")], [prop("x", []), prop("y")], [prop("x", title=" "), prop("y")],
                                 [prop("x", changes=[{"text": str(n), "issueIds": ["iss_1"]} for n in range(4)]), prop("y")], [prop("x", expectedEffect="提高轉換率"), prop("y")]])
def test_an_unusable_set_is_asked_again_and_never_returned(claude, bad):  # noqa: F811
    assert propose(claude, bad, [prop("加按鈕"), prop("改名稱")]).proposals[0].title == "做法：加按鈕"
    with pytest.raises(llm.LLMError):
        propose(claude, bad, bad, bad)
    assert models(claude)[-1] == SONNET


def test_a_repeated_proposal_is_asked_again(claude):  # noqa: F811
    old = propose(claude, [prop("加按鈕"), prop("改名稱")]).proposals
    new = propose(claude, [prop("加按鈕"), prop("換顏色")], [prop("放搜尋"), prop("換顏色")], previous=old)
    assert new.proposals[0].title == "做法：放搜尋" and "之前提過" in claude.sent[2]["messages"][2]["content"]


# ---------------------------------------------------------------- edits
ITEM = {"planItemId": "pit_1", "issueIds": ["iss_1"], "purpose": "加入口", "files": ["index.html"], "approach": "a", "expectedEffect": "e"}
PAGE = "<h1>館</h1>\r\n<p>公告</p>\r\n<p>公告二</p>\r\n"


def edit(old="<h1>館</h1>\n", new="<h1>館</h1>\n<a>預約</a>\n", **kw):
    return {"planItemId": "pit_1", "path": "index.html", "oldText": old, "newText": new, **kw}


def test_apply_keeps_windows_line_ends_and_is_all_or_nothing():
    done, problems = revise.apply_edits([ITEM], {"index.html": PAGE}, [edit()])
    assert problems == [] and done == {"index.html": PAGE.replace("館</h1>\r\n", "館</h1>\r\n<a>預約</a>\r\n")}
    assert revise.apply_edits([ITEM], {"index.html": PAGE}, [edit(), edit("沒有這段")])[0] == {}


@pytest.mark.parametrize("edits, says_", [
    ([], "沒有完成"), ([edit("公告", "x")], "不只一次"), ([edit("沒有", "x")], "找不到"), ([edit("", "x")], "找不到"), ([edit(path="b.js")], "不是已確認"), ([edit(planItemId="pit_2")], "不是已確認"),
    ([edit(new='<script src="//evil.example/x.js"></script>')], "外部網址"), ([edit(new="<h1>館</h1>\n")], "沒有完成"), ([edit("<h1>", "<h2>"), edit("<h2>", "<h1>")], "沒有完成")])
def test_edits_that_do_not_fit(edits, says_):
    changed, problems = revise.apply_edits([ITEM], {"index.html": PAGE}, edits)
    assert changed == {} and any(says_ in p for p in problems)


def edits_in(**kw):
    return ai.EditsIn(**{**dict(plan_items=[ITEM], source_files=[{"path": "index.html", "content": PAGE}, {"path": "other.js", "content": "OTHER-MARK"}]), **kw})


# the same list as 1→100 tests/unit/revision/edits.test.ts
@pytest.mark.parametrize("address", ['https://a@evil.example/x', 'https:\\/\\/evil.example\\/x', 'https:\\\\evil.example', 'https:/evil.example', 'https:evil.example', 'https://ok.example@evil.example', 'https://ok.example:80@evil.example:443/', '&#104;ttps://evil.example', 'https&colon;//evil.example', 'https:\\u002f\\u002fevil.example', '\\x68ttps://evil.example', 'https://[2001:db8::1]/x', 'https://evil', 'wss:\\/\\/a@evil.example'])
def test_a_disguised_address_is_found(address):
    changed, problems = revise.apply_edits([{**ITEM, "files": ["a.js"]}], {"a.js": "go('https://ok.example/a') // one"}, [edit("one", f"'{address}'", path="a.js")])
    assert changed == {} and "外部網址" in problems[0]


def test_an_address_completed_by_the_edit_is_found_and_our_own_is_fine():
    item = [{**ITEM, "files": ["a.js"]}]
    assert "外部網址" in revise.apply_edits(item, {"a.js": "go('https://' + x)"}, [edit("' + x", "evil.example'", path="a.js")])[1][0]
    for text in (r"'https:\/\/ok.example\/b'", "'https://me@ok.example:443/b'", "a // 說明", "'/images/a.png'", "a:b"):
        assert revise.apply_edits(item, {"a.js": "go('https://ok.example/a') // one"}, [edit("one", text, path="a.js")])[1] == []


def test_edits_are_corrected_and_see_the_last_failure(claude):  # noqa: F811
    claude.script += [says({"edits": [edit("沒有這段")]}), says({"edits": [edit()]})]
    out = ai.call("edits", "p1", edits_in(problem="上次找不到", previous_edits=[edit("PREVIOUS-MARK")]))
    assert out.edits == [edit()] and "找不到 oldText" in claude.sent[1]["messages"][2]["content"]
    text = sent_text(claude.sent[0])
    assert "上次找不到" in text and "PREVIOUS-MARK" in text and "OTHER-MARK" not in text and "\\r\\n" not in text
    claude.script += [says({"edits": []})] * 3
    with pytest.raises(llm.LLMError):                       # it says it cannot: a failure, never an empty success
        ai.call("edits", "p1", edits_in())
    with pytest.raises(ValueError):
        ai.call("edits", "p1", edits_in(source_files=[]))


# ---------------------------------------------------------------- closing PRD
RUN = {"run_id": "run_1", "target_version": 2, "device": "mobile", "issues": ISSUES, "results": [
    {"attempt_id": "att_1", "task_name": "預約", "outcome": "completed", "evidence_ids": ["evd_9"]}, {"attempt_id": "att_2", "task_name": "預約", "outcome": "not_completed", "evidence_ids": []},
    {"attempt_id": "att_3", "task_name": "預約", "outcome": None, "evidence_ids": ["evd_8"]}]}


def req(**basis):
    return {"text": "能預約", "acceptance": ["看得到入口"], "basis": {"issueIds": [], "attemptIds": [], "testimonyIds": [], **basis}}


def close(claude, *answers, **kw):  # noqa: F811
    claude.script += [says(a) for a in answers]
    return ai.call("closing_prd", "p1", ai.ClosingIn(**{**dict(product=PRODUCT, final_version=3, run=copy.deepcopy(RUN)), **kw}))


def prd(*reqs, **kw):
    return {"problem": "找不到入口", "users": "學生", "solution": "首頁有入口", "unverified": ["按鈕會不會擠掉公告"], "requirements": list(reqs) or [req()], **kw}


def body(out, title):
    return next(s.body for s in out.sections if title in s.title)


SAID = {"id": "tst_1", "quote": "我找不到", "review_status": "verified", "external_ok": True}


@pytest.mark.parametrize("change", [{"review_status": "pending"}, {"review_status": "rejected"}, {"review_status": None}, {"external_ok": None}, {"external_ok": False}, {"external_ok": "true"}, "no fields"])
def test_only_approved_and_agreed_words_are_sent(claude, change):  # noqa: F811
    other = {"id": "tst_2", "quote": "SECRET-MARK"} if change == "no fields" else {**SAID, "id": "tst_2", "quote": "SECRET-MARK", **change}
    wrong = prd(req(testimonyIds=["tst_2"]), req(testimonyIds=["tst_1"]))
    out = close(claude, wrong, wrong, wrong, human_testimonies=[SAID, other])
    assert "SECRET-MARK" not in json.dumps(claude.sent, ensure_ascii=False) and "我找不到" in sent_text(claude.sent[0])
    assert [r.source for r in out.requirements] == ["ai_inference", "human_evidence"] and out.testimonies_left_out == 1 and "有 1 則真人證言沒有納入" in body(out, "還沒驗證")


def test_the_program_decides_the_source_and_writes_the_numbers(claude):  # noqa: F811
    answer = prd(req(issueIds=["iss_1"], attemptIds=["att_1"]), req(testimonyIds=["tst_1"], issueIds=["iss_1"]), req(), req(attemptIds=["att_2"]))
    out = close(claude, answer, human_testimonies=[{**SAID, "respondent_label": "NAME-MARK"}])
    assert [(r.source, r.evidence_ids, r.run_id, r.version) for r in out.requirements] == [("ai_test", ["evd_1", "evd_9"], "run_1", 3), ("human_evidence", ["tst_1"], None, 3), ("ai_inference", [], None, 3), ("ai_inference", [], None, 3)]
    got = body(out, "內測結果")
    assert "第 2 版（手機尺寸）" in got and "共 3 次嘗試：完成 1 次，沒有完成 1 次，另外 1 次沒有有效結果" in got and "問題1（重大阻礙）" in got and "不是真人" in got
    assert "之後到第 3 版的修改還沒有測過" in body(out, "還沒驗證") and "擠掉公告" in body(out, "還沒驗證") and out.title == "圖書館"
    assert "NAME-MARK" not in json.dumps(claude.sent[0], ensure_ascii=False)


def test_made_up_references_never_become_evidence(claude):  # noqa: F811
    wrong = prd(req(testimonyIds=["tst_1"], issueIds=["iss_99"], attemptIds=["att_3"]))
    out = close(claude, wrong, wrong, wrong)
    assert out.requirements[0].source == "ai_inference" and out.requirements[0].evidence_ids == [] and "還沒有真人測試" in body(out, "還沒驗證")
    assert models(claude) == [HAIKU, HAIKU, SONNET]


def test_without_a_run_and_only_finished_revisions(claude):  # noqa: F811
    revisions = [{"base_version": 1, "to_version": 2, "status": "completed", "changes": [{"text": "DONE-MARK"}], "unverified": []}, {"base_version": 2, "status": "failed", "changes": [{"text": "FAILED-MARK"}]}]
    out = close(claude, prd(), run=None, revisions=revisions)
    text = sent_text(claude.sent[0])
    assert body(out, "內測結果") == "這個專案沒有做過內測。" and "DONE-MARK" in text and "FAILED-MARK" not in text


@pytest.mark.parametrize("bad", [prd(problem=" "), prd(requirements=[]), prd({**req(), "acceptance": []}), prd(solution="有 80% 的使用者會滿意"), {}])
def test_an_unusable_prd_is_an_error(claude, bad):  # noqa: F811
    with pytest.raises(llm.LLMError):
        close(claude, bad, bad, bad)


def test_mock_mode_answers_every_new_step(monkeypatch, claude):  # noqa: F811
    monkeypatch.setenv("LLM_MOCK", "1")
    page = [{"path": "index.html", "content": "<title>館</title>"}]
    assert len(propose(claude).proposals) == 2 and ai.call("edits", "p1", edits_in(source_files=page)).edits and close(claude).requirements and claude.sent == []
