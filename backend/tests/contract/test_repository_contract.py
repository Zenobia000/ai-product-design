"""Repository 契約測試：記憶體版與 PostgreSQL 版跑同一組。

PostgreSQL 版需要 TEST_DATABASE_URL（docker compose 的 db）；沒有時只跳過 postgres 參數，
記憶體版照跑。並行案例在 PostgreSQL 上是真的多連線並行，驗唯一約束是否由資料庫裁決。
"""

from __future__ import annotations

import threading
from datetime import UTC, datetime, timedelta

import pytest

from insightdock.core.contracts import (
    CallOutcome,
    ExportFormat,
    ExportOutcome,
    ExportRecord,
    ModelCallRecord,
    ProjectMember,
    PrototypeVersion,
    Ref,
    RetractionRecord,
    Round,
    Route,
    Run,
    RunStatus,
    Sensitivity,
    TaskType,
)
from insightdock.core.errors import ValidationFailed, VersionConflict
from insightdock.platform.memory.jobs import InMemoryJobQueue
from insightdock.platform.memory.repository import InMemoryRepository

T0 = datetime(2026, 12, 21, 9, 0, tzinfo=UTC)


@pytest.fixture(params=["memory", "postgres"])
def backend(request):
    if request.param == "memory":
        return InMemoryRepository(), InMemoryJobQueue()
    pool = request.getfixturevalue("pg_pool")
    from insightdock.platform.db.jobs import PostgresJobQueue
    from insightdock.platform.db.repository import PostgresRepository

    repo = PostgresRepository(pool)
    repo.truncate_all()
    return repo, PostgresJobQueue(pool)


@pytest.fixture
def repo(backend):
    return backend[0]


@pytest.fixture
def queue(backend):
    return backend[1]


def proto(obj_id="pv1", version=1, project="p1", url="https://demo.example/a"):
    prev = version - 1 if version > 1 else None
    return PrototypeVersion(
        id=obj_id, version=version, prev_version=prev, project_id=project, created_by="alice",
        created_at=T0 + timedelta(seconds=version), label="v", url=url,
    )


def rnd(obj_id, no, project="p1"):
    return Round(
        id=obj_id, version=1, project_id=project, created_by="alice", created_at=T0, round_no=no
    )


def run(run_id="r1", project="p1", key="k", task=TaskType.precheck, at=0):
    return Run(
        run_id=run_id, project_id=project, task_type=task, input_refs=[Ref(id="x", version=1)],
        idempotency_key=key, progress="已受理", created_at=T0 + timedelta(seconds=at),
        updated_at=T0 + timedelta(seconds=at),
    )


