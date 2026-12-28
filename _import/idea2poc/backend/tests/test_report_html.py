"""可下載的 AI 測試報告：網頁文字只當文字、沒有任何外連、超過大小寫明少幾張。"""
import base64
import re
from html.parser import HTMLParser
from urllib.parse import unquote

from backend.app import db, lifecycle
from backend.app.testing import report_html, stubs
from backend.app.testing.schemas import BlockedConnection
from backend.tests.test_c1_documents import ready
from backend.tests.test_c3_runs import begin, done, quick, until  # noqa: F401
from backend.tests.test_mvp_contract import client, pid  # noqa: F401

PNG = stubs.png(1280, 800)
EVIL = ['<script>alert(1)</script>', '</style><style>body{background:url(https://evil.example/x)}', '" onerror="alert(1)', "<img src=https://evil.example/p>",
        "</title><base href=https://evil.example/>", "javascript:alert(1)\u202e\x00"]


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags, self.text = [], []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        self.text.append(data)


def hostile():
    """每一個來自網頁或模型的欄位都塞惡意字串。"""
    bad = lambda n: EVIL[n % len(EVIL)]  # noqa: E731
    r = stubs.report("prj_abc", "run_demo-completed").model_copy(deep=True)
    for n, i in enumerate(r.issues):
        i.title, i.observed_fact, i.impact, i.possible_cause, i.recommendation = (bad(n + k) for k in range(5))
    for n, x in enumerate(r.results):
        x.persona_name, x.task_name, x.message = bad(n), bad(n + 1), bad(n + 2)
    for n, a in enumerate(r.actions):
        a.model_reason = bad(n)
        if a.target:
            a.target.label = bad(n + 3)
        a.input.text = bad(n + 4)
    for n, g in enumerate(r.chart.groups):
        g.page_title, g.page_key = bad(n), bad(n + 1)
    r.analysis.message = bad(1)
    return r


def render(report=None, image=lambda e: PNG, **kw):
    run = stubs.run("prj_abc", "run_demo-completed")
    return report_html.render(EVIL[0], report or hostile(), run, image, **kw).decode()


def test_text_from_the_site_and_the_model_stays_text():
    out = render()
    page = Page(out)
    assert {t for t, _ in page.tags} <= {"html", "head", "meta", "title", "style", "body", "div", "h1", "h2", "h3", "p", "b", "a", "ul", "ol", "li", "table", "thead", "tr",
                                         "th", "td", "br", "details", "summary", "span", "figure", "figcaption", "img", "main"}
    assert [t for t, _ in page.tags].count("style") == 1
    for tag, attrs in page.tags:
        assert not any(k.startswith("on") for k in attrs), (tag, attrs)
        assert "href" not in attrs or attrs["href"].startswith("#"), attrs
        assert "src" not in attrs or attrs["src"].startswith("data:image/png;base64,"), attrs
        assert "evil" not in str(attrs.get("style", ""))
    css = re.search(r"<style>(.*?)</style>", out, re.S).group(1)
    assert "url(" not in css and "@import" not in css
    assert "<script>alert(1)</script>" in "".join(page.text) and "\x00" not in out and "\u202e" not in out
    assert "default-src 'none'" in out and "AI 模擬，不是真人測試" in out and "分享前請先看過截圖" in out
    assert re.findall(r"<figcaption class=\"meta\">圖 (\d+)", out) == [str(n) for n in range(1, len(hostile().evidence) + 1)]


def test_costs_and_internal_ids_are_not_shown():
    out = render(stubs.report("prj_abc", "run_demo-completed"))
    for secret in ("US$", "cost", "budget", "run_demo", "evd_", "iss_", "att_", "act_", "prj_"):
        assert secret not in out, secret


def test_only_real_pictures_are_embedded_and_missing_ones_are_counted():
    r = stubs.report("prj_abc", "run_demo-completed")
    total = len(r.evidence)
    out = render(r, image=lambda e: b"<svg onload=alert(1)>")
    assert "data:image" not in out and f"有 {total} 張截圖沒有放進這個檔案" in out
    one = len(base64.b64encode(PNG))
    small = len(render(r, image=lambda e: None).encode())
    out = render(r, limit=small + 4096 + one + 600)
    assert out.count("data:image/png;base64,") == 1 and f"有 {total - 1} 張截圖沒有放進這個檔案" in out and len(out.encode()) <= small + 4096 + one + 600


