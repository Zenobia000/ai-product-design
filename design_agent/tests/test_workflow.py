"""工作流程與審核閘門（AT-02～06、15～20）。全部使用測試替身，產物帶測試標記。"""

from __future__ import annotations

import json

import pytest

from design_master.core.errors import GateViolation, IllegalTransition
from design_master.core.state import State
from tests.conftest import make_package
from tests.doubles import MockLLM, ScriptedReview


def test_happy_path_to_handoff_pending(ws, build):
    make_package(ws["input"])
    asm = build()
    rep = asm.workflow.run("T-001")
    assert rep.state == State.AWAITING_HUMAN_SELECTION.value, rep.messages
    task = asm.repo.load_task("T-001")
    assert task.is_test
    pset = asm.repo.load_set("T-001", task.current_set_version)
    assert [p.proposal_id for p in pset.proposals] == ["A", "B", "C"]
    out = ws["output"] / "TEST_T-001" / "set_v1"
    assert (out / "01_internal_draft" / "Product_Design_Proposals.pdf").exists()
    assert (out / "02_for_selection" / "Product_Design_Proposals.md").exists()
    draft = (out / "01_internal_draft" / "Product_Design_Proposals.md").read_text(encoding="utf-8")
    assert "內部草案" in draft and "測試產物" in draft
    final = (out / "02_for_selection" / "Product_Design_Proposals.md").read_text(encoding="utf-8")
    assert "已通過兩道管理審核" in final

    rep = asm.workflow.select("T-001", "B", confirm=True, decided_by="tester")
    assert rep.state == State.HANDOFF_PENDING.value
    approved = list((ws["output"] / "TEST_T-001" / "approved").rglob("Approved_Design.md"))
    assert len(approved) == 1
    text = approved[0].read_text(encoding="utf-8")
    assert "方案 B" in text and "## 方案 A" not in text and "## 方案 C" not in text
    # 沒有開發大師接收確認時，仍要有同源 PDF 供人工檢驗
    import io

    from pypdf import PdfReader

    pdf = approved[0].with_name("Approved_Design.pdf")
    assert pdf.exists()
    pdf_text = "".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf.read_bytes())).pages).replace(" ", "")
    assert "核定設計" in pdf_text and "方案B" in pdf_text
    assert "方案A：" not in pdf_text and "方案C：" not in pdf_text
    assert "待開發大師接收" in pdf_text
    # 暫時模式沒有接收確認 → 維持待交接（AT-19、AT-20、TMP-06）
    rep = asm.workflow.check_handoff("T-001")
    assert rep.state == State.HANDOFF_PENDING.value
    sel_dir = asm.repo.task_dir("T-001") / "selected"
    assert list(sel_dir.glob("SEL-*.json")), "選定方案必須先暫存在 design_agent 內"


def test_at03_gate1_not_passed_forbids_generation(ws, build):
    make_package(ws["input"])
    review = ScriptedReview()
    review.hold = True
    llm = MockLLM()
    asm = build(review=review, llm=llm)
    rep = asm.workflow.run("T-001")
    assert rep.state == State.GATE1_PENDING.value
    assert "strategies" not in llm.calls and "core" not in llm.calls
    task = asm.repo.load_task("T-001")
    with pytest.raises(GateViolation):
        asm.workflow._generate(task, asm.workflow._spec(task), rep)


def test_at04_gate2_not_passed_forbids_human_selection(ws, build):
    make_package(ws["input"])
    review = ScriptedReview({1: [{"decision": "approve"}], 2: [{"decision": "reject", "score": 60,
                                                                 "revision_instructions": ["加強流程"]}]})
    asm = build(review=review)
    asm.workflow.run("T-001", max_steps=4)
    task = asm.repo.load_task("T-001")
    assert task.gate2 and task.gate2[0].effective_decision == "reject"
    assert task.state != State.AWAITING_HUMAN_SELECTION
    with pytest.raises(GateViolation):
        asm.workflow.select("T-001", "A", True, "tester")
    assert not (ws["output"] / "TEST_T-001" / "set_v1" / "02_for_selection").exists()


