"""MVP 融合契約（docs/06_api/MVP-merge-contract.md）：端點齊全、格式穩定、既有 0→1 不受影響。"""
import json
import threading
import time

import jsonschema
import pytest
from fastapi.testclient import TestClient

from backend.app import budget, db, openapi_export, phase
from backend.app.iteration import stubs as iteration_stubs
from backend.app.iteration.schemas import Proposal
from backend.app.main import app
from backend.app.testing import stubs

CONTRACT = {  # 契約第 2 節的新端點
    ("post", "/api/projects/upload"), ("post", "/api/projects/{pid}/uploads"), ("get", "/api/projects/{pid}/flow"), ("get", "/api/projects/{pid}/impact"), ("get", "/api/projects/{pid}/versions"), ("get", "/api/upload-limits"), ("post", "/api/projects/{pid}/budget"),
    *{(m, f"/api/projects/{{pid}}/testing/{p}") for m, p in [
        ("get", "personas"), ("put", "personas"), ("post", "personas/generate"), ("post", "personas/confirm"),
        ("get", "plan"), ("put", "plan"), ("post", "plan/generate"), ("post", "plan/confirm"),
        ("get", "runs"), ("post", "runs"), ("get", "runs/{rid}"), ("post", "runs/{rid}/stop"), ("post", "runs/{rid}/resume"),
        ("post", "runs/{rid}/analysis"), ("get", "runs/{rid}/report"), ("get", "runs/{rid}/evidence/{eid}.png"), ("get", "runs/{rid}/report.html")]},
    *{(m, f"/api/projects/{{pid}}/iteration/{p}") for m, p in [
        ("get", "proposals"), ("post", "proposals"), ("post", "proposals/{proposal_id}/select"), ("get", "revisions"), ("get", "revisions/{revision_id}/{name}.png"),
        ("post", "next"), ("post", "reopen"), ("get", "closing-prd"), ("put", "closing-prd"), ("post", "closing-prd/cancel")]},
}
FILE = {"name": "site.html", "data": "PGgxPmhpPC9oMT4="}
UPLOAD = {"name": "圖書館", "description": "預約座位的網站", "external_ok": True, "file": FILE}


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("IDEA2POC_AGENTS", "fake")
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "t.db"))
    monkeypatch.setenv("POC_VERSIONS_DIR", str(tmp_path / "v"))
    monkeypatch.setenv("ACCEPTANCE_OUT_DIR", str(tmp_path / "e"))
    monkeypatch.delenv("IDEA2POC_MODE", raising=False)
    with TestClient(app) as c:
        yield c


@pytest.fixture
def pid(client):
    r = client.post("/api/projects/upload", json=UPLOAD)
    assert r.status_code == 201, r.text
    return r.json()["id"]


def code(r, status=409):
    assert r.status_code == status, r.text
    return r.json()["detail"]["code"]


def prepare(c, pid):
    """手動填好並確認人設與計畫，可以開始一輪。"""
    base = f"/api/projects/{pid}/testing"
    for doc, items in (("personas", "personas"), ("plan", "tasks")):
        c.put(f"{base}/{doc}", json={"base_version": 0, items: c.get(f"{base}/{doc}?_stub=confirmed").json()[items]})
        assert c.post(f"{base}/{doc}/confirm", json={"version": 1}).status_code == 200


def finished(c, pid, rid):
    for _ in range(600):
        r = c.get(f"/api/projects/{pid}/testing/runs/{rid}").json()
        if r["ended_at"] and r["analysis"]["status"] != "running":
            return r
        time.sleep(0.05)
    pytest.fail("一輪沒有結束")


def drive(c, until=None, **options):
    s = c.post("/api/projects?wait=true", json={"idea": "x", "options": {"fake_rejections": 0, **options}}).json()
    for t in ("a", "b"):
        s = c.post(f"/api/projects/{s['id']}/messages?wait=true", json={"content": t}).json()
    while s["pending_checkpoint"] and s["pending_checkpoint"]["kind"] != until:
        cp = s["pending_checkpoint"]
        ids = {"confirm_brief": ["approve"], "trial": ["accept"]}.get(cp["kind"], [cp["options"][0]["id"]])
        s = c.post(f"/api/projects/{s['id']}/checkpoints/{cp['id']}/decision?wait=true", json={"option_ids": ids}).json()
    return s


