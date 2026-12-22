"""2026-12-22 修正的回歸測試（修法一～六）。

背景：用萬靈藥測試資料實跑時，方案 B 因
(1) 功能引用選配功能 OPT-001 被判「引用不存在的需求」、
(2) 禁止功能以子字串比對，聲明「不涉及種植、採集」也被判違規，
而在修正次數用完後生成失敗；重試又因快取沿用同一組方向而必然再失敗。
"""

from __future__ import annotations

from design_master.core.models import InfoStatus
from design_master.core.research import build_spec, gate1_summary
from design_master.core.state import State
from design_master.core.validation import check_core, forbidden_hits, validate_set
from design_master.ports.contracts import StructuredResearch
from tests.conftest import STRUCTURED, make_package
from tests.doubles import MockLLM, ScriptedReview
from tests.test_research_and_validation import _core, _pkg

# 與萬靈藥測試資料相同的兩條禁令，加一個選配功能
FIX_STRUCTURED = {
    **STRUCTURED,
    "features": {
        "optional": [{"text": "多台機器集中管理", "status": "CONFIRMED", "source_ids": ["SRC-001"]}],
        "forbidden": [
            {"text": "自動診斷疾病或推薦用藥", "keywords": ["診斷", "推薦用藥", "疾病"], "status": "CONFIRMED",
             "source_ids": ["SRC-001"]},
            {"text": "原料種植或採集管理", "keywords": ["種植", "採集"], "status": "CONFIRMED", "source_ids": ["SRC-001"]},
        ],
    },
}


def _spec(structured=FIX_STRUCTURED):
    return build_spec(_pkg(), StructuredResearch.model_validate(structured), 1, [])


def _feat(title, desc="", req_ids=("REQ-001", "REQ-002")):
    return {"id": "FR-1", "title": title, "description": desc, "req_ids": list(req_ids)}


def _codes(issues):
    return {i.code for i in issues}


# ---------------- 修法一：選配功能 OPT 是合法引用 ----------------

def test_fix1_optional_feature_reference_is_valid():
    spec = _spec()
    assert spec.optional_features[0].id == "OPT-001"
    core = _core("A", [_feat("多台機器集中管理", req_ids=["REQ-001", "REQ-002", "OPT-001"])])
    assert "UNKNOWN_REQ_REF" not in _codes(check_core("A", core, spec))


def test_fix1_nonexistent_optional_reference_still_fails():
    spec = _spec()
    core = _core("A", [_feat("多台機器集中管理", req_ids=["REQ-001", "REQ-002", "OPT-999"])])
    issues = [i for i in check_core("A", core, spec) if i.code == "UNKNOWN_REQ_REF"]
    assert issues and issues[0].severity == "error"
    assert "OPT-999" in issues[0].message


def test_fix1_forbidden_id_is_not_a_valid_reference():
    spec = _spec()
    core = _core("A", [_feat("匯入", req_ids=["REQ-001", "REQ-002", "FBD-001"])])
    assert "UNKNOWN_REQ_REF" in _codes(check_core("A", core, spec))


# ---------------- 修法二：禁止功能比對排除否定說法 ----------------

def test_fix2_negated_mention_is_not_a_violation():
    spec = _spec()
    core = _core("A", [_feat("原料包自動辨識與效期驗證模組", "僅驗證原料包效期，不涉及原料種植、採集")])
    assert "FORBIDDEN_FEATURE" not in _codes(check_core("A", core, spec))


def test_fix2_real_violation_with_distant_negation_is_caught():
    spec = _spec()
    core = _core("A", [_feat("智慧輔助", "不需人工即可自動診斷疾病")])
    issues = [i for i in check_core("A", core, spec) if i.code == "FORBIDDEN_FEATURE"]
    assert issues and issues[0].severity == "error"
    assert "FBD-001" in issues[0].refs


def test_fix2_title_hit_without_negation_is_caught():
    spec = _spec()
    core = _core("A", [_feat("藥草種植排程")])
    assert "FORBIDDEN_FEATURE" in _codes(check_core("A", core, spec))


def test_fix2_negation_examples():
    kws = ["診斷", "推薦用藥", "疾病"]
    assert forbidden_hits("不提供疾病診斷", kws) == []
    assert forbidden_hits("本機不做推薦用藥", kws) == []
    assert forbidden_hits("不需人工即可自動診斷疾病", kws) != []
    # 句號隔開時否定不延續到下一句
    assert forbidden_hits("不連網。自動診斷疾病", kws) != []


def test_fix2_set_validation_reports_suspect_as_warning():
    """整組驗證時，禁止功能命中改列 FORBIDDEN_SUSPECT（warning），不讓整組失敗。"""
    spec = _spec()
    core = _core("A", [_feat("設備故障診斷")])
    issues = check_core("A", core, spec, forbidden_as_suspect=True)
    sus = [i for i in issues if i.code == "FORBIDDEN_SUSPECT"]
    assert sus and sus[0].severity == "warning"
    assert "FORBIDDEN_FEATURE" not in _codes(issues)


