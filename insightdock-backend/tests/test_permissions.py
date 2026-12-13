"""權限與審核閘門：客戶拿不到原文、未核准的結論不進報告、模型失敗會留下紀錄。"""
from fastapi.testclient import TestClient

from app.main import app
from llm import set_llm
from conftest import StubLLM

client = TestClient(app)
R = {"X-Dev-Role": "researcher"}
T = {"X-Dev-Role": "team"}
C = {"X-Dev-Role": "client"}

# sample_data/sample_transcript.json 裡出現的假個資
SECRETS = ["王小明", "小明", "A123456789", "0912-345-678", "@example.com"]


def _ready_interview():
    iv = client.post("/api/interviews", headers=R, json={
        "title": "權限測試", "outline": ["你平常怎麼在網路上買東西"], "participant_names": ["王小明"]}).json()
    job = client.post(f"/api/interviews/{iv['id']}/recording", headers=R,
                      files={"file": ("t.webm", b"fake", "video/webm")}).json()
    return iv, client.get(f"/api/jobs/{job['id']}", headers=R).json()


def _findings(iv_id):
    return client.get(f"/api/interviews/{iv_id}/findings", headers=R).json()


# ---------- 客戶拿不到原文 ----------
def test_client_cannot_read_raw_material():
    iv, job = _ready_interview()
    for path in [f"/api/interviews/{iv['id']}", f"/api/interviews/{iv['id']}/transcript",
                 f"/api/interviews/{iv['id']}/findings", f"/api/jobs/{job['id']}"]:
        assert client.get(path, headers=C).status_code == 403, path


def test_team_sees_redacted_transcript_without_pii_positions():
    iv, _ = _ready_interview()
    segs = client.get(f"/api/interviews/{iv['id']}/transcript", headers=T).json()
    assert all(s["pii"] == [] for s in segs)
    text = "".join(s["text"] for s in segs)
    assert not [s for s in SECRETS if s in text]


def test_report_quotes_are_redacted_even_when_everything_is_accepted():
    iv, _ = _ready_interview()
    for f in _findings(iv["id"]):
        client.patch(f"/api/findings/{f['id']}", headers=R, json={"action": "accept"})
    report = client.get(f"/api/interviews/{iv['id']}/report", headers=C).json()
    assert report["findings"]
    assert not [s for s in SECRETS if s in str(report)]


# ---------- 未核准不進報告 ----------
def test_only_accepted_and_edited_findings_reach_the_report():
    iv, _ = _ready_interview()
    fs = _findings(iv["id"])
    assert len(fs) >= 4
    client.patch(f"/api/findings/{fs[0]['id']}", headers=R, json={"action": "accept"})
    client.patch(f"/api/findings/{fs[1]['id']}", headers=R, json={"action": "edit", "text": "研究員改寫的結論"})
    client.patch(f"/api/findings/{fs[2]['id']}", headers=R, json={"action": "reject"})
    # fs[3] 以後維持 pending
    texts = [f["text"] for f in client.get(f"/api/interviews/{iv['id']}/report", headers=C).json()["findings"]]
    assert texts == [fs[0]["text"], "研究員改寫的結論"]


def test_only_researcher_can_review():
    iv, _ = _ready_interview()
    fid = _findings(iv["id"])[0]["id"]
    for role in (T, C):
        assert client.patch(f"/api/findings/{fid}", headers=role, json={"action": "accept"}).status_code == 403
    assert client.patch(f"/api/findings/{fid}", headers=R, json={"action": "edit"}).status_code == 400


# ---------- 模型失敗會留下紀錄 ----------
def test_fallback_is_recorded_on_job_and_findings():
    set_llm(StubLLM(error="LLM API 錯誤 503"))
    iv, job = _ready_interview()
    assert job["status"] == "done"
    assert job["warnings"] and "503" in job["warnings"][0]
    assert {f["generator"] for f in _findings(iv["id"])} == {"rule"}


def test_llm_findings_are_marked_and_get_only_redacted_text():
    stub = StubLLM({"summaries": [], "topics": []})
    set_llm(stub)
    _, job = _ready_interview()
    assert job["warnings"]                      # 模型沒給任何有效結論 → 提醒研究員
    sent = stub.calls[0]["user"]
    assert not [s for s in SECRETS if s in sent]


def test_coverage_reports_who_judged():
    iv, _ = _ready_interview()
    res = client.post(f"/api/interviews/{iv['id']}/coverage-check", headers=R, json={}).json()
    assert res["generator"] == "rule"
    set_llm(StubLLM({"items": [{"question": "你平常怎麼在網路上買東西", "covered": True, "evidence": "…"}]}))
    res = client.post(f"/api/interviews/{iv['id']}/coverage-check", headers=R, json={}).json()
    assert res["generator"] == "llm" and res["missing"] == []