# ---------------------------------------------------------------- OpenAPI
def test_openapi_has_every_contract_and_existing_endpoint():
    doc = openapi_export.build()
    have = {(m, p) for p, ops in doc["paths"].items() for m in ops}
    assert CONTRACT <= have, CONTRACT - have
    new = {(m, p) for m, p in have if "/testing/" in p or "/iteration/" in p}
    assert new <= CONTRACT, "多了契約沒寫的端點"
    assert {("post", "/api/projects"), ("get", "/api/projects/{pid}/events"), ("post", "/api/projects/{pid}/checkpoints/{cid}/reopen")} <= have
    ids = [op["operationId"] for ops in doc["paths"].values() for op in ops.values()]
    assert len(ids) == len(set(ids))


def test_openapi_refs_resolve_and_stub_switch_is_hidden():
    text = openapi_export.render()
    doc = json.loads(text)
    assert "_stub" not in text and "/internal" not in text

    def walk(x):
        if isinstance(x, dict):
            if isinstance(x.get("$ref"), str):
                assert x["$ref"].rsplit("/", 1)[1] in doc["components"]["schemas"], x["$ref"]
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(doc)


def test_committed_openapi_is_up_to_date():
    assert openapi_export.main(["--check"]) == 0


# ---------------------------------------------------------------- 專案與階段
def test_upload_project_has_no_discovery_stages(client, pid):
    s = client.get(f"/api/projects/{pid}").json()
    assert (s["mode"], s["phase"], s["stage"], s["stages"], s["paused"]) == ("1to100", "testing", None, [], None)
    assert [x["phase"] for x in client.get("/api/projects").json()] == ["testing"]
    assert client.get(f"/api/projects/{pid}/full").status_code == 200
    assert client.get(f"/api/projects/{pid}/export").status_code == 409
    assert client.post(f"/api/projects/{pid}/messages", json={"content": "x"}).status_code == 409


def test_upload_without_consent_creates_nothing(client, monkeypatch):
    assert code(client.post("/api/projects/upload", json={**UPLOAD, "external_ok": False})) == "external_not_allowed"
    for bad in ({"name": "a.exe"}, {"data": "不是 base64"}, {"name": "a.zip"}):
        assert code(client.post("/api/projects/upload", json={**UPLOAD, "file": {**FILE, **bad}}), 422) == "upload_bad_format"
    from backend.app import uploads
    monkeypatch.setattr(uploads, "MAX_UPLOAD_BYTES", 3)
    assert code(client.post("/api/projects/upload", json=UPLOAD), 413) == "upload_too_large"
    assert client.get("/api/upload-limits").json()["max_bytes"] == 3
    assert client.get("/api/projects").json() == []


def test_snapshots_of_both_modes_have_the_same_keys(client, pid):
    other = client.post("/api/projects", json={"idea": "x"}).json()
    assert set(other) == set(client.get(f"/api/projects/{pid}").json())


def test_discovery_project_phase_and_flow(client):
    s = drive(client, until="trial")
    f = client.get(f"/api/projects/{s['id']}/flow").json()
    assert s["phase"] == "discovery" and "generate_personas" in f["actions"] and f["last_event_id"] > 0 and f["current_version"]
    assert "prototype_not_ready" not in [b["code"] for b in f["blockers"]]
    back = client.get(f"/api/projects/{s['id']}/flow?_stub=tested").json()["back_targets"]
    assert any(b["checkpoint_id"] and b["needs_cost_ack"] for b in back)
    cp = s["pending_checkpoint"]
    s = client.post(f"/api/projects/{s['id']}/checkpoints/{cp['id']}/decision?wait=true", json={"option_ids": ["accept"]}).json()
    assert s["phase"] == "closed"


@pytest.mark.parametrize("args,kw,want", [
    (("0to1", "running"), {}, "discovery"),
    (("0to1", "waiting"), {"at_trial": True}, "discovery"),
    (("0to1", "waiting"), {"at_trial": True, "last_step": "testing"}, "testing"),
    (("0to1", "waiting"), {"at_trial": True, "last_step": "iteration"}, "iteration"),
    (("0to1", "waiting"), {"revision_open": True}, "iteration"),            # 改版途中停在 select_mvp
    (("0to1", "failed"), {"revision_open": True, "last_step": "testing"}, "iteration"),
    (("0to1", "waiting"), {"last_step": "iteration"}, "discovery"),          # 退回概念書
    (("0to1", "delivered"), {}, "closed"),
    (("1to100", "created"), {}, "testing"),
    (("1to100", "created"), {"last_step": "iteration"}, "iteration"),
    (("1to100", "created"), {"finished": True, "revision_open": True}, "closed"),
])
def test_phase_rules(args, kw, want):
    assert phase.compute(*args, **kw) == want


