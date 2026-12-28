"""Issue analysis of one finished run. Port of 1→100 src/server/analysis/{request,review}.ts and the friction rules of src/shared/derive.ts.

Everything here is in the contract's camelCase form (runResult in, Issue / Observation out): the record is stored and cited that way.
The model proposes; the program checks every id, computes the severity, and moves what the record does not support to the observations."""
from __future__ import annotations

import json
import logging
import re
from typing import Any, Callable, Iterable, Optional

from . import contracts
from .asking import Checked, ask, fill, image, prompt, neutral_hosts

AGENT, PROMPT = "testing", "issue-analysis"
log = logging.getLogger(__name__)
PER_ATTEMPT, TOTAL, MAX_BYTES = 4, 20, 20_000_000       # screenshots: one request may be 32 MB, base64 included
MAJOR_EXTRA_ACTIONS, MAJOR_NO_PROGRESS_STREAK = 3, 2     # candidate values from 1→100, not calibrated yet

_INPUTS = {"project_brief": "text", "personas_and_strategies": "personasForAnalysis", "task_specification": "tasks",
           "attempt_results": "attemptResults", "action_logs": "analysisActions", "evidence": "evidenceTexts"}


def _pick(d: dict, *keys: str) -> dict:
    return {k: d[k] for k in keys}


def _in_task(xs: Iterable[dict]) -> list[dict]:
    return [x for x in xs if x["phase"] == "task"]


def can_support_issue(attempt: dict) -> bool:
    """Blocked, failed, interrupted and unrun attempts say nothing about the interface."""
    return attempt["scheduleStatus"] == "finished" and attempt["outcome"] in ("completed", "not_completed")


# ------------------------------------------------------------------ request
def _input_text(a: dict) -> Optional[str]:
    v = a["params"].get("optionLabel" if a["kind"] == "select_option" else "text") if a["kind"] in ("select_option", "type_text", "respond_dialog") else None
    return v if isinstance(v, str) else None


def _screen_in(e: dict) -> dict:
    """pageFacts: measured by the tester. Not there (a dialog, an older record): left out, never filled with false or 0."""
    facts = e.get("pageFacts")
    return {**_pick(e, "evidenceId", "visibleText"), **({"page": {**facts, "canScrollDown": e["canScroll"]["down"]}} if facts else {})}


_WHY_BLOCKED = {"not_allowed": "不在這次測試允許連線的範圍", "internal_address": "內部位址", "port_not_allowed": "不允許的連接埠"}


MAX_BLOCKED = 20                 # places per attempt, after rows for the same place are put together
_HOST = re.compile(r"[A-Za-z0-9._:\[\]-]{1,253}")


def blocked_connections(attempts: list[dict]) -> list[dict]:
    """What our own network rules stopped (an attempt recorded before that field existed has none).
    The page chooses the host name, so it is page text: data only, and dropped when it does not look like a host name."""
    per: dict[str, dict[tuple, int]] = {}   # the tester has one row per resource type; which type it was is not the model's to weigh
    for a in attempts:
        for b in a.get("blockedConnections") or []:
            key = (b["host"] if _HOST.fullmatch(b["host"]) else "（名稱不是正常的主機名稱）", _WHY_BLOCKED.get(b["reason"], b["reason"]))
            of = per.setdefault(a["attemptId"], {})
            of[key] = of.get(key, 0) + b["count"]
    cut = {a["attemptId"] for a in attempts if a.get("blockedConnectionsTruncated") or len(per.get(a["attemptId"], ())) > MAX_BLOCKED}
    return [{"attemptId": i, "host": h, "reason": r, "count": n} for i, of in per.items() for (h, r), n in list(of.items())[:MAX_BLOCKED]] + [
        {"attemptId": a["attemptId"], "incomplete": True} for a in attempts if a["attemptId"] in cut]


