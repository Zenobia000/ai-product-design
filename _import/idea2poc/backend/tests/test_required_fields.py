"""An acceptance plan that leaves a required field out: the field is filled before the form is submitted, and a broken form still fails."""
import functools
import http.server
import threading

import pytest

from backend.agents.research import required_fields

FORM = {"type": "form", "collection": "items", "submit_label": "儲存",
        "fields": [{"name": "item", "label": "品項", "type": "text", "required": True},
                   {"name": "qty", "label": "數量", "type": "number", "required": True},
                   {"name": "kind", "label": "分類", "type": "select", "options": ["食品", "文具"], "required": True},
                   {"name": "memo", "label": "備註", "type": "text"}]}
SPEC = {"pages": [{"route": "/", "components": [{"type": "navbar"}, FORM]}]}
PLAN = [{"action": "goto", "value": ""}, {"action": "fill", "selector": 'input[name="item"]', "value": "牛奶"},
        {"action": "click", "selector": "role=button[name=儲存]"}]


def _added(description, spec=SPEC, plan=PLAN):
    steps, added = required_fields.complete(description, plan, spec)
    return steps, {a["field"]: (a["value"], a["from_criterion"]) for a in added}


def test_missing_required_fields_are_filled_before_the_submit_click():
    steps, added = _added("輸入品項「牛奶」和數量 2 後按「儲存」，清單顯示「牛奶」")
    assert added == {"品項": ("牛奶", True), "數量": ("2", True), "分類": ("食品", False)}
    assert steps[-1]["action"] == "click" and all(s["only_if_empty"] for s in steps[2:-1]) and steps[3]["value"] == "2"
    assert required_fields.complete("輸入品項「牛奶」後按「儲存」", steps, SPEC)[0] == steps          # a reused plan is not filled twice


def test_the_expected_result_is_never_typed():
    _, added = _added("輸入品項「牛奶」後按「儲存」，畫面顯示數量 5")
    assert added["數量"] == ("1", False)


@pytest.mark.parametrize("description, want", [
    ("在體重頁輸入運動前體重「60」、運動後體重「59」後按「儲存」，列表出現一筆變化 -1 的紀錄", ("59", True)),
    ("輸入運動前體重 60 後輸入運動後體重 59，再按「儲存」後列表多一筆", ("59", True)),
    ("輸入運動前體重「60」後按「儲存」，畫面顯示運動後體重 59", ("1", False)),          # only in the result: never typed
])
def test_a_field_name_with_after_in_it_does_not_end_the_action(description, want):
    form = {"type": "form", "collection": "weights", "submit_label": "儲存",
            "fields": [{"name": "before", "label": "運動前體重", "type": "number", "required": True},
                       {"name": "after", "label": "運動後體重", "type": "number", "required": True}]}
    _, added = _added(description, {"pages": [{"route": "/", "components": [form]}]})
    assert added["運動前體重"] == ("60", True) and added["運動後體重"] == want


@pytest.mark.parametrize("description", ["只輸入品項後按「儲存」，顯示「請填寫數量」", "數量留空後按「儲存」，清單沒有新增", "沒有選分類時按「儲存」無法送出"])
def test_a_criterion_about_the_form_refusing_is_left_alone(description):
    assert _added(description)[1] == {}


def test_a_stepped_form_fills_each_field_on_its_own_step():
    spec = {"pages": [{"route": "/", "components": [{**FORM, "variant": "stepped"}]}]}
    plan = [{"action": "goto", "value": ""}, {"action": "click", "selector": "testid=form-next"}, {"action": "click", "selector": "text=儲存"}]
    steps, _ = _added("按「儲存」後清單多一筆", spec, plan)
    assert [s.get("selector", "").split('name="')[-1].rstrip('"]') for s in steps[1:]] == ["item", "qty", "testid=form-next", "kind", "text=儲存"]


PAGE = """<!doctype html><meta charset="utf-8"><form data-form="items" data-component="form" novalidate>
<input name="item"><input name="qty" type="number"><select name="kind"><option value="">請選擇</option><option>食品</option></select>
<button type="submit">儲存</button></form><ul id="list"></ul><script>
const f = document.querySelector('form')
f.addEventListener('submit', (e) => { e.preventDefault(); if (!f.item.value || !f.qty.value || !f.kind.value) return
  WORKS; })</script>"""


@pytest.fixture
def served(tmp_path):
    pages = {"good": "const li = document.createElement('li'); li.textContent = f.item.value + '×' + f.qty.value; list.append(li); f.reset()", "broken": ""}
    for name, body in pages.items():
        (tmp_path / f"{name}.html").write_text(PAGE.replace("WORKS", body), encoding="utf-8")
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(tmp_path)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


def test_in_a_real_browser_the_filled_form_submits_and_a_broken_one_still_does_not(served, tmp_path):
    from backend.agents.research.acceptance import _default_tool
    tool = _default_tool()
    plan = [{"action": "goto", "value": ""}, {"action": "fill", "selector": 'input[name="item"]', "value": "牛奶"},
            {"action": "click", "selector": "role=button[name=儲存]"}, {"action": "assert_text", "value": "牛奶×2"}]
    steps, added = required_fields.complete("輸入品項「牛奶」和數量 2 後按「儲存」，清單顯示「牛奶×2」", plan, SPEC)
    good = tool(f"{served}/good.html", steps, str(tmp_path / "good"))
    if not good.get("steps"):
        pytest.skip(f"no browser here: {str(good.get('error'))[:200]}")
    assert good["ok"], good
    note = required_fields.filled_note(added, steps, good)
    assert "數量＝2（條件裡的值）" in note and "分類＝食品（示範值）" in note and "品項" not in note      # the plan had typed 品項 itself
    assert not tool(f"{served}/broken.html", steps, str(tmp_path / "broken"))["ok"]
