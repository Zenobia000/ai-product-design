"""ref_set: borrow -> the tool is 借出 -> return -> 可借 again. Checked in a real browser, for lending and for booking; plus the checks before code is written."""
import copy, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "poc-runtime"))
from backend.agents.common import ref_sync
from backend.agents.dev import agent, codegen
from pocrt import PreviewServer, VersionStore
from pocrt.screenshot import run_steps

TOK = {"primary": "#0E7D7F", "primary_fg": "#ffffff", "accent": "#CFE9EA", "bg": "#F3F8F9", "surface": "#ffffff", "ink": "#12303a", "muted": "#5b7280",
       "line": "#cfe0e4", "danger": "#b91c1c", "success": "#15803d", "radius": "12px"}


def spec(things, records, free, taken, do, undo, names, kind="delete"):
    back = {"label": undo, "kind": kind, "message": f"已{undo}", "ref_set": {"collection": things, "field": "status", "value": free}}
    if kind == "set_field":
        back.update(field="status", value=f"已{undo}", when={"field": "status", "equals": "進行中"})
    return {"app_name": "測試", "chosen_style": {"tokens": TOK}, "layout": {"archetype": "catalog", "nav": "top", "variants": {}},
            # two rows with the SAME name: only the id tells them apart
            "data_model": {things: {"rows": [{"id": i + 1, "name": n, "status": free} for i, n in enumerate(names)]}, records: {"rows": []}},
            "pages": [{"name": "清單", "route": "/", "purpose": "p", "maps_to_feature": "f", "components": [{"type": "navbar"},
                       {"type": "list", "collection": things, "title_field": "name", "meta": [{"field": "status", "label": "狀態"}],
                        "row_actions": [{"label": do, "kind": "navigate", "to": "/do?ref=:id", "when": {"field": "status", "equals": free}}]}]},
                      {"name": "登記", "route": "/do", "purpose": "p", "maps_to_feature": "f", "components": [{"type": "navbar"},
                       {"type": "form", "collection": records, "ref_collection": things, "ref_label": "項目", "submit_label": "送出登記", "success_message": "已登記",
                        "success_to": "/records", "default_status": "進行中", "ref_set": {"field": "status", "value": taken},
                        "fields": [{"name": "who", "label": "姓名", "type": "text", "required": True}]}]},
                      {"name": "紀錄", "route": "/records", "purpose": "p", "maps_to_feature": "f", "components": [{"type": "navbar"},
                       {"type": "list", "collection": records, "title_field": "ref_title", "row_actions": [back]}]}]}


def lending():
    sp = spec("tools", "loans", "可借", "借出", "借用", "歸還", ["電鑽", "電鑽", "梯子"])
    sp["data_model"]["tools"]["rows"][2]["status"] = "借出"
    return sp


def booking():
    sp = spec("sitters", "bookings", "可預約", "已預約", "預約", "取消", ["王奶奶", "林阿姨", "陳小姐"], kind="set_field")
    sp["data_model"]["sitters"]["rows"][2]["status"] = "已預約"
    return sp


class InTheBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(); cls.store = VersionStore(Path(cls.tmp.name)); cls.srv = PreviewServer(Path(cls.tmp.name), port=0).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.stop(); cls.tmp.cleanup()

    def walk(self, pid, sp, free, taken, do, undo):
        b = agent.build_poc(sp, project_id=pid, store=self.store, serve=False)
        self.assertEqual(b["status"], "success")
        row = lambda n, text: {"action": "assert_text", "selector": f"css=[data-testid=row] >> nth={n}", "value": text}
        go = lambda h: {"action": "click", "selector": f"css=a[href='#{h}'] >> nth=0"}
        steps = [{"action": "goto", "value": "#/"}, row(0, free), row(1, free), row(2, taken),
                 {"action": "click", "selector": f"css=[data-testid=row] >> nth=1 >> [data-kind=navigate]"},
                 {"action": "fill", "selector": "input[name=who]", "value": "小明"}, {"action": "click", "selector": "role=button[name=送出登記]"},
                 {"action": "wait", "value": "400"}, go("/"), row(0, free), row(1, taken),
                 {"action": "assert_count", "selector": "[data-testid=row] [data-kind=navigate]", "value": "1"},      # only the free one can still be taken
                 go("/records"), {"action": "click", "selector": f"role=button[name={undo}]"}, {"action": "wait", "value": "400"},
                 go("/"), row(0, free), row(1, free), row(2, taken)]
        r = run_steps(f"http://127.0.0.1:{self.srv.port}/preview/{pid}/v1/", steps, str(Path(self.tmp.name) / f"s_{pid}"), step_timeout_ms=5000)
        self.assertEqual([(i, s["action"], s["error"]) for i, s in enumerate(r["steps"]) if not s["ok"]], [])
        self.assertEqual(r["console_errors"], [])

    def test_lend_and_return(self):
        self.walk("lend", lending(), "可借", "借出", "借用", "歸還")

    def test_book_and_cancel(self):
        self.walk("book", booking(), "可預約", "已預約", "預約", "取消")

    def test_a_taken_row_cannot_be_taken_again_and_no_row_means_no_submit(self):
        agent.build_poc(lending(), project_id="twice", store=self.store, serve=False)
        for i, (hash_, says) in enumerate((("#/do?ref=3", "不能再登記一次"), ("#/do", "請先回到列表"))):
            r = run_steps(f"http://127.0.0.1:{self.srv.port}/preview/twice/v1/",
                          [{"action": "goto", "value": hash_}, {"action": "assert_text", "value": says},
                           {"action": "assert_count", "selector": "button[type=submit][disabled]", "value": "1"}],
                          str(Path(self.tmp.name) / f"t{i}"), step_timeout_ms=5000)
            self.assertEqual([(s["action"], s["error"]) for s in r["steps"] if not s["ok"]], [])


class BeforeTheCode(unittest.TestCase):
    def test_good_specs_have_no_problem(self):
        self.assertEqual((ref_sync.problems(lending()), ref_sync.problems(booking())), ([], []))

    def test_what_does_not_exist_is_found_and_taken_out(self):
        form = lambda sp: sp["pages"][1]["components"][1]
        back = lambda sp: sp["pages"][2]["components"][1]["row_actions"][0]
        cases = {"集合": lambda sp: back(sp)["ref_set"].update(collection="toolz"), "欄位": lambda sp: form(sp)["ref_set"].update(field="state"),
                 "的值": lambda sp: form(sp)["ref_set"].update(value="已借出"), "連過來": lambda sp: sp["pages"][0]["components"][1]["row_actions"][0].update(to="/do"),
                 "ref_id": lambda sp: sp["data_model"]["loans"]["rows"].append({"id": 1, "ref_title": "電鑽"}), "field 和 value": lambda sp: form(sp).update(ref_set="借出")}
        for word, spoil in cases.items():
            with self.subTest(word):
                sp = lending(); spoil(sp); before = copy.deepcopy(sp)
                self.assertTrue(any(word in why for _, _, why in ref_sync.problems(sp)), ref_sync.problems(sp))
                files, _, warnings, _ = codegen.generate_full(sp)
                self.assertTrue(any("不會更新另一邊的狀態" in w for w in warnings))
                self.assertEqual(sp, before)                       # the caller's spec is left alone

    def test_without_ref_set_nothing_changes(self):
        sp = lending()
        sp["pages"][1]["components"][1].pop("ref_set"); sp["pages"][2]["components"][1]["row_actions"][0].pop("ref_set")
        files = codegen.generate_full(sp)[0]
        self.assertFalse(any("refSet" in s or "ref_set" in s for s in files.values()))

    def test_one_sentence_registration_is_named_as_not_synced(self):
        sp = lending()
        self.assertEqual(ref_sync.unsynced_saves(sp), [])
        sp["pages"][1]["components"].append({"type": "ai_result", "label": "用一句話登記", "save_to": "loans"})
        self.assertEqual([c["label"] for _, c in ref_sync.unsynced_saves(sp)], ["用一句話登記"])


if __name__ == "__main__":
    unittest.main()
