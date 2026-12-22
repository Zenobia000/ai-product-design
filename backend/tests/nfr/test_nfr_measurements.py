"""NFR-CORE 量測（SRS 00-CORE §5、G4）：每項實際量一次，門檻與結果印出來，數字記在
docs/06_api/CORE-nfr-measurements.md。門檻 2 秒、2 人、20 筆是暫定（PRD §4.5，待確認）。

用 `pytest tests/nfr -s` 可以看到量測數字。PostgreSQL 的項目需要 TEST_DATABASE_URL。
"""

import json
import statistics
import threading
import time

import pytest
from fastapi.testclient import TestClient

from insightdock.core.contracts import Sensitivity, TaskType

from ..conftest import make_env, seed_two_projects
from ..support import make_human_evidence, make_issue, make_round, onprem_analysis_handler

P95_LIMIT_SECONDS = 2.0  # 暫定（PRD §4.5 待確認）
EVIDENCE_COUNT = 20  # 暫定
MEMBERS = 2  # 暫定


def h(user, **extra):
    return {"X-Demo-User": user, **extra}


def _new_app(monkeypatch, pg_url=None):
    """用 main.create_app 起一份含種子的 app：記憶體，或指到測試資料庫。"""
    from insightdock import main

    if pg_url:
        monkeypatch.setenv("DATABASE_URL", pg_url)
    else:
        monkeypatch.delenv("DATABASE_URL", raising=False)
    return main.create_app()


def _ids(client):
    items = client.get("/api/v1/projects", headers=h("alice")).json()["items"]
    pid = next(p["id"] for p in items if p["name"].startswith("專案丙"))
    rnd = client.get(f"/api/v1/projects/{pid}/rounds", headers=h("alice")).json()["items"][0]
    proto = client.get(f"/api/v1/projects/{pid}/prototype-versions", headers=h("alice")).json()["items"][0]
    return pid, rnd, proto


# ---- NFR-CORE-01：專案隔離 ----
def _isolation_matrix(client, pid, rnd, proto):
    """(說明, 類別, 呼叫) —— 對同一份資料的讀取、修改、匯出，各用有效的請求內容。"""
    base = f"/api/v1/projects/{pid}"
    ref = {"id": proto["id"], "version": proto["version"]}
    key = {"n": 0}

    def k():
        key["n"] += 1
        return {"Idempotency-Key": f"nfr-{key['n']}-{time.perf_counter_ns()}"}

    def call(method, path, user, body=None, headers=None):
        return client.request(method, path, headers={**h(user), **(headers or {})}, json=body)

    return [
        ("讀：物件", "read", lambda u: call("GET", f"{base}/objects/{proto['id']}", u)),
        ("讀：原型版本列表", "read", lambda u: call("GET", f"{base}/prototype-versions", u)),
        ("讀：原型所有版本", "read", lambda u: call("GET", f"{base}/prototype-versions/{proto['id']}/versions", u)),
        ("讀：輪次列表", "read", lambda u: call("GET", f"{base}/rounds", u)),
        ("讀：決策列表", "read", lambda u: call("GET", f"{base}/decisions", u)),
        ("讀：操作紀錄", "read", lambda u: call("GET", f"{base}/audit-records", u)),
        ("讀：撤回紀錄", "read", lambda u: call("GET", f"{base}/retractions", u)),
        ("讀：測試計畫列表", "read", lambda u: call("GET", f"{base}/test-plans", u)),
        ("讀：候選問題列表", "read", lambda u: call("GET", f"{base}/issues", u)),
        ("讀：證據列表", "read", lambda u: call("GET", f"{base}/evidence", u)),
        ("修：建立原型版本", "write", lambda u: call("POST", f"{base}/objects", u, {"kind": "prototype_version", "fields": {"label": "x", "url": "u"}}, k())),
        ("修：建立輪次", "write", lambda u: call("POST", f"{base}/rounds", u, {"round_no": 90 + key["n"], "test_plan_ref": rnd["test_plan_ref"]}, k())),
        ("修：記決策", "write", lambda u: call("POST", f"{base}/decisions", u, {"decision_type": "approval", "target_ref": ref, "outcome": "approved"}, k())),
        ("修：送出任務", "write", lambda u: call("POST", f"{base}/runs", u, {"task_type": "precheck", "input_refs": [ref]})),
        ("修：撤回證據", "write", lambda u: call("POST", f"{base}/retractions", u, {"evidence_ref": ref})),
        ("匯出", "export", lambda u: call("POST", f"{base}/exports", u, {"target_ref": ref, "format": "csv"}, k())),
    ]


