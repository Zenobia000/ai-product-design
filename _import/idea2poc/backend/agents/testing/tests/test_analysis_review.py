"""Issue analysis against the 1→100 contract examples and evals/cases/issues.json: same input, same result as the Node version
(tests/unit/analysis/*.test.ts). The model answers are made up; they say nothing about the quality of the real one."""
import copy
import json
from pathlib import Path

import pytest

from backend.agents.testing import analysis as an, contracts

EXAMPLES = contracts.root() / "examples/valid"
FULL, STOPPED, REVISED = (json.loads((EXAMPLES / f"run_{n}/run.json").read_text("utf-8")) for n in ("full", "stopped", "revised"))


def without(d, key):
    return {k: v for k, v in d.items() if k != key}


BLOCKER, MINOR = (without(i, "issueId") for i in FULL["analysis"]["issues"][:2])
OBSERVATION = without(FULL["analysis"]["observations"][0], "observationId")


def review(record, issues, observations=()):
    return an.review(copy.deepcopy({"issues": list(issues), "observations": list(observations)}), record)


def test_a_correct_answer_passes_unchanged():
    assert review(FULL, [BLOCKER, MINOR], [OBSERVATION]) == {**{k: FULL["analysis"][k] for k in ("issues", "observations")}, "problems": [], "dropped": 0, "notes": [], "message": ""}
    assert review(FULL, []) == {"issues": [], "observations": [], "problems": [], "dropped": 0, "notes": [], "message": ""}


@pytest.mark.parametrize("change", [
    {"affectedAttemptIds": [*BLOCKER["affectedAttemptIds"], "att_fake"]}, {"relatedActionIds": [*BLOCKER["relatedActionIds"], "act_fake"]},
    {"evidenceIds": [*BLOCKER["evidenceIds"], "evd_fake"]}, {"reproductionSteps": [*BLOCKER["reproductionSteps"], {"text": "按下", "actionId": "act_fake"}]},
    {"relatedActionIds": [*BLOCKER["relatedActionIds"], "act_full-012"]}, {"evidenceIds": [*BLOCKER["evidenceIds"], "evd_full-017"]},
    {"reproductionSteps": [{"text": "按下", "actionId": "act_full-012"}]}, {"evidenceIds": ["evd_full-003"]}])
def test_a_wrong_reference_makes_it_an_observation_with_the_real_ones_only(change):
    r = review(FULL, [{**BLOCKER, **change}])
    assert r["issues"] == [] and r["problems"] and len(r["observations"]) == 1
    o = r["observations"][0]
    assert (o["observationId"], o["title"], o["relatedAttemptIds"]) == ("obs_01", BLOCKER["title"], BLOCKER["affectedAttemptIds"])
    assert "引用" in o["whyUnverified"] and "_fake" not in json.dumps(o) and "evd_full-017" not in json.dumps(o)


def test_all_made_up_is_not_listed():
    r = review(FULL, [{**BLOCKER, "affectedAttemptIds": ["att_x"], "relatedActionIds": ["act_x"], "evidenceIds": ["evd_x"], "reproductionSteps": [{"text": "x", "actionId": "act_x"}]}],
               [{**OBSERVATION, "relatedAttemptIds": ["att_x"], "evidenceIds": ["evd_x"]}])
    assert (r["issues"], r["observations"], r["dropped"]) == ([], [], 2)


def test_observations_lose_only_the_wrong_references():
    r = review(FULL, [], [{**OBSERVATION, "relatedAttemptIds": ["att_full-13", "att_x"], "evidenceIds": ["evd_full-039", "evd_x", "evd_full-017"]}])
    assert r["observations"] == [{**FULL["analysis"]["observations"][0], "evidenceIds": ["evd_full-039"]}] and len(r["problems"]) == 3


def test_preparation_is_no_evidence_unrelated_attempts_and_repeats_do_not_count():
    record = copy.deepcopy(FULL)
    next(a for a in record["actions"] if a["actionId"] == "act_full-004")["phase"] = "preparation"
    assert review(record, [BLOCKER])["issues"] == []
    r = review(FULL, [{**BLOCKER, "affectedAttemptIds": [*BLOCKER["affectedAttemptIds"], "att_full-08"]}])
    assert r["issues"][0]["affectedAttemptIds"] == BLOCKER["affectedAttemptIds"] and "att_full-08" in r["problems"][0]
    assert review(FULL, [{**BLOCKER, **{k: BLOCKER[k] * 2 for k in ("affectedAttemptIds", "relatedActionIds", "evidenceIds")}}])["issues"] == [FULL["analysis"]["issues"][0]]


