"""走完簡報 Demo 的流程：建立訪談 → 上傳錄影 → 轉錄、遮蔽、分析 → 研究員確認 → 客戶只看到遮蔽後的結論"""
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
R = {"X-Dev-Role": "researcher"}
T = {"X-Dev-Role": "team"}
C = {"X-Dev-Role": "client"}

OUTLINE = ["你平常怎麼在網路上買東西", "請試著把商品加入購物車並結帳",
           "你會怎麼聯絡客服", "你會推薦這個網站給朋友嗎"]


def _processed_interview():
    iv = client.post("/api/interviews", headers=R, json={
        "title": "電商結帳流程易用性測試 #1", "outline": OUTLINE, "participant_names": ["王小明"]}).json()
    job = client.post(f"/api/interviews/{iv['id']}/recording", headers=R,
                      files={"file": ("test.webm", b"fake video", "video/webm")}).json()
    return iv, job


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_full_flow():
    iv, job = _processed_interview()
    # TestClient 會在回應後立刻執行背景工作，所以這裡已經跑完
    job = client.get(f"/api/jobs/{job['id']}", headers=R).json()
    assert job["status"] == "done", job

    # 研究員看原文；團隊看遮蔽後
    raw = client.get(f"/api/interviews/{iv['id']}/transcript", headers=R).json()
    red = client.get(f"/api/interviews/{iv['id']}/transcript", headers=T).json()
    assert any("A123456789" in s["text"] for s in raw)
    joined = "".join(s["text"] for s in red)
    for secret in ["王小明", "小明", "A123456789", "0912-345-678", "@example.com"]:
        assert secret not in joined

    # AI 結果每條都有出處，且出處存在
    findings = client.get(f"/api/interviews/{iv['id']}/findings", headers=R).json()
    seg_ids = {s["id"] for s in raw}
    assert findings and all(set(f["segment_ids"]) <= seg_ids for f in findings)

    # 客戶不能看逐字稿
    assert client.get(f"/api/interviews/{iv['id']}/transcript", headers=C).status_code == 403

    # 還沒確認 → 客戶報告是空的
    assert client.get(f"/api/interviews/{iv['id']}/report", headers=C).json()["findings"] == []

    # 研究員採納一條、修改一條、駁回一條
    client.patch(f"/api/findings/{findings[0]['id']}", headers=R, json={"action": "accept"})
    client.patch(f"/api/findings/{findings[1]['id']}", headers=R, json={"action": "edit", "text": "結帳要填身分證讓受訪者擔心個資"})
    client.patch(f"/api/findings/{findings[2]['id']}", headers=R, json={"action": "reject"})
    report = client.get(f"/api/interviews/{iv['id']}/report", headers=C).json()
    assert len(report["findings"]) == 2
    assert "A123456789" not in str(report)

    # 團隊不能確認 AI 結果
    assert client.patch(f"/api/findings/{findings[3]['id']}", headers=T,
                        json={"action": "accept"}).status_code == 403


def test_coverage_check_live_transcript():
    iv = client.post("/api/interviews", headers=R, json={"title": "t", "outline": OUTLINE}).json()
    live = "你平常怎麼在網路上買東西呢\n那請你試著把商品加入購物車然後結帳"
    res = client.post(f"/api/interviews/{iv['id']}/coverage-check", headers=R, json={"transcript": live}).json()
    assert res["missing"] == ["你會怎麼聯絡客服", "你會推薦這個網站給朋友嗎"]


def test_coverage_check_after_processing():
    iv, _ = _processed_interview()
    res = client.post(f"/api/interviews/{iv['id']}/coverage-check", headers=R, json={}).json()
    assert res["missing"] == ["你會推薦這個網站給朋友嗎"]


def test_reject_bad_file():
    iv = client.post("/api/interviews", headers=R, json={"title": "t"}).json()
    r = client.post(f"/api/interviews/{iv['id']}/recording", headers=R,
                    files={"file": ("a.exe", b"x", "application/octet-stream")})
    assert r.status_code == 400


def test_retention():
    iv = client.post("/api/interviews", headers=R, json={"title": "過期", "retention_days": 0}).json()
    res = client.post("/api/admin/retention/run", headers=R).json()
    assert iv["id"] in res["deleted"]
    assert client.get(f"/api/interviews/{iv['id']}", headers=R).status_code == 404
