"""操作紀錄來源與範圍守門（FR-PREC-06）。"""

from insightdock.core.contracts import PrototypeVersion, StepResult, TraceStep
from insightdock.modules.prec import trace
from insightdock.modules.prec.trace import SeedTraceProvider, guard, in_scope

URL = "https://demo.example/subscribe/v3"


def step(sid, location, result="ok") -> TraceStep:
    return TraceStep(step_id=sid, location=location, action="動作", result=StepResult(result))


def test_relative_paths_belong_to_the_prototype_domain():
    assert in_scope("/subscribe/plans", URL, ["demo.example"])
    assert not in_scope("/subscribe/plans", URL, ["other.example"])


def test_absolute_urls_are_checked_by_domain_only():
    assert in_scope("https://demo.example/x", URL, ["demo.example"])
    assert not in_scope("https://pay.example.test/checkout", URL, ["demo.example"])


def test_domain_match_is_case_insensitive_and_ignores_port():
    assert in_scope("https://DEMO.example:8443/x", URL, ["Demo.Example"])


def test_a_lookalike_domain_is_not_in_scope():
    assert not in_scope("https://demo.example.evil.test/x", URL, ["demo.example"])
    assert not in_scope("https://evildemo.example/x", URL, ["demo.example"])


def test_no_authorized_domain_means_nothing_is_in_scope():
    assert not in_scope("/subscribe/plans", URL, [])
    assert not in_scope("/subscribe/plans", URL, ["  ", ""])


def test_guard_forces_out_of_scope_steps_to_blocked_even_if_the_record_says_ok():
    steps = [step("s1", "/a"), step("s2", "https://pay.example.test/c", "ok")]
    guarded = guard(steps, URL, ["demo.example"])
    assert [s.result for s in guarded] == [StepResult.ok, StepResult.blocked_out_of_scope]
    assert guarded[1].location == "https://pay.example.test/c"  # 保留位置，方便稽核


def test_guard_keeps_in_scope_failures_as_they_are():
    """範圍內的逾時、錯誤不是「被擋」：被擋與真的壞要分開（ADR-007）。"""
    steps = [step("s1", "/a", "timeout"), step("s2", "/b", "error")]
    assert [s.result for s in guard(steps, URL, ["demo.example"])] == [
        StepResult.timeout, StepResult.error,
    ]


def test_seed_provider_loads_six_steps_and_guard_blocks_the_payment_page():
    proto = PrototypeVersion(
        id="pv", version=1, project_id="p", created_by="alice",
        created_at="2026-12-21T00:00:00+00:00", label="v3", url=URL,
        allowed_domains=["demo.example"],
    )
    steps = SeedTraceProvider().load(proto)
    assert [s.step_id for s in steps] == [f"step-0{i}" for i in range(1, 7)]
    guarded = guard(steps, proto.url, proto.allowed_domains)
    results = {s.step_id: s.result for s in guarded}
    assert results["step-05"] == StepResult.blocked_out_of_scope  # 付款頁在範圍外
    assert results["step-06"] == StepResult.timeout  # 範圍內的逾時維持逾時
    assert all(results[f"step-0{i}"] == StepResult.ok for i in range(1, 5))


def test_default_seed_file_is_where_the_provider_expects_it():
    assert trace.DEFAULT_SEED.exists()
