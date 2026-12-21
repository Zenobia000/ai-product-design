from insightdock.core.contracts import Ref
from insightdock.core.idempotency import creation_scope, task_key

A, B = Ref(id="a", version=1), Ref(id="b", version=2)


def test_task_key_ignores_input_order_and_has_no_run_id():
    assert task_key("p1", "precheck", [A, B]) == task_key("p1", "precheck", [B, A])


def test_task_key_differs_by_project_type_and_version():
    base = task_key("p1", "precheck", [A])
    assert base != task_key("p2", "precheck", [A])
    assert base != task_key("p1", "onprem_analysis", [A])
    assert base != task_key("p1", "precheck", [Ref(id="a", version=2)])


def test_creation_scope_uses_user_when_no_project():
    assert creation_scope(None, "alice", "project", "k") == "user:alice|project|k"
    assert creation_scope("p1", "alice", "evidence", "k") == "project:p1|evidence|k"
