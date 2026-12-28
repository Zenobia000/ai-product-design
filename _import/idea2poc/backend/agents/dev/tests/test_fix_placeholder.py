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
        self.assertEqual([g["name"] for g in b["vocabulary_gaps"]], [GAP["name"]])            # still said until acceptance has operated it
        self.assertTrue([x for x in b["known_limitations"] if "還沒做" in x])
        self.assertEqual([(g["name"], g["live"], g["route"]) for g in b["filled_gaps"]], [(GAP["name"], True, "/compare")])
        again = self.fix(self.real().replace("title=\"比較\" groupBy", "title=\"比較一下\" groupBy"), base="v2")          # the round after that starts from the fixed page
        self.assertEqual([g["live"] for g in again["filled_gaps"]], [True])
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
        for text in (FIXED, "", "<p>每小時頁數比較表 80 95</p>", '<Kpi items={[{label: "海邊的燈塔", value: 80}]} />', "<button onClick={() => {}}>比較</button>",
                     "<button onClick={ ( ) => { /* 之後再做 */ } }>比較</button>", "{/* <GroupSummary /> */}<p>80</p>"):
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


class Live(unittest.TestCase):
    """What came in place of the box, read from the source alone."""
    BOX = '<CustomPlaceholder name="比較" description="" />'
    PAGE = "<Page title=\"比較\">{}</Page>"

    def live(self, was, now, parts=None):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for rel, text in {"src/generated/pages/Page0.jsx": self.PAGE.format(now), **(parts or {})}.items():
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                (root / rel).write_text(text, encoding="utf-8")
            got = fixer.filled_gaps(root, {"src/generated/pages/Page0.jsx": self.PAGE.format(was + self.BOX)}, [{"name": "比較", "route": "/"}], [{"page": "比較", "name": "比較"}])
            return [g["live"] for g in got]

    def test_one_component_for_the_list_and_the_box_together(self):
        self.assertEqual(self.live('<ListView collection="logs" />', '<GroupSummary groupBy="book" />'), [True])
        self.assertEqual(self.live('<ListView collection="logs" title="紀錄" />', '<ListView collection="logs" title="各書比較" /><p>80</p>'), [False])

    def test_a_component_two_files_down(self):
        page = "import Compare from '../components/Compare.jsx'\n<Compare />"
        parts = {"src/generated/components/Compare.jsx": "import Table from './Table.jsx'\nexport default () => <Table />",
                 "src/generated/components/Table.jsx": "export default () => <GroupSummary groupBy=\"book\" />"}
        self.assertEqual(self.live("", page, parts), [True])
        self.assertEqual(self.live("", page, {**parts, "src/generated/components/Table.jsx": "export default () => <p>80</p>"}), [False])

    def test_figures_from_the_records_and_buttons_that_do_something_count(self):
        for now in ('<Kpi items={[{label: "頁數", collection: "logs", agg: "sum", field: "pages"}]} />', "<Kpi items={rows} />", "<button onClick={() => setOpen(true)}>比較</button>"):
            self.assertEqual(self.live("", now), [True], now)

    def test_a_box_whose_name_holds_quotes_is_a_box(self):
        self.assertEqual(fixer._placeholders('<CustomPlaceholder name={"讀\\"好書\\"的>比較"} description="" />'), ['讀"好書"的>比較'])


