"""依 ai-product-design/docs（PROT、CORE、ADR-003／004／006）補上的規則。

- 資料分級與模型路由：只有 exportable 走雲端；sensitive／unknown 外送 0 次；雲端失敗不自動改走地端
- Run 紀錄、PARTIAL、心跳「卡住」
- 二次確認（確認碼）與「記錄者必須是人」
- 互動原型：H1～H5、覆蓋對照、沙箱預覽、修改循環（新版本、舊版不變）、登錄、送交
"""

from __future__ import annotations

import json
import os
import time

import pytest

from design_master.core import prototype as pt
from design_master.core.errors import ConfirmationMismatch, ConfirmationRequired, GateViolation, IllegalTransition, LLMError
from design_master.core.models import CommonSpec, Hotspot, UXStage
from design_master.core.routing import CloudGuard, decide_route
from design_master.core.state import State, run_view
from design_master.ports import LLMProviderPort
from tests.conftest import drive_to_selection, make_package
from tests.doubles import MockLLM, confirm_select, select_and_handoff


class FakeCloud(LLMProviderPort):
    """雲端模型替身：記錄外送次數；fail=True 時模擬雲端不可用。"""

    mode = "test_double"
    name = "雲端替身"
    model = "fake-cloud"

    def __init__(self, fail: bool = False) -> None:
        self.inner = MockLLM()
        self.fail = fail
        self.calls = 0

    def complete(self, system, user, json_schema=None):
        self.calls += 1
        if self.fail:
            raise LLMError("模擬雲端 503")
        return self.inner.complete(system, user, json_schema)


# ---------------------------------------------------------------------------
# 路由
# ---------------------------------------------------------------------------


def test_decide_route_rules():
    assert decide_route("exportable", True).route == "cloud"
    assert decide_route("exportable", False).route == "local_gpu"
    assert decide_route("sensitive", True).route == "local_gpu"
    assert decide_route("unknown", True).route == "local_gpu"
    assert decide_route("exportable", True, "onprem").route == "local_gpu"


def test_cloud_guard_blocks_non_exportable():
    cloud = FakeCloud()
    with pytest.raises(LLMError):
        CloudGuard(cloud, "sensitive").complete("s", "u")
    assert cloud.calls == 0


def test_unknown_sensitivity_sends_nothing_to_cloud(ws, build):
    make_package(ws["input"])  # manifest 沒有 sensitivity → unknown
    cloud, local = FakeCloud(), MockLLM()
    asm = build(llm=local, cloud_llm=cloud, pdf=False)
    drive_to_selection(asm)
    t = asm.repo.load_task("T-001")
    assert cloud.calls == 0 and local.calls, "unknown 資料外送呼叫數必須為 0（NFR-PROT-02）"
    assert asm.workflow._spec(t).sensitivity == "unknown"
    assert t.latest_run("prototype_proposals").route == "local_gpu"


def test_exportable_uses_cloud(ws, build):
    make_package(ws["input"], sensitivity="exportable")
    cloud, local = FakeCloud(), MockLLM()
    asm = build(llm=local, cloud_llm=cloud, pdf=False)
    drive_to_selection(asm)
    t = asm.repo.load_task("T-001")
    assert cloud.calls > 0 and not [c for c in local.calls if c != "ping"]
    assert t.latest_run("prototype_proposals").route == "cloud"
    assert asm.repo.load_set("T-001", t.current_set_version).route == "cloud"


def test_cloud_failure_never_falls_back_automatically_then_onprem_retry(ws, build):
    make_package(ws["input"], sensitivity="exportable")
    cloud, local = FakeCloud(fail=True), MockLLM()
    asm = build(llm=local, cloud_llm=cloud, pdf=False)
    rep = asm.workflow.run("T-001")
    t = asm.repo.load_task("T-001")
    assert t.state == State.GENERATION_FAILED
    assert t.latest_run().error_code == "cloud_model_unavailable"
    assert local.calls == [], "雲端失敗後自動改走地端次數必須為 0"
    assert any("--onprem" in m for m in rep.messages)
    rep = asm.workflow.retry_generation("T-001", onprem=True, decided_by="tester")
    t = asm.repo.load_task("T-001")
    assert t.route_override == "onprem" and t.state == State.GATE2_PENDING
    run = t.latest_run("prototype_proposals")
    assert run.route == "local_gpu" and run.retry_of and run.created_by == "tester"


