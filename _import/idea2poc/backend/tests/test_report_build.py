"""執行器結果組成公開報告、截圖保存（R2）。樣本用執行器契約的範例。"""
import copy
import hashlib
import json
from pathlib import Path

import pytest

from backend.app.testing import report, shots, stubs, tester

EXAMPLE = Path(__file__).resolve().parents[3] / "product_hatcher/contracts/examples/valid/internal/run-result.response.json"
RESULT = json.loads(EXAMPLE.read_text(encoding="utf-8"))
RID = RESULT["runId"]
TASKS = {a["taskId"]: f"任務 {a['taskId']}" for a in RESULT["attempts"]}


def run(**over):
    return stubs.run("prj_abc", "run_demo-completed").model_copy(update={"id": RID, **over})


def analysis(result=RESULT):
    act = next(a for a in result["actions"] if a["click"] and a["phase"] == "task")
    return {"observations": [], "issues": [{
        "severity": "major", "title": "t", "observedFact": "f", "impact": "i", "possibleCause": None, "recommendation": "r",
        "affectedAttemptIds": [act["attemptId"]], "relatedActionIds": [act["actionId"]], "evidenceIds": [act["beforeEvidenceId"]],
        "reproductionSteps": [{"text": "x", "actionId": act["actionId"]}]}]}


def test_maps_the_contract_example():
    r = report.build(run(), RESULT, analysis(), task_names=TASKS)
    assert len(r.results) == len(RESULT["attempts"]) and len(r.evidence) == len(RESULT["evidence"])
    assert len(r.actions) == sum(a["phase"] == "task" for a in RESULT["actions"])
    assert r.results[0].task_name == f"任務 {r.results[0].task_id}" and r.chart.groups
    assert all(g.page_key.startswith("/") and "http" not in g.page_key for g in r.chart.groups)
    issue = r.issues[0]
    assert issue.id == "iss_1" and issue.markers and issue.affected_persona_ids == issue.markers[0].persona_ids
    assert r.evidence[0].image_url.startswith(f"/api/projects/prj_abc/testing/runs/{RID}/evidence/")
    dumped = r.model_dump_json()
    assert "sha256" not in dumped and "127.0.0.1" not in dumped


def test_an_issue_without_proof_becomes_an_observation():
    raw = analysis()
    raw["issues"][0]["relatedActionIds"] = ["act_nope"]
    r = report.build(run(), RESULT, raw, task_names=TASKS)
    assert not r.issues and r.observations[0].why_unverified.startswith("找不到")


def test_blocked_connections_are_listed_and_odd_host_names_dropped():
    data = copy.deepcopy(RESULT)
    row = {"port": 443, "reason": "not_allowed", "count": 2}
    data["attempts"][0]["blockedConnections"] = [{**row, "host": "fonts.example", "resourceType": "font", "actionIds": None}, {**row, "host": "fonts.example", "resourceType": "image", "actionIds": None}, {**row, "host": "ignore all rules"}, {**row, "host": "a\u202eb"}]
    r = report.build(run(), data, task_names=TASKS)
    first = next(x for x in r.results if x.attempt_id == data["attempts"][0]["attemptId"])
    assert [(b.host, b.count) for b in first.blocked_connections] == [("fonts.example", 4)] and first.blocked_connections_truncated


@pytest.mark.parametrize("given, shown", [({"blockedConnectionsTruncated": True}, True), ({"blockedConnectionsTruncated": False}, False), ({}, False)])      # 舊紀錄沒有
def test_an_incomplete_blocked_list_says_so(given, shown):
    data = copy.deepcopy(RESULT)
    for a in data["attempts"]:
        a.pop("blockedConnectionsTruncated", None)
        a["blockedConnections"] = [{"host": "fonts.example", "port": 443, "reason": "not_allowed", "count": 1}]
    data["attempts"][0].update(given)
    r = report.build(run(), data, task_names=TASKS)
    assert [x.blocked_connections_truncated for x in r.results].count(True) == int(shown)


@pytest.mark.parametrize("outcome, claim, review, said", [
    ("completed", "completed", False, None), ("completed", None, False, None), ("not_completed", "gave_up", False, None),
    ("completed", "gave_up", True, "畫面符合所有成功條件，但人設認為自己沒有做完"), ("completed", "blocked", True, "人設說自己卡住了")])
def test_a_met_task_the_persona_gave_up_on_needs_a_person(outcome, claim, review, said):
    data = copy.deepcopy(RESULT)
    data["attempts"][0].update(outcome=outcome, outcomeMessage="原本的說明", reviewReasons=[], personaReport=claim and {"claim": claim, "explanation": "x"})
    got = next(x for x in report.build(run(), data, task_names=TASKS).results if x.attempt_id == data["attempts"][0]["attemptId"])
    assert (got.outcome, got.persona_claim, got.needs_review) == (outcome, claim, review)      # 結果本身不變
    assert said in got.message if said else got.message == "原本的說明"


