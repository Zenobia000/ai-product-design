"""timer and group_summary in a real browser. The data is made up (books, training, spending, shops)."""
import copy, json, subprocess, tempfile, unittest
from pathlib import Path

from backend.agents.dev import agent, codegen
from pocrt import PreviewServer, VersionStore

ROOT = Path(__file__).resolve().parents[4]
FIXTURES = ROOT / "poc-runtime/fixtures"
BASE = json.loads((FIXTURES / "tools_design_spec.json").read_text(encoding="utf-8"))
READ = {"type": "timer", "title": "讀書計時", "collection": "sessions", "field": "minutes", "unit": "minutes", "date_field": "date", "values": {"title": "{book}"},
        "fields": [{"name": "book", "label": "書名", "type": "select", "required": True, "options_from": {"collection": "books", "field": "title"}}],
        "start_label": "開始計時", "stop_label": "結束", "success_text": "{book}：已記下 {elapsed}"}
TRAIN = {"type": "timer", "title": "訓練計時", "collection": "workouts", "field": "seconds", "unit": "seconds",
         "fields": [{"name": "move", "label": "動作", "type": "select", "required": True, "options": ["深蹲", "划船"]}, {"name": "sets", "label": "組數", "type": "number"}]}
SPEED = {"type": "group_summary", "title": "各書閱讀效率", "group_by": "book", "group_label": "書名", "sort": "rate", "order": "desc", "no_ratio_text": "尚無時間",
         "columns": [{"key": "pages", "label": "頁數", "collection": "logs", "agg": "sum", "field": "pages"},
                     {"key": "mins", "label": "分鐘", "collection": "sessions", "agg": "sum", "field": "minutes"},
                     {"key": "rate", "label": "每小時頁數", "ratio": {"num": "pages", "den": "mins", "scale": 60}}]}
MONEY = {"type": "group_summary", "title": "各類別花費", "group_by": "category", "group_label": "類別",
         "columns": [{"key": "n", "label": "筆數", "collection": "spending", "agg": "count"},
                     {"key": "sum", "label": "合計", "collection": "spending", "agg": "sum", "field": "amount", "prefix": "NT$ "},
                     {"key": "food", "label": "午餐合計", "collection": "spending", "agg": "sum", "field": "amount", "where": {"meal": "午餐"}, "prefix": "NT$ "},
                     {"key": "avg", "label": "平均", "collection": "spending", "agg": "avg", "field": "amount", "prefix": "NT$ "}], "sort": "sum"}
SHOPS = {"type": "group_summary", "title": "店家比較", "group_by": "shop", "group_label": "店家", "empty_text": "還沒有評分",
         "columns": [{"key": f"c{i}", "label": f"第 {i} 項評分平均", "collection": "ratings", "agg": "avg", "field": "score"} for i in range(1, 9)]}


def _page(name, route, *comps):
    return {"name": name, "route": route, "purpose": "", "maps_to_feature": name, "components": [{"type": "navbar"}, *comps], "states": [], "copy": {"empty": "沒有資料"}}


SPEC = {**copy.deepcopy(BASE), "app_name": "計時與比較",
        "nav": [{"label": n, "to": r} for n, r in (("讀書", "/"), ("訓練", "/train"), ("效率", "/speed"), ("花費", "/money"), ("店家", "/shops"))],
        "data_model": {
            "books": {"rows": [{"id": 1, "title": "海邊的燈塔"}, {"id": 2, "title": "山裡的郵局"}]},
            "sessions": {"rows": [{"id": 1, "title": "海邊的燈塔", "book": " 海邊的燈塔 ", "minutes": 30, "date": "2027-01-02"},
                                  {"id": 2, "title": "只有時間", "book": "只有時間", "minutes": 20, "date": "2027-01-02"}]},
            "logs": {"rows": [{"id": 1, "book": "海邊的燈塔", "pages": "40"}, {"id": 2, "book": "海邊的燈塔", "pages": "忘了"},
                              {"id": 3, "book": "山裡的郵局", "pages": 1200}, {"id": 4, "book": "", "pages": 5}]},
            "workouts": {"rows": []},
            "spending": {"rows": [{"id": 1, "category": "餐飲", "meal": "午餐", "amount": 120}, {"id": 2, "category": "餐飲", "meal": "晚餐", "amount": "1,080"},
                                  {"id": 3, "category": "交通", "meal": "", "amount": 50}]},
            "ratings": {"rows": [{"id": 1, "shop": "很長很長很長的店名也不可以把整個頁面撐開", "score": 4.5}, {"id": 2, "shop": "街角", "score": "沒寫"}]}},
        "pages": [_page("讀書", "/", READ, {"type": "list", "collection": "sessions", "title_field": "title", "meta": [{"field": "minutes", "label": "分鐘"}]}),
                  _page("訓練", "/train", TRAIN, {"type": "list", "collection": "workouts", "title_field": "move", "meta": [{"field": "seconds", "label": "秒"}, {"field": "sets", "label": "組"}]}),
                  _page("效率", "/speed", SPEED), _page("花費", "/money", MONEY), _page("店家", "/shops", SHOPS)]}

