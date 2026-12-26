"""2026-12-26 real run: 「地圖」 was a game level, and the design put a street map on the home page. No model calls."""
import copy
import json

import pytest

from backend.agents.common import place
from backend.agents.pm import scope, simulated
from backend.agents.uiux import agent, layout, prompts

from .test_layout import _design, mock  # noqa: F401
from .test_mock_chat import _brief

OLD = "POC 以模擬方式呈現：定位／地圖：不會讀取你的位置，以固定的示範位置與距離代替"
GAME = _brief("幫遊戲玩家比較每張地圖每小時賺多少", ["遊戲玩家"], ["記錄每張地圖的收益", "地圖收益排行"], [], [])
GAME["idea_brief"]["constraints"] = [OLD]                      # a brief written before the fix
MIND = _brief("把讀書筆記整理成心智圖和網站地圖", ["學生"], ["心智圖編輯", "網站地圖總覽"], [], [])
PARK = _brief("找附近還有空位的停車場", ["開車的人"], ["附近停車場地圖", "依距離排序"], [], [])
PARK["idea_brief"]["constraints"] = [OLD]
ROUTE = _brief("幫店家安排外送路線", ["外送員"], ["今天的外送路線地圖", "送達順序"], [], [])


def _maps(spec):
    return [c for p in spec["pages"] for c in p["components"] if isinstance(c, dict) and c.get("variant") == "map"]


@pytest.mark.parametrize("state, real", [(GAME, False), (MIND, False), (PARK, True), (ROUTE, True)])
def test_a_street_map_only_for_real_places(mock, state, real):  # noqa: F811
    spec = _design(state)["design_spec"]
    assert (spec["layout"]["archetype"] == "map_list") is real and bool(_maps(spec)) is real, spec["layout"]["why"]
    if not real:
        assert not any(w in spec["layout"]["why"] for w in ("附近", "在外面", "地圖清單"))


@pytest.mark.parametrize("note", ["版面改成儀表板，用數字卡和排行，不要顯示地圖、不要定位和距離", "不要地圖", "把地圖拿掉", "這裡的地圖是遊戲關卡，不是真的地圖"])
@pytest.mark.parametrize("state", [GAME, PARK])
def test_the_note_of_a_regeneration_is_followed_and_remembered(mock, state, note):  # noqa: F811
    st = _design({**copy.deepcopy(state), "regenerate_note": note})
    assert st["design_spec"]["layout"]["archetype"] != "map_list" and not _maps(st["design_spec"])
    st.pop("regenerate_note")                                  # what the graph does
    assert agent.pick_layout(st, [], [])["archetype"] != "map_list"


def test_asked_dashboard_is_given_as_the_reason(mock):  # noqa: F811
    lay = _design({**copy.deepcopy(PARK), "regenerate_note": "版面改成儀表板，不要顯示地圖"})["design_spec"]["layout"]
    assert lay["archetype"] == "dashboard" and "你說「版面改成儀表板" in lay["why"]


def test_a_later_wish_wins_and_other_notes_do_not_erase_it(mock):  # noqa: F811
    st = _design({**copy.deepcopy(PARK), "regenerate_note": "不要地圖"})
    st = _design({**st, "regenerate_note": "字再大一點"})
    assert st["layout_note"] == "不要地圖" and st["design_spec"]["layout"]["archetype"] != "map_list"
    st = _design({**st, "regenerate_note": "還是改成地圖好了"})
    assert st["design_spec"]["layout"]["archetype"] == "map_list"


@pytest.mark.parametrize("text, wish", [
    ("改成地圖", "ask"), ("希望改成地圖，看附近哪裡有便宜的店家", "ask"), ("改成每張地圖的收益排行", ""), ("加上地圖名稱", ""), ("加上地圖", ""),
    ("別做成地圖", "no"), ("不要清單，改成地圖", "ask"), ("不要清單改成地圖", "ask"), ("特別喜歡地圖的顏色", ""), ("地圖拿掉", "no"), ("不要只有地圖", ""), ("字太小", "")])
def test_what_the_user_says_about_a_map(text, wish):
    assert layout.map_wish([text]) == wish


def test_an_asked_map_without_a_real_place_gets_no_made_up_reason():
    lay = layout.pick({"feedback": ["改成地圖"], "main_feature": ["記錄每張地圖的收益"]}, [], [{"to": "/"}, {"to": "/b"}])
    assert lay["archetype"] == "map_list" and "附近" not in lay["why"] and "在外面" not in lay["why"]


def test_a_map_the_model_adds_by_itself_becomes_a_list():
    pages = [{"components": [{"type": "list", "variant": "map", "place_field": "area"}]}]
    agent._drop_map(PARK, pages, {"archetype": "catalog"})
    assert pages[0]["components"][0]["variant"] == "map"
    agent._drop_map(GAME, pages, {"archetype": "dashboard"})
    assert pages[0]["components"] == [{"type": "list"}]


def test_the_old_line_no_longer_reaches_the_model_or_the_reader():
    assert "示範位置" not in prompts.design_messages(GAME)[1]["content"] and "示範位置" in prompts.design_messages(PARK)[1]["content"]
    assert GAME["idea_brief"]["constraints"] == [OLD]          # the brief itself is not rewritten
    for odd in (None, {}, {"constraints": "x"}, {"constraints": [None, 5]}):
        assert isinstance(place.constraints(odd), list)


@pytest.mark.parametrize("text, said", [
    ("比較每張地圖每小時的收益", False), ("整理成心智圖和網站地圖", False), ("找出產品定位", False),
    ("找附近的停車場", True), ("店家外送路線，在地圖上看", True), ("在地圖上看到教室位置", True), ("用 GPS 記錄", True)])
def test_the_brief_only_promises_a_simulated_position_for_real_places(text, said):
    assert ("定位／地圖" in dict(simulated.detect(text))) is said
    assert simulated.detect(text, OLD) == simulated.detect(text)


def test_a_game_level_is_not_a_blocked_mechanism():
    assert not scope.blocked("地圖收益排行") and scope.blocked("地圖", "找附近的停車場") and scope.blocked("附近停車場地圖")
    assert json.dumps(scope.blocked("GPS 導航"))