def test_onprem_retry_only_for_cloud_failure(ws, build):
    make_package(ws["input"])
    llm = MockLLM()
    llm.skip_req_first = 99
    asm = build(llm=llm, pdf=False)
    asm.workflow.run("T-001")
    assert asm.repo.load_task("T-001").state == State.GENERATION_FAILED
    with pytest.raises(IllegalTransition):
        asm.workflow.retry_generation("T-001", onprem=True, decided_by="tester")


# ---------------------------------------------------------------------------
# PARTIAL、Run 紀錄、心跳
# ---------------------------------------------------------------------------


def test_partial_keeps_completed_proposals_and_retry_only_reruns_failed(ws, build):
    make_package(ws["input"])
    llm = MockLLM()
    llm.fail_pid = "C"
    asm = build(llm=llm, pdf=False)
    asm.workflow.run("T-001")
    t = asm.repo.load_task("T-001")
    assert t.state == State.GENERATION_FAILED and run_view(t) == "PARTIAL"
    assert t.latest_run().completed == ["A", "B"]
    llm.fail_pid = ""
    before = len(llm.calls)
    asm.workflow.retry_generation("T-001", decided_by="tester")
    t = asm.repo.load_task("T-001")
    assert t.state == State.GATE2_PENDING
    redo = llm.calls[before:]
    assert redo.count("core") == 1 and "strategies" not in redo, "已完成的 A、B 不重跑"


def test_stalled_flag_is_derived_from_heartbeat(ws, build):
    make_package(ws["input"])
    asm = build(pdf=False)
    asm.workflow.run("T-001")
    t = asm.repo.load_task("T-001")
    run = t.latest_run()
    run.status = "RUNNING"  # 模擬程式在生成中被中斷
    asm.repo.save_task(t)
    hb = asm.repo.heartbeat_path("T-001", run.run_id)
    old = time.time() - 3600
    os.utime(hb, (old, old))
    assert "卡住" in asm.workflow.run_health(asm.repo.load_task("T-001"))


# ---------------------------------------------------------------------------
# 二次確認與人工記錄者
# ---------------------------------------------------------------------------


def test_select_requires_confirmation_code(ws, build):
    make_package(ws["input"])
    asm = build(pdf=False)
    drive_to_selection(asm)
    wf = asm.workflow
    rep = wf.select("T-001", "A", False, "tester")
    assert any("確認碼" in m and "還沒驗證" in m for m in rep.messages)
    with pytest.raises(ConfirmationRequired):
        wf.select("T-001", "A", True, "tester")
    with pytest.raises(ConfirmationMismatch):
        wf.select("T-001", "A", True, "tester", confirmation_code="CF-00000000")
    code = wf.confirmation_for_selection("T-001", "A").code
    with pytest.raises(GateViolation):
        wf.select("T-001", "A", True, "module:design", confirmation_code=code)
    assert asm.repo.load_task("T-001").state == State.AWAITING_HUMAN_SELECTION


def test_reselect_same_proposal_is_idempotent(ws, build):
    make_package(ws["input"])
    asm = build(pdf=False)
    drive_to_selection(asm)
    confirm_select(asm.workflow, "T-001", "B")
    rep = asm.workflow.select("T-001", "B", True, "tester", confirmation_code="whatever")
    assert any("reused" in m for m in rep.messages)
    assert len(asm.repo.load_task("T-001").selections) == 1


# ---------------------------------------------------------------------------
# 互動原型
# ---------------------------------------------------------------------------


