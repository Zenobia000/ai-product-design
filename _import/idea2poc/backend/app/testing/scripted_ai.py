"""照劇本操作示範原型「書換書」的假 AI：不呼叫模型，但真的看畫面、點擊、輸入、捲動。給測試與沒有金鑰的示範用。

只有 LLM_MOCK=1 而且 UXT_FAKE_AI=scripted 時才會用到（ai.get）；LLM_MOCK 沒開時後端不啟動。
0→1 仍走 IDEA2POC_AGENTS=auto 的真步驟，所以原型是真的建置出來的。
- 目標依畫面上的文字找，不寫死編號；找不到就捲動，還是沒有就放棄，不會假裝完成。
- 判定與問題都從這一輪真的紀錄得出：畫面上沒有那段文字，就不會說看到了。
- 每次回答記一筆假費用（UXT_SCRIPTED_COST_USD，預設 0.01 美元）：模型 demo/scripted、tier=fake。
  花費上限照算，才能示範暫停與續跑；不寫進模型帳本，也不列入用量合計（db.usage_summary）。
"""
from __future__ import annotations

import json
import math
import os
import re
from typing import Any, NamedTuple, Optional

from .. import usage
from ..iteration.schemas import Proposal
from . import ai, demo_fix, fake_ai
from .tester import TesterError
from .schemas import Strategy, SuccessCriterion, TestPersona, TestTask

MODEL = "demo/scripted"
BOOK = "微積分（第八版）"
MINE, WAITING, NOTHING = re.compile("我的交換|我的交易"), re.compile("待回覆|等對方確認"), "找不到符合的書"


def _paid() -> dict:
    """記一筆假費用；回傳每個輸出都要有的欄位。"""
    try:
        cost = float(os.environ.get("UXT_SCRIPTED_COST_USD") or 0.01)
    except ValueError:
        cost = math.nan
    if not 0 <= cost < math.inf:
        raise ValueError("UXT_SCRIPTED_COST_USD 要是 0 以上的數字")
    usage.record_usage(MODEL, cost_usd=cost, tier="fake")
    return {"models": [MODEL]}


# ---------------------------------------------------------------- 人設與計畫
_PEOPLE = [        # 名字、身分、年齡、目的、熟悉度、操作經驗、耐心、先找哪裡、換方法、放棄
    ("宜庭", "資工系二年級", 20, "開學前用手上的書換一本微積分", "high", "high", "high", "search_first", 2, 6),
    ("柏翰", "經濟系三年級", 21, "把上學期的課本換成這學期要用的", "medium", "medium", "medium", "navigation_first", 2, 4),
    ("思妤", "數學系一年級", 18, "趁下課時間快速找到微積分課本", "medium", "medium", "low", "content_first", 1, 2),
    ("家豪", "重考後入學的新生", 22, "第一次用，想找便宜的二手課本", "low", "low", "low", "search_first", 1, 2),
    ("美惠", "在職進修的學生", 41, "下班後慢慢找這學期的課本", "low", "low", "high", "search_first", 2, 6),
    ("子軒", "會計系四年級", 22, "幫學妹找一本微積分", "high", "high", "medium", "search_first", 2, 4),
]


def personas(i: ai.PersonasIn) -> ai.PersonasOut:
    out = []
    for n, (name, role, age, goal, fam, exp, pat, entry, switch, give) in enumerate(_PEOPLE):
        src = i.debate_personas[n] if n < len(i.debate_personas) else {}
        out.append(TestPersona(
            id=f"per_demo-{n + 1}", source_persona_id=src.get("id"), name=src.get("name") or name, role=role, age=age, background=goal, goal=goal, product_familiarity=fam, operation_experience=exp,
            exploration_patience=pat, strategy_summary=f"遇到走不通時，試 {switch} 次就換方法",
            strategy=Strategy(scan_scope="viewport_first" if pat == "low" else "full_page_first", entry_preference=entry, label_matching="literal" if exp == "low" else "inferential", switch_after=switch,
                              give_up_after=give, review_before_submit=pat == "high")))
    return ai.PersonasOut(**_paid(), personas=out, assumptions=["示範資料：人設是預先寫好的，沒有呼叫 AI", "假設使用者都是同一所學校的學生"])