def test_the_program_decides_the_severity():
    assert review(FULL, [{**MINOR, "severity": "major"}])["issues"][0]["severity"] == "minor"
    r = review(FULL, [{**MINOR, "severity": "blocker"}])
    assert r["issues"][0]["severity"] == "minor" and "blocker" in r["problems"][0]
    record = copy.deepcopy(FULL)
    next(a for a in record["actions"] if a["actionId"] == "act_full-012")["noProgressStreak"] = 2
    assert review(record, [MINOR])["issues"][0]["severity"] == "major"
    r = review(FULL, [{**BLOCKER, "severity": "major"}])
    assert r["issues"] == [] and r["observations"][0]["title"] == BLOCKER["title"]


def test_an_attempt_that_needs_a_human_check_does_not_support_a_blocker():
    own = [a for a in REVISED["actions"] if a["attemptId"] == "att_revised-14" and a["progressResult"] == "no_progress"]
    r = review(REVISED, [{**BLOCKER, "affectedAttemptIds": ["att_revised-14"], "relatedActionIds": [a["actionId"] for a in own], "evidenceIds": [own[0]["afterEvidenceId"]],
                          "reproductionSteps": [{"text": "按「預約」", "actionId": own[0]["actionId"]}]}])
    assert r["issues"] == [] and "人工複核" in r["observations"][0]["whyUnverified"]


@pytest.mark.parametrize("source, attempt", [(FULL, "att_full-03"), (FULL, "att_full-16"), (STOPPED, "att_stopped-05"), (STOPPED, "att_stopped-06")])
def test_attempts_without_a_result_support_nothing(source, attempt):
    record = copy.deepcopy(source)
    action = next(a for a in record["actions"] if a["progressResult"] == "no_progress")
    for x in [action, *(e for e in record["evidence"] if e["evidenceId"] in (action["beforeEvidenceId"], action["afterEvidenceId"]))]:
        x["attemptId"] = attempt
    seen = [action["afterEvidenceId"]]
    for severity in ("blocker", "major", "minor"):
        r = review(record, [{**BLOCKER, "severity": severity, "affectedAttemptIds": [attempt], "relatedActionIds": [action["actionId"]], "evidenceIds": seen,
                             "reproductionSteps": [{"text": "按下", "actionId": action["actionId"]}]}], [{**OBSERVATION, "relatedAttemptIds": [attempt], "evidenceIds": seen}])
        assert (r["issues"], r["observations"], r["dropped"]) == ([], [], 2)
    assert review(record, [], [{**OBSERVATION, "relatedAttemptIds": [], "evidenceIds": seen}])["observations"] == []


@pytest.mark.parametrize("text", ["約 67% 的使用者會卡住", "三分之二的使用者會卡住", "真人約需 41 秒", "使用者沒有注意到按鈕", "點擊密度代表注意力", "修正後可提升轉換率"])
def test_conclusions_a_simulated_test_cannot_give_are_dropped(text):
    for key in ("title", "observedFact", "impact", "possibleCause", "recommendation"):
        r = review(FULL, [{**BLOCKER, key: text}])
        assert (r["issues"], r["observations"], r["dropped"], len(r["problems"])) == ([], [], 1, 1)
    assert review(FULL, [], [{**OBSERVATION, "description": text}])["observations"] == []


@pytest.mark.parametrize("text", ["本輪 6 位模擬 Persona 中有 4 位沒有完成", "按「提升轉換率」後畫面沒有改變", "滿意度問卷無法送出"])
def test_ordinary_wording_is_accepted(text):
    assert len(review(FULL, [{**BLOCKER, "impact": text}])["issues"]) == 1


def test_blank_or_long_text_never_breaks_the_contract():
    r = review(FULL, [{**BLOCKER, "title": " "}])
    assert (r["issues"], r["observations"], r["dropped"]) == ([], [], 1)
    r = review(FULL, [{**BLOCKER, "recommendation": "長" * 4001}])
    assert r["issues"] == [] and r["observations"][0]["title"] == BLOCKER["title"]
    assert review(FULL, [{**BLOCKER, "possibleCause": ""}])["issues"][0]["possibleCause"] is None


