"""PrecheckReport 契約：完成狀態由操作紀錄決定，不由模型自報。"""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from insightdock.core.contracts import (
    OBJECT_KINDS,
    CandidateCheck,
    IncompleteStep,
    PrecheckReport,
    PrecheckStatus,
    Ref,
    StepResult,
    TraceStep,
)

NOW = datetime(2026, 12, 21, tzinfo=UTC)
R = Ref(id="x", version=1)


def trace(*results) -> list[TraceStep]:
    return [
        TraceStep(step_id=f"step-0{i}", location="/a", action="動作", result=StepResult(r))
        for i, r in enumerate(results, 1)
    ]


def report(results=("ok", "ok"), **over) -> PrecheckReport:
    steps = trace(*results)
    incomplete = [IncompleteStep(step_id=s.step_id, reason=s.result) for s in steps if s.result != "ok"]
    base = {
        "id": "rp1", "version": 1, "project_id": "p", "created_by": "module:prec", "created_at": NOW,
        "run_id": "run-1", "prototype_version_ref": R, "test_plan_ref": R,
        "authorized_scope": ["demo.example"], "trace": steps,
        "status": PrecheckStatus.PARTIAL if incomplete else PrecheckStatus.DONE,
        "incomplete_steps": incomplete,
    }
    return PrecheckReport(**{**base, **over})


def test_registered_and_status_fields_are_system_fields():
    assert OBJECT_KINDS["precheck_report"] is PrecheckReport
    assert {"status", "incomplete_steps", "checks"} <= PrecheckReport.system_fields


def test_all_steps_ok_is_done_and_any_unfinished_step_is_partial():
    assert report(("ok", "ok")).status is PrecheckStatus.DONE
    assert report(("ok", "blocked_out_of_scope", "timeout")).status is PrecheckStatus.PARTIAL


def test_a_model_cannot_report_done_when_a_step_did_not_complete():
    with pytest.raises(ValidationError):
        report(("ok", "timeout"), status=PrecheckStatus.DONE)


def test_partial_with_every_step_ok_is_also_wrong():
    with pytest.raises(ValidationError):
        report(("ok", "ok"), status=PrecheckStatus.PARTIAL)


def test_every_unfinished_step_must_be_listed_with_its_reason():
    with pytest.raises(ValidationError):
        report(("ok", "timeout"), status=PrecheckStatus.PARTIAL, incomplete_steps=[])


def test_checks_must_match_the_candidates_exactly():
    a, b = Ref(id="i1", version=1), Ref(id="i2", version=1)
    ok = report(issue_refs=[a, b], checks=[CandidateCheck(issue_ref=a), CandidateCheck(issue_ref=b)])
    assert all(c.passed for c in ok.checks)
    with pytest.raises(ValidationError):
        report(issue_refs=[a, b], checks=[CandidateCheck(issue_ref=a)])
    with pytest.raises(ValidationError):
        report(issue_refs=[a], checks=[CandidateCheck(issue_ref=a), CandidateCheck(issue_ref=b)])


def test_no_candidates_is_a_valid_report():
    assert report().issue_refs == [] and report().checks == []


def test_authorized_scope_and_trace_cannot_be_empty():
    with pytest.raises(ValidationError):
        report(authorized_scope=[])
    with pytest.raises(ValidationError):
        report(trace=[], incomplete_steps=[])


def test_a_failed_candidate_check_is_recorded_not_deleted():
    check = CandidateCheck(issue_ref=R, failures=["A5 trace_step_ids 為空"])
    assert not check.passed
    assert report(issue_refs=[R], checks=[check]).checks[0].failures == ["A5 trace_step_ids 為空"]
