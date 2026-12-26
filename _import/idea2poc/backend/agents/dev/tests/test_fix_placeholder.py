"""A placeholder may be replaced by a fix; real wording may not go, and taking the box away is not the same as building it. The model is stubbed."""
import copy, json, os, tempfile, unittest
from pathlib import Path

os.environ.pop("DEV_AGENT_NO_LLM", None)
from backend.agents.dev import agent, fixer, llm
from backend.agents.research import acceptance
from pocrt import PreviewServer, VersionStore
from pocrt.screenshot import run_steps

from backend.agents.dev.tests.test_worktools import SPEC as TOOLS, SPEED, _page

GAP = {"type": "custom", "name": "每小時頁數比較表", "description": "比較每一本書的頁數與時間", "acceptance_ids": ["AC-3"]}
LOG = {"type": "form", "collection": "logs", "submit_label": "記下頁數", "success_message": "頁數已記下", "default_status": "完成",
       "fields": [{"name": "book", "label": "書名", "type": "select", "options": ["海邊的燈塔", "山裡的郵局"], "required": True}, {"name": "pages", "label": "頁數", "type": "number", "required": True}]}
SPEC = {**copy.deepcopy(TOOLS), "app_name": "讀書本", "nav": [{"label": "登記", "to": "/"}, {"label": "比較", "to": "/compare"}],
        "pages": [_page("登記", "/", LOG), _page("比較", "/compare", {"type": "section_title", "text": "看看哪本讀得快"}, GAP)]}
ISSUES = [{"criterion_id": "AC-3", "status": "fail", "owner": "dev", "note": "「每小時頁數比較表」只有文字占位，沒有「看看哪本讀得快」的比較"}]
PAGE = "src/generated/pages/Page1.jsx"
REAL = ("<GroupSummary title=\"比較\" groupBy=\"book\" columns={" + json.dumps(SPEED["columns"], ensure_ascii=False) + "} sort=\"rate\" />")
FIXED = "<table><tbody><tr><td>海邊的燈塔</td><td>80</td></tr><tr><td>山裡的郵局</td><td>95</td></tr></tbody></table>"