def test_select_generates_checked_prototype_with_coverage(ws, build):
    make_package(ws["input"])
    asm = build(pdf=False)
    drive_to_selection(asm)
    rep = confirm_select(asm.workflow, "T-001", "B")
    t = asm.repo.load_task("T-001")
    assert t.state == State.PROTOTYPE_REVIEW
    proto = asm.workflow.current_prototype(t)
    assert proto.version == 1 and proto.origin == "ai_draft" and proto.created_by == "module:design"
    assert all(c.passed for c in proto.checks if c.rule != "H5")
    spec = asm.workflow._spec(t)
    assert [c.req_id for c in proto.coverage] == [r.id for r in spec.requirements], "覆蓋對照涵蓋每條需求（H5）"
    run = t.latest_run("generate_prototype")
    assert run.created_by == "tester" and run.status == "AWAITING_HUMAN"
    html = asm.repo.read_prototype_html("T-001", proto.prototype_id, 1)
    assert pt.DEMO_MARK in html and "Content-Security-Policy" in html
    preview = (asm.repo.prototype_dir("T-001", proto.prototype_id, 1) / "preview.html").read_text(encoding="utf-8")
    import re

    assert re.findall(r'sandbox="([^"]*)"', preview) == ["allow-scripts"], "沙箱只給 allow-scripts"
    out = ws["output"] / "TEST_T-001" / "set_v1" / "03_prototype"
    assert (out / f"{proto.prototype_id}_v1.html").exists()
    assert any("互動原型" in m for m in rep.messages)


def test_prototype_revise_writes_new_version_and_keeps_old(ws, build):
    make_package(ws["input"])
    asm = build(pdf=False)
    drive_to_selection(asm)
    confirm_select(asm.workflow, "T-001", "A")
    t = asm.repo.load_task("T-001")
    v1 = asm.workflow.current_prototype(t)
    v1_html = asm.repo.read_prototype_html("T-001", v1.prototype_id, 1)
    asm.workflow.prototype_revise("T-001", ["首頁按鈕放大"], "designer")
    t = asm.repo.load_task("T-001")
    v2 = asm.workflow.current_prototype(t)
    assert v2.version == 2 and v2.based_on_version == 1 and v2.instruction == "首頁按鈕放大"
    assert "已依設計師指示修改" in v2.ux_snapshot["design_tokens"]["style_notes"]
    assert asm.repo.read_prototype_html("T-001", v1.prototype_id, 1) == v1_html, "前一版內容不變"
    pset = asm.repo.load_set("T-001", t.current_set_version)
    assert "已依設計師指示修改" not in pset.get("A").ux.design_tokens.style_notes, "修改原型不改動已審核的方案"
    assert t.gate2_valid(pset.set_version, pset.fingerprint())


def test_designer_manual_html_is_checked(ws, build, tmp_path):
    make_package(ws["input"])
    asm = build(pdf=False)
    drive_to_selection(asm)
    confirm_select(asm.workflow, "T-001", "A")
    t = asm.repo.load_task("T-001")
    v1 = asm.workflow.current_prototype(t)
    good = asm.repo.read_prototype_html("T-001", v1.prototype_id, 1).replace("</main>", "<p>設計師加的說明</p></main>")
    f = tmp_path / "edit.html"
    f.write_text(good, encoding="utf-8")
    asm.workflow.prototype_revise("T-001", [], "designer", str(f))
    v2 = asm.workflow.current_prototype(asm.repo.load_task("T-001"))
    assert v2.origin == "designer_edit" and v2.created_by == "designer"
    f.write_text(good.replace("</body>", "<script>fetch('https://x.example')</script></body>"), encoding="utf-8")
    with pytest.raises(GateViolation):
        asm.workflow.prototype_revise("T-001", [], "designer", str(f))