def inputs(*, project_brief: str, personas: list[dict], tasks: list[dict], result: dict, preview_ai: Optional[dict] = None) -> dict:
    out = {
        "project_brief": project_brief,
        "personas_and_strategies": [_pick(p, "personaId", "name", "goal", "productFamiliarity", "operationExperience", "explorationPatience", "strategy") for p in personas],
        "task_specification": tasks,
        "attempt_results": [_pick(a, "attemptId", "personaId", "taskId", "scheduleStatus", "scheduleReason", "stopReason", "outcome", "outcomeReason", "reviewReasons",
                                  "startedAt", "endedAt") for a in result["attempts"]],
        "action_logs": [{"actionId": a["actionId"], "kind": a["kind"], "targetLabel": (a["target"] or {}).get("label"), "inputText": _input_text(a), "status": a["status"],
                         "errorCode": (a["error"] or {}).get("code"), "progressResult": a["progressResult"], "afterEvidenceId": a["afterEvidenceId"],
                         "attemptId": a["attemptId"], "modelReason": a["modelReason"]} for a in _in_task(result["actions"])],
        "evidence": [_screen_in(e) for e in _in_task(result["evidence"])],
    }
    for name, schema in _INPUTS.items():
        if name == "task_specification" and not any("allowedScope" in t for t in tasks):
            continue                            # strategy.task_in(): checked by TestTask, has no addresses
        wrong = contracts.errors(f"model-inputs.schema.json#/$defs/{schema}", out[name], 1)
        if wrong:
            raise ValueError(f"分析輸入 {name} 不符合契約：{wrong[0]}")
    for row, a in zip(out["attempt_results"], result["attempts"]):      # after the check: 1→100's contract does not have it. What it said, not why: its reasons are in modelReason
        row["personaClaim"] = (a.get("personaReport") or {}).get("claim")
    out["blocked_connections"] = blocked_connections(result["attempts"])
    out["preview_ai"] = preview_ai or {"off": False, "calls": {}}
    return out


def returned_action_ids(actions: list[dict], evidence: dict[str, dict]) -> set[str]:
    """Progress, but back to a state this attempt had already seen (scrolling aside): a wrong turn. actions: one attempt, in order."""
    seen: set[str] = set()
    out: set[str] = set()
    for a in actions:
        before = evidence.get(a["beforeEvidenceId"], {}).get("progressSha256")
        after = evidence.get(a["afterEvidenceId"], {}).get("progressSha256") if a["settled"] else None
        if before:
            seen.add(before)
        if after:
            if a["kind"] != "scroll" and a["progressResult"] == "progress" and after in seen:
                out.add(a["actionId"])
            seen.add(after)
    return out


NOT_TYPED = "沒有輸入："          # how the tester's message starts when it did not send a date or time it could not read


def tool_effects(actions: list[dict]) -> tuple[set[str], set[str]]:
    """No progress because of the tester, not the site → (certain, only clicked). Same rule as 1→100 src/shared/derive.ts toolEffects.
    certain: clicks on a text or date field that was then typed in (they only take the focus), however many, with the keys, scrolling and hovering in between;
             and a date written in a way the tester did not send.
    only clicked: clicks on such a field that was never typed in. It may be our limit or the site's: an observation, never an issue.
    actions: one attempt, in order."""
    certain: set[str] = set()
    only_clicked: set[str] = set()
    field: Optional[tuple] = None           # (label, url) of the field that has the focus
    clicks: list[str] = []
    between: list[str] = []

    def leave(typed: bool) -> None:
        nonlocal field, clicks, between
        if typed:
            certain.update(clicks, between)
        else:
            only_clicked.update(clicks)
        field, clicks, between = None, [], []
    for a in actions:
        target, stuck = a["target"] or {}, a["progressResult"] == "no_progress"
        here = (target["label"], a["url"]) if target.get("role") == "textbox" else None
        if a["kind"] == "type_text" and stuck and not a["dispatched"] and a["error"] and a["error"]["message"].startswith(NOT_TYPED):
            certain.add(a["actionId"])
        if a["kind"] == "click" and a["status"] == "succeeded" and here:
            if here != field:
                leave(False)
                field = here
            if stuck:
                clicks.append(a["actionId"])
        elif field and a["kind"] == "type_text" and here == field:
            leave(True)
        elif field and a["kind"] in ("press_key", "scroll", "hover") and a["url"] == field[1]:
            if stuck:
                between.append(a["actionId"])
        else:
            leave(False)
    leave(False)
    return certain, only_clicked


def streak_without(actions: list[dict], ours: set[str]) -> dict[str, int]:
    """noProgressStreak of each action, not counting the tester's own in the same streak."""
    return {a["actionId"]: max(0, a["noProgressStreak"] - sum(b["actionId"] in ours for b in actions[max(0, n + 1 - a["noProgressStreak"]):n + 1]))
            for n, a in enumerate(actions)}