def test_budget_pause_then_raise_and_continue(client, monkeypatch):
    s = client.post("/api/projects?wait=true", json={"idea": "x", "options": {"budget_usd": 0.5}}).json()
    pid = s["id"]
    db.add_usage(pid, "pm", "m", cost_usd=1.0)
    s = client.post(f"/api/projects/{pid}/messages?wait=true", json={"content": "a"}).json()
    assert s["status"] == "failed" and s["paused"] == {"reason": "budget_exceeded", "limit_usd": 0.5, "spent_usd": 1.0}
    assert code(client.post(f"/api/projects/{pid}/budget", json={"limit_usd": 1.0})) == "budget_too_low"
    r = client.post(f"/api/projects/{pid}/budget", json={"limit_usd": 9}).json()
    assert r["resumed"] and r["limit_usd"] == 9
    for _ in range(100):
        s = client.get(f"/api/projects/{pid}").json()
        if s["status"] != "running":
            break
        time.sleep(0.05)
    assert s["status"] == "waiting" and s["paused"] is None
    assert budget.status(pid)["limit_usd"] == 9
    assert client.post(f"/api/projects/{pid}/budget", json={"limit_usd": 10}).json()["resumed"] is False


# ---------------------------------------------------------------- 內測
@pytest.mark.parametrize("doc", ["personas", "plan"])
@pytest.mark.parametrize("state", stubs.DOC_STATES)
def test_documents_in_every_state(client, pid, doc, state):
    d = client.get(f"/api/projects/{pid}/testing/{doc}?_stub={state}").json()
    items = d["personas" if doc == "personas" else "tasks"]
    assert bool(items) == (d["version"] > 0) and d["stale"] == bool(d["stale_reasons"]) == (state == "stale")
    assert d["status"] in ("none", "draft", "confirmed")


@pytest.mark.parametrize("doc,items", [("personas", "personas"), ("plan", "tasks")])
def test_edit_and_confirm(client, pid, doc, items):
    url = f"/api/projects/{pid}/testing/{doc}"
    if doc == "plan":
        base = f"/api/projects/{pid}/testing/personas"
        client.put(base, json={"base_version": 0, "personas": client.get(f"{base}?_stub=confirmed").json()["personas"]})
        client.post(f"{base}/confirm", json={"version": 1})
    d = client.get(f"{url}?_stub=confirmed").json()
    assert client.put(url, json={"base_version": 0, items: d[items]}).json()["version"] == 1
    r = client.put(url, json={"base_version": 1, items: d[items]})
    assert r.status_code == 200 and r.json()["status"] == "draft" and r.json()["version"] == 2
    assert code(client.put(url, json={"base_version": 7, items: d[items]})) == "version_conflict"
    assert client.put(url, json={"base_version": 1, items: d[items] * 9}).status_code == 422
    assert client.put(url, json={"base_version": 1, items: [d[items][0], d[items][0]]}).status_code == 422
    assert client.post(f"{url}/confirm", json={"version": 2}).json()["status"] == "confirmed"
    assert code(client.post(f"{url}/confirm", json={"version": 1})) == "version_conflict"
    r = client.post(f"{url}/generate", json={"note": "多一點長輩"})
    assert r.status_code == 202 and r.json()["job"]["status"] == "running"


def test_plan_rejects_full_url_and_mismatched_expected(client, pid):
    url = f"/api/projects/{pid}/testing/plan"
    task = client.get(f"{url}?_stub=draft").json()["tasks"][0]
    for bad in ({"start_path": "http://evil.test/"}, {"start_path": "//evil.test"},
                {"success_criteria": [{"id": "crt_a", "description": "x", "check": "semantic", "expected": "y"}]}):
        assert client.put(url, json={"base_version": 1, "tasks": [{**task, **bad}]}).status_code == 422


def test_demo_runs_show_every_state(client, pid):
    base = f"/api/projects/{pid}/testing/runs"
    assert client.get(base).json() == []
    assert {x["status"] for x in client.get(f"{base}?_stub=1").json()} == {"running", "paused_budget", "completed", "stopped", "failed"}
    assert code(client.get(f"{base}/run_nope"), 404) == "not_found"
    p = client.get(f"{base}/run_demo-paused").json()
    assert p["reason_code"] == "budget_exceeded" and p["ended_at"] is None
    assert [x["status"] for x in p["progress"]["personas"]] == ["finished", "finished", "interrupted", "pending", "pending", "pending"]
    assert code(client.get(f"{base}/run_demo-paused/report")) == "run_not_finished"