HELPERS = """
import { chromium } from 'playwright'
const url = process.argv[1]
const browser = await chromium.launch({ args: ['--no-sandbox'] })
const page = await (await browser.newContext({ viewport: { width: 1280, height: 800 } })).newPage()
const errors = []
page.on('pageerror', (e) => errors.push(String(e))); page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()) })
const t = (id) => page.getByTestId(id)
const go = async (label) => { await page.locator('nav').getByRole('link', { name: label, exact: true }).first().click() }
const table = () => page.$$eval('[data-testid=summary-row]', (rs) => rs.map((r) => [r.dataset.group, ...[...r.querySelectorAll('td')].map((c) => c.innerText)]))
const rows = () => page.$$eval('[data-testid=row], [data-testid=card]', (rs) => rs.length)
const out = {}
"""


class WorkTools(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.store = VersionStore(Path(cls.tmp.name))
        cls.srv = PreviewServer(Path(cls.tmp.name), port=0).start()
        cls.b = agent.build_poc(SPEC, project_id="w", store=cls.store, serve=False)
        assert cls.b["status"] == "success", cls.b["build_log"]
        cls.url = f"http://127.0.0.1:{cls.srv.port}/preview/w/v1/"

    @classmethod
    def tearDownClass(cls):
        cls.srv.stop(); cls.tmp.cleanup()

    def browse(self, body):
        code = HELPERS + "try {\n" + body + "\n} finally { await browser.close() }\nconsole.log(JSON.stringify({ ...out, errors }))"
        r = subprocess.run(["node", "--input-type=module", "-e", code, self.url], cwd=ROOT / "poc-runtime/screenshot", capture_output=True, text=True, encoding="utf-8", timeout=90)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        out = json.loads(r.stdout.strip().splitlines()[-1])
        self.assertEqual(out["errors"], [])
        return out

    def test_nothing_is_reported_as_missing(self):
        self.assertEqual(self.b["vocabulary_gaps"], [])

    def test_time_comes_from_the_clock_and_goes_into_the_record(self):
        """The page sleeps for ten minutes: its ticks run once, the time is right all the same."""
        o = self.browse("""
await page.clock.install()
await page.goto(url)
out.before = await rows()
await t('timer-start').click()
out.asked = await page.getByRole('alert').innerText(); out.stillIdle = await t('timer').getAttribute('data-state')
await page.locator('select[name=book]').selectOption('山裡的郵局')
await t('timer-start').click()
out.locked = await page.locator('select[name=book]').isDisabled()
await page.clock.fastForward('10:30')
out.shown = await t('timer-elapsed').innerText()
await t('timer-stop').click()
out.said = await t('timer-status').innerText(); out.after = await rows(); out.text = await page.locator('main').innerText()
""")
        self.assertEqual((o["asked"], o["stillIdle"], o["locked"], o["shown"]), ("請先填書名", "idle", True, "00:10:30"))
        self.assertEqual(o["said"], "山裡的郵局：已記下 10 分 30 秒")
        self.assertEqual(o["after"], o["before"] + 1)
        self.assertIn("10.5", o["text"])

    def test_a_double_click_counts_once(self):
        o = self.browse("""
await page.goto(url); await go('訓練')
await page.locator('select[name=move]').selectOption('深蹲')
await t('timer-start').dblclick()
out.running = await t('timer').getAttribute('data-state')
await page.waitForTimeout(1100)
await t('timer-stop').dblclick()
out.state = await t('timer').getAttribute('data-state'); out.rows = await rows()
await page.locator('select[name=move]').selectOption('划船')
await page.evaluate(() => { const b = document.querySelector('[data-testid=timer-start]'); b.click(); b.click() })
await page.evaluate(() => { const b = document.querySelector('[data-testid=timer-stop]'); b.click(); b.click() })
out.rows2 = await rows()
""")
        self.assertEqual((o["running"], o["state"], o["rows"], o["rows2"]), ("running", "idle", 1, 2))

    def test_two_timers_do_not_touch_each_other_and_survive_another_page_but_not_a_reload(self):
        o = self.browse("""
await page.goto(url)
await page.locator('select[name=book]').selectOption('海邊的燈塔'); await t('timer-start').click()
await go('訓練')
out.other = await t('timer').getAttribute('data-state'); out.otherTime = await t('timer-elapsed').innerText()
await page.locator('select[name=move]').selectOption('划船'); await page.locator('input[name=sets]').fill('3'); await t('timer-start').click()
await page.waitForTimeout(1100); await t('timer-stop').click()
out.train = await page.locator('main').innerText()
await go('讀書')
out.back = await t('timer').getAttribute('data-state'); out.time = await t('timer-elapsed').innerText(); out.kept = await page.locator('select[name=book]').inputValue()
out.note = await t('timer-note').innerText(); out.n = await rows()
await page.reload()
out.reloaded = await t('timer').getAttribute('data-state'); out.zero = await t('timer-elapsed').innerText(); out.n2 = await rows()
""")
        self.assertEqual((o["other"], o["otherTime"], o["back"], o["kept"]), ("idle", "00:00:00", "running", "海邊的燈塔"))
        self.assertNotEqual(o["time"], "00:00:00")
        self.assertIn("划船", o["train"])
        self.assertIn("重新整理頁面會歸零", o["note"])
        self.assertEqual((o["reloaded"], o["zero"], o["n2"]), ("idle", "00:00:00", o["n"]))

    def test_keyboard_and_screen_reader(self):
        o = self.browse("""
await page.goto(url + '#/train')
await page.locator('select[name=move]').selectOption('深蹲')
await t('timer-start').focus(); await page.keyboard.press('Enter'); await page.keyboard.press('Enter')
out.running = await t('timer').getAttribute('data-state')
out.focus = await page.evaluate(() => document.activeElement.dataset.testid)
out.live = await t('timer-elapsed').getAttribute('aria-live'); out.role = await t('timer-status').getAttribute('role')
await page.evaluate(() => { window.__n = 0; new MutationObserver(() => window.__n++).observe(document.querySelector('[data-testid=timer-status]'), { childList: true, characterData: true, subtree: true }) })
await page.waitForTimeout(2100)
out.changes = await page.evaluate(() => window.__n)
await page.keyboard.press('Tab'); await page.keyboard.press('Space')
out.state = await t('timer').getAttribute('data-state'); out.said = await t('timer-status').innerText()
""")
        self.assertEqual((o["running"], o["focus"], o["live"], o["role"], o["changes"], o["state"]), ("running", "timer-start", "off", "status", 0, "idle"))
        self.assertRegex(o["said"], r"已記下 [23] 秒")

    def test_two_collections_are_joined_and_nothing_is_lost(self):
        o = self.browse("""
await page.goto(url + '#/speed')
out.rows = await table()
await t('summary-sort-rate').click(); out.up = (await table()).map((r) => r[0])
await t('summary-sort-group').click(); out.byName = await page.locator('th[aria-sort=ascending]').innerText()
await go('讀書'); await page.locator('select[name=book]').selectOption('山裡的郵局'); await t('timer-start').click(); await page.waitForTimeout(1300); await t('timer-stop').click()
await go('效率'); out.live = await table()
await page.goto(url + '#/speed?state=empty'); out.empty = await t('summary-empty').innerText()
""")
        self.assertEqual(o["rows"], [["海邊的燈塔", "40", "30", "80"], ["只有時間", "0", "20", "0"], ["山裡的郵局", "1,200", "0", "尚無時間"]])
        self.assertEqual(o["up"], ["只有時間", "海邊的燈塔", "山裡的郵局"])                 # what cannot be computed stays last both ways
        self.assertIn("書名", o["byName"])
        self.assertEqual(o["live"][0][0], "山裡的郵局")
        self.assertNotIn("NaN", json.dumps(o)); self.assertNotIn("Infinity", json.dumps(o)); self.assertNotIn("∞", json.dumps(o))
        self.assertEqual(o["empty"], "還沒有可以比較的紀錄")

    def test_one_collection_count_sum_avg_where(self):
        o = self.browse("await page.goto(url + '#/money'); out.rows = await table()")
        self.assertEqual(o["rows"], [["餐飲", "2", "NT$ 1,200", "NT$ 120", "NT$ 600"], ["交通", "1", "NT$ 50", "NT$ 0", "NT$ 50"]])

    def test_a_phone(self):
        o = self.browse("""
await page.setViewportSize({ width: 390, height: 844 })
const wide = () => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)
await page.goto(url + '#/shops'); await t('summary-row').first().waitFor()
out.shops = await wide(); out.scrolls = await page.$eval('[data-testid=group-summary] [role=region]', (e) => e.scrollWidth > e.clientWidth); out.rows = await table()
await page.goto(url + '#/train'); await t('timer').waitFor(); out.timer = await wide()
out.tall = await t('timer-start').evaluate((e) => e.getBoundingClientRect().height)
""")
        self.assertEqual((o["shops"], o["scrolls"], o["timer"]), (0, True, 0))
        self.assertGreaterEqual(o["tall"], 44)
        self.assertEqual([r[1] for r in o["rows"]], ["4.5", "尚無資料"])


class OldSpecs(unittest.TestCase):
    def test_pages_without_the_new_components_do_not_mention_them(self):
        """Their generated source is what it was: a fix made to such a page is still recognised and kept."""
        for f in sorted(FIXTURES.glob("*_design_spec.json")):
            files = codegen.generate_full(json.loads(f.read_text(encoding="utf-8")))[0]
            self.assertFalse([k for k, v in files.items() if "worktools" in v], f.name)


if __name__ == "__main__":
    unittest.main()
