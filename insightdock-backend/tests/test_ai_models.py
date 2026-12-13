"""三模型：模擬受訪者、AI 訪談主持、報告草稿。

重點：個資一律遮蔽、規則版要標明、報告只引用已核准結論、研究員核准前不算定稿。
"""
from fastapi.testclient import TestClient

from app.main import app
from llm import set_llm
from conftest import StubLLM

client = TestClient(app)
R = {"X-Dev-Role": "researcher"}
T = {"X-Dev-Role": "team"}
SECRETS = ["王小明", "A123456789", "0912-345-678", "@example.com"]
# 模擬對話沒有同意書姓名可用，規則只保證遮蔽電話、身分證、Email（人名要 CKIP，見 README）
RULE_SECRETS = ["A123456789", "0912-345-678", "@example.com"]
OUTLINE = ["你平常怎麼在網路上買東西", "請試著把商品加入購物車並結帳", "你會怎麼聯絡客服"]


def _no_secrets(obj, secrets=SECRETS) -> bool:
    text = str(obj)
    return not [s for s in secrets if s in text]


def _session(kind, headers=R, **body):
    payload = {"model_kind": kind, "title": "測試", **body}
    return client.post("/api/model-sessions", headers=headers, json=payload)


def _turn(sid, message, headers=R):
    return client.post(f"/api/model-sessions/{sid}/turns", headers=headers, json={"message": message})


# ================= 模型 1：模擬受訪者 =================
def test_respondent_requires_persona():
    assert _session("respondent").status_code == 422


def test_respondent_fake_mode_is_marked_rule_and_input_is_redacted():
    sid = _session("respondent", persona="合成角色：35 歲上班族，常用手機購物").json()["id"]
    res = _turn(sid, "你好，你的電話 0912-345-678、信箱 a@example.com 對嗎？平常怎麼買東西？").json()
    assert res["message"]["role"] == "assistant"
    assert res["message"]["generator"] == "rule"
    history = client.get(f"/api/model-sessions/{sid}", headers=R).json()["messages"]
    assert [m["role"] for m in history] == ["user", "assistant"]
    assert history[0]["generator"] is None
    assert _no_secrets(history, RULE_SECRETS)


def test_respondent_with_llm_gets_only_redacted_text_and_output_is_redacted():
    stub = StubLLM({"reply": "我通常用手機，有問題會打 0912-345-678 問客服。"})
    set_llm(stub)
    sid = _session("respondent", persona="合成角色：大學生，預算有限").json()["id"]
    _turn(sid, "你的身分證是 A123456789 對吧？")
    res = _turn(sid, "運費會影響你嗎？").json()
    assert res["message"]["generator"] == "llm" and res["warnings"] == []
    assert _no_secrets(res, RULE_SECRETS)
    sent = stub.calls[-1]["user"]
    assert _no_secrets(sent, RULE_SECRETS)
    assert "模擬受訪者（你）" in sent and "訪談者" in sent      # 對話紀錄有標明誰說的


def test_respondent_llm_failure_is_reported():
    set_llm(StubLLM(error="LLM API 錯誤 503"))
    sid = _session("respondent", persona="合成角色").json()["id"]
    res = _turn(sid, "你好").json()
    assert res["message"]["generator"] == "rule"
    assert "503" in res["warnings"][0]


def test_sessions_are_private_to_their_creator():
    sid = _session("respondent", persona="合成角色").json()["id"]
    assert client.get(f"/api/model-sessions/{sid}", headers=T).status_code == 404
    assert _turn(sid, "你好", headers=T).status_code == 404
    assert client.post("/api/model-sessions", headers={"X-Dev-Role": "client"},
                       json={"model_kind": "respondent", "title": "t", "persona": "p"}).status_code == 403


# ================= 模型 2：AI 訪談主持 =================
def test_interviewer_requires_outline():
    assert _session("interviewer").status_code == 422


def test_interviewer_rule_mode_walks_through_the_outline():
    """沒接模型時，依序建議還沒問過的大綱題目，不會一直重複第一題"""
    sid = _session("interviewer", outline=OUTLINE).json()["id"]
    suggested = [_turn(sid, answer).json()["message"]["content"]
                 for answer in ["我們開始吧", "我都用手機買", "結帳有點卡", "大概就這樣"]]
    assert suggested[:3] == OUTLINE
    assert suggested[3] not in OUTLINE                      # 大綱問完後改成澄清追問


def test_interviewer_with_llm():
    stub = StubLLM({"question": "剛才結帳時，哪一步讓你停下來？"})
    set_llm(stub)
    sid = _session("interviewer", outline=OUTLINE).json()["id"]
    res = _turn(sid, "結帳要填身分證 A123456789 讓我很擔心").json()
    assert res["message"] == {**res["message"], "content": "剛才結帳時，哪一步讓你停下來？", "generator": "llm"}
    assert _no_secrets(stub.calls[0]["user"])