@pytest.mark.parametrize("rid,completeness,issues", [("run_demo-completed", "full", True), ("run_demo-stopped", "partial", True),
                                                      ("run_demo-failed", "partial", True), ("run_demo-analyzing", "full", False)])
def test_report_is_self_consistent(client, pid, rid, completeness, issues):
    r = client.get(f"/api/projects/{pid}/testing/runs/{rid}/report").json()
    assert r["completeness"] == completeness and bool(r["issues"]) == issues and r["is_synthetic"] is True
    known = {e["id"] for e in r["evidence"]}
    used = [i for x in (*r["results"], *r["issues"], *r["observations"]) for i in x["evidence_ids"]] + [g["representative_evidence_id"] for g in r["chart"]["groups"]]
    assert set(used) <= known
    acts, groups = {a["action_id"]: a for a in r["actions"]}, {g["screen_group_id"] for g in r["chart"]["groups"]}
    assert {i for x in r["issues"] for i in x["related_action_ids"]} <= set(acts)
    assert {m["screen_group_id"] for x in r["issues"] for m in x["markers"]} <= groups
    assert [a for g in r["chart"]["groups"] for a in g["click_action_ids"]] == [i for i, a in acts.items() if a["click"]]
    assert r["chart"]["totals"]["click_count"] == sum(g["click_count"] for g in r["chart"]["groups"])
    counts = {x["attempt_id"]: x["action_count"] for x in r["results"] if x["action_count"]}
    assert counts == {k: sum(a["attempt_id"] == k for a in acts.values()) for k in counts}
    img = client.get(r["evidence"][0]["image_url"])
    assert img.headers["content-type"] == "image/png" and img.content.startswith(b"\x89PNG")


# ---------------------------------------------------------------- 改版
def test_proposals_can_be_regenerated_and_reselected(client, pid):
    base = f"/api/projects/{pid}/iteration/proposals"
    assert client.post(base, json={"run_id": "run_demo-completed", "note": "保守一點"}).status_code == 202
    assert code(client.post(base, json={"run_id": "run_demo-running"})) == "run_not_finished"
    assert code(client.post(base, json={"run_id": "run_demo-completed", "base_version": 9})) == "base_version_unavailable"
    for x in ("prp_demo-a", "prp_demo-b"):
        r = client.post(f"{base}/{x}/select", json={"base_version": 1, "note": "按鈕大一點"}).json()
        assert r["proposal_id"] == x and r["status"] == "running" and r["note"] == "按鈕大一點"
    assert client.get(f"{base}?_stub=not_editable").json()["reason_code"] == "bundled_output"
    assert len(client.get(f"{base}?_stub=not_editable").json()["proposals"]) == 2
    assert {r["status"] for r in client.get(f"/api/projects/{pid}/iteration/revisions?_stub=1").json()} == \
        {"running", "needs_decision", "completed", "no_change", "paused_budget", "failed"}


def test_proposal_has_at_most_three_changes():
    p = iteration_stubs.proposals().proposals[0].model_dump()
    with pytest.raises(ValueError):
        Proposal(**{**p, "changes": p["changes"] * 4})


@pytest.mark.parametrize("body,phase_", [
    ({"action": "retest"}, "testing"), ({"action": "revise", "run_id": "run_demo-completed", "base_version": 1}, "iteration"),
    ({"action": "back", "step": "personas"}, "testing"), ({"action": "back", "step": "proposals"}, "iteration"), ({"action": "finish"}, "iteration")])
def test_next_actions(client, pid, body, phase_):
    if body["action"] == "retest":
        prepare(client, pid)
    r = client.post(f"/api/projects/{pid}/iteration/next", json=body)
    assert r.status_code == 202 and r.json()["phase"] == phase_ and (r.json()["run"] is not None) == (body["action"] == "retest")


