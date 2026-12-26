"""第 7 步概念書端點：唯讀、0 次 LLM、不編造（沒資料的段落標 unverified／not_generated，來源標清楚）。"""
import pytest
from fastapi.testclient import TestClient

from backend.app import concept
from backend.app.discovery_schemas import Concept
from backend.app.main import app


def _walk(c, until):
    s = c.post("/api/projects?wait=true", json={"idea": "x", "options": {"fake_rejections": 0}}).json()
    pid = s["id"]
    for t in ("a", "b"):
        s = c.post(f"/api/projects/{pid}/messages?wait=true", json={"content": t}).json()
    for kind, ids in until:
        cp = s["pending_checkpoint"]
        assert cp["kind"] == kind
        s = c.post(f"/api/projects/{pid}/checkpoints/{cp['id']}/decision?wait=true", json={"option_ids": ids or [cp["options"][0]["id"]]}).json()
    return pid, s


def test_concept_before_and_after_choosing_mvp(monkeypatch, tmp_path):
    monkeypatch.setenv("IDEA2POC_AGENTS", "fake")
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "t.db"))
    monkeypatch.setenv("POC_VERSIONS_DIR", str(tmp_path / "v"))
    with TestClient(app) as c:
        pid = c.post("/api/projects?wait=true", json={"idea": "x"}).json()["id"]
        assert c.get(f"/api/projects/{pid}/concept").status_code == 404             # 還沒有需求書
        pid, s = _walk(c, [("confirm_brief", ["approve"])])
        assert s["pending_checkpoint"]["kind"] == "select_mvp"
        k = c.get(f"/api/projects/{pid}/concept").json()                              # 還沒選 MVP
        sec = {x["id"]: x for x in k["sections"]}
        assert [x["id"] for x in k["sections"]] == ["one_liner", "audience", "value", "feasibility", "roadmap", "mvp", "risks"]
        assert sec["feasibility"]["status"] == "not_generated" and sec["risks"]["status"] == "not_generated" and not sec["risks"]["items"]
        assert k["built_from"]["mvp_selected"] is None and sec["mvp"]["status"] == "partial"
        assert any(i["text"] == "研究報告建議（還沒選）" for i in sec["mvp"]["items"])
        w = {f["key"]: f for f in k["five_w1h"]}
        assert w["when"]["text"] is None and w["where"]["text"] is None and w["who"]["text"] and sec["one_liner"]["status"] == "partial"   # 沒有的格子不編造
        assert {g["group"] for g in sec["roadmap"]["items"]} == {"must", "should", "could"}
        assert any(u["reason"] == "no_human_evidence" for u in k["unverified"])       # 沒有真人資料：一定要明說
        assert any(u["reason"] == "ai_guess" and "沒有真實引用" in u["text"] for u in k["unverified"])   # 假研究報告有一個 AI 推測的痛點
        assert any(u["reason"] == "open_question" for u in k["unverified"])
        s = c.post(f"/api/projects/{pid}/checkpoints/{s['pending_checkpoint']['id']}/decision?wait=true", json={"option_ids": ["mvp-1", "mvp-2"]}).json()
        k = c.get(f"/api/projects/{pid}/concept").json()
        sec = {x["id"]: x for x in k["sections"]}
        assert sec["mvp"]["status"] == "ready" and k["built_from"]["mvp_selected"] == ["刊登書籍", "依課程／書名搜尋"]
        kinds = {(i["kind"], i["label"]) for i in sec["mvp"]["items"] if i["kind"] in ("do", "dont")}
        assert ("do", "刊登書籍") in kinds and ("dont", "預約面交") in kinds and ("dont", "以書換書配對") in kinds
        assert k["stats"]["items"] == sum(len(x["items"]) for x in k["sections"]) and k["stats"]["hypotheses"] == 0
        assert k["stats"]["human_verified"] == 0 and k["stats"]["ai_simulated"] == 0       # 沒有真人／模擬資料就是 0，不會被湊數


def test_ai_guess_fields_and_simulated_personas_are_labelled(monkeypatch, tmp_path):
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "t.db"))
    from backend.app import db
    db.init_db()
    pid = db.create_project("x", "x", {})["id"]
    db.save_artifact(pid, "idea_brief", {"title": "t", "one_liner": "o", "target_users": ["長輩"], "pain_points": ["看不懂"], "must_have": ["拍藥袋"],
                                         "acceptance_criteria": [], "field_sources": {"target_users": "ai_guess", "must_have": "user"},
                                         "assumptions": [{"id": "a1", "kind": "demand", "text": "長輩願意自己查", "source": "ai_guess"}]}, "pm")
    db.save_artifact(pid, "persona_debate", {"source": "ai_simulated", "personas": [{"id": "p1", "name": "獨居阿姨", "role": "68 歲", "background": "一天吃三種藥"}]}, "research")
    k = concept.build(pid)
    sec = {x["id"]: x for x in k["sections"]}
    assert [(i["text"], i["source"]) for i in sec["audience"]["items"]] == [("長輩", "ai_guess"), ("68 歲：一天吃三種藥", "ai_simulated")]
    reasons = [(u["reason"], u["text"]) for u in k["unverified"]]
    assert ("simulated", "Persona 辯論是 AI 模擬的，不是真人說的") in reasons and any(r == "ai_guess" and "長輩願意自己查" in t for r, t in reasons)
    assert k["stats"]["ai_simulated"] == 1


