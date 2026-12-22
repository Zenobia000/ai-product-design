"""Temporary_Integration.md §6 驗收：TMP-02～TMP-12（TMP-01 見 test_architecture.py）。

替代端點皆為隔離測試替身，不代表已與正式研究大師／管理大師／開發大師整合。
"""

from __future__ import annotations

import hashlib
import importlib
import json
import sys
from pathlib import Path

import pytest

from design_master.bootstrap import AdapterConfigError, assemble
from design_master.core.state import State
from design_master.ports.contracts import ResearchPackage, SourceDocument, StructuredResearch
from tests.conftest import STRUCTURED, make_package, make_settings
from tests.doubles import select_and_handoff, confirm_select, MemoryOutput, MemoryResearchInput, MockLLM, ScriptedReview

WORKSPACE = Path(__file__).resolve().parents[2]


def _hash_tree(root: Path) -> dict[str, str]:
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob("*")) if p.is_file()}


def _mem_package(task="T-001", version="R1") -> ResearchPackage:
    return ResearchPackage(project_id="P-TEST", task_id=task, research_version=version, produced_by="research_master",
                           sources=[SourceDocument(source_id="SRC-001", title="測試", text="格式測試資料")],
                           structured=StructuredResearch.model_validate(STRUCTURED), is_test=True,
                           received_via="記憶體替代端點")


def test_tmp02_reads_real_files_without_modifying(ws, build):
    d = make_package(ws["input"])
    before = _hash_tree(ws["input"])
    mtimes = {p: p.stat().st_mtime_ns for p in d.iterdir()}
    asm = build()
    asm.workflow.run("T-001")
    assert _hash_tree(ws["input"]) == before, "不得改寫上游原檔"
    assert {p: p.stat().st_mtime_ns for p in d.iterdir()} == mtimes
    t = asm.repo.load_task("T-001")
    snap = asm.repo.load_research("T-001", "R1")
    assert snap.sources[0].sha256 == hashlib.sha256((d / "brief.md").read_bytes()).hexdigest()
    assert "暫時研究輸入資料夾" in snap.received_via and t.current_research_version == "R1"


def test_tmp03_empty_folder_waits_and_never_fabricates(ws, build):
    asm = build()
    rep = asm.workflow.run()
    assert rep.state == "NO_TASK"
    assert any("沒有資料" in m for m in rep.messages)
    assert not list(ws["output"].iterdir())
    # 有檔案但沒有 manifest：回報無法確認任務，不自行生成
    (ws["input"] / "notes.md").write_text("零散筆記", encoding="utf-8")
    rep = asm.workflow.run()
    assert rep.state == "NO_TASK" and any("research_manifest.json" in m for m in rep.messages)


def test_tmp03_real_workspace_input_folder_is_read_only(fs_watch, tmp_path):
    """唯讀檢查真實的 fake_researcher_agent/：能列出、空資料夾時回報等待、絕不寫入。"""
    real_in = WORKSPACE / "fake_researcher_agent"
    assert real_in.exists()
    before = _hash_tree(real_in)
    from design_master.adapters.temporary.folder_input import FolderInputAdapter

    listing = FolderInputAdapter(real_in).list_packages()
    if not before:
        assert listing.status == "empty"
    store = tmp_path / "s"
    settings = make_settings({"root": tmp_path, "input": real_in, "output": tmp_path / "o", "storage": store})
    asm = assemble(settings, review=ScriptedReview(), llm=MockLLM(), pdf_renderer=None)
    fs_watch.start(real_in)
    rep = asm.workflow.run()
    hits = fs_watch.stop()
    assert all(ev in ("os.listdir", "os.scandir", "open") for ev, _ in hits)
    assert not any(ev == "open" and "w" in str(p) for ev, p in hits)
    assert _hash_tree(real_in) == before
    if not before:
        assert rep.state == "NO_TASK"


def test_tmp04_outputs_pdf_md_same_source(ws, build):
    make_package(ws["input"])
    asm = build()
    asm.workflow.run("T-001")
    base = ws["output"] / "TEST_T-001" / "set_v1"
    for stage in ("01_internal_draft", "02_for_selection"):
        assert (base / stage / "Product_Design_Proposals.pdf").stat().st_size > 10_000
        assert (base / stage / "Product_Design_Proposals.md").exists()