def plan(i: ai.PlanIn) -> ai.PlanOut:
    return ai.PlanOut(**_paid(), tasks=[TestTask(
        id="tsk_demo-1", name="申請換一本微積分", goal=f"找到《{BOOK}》，向賣家提出用書交換的申請", available_data=[f"想找的書：{BOOK}", "科系：數學系"],
        success_criteria=[SuccessCriterion(id="crt_demo-1", description="停在自己的交換紀錄頁", check="url_contains", expected="/my"),
                          SuccessCriterion(id="crt_demo-2", description=f"紀錄裡有一筆《{BOOK}》的申請，而且正在等對方回覆", check="semantic")])])


# ---------------------------------------------------------------- 操作
class Step(NamedTuple):
    do: str                         # click、type、scroll、give_up
    reason: str
    labels: tuple[str, ...] = ()    # 正規表示式，依序嘗試；兩個示範原型的按鈕文字不同
    text: str = ""
    when: str = ""                  # empty：畫面說找不到書才做；hint：找不到，但畫面給了「改找…」的建議才做


_HINT = "^改找「"
_FIND = Step("click", "選單有「找書」，先進去看看。", ("^找書$", "^開始找書$"))
_START = Step("click", "首頁最明顯的按鈕是「開始找書」。", ("^開始找書$", "^找書$"))
_CARD = Step("click", f"看到《{BOOK}》，點進去看書況。", (re.escape(BOOK),))
_ASK = Step("click", "書況可以接受，提出交換申請。", ("^申請交換$", "^用我的書換這本$"))


_SUGGESTED = Step("click", "畫面說找不到，但建議可以改找別的，點看看。", (_HINT,), when="hint")


def _type(text: str, reason: str, when: str = "") -> Step:
    return Step("type", reason, text=text, when=when)


SCRIPTS: dict[str, tuple[Step, ...]] = {
    "search": (_START, _type("微積分", "有搜尋框，直接輸入書名。"), _CARD, _ASK),
    "menu": (_FIND, _CARD, _ASK),
    "home": (Step("scroll", "先往下看首頁有哪些書。"), _CARD._replace(reason=f"首頁列出的書裡有《{BOOK}》，直接點。"), _ASK),
    "retry": (_FIND, _type("微積分 數學系", "把書名和科系一起輸入，應該比較準。"), _SUGGESTED, _type("微積分", "畫面說找不到符合的書，改成只輸入書名。", "empty"), _CARD, _ASK),
    "give_up": (_FIND, _type("微積分 數學系 二手", "把想到的條件都輸入。"), _SUGGESTED, _type("微積分課本", "畫面說找不到符合的書，換個說法再試一次。", "empty"),
                Step("give_up", "換了兩種說法，畫面都說找不到符合的書，應該是沒有人賣。", when="empty"), _CARD, _ASK),
}


def script_for(profile: dict) -> str:
    exp, patience = profile["operationExperience"], profile["explorationPatience"]
    if exp == "low":
        return "give_up" if patience == "low" else "retry"
    return "search" if exp == "high" else "home" if patience == "low" else "menu"


def _fits(step: Step, seen: dict) -> bool:
    """這一步要不要做，由當下的畫面決定：網站改好以後，後面的補救就用不到了。"""
    empty = NOTHING in seen["visibleText"]
    hint = any(re.search(_HINT, (e["visibleLabel"] or "").strip()) for e in seen["elements"])
    return {"": True, "empty": empty, "hint": empty and hint}[step.when]


def _find(step: Step, elements: list[dict]) -> Optional[dict]:
    usable = [e for e in elements if e["enabled"]]
    if step.do == "type":
        return next((e for e in usable if e["role"] == "textbox"), None)
    for want in step.labels:
        hit = next((e for e in usable if e["role"] not in ("textbox", "password") and re.search(want, (e["visibleLabel"] or "").strip())), None)
        if hit:
            return hit
    return None


