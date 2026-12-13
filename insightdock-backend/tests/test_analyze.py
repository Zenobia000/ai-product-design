"""AI 分析：出處檢查（摘要出處正確率的第一道防線），以及模型失敗時的退回標記。"""
from app.pipeline import analyze
from conftest import StubLLM

SEGMENTS = [{"id": "s1", "speaker": "受訪者", "text_redacted": "我找不到購物車"},
            {"id": "s2", "speaker": "受訪者", "text_redacted": "運費太貴"}]


def test_llm_citations_are_validated():
    fake_reply = {
        "summaries": [{"text": "受訪者找不到購物車", "segment_ids": ["s1"]},
                      {"text": "模型捏造的內容", "segment_ids": ["s99"]},     # 出處不存在
                      {"text": "沒有出處的內容", "segment_ids": []}],
        "topics": [{"topic": "價格與付費", "text": "運費太貴", "segment_ids": ["s2", "s404"]}],
    }
    result = analyze.run_analysis("iv1", SEGMENTS, StubLLM(fake_reply))
    assert [f.text for f in result.findings] == ["受訪者找不到購物車", "運費太貴"]
    assert result.findings[1].segment_ids == ["s2"]
    assert result.generator == "llm" and result.warnings == []
    assert all(f.generator == "llm" for f in result.findings)


def test_llm_failure_falls_back_and_is_marked():
    result = analyze.run_analysis("iv1", SEGMENTS, StubLLM(error="LLM API 錯誤 503"))
    assert result.findings, "退回規則版後仍要有結果"
    assert result.generator == "rule"
    assert all(f.generator == "rule" for f in result.findings)
    assert "503" in result.warnings[0]


def test_malformed_llm_reply_is_ignored():
    """模型回傳的結構不對（不是 list、缺欄位）時不會讓流程當掉"""
    reply = {"summaries": "不是 list", "topics": [None, {"text": "x"}, {"segment_ids": ["s1"]}]}
    result = analyze.run_analysis("iv1", SEGMENTS, StubLLM(reply))
    assert result.findings == []
    assert "有效出處" in result.warnings[0]


def test_llm_only_receives_redacted_text():
    segs = [{"id": "s1", "speaker": "受訪者", "text_raw": "我是王小明 A123456789",
             "text_redacted": "我是[姓名] [身分證]"}]
    stub = StubLLM({"summaries": [], "topics": []})
    analyze.run_analysis("iv1", segs, stub)
    sent = stub.calls[0]["system"] + stub.calls[0]["user"]
    assert "王小明" not in sent and "A123456789" not in sent
    assert "[姓名]" in sent