# ================= 模型 3：報告草稿 =================
def _interview_with_findings():
    iv = client.post("/api/interviews", headers=R, json={
        "title": "報告測試", "outline": OUTLINE, "participant_names": ["王小明"]}).json()
    client.post(f"/api/interviews/{iv['id']}/recording", headers=R,
                files={"file": ("t.webm", b"fake", "video/webm")})
    findings = client.get(f"/api/interviews/{iv['id']}/findings", headers=R).json()
    return iv, findings


def _accept(findings):
    for f in findings:
        client.patch(f"/api/findings/{f['id']}", headers=R, json={"action": "accept"})


def _draft(iv):
    return client.post(f"/api/interviews/{iv['id']}/report-drafts", headers=R)


def test_report_needs_approved_findings():
    iv, _ = _interview_with_findings()
    assert _draft(iv).status_code == 409


def test_only_researcher_creates_drafts():
    iv, findings = _interview_with_findings()
    _accept(findings[:1])
    assert client.post(f"/api/interviews/{iv['id']}/report-drafts", headers=T).status_code == 403


def test_rule_mode_draft_cites_only_approved_findings():
    iv, findings = _interview_with_findings()
    approved, pending = findings[:2], findings[2:]
    _accept(approved)
    draft = _draft(iv).json()
    assert draft["status"] == "draft" and draft["generator"] == "rule"
    allowed = {sid for f in approved for sid in f["segment_ids"]}
    pending_only = {sid for f in pending for sid in f["segment_ids"]} - allowed
    for s in draft["sections"]:
        assert s["source_segment_ids"] and set(s["source_segment_ids"]) <= allowed
        assert set(s["source_finding_ids"]) <= {f["id"] for f in approved}
        assert not set(s["source_segment_ids"]) & pending_only
    assert _no_secrets(draft)


def test_llm_draft_drops_invalid_citations_and_flags_uncited_findings():
    iv, findings = _interview_with_findings()
    _accept(findings[:2])
    first = findings[0]["segment_ids"][0]
    stub = StubLLM({"title": "結帳流程研究", "executive_summary": "受訪者 王小明 擔心個資。",
                    "sections": [{"heading": "個資疑慮", "text": "結帳要填身分證",
                                  "source_segment_ids": [first, "捏造的段落"]},
                                 {"heading": "沒有來源", "text": "模型自己想的", "source_segment_ids": ["x"]}]})
    set_llm(stub)
    draft = _draft(iv).json()
    assert draft["generator"] == "llm"
    assert [s["heading"] for s in draft["sections"]] == ["個資疑慮"]
    assert draft["sections"][0]["source_segment_ids"] == [first]
    assert findings[0]["id"] in draft["sections"][0]["source_finding_ids"]
    assert any("沒有被報告引用" in w for w in draft["warnings"])
    assert _no_secrets(draft)
    # 模型只拿到已核准結論引用的段落，而且是遮蔽後文字
    sent = stub.calls[0]["user"]
    assert _no_secrets(sent)
    pending_only = {sid for f in findings[2:] for sid in f["segment_ids"]} - \
                   {sid for f in findings[:2] for sid in f["segment_ids"]}
    assert not [sid for sid in pending_only if sid in sent]


def test_llm_draft_without_valid_sections_falls_back():
    iv, findings = _interview_with_findings()
    _accept(findings[:1])
    set_llm(StubLLM({"sections": [{"heading": "h", "text": "t", "source_segment_ids": ["假的"]}]}))
    draft = _draft(iv).json()
    assert draft["generator"] == "rule" and draft["sections"]
    assert any("沒有有效來源" in w for w in draft["warnings"])


def test_researcher_can_edit_then_approve_and_still_read_it():
    iv, findings = _interview_with_findings()
    _accept(findings[:2])
    draft = _draft(iv).json()
    rid, sid = draft["id"], findings[0]["segment_ids"][0]
    url = f"/api/report-drafts/{rid}"

    # 引用沒核准的段落 → 拒絕
    pending_sid = next((s for f in findings[2:] for s in f["segment_ids"]
                        if s not in {x for f2 in findings[:2] for x in f2["segment_ids"]}), "不存在")
    bad = client.patch(url, headers=R, json={"action": "edit", "sections": [
        {"heading": "h", "text": "t", "source_segment_ids": [pending_sid]}]})
    assert bad.status_code == 422
    assert client.patch(url, headers=R, json={"action": "edit"}).status_code == 422

    # 正常修改：文字會遮蔽、仍是草稿、對回 finding
    edited = client.patch(url, headers=R, json={
        "action": "edit", "executive_summary": "研究員改寫：王小明覺得結帳太麻煩",
        "sections": [{"heading": "結帳", "text": "結帳步驟太多", "source_segment_ids": [sid]}]}).json()
    assert edited["status"] == "draft" and edited["updated_at"]
    assert "王小明" not in edited["executive_summary"]
    assert edited["sections"][0]["source_finding_ids"] == [findings[0]["id"]]
    assert any("沒有被報告引用" in w for w in edited["warnings"])   # 第二條結論被刪掉了

    approved = client.patch(url, headers=R, json={"action": "approve"}).json()
    assert approved["status"] == "approved" and approved["reviewed_by"]
    # 核准後仍讀得到，但不能再改或再審
    assert client.get(url, headers=R).json()["status"] == "approved"
    assert client.patch(url, headers=R, json={"action": "reject"}).status_code == 409
    assert client.patch(url, headers=R, json={"action": "edit", "title": "x"}).status_code == 409