def test_over_thirty_megabytes_says_how_many_are_missing():
    r = stubs.report("prj_abc", "run_demo-completed")
    big = PNG + b"0" * 9_000_000                  # 每張約 12 MB，三張就超過
    out = render(r, image=lambda e: big)
    assert len(out.encode()) <= report_html.MAX_BYTES
    assert out.count("data:image/png;base64,") == 2 and f"有 {len(r.evidence) - 2} 張截圖沒有放進這個檔案" in out


def test_file_name_keeps_chinese_and_drops_paths_and_control_characters():
    head = report_html.disposition('../..\\書換書/"v"\r\nSet-Cookie: x\u202e', 3)
    assert "\r" not in head and "\n" not in head and head.startswith('attachment; filename="ai-test-report-v3.html"; filename*=UTF-8\'\'')
    name = unquote(head.split("UTF-8''")[1])
    assert name.startswith("AI模擬測試報告_") and "書換書" in name and name.endswith("_v3.html") and not any(c in name for c in '\\/:"\u202e')
    assert unquote(report_html.disposition("", 1).split("''")[1]) == "AI模擬測試報告_v1.html"


def test_download_after_closing_and_not_across_projects(client, pid):  # noqa: F811
    ready(client, pid)
    url = begin(client, pid)
    until(client, url, done)
    got = client.get(f"{url}/report.html")
    assert got.status_code == 200 and got.headers["content-type"].startswith("text/html")
    assert got.headers["content-disposition"].startswith("attachment") and got.headers["cache-control"] == "no-store" and "sandbox" in got.headers["content-security-policy"]
    assert "data:image/png;base64," in got.text and "AI 模擬，不是真人測試" in got.text and url.rsplit("/", 1)[1] not in got.text
    other = db.create_project("i", "另一個", {}, mode="1to100")["id"]
    assert client.get(f"/api/projects/{other}/testing/runs/{url.rsplit('/', 1)[1]}/report.html").status_code == 404
    lifecycle.close_upload(pid)
    assert client.get(f"{url}/report.html").status_code == 200


def test_screenshots_that_were_not_taken_back_are_told():
    r = stubs.report("prj_abc", "run_demo-completed").model_copy(deep=True)
    assert "沒有收進來" not in render(r)
    r.evidence_missing = 3
    assert render(r).count("有 3 張截圖沒有收進來，整理問題時也沒有看到") == 1


def test_the_prototype_host_and_unknown_names_hide_internal_ids():
    r = stubs.report("prj_abc", "run_demo-completed").model_copy(deep=True)
    for x in r.results:
        x.persona_name, x.task_name = x.persona_id, x.task_id
    first = r.results[0]
    first.message = "打不開 http://PRJ_ABC-v12.localhost:4173/preview/ ，別人的 my-v2.localhost 照舊"
    first.blocked_connections = [BlockedConnection(host="prj_abc-v1.localhost", port=5000, reason="port_not_allowed", count=1),
                                 BlockedConnection(host="10.0.0.1", port=80, reason="internal_address", count=2)]
    out = render(r)
    assert "prj_abc" not in out.lower() and "受測網站自己:5000（不允許的連接埠" in out and "內部網路位址" in out
    assert "http://受測網站自己:4173/preview/" in out and "my-v2.localhost" in out
    assert "沒有列出" not in out
    first.blocked_connections_truncated = True
    assert render(r).count("還有其他連線被擋下，沒有列出") == 1
    kept, first.blocked_connections = first.blocked_connections, []
    assert render(r).count("被擋下的連線沒有列出") == 1 and "還有其他連線" not in render(r)
    first.blocked_connections = kept
    assert "未知人設" in out and "未知任務" in out and first.persona_id not in out and first.task_id not in out


