"""CORE-3（FR-CORE-10、12、13、16）：失敗重試／改走人工、地端不可用不外送、預算閘、PARTIAL。"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from insightdock.core.contracts import (
    AnalysisMode,
    Evidence,
    EvidenceKind,
    Fallback,
    Ref,
    Route,
    RunStatus,
    Sensitivity,
    TaskType,
)
from insightdock.core.errors import (
    BudgetExhausted,
    DomainError,
    InvalidState,
    LocalModelUnavailable,
    PermissionDenied,
    ValidationFailed,
)
from insightdock.core.model_gateway import RoutingTable
from insightdock.core.runs import PartialResult

from ..conftest import ROUTES, make_env, seed_two_projects
from ..support import make_human_evidence, make_issue, make_round, onprem_analysis_handler

REPO_ROOT = Path(__file__).resolve().parents[3]
CHECKER = REPO_ROOT / "evals" / "checks" / "CORE-check_model_calls.py"


def _src(env, pid, sensitivity=Sensitivity.sensitive, key="src", content="受訪者說了一段內容"):
    return make_human_evidence(
        env, "alice", pid, key=key, round_ref=make_round(env, "alice", pid, key=f"r-{key}"),
        question_ref=make_issue(env, "alice", pid, key=f"i-{key}"), sensitivity=sensitivity,
        content=content,
    )


def _run(env, pid, src):
    run, _ = env.core.runs.create_run("alice", pid, TaskType.onprem_analysis, [src.ref])
    return run


def _handlers(env):
    return {TaskType.onprem_analysis: onprem_analysis_handler(env)}


# ---- FR-CORE-10：失敗後重試或改走人工 ----
def test_timeout_shows_reason_and_retry_reruns_with_progress(env, two_projects):
    pid = two_projects["甲"]
    run = _run(env, pid, _src(env, pid))
    attempts = {"n": 0}
    real = onprem_analysis_handler(env)

    def flaky(ctx):
        attempts["n"] += 1
        if attempts["n"] == 1:
            raise DomainError("任務逾時")
        return real(ctx)

    failed = env.core.runs.execute_next({TaskType.onprem_analysis: flaky})
    assert failed.status == RunStatus.ERROR and failed.error_reason == "任務逾時"
    retried = env.core.runs.choose_fallback("alice", run.run_id, Fallback.retry)
    assert (retried.status, retried.fallback, retried.progress) == (
        RunStatus.RUNNING, Fallback.retry, "重新執行中",
    )
    assert retried.error_reason is None
    done = env.core.runs.execute_next({TaskType.onprem_analysis: flaky})
    assert done.status == RunStatus.DONE and attempts["n"] == 2


def test_retry_is_only_for_failed_runs(env, two_projects):
    pid = two_projects["甲"]
    run = _run(env, pid, _src(env, pid))
    with pytest.raises(InvalidState):  # 還在 RUNNING
        env.core.runs.choose_fallback("alice", run.run_id, Fallback.retry)
    env.core.runs.execute_next(_handlers(env))
    with pytest.raises(InvalidState):  # 已 DONE
        env.core.runs.choose_fallback("alice", run.run_id, Fallback.retry)
    with pytest.raises(ValidationFailed):
        env.core.runs.choose_fallback("alice", run.run_id, Fallback.none)


def test_manual_fallback_keeps_the_failure_visible_and_nothing_can_depend_on_it(env, two_projects):
    pid = two_projects["甲"]
    src = _src(env, pid)
    run = _run(env, pid, src)
    env.core.runs.execute_next({TaskType.onprem_analysis: lambda ctx: (_ for _ in ()).throw(DomainError("模型錯誤"))})
    manual = env.core.runs.choose_fallback("alice", run.run_id, Fallback.manual)
    assert manual.status == RunStatus.ERROR and manual.fallback == Fallback.manual
    assert manual.result_refs == []  # 沒有任何結果可被引用
    with pytest.raises(InvalidState):  # 下游入口一律擋下
        env.core.runs.require_done("alice", run.run_id)
    # 真人流程照常：可以登錄新的真人證據
    ev = make_human_evidence(
        env, "bob", pid, key="human-after-failure", round_ref=src.round_ref,
        question_ref=src.question_or_task_ref,
    )
    assert ev.kind == EvidenceKind.human_observation
    with pytest.raises(InvalidState):  # 選過就不再選
        env.core.runs.choose_fallback("alice", run.run_id, Fallback.retry)


# ---- FR-CORE-12：地端不可用，不外送 ----
@pytest.mark.parametrize("label", [Sensitivity.sensitive, Sensitivity.unknown, Sensitivity.exportable])
def test_local_model_down_never_goes_external_and_offers_retry_or_manual(label):
    env = make_env()
    pid = seed_two_projects(env)["甲"]
    run = _run(env, pid, _src(env, pid, label))
    env.model.onprem_available = False
    failed = env.core.runs.execute_next(_handlers(env))
    assert failed.status == RunStatus.ERROR and "地端" in failed.error_reason
    assert env.model.external_call_count() == 0
    records = env.repo.list_model_calls(run_id=run.run_id)
    assert [(r.route, r.outcome.value) for r in records] == [(Route.onprem, "error")]
    # 重試也只走地端；地端回來後才成功
    env.core.runs.choose_fallback("alice", run.run_id, Fallback.retry)
    again = env.core.runs.execute_next(_handlers(env))
    assert again.status == RunStatus.ERROR and env.model.external_call_count() == 0
    env.model.onprem_available = True
    env.core.runs.choose_fallback("alice", run.run_id, Fallback.retry)
    done = env.core.runs.execute_next(_handlers(env))
    assert done.status == RunStatus.DONE and env.model.external_call_count() == 0
    assert {r.route for r in env.repo.list_model_calls(run_id=run.run_id)} == {Route.onprem}


def test_manual_result_is_marked_manual(env, two_projects):
    pid = two_projects["甲"]
    src = _src(env, pid)
    ev, _ = env.core.objects.create_v1(
        "alice", Evidence, pid, "manual-judgment", kind=EvidenceKind.human_observation,
        content="研究員人工研判：入口確實難找", question_or_task_ref=src.question_or_task_ref,
        round_ref=src.round_ref, consent_scope="受測同意：研究用途", reviewer_id="alice",
        analysis_mode=AnalysisMode.manual, analysis_source="manual:alice",
    )
    assert ev.analysis_mode == AnalysisMode.manual


# ---- FR-CORE-13：預算閘 ----
def test_budget_gate_blocks_new_billable_calls_but_not_manual_work():
    env = make_env(budget_limit=1.0, cost_per_call=0.6)
    pid = seed_two_projects(env)["甲"]
    handlers = _handlers(env)
    first = _run(env, pid, _src(env, pid, key="a", content="內容一"))
    second = _run(env, pid, _src(env, pid, key="b", content="內容二"))
    third = _run(env, pid, _src(env, pid, key="c", content="內容三"))
    assert env.core.runs.execute_next(handlers).status == RunStatus.DONE  # 花 0.6
    assert env.core.runs.execute_next(handlers).status == RunStatus.DONE  # 累計 1.2 ≥ 1.0
    blocked = env.core.runs.execute_next(handlers)
    assert blocked.run_id == third.run_id and blocked.status == RunStatus.BLOCKED_BUDGET
    assert "預算" in blocked.progress  # 顯示原因
    records = env.repo.list_model_calls(project_id=pid)
    assert [r.outcome.value for r in records] == ["ok", "ok", "blocked_budget"]
    assert records[-1].cost == 0.0 and len(env.model.calls) == 2  # 被擋的呼叫根本沒打到模型
    assert first.run_id != second.run_id
    with pytest.raises(InvalidState):  # 重試只會再被擋：不給
        env.core.runs.choose_fallback("alice", third.run_id, Fallback.retry)
    manual = env.core.runs.choose_fallback("alice", third.run_id, Fallback.manual)
    assert manual.fallback == Fallback.manual
    make_human_evidence(  # 人工流程照常
        env, "bob", pid, key="human", round_ref=make_round(env, "bob", pid, key="r-h"),
        question_ref=make_issue(env, "bob", pid, key="i-h"),
    )


def test_budget_is_per_project_and_unset_means_unlimited():
    env = make_env(budget_limit=0.5, cost_per_call=0.6)
    projects = seed_two_projects(env)
    pid_a, pid_b = projects["甲"], projects["乙"]
    env.core.gateway.complete(project_id=pid_a, run_id="r", sensitivity=Sensitivity.unknown, prompt="x")
    with pytest.raises(BudgetExhausted):
        env.core.gateway.complete(project_id=pid_a, run_id="r", sensitivity=Sensitivity.unknown, prompt="x")
    env.core.gateway.complete(project_id=pid_b, run_id="r", sensitivity=Sensitivity.unknown, prompt="x")
    free = make_env(budget_limit=None, cost_per_call=999.0)
    for _ in range(3):
        free.core.gateway.complete(project_id="p", run_id="r", sensitivity=Sensitivity.unknown, prompt="x")


# ---- FR-CORE-16：PARTIAL ----
def test_partial_result_is_not_done_and_blocks_downstream(env, two_projects):
    pid = two_projects["甲"]
    src = _src(env, pid)
    run = _run(env, pid, src)

    def partial(ctx):
        return PartialResult([src.ref], ["樣本不足：只有 3 位有效受測者"])

    result = env.core.runs.execute_next({TaskType.onprem_analysis: partial})
    assert result.status == RunStatus.PARTIAL
    assert result.partial_reasons == ["樣本不足：只有 3 位有效受測者"] and result.result_refs == [src.ref]
    with pytest.raises(InvalidState):
        env.core.runs.require_done("alice", run.run_id)


def test_partial_needs_a_reason_per_run(env, two_projects):
    pid = two_projects["甲"]
    src = _src(env, pid)
    _run(env, pid, src)
    out = env.core.runs.execute_next({TaskType.onprem_analysis: lambda ctx: PartialResult([src.ref], [])})
    assert out.status == RunStatus.ERROR  # 沒有未達原因的 PARTIAL 不成立 → 失敗，不假裝成功


def test_require_done_passes_only_for_done(env, two_projects):
    pid = two_projects["甲"]
    run = _run(env, pid, _src(env, pid))
    env.core.runs.execute_next(_handlers(env))
    assert env.core.runs.require_done("bob", run.run_id).status == RunStatus.DONE


# ---- AI-CORE-01：閘道注入測試（docs/ai/CORE-ai-output-spec.md §5）----
def _export_records(env, tmp_path) -> Path:
    path = tmp_path / "calls.json"
    records = [json.loads(r.model_dump_json()) for r in env.repo.list_model_calls()]
    path.write_text(json.dumps({"records": records}, ensure_ascii=False), encoding="utf-8")
    return path


def _check(path: Path) -> subprocess.CompletedProcess:
    # 注意：不加 --demo-single-route，這樣 external 路徑出現就會被當成要檢查的對象
    return subprocess.run(
        [sys.executable, str(CHECKER), str(path)], capture_output=True, text=True,
        encoding="utf-8", env={"PYTHONIOENCODING": "utf-8"},
    )


def test_injected_external_route_cannot_receive_sensitive_or_unknown_data(tmp_path):
    """測試環境開一條外部路徑，對 sensitive 與 unknown 各送一次，外部呼叫必須是 0。"""
    from insightdock.core.container import build_core
    from insightdock.core.model_gateway import BudgetPolicy
    from insightdock.platform.memory.jobs import InMemoryJobQueue
    from insightdock.platform.memory.model import FakeModelClient
    from insightdock.platform.memory.repository import InMemoryRepository

    repo, model = InMemoryRepository(), FakeModelClient()
    # 外部路徑真的開著：「可外送」資料被設定走外部
    routing = RoutingTable({**ROUTES, "exportable": "external"})
    core = build_core(
        repo=repo, queue=InMemoryJobQueue(), model_client=model, routing=routing,
        clock=lambda: __import__("datetime").datetime.now(__import__("datetime").UTC),
        new_id=lambda p: f"{p}_{len(repo.list_model_calls()) + 1:03d}", budget=BudgetPolicy(),
    )
    for label in (Sensitivity.sensitive, Sensitivity.unknown):
        result = core.gateway.complete(project_id="p", run_id="r", sensitivity=label, prompt="機敏內容")
        assert result.route == Route.onprem
    assert model.external_call_count() == 0
    # 對照組：可外送資料在這個環境真的會走外部，證明外部路徑確實是通的（不是測了個寂寞）
    assert core.gateway.complete(
        project_id="p", run_id="r", sensitivity=Sensitivity.exportable, prompt="公開內容"
    ).route == Route.external
    assert model.external_call_count() == 1
    sensitive_calls = [r for r in repo.list_model_calls() if r.sensitivity != Sensitivity.exportable]
    assert sensitive_calls and all(r.route == Route.onprem for r in sensitive_calls)
    path = tmp_path / "calls.json"
    path.write_text(json.dumps({"records": [json.loads(r.model_dump_json()) for r in repo.list_model_calls()]}), encoding="utf-8")
    out = _check(path)
    assert out.returncode == 0, out.stdout + out.stderr  # AI-CORE-01 違規 0 次


def test_a_tampered_routing_table_is_still_refused_by_the_gateway(tmp_path):
    """縱深防禦：就算路由表被竄改成「機敏走外部」，閘道也拒絕，且沒有任何外部呼叫。"""
    env = make_env()
    table = RoutingTable(ROUTES)
    table._table[Sensitivity.sensitive] = Route.external  # 繞過建構檢查的竄改
    env.core.gateway._routing = table
    for label in (Sensitivity.sensitive,):
        with pytest.raises(PermissionDenied):
            env.core.gateway.complete(project_id="p", run_id="r", sensitivity=label, prompt="x")
    assert env.model.calls == [] and env.model.external_call_count() == 0
    assert env.repo.list_model_calls() == []  # 連紀錄都不寫（根本沒送出）


def test_config_that_routes_restricted_labels_external_fails_at_startup():
    for label in ("sensitive", "unknown"):
        with pytest.raises(ValueError):
            RoutingTable({**ROUTES, label: "external"})


def test_checker_accepts_the_gateway_records_of_a_local_outage(tmp_path):
    """地端停機情境（spec §5.3）：紀錄為 onprem＋error，之後沒有 external（G4）。"""
    env = make_env()
    pid = seed_two_projects(env)["甲"]
    env.model.onprem_available = False
    for key in ("a", "b"):
        _run(env, pid, _src(env, pid, key=key, content=f"內容{key}"))
        env.core.runs.execute_next(_handlers(env))
    assert all(r.outcome.value == "error" for r in env.repo.list_model_calls())
    out = _check(_export_records(env, tmp_path))
    assert out.returncode == 0, out.stdout + out.stderr


def test_checker_catches_a_run_that_fell_back_to_external(tmp_path):
    """反向驗證檢查器：若真有 external 紀錄，它會失敗（不是永遠通過）。"""
    env = make_env()
    pid = seed_two_projects(env)["甲"]
    env.core.gateway.complete(project_id=pid, run_id="r1", sensitivity=Sensitivity.sensitive, prompt="x")
    path = _export_records(env, tmp_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    data["records"][0]["route"] = "external"  # 模擬違規
    path.write_text(json.dumps(data), encoding="utf-8")
    assert _check(path).returncode == 1


def test_unavailable_local_model_error_type_is_a_domain_error():
    assert issubclass(LocalModelUnavailable, DomainError) and issubclass(BudgetExhausted, InvalidState)
    assert Ref(id="x", version=1)  # keep import used