def test_tmp05_gate2_rejected_drafts_not_offered(ws, build):
    make_package(ws["input"])
    review = ScriptedReview({1: [{"decision": "approve"}],
                             2: [{"decision": "reject", "score": 50, "supplement_requests": ["補充競品"]}]})
    asm = build(review=review)
    rep = asm.workflow.run("T-001")
    assert rep.state == State.AWAITING_RESEARCH.value
    assert (ws["output"] / "TEST_T-001" / "set_v1" / "01_internal_draft").exists()
    assert not (ws["output"] / "TEST_T-001" / "set_v1" / "02_for_selection").exists()
    t = asm.repo.load_task("T-001")
    assert t.supplements[-1].origin == "gate2" and t.supplements[-1].ack_status == "recorded_waiting_manual"


def test_tmp07_formal_modes_report_not_ready_and_touch_no_temp_dirs(ws, fs_watch):
    make_package(ws["input"])
    settings = make_settings(ws, research_input_mode="formal", design_output_mode="formal", review_mode="formal")
    asm = assemble(settings, llm=MockLLM(), pdf_renderer=None)
    fs_watch.start(ws["input"], ws["output"])
    rep = asm.workflow.run("T-001")
    hits = fs_watch.stop()
    assert hits == [], f"正式模式不得讀寫暫時目錄：{hits}"
    assert any("尚未實作" in m or "未就緒" in m for m in rep.messages)
    assert asm.research_input.mode == "formal" and asm.output.mode == "formal" and asm.review.mode == "formal"


def test_tmp07_formal_review_not_ready_pauses_instead_of_skipping(ws):
    make_package(ws["input"])
    settings = make_settings(ws, review_mode="formal")
    asm = assemble(settings, llm=MockLLM(), pdf_renderer=None)
    rep = asm.workflow.run("T-001")
    assert rep.state == State.PAUSED.value
    t = asm.repo.load_task("T-001")
    assert t.state_before_pause == State.SPEC_DRAFTED and not t.gate1
    assert not list(ws["output"].iterdir())


def test_tmp08_replace_input_only_output_still_temporary(ws, fs_watch):
    mem = MemoryResearchInput([_mem_package()])
    settings = make_settings(ws)
    asm = assemble(settings, research_input=mem, review=ScriptedReview(), llm=MockLLM())
    fs_watch.start(ws["input"])
    rep = asm.workflow.run("T-001")
    hits = fs_watch.stop()
    assert rep.state == State.AWAITING_HUMAN_SELECTION.value
    assert hits == [], f"已替換的暫時輸入目錄不得被存取：{hits}"
    assert (ws["output"] / "TEST_T-001" / "set_v1" / "02_for_selection" / "Product_Design_Proposals.md").exists()
    assert "記憶體替代端點" in asm.repo.load_research("T-001", "R1").received_via


def test_tmp09_replace_output_only_input_still_temporary(ws, fs_watch):
    make_package(ws["input"])
    out = MemoryOutput()
    settings = make_settings(ws)
    asm = assemble(settings, output=out, review=ScriptedReview(), llm=MockLLM())
    fs_watch.start(ws["output"])
    rep = asm.workflow.run("T-001")
    rep = select_and_handoff(asm.workflow, "T-001", "A")
    hits = fs_watch.stop()
    assert hits == [], f"已替換的暫時輸出目錄不得被存取：{hits}"
    assert rep.state == State.HANDOFF_PENDING.value
    # 原型 v1（AI 產生）與 v2（人登錄）各發布一次
    assert [p.stage for p in out.published] == ["internal_draft", "for_selection", "prototype", "prototype"]
    assert not list(ws["output"].iterdir())


class _BlockTemporary:
    """模擬刪除暫時 Adapter 模組：任何 import design_master.adapters.temporary.* 都失敗。"""

    def find_spec(self, name, path=None, target=None):
        if name.startswith("design_master.adapters.temporary"):
            raise ImportError(f"{name} 已被移除（測試）")
        return None


