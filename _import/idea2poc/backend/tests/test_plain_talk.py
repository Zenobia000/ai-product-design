import pytest

from backend.app.plain_talk import clean

S = {"selected_mvp": [{"id": "m1", "title": "搜尋"}, {"id": "n", "user_note": True}],
     "design_spec": {"pages": [{"route": "/", "name": "首頁"}, {"route": "/loans/:id", "name": "借用紀錄"}]}}


@pytest.mark.parametrize("said, plain", [
    ("我依你選的 4 項 MVP 設計了 6 個頁面", "我依你選的 1 項功能設計了 6 個頁面"),
    ("直接交給 #3 開發 Agent 修正，不用重新選 MVP 範圍。", "直接交給開發修正，不用重新選功能範圍。"),
    ("交給 UIUX、開發修正 AC-9", "交給設計、開發修正第 9 條驗收條件"),
    ("你提到的問題對應到現有的「/」，屬於修正", "你提到的問題對應到現有的「首頁」，屬於修正"),
    ("對應到「/loans/:id」與「/gone」", "對應到「借用紀錄」與「這一頁」"),
    ("不一定造成困擾。；驗證方式：看操作", "不一定造成困擾；驗證方式：看操作"),
    ("POC 執行時不能連網，另外你提到的「POC 的 4 項 MVP」屬於新功能", "原型執行時不能連網，另外你提到的「POC 的 4 項 MVP」屬於新功能"),
    ("想做 AI Agent 應用程式，EPOCH 不動", "想做 AI Agent 應用程式，EPOCH 不動"),
])
def test_what_the_ai_says_has_no_internal_words(said, plain):
    assert clean(said, S) == plain
    assert clean(plain, S) == plain                      # 已經乾淨的不再變


def test_without_state_nothing_is_invented():
    assert clean("我依你選的 4 項 MVP 設計了畫面") == "我依你選的功能設計了畫面" and clean(None) == ""