def test_nfr01_outsider_has_zero_successes_and_members_can_work(monkeypatch):
    client = TestClient(_new_app(monkeypatch))
    pid, rnd, proto = _ids(client)
    matrix = _isolation_matrix(client, pid, rnd, proto)
    outsider_ok = [(name, c.status_code) for name, cat, f in matrix for c in [f("carol")] if c.status_code < 300]
    assert outsider_ok == [], f"他案成員不應有任何成功：{outsider_ok}"
    by_category: dict[str, list[int]] = {}
    for _name, cat, f in matrix:
        by_category.setdefault(cat, []).append(f("alice").status_code)
    member_ok = {cat: sum(1 for s in codes if s < 300) for cat, codes in by_category.items()}
    assert member_ok["read"] >= 8 and member_ok["export"] == 1 and member_ok["write"] >= 3
    # 被拒絕的請求沒有造成任何資料變更：他案的建立／記決策都沒有留下東西
    assert len(client.get(f"/api/v1/projects/{pid}/decisions", headers=h("alice")).json()["items"]) <= 1
    print(f"\n[NFR-CORE-01] 他案成員：{len(matrix)} 個操作，成功 0 次；專案成員：{member_ok}")


# ---- NFR-CORE-03：處理紀錄衛生 ----
def test_nfr03_no_restricted_content_in_any_record(env, two_projects, caplog):
    import logging

    caplog.set_level(logging.DEBUG)
    pid = two_projects["甲"]
    secrets = ["受訪者本名李大華", "門診病歷第 8841 號", "內部帳號 admin-77"]
    rnd, issue = make_round(env, "alice", pid), make_issue(env, "alice", pid)
    for i, text in enumerate(secrets):
        src = make_human_evidence(
            env, "alice", pid, key=f"s{i}", round_ref=rnd, question_ref=issue,
            sensitivity=Sensitivity.sensitive, content=text,
        )
        env.core.runs.create_run("alice", pid, TaskType.onprem_analysis, [src.ref])
    env.model.onprem_available = False  # 含失敗與重試情境
    handlers = {TaskType.onprem_analysis: onprem_analysis_handler(env)}
    for _ in range(3):
        env.core.runs.execute_next(handlers)
    env.core.audit.record_rejected(pid, "carol", "POST /x", "not_found", ["label"])
    dumped = json.dumps(
        {
            "calls": [c.model_dump(mode="json") for c in env.repo.list_model_calls()],
            "runs": [r.model_dump(mode="json") for r in env.repo.list_runs(pid)],
            "audit": [a.model_dump(mode="json") for a in env.core.audit.list_audit_records("alice", pid)],
            "exports": [e.model_dump(mode="json") for e in env.repo.list_exports(pid)],
            "retractions": [t.model_dump(mode="json") for t in env.repo.list_retractions(pid)],
        },
        ensure_ascii=False,
    ) + caplog.text
    leaked = [s for s in secrets if s in dumped]
    assert leaked == [], f"紀錄含受限制內容：{leaked}"
    print(f"\n[NFR-CORE-03] 檢查 呼叫紀錄 {len(env.repo.list_model_calls())} 筆、run {len(env.repo.list_runs(pid))} 筆、"
          f"操作紀錄、匯出、撤回與日誌：{len(secrets)} 段受限制內容，出現 0 次")