_ID = re.compile(r"scripted-(\d+)-(\d+)-([01])$")          # 第幾步、這一步找了幾次、是不是已經動手
DOWN, UP = 6, 7                                             # 最多往下捲 6 次，再回最上面看一次


def _next(i: ai.DecideIn) -> tuple[str, dict, tuple[int, int, int]]:
    """（工具, 參數, 進度）。進度藏在自己的工具呼叫編號裡，所以不必另外記狀態，重送與續跑都會得到同樣的答案。"""
    if i.turn == 1:
        return "wait_and_observe", {"reason": "先看看畫面上有什麼。"}, (0, 0, 0)
    last = next(b["id"] for m in reversed(i.history) if m["role"] == "assistant" for b in m["content"] if b["type"] == "tool_use")
    at, tries, acted = map(int, _ID.search(last).groups())
    result = i.tool_result or {}
    if result.get("errorCode") == "give_up_not_accepted":
        return _stop("看過其他地方了，還是沒有找到。", at)
    seen = result.get("observation")
    if not seen:                                            # 沒有畫面可看（例如程式裡的假執行器）
        return _stop("看不到畫面，沒有辦法繼續。", at) if i.turn > 3 else ("wait_and_observe", {"reason": "畫面還沒出現，再等一下。"}, (at, tries, 0))
    if seen["dialog"]:
        return "respond_dialog", {"response": "accept", "text": None, "reason": "先回應跳出來的對話框。"}, (at, tries, acted)
    if acted:
        at, tries = (at + 1, 0) if result["ok"] else (at, tries + 1)
    language = next((e for e in seen["elements"] if e["enabled"] and (e["visibleLabel"] or "").strip() == "國語"), None)
    if language and "請選擇語言" in seen["visibleText"] and tries <= UP:                     # 給長輩用的原型，第一頁是選語言
        return "click", {"elementId": language["elementId"], "x": None, "y": None, "clickCount": 1, "reason": "畫面要先選語言，選國語。"}, (at, tries + 1, 0)
    steps = SCRIPTS[script_for(i.input["persona_profile"])]
    while at < len(steps) and not _fits(steps[at], seen):
        at, tries = at + 1, 0
    if at >= len(steps):
        done = MINE.search(seen["visibleText"]) and WAITING.search(seen["visibleText"]) and BOOK in seen["visibleText"]
        return ("finish_task", {"claim": "completed", "explanation": f"紀錄裡看得到《{BOOK}》，正在等對方回覆。"}, (at, 0, 0)) if done else _stop("送出之後，沒有看到申請的紀錄。", at)
    step = steps[at]
    if step.do == "scroll":
        if seen["canScroll"]["down"]:
            return "scroll", {"elementId": None, "direction": "down", "amountPx": 250, "reason": step.reason}, (at, tries, 1)
        at, tries = at + 1, 0                                # 畫面夠大，不必捲
        step = steps[at]
    if step.do == "give_up":
        return _stop(step.reason, at)
    hit = _find(step, seen["elements"]) if tries <= UP else None
    if hit and step.do == "type":
        return "type_text", {"elementId": hit["elementId"], "text": step.text, "credentialField": None, "clearFirst": True, "reason": step.reason}, (at, tries, 1)
    if hit:
        return "click", {"elementId": hit["elementId"], "x": None, "y": None, "clickCount": 1, "reason": step.reason}, (at, tries, 1)
    if tries < DOWN and seen["canScroll"]["down"]:
        return "scroll", {"elementId": None, "direction": "down", "amountPx": 500, "reason": "目前的畫面沒有看到，往下找。"}, (at, tries + 1, 0)
    if tries < UP and seen["canScroll"]["up"]:
        return "scroll", {"elementId": None, "direction": "up", "amountPx": 3200, "reason": "下面沒有，回到最上面看看。"}, (at, UP, 0)
    return _stop("找過整個頁面，沒有看到可以繼續的地方。", at)


def _stop(why: str, at: int) -> tuple[str, dict, tuple[int, int, int]]:
    return "finish_task", {"claim": "gave_up", "explanation": why}, (at, 0, 0)