def test_gate2_high_score_with_critical_issue_is_rejected(ws, build):
    make_package(ws["input"])
    review = ScriptedReview({1: [{"decision": "approve"}],
                             2: [{"decision": "approve", "score": 99, "critical_issues": ["違反硬限制"]},
                                 {"decision": "approve", "score": 90}]})
    asm = build(review=review)
    rep = asm.workflow.run("T-001")
    task = asm.repo.load_task("T-001")
    assert task.gate2[0].effective_decision == "reject"
    assert "重大缺失" in task.gate2[0].override_reason
    assert rep.state == State.AWAITING_HUMAN_SELECTION.value  # 修正後第二輪通過
    assert task.current_set_version == 2


def test_gate2_score_below_threshold_rejected(ws, build):
    make_package(ws["input"])
    review = ScriptedReview({1: [{"decision": "approve"}], 2: [{"decision": "approve", "score": 80}, {"decision": "approve", "score": 86}]})
    asm = build(review=review)
    asm.workflow.run("T-001")
    task = asm.repo.load_task("T-001")
    assert task.gate2[0].effective_decision == "reject"
    assert task.gate2[1].effective_decision == "approve"


def test_at05_two_stage_rejection_loops_without_round_limit(ws, build):
    make_package(ws["input"], version="R1")
    review = ScriptedReview({1: [{"decision": "reject", "supplement_requests": ["補充使用者訪談"]},
                                 {"decision": "reject", "supplement_requests": ["補充預算"]},
                                 {"decision": "approve"}],
                             2: [{"decision": "reject", "score": 70}, {"decision": "reject", "score": 80},
                                 {"decision": "reject", "score": 84}, {"decision": "approve", "score": 88}]})
    asm = build(review=review)
    rep = asm.workflow.run("T-001")
    assert rep.state == State.AWAITING_RESEARCH.value
    make_package(ws["input"], version="R2")
    rep = asm.workflow.run("T-001")
    assert rep.state == State.AWAITING_RESEARCH.value
    make_package(ws["input"], version="R3")
    rep = asm.workflow.run("T-001", max_steps=40)
    assert rep.state == State.AWAITING_HUMAN_SELECTION.value, rep.messages
    task = asm.repo.load_task("T-001")
    assert len(task.gate1) == 3 and len(task.gate2) == 4
    assert [s.origin for s in task.supplements] == ["gate1", "gate1"]


def test_at02_supplement_new_version_rebuilds_spec(ws, build):
    make_package(ws["input"], version="R1", structured=True)
    review = ScriptedReview({1: [{"decision": "reject", "supplement_requests": ["補資料"]}, {"decision": "approve"}],
                             2: [{"decision": "approve", "score": 95}]})
    asm = build(review=review)
    asm.workflow.run("T-001")
    t = asm.repo.load_task("T-001")
    assert t.current_spec_version == 1 and t.state == State.AWAITING_RESEARCH
    make_package(ws["input"], version="R2")
    asm.workflow.run("T-001")
    t = asm.repo.load_task("T-001")
    assert t.current_spec_version == 2 and t.current_research_version == "R2"
    assert t.supplements[0].fulfilled_by_version == "R2"


def test_at06_spec_change_after_gate2_returns_to_gate1(ws, build):
    make_package(ws["input"], version="R1")
    asm = build()
    asm.workflow.run("T-001")
    t = asm.repo.load_task("T-001")
    assert t.state == State.AWAITING_HUMAN_SELECTION
    spec_fp_old = asm.workflow._spec(t).fingerprint()
    make_package(ws["input"], version="R2")
    review: ScriptedReview = asm.review  # type: ignore[assignment]
    review.hold = True
    rep = asm.workflow.run("T-001")
    t = asm.repo.load_task("T-001")
    assert rep.state == State.GATE1_PENDING.value
    assert not t.gate1_valid(asm.workflow._spec(t).fingerprint())
    assert t.gate1[-1].research_version == "R2"
    assert asm.workflow._spec(t).fingerprint() != spec_fp_old or t.current_spec_version == 2
    with pytest.raises(GateViolation):
        asm.workflow.select("T-001", "A", True, "tester")