def test_register_then_handoff_only_selected_and_prototype(ws, build):
    make_package(ws["input"])
    out_kw = {}
    asm = build(pdf=False, **out_kw)
    drive_to_selection(asm)
    wf = asm.workflow
    confirm_select(wf, "T-001", "C")
    with pytest.raises(GateViolation):
        wf.handoff("T-001", True, "tester", "CF-X")  # 未登錄不能送交
    rep = wf.prototype_confirm("T-001", True, "designer", wf.confirmation_for_prototype("T-001").code)
    t = asm.repo.load_task("T-001")
    reg = wf.current_prototype(t)
    assert t.state == State.PROTOTYPE_REGISTERED and reg.confirmed_by == "designer" and reg.confirmed_at
    assert reg.based_on_version == 1 and t.latest_run("generate_prototype").status == "DONE"
    rep = wf.handoff("T-001", True, "pm", wf.confirmation_for_prototype("T-001", "handoff").code)
    assert rep.state == State.HANDOFF_PENDING.value
    approved = list((ws["output"] / "TEST_T-001" / "approved").rglob("Approved_Design.md"))[0]
    md = approved.read_text(encoding="utf-8")
    assert "已登錄的互動原型" in md and reg.bundle_sha256 in md
    assert "A-FR-" not in md and "B-FR-" not in md, "未選方案（含其驗證訊息）不得混入"
    assert (approved.parent / "prototype.html").exists()
    meta = json.loads((approved.parent / "handoff.json").read_text(encoding="utf-8"))
    assert meta["prototype_version"] == reg.version and meta["decided_by"] == "pm"


def test_back_to_selection_withdraws_selection(ws, build):
    make_package(ws["input"])
    asm = build(pdf=False)
    drive_to_selection(asm)
    confirm_select(asm.workflow, "T-001", "A")
    asm.workflow.back_to_selection("T-001", "tester")
    t = asm.repo.load_task("T-001")
    assert t.state == State.AWAITING_HUMAN_SELECTION and t.selections[0].withdrawn
    select_and_handoff(asm.workflow, "T-001", "B")
    assert asm.repo.load_task("T-001").state == State.HANDOFF_PENDING


def test_llm_prototype_generator_retries_until_limit(ws, build):
    make_package(ws["input"])
    llm = MockLLM()
    llm.proto_html = "<html><body>沒有畫面也沒有標示 <img src='https://cdn.example/x.png'></body></html>"
    asm = build(llm=llm, pdf=False)
    asm.workflow.settings.prototype_generator = "llm"
    drive_to_selection(asm)
    rep = confirm_select(asm.workflow, "T-001", "A")
    t = asm.repo.load_task("T-001")
    assert t.state == State.PROTOTYPE_FAILED
    assert t.latest_run("generate_prototype").error_code == "model_output_invalid"
    assert llm.calls.count("proto_html") == asm.workflow.settings.prototype_max_rounds + 1
    assert asm.workflow.current_prototype(t) is None, "不合格的 HTML 不得寫入可服務位置"
    assert t.valid_selection(t.current_set_version, asm.repo.load_set("T-001", t.current_set_version).fingerprint())
    llm.proto_html = ""
    asm.workflow.prototype_retry("T-001", "tester")
    assert asm.repo.load_task("T-001").state == State.PROTOTYPE_REVIEW


# ---------------------------------------------------------------------------
# 純函式：H1～H5、色票、分級
# ---------------------------------------------------------------------------


def _hs(goes="UI-2"):
    return [Hotspot(hotspot_id="HS-1", screen_id="UI-1", label="下一步", goes_to=goes)]


GOOD = ('<!DOCTYPE html><html><body><p>示範資料</p><section data-screen="UI-1">'
        '<button data-hotspot="HS-1" data-goes-to="UI-2">下一步</button></section>'
        '<section data-screen="UI-2"></section></body></html>')