def test_fix2_fix3_persistent_hit_goes_to_gate2_instead_of_failing(ws, build):
    """AI 每次都產生含禁止詞的功能：修正用完後不中斷，疑似違反列入第二道審核資料與文件。"""
    make_package(ws["input"])
    llm = MockLLM()
    llm.inject_forbidden = "招募"
    review = ScriptedReview()
    asm = build(llm=llm, review=review)
    rep = asm.workflow.run("T-001")
    assert rep.state == State.AWAITING_HUMAN_SELECTION.value
    # 每個方案 core 都修正到上限（3 次呼叫）才放行
    assert llm.calls.count("core") == 3 * (asm.settings.repair_rounds + 1)
    report = asm.repo.task_dir("T-001") / "proposals" / "validation_v1.json"
    assert "FORBIDDEN_SUSPECT" in report.read_text(encoding="utf-8")
    gate2 = [r for r in review.requests if r.gate == 2][0]
    assert "疑似違反禁止功能" in gate2.summary_markdown
    assert "FORBIDDEN_SUSPECT" not in gate2.summary_markdown.split("## 程式驗證提醒")[1]  # 不重複列
    md = (asm.repo.task_dir("T-001") / "documents" / "set_v1" / "internal_draft" / "Product_Design_Proposals.md")
    assert "疑似違反禁止功能" in md.read_text(encoding="utf-8")


def test_fix3_gate2_summary_lists_validation_results(ws, build):
    make_package(ws["input"])
    review = ScriptedReview()
    asm = build(review=review)
    asm.workflow.run("T-001")
    gate2 = [r for r in review.requests if r.gate == 2][0]
    text = gate2.summary_markdown
    for heading in ("## ⚠ 疑似違反禁止功能", "## 程式驗證提醒", "## 三方案差異度", "## 審閱文件"):
        assert heading in text


# ---------------- 修法四：沒有關鍵詞的禁止功能不湊數 ----------------

def test_fix4_forbidden_without_keywords_is_flagged_not_faked():
    s = {**FIX_STRUCTURED, "features": {"forbidden": [
        {"text": "成品對外販售或線上商店", "keywords": [], "status": "CONFIRMED", "source_ids": ["SRC-001"]}]}}
    spec = _spec(s)
    fb = spec.forbidden_features[0]
    assert fb.keywords == []  # 不再用說明前 12 字湊關鍵詞
    flagged = [m for m in spec.missing if m.field == f"forbidden.{fb.id}.keywords"]
    assert flagged and flagged[0].severity == "normal"
    assert spec.critical_missing == []  # 不阻擋流程
    assert "無法自動檢查" in gate1_summary(spec, _pkg())


# ---------------- 修法五：重試可重新制定方向 ----------------

def test_fix5_retry_reuses_strategies_by_default(ws, build):
    make_package(ws["input"])
    llm = MockLLM()
    llm.same_proposals = True
    asm = build(llm=llm)
    assert asm.workflow.run("T-001").state == State.GENERATION_FAILED.value
    asm.workflow.retry_generation("T-001")
    assert llm.calls.count("strategies") == 1


def test_fix5_retry_with_fresh_strategies_rebuilds(ws, build):
    make_package(ws["input"])
    llm = MockLLM()
    llm.same_proposals = True
    asm = build(llm=llm)
    assert asm.workflow.run("T-001").state == State.GENERATION_FAILED.value
    llm.same_proposals = False
    rep = asm.workflow.retry_generation("T-001", fresh_strategies=True)
    assert llm.calls.count("strategies") == 2
    assert rep.state == State.GATE2_PENDING.value
    assert asm.repo.load_task("T-001").strategy_round == 1
    assert asm.workflow.run("T-001").state == State.AWAITING_HUMAN_SELECTION.value


# ---------------- 修法六：失敗的 AI 輸出會保存 ----------------

def test_fix6_failed_stage_output_is_saved(ws, build):
    make_package(ws["input"])
    llm = MockLLM()
    llm.skip_req_first = 1  # 方案 A 的 core 第一次漏掉必要需求
    asm = build(llm=llm)
    asm.workflow.run("T-001")
    failed = asm.repo.task_dir("T-001") / "generation_cache" / "failed"
    files = sorted(p.name for p in failed.glob("*.json"))
    assert any(n.endswith("-A-core-try1.json") for n in files), files
    data = (failed / next(n for n in files if n.endswith("-A-core-try1.json"))).read_text(encoding="utf-8")
    assert "沒有被任何功能涵蓋" in data  # 存了當次的問題說明
    assert '"output"' in data and '"issues"' in data  # 與 AI 原始輸出
    # 失敗輸出不會被當成快取載入：最後 A 仍正常完成
    assert asm.repo.load_task("T-001").state == State.AWAITING_HUMAN_SELECTION


def test_spec_status_unchanged_for_normal_data():
    """既有資料（禁止功能有關鍵詞）不會多出提醒。"""
    spec = _spec()
    assert not [m for m in spec.missing if m.field.startswith("forbidden.")]
    assert all(r.status != InfoStatus.CONFLICT for r in spec.requirements)
    assert validate_set([], spec, 0.35).passed
