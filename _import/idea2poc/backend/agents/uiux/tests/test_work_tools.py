"""timer and group_summary in the design: wrong names are stopped or mended before anything is built. No model calls."""
import copy

import pytest

from backend.agents.uiux import invariants, skeleton, work_tools as wt

TIMER = {"type": "timer", "title": "讀書計時", "collection": "sessions", "field": "minutes", "unit": "minutes",
         "fields": [{"name": "book", "label": "書名", "type": "select", "required": True, "options_from": {"collection": "books", "field": "title"}}]}
SUMMARY = {"type": "group_summary", "title": "各書效率", "group_by": "book", "group_label": "書名", "sort": "rate",
           "columns": [{"key": "pages", "label": "頁數", "collection": "logs", "agg": "sum", "field": "pages"},
                       {"key": "mins", "label": "分鐘", "collection": "sessions", "agg": "sum", "field": "minutes"},
                       {"key": "rate", "label": "每小時頁數", "ratio": {"num": "pages", "den": "mins", "scale": 60}}]}
DATA = {"books": {"rows": [{"id": 1, "title": "燈塔"}]}, "sessions": {"rows": [{"id": 1, "book": "燈塔", "minutes": 30}]}, "logs": {"rows": [{"id": 1, "book": "燈塔", "pages": 40}]}}


def pages(*comps):
    return [{"name": "首頁", "route": "/", "components": [copy.deepcopy(c) for c in comps]}]


def put(c, path, value):
    c = copy.deepcopy(c)
    o = c
    for k in path[:-1]:
        o = o[k]
    o[path[-1]] = value
    return c


def test_a_right_design_is_left_alone():
    p = pages(TIMER, SUMMARY)
    assert wt.fix(p, DATA) == [] and p == pages(TIMER, SUMMARY)
    assert [x for c in p[0]["components"] for x in wt.check(c, p, DATA)] == [] and wt.salvage(p, DATA) == []


WRONG = [(TIMER, ("collection",), "nope", "nope"), (TIMER, ("field",), "mins", "mins"), (TIMER, ("unit",), "days", "unit"), (TIMER, ("date_field",), "day", "day"),
         (TIMER, ("fields", 0, "name"), "novel", "novel"), (TIMER, ("fields", 0, "options_from"), {"collection": "books", "field": "nope"}, "options_from"),
         (TIMER, ("fields", 0, "options_from"), None, "options"),
         (SUMMARY, ("group_by",), "author", "author"), (SUMMARY, ("columns", 0, "collection"), "nope", "nope"), (SUMMARY, ("columns", 1, "field"), "secs", "secs"),
         (SUMMARY, ("columns", 1, "agg"), "max", "agg"), (SUMMARY, ("columns", 2, "ratio", "den"), "hours", "ratio"), (SUMMARY, ("columns", 0, "where"), {"x": 1}, "where"),
         (SUMMARY, ("columns",), [], "columns"), (SUMMARY, ("sort",), "best", "sort")]


@pytest.mark.parametrize("comp, path, value, said", WRONG)
def test_a_wrong_name_is_reported_and_never_left_blank(comp, path, value, said):
    bad = put(comp, path, value)
    p = pages(bad)
    assert said in " ".join(wt.check(p[0]["components"][0], p, DATA))
    assert wt.salvage(p, DATA)
    c = p[0]["components"][0]
    assert c["type"] in ("custom", "text") or wt.check(c, p, DATA) == []


def test_the_checks_of_a_finished_design_see_it_too():
    spec = {"pages": pages(put(TIMER, ("field",), "mins")), "data_model": DATA, "nav": []}
    assert "mins" in " ".join(invariants.a2(spec, {"fixed": []}, False))


@pytest.mark.parametrize("unit, scale", [("seconds", 3600), ("minutes", 60), ("hours", 1)])
def test_the_ratio_follows_the_unit_of_the_timer(unit, scale):
    p = pages(put(TIMER, ("unit",), unit), put(SUMMARY, ("columns", 2, "ratio", "scale"), 7))
    wt.fix(p, DATA)
    assert p[0]["components"][1]["columns"][2]["ratio"]["scale"] == scale


def test_what_is_compared_is_picked_before_the_timer_starts():
    p = pages(put(TIMER, ("fields",), []), SUMMARY, {"type": "list", "collection": "sessions", "title_field": "title"})
    assert wt.fix(p, DATA)
    t = p[0]["components"][0]
    assert t["fields"][0]["name"] == "book" and t["fields"][0]["required"] and t["values"] == {"title": "{book}"}
    again = copy.deepcopy(p)
    assert wt.fix(p, DATA) == [] and p == again


@pytest.mark.parametrize("name, use", [("計時器", "timer"), ("訓練計時", "timer"), ("各店每小時收入比較表", "group_summary"), ("各類別花費排行", "group_summary"),
                                       ("倒數計時", ""), ("月曆選日期", ""), ("地圖選點", ""), ("定時炸彈", "")])
def test_a_placeholder_for_something_that_exists(name, use):
    assert wt.not_a_gap({"type": "custom", "name": name, "description": ""}) == use


def test_the_timer_leads_a_dashboard():
    p = pages({"type": "navbar"}, SUMMARY, TIMER, {"type": "list", "collection": "sessions", "title_field": "book"})
    skeleton.apply(p, DATA, [], {"archetype": "dashboard"})
    kinds = [c["type"] for c in p[0]["components"]]
    assert kinds[1:3] == ["timer", "group_summary"] and [c["type"] for c in p[0]["components"] if c.get("lead")] == ["timer"]