def test_demo_run_ids_cannot_be_downloaded(client, pid):  # noqa: F811
    assert client.get(f"/api/projects/{pid}/testing/runs/run_demo-completed/report.html").status_code == 404


def test_the_environment_note_is_shown_as_text():
    r = stubs.report("prj_abc", "run_demo-completed").model_copy(deep=True)
    object.__setattr__(r.issues[0], "environment_note", "圖片被擋下 <b>x</b>")     # 欄位併入契約前，直接掛在物件上
    assert "圖片被擋下 &lt;b&gt;x&lt;/b&gt;" in render(r)


def test_no_circles_means_no_legend_about_circles():
    r = stubs.report("prj_abc", "run_demo-completed").model_copy(deep=True)
    assert "卡點圈的數字是問題編號" in render(r)
    for i in r.issues:
        i.markers = []
    assert "這一輪的問題沒有對應的畫面位置，請看問題清單" in render(r) and "卡點圈" not in render(r)
    r.issues = []
    assert "沒有對應的畫面位置，請看問題清單" not in render(r) and "卡點圈" not in render(r)


def test_no_issues_but_unfinished_tasks_is_not_called_smooth():
    r = stubs.report("prj_abc", "run_demo-completed").model_copy(update={"issues": []})
    r.analysis.message = None
    for x in r.results:
        x.outcome, x.persona_claim = "completed", "completed"
    assert "沒有發現明顯卡點" in render(r)
    for outcome in ("not_completed", "blocked_precondition", "execution_error"):
        r.results[0].outcome = outcome
        out = render(r)
        assert "沒有整理出問題，但有 1 次任務沒有完成。這不代表沒有卡點。" in out and "沒有發現明顯卡點" not in out


def test_the_no_ai_note_appears_only_when_a_page_asked_for_ai():
    r = stubs.report("prj_abc", "run_demo-completed")
    assert "這一輪內測沒有連 AI" not in render(r)
    out = render(r.model_copy(update={"preview_ai_called": True, "issues": []}))
    assert out.count("這一輪內測沒有連 AI") == 1 and out.index("這一輪內測沒有連 AI") < out.index("問題清單")


def test_a_met_task_the_persona_gave_up_on_is_not_written_as_done():
    report = stubs.report("prj_abc", "run_demo-completed").model_copy(deep=True)
    for x in report.results:
        x.outcome, x.persona_claim, x.message = "completed", "completed", "所有成功條件都有畫面證據"
    assert f"完成 {len(report.results)}<" in render(report) and "人設說" not in render(report) and "其中" not in render(report)
    report.issues, report.analysis.message = [], None
    report.results[0].persona_claim, report.results[1].persona_claim = "gave_up", "blocked"
    out = render(report)
    assert "<td>條件符合，但人設說放棄</td>" in out and "<td>條件符合，但人設說卡住了</td>" in out
    assert f"條件符合 {len(report.results)}（其中 1 位說放棄、1 位說卡住了）" in out
    assert "有 2 次任務人設說沒有做完" in out and "沒有發現明顯卡點" not in out


def test_only_a_fault_of_the_tester_is_said_not_to_be_the_sites():
    report = stubs.report("prj_abc", "run_demo-completed").model_copy(deep=True)
    x = report.results[0]
    x.outcome, x.reason_code, x.message = "execution_error", "model_output_invalid", "Claude 的回覆連續無法使用"
    assert "Claude 的回覆連續無法使用<br>這是測試工具的問題，不是網站的問題" in render(report)
    for code in ("site_unreachable", "idle_turn_limit_reached", "browser_crashed", "model_context_exceeded"):
        x.reason_code = code
        assert "不是網站的問題" not in render(report) and "無法確定是網站還是測試工具造成" in render(report), code


def test_the_result_table_becomes_one_block_per_row_on_a_narrow_screen_only():
    out = render(stubs.report("prj_abc", "run_demo-completed"))
    assert '<table class="results"><thead>' in out and "<th>人設</th>" in out          # 表頭還在，給報讀軟體
    assert "@media screen and (max-width:600px){" in out                              # 列印維持表格
