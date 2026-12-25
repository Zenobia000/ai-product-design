"""按「撤回決定」退到 v1 之後：底稿、畫面、目前版本與成果包都是 v1；v2、v3 仍可看。"""
import io
import sys
import zipfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import bundle, registry
from backend.app.main import app
from backend.tests.test_bundle import _env  # noqa: F401

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "poc-runtime"))
from pocrt import versions  # noqa: E402

from backend.agents.dev import agent  # noqa: E402

FIX = "按鈕點了沒反應"


@pytest.fixture
def flow(monkeypatch):
    """流程用假 AI；做原型用真的 Dev Agent 挑底稿，只是不真的建置：每一版的頁面內容寫上它是從哪一版改來的。"""
    bases, store = [], versions.VersionStore(bundle.versions_dir())

    def build(spec, project_id, base_version=None, prev_version=None, **kw):
        info = store.create(project_id, copy_from=base_version)
        old = (info.path / "src/history.js").read_text("utf-8") if base_version else ""
        store.write_file(info, "src/history.js", f"{old}/{info.version}")
        store.write_meta(info, {"fix_patch_files": ["src/history.js"], "fix_summary": "改了頁面"} if base_version else {})
        bases.append((info.version, base_version))
        return {"status": "success", "build_log": "", "known_limitations": [], "features_implemented": ["預約"], "source_path": str(info.path),
                "preview_url": f"{bundle.preview_base()}/preview/{project_id}/{info.version}/"}
    monkeypatch.setattr(agent, "VersionStore", lambda: store)
    monkeypatch.setattr(agent, "build_poc", build)
    monkeypatch.setitem(registry.FAKES, "dev", agent.run)
    with TestClient(app) as c:
        pid = c.post("/api/projects?wait=true", json={"idea": "x", "options": {"fake_rejections": 0, "fake_triage": "fix", "fake_triage_targets": ["dev"]}}).json()["id"]
        for t in ("a", "b"):
            s = c.post(f"/api/projects/{pid}/messages?wait=true", json={"content": t}).json()
        while s["pending_checkpoint"]["kind"] != "trial":
            s = answer(c, pid, [s["pending_checkpoint"]["options"][0]["id"]])
        yield c, pid, bases


def answer(c, pid, ids, text=""):
    cp = c.get(f"/api/projects/{pid}").json()["pending_checkpoint"]
    return c.post(f"/api/projects/{pid}/checkpoints/{cp['id']}/decision?wait=true", json={"option_ids": ids, "text": text}).json()


def shown(c, pid):
    """使用者看到的版本：關卡、目前版本、成果包裡的檔案。"""
    ctx = (c.get(f"/api/projects/{pid}").json()["pending_checkpoint"] or {}).get("context") or {}
    z = zipfile.ZipFile(io.BytesIO(c.get(f"/api/projects/{pid}/deliverable.zip").content))
    page = next(z.read(n).decode() for n in z.namelist() if n.endswith("poc/src/history.js"))
    now = c.get(f"/api/projects/{pid}/flow").json()["current_version"]
    assert c.get(f"/api/projects/{pid}/full").json()["artifacts"]["poc_build"]["version"] == c.get(f"/api/projects/{pid}/artifacts/poc_build").json()["version"] == now
    return ctx.get("poc_version"), c.get(f"/api/projects/{pid}/flow").json()["current_version"], page


def test_after_going_back_to_v1_everything_is_v1(flow):
    c, pid, bases = flow
    for i in (1, 2):
        s = answer(c, pid, ["revise"], f"{FIX}{i}")
    assert s["pending_checkpoint"]["context"]["poc_version"] == 3 and bases == [("v1", None), ("v2", "v1"), ("v3", "v2")]
    assert shown(c, pid) == (3, 3, "/v1/v2/v3")
    first = next(x for x in c.get(f"/api/projects/{pid}/checkpoints").json() if x["kind"] == "trial")
    s = c.post(f"/api/projects/{pid}/checkpoints/{first['id']}/reopen?wait=true", json={"acknowledge_cost": True}).json()
    assert s["pending_checkpoint"]["context"]["preview_url"].endswith("/v1/")
    assert shown(c, pid) == (1, 1, "/v1")
    listed = {v["version"]: v for v in c.get(f"/api/projects/{pid}/versions").json()}
    assert {n: v["stale"] for n, v in listed.items()} == {1: False, 2: True, 3: True} and all(v["preview_url"].endswith(f"/v{n}/") for n, v in listed.items())

    answer(c, pid, ["revise"], FIX)
    assert bases[-1] == ("v4", "v1") and shown(c, pid) == (4, 4, "/v1/v4")            # 沒有混進 v2、v3 的修改
    store = versions.VersionStore(bundle.versions_dir())
    assert (store.get(pid, "v3").path / "src/history.js").read_text("utf-8") == "/v1/v2/v3"


def test_accepting_v1_after_going_back_delivers_v1(flow):
    c, pid, _ = flow
    answer(c, pid, ["revise"], FIX)
    first = next(x for x in c.get(f"/api/projects/{pid}/checkpoints").json() if x["kind"] == "trial")
    c.post(f"/api/projects/{pid}/checkpoints/{first['id']}/reopen?wait=true", json={"acknowledge_cost": True})
    assert answer(c, pid, ["accept"])["status"] == "delivered"
    assert shown(c, pid) == (None, 1, "/v1")


@pytest.mark.parametrize("path,want", [("/data/versions/p/v1", "v1"), ("C:\\x\\p\\v2\\", "v2"), ("", "v3"), ("/data/versions/p/v9", "v3"), ("poc-runtime/builds/demo", "v3")])
def test_the_builder_starts_from_the_version_the_flow_is_at(path, want):
    class Store:
        def list_versions(self, pid):
            return ["v1", "v2", "v3"]
    assert agent._current_version({"poc_build": {"source_path": path}}, Store(), "p") == want
