"""交付草稿的提示詞與輸出 schema。"""

from insightdock.modules.dlvr import prompt

ISSUES = [{"id": "issue-1", "title": "找不到入口", "evidence_ids": ["ev-1", "ev-15", "ev-4"]}]
EVIDENCE = [{"id": "ev-1", "content": "P1 找了 30 秒"}, {"id": "ev-4", "content": "P2 沒看到"}]


def parts():
    return prompt.build(
        decision_outcome="adopt", decision_reason="複測 4／5", issues=ISSUES, evidence=EVIDENCE
    )


def test_only_live_evidence_is_shown_to_the_model_never_the_retracted_id():
    p = parts()
    assert "ev-15" not in p.user  # 已撤回的 ID 會被模型照抄進草稿（T45 實測）
    assert "ev-1：P1 找了 30 秒" in p.user and "證據：ev-1、ev-4" in p.user
    assert "採用決策：adopt（理由：複測 4／5）" in p.user


def test_requirement_items_can_only_cite_the_issues_own_live_evidence():
    req = parts().schema["properties"]["requirements"]["items"]["properties"]
    assert req["evidence_ids"]["items"]["enum"] == ["ev-1", "ev-4"]
    assert req["issue_id"]["enum"] == ["issue-1"]
    assert req["evidence_ids"]["maxItems"] == 2  # 防止小模型無限重複同一個 ID


def test_model_only_writes_three_bodies_and_the_requirement_choices():
    assert sorted(parts().schema["properties"]) == [
        "decision_report", "exec_summary", "requirements", "requirements_body",
    ]
    assert parts().schema["additionalProperties"] is False


def test_system_prompt_keeps_the_hard_constraints():
    system = parts().system
    for must in ("數字只能照抄", "[ev:證據ID]", "草稿", "繁體中文", "JSON", "限制"):
        assert must in system


def test_add_versions_normalizes_known_ids_and_leaves_unknown_ones_for_the_checker():
    versions = {"ev-1": 3, "ev-21": 1}
    assert prompt.add_versions("甲 [ev:ev-1] 乙 [ev-21]", versions) == "甲 [ev:ev-1@3] 乙 [ev:ev-21@1]"
    assert prompt.add_versions("丙 [ev:ev-99]", versions) == "丙 [ev:ev-99]"  # 未知 ID 不補版本
    assert prompt.add_versions("丁 [ev:ev-1@3]", versions) == "丁 [ev:ev-1@3]"


def good() -> dict:
    return {"exec_summary": "a", "decision_report": "b", "requirements_body": "c",
            "requirements": [{"issue_id": "issue-1", "evidence_ids": ["ev-1"]}]}


def test_validate_accepts_a_good_output_and_rejects_foreign_ids_or_extra_fields():
    schema = parts().schema
    assert prompt.validate(good(), schema) == []
    foreign = good()
    foreign["requirements"][0]["evidence_ids"] = ["ev-15"]
    assert any("不在允許清單" in e for e in prompt.validate(foreign, schema))
    extra = {**good(), "status": "reviewed"}
    assert any("不允許的欄位" in e for e in prompt.validate(extra, schema))
    assert prompt.validate({**good(), "requirements": []}, schema)


def test_add_versions_splits_two_citations_squeezed_into_one_bracket():
    """T69 真模型實測：模型把兩筆證據寫成 [ev:a, ev:b]；拆成各自帶版本的引用，不讓檢查器誤判。"""
    versions = {"ev-1": 1, "ev-4": 2}
    assert prompt.add_versions("甲 [ev:ev-1, ev:ev-4]", versions) == "甲 [ev:ev-1@1] [ev:ev-4@2]"
    assert prompt.add_versions("乙 [ev:ev-1,ev:ev-4,ev:ev-99]", versions) == (
        "乙 [ev:ev-1@1] [ev:ev-4@2] [ev:ev-99]"  # 未知 ID 仍不補版本
    )
