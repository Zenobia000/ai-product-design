"""研究驗證、共同規格、方案驗證（AT-01、07、08、12）。"""

from __future__ import annotations

from design_master.core.ids import IdMap, normalize_core
from design_master.core.llm import StructuredLLM
from design_master.core.models import CoreStage, InfoStatus
from design_master.core.research import build_spec, extract_structured, normalize_glossary, validate_package
from design_master.core.state import State
from design_master.core.validation import check_core, diversity, validate_set
from design_master.ports.contracts import ResearchPackage, SourceDocument, StructuredResearch
from tests.conftest import STRUCTURED, make_package
from tests.doubles import MockLLM, ScriptedReview


def _pkg(**kw) -> ResearchPackage:
    base = dict(project_id="P", task_id="T", research_version="R1", produced_by="research_master",
                sources=[SourceDocument(source_id="SRC-001", title="x", text="內容")], is_test=True)
    base.update(kw)
    return ResearchPackage(**base)


# ---------------- AT-01 ----------------

def test_at01_missing_version_and_sources_are_critical():
    missing, errors = validate_package(_pkg(research_version="", sources=[]))
    fields = {m.field for m in missing if m.severity == "critical"}
    assert {"research_version", "sources"} <= fields
    assert not errors


def test_at01_format_error_duplicate_source_ids():
    s = SourceDocument(source_id="SRC-001", text="a")
    _, errors = validate_package(_pkg(sources=[s, s]))
    assert any("重複" in e for e in errors)


def test_at01_missing_goals_users_required_are_critical():
    spec = build_spec(_pkg(), StructuredResearch(), 1, [])
    crit = {m.field for m in spec.critical_missing}
    assert {"product_goals", "target_users", "required_features"} <= crit
    normal = {m.field for m in spec.missing if m.severity == "normal"}
    assert "constraints.budget" in normal


def test_at01_conflict_required_vs_forbidden():
    s = StructuredResearch.model_validate({
        **STRUCTURED,
        "business_requirements": STRUCTURED["business_requirements"] + [
            {"text": "自動招募受訪者", "priority": "must", "status": "CONFIRMED", "source_ids": ["SRC-001"]}],
    })
    spec = build_spec(_pkg(), s, 1, [])
    assert spec.conflicts
    assert any(r.status == InfoStatus.CONFLICT for r in spec.requirements)


def test_at01_workflow_missing_critical_waits_and_requests_supplement(ws, build):
    make_package(ws["input"], structured=False, sources=[])
    asm = build()
    rep = asm.workflow.run("T-001")
    assert rep.state == State.AWAITING_RESEARCH.value
    t = asm.repo.load_task("T-001")
    assert t.supplements and t.supplements[0].origin == "validation"
    assert not t.gate1, "關鍵缺失時不得送第一道審核"


def test_at01_workflow_format_error_input_invalid(ws, build):
    d = make_package(ws["input"])
    import json

    m = json.loads((d / "research_manifest.json").read_text(encoding="utf-8"))
    m["sources"].append({"source_id": "SRC-002", "file": "missing.md"})
    (d / "research_manifest.json").write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
    asm = build()
    rep = asm.workflow.run("T-001")
    assert rep.state == State.INPUT_INVALID.value


def test_invalid_source_refs_are_removed_and_reported():
    s = StructuredResearch.model_validate({**STRUCTURED, "product_goals": [
        {"text": "目標", "status": "CONFIRMED", "source_ids": ["SRC-999"]}]})
    spec = build_spec(_pkg(), s, 1, [])
    assert spec.product_goals[0].source_ids == []
    assert spec.product_goals[0].status == InfoStatus.INFERRED  # 沒有來源不可 CONFIRMED
    assert any("SRC-999" in m.message for m in spec.missing)


def test_ids_and_merge_and_glossary():
    spec = build_spec(_pkg(), StructuredResearch.model_validate(STRUCTURED), 1, [])
    assert [r.id for r in spec.requirements] == ["REQ-001", "REQ-002", "REQ-003"]
    assert spec.forbidden_features[0].id == "FBD-001"
    terms = normalize_glossary([
        *spec.glossary,
        *StructuredResearch.model_validate({"glossary": [{"term": "訪談逐字稿", "english": "transcript"}]}).glossary,
    ])
    assert len(terms) == 1 and "訪談逐字稿" in terms[0].aliases


def test_extraction_from_unstructured_documents_marks_sources():
    pkg = _pkg(sources=[SourceDocument(source_id="SRC-001", text="# 文件\n研究員要匯入逐字稿。")])
    llm = StructuredLLM(MockLLM())
    s = extract_structured(pkg, llm)
    spec = build_spec(pkg, s, 1, [])
    assert spec.requirements and all(r.source_ids == ["SRC-001"] for r in spec.requirements)
    assert not spec.critical_missing