# ---------------------------------------------------------------- evals/cases/issues.json
CASES = json.loads((contracts.root().parent / "evals/cases/issues.json").read_text("utf-8")) if (contracts.root().parent / "evals/cases/issues.json").is_file() else []


def case_record(i):
    """The cases hold only what the model sees; add the ownership and the streaks the program needs."""
    actions = []
    for at in i["attempt_results"]:
        streak, last = 0, None
        for n, a in enumerate((a for a in i["action_logs"] if a["attemptId"] == at["attemptId"]), 1):
            key = (a["kind"], a["targetLabel"])
            streak = (streak + 1 if key == last else 1) if a["progressResult"] == "no_progress" else 0
            last = key
            actions.append({"target": None, "dispatched": True, "error": None, "url": "u", **a, "phase": "task", "sequence": n, "settled": True, "beforeEvidenceId": None, "noProgressStreak": streak})
    owner = {a["afterEvidenceId"]: a["attemptId"] for a in actions}
    return {"attempts": i["attempt_results"], "actions": actions, "evidence": [{**e, "phase": "task", "progressSha256": e["evidenceId"], "attemptId": owner[e["evidenceId"]]} for e in i["evidence"]]}


def answer(record, severity, action_ids, evidence_ids, **more):
    return {"severity": severity, "title": "介面問題", "observedFact": "點擊後畫面沒有改變", "impact": "影響本輪任務", "possibleCause": None, "relatedActionIds": action_ids,
            "evidenceIds": evidence_ids, "recommendation": "提供回饋", "affectedAttemptIds": [a["attemptId"] for a in record["actions"] if a["actionId"] in action_ids],
            "reproductionSteps": [{"text": "點擊", "actionId": action_ids[0]}], **more}


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["id"])
def test_the_1_to_100_cases(case):
    record, want = case_record(case["input"]), (case["expected"]["issues"] or [None])[0]
    if want:
        ids = want["relatedActionIds"], want["evidenceIds"]
        r = review(record, [answer(record, want["severity"], *ids)])
        assert r["problems"] == [] and [(i["severity"], i["relatedActionIds"], i["evidenceIds"]) for i in r["issues"]] == [(want["severity"], *ids)]
        for wrong in ("blocker", "major", "minor") if want["severity"] != "blocker" else ():
            assert review(record, [answer(record, wrong, *ids)])["issues"][0]["severity"] == want["severity"]
    else:
        for severity in ("blocker", "major", "minor"):
            r = review(record, [answer(record, severity, [a["actionId"] for a in record["actions"]], [e["evidenceId"] for e in record["evidence"]])])
            assert r["issues"] == [] and (case["id"] not in ("ISS-02", "ISS-03", "ISS-11") or r["observations"] == [])


def test_the_cases_are_all_there():
    assert len(CASES) == 11


@pytest.mark.parametrize("claim, text, told", [("gave_up", "本輪模擬 Persona 都順利完成任務", True), ("blocked", "最後成功完成任務", True), ("gave_up", "沒有順利完成任務", False),
                                               ("gave_up", "條件符合，但 Persona 自己回報放棄", False), ("completed", "本輪模擬 Persona 都順利完成任務", False)])
def test_a_met_task_the_persona_gave_up_on_is_not_told_as_finished_smoothly(claim, text, told):
    record = copy.deepcopy(FULL)
    attempt = next(a for a in record["attempts"] if a["outcome"] == "completed" and any(e["attemptId"] == a["attemptId"] and e["phase"] == "task" for e in record["evidence"]))
    attempt["personaReport"] = {"claim": claim, "explanation": "x"}
    shot = next(e["evidenceId"] for e in record["evidence"] if e["attemptId"] == attempt["attemptId"] and e["phase"] == "task")
    r = review(record, [], [{**OBSERVATION, "description": text, "relatedAttemptIds": [attempt["attemptId"]], "evidenceIds": [shot]}])
    assert any("personaClaim" in p for p in r["problems"]) == told
    assert any("自己回報沒有做完" in o["whyUnverified"] for o in r["observations"] if o["title"] == OBSERVATION["title"]) == told


# ---------------------------------------------------------------- what is sent
def given(record):
    snap = record["run"]["snapshot"]
    return {"project_brief": snap["project"]["summary"], "personas": snap["personaSet"]["personas"], "tasks": snap["taskSpecification"]["tasks"], "result": record}