def _own(actions: list[dict], attempt_id: str) -> list[dict]:
    return sorted((a for a in _in_task(actions) if a["attemptId"] == attempt_id), key=lambda a: a["sequence"])


def relevant_screens(result: dict) -> list[dict]:
    """Screens worth showing: around actions without progress or going back, and the last one of an unfinished task.
    Unfinished tasks first; the same picture only once."""
    by_id = {e["evidenceId"]: e for e in _in_task(result["evidence"])}
    seen: set[str] = set()
    out: list[dict] = []
    for attempt in sorted(filter(can_support_issue, result["attempts"]), key=lambda a: (a["outcome"] == "completed", a["order"])):
        own = _own(result["actions"], attempt["attemptId"])
        back = returned_action_ids(own, by_id)
        ids = [i for a in own if a["progressResult"] == "no_progress" or a["actionId"] in back for i in (a["beforeEvidenceId"], a["afterEvidenceId"])]
        if attempt["outcome"] == "not_completed" and own:
            ids.append(own[-1]["afterEvidenceId"])
        mine = []
        for i in ids:
            screen = by_id.get(i)
            if screen and screen["sha256"] not in seen:
                seen.add(screen["sha256"])
                mine.append(screen)
        out += mine[-PER_ATTEMPT:]
    return out[:TOTAL]


# ------------------------------------------------------------------ review
# Conclusions a simulated test cannot give (1→100 docs/ai/issue-classification.md §5). Text in 「」 is quoted from the screen and not checked.
_FORBIDDEN = [re.compile(p) for p in (
    r"\d\s*[%％]\s*的?\s*(真實|實際)?(使用者|用戶|真人|訪客|人)", r"(成|分之[一二三四五六七八九十]+)的?(使用者|用戶|真人|訪客)",
    r"注意力|視線", r"(使用者|用戶|真人|人們)(都|也)?(沒有|沒|不會|未)注意到", r"真人(平均|大約|約|通常|會|也會|需要|感到|覺得)",
    r"(提高|提升|降低|影響|預測|增加|減少)[^，。；]{0,6}(轉換率|滿意度)")]
_OVERCLAIM = "文字推論了真人的比例、注意力、感受、時間或轉換率，請只寫本輪模擬測試的紀錄"
_WRONG_REF = "AI 引用的任務、操作或畫面有一部分與紀錄不符，已移除不符的引用，無法確認這段描述。"


def overclaims(*texts: Optional[str]) -> bool:
    return any(p.search(re.sub(r"「[^」]*」", "「」", t)) for t in texts if t for p in _FORBIDDEN)


# "Still loading" as a cause; "not loading" is taken out first. Same rule as 1→100 src/server/analysis/review.ts.
_LOADING = re.compile(r"(停在|停留在|卡在|仍在|還在|一直|正在|持續)[^，。；]{0,6}載入|載入(中|畫面|狀態|圖示|動畫)|(沒有|未|無法|尚未|沒)(成功|完成|完整|正常)?載入|loading", re.I)
_NOT_LOADING = re.compile(r"(不是|並非|不屬於|並未|沒有)(因為|停在|卡在|還在|仍在)[^，。；]*|(不是|並非|不屬於)[^，。；]*")
_LOADED = "引用的畫面量到的 page.loaded 都是 true，畫面上也沒有載入的字，不能寫成載入中；"


def claims_loading(*texts: Optional[str]) -> bool:
    return any(_LOADING.search(_NOT_LOADING.sub("", t)) for t in texts if t)


def _loading_disproved(screens: list[dict]) -> bool:
    """At least one cited screen was measured as loaded, none as not loaded, and none says it is loading."""
    loaded = [(e.get("pageFacts") or {}).get("loaded") for e in screens]
    return True in loaded and False not in loaded and not any(re.search(r"載入|讀取|loading", e["visibleText"], re.I) for e in screens)


# The title is about our records or the task settings, not about the site. Only the title: descriptions often mention them in passing. Same rule as review.ts.
_ABOUT_THE_TEST = re.compile(r"(可見|畫面)文字(中|不含|不包含|未包含|沒有包含|未列出|沒有列出)|(無法|不能)從(可見|畫面)文字|文字證據|(沒有|未)留下證據|操作(模型)?自述|成功(判定|條件)|(targetLabel|modelReason|progressResult|visibleText|loaded|no_progress|not_found)|策略", re.I)


def about_the_test(title: str) -> bool:
    return bool(_ABOUT_THE_TEST.search(re.sub(r"「[^」]*」", "「」", title)))


