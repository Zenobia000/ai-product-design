"""0→1 既有端點的回應格式只是說明：不改實際內容，而且要和真的回應一致。"""
import time

import pytest
from fastapi.testclient import TestClient
from pydantic import TypeAdapter

from backend.app import db, openapi_export
from backend.app.discovery_schemas import RESPONSES
from backend.app.main import app

P = "/api/projects/{pid}"


def undeclared(model, data) -> list[str]:
    """格式不合會直接丟例外；回傳格式沒寫到的鍵。"""
    adapter = TypeAdapter(model)
    out = adapter.dump_python(adapter.validate_python(data), mode="json", by_alias=True, exclude_unset=True)
    missing: list[str] = []

    def walk(a, b, at):
        if isinstance(a, dict):
            missing.extend(f"{at}.{k}" for k in a if k not in b)
            for k in a:
                if k in b:
                    walk(a[k], b[k], f"{at}.{k}")
        elif isinstance(a, list):
            assert len(a) == len(b), at
            for i, (x, y) in enumerate(zip(a, b)):
                walk(x, y, f"{at}[{i}]")
    walk(data, out, "")
    return missing


class Checked:
    """每次呼叫都拿回應比對格式，並記下比對過哪些端點。"""
    def __init__(self, client):
        self.client, self.seen = client, set()

    def __call__(self, method, path, json=None, query="", **ids):
        r = self.client.request(method, path.format(**ids) + query, json=json)
        status, model = RESPONSES[method, path]
        assert r.status_code == status, (method, path, r.text)
        assert undeclared(model, r.json()) == [], (method, path)
        self.seen.add((method, path))
        return r.json()


@pytest.fixture
def call(monkeypatch, tmp_path):
    for k, v in {"IDEA2POC_AGENTS": "fake", "IDEA2POC_DB": str(tmp_path / "t.db"), "POC_VERSIONS_DIR": str(tmp_path / "v"), "IDEA2POC_VALIDATION": "1",
                 "IDEA2POC_PAIN_GATE": "1", "ACCEPTANCE_OUT_DIR": str(tmp_path / "e")}.items():
        monkeypatch.setenv(k, v)
    with TestClient(app, base_url="http://127.0.0.1") as c:
        yield Checked(c)


def _evidence(call, pid):
    q = call("get", f"{P}/interview", pid=pid)["questions"][0]["id"]
    call("post", f"{P}/interview/sessions", {"respondent_label": "A01", "consent_scope": "x", "answers": [{"question_id": q, "answer": "我常常忘記"}]}, pid=pid)
    f = call("post", f"{P}/real-evidence/files", {"name": "a.txt", "text": "我常常忘記吃藥\n第二行", "consent_scope": "x"}, pid=pid)
    call("get", f"{P}/real-evidence/files/{{fid}}/raw", pid=pid, fid=f["id"])
    call("get", f"{P}/real-evidence/files/{{fid}}/raw", query="?line=1", pid=pid, fid=f["id"])
    call("post", f"{P}/real-evidence/extract", pid=pid)
    now = call("get", f"{P}/real-evidence", pid=pid)
    assert now["extract_status"] == "running" or now["testimonies"]       # 回應之後馬上讀，不會看到還沒開始的樣子
    end = time.monotonic() + 30
    while (e := call("get", f"{P}/real-evidence", pid=pid))["extract_status"] == "running" or not e["testimonies"]:
        assert time.monotonic() < end, e
        time.sleep(0.1)
    for t in e["testimonies"]:
        call("post", f"{P}/real-evidence/testimonies/{{tid}}/review", {"review_status": "verified"}, pid=pid, tid=t["id"])
    call("get", f"{P}/interview", pid=pid)
    extra = call("post", f"{P}/real-evidence/files", {"name": "b.txt", "text": "第二份", "consent_scope": "x"}, pid=pid)
    call("delete", f"{P}/real-evidence/files/{{fid}}", pid=pid, fid=extra["id"])