def test_only_the_inputs_of_the_contract_are_sent():
    step = next(s for s in contracts.load("model-tools/model-steps.v1.json")["steps"] if s["promptId"] == "issue-analysis")
    record = copy.deepcopy(FULL)
    record["actions"][0]["phase"] = record["evidence"][0]["phase"] = "preparation"
    out = an.inputs(**given(record))
    assert set(out) == {i["name"] for i in step["inputs"]} | {"blocked_connections", "preview_ai"}
    assert record["actions"][0]["actionId"] not in {a["actionId"] for a in out["action_logs"]}
    assert record["evidence"][0]["evidenceId"] not in {e["evidenceId"] for e in out["evidence"]}
    text = json.dumps(out, ensure_ascii=False)
    for hidden in ("strategySummary", "pageTitle", "personaReport", "judgment", "sha256", "previewLimits"):
        assert hidden not in text
    assert [a["personaClaim"] for a in out["attempt_results"]] == [(a["personaReport"] or {}).get("claim") for a in record["attempts"]]
    del record["attempts"][0]["personaReport"]                       # an older record
    assert an.inputs(**given(record))["attempt_results"][0]["personaClaim"] is None
    record["actions"][1]["status"] = "in_progress"
    with pytest.raises(ValueError, match="action_logs"):
        an.inputs(**given(record))


def test_screens_unfinished_tasks_first_no_repeats_and_a_limit():
    record = copy.deepcopy(FULL)
    screens, outcome = an.relevant_screens(record), {a["attemptId"]: a["outcome"] for a in record["attempts"]}
    assert screens and len({e["sha256"] for e in screens}) == len(screens)
    assert {outcome[e["attemptId"]] for e in screens} <= {"completed", "not_completed"} and outcome[screens[0]["attemptId"]] == "not_completed"
    for e in record["evidence"]:
        e["sha256"] = e["evidenceId"]
    for a in record["actions"]:
        a["progressResult"] = "no_progress"
    for a in record["attempts"]:
        if a["scheduleStatus"] == "finished":
            a["outcome"] = "not_completed"
    assert len(an.relevant_screens(record)) == 20


# ------------------------------------------------------------------ measured page state
def measured(loaded, text="保母個人頁"):
    record = copy.deepcopy(FULL)
    for e in record["evidence"]:
        if e["evidenceId"] in BLOCKER["evidenceIds"]:
            e.update(pageFacts={"loaded": loaded, "moreBelowPx": 356, "controlsVisible": 3, "controlsBelow": 1}, visibleText=text)
    return record


LOADING = {**BLOCKER, "observedFact": "頁面停在載入狀態，沒有內容"}


def test_a_loaded_page_is_not_reported_as_loading():
    r = review(measured(True), [LOADING])
    assert r["issues"] == [] and "page.loaded" in "".join(r["problems"]) and "已載入完成" in r["observations"][0]["whyUnverified"]


@pytest.mark.parametrize("record, issue", [(measured(False), LOADING), (measured(None), LOADING), (measured(True, "資料讀取中"), LOADING), (FULL, LOADING),
                                           (measured(True), {**BLOCKER, "observedFact": "頁面不是載入中，下方還有內容"})],
                         ids=["still loading", "not measured", "the screen says so", "old record", "says it is not"])
def test_otherwise_the_issue_stays(record, issue):
    assert len(review(record, [issue])["issues"]) == 1


def test_page_state_is_sent_only_when_it_was_measured():
    record = measured(True)
    sent = {e["evidenceId"]: e for e in an.inputs(project_brief="x", personas=FULL["run"]["snapshot"]["personaSet"]["personas"], tasks=FULL["run"]["snapshot"]["taskSpecification"]["tasks"], result=record)["evidence"]}
    assert sent[BLOCKER["evidenceIds"][0]]["page"]["moreBelowPx"] == 356 and "canScrollDown" in sent[BLOCKER["evidenceIds"][0]]["page"]
    assert sum("page" in e for e in sent.values()) == len(BLOCKER["evidenceIds"])


# ------------------------------------------------------------------ what the tester did, not the site
def in_order(record, attempt_id):
    return sorted((a for a in record["actions"] if a["attemptId"] == attempt_id and a["phase"] == "task"), key=lambda a: a["sequence"])


DATE = {"elementId": "e9", "role": "textbox", "label": "托育日期 *", "region": "main", "box": None}
CLICK = {"kind": "click", "status": "succeeded", "target": DATE}