def concurrently(n, fn):
    out, errors = [], []

    def go():
        try:
            out.append(fn())
        except Exception as exc:  # noqa: BLE001  收集給斷言看
            errors.append(exc)

    threads = [threading.Thread(target=go) for _ in range(n)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    return out, errors


# ---- 成員 ----
def test_members(repo):
    repo.add_member(ProjectMember(project_id="p1", user_id="alice"))
    repo.add_member(ProjectMember(project_id="p2", user_id="alice"))
    repo.add_member(ProjectMember(project_id="p1", user_id="alice", role="PM"))  # 重複＝更新
    assert repo.get_member("p1", "alice").role == "PM"
    assert repo.get_member("p1", "bob") is None
    assert sorted(repo.project_ids_of("alice")) == ["p1", "p2"]
    assert repo.project_ids_of("nobody") == []


# ---- 版本化物件 ----
def test_append_get_and_versions(repo):
    repo.append_version(proto(version=1))
    repo.append_version(proto(version=2, url="https://demo.example/b"))
    assert repo.get("p1", "pv1").version == 2  # 缺 version 取最新
    assert repo.get("p1", "pv1", 1).url == "https://demo.example/a"
    assert repo.get("p1", "pv1", 3) is None
    assert repo.get("other-project", "pv1") is None  # 隔離：他案取不到
    assert [o.version for o in repo.list_versions("p1", "pv1")] == [2, 1]
    assert repo.list_versions("other-project", "pv1") == []


def test_same_id_and_version_conflicts_and_keeps_the_first(repo):
    repo.append_version(proto(url="https://demo.example/a"))
    with pytest.raises(VersionConflict):
        repo.append_version(proto(url="https://demo.example/other"))
    assert repo.get("p1", "pv1", 1).url == "https://demo.example/a"


def test_stored_objects_round_trip_to_the_same_contract_type(repo):
    original = proto()
    repo.append_version(original)
    assert repo.get("p1", "pv1", 1) == original


def test_list_latest_one_per_object_and_filters_kind(repo):
    repo.append_version(proto("a", 1))
    repo.append_version(proto("a", 2))
    repo.append_version(proto("b", 1))
    repo.append_version(rnd("r", 1))
    latest = {o.id: o.version for o in repo.list_latest("p1", "prototype_version")}
    assert latest == {"a": 2, "b": 1}
    assert {o.id for o in repo.list_latest("p1")} == {"a", "b", "r"}
    assert repo.list_latest("p2") == []


def test_round_numbers_are_unique_per_project(repo):
    repo.append_version(rnd("r1", 1))
    with pytest.raises(ValidationFailed) as exc:
        repo.append_version(rnd("r2", 1))
    assert exc.value.param == ["round_no"]
    repo.append_version(rnd("r3", 2))
    repo.append_version(rnd("r4", 1, project="p2"))  # 他案可以同號


def test_failed_round_insert_leaves_no_creation_record(repo):
    repo.append_version(rnd("r1", 1))
    with pytest.raises(ValidationFailed):
        repo.create_once("project:p1|round|k", "h", lambda: rnd("r2", 1))
    assert repo.find_created("project:p1|round|k") is None  # 失敗不留鍵，之後可以換號重試
    obj, reused = repo.create_once("project:p1|round|k", "h", lambda: rnd("r2", 2))
    assert (obj.id, reused) == ("r2", False)


# ---- 建立層 ----
def test_create_once_returns_existing_for_same_hash_and_conflicts_otherwise(repo):
    a, r1 = repo.create_once("project:p1|prototype_version|k", "h1", lambda: proto("pvA"))
    b, r2 = repo.create_once("project:p1|prototype_version|k", "h1", lambda: proto("pvB"))
    assert (r1, r2, a.id, b.id) == (False, True, "pvA", "pvA")
    with pytest.raises(VersionConflict):
        repo.create_once("project:p1|prototype_version|k", "h2", lambda: proto("pvC"))
    assert repo.get("p1", "pvB") is None and repo.get("p1", "pvC") is None
    assert repo.find_created("project:p1|prototype_version|k").id == "pvA"
    assert repo.find_created("project:p1|prototype_version|missing") is None


def test_concurrent_create_once_stores_exactly_one(repo):
    counter = iter(range(1000))
    lock = threading.Lock()

    def make():
        with lock:
            n = next(counter)
        return proto(f"pv{n}")

    out, errors = concurrently(8, lambda: repo.create_once("project:p1|pv|dup", "h", make))
    assert not errors
    assert len({o.id for o, _ in out}) == 1
    assert sum(1 for _, reused in out if not reused) == 1
    assert len(repo.list_latest("p1", "prototype_version")) == 1


# ---- run（任務層）----
def test_create_run_once_reuses_by_project_and_key(repo):
    a, r1 = repo.create_run_once("p1", "k", lambda: run("r1"))
    b, r2 = repo.create_run_once("p1", "k", lambda: run("r2"))
    c, r3 = repo.create_run_once("p2", "k", lambda: run("r3", project="p2"))  # 他案同鍵不衝突
    assert (r1, r2, r3) == (False, True, False) and a.run_id == b.run_id == "r1"
    assert c.run_id == "r3"


def test_concurrent_create_run_once_makes_one_run(repo):
    counter = iter(range(1000))
    lock = threading.Lock()

    def make():
        with lock:
            return run(f"run{next(counter)}")

    out, errors = concurrently(8, lambda: repo.create_run_once("p1", "k", make))
    assert not errors
    assert len({r.run_id for r, _ in out}) == 1 and sum(1 for _, x in out if not x) == 1
    assert len(repo.list_runs("p1")) == 1


def test_save_get_and_list_runs(repo):
    repo.create_run_once("p1", "k1", lambda: run("r1", key="k1", at=1))
    repo.create_run_once("p1", "k2", lambda: run("r2", key="k2", task=TaskType.onprem_analysis, at=2))
    saved = repo.get_run("r1").model_copy(update={"progress": "執行中"})
    repo.save_run(saved)
    assert repo.get_run("r1").progress == "執行中"
    assert repo.get_run("missing") is None
    assert [r.run_id for r in repo.list_runs("p1")] == ["r1", "r2"]
    assert [r.run_id for r in repo.list_runs("p1", TaskType.onprem_analysis)] == ["r2"]
    assert repo.list_runs("p2") == []


def test_list_running_runs_only_returns_running_ones_across_projects(repo):
    repo.create_run_once("p1", "k1", lambda: run("r1", key="k1"))
    repo.create_run_once("p2", "k2", lambda: run("r2", project="p2", key="k2"))
    repo.create_run_once("p1", "k3", lambda: run("r3", key="k3"))
    done = repo.get_run("r3").model_copy(update={"status": RunStatus.DONE, "result_refs": [Ref(id="x", version=1)]})
    repo.save_run(done)
    assert sorted(r.run_id for r in repo.list_running_runs()) == ["r1", "r2"]


# ---- 匯出紀錄 ----
def _export(actor, key, outcome=ExportOutcome.success, at=0):
    return ExportRecord(
        project_id="p1", target_ref=Ref(id="x", version=1), format=ExportFormat.csv,
        outcome=outcome, actor_id=actor, at=T0 + timedelta(seconds=at), idempotency_key=key,
    )


def test_add_export_once_is_scoped_hashed_and_lists_in_time_order(repo):
    a, r1 = repo.add_export_once("p1", "p1|alice|e1", "h", lambda: _export("alice", "e1", at=1))
    b, r2 = repo.add_export_once("p1", "p1|alice|e1", "h", lambda: _export("alice", "e1", at=9))
    # 不同操作者用同一把鍵＝不同 scope，互不影響（H1：不會拿到別人的紀錄）
    c, r3 = repo.add_export_once(
        "p1", "p1|carol|e1", "h", lambda: _export("carol", "e1", ExportOutcome.denied, at=2)
    )
    assert (r1, r2, r3) == (False, True, False)
    assert b.at == a.at and c.actor_id == "carol"
    with pytest.raises(VersionConflict):  # 同 scope 不同內容
        repo.add_export_once("p1", "p1|alice|e1", "other-hash", lambda: _export("alice", "e1"))
    assert [(r.actor_id, r.outcome.value) for r in repo.list_exports("p1")] == [
        ("alice", "success"), ("carol", "denied"),
    ]
    assert repo.list_exports("p2") == []


# ---- 撤回紀錄 ----
def _retraction(actor="alice", at=0, affected=()):
    return RetractionRecord(
        project_id="p1", evidence_ref=Ref(id="ev1", version=1), affected_refs=list(affected),
        actor_id=actor, at=T0 + timedelta(seconds=at),
    )


def test_retraction_is_one_per_evidence_and_listed_in_time_order(repo):
    a, r1 = repo.add_retraction_once("p1", "ev1", lambda: _retraction("alice", 1, [Ref(id="i", version=2)]))
    b, r2 = repo.add_retraction_once("p1", "ev1", lambda: _retraction("bob", 9))
    repo.add_retraction_once("p1", "ev2", lambda: _retraction("carol", 2))
    assert (r1, r2) == (False, True) and b == a and b.actor_id == "alice"
    assert [r.actor_id for r in repo.list_retractions("p1")] == ["alice", "carol"]
    assert repo.list_retractions("p2") == []
    assert repo.add_retraction_once("p2", "ev1", lambda: _retraction("dave"))[1] is False  # 他案同 id 不衝突


def test_concurrent_retractions_of_the_same_evidence_store_one(repo):
    out, errors = concurrently(8, lambda: repo.add_retraction_once("p1", "ev1", lambda: _retraction()))
    assert not errors and sum(1 for _, reused in out if not reused) == 1
    assert len(repo.list_retractions("p1")) == 1


def test_a_round_keeps_its_number_across_state_versions(repo):
    """輪次的狀態版本（同號 v2）不是重號；不同輪次同號才是。"""
    repo.append_version(rnd("r1", 1))
    v2 = Round(
        id="r1", version=2, prev_version=1, project_id="p1", created_by="module:core", created_at=T0,
        round_no=1, review_flag="pending_review",
    )
    repo.append_version(v2)
    with pytest.raises(ValidationFailed):
        repo.append_version(rnd("r2", 1))


# ---- 模型呼叫紀錄 ----
def _call(call_id, run_id="r1", project="p1", at=0):
    return ModelCallRecord(
        call_id=call_id, run_id=run_id, project_id=project, called_at=T0 + timedelta(seconds=at),
        sensitivity=Sensitivity.sensitive, route=Route.onprem, tokens=3, latency_ms=1, cost=0.0,
        outcome=CallOutcome.ok,
    )


def test_model_calls_keep_insertion_order_and_filter(repo):
    repo.add_model_call(_call("c1", at=2))
    repo.add_model_call(_call("c2", at=1))  # 呼叫時間較早但後寫入：順序依寫入
    repo.add_model_call(_call("c3", run_id="r2", project="p2"))
    assert [c.call_id for c in repo.list_model_calls(run_id="r1")] == ["c1", "c2"]
    assert [c.call_id for c in repo.list_model_calls(project_id="p2")] == ["c3"]
    assert len(repo.list_model_calls()) == 3


# ---- 任務佇列 ----
def test_queue_is_fifo_and_empty_returns_none(queue):
    assert queue.dequeue() is None
    for rid in ("r1", "r2", "r3"):
        queue.enqueue(rid)
    assert [queue.dequeue() for _ in range(4)] == ["r1", "r2", "r3", None]


def test_concurrent_workers_never_get_the_same_job(queue):
    for i in range(20):
        queue.enqueue(f"r{i}")
    out, errors = concurrently(10, lambda: [queue.dequeue() for _ in range(5)])
    got = [r for batch in out for r in batch if r]
    assert not errors and sorted(got) == sorted(f"r{i}" for i in range(20))
    assert len(set(got)) == 20


def test_pending_run_ids_tracks_the_queue(queue):
    assert queue.pending_run_ids() == set()
    queue.enqueue("r1")
    queue.enqueue("r2")
    assert queue.pending_run_ids() == {"r1", "r2"}
    queue.dequeue()
    assert queue.pending_run_ids() == {"r2"}


# ---- 被拒絕請求的紀錄 ----
def test_audit_records_keep_insertion_order_and_isolate_projects(repo):
    from insightdock.core.contracts import AuditRecord

    def rec(project, actor, code, at):
        return AuditRecord(
            project_id=project, at=T0 + timedelta(seconds=at), actor_id=actor, operation="POST /x",
            code=code, params=["a"],
        )

    repo.add_audit(rec("p1", "alice", "validation_failed", 2))
    repo.add_audit(rec("p1", "carol", "not_found", 1))  # 時間較早但後寫入：順序依寫入
    repo.add_audit(rec("p2", "dave", "not_found", 3))
    assert [(r.actor_id, r.code) for r in repo.list_audit("p1")] == [
        ("alice", "validation_failed"), ("carol", "not_found"),
    ]
    assert [r.actor_id for r in repo.list_audit("p2")] == ["dave"]
    assert repo.list_audit("p3") == []