def test_back_to_checkpoint_needs_cost_ack(client):
    s = drive(client, until="trial")
    url = f"/api/projects/{s['id']}/iteration/next"
    cp = client.get(f"/api/projects/{s['id']}/checkpoints").json()[0]["id"]
    body = {"action": "back", "step": "checkpoint", "checkpoint_id": cp}
    assert client.post(url, json=body).status_code == 422
    assert client.post(url, json={**body, "acknowledge_cost": True}).json()["phase"] == "discovery"
    assert code(client.post(url, json={**body, "checkpoint_id": "cp_x", "acknowledge_cost": True}), 404) == "not_found"


@pytest.mark.parametrize("rid,device,size", [("run_demo-completed", "desktop", (1280, 800)), ("run_demo-mobile", "mobile", (390, 844))])
def test_report_uses_the_size_of_its_run(client, pid, rid, device, size):
    base = f"/api/projects/{pid}/testing/runs/{rid}"
    r = client.get(f"{base}/report").json()
    assert r["device"] == client.get(base).json()["device"] == device
    vps = [r["viewport"]] + [g["viewport"] for g in r["chart"]["groups"]] + [a["click"]["viewport"] for a in r["actions"] if a["click"]]
    assert {(v["width"], v["height"]) for v in vps} == {size}
    points = [a["click"]["point"] for a in r["actions"] if a["click"]] + [m["point"] for x in r["issues"] for m in x["markers"]]
    assert all(p["x"] < size[0] and p["y"] < size[1] for p in points)
    png = client.get(r["evidence"][0]["image_url"]).content
    assert (int.from_bytes(png[16:20], "big"), int.from_bytes(png[20:24], "big")) == size


def test_start_run_on_mobile(client, pid):
    base = f"/api/projects/{pid}"
    prepare(client, pid)
    r = client.post(f"{base}/testing/runs", json={"persona_version": 1, "plan_version": 1, "device": "mobile"}).json()
    finished(client, pid, r["id"])
    assert r["device"] == "mobile" and client.get(f"{base}/testing/runs/{r['id']}").json()["device"] == "mobile"
    r = client.post(f"{base}/testing/runs", json={"persona_version": 1, "plan_version": 1}).json()
    assert r["device"] == "desktop"
    finished(client, pid, r["id"])
    assert client.post(f"{base}/testing/runs", json={"persona_version": 1, "plan_version": 1, "device": "tablet"}).status_code == 422
    assert client.post(f"{base}/iteration/next", json={"action": "retest", "device": "mobile"}).json()["run"]["device"] == "mobile"


def test_action_inputs_never_show_sensitive_text(client, pid):
    acts = client.get(f"/api/projects/{pid}/testing/runs/run_demo-completed/report").json()["actions"]
    assert {"type_text", "press_key", "select_option", "scroll", "click"} <= {a["kind"] for a in acts}
    secret = [a["input"] for a in acts if a["input"]["sensitive"]]
    assert secret and all(i["text"] is None for i in secret)


def test_upload_project_paused_has_the_same_shape(client):
    p = client.post("/api/projects/upload", json=UPLOAD).json()
    assert p["paused"] is None
    s = client.get(f"/api/projects/{p['id']}?_stub=paused").json()
    assert set(s["paused"]) == {"reason", "limit_usd", "spent_usd"}
    d = client.get(f"/api/projects/{p['id']}/testing/personas?_stub=paused").json()
    assert d["job"]["status"] == "paused_budget" and d["job"]["error"]["code"] == "budget_exceeded"
    assert client.get(f"/api/projects/{p['id']}/testing/plan?_stub=login").json()["job"]["error"]["code"] == "login_not_supported"


def test_versions_of_prototype_are_real(client, pid):
    assert client.get(f"/api/projects/{pid}/versions").json()[0]["preview_url"] is None
    s = drive(client, until="trial")
    v = client.get(f"/api/projects/{s['id']}/versions").json()
    assert v and v[-1]["preview_url"] == s["pending_checkpoint"]["context"]["preview_url"] and v[-1]["download_url"].endswith(f"version={v[-1]['version']}")


def test_public_field_names_are_snake_case():
    doc = openapi_export.build()
    ref, seen, todo = "#/components/schemas/", set(), ["Report", "Run", "PersonaSet", "TestPlan", "ProposalSet", "Revision", "ClosingPrd", "Flow", "Impact", "Version"]
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        schema = doc["components"]["schemas"][name]
        assert all(k == k.lower() for k in schema.get("properties", {})), name
        todo += [x.split('"')[0] for x in json.dumps(schema).split(ref)[1:]]