def test_real_responses_match_the_documented_shape(call):
    s = call("post", "/api/projects", {"idea": "x", "options": {"fake_rejections": 0}}, "?wait=true")
    pid, kinds = s["id"], []
    call("get", f"{P}/poc/controls", pid=pid)
    while s["status"] == "waiting" and "trial" not in kinds:
        if s["waiting_for"]["type"] == "message":
            s = call("post", f"{P}/messages", {"content": "a"}, "?wait=true", pid=pid)
            continue
        cp = s["pending_checkpoint"]
        kinds.append(cp["kind"])
        if cp["kind"] == "evidence":
            _evidence(call, pid)
        if cp["kind"] != "trial":
            s = call("post", f"{P}/checkpoints/{{cid}}/decision", {"option_ids": [cp["options"][0]["id"]], "text": ""}, "?wait=true", pid=pid, cid=cp["id"])
    assert kinds == ["confirm_brief", "select_pain", "debate_decide", "expert_decide", "evidence", "select_mvp", "select_style", "trial"], (s["status"], s["error"])
    db.add_usage(pid, "pm", "m", 10, 5, 0.01, "std", 12)
    for path in ("", "/full", "/messages", "/checkpoints", "/artifacts", "/tasks", "/usage", "/concept", "/poc/controls"):
        call("get", P + path, pid=pid)
    call("get", "/api/projects")
    for a in call("get", f"{P}/artifacts", pid=pid):
        call("get", f"{P}/artifacts/{{type_}}", pid=pid, type_=a["type"])
    done = [c for c in call("get", f"{P}/checkpoints", pid=pid) if c["status"] == "decided"]
    for c in done:
        call("get", f"{P}/checkpoints/{{cid}}/reopen-preview", pid=pid, cid=c["id"])
    mvp = next(c for c in done if c["kind"] == "select_mvp")
    call("post", f"{P}/checkpoints/{{cid}}/reopen", {"reason": "想改範圍", "acknowledge_cost": True}, "?wait=true", pid=pid, cid=mvp["id"])
    for path in ("/full", "/messages", "/checkpoints", "/artifacts"):
        call("get", P + path, pid=pid)
    assert set(RESPONSES) - call.seen == {("post", f"{P}/retry")}      # 下一個測試


def test_failed_paused_and_attachment_shapes(call):
    s = call("post", "/api/projects", {"idea": "x", "files": [{"name": "n.txt", "text": "hello"}]}, "?wait=true")
    pid = s["id"]
    assert call("get", f"{P}/messages", pid=pid)[0]["meta"]["files"]
    call("post", f"{P}/messages", {"content": "", "answers": {"q1": "__skip__", "q2": ["甲", "乙"]}}, "?wait=true", pid=pid)
    assert any((m["meta"] or {}).get("answers_multi") for m in call("get", f"{P}/messages", pid=pid))
    from backend.app import events
    db.update_project(pid, status="failed", error="RuntimeError: x", waiting_for=None)
    events.emit(pid, "error", {"error": "RuntimeError: x", "kind": "exception", "agent": "research", "task": "t", "step": "research", "stage": "research"})
    assert call("get", P, pid=pid)["failure"]["kind"] == "exception"
    events.emit(pid, "error", {"error": "over", "kind": "budget", "agent": "research", "task": "t", "stage": "research"})
    assert call("get", P, pid=pid)["paused"]["reason"] == "budget_exceeded"
    call("post", f"{P}/retry", query="?wait=true", pid=pid)


def test_extract_marks_running_first_and_always_ends_with_an_event(call, monkeypatch):
    import threading

    from backend.app import events, registry, validation
    pid = call("post", "/api/projects", {"idea": "x"}, "?wait=true")["id"]
    call("post", f"{P}/real-evidence/files", {"name": "a.txt", "text": "第一行", "consent_scope": "x"}, pid=pid)
    gate, sent, started = threading.Event(), [], []

    def broken():
        started.append(1)
        gate.wait(10)
        raise RuntimeError("沒有擷取器")
    emit = events.emit
    monkeypatch.setattr(events, "emit", lambda p, t, d: (sent.append((t, d)), emit(p, t, d))[1])
    monkeypatch.setattr(registry, "get_extractor", broken)
    for _ in range(2):
        call("post", f"{P}/real-evidence/extract", pid=pid)
    assert validation.load(pid)["extract_status"] == "running"
    gate.set()
    end = time.monotonic() + 10
    while not any(t == "artifact" and d["type"] == "evidence_report" for t, d in sent):
        assert time.monotonic() < end
        time.sleep(0.05)
    e = call("get", f"{P}/real-evidence", pid=pid)
    assert e["extract_status"] == "error" and e["extract_error"] == "這一步程式出錯" and len(started) == 1


def test_uploaded_project_uses_the_same_snapshot(call):
    r = call.client.post("/api/projects/upload", json={"name": "圖書館", "description": "d", "external_ok": True, "file": {"name": "a.html", "data": "PGh0bWw+PC9odG1sPg=="}})
    assert r.status_code == 201, r.text
    pid = r.json()["id"]
    assert undeclared(RESPONSES["get", P][1], r.json()) == []
    call("get", P, pid=pid)
    call("get", f"{P}/full", pid=pid)
    call("get", P, query="?_stub=paused", pid=pid)


def test_schema_names_used_by_the_front_end_stay_the_same():
    schemas = openapi_export.build()["components"]["schemas"]
    assert "image_url" in schemas["Evidence"]["properties"] and "source_type" in schemas["ResearchEvidence"]["properties"]
    assert {k for k in schemas if "__" in k} == {"backend__app__iteration__schemas__ReopenBody", "backend__app__main__ReopenBody"}


def test_shapes_are_documentation_only():
    """掛了 response_model 就會過濾或補值，回傳內容會變。"""
    routes = {(m.lower(), r.path): r for r in app.routes for m in (getattr(r, "methods", None) or ())}
    for key, (status, model) in RESPONSES.items():
        assert routes[key].response_model is None, key
        assert routes[key].responses[status]["model"] == model, key