class TimerProof(unittest.TestCase):
    """The clock runs as soon as 開始 was pressed: it says nothing about 結束."""
    GAP = {"name": "讀書計時器", "route": "/", "page": "讀書"}
    START, STOP = {"action": "click", "selector": "role=button[name=開始]"}, {"action": "click", "selector": "role=button[name=結束]"}
    LOOK = {"action": "assert_visible", "selector": "x"}

    def verdict(self, ops, texts, gap=None):
        steps = [{"action": "goto", "value": "#/"}, *ops]
        self.assertEqual(len(steps), len(texts))
        r = acceptance.unproven(gap or self.GAP, steps, {"steps": [{"ok": True, "url": "http://x/#/", "visible_text": t} for t in texts]})
        return r and r["status"]

    def test_started_and_never_stopped_is_not_known(self):
        texts = ["書名 *\n00:00:00\n開始\n結束", "書名 *\n00:00:00\n計時中：燈塔", "書名 *\n00:00:01\n計時中：燈塔"]
        self.assertEqual(self.verdict([self.START, self.LOOK], texts), "unknown")
        self.assertEqual(self.verdict([self.START, self.LOOK], texts, {"name": "專注模式", "route": "/"}), "unknown")          # known by its clock
        self.assertEqual(self.verdict([self.START, self.LOOK], ["已經過 0 秒", "已經過 0 秒", "已經過 2 秒"]), "unknown")

    def test_a_stop_button_that_does_nothing_fails(self):
        self.assertEqual(self.verdict([self.START, self.STOP, self.LOOK], ["00:00:00", "00:00:01\n計時中", "00:00:02\n計時中", "00:00:03\n計時中"]), "fail")
        self.assertEqual(self.verdict([self.START, self.STOP, self.LOOK], ["00:00:00", "00:00:01\n計時中", "00:00:02", "00:00:02"]), "fail")

    def test_a_record_after_the_stop_is_the_answer(self):
        self.assertIsNone(self.verdict([self.START, self.STOP], ["00:00:00", "00:00:01\n計時中", "00:00:00\n已記下 1 秒"]))
        self.assertIsNone(self.verdict([self.START, self.STOP], ["燈塔 5 分\n00:00:00", "燈塔 5 分\n00:00:01", "燈塔 5 分\n燈塔 1 分\n00:00:00"]))
        self.assertIsNone(self.verdict([self.START, {"action": "click", "selector": "testid=done"}], ["00:00", "00:01\n計時中", "00:01\n這次 1 秒"]))

    def test_in_a_browser(self):
        """The shipped timer, and one a fix wrote itself whose stop button does nothing."""
        box = {"type": "custom", "name": "讀書計時器", "description": "按開始和結束，記下讀了多久", "acceptance_ids": ["AC-3"]}
        spec = {**copy.deepcopy(TOOLS), "app_name": "讀書本", "nav": [{"label": "讀書", "to": "/"}], "pages": [_page("讀書", "/", box)]}
        page = "src/generated/pages/Page0.jsx"
        ours = '<Timer id="t" title="讀書" collection="sessions" field="minutes" fields={[{name:"book",label:"書名",type:"select",required:true,options:["海邊的燈塔"]}]} />'
        broken = """import React, { useEffect, useState } from 'react'
export default function Watch() {
  const [from, setFrom] = useState(null)
  const [now, setNow] = useState(0)
  useEffect(() => { if (from === null) return undefined; const t = setInterval(() => setNow(Date.now()), 200); return () => clearInterval(t) }, [from])
  const s = from === null ? 0 : Math.max(0, Math.round((now - from) / 1000))
  return <div><p>{`00:00:${String(s).padStart(2, '0')}`}</p><button onClick={() => setFrom(Date.now())}>開始</button><button onClick={() => console.log('stop')}>結束</button></div>
}
"""
        pick, wait = {"action": "select", "selector": "select[name=book]", "value": "海邊的燈塔"}, {"action": "wait", "value": "1300"}
        was = llm.complete, llm.available, llm.strong_allowed
        llm.available, llm.strong_allowed = (lambda: True), (lambda: False)
        try:
            with tempfile.TemporaryDirectory() as d:
                store = VersionStore(Path(d))
                src = (Path(agent.build_poc(spec, project_id="t", store=store, serve=False)["source_path"]) / page).read_text(encoding="utf-8")
                put = lambda tag, line: src.replace(fixer.PLACEHOLDER.search(src).group(0), tag).replace("import React from 'react'\n", "import React from 'react'\n" + line + "\n")
                srv = PreviewServer(Path(d), port=0).start()
                self.addCleanup(srv.stop)
                for files, runs in (([(page, put(ours, "import { Timer } from '../../lib/worktools.jsx'"))],
                                     (([pick, self.START, wait], "unknown"), ([self.START], "unknown"), ([pick, self.START, wait, self.STOP], None))),
                                    ([(page, put("<Watch />", "import Watch from '../components/Watch.jsx'")), ("src/generated/components/Watch.jsx", broken)],
                                     (([self.START, wait], "unknown"), ([self.START, wait, self.STOP, wait], "fail")))):
                    llm.complete = lambda *a, **k: json.dumps({"summary": "改好了", "files": [{"path": p, "content": c} for p, c in files]})
                    b = agent.build_poc(spec, project_id="t", store=store, base_version="v1", acceptance_feedback=ISSUES, serve=False)
                    self.assertEqual([g["live"] for g in b["filled_gaps"]], [True], b["build_log"][-800:])
                    for ops, want in runs:
                        steps = [{"action": "goto", "value": "#/"}, *ops]
                        r = run_steps(f"http://127.0.0.1:{srv.port}/preview/t/{b['version']}/", steps, Path(d) / "shots", step_timeout_ms=4000)
                        self.assertEqual([(s["index"], s["error"], s["url"], s["visible_text"][-300:], r["console_errors"][:2]) for s in r["steps"] if not s["ok"]], [])
                        got = acceptance.unproven(b["filled_gaps"][0], steps, r)
                        self.assertEqual(got and got["status"], want, (ops, [s["visible_text"][-160:] for s in r["steps"]]))
        finally:
            llm.complete, llm.available, llm.strong_allowed = was

    def test_a_total_that_changes_with_the_stop_is_an_answer(self):
        self.assertIsNone(self.verdict([self.START, self.STOP], ["今日累計 5 分\n00:00:00", "今日累計 5 分\n00:00:01", "今日累計 6 分\n00:00:00"]))
        self.assertIsNone(self.verdict([self.START, self.STOP], ["今日累計\n5\n分鐘\n00:00:00", "今日累計\n5\n分鐘\n00:00:01", "今日累計\n6\n分鐘\n00:00:00"]))
        for a, b in (("今日累計 5 秒", "今日累計 8 秒"), ("今日累計\n00:05:00", "今日累計\n00:05:03"), ("今日累計 59 秒", "今日累計 1 分 2 秒")):      # it stood still while the clock ran
            self.assertIsNone(self.verdict([self.START, self.LOOK, self.STOP, self.LOOK], [f"00:00:00\n{a}", f"00:00:00\n{a}", f"00:00:03\n{a}", f"00:00:00\n{b}", f"00:00:00\n{b}"]), a)

    def test_a_clock_that_goes_on_is_not_a_total(self):
        ops = [self.START, self.LOOK, self.STOP, self.LOOK]
        for unit in ("已經過 {} 秒", "00:00:0{}", "{}\n秒", "已經過 0.{} 分", "已經過 {} 秒\n00:00:0{}"):
            for ticks in ((0, 0, 3, 3, 5), (0, 0, 2, 3, 3), (0, 1, 3, 4, 6)):
                self.assertEqual(self.verdict(ops, [unit.replace("{}", str(n)) for n in ticks]), "fail", (unit, ticks))
        # stopped at once, or no other clock to compare with: it may be either
        self.assertEqual(self.verdict([self.START, self.STOP], ["已經過 0 秒", "已經過 0 秒", "已經過 1 秒"]), "unknown")
        # two clocks a moment apart, the stop does nothing
        self.assertNotEqual(self.verdict([self.START, self.LOOK, self.STOP], ["00:00:00\n已經過 0 秒", "00:00:00\n已經過 0 秒", "00:00:01\n已經過 0 秒", "00:00:01\n已經過 1 秒"]), None)
        self.assertEqual(self.verdict([self.START, self.LOOK], ["今日累計 5 分\n00:00:00", "今日累計 5 分\n00:00:01", "今日累計 5 分\n00:00:03"]), "unknown")

    def test_a_start_that_was_refused_is_not_known(self):
        self.assertEqual(self.verdict([self.START, self.STOP], ["書名 *\n00:00:00", "書名 *請先填書名\n00:00:00", "書名 *請先填書名\n00:00:00"]), "unknown")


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

    def test_a_figure_whose_label_sounds_like_a_message(self):
        for a, b in (("已讀 120 頁", "已讀 150 頁"), ("成功率 80%", "成功率 90%"), ("已收款 NT$500", "已收款 NT$1,500"), ("已完成 3 本", "已完成 4 本")):
            self.assertIsNone(self.verdict(("/compare", a), ("/compare", b), ("/compare", b)), a)
            self.assertEqual(self.verdict(("/compare", a), ("/compare", "已新增 1 筆\n" + a), ("/compare", "新增成功 1 筆\n" + a)), "fail", a)

    def test_only_refused_or_a_clock_that_ticks_is_not_an_answer(self):
        self.assertEqual(self.verdict(("/compare", "燈塔 80\n書名 *"), ("/compare", "燈塔 80\n書名 *請先填書名"), ("/compare", "燈塔 80\n書名 *請先填書名")), "unknown")
        self.assertEqual(self.verdict(("/compare", "燈塔 80\n00:00:00"), ("/compare", "燈塔 80\n00:00:00"), ("/compare", "燈塔 80\n00:00:01")), "unknown")
        self.assertEqual(self.verdict(("/compare", "燈塔 80\n00:00:01"), ("/compare", "已記下 1 秒\n燈塔 80\n00:00:01"), ("/compare", "已記下 1 秒\n燈塔 80\n00:00:01")), "fail")
        was, self.GAP = self.GAP, {"name": "借書登記", "route": "/compare"}            # not a figure: any answer of the page, but not 「必填」
        try:
            for said in ("書名 *請先填書名", "書名 *\n書名為必填", "書名 *\n書名不可為空"):
                self.assertEqual(self.verdict(("/compare", "書名 *"), ("/compare", said), ("/compare", said)), "unknown", said)
            self.assertIsNone(self.verdict(("/compare", "書名 *"), ("/compare", "書名 *\n燈塔"), ("/compare", "書名 *\n燈塔")))
        finally:
            self.GAP = was

    def test_seen_only_afterwards_or_only_typed_is_not_known(self):
        self.assertEqual(self.verdict(("/", "表單"), ("/", "表單"), ("/", "表單")), "unknown")
        fill = [{"action": "goto", "value": "#/compare"}, {"action": "fill", "selector": "x", "value": "1"}, {"action": "assert_visible", "selector": "y"}]
        self.assertEqual(self.verdict(*[("/compare", "燈塔 80")] * 3, steps=fill), "unknown")


if __name__ == "__main__":
    unittest.main()
