"""照劇本操作的假 AI：依畫面文字找目標、費用標明是假的、能觸發暫停與續跑。畫面由一個小模擬網站產生，不開瀏覽器。"""
import pytest

from backend.agents.testing import contracts
from backend.agents.testing.operate import usable
from backend.app import db
from backend.app.testing import ai, demo_fix, scripted_ai as s
from backend.tests.test_c1_documents import ready
from backend.tests.test_c3_runs import begin, done, quick, until  # noqa: F401
from backend.tests.test_mvp_contract import client, code, pid  # noqa: F401

PRODUCT = ai.Product(title="書換書", summary="校內交換課本", source="prototype")
SITES = {"fixture": ("申請交換", "我的交換", "待回覆"), "bundle": ("用我的書換這本", "我的交易", "等對方確認")}
BOOKS = ["資料結構", s.BOOK, "經濟學原理"]


@pytest.fixture(autouse=True)
def scripted(client, monkeypatch):  # noqa: F811
    monkeypatch.setenv("IDEA2POC_AGENTS", "fake")
    monkeypatch.setenv("UXT_FAKE_AI", "scripted")
    monkeypatch.setenv("LLM_MOCK", "1")


class Site:
    """首頁、找書、詳情、紀錄四頁；書在第一個畫面以下，編號每次都不同。"""

    def __init__(self, kind="fixture", broken=False, fixed=None):
        self.ask, self.mine, self.status = SITES[kind]
        self.page, self.query, self.down, self.sent, self.n, self.broken, self.fixed = "home", "", False, False, 0, broken, fixed

    def see(self):
        self.n += 1
        nav = ["首頁", "找書", "刊登書籍", self.mine]
        rows = [("link", x) for x in nav]
        text = ["書換書", *nav]
        if self.page == "home":
            rows.append(("link", "開始找書"))
        if self.page == "browse":
            rows.append(("textbox", "搜尋書名、作者、科系"))
        if self.page in ("home", "browse"):
            found = [b for b in BOOKS if self.query in b]
            if not found and self.fixed == "closest":
                found = [s.BOOK]
            shown = found if self.down or self.page == "browse" else []
            rows += [("link", f"{b}\nStewart\n書況：九成新") for b in shown]
            text += shown or ([] if found else [s.NOTHING])
            if not found and self.fixed == "suggest":
                rows.append(("button", "改找「微積分」"))
                text.append("改找「微積分」")
        if self.page == "book":
            text += [s.BOOK, "九成新"]
            rows += [] if self.broken else [("button", self.ask)]
        if self.page == "mine" and self.sent:
            text += [f"{self.ask}：{s.BOOK}", f"狀態：{self.status}"]
        self.rows = {f"e{self.n * 100 + k}": r for k, r in enumerate(rows)}
        more = self.page == "home" and not self.down
        return {"observationIndex": self.n, "viewport": {"width": 1280, "height": 800, "deviceScaleFactor": 1}, "scroll": {"x": 0, "y": 500 if self.down else 0},
                "canScroll": {"up": self.down, "down": more, "left": False, "right": False}, "visibleText": "\n".join(text), "visibleTextTruncated": False, "dialog": None, "openTabs": 1,
                "elements": [{"elementId": e, "role": r, "visibleLabel": label, "box": {"x": 1, "y": 1, "width": 9, "height": 9}, "enabled": True, "states": [], "value": None, "options": None} for e, (r, label) in self.rows.items()]}

    def do(self, name, i):
        if name == "scroll":
            self.down = i["direction"] == "down"
        elif name == "type_text":
            self.query = i["text"]
        elif name == "click":
            label = self.rows[i["elementId"]][1]
            if label in ("找書", "開始找書"):
                self.page, self.down = "browse", False
            elif label.startswith(s.BOOK):
                self.page = "book"
            elif label == "改找「微積分」":
                self.query = "微積分"
            elif label == self.ask:
                self.page, self.sent = "mine", True