class Placeholder(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = VersionStore(Path(self.tmp.name))
        self.was = llm.complete, llm.available, llm.strong_allowed
        llm.available, llm.strong_allowed = (lambda: True), (lambda: False)
        self.base = agent.build_poc(SPEC, project_id="t", store=self.store, serve=False)
        self.src = (Path(self.base["source_path"]) / PAGE).read_text(encoding="utf-8")
        self.box = fixer.PLACEHOLDER.search(self.src).group(0)

    def tearDown(self):
        llm.complete, llm.available, llm.strong_allowed = self.was
        self.tmp.cleanup()

    def fix(self, content, base="v1"):
        llm.complete = lambda *a, **k: json.dumps({"summary": "改好了", "files": [{"path": PAGE, "content": content}]})
        return agent.build_poc(SPEC, project_id="t", store=self.store, base_version=base, acceptance_feedback=ISSUES, serve=False)

    def real(self):
        return self.src.replace(self.box, REAL).replace("import React from 'react'\n", "import React from 'react'\nimport { GroupSummary } from '../../lib/worktools.jsx'\n")

    def test_a_real_feature_takes_the_place_of_the_box_also_in_a_project_made_before(self):
        self.assertEqual([g["name"] for g in self.base["vocabulary_gaps"]], [GAP["name"]])
        for lib in ("worktools.js", "worktools.jsx"):
            (Path(self.base["source_path"]) / "src/lib" / lib).unlink()
        b = self.fix(self.real())
        self.assertEqual((b["status"], b["fix_patch_files"], b["fix_rejections"]), ("success", [PAGE], []), b["build_log"][-800:])
        self.assertEqual(b["vocabulary_gaps"], [])
        self.assertFalse([x for x in b["known_limitations"] if "還沒做" in x])
        self.assertEqual([(g["name"], g["live"], g["route"]) for g in b["filled_gaps"]], [(GAP["name"], True, "/compare")])
        again = self.fix(self.real().replace("title=\"比較\" groupBy", "title=\"比較一下\" groupBy"), base="v2")          # the round after that starts from the fixed page
        self.assertEqual((again["vocabulary_gaps"], [g["live"] for g in again["filled_gaps"]]), ([], [True]))
        # ... and it is a pass only when the run operated it
        srv = PreviewServer(Path(self.tmp.name), port=0).start()
        self.addCleanup(srv.stop)
        look = [{"action": "goto", "value": "#/compare"}, {"action": "assert_visible", "selector": "testid=summary-row"}]
        work = [{"action": "click", "selector": "role=link[name=登記]"}, {"action": "select", "selector": "select[name=book]", "value": "山裡的郵局"},
                {"action": "fill", "selector": "input[name=pages]", "value": "300"}, {"action": "click", "selector": "role=button[name=記下頁數]"},
                {"action": "click", "selector": "role=link[name=比較]"}, {"action": "assert_visible", "selector": "testid=summary-row"}]
        for steps, want in ((look, "unknown"), (look + work, None), (look + [work[0], work[4], work[5]], "unknown")):
            r = run_steps(f"http://127.0.0.1:{srv.port}/preview/t/v2/", steps, Path(self.tmp.name) / "shots", step_timeout_ms=4000)
            self.assertEqual([(s["index"], s["error"], s["url"], s["visible_text"][:300]) for s in r["steps"] if not s["ok"]], [])
            got = acceptance.unproven(b["filled_gaps"][0], steps, r)
            self.assertEqual(got and got["status"], want)

    def test_fixed_numbers_or_nothing_in_its_place_is_still_missing(self):
        for text in (FIXED, "", "<p>每小時頁數比較表 80 95</p>"):
            b = self.fix(self.src.replace(self.box, text))
            self.assertEqual((b["fix_rejections"], [g["live"] for g in b["filled_gaps"]]), ([], [False]), text)
            self.assertEqual([g["name"] for g in b["vocabulary_gaps"]], [GAP["name"]])
            self.assertTrue([x for x in b["known_limitations"] if "還沒做" in x])

    def test_a_box_under_another_name_is_still_a_box(self):
        b = self.fix(self.src.replace(self.box, self.box.replace(GAP["name"], "已完成的比較表")))
        self.assertEqual((b["filled_gaps"], [g["name"] for g in b["vocabulary_gaps"]]), ([], [GAP["name"]]))

    def test_real_wording_stays_protected(self):
        b = self.fix(self.real().replace("看看哪本讀得快", "比較一下"))
        self.assertEqual([r["kind"] for r in b["fix_rejections"]], ["copy"] * 3)
        self.assertEqual([g["name"] for g in b["vocabulary_gaps"]], [GAP["name"]])

    def test_the_same_words_on_a_real_title_are_protected(self):
        root = Path(self.base["source_path"])
        both = self.src.replace(self.box, f'<Section title="{GAP["name"]}">{self.box}</Section>')
        (root / PAGE).write_text(both, encoding="utf-8")
        patch = lambda text: {"files": [{"path": PAGE, "content": text}]}
        fixer.check_copy_preserved(root, SPEC, ISSUES, patch(both.replace(self.box, REAL)))
        with self.assertRaises(fixer.CopyGuardError):
            fixer.check_copy_preserved(root, SPEC, ISSUES, patch(both.replace(self.box, REAL).replace(GAP["name"], "比較")))

    def test_the_model_is_told_what_it_can_use(self):
        for w in ("GroupSummary", "Timer", "CustomPlaceholder", "worktools.jsx"):
            self.assertIn(w, fixer.SYSTEM)
        self.assertIn("src/lib/store.jsx", {k.replace("\\", "/") for k in fixer._context_files(Path(self.base["source_path"]))})


class Proof(unittest.TestCase):
    GAP = {"name": "每小時比較", "route": "/compare", "page": "比較"}

    def verdict(self, *looks, steps=None):
        """looks: (route, text) after each step."""
        steps = steps or [{"action": "goto", "value": "#/compare"}, {"action": "click", "selector": "x"}, {"action": "assert_visible", "selector": "y"}]
        r = acceptance.unproven(self.GAP, steps, {"steps": [{"ok": True, "url": f"http://x/#{p}", "visible_text": t} for p, t in looks]})
        return r and r["status"]

    def test_numbers_that_do_not_move_fail(self):
        self.assertEqual(self.verdict(("/compare", "燈塔 80"), ("/compare", "已新增\n燈塔 80"), ("/compare", "燈塔 80")), "fail")
        self.assertIsNone(self.verdict(("/compare", "燈塔 80"), ("/compare", "燈塔 95"), ("/compare", "燈塔 95")))

    def test_seen_only_afterwards_or_only_typed_is_not_known(self):
        self.assertEqual(self.verdict(("/", "表單"), ("/", "表單"), ("/", "表單")), "unknown")
        fill = [{"action": "goto", "value": "#/compare"}, {"action": "fill", "selector": "x", "value": "1"}, {"action": "assert_visible", "selector": "y"}]
        self.assertEqual(self.verdict(*[("/compare", "燈塔 80")] * 3, steps=fill), "unknown")


if __name__ == "__main__":
    unittest.main()