def test_at15_interrupt_and_resume_does_not_regenerate(ws, build):
    make_package(ws["input"])
    review = ScriptedReview()
    review.hold = True
    llm = MockLLM()
    asm = build(review=review, llm=llm)
    asm.workflow.run("T-001")
    assert asm.repo.load_task("T-001").state == State.GATE1_PENDING
    # 模擬程序重啟：新組裝、同一 storage
    review.hold = False
    llm2 = MockLLM()
    asm2 = build(review=review, llm=llm2)
    rep = asm2.workflow.run("T-001")
    assert rep.state == State.AWAITING_HUMAN_SELECTION.value
    calls_after = len(llm2.calls)
    asm3 = build(review=review, llm=MockLLM())
    rep = asm3.workflow.run("T-001")
    assert rep.state == State.AWAITING_HUMAN_SELECTION.value
    assert asm3.llm.calls == [], "已有效的成果不應重新生成"
    assert calls_after > 0


def test_at15_resume_mid_generation_uses_stage_cache(ws, build):
    make_package(ws["input"])
    llm = MockLLM()
    asm = build(llm=llm)
    wf = asm.workflow
    # 讓生成在 B 的 ux 階段失敗（模擬中斷）
    orig = llm._ux

    def boom(user):
        if "方案 B" in user:
            raise KeyboardInterrupt
        return orig(user)

    llm._ux = boom
    with pytest.raises(KeyboardInterrupt):
        wf.run("T-001")
    t = asm.repo.load_task("T-001")
    assert t.state == State.GENERATING
    llm2 = MockLLM()
    asm2 = build(llm=llm2)
    rep = asm2.workflow.run("T-001")
    assert rep.state == State.AWAITING_HUMAN_SELECTION.value
    assert "strategies" not in llm2.calls, "已完成的策略階段應從快取載入"
    # 中斷前 A 全部與 B 的 core 已完成；恢復後只補做 B 的 ux/system 與 C 的三個階段
    assert llm2.calls == ["ux", "system", "core", "ux", "system"]


def test_at16_illegal_transition_rejected(ws, build):
    make_package(ws["input"])
    asm = build()
    asm.workflow.run("T-001")
    t = asm.repo.load_task("T-001")
    with pytest.raises(IllegalTransition):
        t.transition(State.HANDED_OFF, "跳過交接")
    with pytest.raises(IllegalTransition):
        t.transition(State.GATE1_APPROVED, "回頭")


def test_at17_mix_creates_new_version_and_requires_gate2(ws, build):
    make_package(ws["input"])
    review = ScriptedReview()
    asm = build(review=review)
    asm.workflow.run("T-001")
    review.hold = True
    rep = asm.workflow.mix("T-001", "B", ["A"], ["採用 A 的語音輸入"], "tester")
    assert rep.state == State.GATE2_PENDING.value
    t = asm.repo.load_task("T-001")
    pset = asm.repo.load_set("T-001", t.current_set_version)
    assert t.current_set_version == 2
    assert [p.proposal_id for p in pset.proposals] == ["A", "B", "C", "M1"]
    m1 = pset.get("M1")
    assert m1.origin == "mixed" and m1.derived_from == ["B", "A"]
    assert all(i.startswith("M1-") for i in [f.id for f in m1.core.features])
    with pytest.raises(GateViolation):
        asm.workflow.select("T-001", "M1", True, "tester")
    review.hold = False
    rep = asm.workflow.run("T-001")
    assert rep.state == State.AWAITING_HUMAN_SELECTION.value
    rep = asm.workflow.select("T-001", "M1", True, "tester")
    assert rep.state == State.HANDOFF_PENDING.value


