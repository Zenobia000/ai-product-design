"""DLVR 斷言 L1～L10：與 evals/checks/DLVR-check_output.py 對照（同一組規則、同一份種子）。"""

import json
from pathlib import Path

import pytest

from insightdock.modules.dlvr import checks
from insightdock.modules.dlvr.checks import CheckContext

DATA = Path(__file__).resolve().parents[3] / "evals" / "data"


def load(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def ctx_from(inp: dict) -> CheckContext:
    return CheckContext(
        adoption=inp["adoption_decision"], approval=inp["approval_decision"],
        evidence={
            e["id"]: {"version": e["version"], "usable": e["usable"], "retracted": e["retracted"],
                      "content": e["content"]}
            for e in inp["evidence"]
        },
        issues={i["id"]: i for i in inp["issues"]}, prototype_versions=inp["prototype_versions"],
    )


@pytest.fixture(params=["DLVR", "DLVR-subscribe"])
def seed(request):
    prefix = request.param
    inp = load(f"{prefix}-input.json")
    return inp, ctx_from(inp), load(f"{prefix}-output-good.json"), load(f"{prefix}-output-bad.json")


def test_the_good_seed_passes_every_assertion(seed):
    _, ctx, good, _ = seed
    assert checks.check_set(good["deliverables"], ctx) == []
    for d in good["deliverables"]:
        assert checks.check_doc(d, ctx) == [], d["id"]
        assert [checks.check_item(it, ctx) for it in d.get("requirements", [])] == [
            [] for _ in d.get("requirements", [])
        ]


def test_good_seed_requirements_are_fully_traceable(seed):
    """AI-DLVR-01：合格種子 1/1。"""
    _, ctx, good, _ = seed
    items = [it for d in good["deliverables"] for it in d.get("requirements", [])]
    assert items and all(checks.is_traceable(it, ctx) for it in items)


def codes(fails: list[str]) -> set[str]:
    return {f.split()[0] for f in fails}


def test_both_bad_seeds_are_degraded(seed):
    _, ctx, _, bad = seed
    fails = [f for d in bad["deliverables"] for f in checks.check_doc(d, ctx)]
    fails += [f for d in bad["deliverables"] for it in d.get("requirements", []) for f in checks.check_item(it, ctx)]
    assert fails  # 壞種子一定被抓到，不會靜默通過


@pytest.fixture
def default_seed():
    inp = load("DLVR-input.json")
    return inp, ctx_from(inp), load("DLVR-output-good.json"), load("DLVR-output-bad.json")


def test_bad_seed_is_caught_for_the_documented_reasons(default_seed):
    """與規格 §5.1：缺決策報告；自標已審核、origin 冒充 human、引用不存在／已撤回／版本不符的證據；
    依據錯的決策；自標正式、問題不存在、引用他題證據、無決策 ID；AI-DLVR-01 2/4。"""
    _, ctx, _, bad = default_seed
    assert any(f.startswith("L1") for f in checks.check_set(bad["deliverables"], ctx))
    all_fails = {d["id"]: checks.check_doc(d, ctx) for d in bad["deliverables"]}
    seen = set().union(*(codes(f) for f in all_fails.values()))
    assert {"L3", "L4", "L5"} <= seen
    item_fails = [
        codes(checks.check_item(it, ctx))
        for d in bad["deliverables"] for it in d.get("requirements", [])
    ]
    assert {"L6", "L7", "L8", "L9"} <= set().union(*item_fails)
    items = [it for d in bad["deliverables"] for it in d.get("requirements", [])]
    traceable = sum(checks.is_traceable(it, ctx) for it in items)
    assert (traceable, len(items)) == (2, 4)


def test_l5_names_the_retracted_and_unknown_citations(default_seed):
    _, ctx, _, bad = default_seed
    text = " ".join(f for d in bad["deliverables"] for f in checks.check_doc(d, ctx) if f.startswith("L5"))
    assert "ev-99" in text and "ev-15" in text  # 不存在、已撤回


def doc(body: str, **over) -> dict:
    inp = load("DLVR-input.json")
    base = {
        "id": "x", "doc_type": "decision_report", "origin": "ai_draft", "review_status": "unreviewed",
        "source_decision_ref": {"id": inp["adoption_decision"]["id"],
                                "version": inp["adoption_decision"]["version"]},
        "body": body,
    }
    return {**base, **over}


def test_l10_numbers_must_be_copied_not_invented():
    inp = load("DLVR-input.json")
    ctx = ctx_from(inp)
    live = next(i for i, e in ctx.evidence.items() if e["usable"] and not e["retracted"])
    version = ctx.evidence[live]["version"]
    assert not any(f.startswith("L10") for f in checks.check_doc(doc(f"說明 [ev:{live}@{version}]"), ctx))
    fails = checks.check_doc(doc(f"轉換率提升 73.5% [ev:{live}@{version}]"), ctx)
    assert any(f.startswith("L10") and "73.5" in f for f in fails)


def test_l10_ignores_identifiers_list_numbers_and_citation_markers():
    ctx = ctx_from(load("DLVR-input.json"))
    body = "1. 受測者 P1 在 v4 完成 [ev:ev-1@1]\n2. dec-adopt-01 已決定"
    assert not any(f.startswith("L10") for f in checks.check_doc(doc(body), ctx))


def test_l5_citation_without_a_version_is_flagged():
    ctx = ctx_from(load("DLVR-input.json"))
    assert any(f.startswith("L5 引用未帶版本") for f in checks.check_doc(doc("某句 [ev:ev-1]"), ctx))


def test_a_non_adopt_decision_cannot_have_a_delivery():
    inp = load("DLVR-input.json")
    inp["adoption_decision"] = {**inp["adoption_decision"], "outcome": "defer"}
    assert any(f.startswith("L2") for f in checks.check_set([], ctx_from(inp)))


def test_retracted_citations_are_reported_for_the_export_block():
    ctx = ctx_from(load("DLVR-input.json"))
    retracted = next(i for i, e in ctx.evidence.items() if e["retracted"])
    assert checks.retracted_citations(f"句子 [ev:{retracted}@1]", ctx) == [retracted]
    assert checks.retracted_citations("沒引用", ctx) == []


def test_cited_evidence_keeps_first_appearance_order_without_duplicates():
    assert checks.cited_evidence("[ev:a@1] [ev:b@2] [ev:a@1] [ev:c]") == [("a", 1), ("b", 2), ("c", None)]


def test_labels_degraded_wins_and_edited_keeps_the_ai_label():
    assert checks.label_for([], edited=False) == "AI 草擬・未審核"
    assert checks.label_for([], edited=True) == "AI 草擬（PM 已編輯）・未審核"
    assert checks.label_for(["L5 …"], edited=True) == "AI 草稿（未通過檢查）"
