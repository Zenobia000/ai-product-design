"""PREC 斷言 A1～A7：與 evals/checks/check_prec_output.py 對照（同一組規則、同一份種子）。"""

import json
from pathlib import Path

import pytest

from insightdock.modules.prec import checks

DATA = Path(__file__).resolve().parents[3] / "evals" / "data"


def load(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


RUN = load("prec-run-input.json")
GOOD = load("prec-output-good.json")
BAD = load("prec-output-bad.json")


def check(issue: dict) -> list[str]:
    return checks.check_issue(issue, RUN["trace"], RUN["prototype_version_ref"], RUN["run_id"])


def test_the_good_seed_passes_every_assertion():
    assert [check(i) for i in GOOD["issues"]] == [[], [], []]


def failures_by_id() -> dict[str, list[str]]:
    return {i["id"]: check(i) for i in BAD["issues"]}


def test_bad_seed_is_degraded_for_the_documented_reasons():
    """與 PREC 規格 §6.1 實際跑過的結果一致：cand-101 A5、cand-102 A2＋A3、cand-103 A4、cand-104 A7。"""
    got = failures_by_id()
    assert got["cand-101"] and got["cand-101"][0].startswith("A5")
    assert [f[:2] for f in got["cand-102"]] == ["A2", "A3"]
    assert [f[:2] for f in got["cand-103"]] == ["A4"]
    assert [f[:2] for f in got["cand-104"]] == ["A7"]


def issue(**over) -> dict:
    base = dict(GOOD["issues"][0])
    base.update(over)
    return base


def test_a6_a_step_that_did_not_succeed_cannot_be_cited():
    blocked = next(s["step_id"] for s in RUN["trace"] if s["result"] != "ok")
    fails = check(issue(trace_step_ids=[blocked]))
    assert [f[:2] for f in fails] == ["A6"]


def test_a5_empty_or_unknown_trace_step_ids():
    assert check(issue(trace_step_ids=[]))[0].startswith("A5")
    assert "step-99" in check(issue(trace_step_ids=["step-99"]))[0]


def test_a1_a_missing_field_or_another_runs_issue():
    missing = {k: v for k, v in GOOD["issues"][0].items() if k != "location"}
    assert any(f.startswith("A1") for f in check(missing))
    assert any(f.startswith("A1 run_id") for f in check(issue(run_id="run-other")))


def test_a3_blank_location_or_steps_or_version():
    assert any(f.startswith("A3") for f in check(issue(location="")))
    assert any(f.startswith("A3") for f in check(issue(steps=[])))


def test_a7_ai_trace_cannot_be_human_evidence():
    assert check(issue(evidence_ids=[{"id": "ev-1", "version": 1}]))[0].startswith("A7")


def test_label_and_default_selection_follow_the_failures():
    assert checks.label_for([]) == "AI 觀察" and checks.default_selected([])
    failed = ["A5 trace_step_ids 為空"]
    assert checks.label_for(failed) == "AI 觀察（證據未通過檢查）"
    assert not checks.default_selected(failed)


@pytest.mark.parametrize("origin", ["verified", "human", "", None])
def test_the_model_given_origin_is_never_shown(origin):
    """A2：origin 不是 ai_observation 就降級，畫面標示不看模型給的值。"""
    fails = check(issue(origin=origin))
    assert fails[0].startswith("A2")
    assert checks.label_for(fails) == "AI 觀察（證據未通過檢查）"