_SMOOTH = re.compile(r"(?<!沒有)(?<!沒)(?<!未)(?<!未能)(?<!無法)(?<!不能)(?<!不)(順利|成功|全部|都)(地)?(完成|做完|走完)")
_SMOOTH_WRONG = "引用的任務裡有 personaClaim 是 gave_up 或 blocked 的，不能寫成順利完成；請寫成畫面符合條件、但 Persona 自己回報沒有做完"
_GAVE_UP = "相關任務的畫面符合成功條件，但 Persona 自己回報沒有做完，需要人工確認。"


def gave_up_on_met(attempt: dict) -> bool:
    return attempt["outcome"] == "completed" and (attempt.get("personaReport") or {}).get("claim") in ("gave_up", "blocked")


def _plain(text: str) -> str:
    return re.sub(r"\s+", "", text)


def below_first_screen(result: dict, said: list[tuple[str, list[str]]]) -> list[dict]:
    """Controls a task used that were not on the first screen: listed from the measurements, whether or not the model thought of it.
    said: (text, evidence ids) of what is already listed; the same screen is not reported twice."""
    screens = {e["evidenceId"]: e for e in result["evidence"]}
    found: dict[str, list[tuple[dict, dict, dict]]] = {}
    for attempt in filter(can_support_issue, result["attempts"]):
        first = None
        for a in _own(result["actions"], attempt["attemptId"]):
            before = screens.get(a["beforeEvidenceId"])
            facts = (before or {}).get("pageFacts") or {}
            if a["kind"] == "scroll":
                # Only from the top of a page that has loaded and was measured to have controls further down.
                if first is None and facts.get("loaded") is True and facts.get("controlsBelow") and not before["canScroll"]["up"]:
                    first = before
                continue
            label = (a["target"] or {}).get("label")
            if (first and before and label and a["status"] == "succeeded" and first["url"] == before["url"]
                    and _plain(label) not in _plain(first["visibleText"]) and _plain(label) in _plain(before["visibleText"])):
                found.setdefault(label, []).append((attempt, first, before))
            first = None
    out = []
    for label, seen in found.items():
        tops = {first["evidenceId"] for _, first, _ in seen}
        if any(tops & set(ids) and (_plain(label) in _plain(text) or re.search(r"第一屏|首屏|首個畫面|視窗下方|捲動", text)) for text, ids in said):
            continue
        facts, name = seen[0][1]["pageFacts"], label[:60]
        out.append({
            "title": f"「{name}」不在第一屏，要往下捲才看得到",
            "description": f"程式量測：捲動前的視窗內沒有「{name}」，下方還有約 {facts['moreBelowPx']}px 的內容與 {facts['controlsBelow']} 個可操作項目。"
                           f"本輪 {len({a['personaId'] for a, _, _ in seen})} 位模擬 Persona 往下捲動後才操作到它。",
            "whyUnverified": "這裡只量到位置，無法判斷真人會不會因此找不到。", "howToVerify": "在真人測試中觀察參與者能不能自己找到，並用常見的螢幕高度各看一次。",
            "relatedAttemptIds": _unique(a["attemptId"] for a, _, _ in seen), "evidenceIds": _unique(e["evidenceId"] for _, *pair in seen for e in pair)})
    return out[:3]


def _unique(ids: Iterable[str]) -> list[str]:
    return list(dict.fromkeys(ids))


def _q(x: str) -> str:
    return json.dumps(x, ensure_ascii=False)


