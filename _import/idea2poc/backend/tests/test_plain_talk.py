import pytest

from backend.app.plain_talk import clean

S = {"idea": "社區工具共享", "selected_mvp": [{"id": "m1", "title": "搜尋"}, {"id": "n", "user_note": True}],
     "idea_brief": {"acceptance_criteria": [{"id": "AC-9", "description": "借出後不能再借"}], "constraints": ["POC 僅前端"]},
     "design_spec": {"pages": [{"route": "/", "name": "首頁"}, {"route": "/loans/:id", "name": "借用紀錄"}]}}


@pytest.mark.parametrize("said, plain", [
    ("我依你選的 4 項 MVP 設計了 6 個頁面", "我依你選的 1 項功能設計了 6 個頁面"),
    ("直接交給 #3 開發 Agent 修正，不用重新選 MVP 範圍。", "直接交給開發修正，不用重新選功能範圍。"),
    ("交給 UIUX、開發修正 AC-9", "交給設計、開發修正第 9 條驗收條件"),
    ("對應到現有的「/」與「/loans/:id」", "對應到現有的「首頁」與「借用紀錄」"),
    ("不一定造成困擾。；驗證方式：看操作", "不一定造成困擾；驗證方式：看操作"),
    ("POC 執行時不能連網", "原型執行時不能連網"),
])
def test_what_the_ai_says_has_no_internal_words(said, plain):
    assert clean(said, S) == plain and clean(plain, S) == plain


@pytest.mark.parametrize("text", [
    "請看 https://example.com/MVP-list 與 https://example.com/a?x=POC",
    "TP-Link AC-1200 路由器",
    "AC-10 這個專案沒有",
    "NBA MVP 票選網站",
    "收費是「/小時」",
    "你提到「等等。。。不要動這裡，，謝謝。；」",
    "你提到「我說「MVP 投票」要在 POC 首頁」",
    "你提到『POC』和“MVP”",
    "`POC_VERSIONS_DIR` 與 `MVP`",
    "引號沒有成對「POC 的 MVP",
    "引號沒有成對 POC」的 MVP「",
    "等等。。。先這樣，，",
    "想做 AI Agent 應用程式，研究 Agent 也要，EPOCH 不動",
])
def test_anything_that_may_be_the_users_words_is_left_alone(text):
    assert clean(text, S) == text


@pytest.mark.parametrize("where", [
    {"idea": "NBA mvp 票選，先做 poc"},
    {"messages": [{"role": "user", "content": "票選 MVP 的 POC"}]},
    {"pm": {"answers": {"q1": "MVP 投票；POC"}}},
    {"idea_brief": {"title": "MVP 票選", "one_liner": "POC"}},
    {"regenerate_note": "MVP 投票要先出現在 POC"},
    {"idea": "ＭＶＰ 投票，先做 ｐｏｃ"},
])
def test_a_word_the_user_used_is_never_replaced(where):
    assert clean("重新選 MVP 範圍，POC 會更新", {**S, **where}) == "重新選 MVP 範圍，POC 會更新"


def test_a_model_name_the_user_gave_is_not_a_criterion():
    assert clean("AC-9 已記下", {**S, "idea": "介紹 AC-9 這款機器"}) == "AC-9 已記下"


def test_without_a_count_nothing_is_invented():
    assert clean("我依你選的 4 項 MVP 設計了畫面") == "我依你選的 4 項功能設計了畫面" and clean(None) == ""


def test_the_users_own_notes_are_quoted_and_kept(monkeypatch):
    from backend.app import graph
    said = []
    monkeypatch.setattr(graph.db, "add_message", lambda pid, role, text, *a: said.append(text) or {})
    monkeypatch.setattr(graph.events, "emit", lambda *a: None)
    monkeypatch.setattr(graph, "pain_cards", lambda s: [{"id": "pain-1", "summary": "找不到工具"}])
    note = "POC 首頁要有「MVP」。；AC-9"
    s = {**S, "project_id": "p1", "design_spec": {"style_options": [{"id": "a", "name": "清爽"}]}}
    graph._apply_pain(s, {}, {"option_ids": ["pain-1"], "text": note})
    graph._apply_style(s, {}, {"option_ids": ["a"], "text": note})
    assert len(said) == 2 and all(f"「{note}」" in t for t in said)


def test_a_number_about_some_of_the_features_is_not_touched():
    s = {**S, "selected_mvp": [{"id": str(i)} for i in range(5)]}
    assert clean("你選的 2 項功能驗收沒過，其他 3 項通過", s) == "你選的 2 項功能驗收沒過，其他 3 項通過"
    assert clean("我依你選的 4 項 MVP 設計了 6 個頁面", s) == "我依你選的 5 項功能設計了 6 個頁面"


def test_a_criterion_the_system_wrote_from_feedback_is_not_the_users_wording():
    def said(source):
        return clean("POC 會更新", {**S, "idea_brief": {"acceptance_criteria": [{"id": "AC-9", "description": "POC 首頁有搜尋", "source": source}]}})
    assert said("feedback") == "原型會更新" and said("brief") == "POC 會更新"


def test_a_code_the_user_wrote_in_another_width_or_case_is_kept():
    for own in ("ａｃ-9 這款機器", "ac-9"):
        assert clean("AC-9 已記下", {**S, "regenerate_note": own}) == "AC-9 已記下"