def test_impact_preview(client, pid):
    url = f"/api/projects/{pid}/impact"
    stale = {s: [i["item"] for i in client.get(f"{url}?step={s}").json()["will_stale"]] for s in ("personas", "plan", "proposals")}
    assert stale == {"personas": [], "plan": [], "proposals": []}      # 還沒做的不列
    assert code(client.get(f"{url}?step=checkpoint"), 404) == "not_found"
    s = drive(client, until="trial")
    cps = {c["kind"]: c["id"] for c in client.get(f"/api/projects/{s['id']}/checkpoints").json()}
    r = client.get(f"/api/projects/{s['id']}/impact?step=checkpoint&checkpoint_id={cps['select_style']}").json()
    assert r["reruns"] and r["blocked"] is None and "personas" not in [i["item"] for i in r["will_stale"]]
    r = client.get(f"/api/projects/{s['id']}/impact?step=checkpoint&checkpoint_id={cps['trial']}").json()
    assert r["blocked"]["code"] == "checkpoint_unavailable"          # 還沒決定，沒有東西可撤回


def test_closing_and_reopen(client, pid):
    base = f"/api/projects/{pid}/iteration"
    d = client.get(f"{base}/closing-prd").json()
    assert d["status"] == "none" and d["outcome"] is None
    assert code(client.put(f"{base}/closing-prd", json={"base_version": 1, "outcome": {}}), 404) == "not_found"
    assert code(client.get(f"{base}/closing-prd?version=1"), 404) == "not_found"
    assert code(client.post(f"{base}/reopen")) == "project_not_closed"


# ---------------------------------------------------------------- 共通
def test_events_match_the_exported_schema(client, pid):
    run = f"/api/projects/{pid}/testing/runs"
    prepare(client, pid)
    finished(client, pid, client.post(run, json={"persona_version": 1, "plan_version": 1}).json()["id"])
    for t in threading.enumerate():       # 狀態先寫、事件後送：等背景工作收完，後面讀的序號才不會又多一筆
        if t.name.startswith(("run-", "analyze-")):
            t.join(10)
    client.post(f"/api/projects/{pid}/iteration/next", json={"action": "finish"})
    doc = openapi_export.build()
    seen = set()
    for e in db.events_after(pid, 0):
        ref = doc["components"]["schemas"]["SseEvents"]["properties"][e["type"]]
        jsonschema.validate(e["data"], {**ref, "components": doc["components"]})
        seen.add(e["type"])
    assert seen == {"testing_updated", "run_progress", "run_finished", "iteration_updated"}
    assert client.get(f"/api/projects/{pid}/flow").json()["last_event_id"] == db.last_event_id(pid)


def _calls():
    """每個新端點各一個合法請求；回放與不存在的專案都用這份檢查，不會漏掉新端點。"""
    persona, task = stubs.personas()[0].model_dump(mode="json"), stubs.tasks()[0].model_dump(mode="json")
    bodies = {"/uploads": {"external_ok": True, "file": FILE}, "/budget": {"limit_usd": 9}, "put personas": {"base_version": 1, "personas": [persona]},
              "put plan": {"base_version": 1, "tasks": [task]}, "/confirm": {"version": 1}, "post runs": {"persona_version": 1, "plan_version": 1},
              "/resume": {"budget_usd": 9}, "post proposals": {"run_id": "run_demo-completed"}, "/next": {"action": "finish"},
              "put closing-prd": {"base_version": 1, "outcome": {}}}
    for m, p in sorted(CONTRACT):
        if "{pid}" in p:
            key = f"{m} {p.rsplit('/', 1)[1]}"
            body = bodies.get(key) or next((v for k, v in bodies.items() if k.startswith("/") and p.endswith(k)), None)
            yield m, p.format(pid="{pid}", rid="run_demo-paused", eid="evd_demo-1", proposal_id="prp_demo-a", revision_id="rev_demo", name="1-before") + ("?step=plan" if p.endswith("/impact") else ""), body


@pytest.mark.parametrize("method,path,body", list(_calls()))
def test_unknown_project_and_replay_mode(client, pid, monkeypatch, method, path, body):
    assert code(client.request(method, path.format(pid="prj_nope"), json=body), 404) == "project_not_found"
    monkeypatch.setenv("IDEA2POC_MODE", "replay")
    r = client.request(method, path.format(pid=pid), json=body)
    if method == "get":
        assert r.status_code in (200, 409) or path.endswith((".png", "report.html")) and code(r, 404) == "not_found"
    else:
        assert code(r, 403) == "replay_mode"