def decide(i: ai.DecideIn) -> ai.DecideOut:
    name, given, state = _next(i)
    call = {"name": name, "input": given}
    text = json.dumps(i.input if i.turn == 1 else {k: (i.tool_result or {}).get(k) for k in ("ok", "actionStatus", "errorCode", "message")}, ensure_ascii=False)
    sent = {"role": "user", "content": [{"type": "text", "text": text}] + ([{"type": "image_ref", "id": i.screenshot.id}] if i.screenshot else [])}
    said = {"role": "assistant", "content": [{"type": "tool_use", "id": "scripted-{}-{}-{}".format(*state), **call}]}
    return ai.DecideOut(**_paid(), tool_call=call, append=[sent, said], model=MODEL, model_turns=1)


# ---------------------------------------------------------------- 判定
def judge(i: ai.JudgeIn) -> ai.JudgeOut:
    """找最後一張看得到這筆申請的畫面，並引用原文；不是這份劇本的條件一律無法確認。"""
    proof = next((e for e in reversed(i.input["evidence"]) if BOOK in e["visibleText"] and MINE.search(e["visibleText"]) and WAITING.search(e["visibleText"])), None)
    last = i.input["evidence"][-1] if i.input["evidence"] else None

    def one(c: dict) -> dict:
        if BOOK not in c["description"] or not last:
            verdict, why, quote, shown = "uncertain", "示範劇本沒有準備這個條件的判定。", None, None
        elif proof:
            quote = next(line.strip() for line in proof["visibleText"].splitlines() if WAITING.search(line))[:200]
            verdict, why, shown = "met", f"紀錄頁列出《{BOOK}》的申請，狀態是等對方回覆。", proof
        else:
            verdict, why, quote, shown = "not_met", f"到最後都沒有出現《{BOOK}》的申請紀錄。", None, last
        return {"criterionId": c["criterionId"], "verdict": verdict, "rationale": why, "quote": quote, "evidenceIds": [shown["evidenceId"]] if shown else []}
    return ai.JudgeOut(**_paid(), judgment={"blockedReason": None, "blockedRationale": None, "blockedEvidenceIds": [], "criteria": [one(c) for c in i.input["success_criteria"]] or fake_ai.NOTHING_TO_JUDGE})