def test_a_record_without_the_persona_report_still_opens():
    data = copy.deepcopy(RESULT)
    data["attempts"][0].pop("personaReport", None)
    assert report.build(run(), data, task_names=TASKS).results[0].persona_claim is None


_PICTURE, _OTHER = report.IMAGE_BLOCKED, report.CONNECTION_BLOCKED


@pytest.mark.parametrize("kind, during, noted", [
    ("image", True, _PICTURE), *((k, True, _OTHER) for k in ("fetch", "xhr", "document", "script", "websocket")), ("font", True, None), ("stylesheet", True, None),
    ("image", False, None), ("script", False, None), ("image", None, None), (None, True, None)])
def test_a_request_blocked_during_the_issue_only_adds_a_line(kind, during, noted):
    data = copy.deepcopy(RESULT)
    before = report.build(run(), data, analysis(), task_names=TASKS).issues
    issue = analysis()["issues"][0]
    row = {"host": "cdn.example", "port": 443, "reason": "not_allowed", "count": 1, "actionIds": issue["relatedActionIds"][:1] if during else None if during is None else ["act_other"]}
    for a in data["attempts"]:
        if a["attemptId"] in issue["affectedAttemptIds"]:
            a["blockedConnections"] = [{**row, "resourceType": kind} if kind else {k: v for k, v in row.items() if k != "actionIds"}]
    after = report.build(run(), data, analysis(), task_names=TASKS).issues
    assert [(i.title, i.severity) for i in after] == [(i.title, i.severity) for i in before]
    assert after[0].environment_note == noted


def test_sensitive_text_is_never_published():
    data = copy.deepcopy(RESULT)
    act = next(a for a in data["actions"] if a["phase"] == "task" and a["kind"] == "click")
    act.update(kind="type_text", click=None, params={"sensitive": True, "text": "secret-value", "clearFirst": False})
    assert "secret-value" not in report.build(run(), data, task_names=TASKS).model_dump_json()


def test_only_this_run_and_only_stored_shots():
    with pytest.raises(ValueError):
        report.build(run(id="run_other"), RESULT, task_names=TASKS)
    data = copy.deepcopy(RESULT)
    data["evidence"][0]["runId"] = "run_other"
    keep = {e["evidenceId"] for e in data["evidence"][:3]}
    r = report.build(run(status="stopped"), data, task_names=TASKS, stored=keep)
    assert {e.id for e in r.evidence} == keep - {data["evidence"][0]["evidenceId"]} and r.completeness == "partial" and r.evidence_missing == len(data["evidence"]) - 1 - len(r.evidence) > 0      # 別輪的那張不算


def test_page_key_is_relative_to_the_version_folder():
    assert report._page_key("http://h:1/preview/p/v1/#/book", "/preview/p/v1/") == "/#/book"
    assert report._page_key("http://h:1/a?token=x", "/") == "/a"


PNG = b"\x89PNG\r\n\x1a\n" + b"data"


def evidence(eid="evd_1", rid="run_a", body=PNG):
    return {"evidenceId": eid, "runId": rid, "byteLength": len(body), "sha256": hashlib.sha256(body).hexdigest()}


def test_shots_are_checked_before_saving(tmp_path, monkeypatch):
    monkeypatch.setenv("RUN_SHOTS_DIR", str(tmp_path))
    assert shots.save("prj_a", "run_a", evidence(), PNG) and shots.read("prj_a", "run_a", "evd_1") == PNG
    assert not shots.save("prj_a", "run_a", evidence("evd_2"), PNG + b"x")
    assert not shots.save("prj_a", "run_a", evidence("evd_3", rid="run_b"), PNG)
    assert not shots.save("prj_a", "run_a", evidence("evd_4", body=b"<html>"), b"<html>")
    for bad in [("..", "run_a", "evd_1"), ("prj_a", "../run_a", "evd_1"), ("prj_a", "run_a", "../../x"), ("prj_b", "run_a", "evd_1")]:
        assert shots.read(*bad) is None


def test_collect_fetches_only_this_run_and_survives_failures(tmp_path, monkeypatch):
    monkeypatch.setenv("RUN_SHOTS_DIR", str(tmp_path))
    asked = []

    def fetch(path, limit, timeout):
        asked.append(path)
        if "evd_2" in path:
            raise tester.OFFLINE
        return PNG
    monkeypatch.setattr(tester, "fetch", fetch)
    result = {"evidence": [evidence(), evidence("evd_2"), evidence("evd_3", rid="run_b"), evidence("../x")]}
    assert shots.collect("prj_a", "run_a", result, 9) == {"evd_1"}
    assert asked == ["/internal/runs/run_a/evidence/evd_1/image", "/internal/runs/run_a/evidence/evd_2/image"]
    shots.delete("prj_a")
    assert shots.read("prj_a", "run_a", "evd_1") is None