def play(person, site):
    """照執行器的順序問到它說結束；回傳操作與每一步的畫面文字。"""
    first = {"persona_profile": {"name": person.name, "goal": person.goal, "productFamiliarity": person.product_familiarity, "operationExperience": person.operation_experience,
                                 "explorationPatience": person.exploration_patience}, "strategy_rules": [], "task_goal": "g", "available_data": [], "allowed_scope": "s", "stop_boundaries": []}
    history, result, did, turn = [], None, [], 0
    while True:
        turn += 1
        assert turn < 30, did
        given = ai.DecideIn(turn=turn, history=history, input=first, tool_result=result)
        out = ai.call("decide", "p1", given)
        call = out.tool_call
        assert usable(call["name"], call["input"], {"width": 1280, "height": 800}), call
        assert ai.call("decide", "p1", given).tool_call == call                        # 重送得到同樣的答案
        history = history + out.append
        if call["name"] == "finish_task":
            return call["input"], did
        site.do(call["name"], call["input"])
        seen = site.see()
        if call["name"] != "wait_and_observe":
            did.append((call["name"], call["input"], seen["visibleText"]))
        result = {"ok": True, "actionStatus": "succeeded", "errorCode": None, "message": "", "visibleChange": True, "observation": seen}
        assert not contracts.errors("observation.schema.json#/$defs/toolResult", result)


def people():
    return ai.call("personas", "p1", ai.PersonasIn(product=PRODUCT, observation={})).personas


@pytest.mark.parametrize("kind", SITES)
def test_every_persona_really_operates_the_site(kind):
    ends = {}
    for p in people():
        site = Site(kind)
        end, did = play(p, site)
        ends[p.name] = (end["claim"], site.sent, {n for n, *_ in did})
    assert [e[0] for e in ends.values()].count("completed") == 5 and all(sent == (claim == "completed") for claim, sent, _ in ends.values())
    assert set.union(*(e[2] for e in ends.values())) == {"click", "type_text", "scroll"}


def test_it_never_claims_what_is_not_on_the_screen():
    for p in people():
        end, _ = play(p, Site(broken=True))
        assert end["claim"] == "gave_up"


class LanguageFirst(Site):
    """給長輩用的原型：選了語言才看得到首頁。stuck：按了也沒有用。"""

    def __init__(self, stuck=False):
        super().__init__()
        self.chosen, self.stuck = False, stuck

    def see(self):
        seen = super().see()
        if not self.chosen:
            self.rows = {"e900": ("button", "國語"), "e901": ("button", "台語")}
            seen = {**seen, "visibleText": "書換書\n請選擇語言／請揀語言\n國語\n台語", "canScroll": dict.fromkeys(("up", "down", "left", "right"), False),
                    "elements": [{**seen["elements"][0], "elementId": e, "role": r, "visibleLabel": label} for e, (r, label) in self.rows.items()]}
        return seen

    def do(self, name, i):
        if not self.chosen:
            self.chosen = name == "click" and not self.stuck and self.rows[i["elementId"]][1] == "國語"
        else:
            super().do(name, i)


def test_it_chooses_a_language_first_and_stops_when_that_does_nothing():
    ends = [play(p, LanguageFirst())[0]["claim"] for p in people()]
    assert ends.count("completed") == 5
    assert all(play(p, LanguageFirst(stuck=True))[0]["claim"] == "gave_up" for p in people())


def judge(*texts, description=f"有一筆《{s.BOOK}》的申請"):
    return ai.call("judge", "p1", ai.JudgeIn(round=1, screenshots=[], input={"success_criteria": [{"criterionId": "crt_1", "description": description}],
                                                                             "evidence": [{"evidenceId": f"evd_{n}", "visibleText": t} for n, t in enumerate(texts, 1)]})).judgment


def test_judgment_quotes_the_record_or_says_no():
    good = judge("首頁", f"我的交換\n申請交換：{s.BOOK}\n狀態：待回覆")
    assert not contracts.errors("model-outputs.schema.json#/$defs/successJudgment", good)
    assert [good["criteria"][0][k] for k in ("verdict", "quote", "evidenceIds")] == ["met", "狀態：待回覆", ["evd_2"]]
    assert judge(f"我的交換 {s.BOOK}")["criteria"][0]["verdict"] == "not_met"
    assert judge("x", description="別的條件")["criteria"][0]["verdict"] == "uncertain"


@pytest.mark.parametrize("mode", ["scripted", "fixed"])
def test_a_plan_without_a_semantic_criterion_still_gets_a_judgment(monkeypatch, mode):
    """只有網址或固定文字的條件時，判定步驟收到空清單；契約至少要一筆，回空的會讓執行器記成 internal_error。"""
    monkeypatch.setenv("UXT_FAKE_AI", "scripted" if mode == "scripted" else "")
    got = ai.call("judge", "p1", ai.JudgeIn(round=1, screenshots=[], input={"success_criteria": [], "evidence": [{"evidenceId": "evd_1", "visibleText": "x"}]})).judgment
    assert not contracts.errors("model-outputs.schema.json#/$defs/successJudgment", got)
    assert [(c["criterionId"], c["verdict"]) for c in got["criteria"]] == [("none", "uncertain")]