def test_tmp10_core_runs_with_temporary_modules_removed(ws, tmp_path):
    saved = {k: v for k, v in sys.modules.items() if k.startswith("design_master.adapters.temporary")}
    for k in saved:
        del sys.modules[k]
    blocker = _BlockTemporary()
    sys.meta_path.insert(0, blocker)
    try:
        with pytest.raises(ImportError):
            importlib.import_module("design_master.adapters.temporary.folder_input")
        # 設定檔中完全不含 temporary；改用實作相同契約的替代端點
        registry = {
            "research_input": {"replacement": "tests.doubles:MemoryResearchInput"},
            "review": {"replacement": "tests.doubles:ScriptedReview"},
            "design_output": {"replacement": "tests.doubles:MemoryOutput"},
            "llm": {},
        }
        reg_file = tmp_path / "adapters.json"
        reg_file.write_text(json.dumps(registry), encoding="utf-8")
        settings = make_settings(ws, adapters_file=reg_file, research_input_mode="replacement",
                                 design_output_mode="replacement", review_mode="replacement", llm_provider="disabled")
        asm = assemble(settings, llm=MockLLM())
        asm.research_input.packages.append(_mem_package())  # type: ignore[attr-defined]
        rep = asm.workflow.run("T-001")
        assert rep.state == State.AWAITING_HUMAN_SELECTION.value, rep.messages
        rep = select_and_handoff(asm.workflow, "T-001", "B")
        rep = asm.workflow.check_handoff("T-001")
        assert rep.state == State.HANDED_OFF.value
        assert not any(k.startswith("design_master.adapters.temporary") for k in sys.modules)
        assert asm.repo.load_task("T-001").is_test, "隔離測試必須標為測試，不得當正式整合"
        # 選了已不存在的 temporary 模式 → 明確的設定錯誤，而不是無意義崩潰
        bad = make_settings(ws, research_input_mode="temporary")
        with pytest.raises(AdapterConfigError):
            assemble(bad, llm=MockLLM())
    finally:
        sys.meta_path.remove(blocker)
        sys.modules.update(saved)


def test_tmp11_disabled_input_waits_without_access(ws, fs_watch):
    make_package(ws["input"])
    settings = make_settings(ws, research_input_mode="disabled")
    asm = assemble(settings, review=ScriptedReview(), llm=MockLLM(), pdf_renderer=None)
    fs_watch.start(ws["input"])
    rep = asm.workflow.run()
    hits = fs_watch.stop()
    assert hits == []
    assert rep.state in ("NO_TASK",) and any("停用" in m for m in rep.messages)


def test_tmp11_disabled_output_no_fake_handoff(ws, fs_watch):
    make_package(ws["input"])
    settings = make_settings(ws, design_output_mode="disabled")
    asm = assemble(settings, review=ScriptedReview(), llm=MockLLM())
    fs_watch.start(ws["output"])
    rep = asm.workflow.run("T-001")
    assert rep.state == State.AWAITING_HUMAN_SELECTION.value
    assert any("輸出端未配置" in m for m in rep.messages)
    rep = select_and_handoff(asm.workflow, "T-001", "A")
    hits = fs_watch.stop()
    assert hits == []
    assert rep.state == State.HANDOFF_PENDING.value
    t = asm.repo.load_task("T-001")
    assert t.handoffs[-1].status == "not_configured"
    assert any("未配置" in m for m in rep.messages)
    assert list((asm.repo.task_dir("T-001") / "selected").rglob("Approved_Design.md")), "選定方案仍需在內部暫存"


def test_tmp12_switch_adapters_preserves_state_and_no_duplicate_handoff(ws):
    make_package(ws["input"])
    settings = make_settings(ws, design_output_mode="disabled")
    review = ScriptedReview()
    asm = assemble(settings, review=review, llm=MockLLM())
    asm.workflow.run("T-001")
    select_and_handoff(asm.workflow, "T-001", "A")
    before_input = _hash_tree(ws["input"])
    t_before = asm.repo.load_task("T-001")
    assert t_before.state == State.HANDOFF_PENDING and t_before.handoffs[-1].status == "not_configured"

    # 切換：輸入改為替代端點、輸出改為可確認接收的替代端點
    out = MemoryOutput(accept_on_check=True)
    asm2 = assemble(make_settings(ws), research_input=MemoryResearchInput([]), output=out, review=review, llm=MockLLM())
    rep = asm2.workflow.check_handoff("T-001")  # 重送同一選擇
    assert len(out.handoffs) == 1
    rep = asm2.workflow.check_handoff("T-001")
    assert rep.state == State.HANDED_OFF.value
    rep = asm2.workflow.check_handoff("T-001")
    assert len(out.handoffs) == 1, "不得重複交接"
    t = asm2.repo.load_task("T-001")
    assert t.selections == t_before.selections, "既有選擇不得遺失"
    assert t.current_set_version == t_before.current_set_version
    assert asm2.repo.load_set("T-001", 1) is not None and asm2.repo.load_research("T-001", "R1") is not None
    assert _hash_tree(ws["input"]) == before_input, "不得刪除或改寫使用者輸入"