def test_unstructured_package_goes_through_llm_extraction(ws, build):
    make_package(ws["input"], structured=False)
    llm = MockLLM()
    asm = build(llm=llm, review=ScriptedReview())
    asm.workflow.run("T-001")
    assert llm.calls[0] == "extract"


# ---------------- AT-07 / AT-08 / AT-12 ----------------

def _spec():
    return build_spec(_pkg(), StructuredResearch.model_validate(STRUCTURED), 1, [])


def _core(pid, feats, acs=None, compliance=True):
    core = CoreStage.model_validate({
        "overview": "x",
        "features": feats,
        "acceptance": acs if acs is not None else [{"id": f"AC-{i}", "feature_id": f["id"], "given": "g", "when": "w", "then": "t"}
                                                   for i, f in enumerate(feats, 1)],
        "constraint_compliance": [{"constraint_id": "CON-001", "approach": "a"}, {"constraint_id": "CON-002", "approach": "b"}] if compliance else [],
    })
    normalize_core(core, IdMap(pid))
    return core


def test_at07_must_requirement_not_covered():
    spec = _spec()
    core = _core("A", [{"id": "FR-1", "title": "匯入", "req_ids": ["REQ-001"]}])
    codes = {i.code for i in check_core("A", core, spec)}
    assert "REQ_NOT_COVERED" in codes


def test_at07_forbidden_feature_detected():
    spec = _spec()
    core = _core("A", [{"id": "FR-1", "title": "受訪者招募", "req_ids": ["REQ-001", "REQ-002"]}])
    assert "FORBIDDEN_FEATURE" in {i.code for i in check_core("A", core, spec)}


def test_at07_hard_constraint_must_be_addressed():
    spec = _spec()
    core = _core("A", [{"id": "FR-1", "title": "匯入", "req_ids": ["REQ-001", "REQ-002"]}], compliance=False)
    assert "HARD_CONSTRAINT_UNADDRESSED" in {i.code for i in check_core("A", core, spec)}


def test_at07_feature_without_acceptance():
    spec = _spec()
    core = _core("A", [{"id": "FR-1", "title": "匯入", "req_ids": ["REQ-001", "REQ-002"]}], acs=[])
    assert "FEATURE_NO_AC" in {i.code for i in check_core("A", core, spec)}


def test_at07_generation_repairs_uncovered_requirement(ws, build):
    make_package(ws["input"])
    llm = MockLLM()
    llm.skip_req_first = 1
    asm = build(llm=llm)
    rep = asm.workflow.run("T-001")
    assert rep.state == State.AWAITING_HUMAN_SELECTION.value
    assert llm.calls.count("core") == 4  # A 第一次漏需求 → 修正 1 次


def test_at08_low_diversity_fails_and_never_falls_back(ws, build):
    make_package(ws["input"])
    llm = MockLLM()
    llm.same_proposals = True
    asm = build(llm=llm)
    rep = asm.workflow.run("T-001")
    assert rep.state == State.GENERATION_FAILED.value
    t = asm.repo.load_task("T-001")
    assert "差異度" in t.last_error
    assert t.current_set_version is None
    assert not (ws["output"] / "TEST_T-001").exists(), "不合格方案不得輸出"


def test_at12_ids_unique_prefixed_and_trace_complete(ws, build):
    make_package(ws["input"])
    asm = build()
    asm.workflow.run("T-001")
    t = asm.repo.load_task("T-001")
    pset = asm.repo.load_set("T-001", 1)
    spec = asm.workflow._spec(t)
    report = validate_set(pset.proposals, spec, 0.35)
    assert report.passed, report.issues
    a = pset.get("A")
    ids = [f.id for f in a.core.features] + [s.id for s in a.ux.screens] + [c.id for c in a.ux.components]
    assert len(ids) == len(set(ids))
    assert all(i.startswith("A-") for i in ids)
    from design_master.core.validation import trace_chain

    rows = [r for r in trace_chain(a, spec) if r["req"] in ("REQ-001", "REQ-002")]
    assert all(r["fr"] and r["ui"] and r["cmp"] and r["ac"] for r in rows)


def test_at12_duplicate_and_dangling_ids_detected(ws, build):
    make_package(ws["input"])
    asm = build()
    asm.workflow.run("T-001")
    t = asm.repo.load_task("T-001")
    pset = asm.repo.load_set("T-001", 1)
    spec = asm.workflow._spec(t)
    a = pset.get("A")
    a.ux.screens[0].feature_ids.append("A-FR-999")
    a.core.acceptance[0].id = a.core.acceptance[1].id
    codes = {i.code for i in validate_set(pset.proposals, spec, 0.35).issues}
    assert "DANGLING_REF" in codes and "DUPLICATE_ID" in codes


def test_diversity_metric_orders_correctly(ws, build):
    make_package(ws["input"])
    asm = build()
    asm.workflow.run("T-001")
    pset = asm.repo.load_set("T-001", 1)
    a, b = pset.get("A"), pset.get("B")
    assert diversity(a, a) == 0
    assert diversity(a, b) > 0.35