def _said(tid, who, stance, status="verified", hyps=("H1",), file="ef-1"):
    return {"id": tid, "quote": f"{tid} 的原話", "file_id": file, "respondent_label": who, "review_status": status, "stance": stance, "hypothesis_ids": list(hyps)}


@pytest.fixture()
def heard(monkeypatch, tmp_path):
    """回一個函式：給證言（和使用者在真人證據頁的選擇），回概念書。"""
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "t.db"))
    from backend.app import db
    db.init_db()

    def go(*said, choice="adopt", files=None):
        pid = db.create_project("x", "x", {})["id"]
        db.save_artifact(pid, "idea_brief", {"title": "t", "one_liner": "o"}, "pm")
        debate = db.save_artifact(pid, "persona_debate", {"personas": [], "hypotheses": [{"id": "H1", "text": "會用課名找書"}, {"id": "H2", "text": "願意面交"}]}, "research")
        db.save_artifact(pid, "evidence_report", {"files": files(debate) if files else [], "testimonies": list(said), "findings": []}, "research")
        gate = {"kind": "evidence", "status": "decided", "user_decision": {"option_ids": [choice]}}
        monkeypatch.setattr(db, "list_checkpoints", lambda _: [gate] if choice else [])
        k = concept.build(pid)
        Concept.model_validate(k)
        return k, {i["text"]: i for x in k["sections"] if x["id"] == "hypotheses" for i in x["items"]}, "\n".join(u["text"] for u in k["unverified"])
    return go


def test_approved_support_confirms_its_own_hypothesis_and_can_be_traced(heard):
    k, h, notes = heard(_said("T1", "A01", "support"), _said("T2", "A01", "support"), _said("T3", "B02", "support"))
    one = h["會用課名找書"]
    assert one["source"] == "human_verified" and one["evidence_count"] == 2                     # 三則、兩個人
    assert [t["id"] for t in one["testimonies"]] == ["T1", "T2", "T3"] and one["testimonies"][0]["quote"] == "T1 的原話"
    assert h["願意面交"]["source"] == "ai_simulated" and "testimonies" not in h["願意面交"] and {t["stance"] for t in one["testimonies"]} == {"support"}
    assert k["stats"]["human_verified"] == 1 and k["stats"]["hypotheses"] == 2 and k["stats"]["items"] == 1 and k["stats"]["ai_simulated"] == 0      # 假設不算進總項數
    assert "沒有任何真人資料" not in notes and "沒有對應" not in notes


@pytest.mark.parametrize("said", [_said("T1", "A01", "support", status="pending"), _said("T1", "A01", "support", status="rejected"),
                                  _said("T1", "A01", "refute"), _said("T1", "A01", "reserved"), _said("T1", "A01", None)])
def test_anything_but_approved_support_confirms_nothing(heard, said):
    k, h, notes = heard(said)
    assert k["stats"]["human_verified"] == 0 and h["會用課名找書"]["source"] == "ai_simulated"
    assert ("還沒有人支持" in notes) == (said["review_status"] == "verified")


def test_a_refusal_blocks_and_a_reservation_is_mentioned(heard):
    k, h, notes = heard(_said("T1", "A01", "support"), _said("T2", "A01", "refute"), _said("T3", "A01", "refute"))      # 同一人兩種都說過：兩邊各算 1 位
    assert k["stats"]["human_verified"] == 0 and "1 位受訪者支持、1 位反駁，說法不一" in notes
    assert [(t["id"], t["stance"]) for t in h["會用課名找書"]["testimonies"]] == [("T1", "support"), ("T2", "refute"), ("T3", "refute")]
    k, _, notes = heard(_said("T1", "A01", "support"), _said("T2", "B02", "reserved"))
    assert k["stats"]["human_verified"] == 1 and "1 位受訪者支持、1 位有保留" in notes and "說法不一" not in notes


def test_words_about_no_hypothesis_are_counted_not_forced(heard):
    k, _, notes = heard(_said("T1", "A01", "support", hyps=()), _said("T2", "A01", "support", hyps=("H9",)), _said("T3", "A01", "support", status="pending", hyps=()))
    assert k["stats"]["human_verified"] == 0 and "有 2 則已核可的證言，沒有對應到任何假設" in notes


@pytest.mark.parametrize("choice", ["skip", None])
def test_nothing_counts_until_the_user_adopts(heard, choice):
    k, _, notes = heard(_said("T1", "A01", "support"), choice=choice)
    assert k["stats"]["human_verified"] == 0 and "沒有任何真人資料" in notes


def test_a_file_older_than_the_debate_does_not_speak_for_its_hypotheses(heard):
    k, _, notes = heard(_said("T1", "A01", "support"), files=lambda d: [{"id": "ef-1", "uploaded_at": "2020-01-01T00:00:00+00:00"}])
    assert k["stats"]["human_verified"] == 0 and "有 1 則已核可的證言，沒有對應到任何假設" in notes
    k, _, _ = heard(_said("T1", "A01", "support"), files=lambda d: [{"id": "ef-1", "uploaded_at": d["created_at"]}])
    assert k["stats"]["human_verified"] == 1