def test_html_checks_pass_and_fail_each_rule():
    ok = pt.check_html(GOOD, ["UI-1", "UI-2"], _hs(), [])
    assert all(c.passed for c in ok) and not pt.blocking(ok)
    bad1 = pt.check_html(GOOD, ["UI-1", "UI-2", "UI-3"], _hs(), [])
    assert [c.rule for c in bad1 if not c.passed] == ["H1"]
    bad2 = pt.check_html(GOOD, ["UI-1", "UI-2"], _hs("UI-9"), [])
    assert "H2" in [c.rule for c in bad2 if not c.passed]
    for evil in ("<img src='https://a.b/c.png'>", "<script>fetch('/x')</script>", "<script>new XMLHttpRequest()</script>",
                 "<script>new WebSocket('ws://x')</script>", "<form action='/x'></form>", "<script>eval('1')</script>"):
        res = pt.check_html(GOOD.replace("</body>", evil + "</body>"), ["UI-1", "UI-2"], _hs(), [])
        assert [c.rule for c in res if not c.passed] == ["H3"], evil
    bad4 = pt.check_html(GOOD.replace("示範資料", "內容"), ["UI-1", "UI-2"], _hs(), [])
    assert [c.rule for c in bad4 if not c.passed] == ["H4"]
    hidden = pt.check_html(GOOD.replace("<p>示範資料</p>", "<script>// 示範資料</script>"), ["UI-1", "UI-2"], _hs(), [])
    assert "H4" in [c.rule for c in hidden if not c.passed], "示範資料標示必須可見"


def test_h5_reports_missing_coverage_without_blocking():
    from design_master.core.models import CoverageItem

    cov = [CoverageItem(req_id="REQ-001", text="x", status="沒有對應畫面")]
    res = pt.check_html(GOOD, ["UI-1", "UI-2"], _hs(), cov)
    h5 = next(c for c in res if c.rule == "H5")
    assert h5.passed and h5.reasons and not pt.blocking(res)


def test_palette_normalization():
    assert pt.normalize_color("#abc") == "#AABBCC"
    assert pt.normalize_color("rgb(47, 93, 168)") == "#2F5DA8"
    assert pt.normalize_color("藍色") is None
    ux = UXStage(design_tokens={"colors": {"primary": "rgb(0,0,255)", "bad": "linear-gradient(red, blue)"}})
    assert pt.normalize_palette(ux) == ["bad=linear-gradient(red, blue)"]
    assert ux.design_tokens.colors["primary"] == "#0000FF"


def test_spec_fingerprint_backward_compatible():
    spec = CommonSpec(project_id="P", task_id="T", research_version="R1", spec_version=1)
    legacy = spec.model_dump(mode="json", exclude={"created_at", "spec_version", "human_evidence_ids", "sensitivity"})
    from design_master.core.models import content_hash

    assert spec.fingerprint() == content_hash(legacy), "未標分級的舊存檔，指紋不變，審核綁定不失效"
    assert spec.model_copy(update={"sensitivity": "exportable"}).fingerprint() != spec.fingerprint()


def test_folder_input_reads_sensitivity(ws, build):
    make_package(ws["input"], sensitivity="SENSITIVE")
    asm = build(pdf=False)
    refs = asm.research_input.list_packages().packages
    assert asm.research_input.load_package(refs[0]).sensitivity == "sensitive"


def test_stage_repair_sends_previous_output(ws, build):
    """修正時帶上一版輸出，讓模型只改列出的問題（避免每輪重寫又漏掉別的項目）。"""
    make_package(ws["input"])
    llm = MockLLM()
    llm.skip_req_first = 1  # 第一次 core 漏掉一條必要需求 → 觸發修正
    seen: list[str] = []
    orig = llm.complete

    def spy(system, user, json_schema=None):
        seen.append(user)
        return orig(system, user, json_schema)

    llm.complete = spy
    asm = build(llm=llm, pdf=False)
    drive_to_selection(asm)
    repair = [u for u in seen if "上一版有以下問題" in u]
    assert repair and "<previous_output>" in repair[0]