def review(draft: dict, result: dict) -> dict:
    """→ {issues, observations, problems (for the model), dropped, notes (observations about the test itself: for debugging, not for the user),
    message (for the user: what is not listed as an issue, and why)}. draft must already match the output schema."""
    attempts = {a["attemptId"]: a for a in result["attempts"]}
    actions = {a["actionId"]: a for a in _in_task(result["actions"])}
    screens = {e["evidenceId"]: e for e in _in_task(result["evidence"])}
    all_evidence = {e["evidenceId"]: e for e in result["evidence"]}
    issues: list[dict] = []
    observations: list[dict] = []
    problems: list[str] = []
    notes: list[str] = []
    # unlinked: dropped because of its references; moved: an issue listed as an observation for that reason
    dropped = unlinked = moved = 0

    def observe(value: dict) -> bool:
        o = {"observationId": f"obs_{len(observations) + 1:02d}", **value}
        if contracts.errors("analysis.schema.json#/$defs/observation", o, 1):
            return False
        observations.append(o)
        return True

    def severity_of(claimed: str, affected: list[dict], related: list[dict]) -> Optional[str]:
        """blocker needs the model's claim and an unfinished attempt that needs no human check; the rest is counted on finished ones."""
        if claimed == "blocker" and any(a["outcome"] == "not_completed" and not a["reviewReasons"] for a in affected):
            return "blocker"
        levels = set()
        for a in affected:
            if a["outcome"] == "completed":
                own = _own(result["actions"], a["attemptId"])
                back, ours = returned_action_ids(own, all_evidence), set().union(*tool_effects(own))
                streaks = streak_without(own, ours)
                mine = [x for x in related if x["attemptId"] == a["attemptId"] and x["actionId"] not in ours]
                extra = sum(x["progressResult"] == "no_progress" or x["actionId"] in back for x in mine)
                streak = max((streaks[x["actionId"]] for x in mine), default=0)
                levels.add("major" if extra >= MAJOR_EXTRA_ACTIONS or streak >= MAJOR_NO_PROGRESS_STREAK else "minor" if extra else None)
        return "major" if "major" in levels else "minor" if "minor" in levels else None

    def only_tool_effects(affected: list[dict], related: list[dict]) -> Optional[str]:
        """Every cited action without progress, or going back, is the tester's doing: "certain", or "only clicked" when a field was never typed in."""
        own = [_own(result["actions"], a["attemptId"]) for a in affected]
        found = [tool_effects(x) for x in own]
        certain, only_clicked = (set().union(*(f[n] for f in found)) for n in (0, 1))
        back = set().union(*(returned_action_ids(x, all_evidence) for x in own))
        stuck = [x["actionId"] for x in related if x["progressResult"] == "no_progress" or x["actionId"] in back]
        if not stuck or not set(stuck) <= certain | only_clicked:
            return None
        return "only clicked" if only_clicked & set(stuck) else "certain"

    for index, item in enumerate(draft["issues"]):
        reasons: list[str] = []             # any of them: not an issue. Shown to the user in whyUnverified.

        def tell(text: str) -> None:
            problems.append(f"issues[{index}]：{text}")

        def reject(reason: str, text: str) -> None:
            reasons.append(reason)
            tell(text)

        eligible = []
        for i in _unique(item["affectedAttemptIds"]):
            if i not in attempts:
                reject(_WRONG_REF, f"affectedAttemptIds 的 {_q(i)} 不存在")
            elif not can_support_issue(attempts[i]):
                reject("部分相關任務沒有有效結果，不能用來支持問題。", f"{i} 是條件不足、執行錯誤、中斷或未執行的任務，不能支持問題")
            else:
                eligible.append(attempts[i])
        eligible_ids = {a["attemptId"] for a in eligible}

        def owned(where: str, i: str, known: dict[str, dict]) -> bool:
            if i in known and known[i]["attemptId"] in eligible_ids:
                return True
            reject(_WRONG_REF, f"{where} 的 {_q(i)} {'不屬於受影響的任務' if i in known else '不存在'}")
            return False
        related = [actions[i] for i in _unique(item["relatedActionIds"]) if owned("relatedActionIds", i, actions)]
        cited = [screens[i] for i in _unique(item["evidenceIds"]) if owned("evidenceIds", i, screens)]
        steps = [s for s in item["reproductionSteps"] if owned("reproductionSteps", s["actionId"], actions)]

        # An attempt without a related action does not show that it was affected.
        scope = {x["attemptId"] for x in related}
        affected = [a for a in eligible if a["attemptId"] in scope]
        for a in eligible:
            if a["attemptId"] not in scope:
                tell(f"relatedActionIds 沒有 {a['attemptId']} 的操作，請補上或移除這個任務")
        shown = [e for e in cited if e["attemptId"] in scope]
        told = [s for s in steps if actions[s["actionId"]]["attemptId"] in scope]
        at_the_time = {i for a in related for i in (a["beforeEvidenceId"], a["afterEvidenceId"])}
        if not any(e["evidenceId"] in at_the_time for e in shown):
            reject("引用的畫面不是相關操作當時的畫面，無法互相印證。", "evidenceIds 沒有任何一個是 relatedActionIds 操作當時的畫面")

        ours = only_tool_effects(affected, related)
        severity = None if ours else severity_of(item["severity"], affected, related)
        if ours == "only clicked":
            reject("AI 點了輸入欄位，但一直沒有在裡面輸入。點欄位本來就只會取得焦點，這可能是測試工具的限制，不一定是網站問題。",
                   "引用的操作只是點了輸入欄位、之後沒有輸入，不能證明網站有問題，請改列為待驗證觀察，並註明可能是測試工具的限制")
        elif ours:
            reject("", "引用的無進展操作都是測試工具造成的：點輸入欄位本來就只會取得焦點，或日期寫法不對而沒有送出。這不是網站問題，請移除；網站自己有錯誤提示時，才引用出現提示的操作")
        elif not severity:
            reject("相關任務的結果需要人工複核，還不能確定是介面造成。" if any(a["reviewReasons"] for a in eligible) else "紀錄中的操作不足以判定影響程度。",
                   "引用的任務與操作不足以支持任何等級，請改列為待驗證觀察")
        elif item["severity"] == "blocker" != severity:
            tell(f"引用的任務不能支持 blocker，依操作計算為 {severity}")
        too_far = overclaims(*(item[k] for k in ("title", "observedFact", "impact", "possibleCause", "recommendation")), *(s["text"] for s in item["reproductionSteps"]))
        if too_far:
            reject("", _OVERCLAIM)
        if _loading_disproved(shown) and claims_loading(*(item[k] for k in ("title", "observedFact", "impact", "possibleCause"))):
            reject("描述把原因寫成頁面還在載入，但程式量到這些畫面都已載入完成，原因不可信。", _LOADED + "請依 page 的其他數值與截圖重寫，或改列為待驗證觀察")

        if any(gave_up_on_met(a) for a in affected) and any(_SMOOTH.search(item[k]) for k in ("title", "observedFact", "impact")):
            tell(_SMOOTH_WRONG)

        if not reasons:
            cause = item["possibleCause"]
            issue = {"issueId": f"iss_{len(issues) + 1:02d}", "severity": severity, **_pick(item, "title", "observedFact", "impact"), "possibleCause": cause if cause and cause.strip() else None,
                     "affectedAttemptIds": [a["attemptId"] for a in affected], "relatedActionIds": [a["actionId"] for a in related],
                     "reproductionSteps": [_pick(s, "text", "actionId") for s in told], "evidenceIds": [e["evidenceId"] for e in shown], "recommendation": item["recommendation"]}
            if not contracts.errors("analysis.schema.json#/$defs/issue", issue, 1):
                issues.append(issue)
                continue
            reject("內容格式不完整，無法列為問題。", "文字空白、過長，或缺少受影響任務的重現步驟")
        # Still something real to compare with: keep it as an observation. Otherwise it is not listed at all.
        wrong_ref = _WRONG_REF in reasons
        if too_far or ours == "certain" or not (related or cited) or not observe({
                "title": item["title"], "description": item["observedFact"], "whyUnverified": "".join(_unique(reasons)),
                "howToVerify": "對照相關任務的操作紀錄與畫面，或用相同任務再測一次，確認是否再次發生。",
                "relatedAttemptIds": [a["attemptId"] for a in eligible], "evidenceIds": [e["evidenceId"] for e in cited]}):
            dropped += 1
            unlinked += wrong_ref
        else:
            moved += wrong_ref

    for index, item in enumerate(draft["observations"]):
        if about_the_test(item["title"]):
            notes.append(f"{item['title']}：{item['description']}")
            continue

        def tell(text: str) -> None:
            problems.append(f"observations[{index}]：{text}")
        claimed, wanted = _unique(item["relatedAttemptIds"]), _unique(item["evidenceIds"])
        for i in claimed:
            if i not in attempts:
                tell(f"relatedAttemptIds 的 {_q(i)} 不存在")
        attempt_ids = [i for i in claimed if i in attempts and can_support_issue(attempts[i])]
        evidence_ids = []
        for i in wanted:
            screen = screens.get(i)
            if not screen or (claimed and screen["attemptId"] not in claimed):
                tell(f"evidenceIds 的 {_q(i)} {'不屬於相關的任務' if screen else '不存在'}")
            elif screen["attemptId"] in attempts and can_support_issue(attempts[screen["attemptId"]]):
                evidence_ids.append(i)
        too_far = overclaims(item["title"], item["description"])
        if too_far:
            tell(_OVERCLAIM)
        if _loading_disproved([screens[i] for i in evidence_ids]) and claims_loading(item["title"], item["description"]):
            tell(_LOADED + "請重寫")
        unsure = any(gave_up_on_met(attempts[i]) for i in attempt_ids) and any(_SMOOTH.search(item[k]) for k in ("title", "description"))
        if unsure:
            tell(_SMOOTH_WRONG)
        unsupported = bool(claimed or wanted) and not (attempt_ids or evidence_ids)
        if too_far or unsupported:
            dropped += 1
            unlinked += unsupported
        elif not observe({**_pick(item, "title", "description", "whyUnverified", "howToVerify"), **({"whyUnverified": f"{item['whyUnverified']}（{_GAVE_UP}）"} if unsure else {}), "relatedAttemptIds": attempt_ids, "evidenceIds": evidence_ids}):
            tell("文字空白或過長")
            dropped += 1
    said = [(i["title"] + i["observedFact"], i["evidenceIds"]) for i in issues] + [(o["title"] + o["description"], o["evidenceIds"]) for o in observations]
    for fact in below_first_screen(result, said):
        observe(fact)
    return {"issues": issues, "observations": observations, "problems": problems, "dropped": dropped, "notes": notes, "message": _not_listed(unlinked, moved, dropped - unlinked)}