# ================= 關閉工作階段 =================
def test_closed_session_is_read_only():
    sid = _session("respondent", persona="合成角色").json()["id"]
    _turn(sid, "你好")
    closed = client.post(f"/api/model-sessions/{sid}/close", headers=R)
    assert closed.status_code == 200
    assert closed.json()["status"] == "closed" and closed.json()["closed_at"]
    assert _turn(sid, "還在嗎？").status_code == 409
    detail = client.get(f"/api/model-sessions/{sid}", headers=R).json()
    assert detail["session"]["status"] == "closed" and len(detail["messages"]) == 2
    # 重複關閉不報錯，關閉時間不變
    again = client.post(f"/api/model-sessions/{sid}/close", headers=R).json()
    assert again["closed_at"] == closed.json()["closed_at"]


def test_only_creator_can_close():
    sid = _session("respondent", persona="合成角色").json()["id"]
    assert client.post(f"/api/model-sessions/{sid}/close", headers=T).status_code == 404
    assert client.post(f"/api/model-sessions/{sid}/close",
                       headers={"X-Dev-Role": "client"}).status_code == 403
    assert client.post("/api/model-sessions/ms_none/close", headers=R).status_code == 404


# ================= 客戶版報告優先顯示核准稿 =================
C = {"X-Dev-Role": "client"}
INTERNAL_FIELDS = ["source_segment_ids", "source_finding_ids", "created_by", "reviewed_by",
                   "warnings", "generator", "updated_at"]


def _client_report(iv):
    return client.get(f"/api/interviews/{iv['id']}/report", headers=C).json()


def test_client_report_uses_findings_until_a_draft_is_approved():
    iv, findings = _interview_with_findings()
    _accept(findings[:2])
    rid = _draft(iv).json()["id"]
    report = _client_report(iv)
    assert report["source"] == "findings" and report["sections"] == []      # 草稿還沒核准
    client.patch(f"/api/report-drafts/{rid}", headers=R, json={"action": "reject"})
    assert _client_report(iv)["source"] == "findings"                         # 駁回的稿不會出現


def test_client_report_shows_approved_draft_in_client_safe_form():
    iv, findings = _interview_with_findings()
    _accept(findings[:2])
    rid = _draft(iv).json()["id"]
    client.patch(f"/api/report-drafts/{rid}", headers=R, json={
        "action": "edit", "title": "結帳流程研究摘要", "executive_summary": "受訪者 王小明 對結帳有疑慮"})
    client.patch(f"/api/report-drafts/{rid}", headers=R, json={"action": "approve"})
    report = _client_report(iv)
    assert report["source"] == "approved_draft"
    assert report["title"] == "結帳流程研究摘要" and report["approved_at"]
    assert report["sections"] and all(s["quotes"] for s in report["sections"])
    assert all(set(s) == {"heading", "text", "quotes"} for s in report["sections"])
    assert not [f for f in INTERNAL_FIELDS if f in report]
    assert report["findings"], "舊前端用的 findings 仍要提供"
    assert _no_secrets(report)


def test_client_report_drops_draft_when_a_cited_finding_is_withdrawn():
    iv, findings = _interview_with_findings()
    _accept(findings[:2])
    rid = _draft(iv).json()["id"]
    client.patch(f"/api/report-drafts/{rid}", headers=R, json={"action": "approve"})
    assert _client_report(iv)["source"] == "approved_draft"
    client.patch(f"/api/findings/{findings[0]['id']}", headers=R, json={"action": "reject"})
    report = _client_report(iv)
    assert report["source"] == "findings"
    assert findings[0]["text"] not in [f["text"] for f in report["findings"]]


def test_retention_also_deletes_report_drafts():
    from app.agents.store import store as model_store
    iv, findings = _interview_with_findings()
    _accept(findings[:1])
    rid = _draft(iv).json()["id"]
    client.patch(f"/api/report-drafts/{rid}", headers=R, json={"action": "approve"})
    from app.store import store
    from datetime import datetime, timezone
    store.update_interview(iv["id"], expires_at=datetime.now(timezone.utc))
    assert iv["id"] in client.post("/api/admin/retention/run", headers=R).json()["deleted"]
    assert model_store.get_report(rid) is None
