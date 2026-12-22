"""PDF／Markdown 同源一致、中文渲染、線框圖與流程圖（AT-10、11）。"""

from __future__ import annotations

import io

from pypdf import PdfReader

from design_master.renderers.diagrams import ascii_wireframe, display_width, mermaid_flow
from design_master.renderers.markdown_renderer import parse_canonical
from tests.conftest import make_package


def _docs(ws, build):
    make_package(ws["input"])
    asm = build()
    asm.workflow.run("T-001")
    base = ws["output"] / "TEST_T-001" / "set_v1" / "02_for_selection"
    md = (base / "Product_Design_Proposals.md").read_text(encoding="utf-8")
    pdf = (base / "Product_Design_Proposals.pdf").read_bytes()
    return asm, md, pdf


def _pdf_text(pdf: bytes) -> str:
    return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(pdf)).pages)


def test_at10_markdown_and_pdf_share_ids_versions_status(ws, build):
    asm, md, pdf = _docs(ws, build)
    canonical = parse_canonical(md)
    text = _pdf_text(pdf).replace(" ", "")
    t = asm.repo.load_task("T-001")
    pset = asm.repo.load_set("T-001", 1)
    assert canonical["set_version"] == 1 and canonical["set_fingerprint"] == pset.fingerprint()
    assert canonical["research_version"] == "R1"
    for p in canonical["proposals"]:
        assert f"方案{p['proposal_id']}" in text
        for f in p["core"]["features"]:
            assert f["id"] in text, f["id"]
            assert f["id"] in md
        for s in p["ux"]["screens"]:
            assert s["id"] in text
    assert pset.fingerprint() in text
    for g in canonical["gates"]:
        assert g["status"] == "通過"
    assert "可供使用者審核與挑選" in text and "測試產物" in text


def test_at11_pdf_chinese_text_extractable_without_garbling(ws, build):
    _, md, pdf = _docs(ws, build)
    reader = PdfReader(io.BytesIO(pdf))
    assert len(reader.pages) >= 5
    text = _pdf_text(pdf)
    for phrase in ("產品設計預案", "共同規格摘要", "三方案比較", "線框圖", "使用者流程", "驗收標準", "風險與可行性"):
        assert phrase in text.replace(" ", ""), phrase
    assert "\ufffd" not in text
    fonts = set()
    for page in reader.pages:
        res = page.get("/Resources") or {}
        for f in (res.get("/Font") or {}).values():
            fonts.add(str(f.get_object().get("/BaseFont")))
    assert any("JhengHei" in f or "MingLiU" in f or "CJK" in f for f in fonts), fonts


def test_at11_wireframe_and_flow_render_in_markdown(ws, build):
    asm, md, _ = _docs(ws, build)
    pset = asm.repo.load_set("T-001", 1)
    scr = pset.get("A").ux.screens[0]
    art = ascii_wireframe(scr)
    widths = {display_width(line) for line in art.splitlines()}
    assert len(widths) == 1, "線框圖每行顯示寬度一致（中文不錯位）"
    assert "頂部導覽" in art
    assert "```mermaid" in md and "flowchart TD" in md
    flow = mermaid_flow(pset.get("A").ux.flows[0])
    assert "-->" in flow
    assert "版面結構資料（可供 Figma 重建）" in md


def test_draft_documents_marked_internal(ws, build):
    _docs(ws, build)
    draft = (ws["output"] / "TEST_T-001" / "set_v1" / "01_internal_draft" / "Product_Design_Proposals.md").read_text(encoding="utf-8")
    c = parse_canonical(draft)
    assert c["stage"] == "internal_draft"
    assert "不得提供使用者選擇" in c["stage_label"]
    status = (ws["output"] / "TEST_T-001" / "set_v1" / "01_internal_draft" / "STATUS.json").read_text(encoding="utf-8")
    assert "內部草案" in status


def test_human_proxy_label_in_documents(ws):
    """人工暫代審核在文件上必須標示「人工暫代管理大師審核」。"""
    from design_master.bootstrap import assemble
    from tests.conftest import make_settings
    from tests.doubles import MockLLM

    make_package(ws["input"])
    asm = assemble(make_settings(ws), llm=MockLLM())
    wf = asm.workflow
    wf.run("T-001")
    req = asm.review.pending()[0]
    asm.review.record_decision(req.request_id, "approve", comments="資料足夠")
    wf.run("T-001")
    req2 = asm.review.pending()[0]
    assert req2.gate == 2
    asm.review.record_decision(req2.request_id, "approve", score=90)
    rep = wf.run("T-001")
    assert rep.state == "AWAITING_HUMAN_SELECTION"
    md = (ws["output"] / "TEST_T-001" / "set_v1" / "02_for_selection" / "Product_Design_Proposals.md").read_text(encoding="utf-8")
    assert "人工暫代管理大師審核" in md
    assert "| 管理大師 |" not in md


def test_each_proposal_has_own_named_md_and_pdf(ws, build):
    """每個方案各自輸出 testN_(方案名稱).md/.pdf，只含該方案。"""
    asm, _, _ = _docs(ws, build)
    base = ws["output"] / "TEST_T-001" / "set_v1" / "02_for_selection"
    mds = sorted(base.glob("test*_(*).md"))
    pdfs = sorted(base.glob("test*_(*).pdf"))
    assert [p.name.split("_(")[0] for p in mds] == ["test1", "test2", "test3"]
    assert len(pdfs) == 3
    for i, md in enumerate(mds):
        c = parse_canonical(md.read_text(encoding="utf-8"))
        assert len(c["proposals"]) == 1
        assert c["proposals"][0]["strategy"]["name"].endswith(md.stem.split("_(", 1)[1].rstrip(")"))


def test_pdf_clean_replaces_check_marks():
    from design_master.renderers.pdf_renderer import clean

    assert clean("H1✓、H3✗") == "H1（通過）、H3（未通過）"