# ---------------------------------------------------------------- 整理問題
def analyze(i: ai.AnalyzeIn) -> ai.AnalyzeOut:
    """只整理這一輪真的發生的事：搜尋後畫面說找不到、沒有走完、要捲動才看得到書。"""
    counted = {a["attemptId"]: a for a in i.attempts if a["scheduleStatus"] == "finished" and a["outcome"] in ("completed", "not_completed")}
    acts = [x for x in i.actions if x["phase"] == "task" and x["attemptId"] in counted]
    text = {e["evidenceId"]: e["visibleText"] for e in i.evidence}
    failed = {a for a, x in counted.items() if x["outcome"] == "not_completed"}

    def issue(rows: list[dict], shots: list[str], **said: Any) -> dict:
        who = list(dict.fromkeys(x["attemptId"] for x in rows))
        return {"severity": "major" if failed & set(who) else "minor", "affectedAttemptIds": who, "relatedActionIds": [x["actionId"] for x in rows][:20], "evidenceIds": list(dict.fromkeys(shots))[:20], **said}
    issues, observations = [], []
    empty = [x for x in acts if x["kind"] == "type_text" and NOTHING in text.get(x["afterEvidenceId"], "")]
    offered = [x for x in empty if "改找「" in text[x["afterEvidenceId"]]]          # 沒有結果，但網站給了下一步
    empty = [x for x in empty if x not in offered]
    if empty:
        tried = "、".join(dict.fromkeys(f"「{x['params']['text']}」" for x in empty if x["params"].get("text")))
        people, lost = {x["attemptId"] for x in empty}, {x["attemptId"] for x in empty} & failed
        issues.append(issue(
            empty, [x["afterEvidenceId"] for x in empty], title="搜尋時多打幾個字就找不到書", observedFact=f"輸入{tried}後，畫面顯示「{NOTHING}」；《{BOOK}》其實有上架。",
            impact=f"{len(people)} 次嘗試遇到，其中 {len(lost)} 次因此沒有完成申請。", possibleCause="搜尋可能要整串文字完全符合，沒有把書名和科系拆開比對。",
            reproductionSteps=[{"text": f"在找書頁的搜尋框輸入「{empty[0]['params'].get('text') or ''}」", "actionId": empty[0]["actionId"]}],
            recommendation="把輸入的文字拆開比對書名、科系與作者；沒有結果時，列出最接近的書，並提示可以少打幾個字。"))
    other = [a for a in failed if a not in {x["attemptId"] for x in empty}]
    ends = [[x for x in acts if x["attemptId"] == a][-1] for a in other if any(x["attemptId"] == a for x in acts)]
    if ends:
        issues.append(issue(ends, [x["afterEvidenceId"] or x["beforeEvidenceId"] for x in ends], title="沒有走完申請流程", observedFact=f"{len(ends)} 次嘗試停在途中，沒有出現申請紀錄。",
                            impact="沒有提出交換申請。", possibleCause=None, reproductionSteps=[{"text": "照紀錄重做到最後一步", "actionId": ends[0]["actionId"]}], recommendation="檢查停下的那個畫面有沒有清楚的下一步。"))
    if offered:
        observations.append({"title": "搜尋沒有結果時，要再點一次建議", "description": f"有 {len({x['attemptId'] for x in offered})} 次嘗試先看到沒有結果，再由畫面上的建議繼續。",
                             "whyUnverified": "多點一次會不會造成困擾，這次測試看不出來。", "howToVerify": "請真人操作，看他們會不會注意到建議。",
                             "evidenceIds": list(dict.fromkeys(x["afterEvidenceId"] for x in offered))[:5], "relatedAttemptIds": list(dict.fromkeys(x["attemptId"] for x in offered))})
    down = [x for x in acts if x["kind"] == "scroll" and x["params"].get("direction") == "down"]
    if down:
        observations.append({"title": "有些內容要往下捲才看得到", "description": f"有 {len({x['attemptId'] for x in down})} 次嘗試往下捲動找內容。", "whyUnverified": "捲動一兩次很常見，不一定造成困擾。",
                             "howToVerify": "請真人操作同一個任務，看他們會不會停下來找。", "evidenceIds": list(dict.fromkeys(x["beforeEvidenceId"] for x in down))[:5],
                             "relatedAttemptIds": list(dict.fromkeys(x["attemptId"] for x in down))})
    return ai.AnalyzeOut(**_paid(), analysis={"issues": issues, "observations": observations})


# ---------------------------------------------------------------- 改版
def proposals(i: ai.ProposalsIn) -> ai.ProposalsOut:
    """只會改「搜尋找不到書」。報告裡沒有這個問題就直接說，不拿不相干的方案充數。"""
    ids = [x["id"] for x in i.issues if "搜尋" in x["title"]]
    if not ids:
        raise TesterError("not_prepared", "這是示範用的假 AI，只準備了「搜尋找不到書」的方案；這一輪的報告裡沒有這個問題")
    return ai.ProposalsOut(**_paid(), proposals=[
        Proposal(id=f"prp_demo-{label}", label=label, title=f.title, summary=f.summary, changes=[{"text": t, "issue_ids": ids} for t in f.changes], expected_effect=f.expected_effect,
                 unverified=list(f.unverified), tradeoff=f.tradeoff) for label, f in (("A", demo_fix.CLOSEST), ("B", demo_fix.SUGGEST))])


def edits(i: ai.EditsIn) -> ai.EditsOut:
    from ..iteration.site_edit import EditFailed
    try:
        return ai.EditsOut(**_paid(), edits=demo_fix.site_edits(i.plan_items, i.source_files))
    except demo_fix.NotPrepared as e:
        raise EditFailed(str(e)) from None


# 還沒有自己的劇本：沿用固定的假資料
def _plain(name: str) -> Any:
    return lambda i: getattr(fake_ai, name)(i).model_copy(update=_paid())


closing_prd = _plain("closing_prd")
