"""Copy with quotes, backslashes and entities in it: the page builds and shows exactly what was written."""
import copy, json, tempfile, unittest
from pathlib import Path

from backend.agents.dev import agent, codegen
from backend.agents.dev.tests.test_worktools import READ, SPEC, SPEED, _page
from pocrt import PreviewServer, VersionStore
from pocrt.export import _pages
from pocrt.screenshot import run_steps

ODD = '讀"好書"計時\\一&amp;二'
FORM = {"type": "form", "collection": "logs", "submit_label": f"記下{ODD}", "success_message": f"好了{ODD}", "fields": [{"name": "pages", "label": f"頁數{ODD}", "type": "number"}]}


class Quotes(unittest.TestCase):
    def test_attribute(self):
        self.assertEqual(codegen.at("讀好書"), '"讀好書"')
        self.assertEqual(codegen.at('讀"好書"'), '{"讀\\"好書\\""}')
        self.assertEqual(codegen.at("一\n二"), '{"一\\n二"}')

    def test_the_page_shows_the_words_as_written(self):
        spec = {**copy.deepcopy(SPEC), "app_name": f"書桌{ODD}", "nav": [{"label": "讀書", "to": "/"}, {"label": "登記", "to": "/log"}],
                "pages": [_page(f"頁{ODD}", "/", {"type": "hero", "title": f"大字{ODD}", "subtitle": f"小字{ODD}", "cta": {"label": f"去{ODD}", "to": "/log"}},
                                {**READ, "title": f"計時{ODD}", "start_label": f"開始{ODD}"}, {**SPEED, "title": f"比較{ODD}"},
                                {"type": "custom", "name": f"占位{ODD}", "description": f"說明{ODD}", "acceptance_ids": []}),
                          _page("登記", "/log", {"type": "section_title", "text": f"段落{ODD}"}, FORM)]}
        with tempfile.TemporaryDirectory() as d:
            b = agent.build_poc(spec, project_id="q", store=VersionStore(Path(d)), serve=False)
            self.assertEqual(b["status"], "success", b["build_log"][-1500:])
            self.assertFalse([x for x in b["known_limitations"] if "占位頁" in x])
            self.assertEqual([p["name"] for p in _pages(VersionStore(Path(d)).get("q", "v1"))], [f"頁{ODD}", "登記"])
            srv = PreviewServer(Path(d), port=0).start()
            try:
                r = run_steps(f"http://127.0.0.1:{srv.port}/preview/q/v1/", [{"action": "goto", "value": "#/"}, {"action": "goto", "value": "#/log"}], Path(d) / "shots")
            finally:
                srv.stop()
        home, log = (s["visible_text"] for s in r["steps"][-2:])
        for word in ("大字", "小字", "去", "計時", "開始", "比較", "占位"):
            self.assertIn(word + ODD, home)
        for word in ("段落", "記下", "頁數"):
            self.assertIn(word + ODD, log)


if __name__ == "__main__":
    unittest.main()