def test_the_report_only_says_what_was_recorded():
    attempts, actions, evidence = [], [], []
    for n, p in enumerate(people(), 1):
        end, did = play(p, Site())
        attempts.append({"attemptId": f"att_{n}", "scheduleStatus": "finished", "outcome": "completed" if end["claim"] == "completed" else "not_completed"})
        for k, (name, i, text) in enumerate(did):
            evidence.append({"evidenceId": f"evd_{n}-{k}", "visibleText": text})
            actions.append({"actionId": f"act_{n}-{k}", "attemptId": f"att_{n}", "phase": "task", "kind": name, "params": {**i}, "beforeEvidenceId": f"evd_{n}-{max(k - 1, 0)}", "afterEvidenceId": f"evd_{n}-{k}"})
    given = dict(product=PRODUCT, personas=people(), tasks=ai.call("plan", "p1", ai.PlanIn(product=PRODUCT, observation={}, personas=people())).tasks, device="desktop", load_image=lambda _i: None)
    out = ai.call("analyze", "p1", ai.AnalyzeIn(**given, attempts=attempts, actions=actions, evidence=evidence))
    assert not contracts.errors("model-outputs.schema.json#/$defs/analysis", out.analysis) and out.models == [s.MODEL]
    only, = out.analysis["issues"]
    assert only["severity"] == "major" and only["affectedAttemptIds"] == ["att_4", "att_5"] and "2 次嘗試遇到，其中 1 次" in only["impact"] and out.analysis["observations"]
    empty = ai.call("analyze", "p1", ai.AnalyzeIn(**given, attempts=[], actions=[], evidence=[])).analysis
    assert empty == {"issues": [], "observations": []}


def test_it_cannot_run_next_to_the_real_ai(monkeypatch):
    from fastapi.testclient import TestClient
    from backend.app.main import app
    monkeypatch.setenv("IDEA2POC_AGENTS", "auto")                # 0→1 走真步驟、模型是模擬的
    assert ai.get("decide") == (s.decide, False)
    for off in ("", "0"):
        monkeypatch.setenv("LLM_MOCK", off)
        with pytest.raises(RuntimeError):
            ai.get("decide")
        with pytest.raises(RuntimeError), TestClient(app):
            pass
    monkeypatch.setenv("LLM_MOCK", "1")
    monkeypatch.setenv("IDEA2POC_AGENTS", "fake")
    monkeypatch.delenv("UXT_FAKE_AI")
    assert ai.get("decide")[0].__module__.endswith("fake_ai")


@pytest.mark.parametrize("bad", ["-1", "nan", "inf", "x"])
def test_a_wrong_cost_is_refused(monkeypatch, bad):
    monkeypatch.setenv("UXT_SCRIPTED_COST_USD", bad)
    with pytest.raises(ValueError):
        people()


def test_pretend_cost_pauses_and_resumes_but_is_never_real_money(client, pid, monkeypatch):  # noqa: F811
    monkeypatch.setenv("UXT_SCRIPTED_COST_USD", "0.5")
    ready(client, pid)
    url = begin(client, pid, budget_usd=1)
    r = until(client, url, lambda r: r["status"] == "paused_budget" or done(r))
    assert r["status"] == "paused_budget" and r["cost_usd"] >= 1
    assert client.post(url + "/resume", json={"budget_usd": 90}).status_code == 202
    assert until(client, url, done)["status"] == "completed"
    summary = db.usage_summary(pid)
    mine = [c for c in summary["calls"] if c["run_id"]]
    assert mine and all((c["model"], c["tier"]) == (s.MODEL, "fake") for c in mine) and summary["total"]["cost_usd"] == 0
    rid = url.rsplit("/", 1)[-1]
    assert db.spent(pid, rid) > 1
    monkeypatch.delenv("UXT_FAKE_AI")                       # 換回真 AI：假費用不佔真的額度
    assert db.spent(pid, rid) == 0


# ---------------------------------------------------------------- 改版：方案寫的、實際改的、再測看到的是同一件事
@pytest.mark.parametrize("kind", SITES)
@pytest.mark.parametrize("fixed", ["closest", "suggest"])
def test_everyone_gets_through_once_the_search_is_fixed(kind, fixed):
    for p in people():
        site = Site(kind, fixed=fixed)
        end, _ = play(p, site)
        assert (end["claim"], site.sent) == ("completed", True), p.name


ISSUE = {"id": "iss_7", "title": "搜尋時多打幾個字就找不到書"}