# ---- NFR-CORE-05：服務重啟後紀錄可查 ----
def test_nfr05_records_survive_a_restart(pg_url):
    from insightdock.core.container import build_core
    from insightdock.core.contracts import DecisionType, ExportFormat, ProjectPath, PrototypeVersion
    from insightdock.core.model_gateway import RoutingTable
    from insightdock.platform.db.jobs import PostgresJobQueue
    from insightdock.platform.db.pool import make_pool
    from insightdock.platform.db.repository import PostgresRepository
    from insightdock.platform.memory.model import FakeModelClient

    from ..conftest import ROUTES

    def boot():
        pool = make_pool(pg_url)
        counter = iter(range(10**6))
        core = build_core(
            repo=PostgresRepository(pool), queue=PostgresJobQueue(pool), model_client=FakeModelClient(),
            routing=RoutingTable(ROUTES), clock=lambda: __import__("datetime").datetime.now(__import__("datetime").UTC),
            new_id=lambda p: f"{p}_{time.time_ns()}_{next(counter)}",
        )
        return pool, core

    pool1, core1 = boot()
    PostgresRepository(pool1).truncate_all()
    project, _ = core1.projects.create_project("alice", "重啟測試", ProjectPath.zero_to_one, "nfr5")
    core1.projects.add_member("alice", project.id, "bob")
    pv, _ = core1.objects.create_v1("alice", PrototypeVersion, project.id, "pv", label="v1", url="https://demo.example/a")
    decision, _ = core1.decisions.record_decision("bob", project.id, DecisionType.approval, pv.ref, "approved", idempotency_key="d")
    export, _ = core1.exports.request_export("alice", project.id, pv.ref, ExportFormat.csv, "e")
    core1.audit.record_rejected(project.id, "carol", "GET /x", "not_found", [])
    run, _ = core1.runs.create_run("alice", project.id, TaskType.precheck, [pv.ref])
    pool1.close()  # 服務停掉

    pool2, core2 = boot()  # 服務重啟：新的連線池與新的服務實例，同一個資料庫
    try:
        assert core2.objects.get("bob", project.id, pv.id) == pv
        assert core2.decisions.approval_state("alice", project.id, pv.ref).approved
        d = core2.objects.get("alice", project.id, decision.id)
        assert (d.decided_by, d.outcome, d.target_ref) == ("bob", "approved", pv.ref)  # 操作者、版本、結果
        assert [(e.actor_id, e.outcome.value) for e in core2.exports.list_exports("alice", project.id)] == [("alice", "success")]
        entries = core2.audit.list_audit_records("alice", project.id)
        kinds = sorted(e.kind.value for e in entries)
        assert kinds == ["decision", "export", "rejected_request"]
        assert core2.runs.get_run("bob", run.run_id).status.value == "RUNNING"  # 未完成的 run 仍在
        assert export.actor_id == "alice"
        print(f"\n[NFR-CORE-05] 重啟後可查回：專案、成員、物件、決策（{d.decided_by}／{d.outcome}）、匯出、被拒紀錄、未完成的 run")
    finally:
        pool2.close()


# ---- NFR-CORE-06：效能（P95 ≤ 2 秒，暫定）----
def _percentile(values, p):
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(round(p * (len(ordered) - 1))))]


