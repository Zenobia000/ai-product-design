"""決策報告匯出：引用轉註腳，同一個版本逐字相同。"""

from insightdock.modules.dlvr import render

TEXT = {("ev-1", 1): "P1 找了一分鐘", ("ev-4", 1): "P2 沒看到入口", ("ev-21", 2): "新版順利完成"}


def describe(ev_id: str, version: int) -> str:
    return TEXT.get((ev_id, version), "（找不到這筆證據）")


def test_citations_become_numbered_footnotes_in_order_of_first_appearance():
    out = render.to_markdown("A [ev:ev-4@1]，B [ev:ev-1@1]，C [ev:ev-4@1]。", describe)
    assert out.startswith("A [^1]，B [^2]，C [^1]。")
    assert "[^1]: ev-4@1 — P2 沒看到入口" in out and "[^2]: ev-1@1 — P1 找了一分鐘" in out
    assert out.count("[^1]:") == 1  # 同一則證據只有一個註腳定義


def test_the_same_version_exports_byte_for_byte_the_same():
    body = "## 報告\n- 發現 [ev:ev-1@1]\n- 新版 [ev:ev-21@2]"
    assert render.to_markdown(body, describe) == render.to_markdown(body, describe)


def test_a_body_without_citations_is_returned_unchanged_with_one_trailing_newline():
    assert render.to_markdown("## 報告\n沒有引用\n\n", describe) == "## 報告\n沒有引用\n"


def test_an_unknown_evidence_gets_a_visible_placeholder_not_a_silent_drop():
    out = render.to_markdown("句子 [ev:ev-99@1]", describe)
    assert "[^1]: ev-99@1 — （找不到這筆證據）" in out


def test_versionless_markers_are_left_alone_for_the_checker_to_catch():
    assert "[ev:ev-1]" in render.to_markdown("句子 [ev:ev-1]", describe)