def offered():
    return ai.call("proposals", "p1", ai.ProposalsIn(product=PRODUCT, issues=[{"id": "iss_1", "title": "別的"}, ISSUE], editable=True)).proposals


def test_both_proposals_are_taken_as_a_fix_for_the_developer_only():
    from backend.agents.pm import triage
    from backend.app.iteration.changes import feedback
    ctx = {"mvp": ["依課程／書名搜尋", "刊登教科書", "預約面交"], "pages": [{"name": "找書", "route": "/browse", "components": []}, {"name": "刊登書籍", "route": "/post", "components": []}]}
    a, b = offered()
    assert a.changes != b.changes and {i for p in (a, b) for c in p.changes for i in c.issue_ids} == {"iss_7"}
    for p in (a, b):
        text = feedback(p, None)
        out = triage._finalize(triage._mock(text, ctx), text, ctx)
        assert (out["kind"], out["targets"], len(out["items"])) == ("fix", ["dev"], 1), out


def test_no_proposal_for_a_problem_it_cannot_fix():
    with pytest.raises(Exception, match="只準備了"):
        ai.call("proposals", "p1", ai.ProposalsIn(product=PRODUCT, issues=[{"id": "iss_1", "title": "別的"}], editable=True))


PAGE = """import React from 'react'
import { Page, SearchBar, CardGrid } from '../../lib/ui.jsx'

export default function Page1() {
  return (
    <Page title="找書">
      <SearchBar placeholder="輸入「書名」" buttonLabel={undefined} />
      <CardGrid collection="books" titleField="title" />
    </Page>
  )
}
"""


def test_the_prototype_fix_goes_through_the_checks_of_a_model_reply(tmp_path):
    import json

    from backend.agents.dev import fixer
    pages = tmp_path / "src/generated/pages"
    pages.mkdir(parents=True)
    (pages / "Page0.jsx").write_text(PAGE.replace("<SearchBar", "<Other"), encoding="utf-8")
    page = pages / "Page1.jsx"
    page.write_text(PAGE, encoding="utf-8")
    for p, flag in zip(offered(), ("false", "true")):
        text = "\n".join(c.text for c in p.changes)
        patch = fixer.parse_patch(json.dumps(demo_fix.search_fix(tmp_path, text), ensure_ascii=False))
        fixer.check_honest(patch)
        new = {f["path"]: f["content"] for f in patch["files"]}
        assert set(new) == {"src/generated/pages/Page1.jsx", demo_fix.COMPONENT} and page.read_text(encoding="utf-8") != new["src/generated/pages/Page1.jsx"]
        page.write_text(new["src/generated/pages/Page1.jsx"], encoding="utf-8")
        assert f'<BookSearch collection="books" placeholder="輸入「書名」" suggest={{{flag}}} />' in page.read_text(encoding="utf-8")
        assert demo_fix.search_fix(tmp_path, text) is None                                     # 已經改過
    with pytest.raises(demo_fix.NotPrepared):
        demo_fix.search_fix(tmp_path, "把標題改成紅色")
    page.unlink()
    with pytest.raises(demo_fix.NotPrepared):
        demo_fix.search_fix(tmp_path)


def site_files():
    from pathlib import Path
    folder = Path(__file__).resolve().parents[2] / "scripts/link/book-site"
    return [{"path": f.name, "content": f.read_text(encoding="utf-8")} for f in sorted(folder.iterdir())]


@pytest.mark.parametrize("n", [0, 1])
def test_the_edits_of_the_static_site_apply_and_cover_every_item(n):
    from backend.agents.testing import revise
    files, p = site_files(), offered()[n]
    items = [{"planItemId": f"pit_{k}", "issueIds": c.issue_ids, "purpose": c.text, "files": [f["path"] for f in files], "approach": p.summary, "expectedEffect": p.expected_effect} for k, c in enumerate(p.changes, 1)]
    out = ai.call("edits", "p1", ai.EditsIn(plan_items=items, source_files=files)).edits
    changed, problems = revise.apply_edits(items, {f["path"]: f["content"] for f in files}, out)
    assert problems == [] and set(changed) == {"app.js"}
    with pytest.raises(Exception, match="已經在這一版"):
        ai.call("edits", "p1", ai.EditsIn(plan_items=items, source_files=[{"path": "app.js", "content": changed["app.js"]}]))
    with pytest.raises(Exception, match="只準備了"):
        ai.call("edits", "p1", ai.EditsIn(plan_items=[{**items[0], "purpose": "標題改紅色"}], source_files=files))