def refused(message, dispatched):
    return {"kind": "type_text", "status": "failed", "dispatched": dispatched, "target": DATE, "error": {"code": "target_not_editable", "message": message}}


def date_field(stuck, following=None):
    record = copy.deepcopy(FULL)
    own = in_order(record, MINOR["affectedAttemptIds"][0])
    i = next(i for i, a in enumerate(own) if a["actionId"] in MINOR["relatedActionIds"] and a["progressResult"] == "no_progress")
    own[i].update(stuck)
    own[i + 1].update({"kind": "type_text", "target": DATE, "url": own[i]["url"], **(following or {})})
    return review(record, [{**MINOR, "relatedActionIds": [own[i]["actionId"]]}])


@pytest.mark.parametrize("stuck", [CLICK, refused("沒有輸入：這個欄位要填實際存在的日期或時間，寫法像 2026-12-24。", False)])
def test_what_the_tester_caused_is_not_listed_at_all(stuck):
    r = date_field(stuck)
    assert (r["issues"], r["observations"], r["dropped"]) == ([], [], 1) and "測試工具" in "".join(r["problems"])


@pytest.mark.parametrize("stuck, following", [
    ({**CLICK, "target": {**DATE, "role": "button"}}, None),
    (refused("已填入，但網頁沒有保留這個值，欄位目前的內容請看畫面。", True), None), (refused("這個欄位不能直接輸入。", False), None)],
    ids=["a button", "the site dropped the value", "read-only"])
def test_what_the_site_caused_stays_an_issue(stuck, following):
    assert len(date_field(stuck, following)["issues"]) == 1


def attempt(*steps):
    """One attempt with these actions, in order; what is not given is taken from a stuck click on the date field."""
    record = copy.deepcopy(FULL)
    own = MINOR["affectedAttemptIds"][0]
    base = next(a for a in in_order(record, own) if a["actionId"] in MINOR["relatedActionIds"] and a["progressResult"] == "no_progress")
    record["actions"] = [a for a in record["actions"] if a["attemptId"] != own or a["phase"] != "task"] + [
        {**copy.deepcopy(base), "actionId": f"act_t-{i}", "sequence": 100 + i, **CLICK, "noProgressStreak": 1, **s} for i, s in enumerate(steps)]
    return record


def cite(*ids):
    return {**MINOR, "relatedActionIds": [f"act_t-{i}" for i in ids], "reproductionSteps": [{"text": "點日期", "actionId": f"act_t-{ids[0]}"}]}


AGAIN, THIRD, TYPED = {"noProgressStreak": 2}, {"noProgressStreak": 3}, {"kind": "type_text", "progressResult": "progress", "noProgressStreak": 0}
BUTTON = {"target": {**DATE, "role": "button", "label": "送出"}}


@pytest.mark.parametrize("steps, ids", [(({}, AGAIN, THIRD, TYPED), (0, 1, 2)), (({}, {"kind": "press_key"}, {"kind": "scroll", "target": None}, {"kind": "hover", "target": None}, TYPED), (0, 1, 2, 3))])
def test_clicking_a_field_again_before_typing_is_the_tester(steps, ids):
    r = review(attempt(*steps), [cite(*ids)])
    assert (r["issues"], r["observations"], r["dropped"]) == ([], [], 1)


@pytest.mark.parametrize("steps", [({}, AGAIN, THIRD), ({}, {**TYPED, "target": {**DATE, "label": "備註"}})])
def test_a_field_clicked_but_never_typed_in_is_an_observation(steps):
    r = review(attempt(*steps), [cite(0)])
    assert (r["issues"], r["dropped"], len(r["observations"])) == ([], 0, 1) and "測試工具的限制" in r["observations"][0]["whyUnverified"]


def test_other_stuck_actions_still_count_without_the_testers_own():
    assert [i["severity"] for i in review(attempt({}, AGAIN, THIRD, TYPED, BUTTON), [cite(0, 1, 2, 4)])["issues"]] == ["minor"]
    assert [i["severity"] for i in review(attempt({}, TYPED, BUTTON, {**BUTTON, **AGAIN}), [cite(0, 2, 3)])["issues"]] == ["major"]


