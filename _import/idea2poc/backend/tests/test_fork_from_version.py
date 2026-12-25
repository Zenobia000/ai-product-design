"""0→1 能不能從任一舊版改版（使用者的原則：每一步都能循環到滿意為止）。"""
import pytest
from fastapi.testclient import TestClient

from backend.app import db
from backend.app.iteration import fork
from backend.app.main import app
from backend.tests.test_bundle import _env  # noqa: F401

FIX = "修正：按鈕點了沒反應"


@pytest.fixture
def flow(monkeypatch):
    """記下每次修正時，流程交給 Dev 的是哪一版。"""
    from backend.app import registry
    from backend.app.fakes import dev
    seen, real = [], dev.run

    def run(state):
        seen.append((state.get("task"), (state.get("poc_build") or {}).get("version")))
        return real(state)
    monkeypatch.setitem(registry.FAKES, "dev", run)
    with TestClient(app) as c:
        pid = c.post("/api/projects?wait=true", json={"idea": "x", "options": {"fake_rejections": 0, "fake_triage": "fix", "fake_triage_targets": ["dev"]}}).json()["id"]
        for t in ("a", "b"):
            s = c.post(f"/api/projects/{pid}/messages?wait=true", json={"content": t}).json()
        while s["pending_checkpoint"]["kind"] != "trial":
            cp = s["pending_checkpoint"]
            s = c.post(f"/api/projects/{pid}/checkpoints/{cp['id']}/decision?wait=true", json={"option_ids": [cp["options"][0]["id"]]}).json()
        yield c, pid, seen


def change(c, pid, text):
    s = c.get(f"/api/projects/{pid}").json()
    s = c.post(f"/api/projects/{pid}/checkpoints/{s['pending_checkpoint']['id']}/decision?wait=true",
               json={"option_ids": ["revise"], "text": text}).json()
    assert s["status"] == "waiting" and s["pending_checkpoint"]["kind"] == "trial", s
    return s["pending_checkpoint"]["context"]["poc_version"]


def test_any_earlier_version_can_be_the_starting_point(flow):
    c, pid, seen = flow
    orch = app.state.orch
    assert [change(c, pid, f"{FIX}{i}") for i in (1, 2)] == [2, 3]
    assert sorted(fork.bases(pid, orch)) == [1, 2, 3]
    calls, made = len(seen), len(db.list_tasks(pid))
    assert fork.start_from(pid, 1, orch)["context"]["poc_version"] == 1
    assert len(seen) == calls and len(db.list_tasks(pid)) == made              # 只是換起點，不跑任何 Agent
    assert change(c, pid, FIX + "甲") == 4 and seen[-1][1] == 1                 # v1 → v4
    assert fork.start_from(pid, 3, orch)["context"]["poc_version"] == 3
    assert change(c, pid, FIX + "乙") == 5 and seen[-1][1] == 3                 # 退回 v3 → v5
    assert fork.start_from(pid, 4, orch)["context"]["poc_version"] == 4        # 契約擔心回不去的情況
    assert change(c, pid, FIX + "丙") == 6 and seen[-1][1] == 4
    assert not any(a["stale"] for a in db.list_artifact_rows(pid) if a["type"] == "poc_build")
    s = c.get(f"/api/projects/{pid}").json()
    s = c.post(f"/api/projects/{pid}/checkpoints/{s['pending_checkpoint']['id']}/decision?wait=true", json={"option_ids": ["accept"]}).json()
    assert s["status"] == "delivered"


def test_a_failed_switch_leaves_the_project_where_it_was(flow, monkeypatch):
    c, pid, _ = flow
    change(c, pid, FIX)
    before = c.get(f"/api/projects/{pid}").json()["pending_checkpoint"]["id"]
    with monkeypatch.context() as m:
        m.setattr(app.state.orch.graph, "invoke", lambda *a, **k: (_ for _ in ()).throw(RuntimeError("斷了")))
        with pytest.raises(fork.CannotFork):
            fork.start_from(pid, 1, app.state.orch)
    s = c.get(f"/api/projects/{pid}").json()
    assert s["status"] == "waiting" and s["pending_checkpoint"]["id"] == before
    assert change(c, pid, FIX + "再") == 3


@pytest.mark.parametrize("path,want", [("/data/versions/p/v1", "v1"), ("C:\\x\\p\\v2\\", "v2"), ("", "v3"), ("/data/versions/p/v9", "v3"), ("poc-runtime/builds/demo", "v3")])
def test_the_builder_starts_from_the_version_the_flow_is_at(path, want):
    from backend.agents.dev import agent

    class Store:
        def list_versions(self, pid):
            return ["v1", "v2", "v3"]
    assert agent._current_version({"poc_build": {"source_path": path}}, Store(), "p") == want