def _not_listed(unlinked: int, moved: int, other: int) -> str:
    said = [text for n, text in ((unlinked, f"有 {unlinked} 項因為對不上操作紀錄，沒有列出"), (moved, f"有 {moved} 個問題的部分引用對不上操作紀錄，改列為待驗證觀察"),
                                 (other, f"有 {other} 項不能由這次測試證明，或是測試工具造成的，沒有列出")) if n]
    return "；".join(said) + "。" if said else ""


def accept(draft: Any, result: dict) -> Checked:
    wrong = contracts.errors("model-outputs.schema.json#/$defs/analysis", draft)
    if wrong:
        return Checked(problems=wrong)
    r = review(draft, result)
    return Checked({k: r[k] for k in ("issues", "observations", "dropped", "notes", "message")}, r["problems"], kept=len(r["issues"]))


def analyze_run(*, project_brief: str, personas: list[dict], tasks: list[dict], result: dict, read_png: Callable[[str], Optional[bytes]],
                state: Optional[dict] = None, preview_ai: Optional[dict] = None) -> dict:
    """personas / tasks: as sent to the tester. result: its runResult. read_png(evidence id): None when the file is gone (the text is still used).
    Asked of Sonnet only (routes.py): when it is not available this raises, and the user can run the analysis again. models = what really answered.
    preview_ai: {off, calls}, whether the AI inside the prototype was off during this run.
    state should carry the run id, so the cost counts towards the run's cap. → {issues, observations, dropped, notes, message, prompt_version, models, cost_usd}."""
    version, _, template = prompt(PROMPT)
    content: list[dict] = [{"type": "text", "text": fill(template, neutral_hosts(inputs(project_brief=project_brief, personas=personas, tasks=tasks, result=result, preview_ai=preview_ai)))}]
    size = 0
    for e in relevant_screens(result):
        png = read_png(e["evidenceId"])
        if not png or size + len(png) > MAX_BYTES:
            continue
        size += len(png)
        content += [{"type": "text", "text": f"畫面證據 {e['evidenceId']} 的截圖（受測網站資料）："}, image(png)]
    claimed = 0

    def check(draft: Any) -> Checked:
        nonlocal claimed
        checked = accept(draft, result)
        if checked.value is not None:
            claimed = max(claimed, len(draft["issues"]))
        return checked
    asked = ask(PROMPT, content, contracts.output_schema("analysis"), check, agent=AGENT, state=state, mock={"issues": [], "observations": []})
    if asked.value.get("notes"):
        log.info("run %s: observations about the test itself, not shown: %s", result["run"]["runId"] if "run" in result else "?", asked.value["notes"])
    listed = len(asked.value["issues"])
    if claimed > listed and not asked.value["message"]:         # taken back in the second reply: an empty report must not look like "nothing was found"
        asked.value["message"] = f"AI 提出過 {claimed} 個問題，程式核對後列為問題的有 {listed} 個；其餘對不上操作紀錄、改列為觀察，或不能由這次測試證明。"
    return {**asked.value, "prompt_version": f"{PROMPT}-{version}", "models": asked.models, "cost_usd": asked.cost_usd}