# ------------------------------------------------------------------ what the user is told
def test_the_user_is_told_what_was_taken_out():
    wrong = {**BLOCKER, "affectedAttemptIds": ["att_x"], "relatedActionIds": ["act_x"], "evidenceIds": ["evd_x"], "reproductionSteps": [{"text": "x", "actionId": "act_x"}]}
    r = review(FULL, [wrong, {**BLOCKER, "evidenceIds": [*BLOCKER["evidenceIds"], "evd_x"]}, {**MINOR, "impact": "會降低 30% 的轉換率"}])
    assert r["issues"] == [] and r["message"] == "有 1 項因為對不上操作紀錄，沒有列出；有 1 個問題的部分引用對不上操作紀錄，改列為待驗證觀察；有 1 項不能由這次測試證明，或是測試工具造成的，沒有列出。"


@pytest.mark.parametrize("title", ["無法從地圖選擇門市", "照片上傳後沒有顯示成功訊息", "商品圖片沒有顯示"])
@pytest.mark.parametrize("moved", ["progress", "no_progress"])
def test_blocked_connections_never_take_an_issue_off_the_list_or_lower_it(title, moved):
    """What the words say about pictures decides nothing. The report adds a line where a picture was blocked (app/testing/report.py)."""
    record = copy.deepcopy(FULL)
    for a in record["actions"]:
        if a["actionId"] in BLOCKER["relatedActionIds"]:
            a["progressResult"] = moved
    item = {**BLOCKER, "title": title, "observedFact": title}
    free = review(record, [item])
    for a in record["attempts"]:
        a["blockedConnections"] = [{"host": "cdn.example", "port": 443, "reason": "not_allowed", "count": 2}]
    r = review(record, [item])
    assert r == free and [(i["title"], i["severity"]) for i in r["issues"]] == [(title, "blocker")] and r["message"] == ""


# ------------------------------------------------------------------ not on the first screen
FACTS = {"loaded": True, "moreBelowPx": 356, "controlsVisible": 4, "controlsBelow": 2}


def scrolled(facts=FACTS, first="保母個人頁"):
    record = copy.deepcopy(FULL)
    attempt = next(a for a in record["attempts"] if a["outcome"] == "completed" and len(in_order(record, a["attemptId"])) > 1)
    scroll, press = in_order(record, attempt["attemptId"])[:2]
    top, below = (next(e for e in record["evidence"] if e["evidenceId"] == a["beforeEvidenceId"]) for a in (scroll, press))
    top.update(visibleText=first, canScroll={**top["canScroll"], "up": False}, **({"pageFacts": facts} if facts else {}))
    below.update(visibleText="預約\n這位保母", url=top["url"])
    scroll.update(kind="scroll", target=None)
    press.update(kind="click", status="succeeded", target={"elementId": "e7", "role": "button", "label": "預約 這位保母", "region": "main", "box": None})
    return record, attempt["attemptId"], [top["evidenceId"], below["evidenceId"]]


def test_a_control_below_the_first_screen_is_listed_without_the_model():
    record, attempt, shown = scrolled()
    (o,) = review(record, [])["observations"]
    assert o["title"] == "「預約 這位保母」不在第一屏，要往下捲才看得到" and "356px" in o["description"] and (o["relatedAttemptIds"], o["evidenceIds"]) == ([attempt], shown)
    said = {**OBSERVATION, "title": "預約按鈕在首屏之下", "relatedAttemptIds": [attempt], "evidenceIds": shown[:1]}
    assert len(review(record, [], [said])["observations"]) == 1


@pytest.mark.parametrize("facts, first", [(None, "x"), ({**FACTS, "loaded": False}, "x"), ({**FACTS, "controlsBelow": 0}, "x"), (FACTS, "預約這位保母")])
def test_otherwise_nothing_is_added(facts, first):
    assert review(scrolled(facts, first)[0], [])["observations"] == []


@pytest.mark.parametrize("title, shown", [
    ("寵物種類下拉選單的選項列表未出現在可見文字中", False), ("成功判定的文字條件無法單獨區分新舊紀錄", False), ("保母個人頁首屏只可見標題，操作模型自述與畫面數量不一致", False),
    ("搜尋框提示文字與輸入「貓」後的過濾結果可能不一致", True), ("預約按鈕旁的「操作紀錄」連結不明顯", True), ("右上角的圖示按鈕沒有可見文字", True), ("送出預約後沒有留下紀錄", True), ("可見文字不含輸入框內的值", False)])
def test_observations_about_the_test_itself_are_only_notes(title, shown):
    r = review(FULL, [], [{**OBSERVATION, "title": title}])
    assert (len(r["observations"]), len(r["notes"]), r["dropped"], r["problems"]) == (int(shown), int(not shown), 0, [])