def _measure(app):
    clients = [TestClient(app) for _ in range(MEMBERS)]
    pid, rnd, proto = _ids(clients[0])
    # 單案 20 筆證據
    plan_id = rnd["test_plan_ref"]["id"]
    for i in range(EVIDENCE_COUNT):
        r = clients[i % MEMBERS].post(
            f"/api/v1/projects/{pid}/evidence", headers=h(("alice", "bob")[i % MEMBERS], **{"Idempotency-Key": f"perf-ev-{i}"}),
            json={"content": f"第 {i} 筆觀察", "question_or_task_ref": {"id": plan_id, "version": 1},
                  "round_ref": {"id": rnd["id"], "version": 1}, "consent_scope": "受測同意：研究用途",
                  "reviewer_id": "rev-A", "prototype_version_ref": {"id": proto["id"], "version": 3}},
        )
        assert r.status_code == 201, r.text
    queries = [
        ("GET", f"/api/v1/projects/{pid}/evidence", None),
        ("GET", f"/api/v1/projects/{pid}/issues", None),
        ("GET", f"/api/v1/projects/{pid}/prototype-versions", None),
        ("GET", f"/api/v1/projects/{pid}/rounds", None),
        ("GET", f"/api/v1/projects/{pid}/test-plans", None),
        ("GET", f"/api/v1/projects/{pid}/audit-records", None),
    ]
    samples: dict[str, list[float]] = {"query": [], "accept_run": []}
    lock = threading.Lock()
    ref = {"id": proto["id"], "version": proto["version"]}

    def worker(idx, user):
        for n in range(40):
            method, path, _ = queries[n % len(queries)]
            t0 = time.perf_counter()
            resp = clients[idx].request(method, path, headers=h(user))
            dt = time.perf_counter() - t0
            assert resp.status_code == 200
            with lock:
                samples["query"].append(dt)
        for n in range(5):  # 啟動任務（受理）：預檢本身未實作，量受理這一段
            t0 = time.perf_counter()
            resp = clients[idx].post(
                f"/api/v1/projects/{pid}/runs", headers=h(user),
                json={"task_type": "precheck", "input_refs": [{"id": proto["id"], "version": proto["version"] - n % 2}]},
            )
            dt = time.perf_counter() - t0
            assert resp.status_code in (200, 202), resp.text
            with lock:
                samples["accept_run"].append(dt)

    threads = [threading.Thread(target=worker, args=(i, ("alice", "bob")[i])) for i in range(MEMBERS)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    return {k: (len(v), statistics.median(v), _percentile(v, 0.95), max(v)) for k, v in samples.items()} | {"_ref": ref}


@pytest.mark.parametrize("backend", ["memory", "postgres"])
def test_nfr06_p95_within_two_seconds_with_two_members_and_twenty_evidence(backend, monkeypatch, request):
    pg_url = request.getfixturevalue("pg_url") if backend == "postgres" else None
    stats = _measure(_new_app(monkeypatch, pg_url))
    for name in ("query", "accept_run"):
        n, med, p95, worst = stats[name]
        print(f"\n[NFR-CORE-06 {backend}] {name}: n={n} 中位數={med*1000:.0f}ms P95={p95*1000:.0f}ms 最大={worst*1000:.0f}ms（門檻 {P95_LIMIT_SECONDS}s）")
        assert p95 <= P95_LIMIT_SECONDS


# ---- NFR-CORE-07：狀態透明與成本控制 ----
def test_nfr07_status_reason_and_cost_records_are_visible():
    env = make_env(budget_limit=1.0, cost_per_call=0.6)
    pid = seed_two_projects(env)["甲"]
    rnd, issue = make_round(env, "alice", pid), make_issue(env, "alice", pid)
    runs = []
    for i in range(3):
        src = make_human_evidence(env, "alice", pid, key=f"c{i}", round_ref=rnd, question_ref=issue, content=f"內容{i}")
        runs.append(env.core.runs.create_run("alice", pid, TaskType.onprem_analysis, [src.ref])[0])
    handlers = {TaskType.onprem_analysis: onprem_analysis_handler(env)}
    results = [env.core.runs.execute_next(handlers) for _ in range(3)]
    assert [r.status.value for r in results] == ["DONE", "DONE", "BLOCKED_BUDGET"]
    assert "預算" in results[2].progress  # 顯示停止原因
    calls = env.repo.list_model_calls(project_id=pid)
    assert all(c.tokens is not None and c.latency_ms is not None and c.cost is not None for c in calls)
    print(f"\n[NFR-CORE-07] 三個任務：DONE、DONE、BLOCKED_BUDGET（原因：{results[2].progress}）；"
          f"呼叫紀錄 {len(calls)} 筆含路徑／用量／耗時／成本")