def test_at18_revision_invalidates_gate2_and_old_selection(ws, build):
    make_package(ws["input"])
    review = ScriptedReview()
    asm = build(review=review)
    asm.workflow.run("T-001")
    t = asm.repo.load_task("T-001")
    old = asm.repo.load_set("T-001", 1)
    assert t.gate2_valid(1, old.fingerprint())
    review.hold = True
    asm.workflow.revise("T-001", "A", ["加入離線模式"], "tester")
    t = asm.repo.load_task("T-001")
    new = asm.repo.load_set("T-001", 2)
    assert not t.gate2_valid(new.set_version, new.fingerprint())
    assert new.get("A").version == 2
    assert t.valid_selection(new.set_version, new.fingerprint()) is None


def test_at19_at20_handoff_only_selected_and_receipt(ws, build):
    from tests.doubles import MemoryOutput

    make_package(ws["input"])
    out = MemoryOutput(accept_on_check=True)
    asm = build(output=out)
    asm.workflow.run("T-001")
    rep = asm.workflow.select("T-001", "C", confirm=True, decided_by="tester")
    assert rep.state == State.HANDOFF_PENDING.value
    assert len(out.handoffs) == 1
    md = out.handoffs[0].documents["Approved_Design.md"].decode("utf-8")
    assert "## 方案 C" in md and "## 方案 A" not in md and "## 方案 B" not in md
    rep = asm.workflow.check_handoff("T-001")
    assert rep.state == State.HANDED_OFF.value
    # 不重複交接
    t = asm.repo.load_task("T-001")
    spec, pset = asm.workflow._spec(t), asm.workflow._set(t)
    from design_master.core.workflow import RunReport

    r = RunReport("T-001", "")
    asm.workflow._handoff(t, spec, pset, t.selections[-1], r)
    assert len(out.handoffs) == 1 and "不重複交接" in r.messages[-1]


def test_select_requires_confirmation_and_cannot_be_by_agent(ws, build):
    make_package(ws["input"])
    asm = build()
    asm.workflow.run("T-001")
    rep = asm.workflow.select("T-001", "A", confirm=False, decided_by="tester")
    assert rep.state == State.AWAITING_HUMAN_SELECTION.value
    assert not asm.repo.load_task("T-001").selections


def test_test_double_review_not_accepted_for_formal_task(ws, build):
    make_package(ws["input"], is_test=False)
    asm = build()
    asm.workflow.run("T-001", max_steps=3)
    t = asm.repo.load_task("T-001")
    assert not t.is_test
    assert t.gate1[0].effective_decision == "reject"
    assert "測試替身" in t.gate1[0].override_reason


def test_reject_all_then_redo(ws, build):
    make_package(ws["input"])
    asm = build()
    asm.workflow.run("T-001")
    rep = asm.workflow.reject_all("T-001", "都不滿意", "tester")
    assert rep.state == State.ALL_REJECTED.value
    rep = asm.workflow.redo("T-001", ["更重視協作"], "tester")
    assert rep.state in (State.GATE2_PENDING.value, State.AWAITING_HUMAN_SELECTION.value)
    rep = asm.workflow.run("T-001")
    assert rep.state == State.AWAITING_HUMAN_SELECTION.value
    assert asm.repo.load_task("T-001").current_set_version == 2


def test_request_research_from_selection(ws, build):
    make_package(ws["input"])
    asm = build()
    asm.workflow.run("T-001")
    rep = asm.workflow.request_research("T-001", ["補充競品資料"], "tester")
    assert rep.state == State.AWAITING_RESEARCH.value
    t = asm.repo.load_task("T-001")
    assert t.supplements[-1].origin == "human"


def test_history_records_time_reason_versions(ws, build):
    make_package(ws["input"])
    asm = build()
    asm.workflow.run("T-001")
    t = asm.repo.load_task("T-001")
    assert len(t.history) >= 6
    for h in t.history:
        assert h.at and h.reason
    gen = [h for h in t.history if h.to_state == State.DRAFTS_READY][0]
    assert gen.research_version == "R1" and gen.spec_version == 1
    saved = json.loads((asm.repo.task_dir("T-001") / "task.json").read_text(encoding="utf-8"))
    assert saved["state"] == "AWAITING_HUMAN_SELECTION"
