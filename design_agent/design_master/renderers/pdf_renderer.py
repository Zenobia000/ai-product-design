"""PDF 渲染：供人類比較與選擇（FR-DM-13）。

使用 fpdf2＋中文字型（預設 Windows 微軟正黑體）。線框圖、流程圖、色票都以向量繪製，
內容與 Markdown 同源（同一份 CanonicalSpec）。
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos

from design_master.core.canonical import CanonicalSpec
from design_master.core.models import Flow, Proposal, Screen

DEFAULT_FONT_CANDIDATES = [
    ("C:/Windows/Fonts/msjh.ttc", "C:/Windows/Fonts/msjhbd.ttc"),
    ("C:/Windows/Fonts/mingliu.ttc", "C:/Windows/Fonts/mingliub.ttc"),
    ("/System/Library/Fonts/PingFang.ttc", None),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"),
]

_UNSAFE = re.compile(r"[\U00010000-\U0010FFFF\uFE0F]")
logging.getLogger("fontTools").setLevel(logging.ERROR)  # 字型子集化的無害警告


_GLYPH_MAP = str.maketrans({"✓": "（通過）", "✗": "（未通過）", "✔": "（通過）", "✘": "（未通過）"})


def clean(text: object) -> str:
    # 中文字型沒有勾叉符號，改成文字，避免 PDF 出現缺字
    return _UNSAFE.sub("", str(text if text is not None else "").translate(_GLYPH_MAP))


def find_font(explicit: str | None = None, explicit_bold: str | None = None) -> tuple[str, str | None]:
    if explicit:
        if not Path(explicit).exists():
            raise FileNotFoundError(f"找不到設定的中文字型：{explicit}")
        return explicit, explicit_bold if explicit_bold and Path(explicit_bold).exists() else None
    for regular, bold in DEFAULT_FONT_CANDIDATES:
        if Path(regular).exists():
            return regular, bold if bold and Path(bold).exists() else None
    raise FileNotFoundError("找不到可顯示中文的字型；請在 .env 設定 PDF_FONT_PATH")


class _Doc(FPDF):
    footer_text = ""

    def footer(self) -> None:
        self.set_y(-12)
        self.set_font("cjk", size=7)
        self.set_text_color(110)
        self.cell(0, 5, clean(f"{self.footer_text}　第 {self.page_no()}/{{nb}} 頁"), align="C")
        self.set_text_color(0)


class PdfRenderer:
    def __init__(self, font_path: str | None = None, bold_font_path: str | None = None) -> None:
        self.font_path, self.bold_path = find_font(font_path, bold_font_path)

    # ------------------------------------------------------------------

    def _new(self, c: CanonicalSpec) -> _Doc:
        pdf = _Doc(format="A4")
        pdf.set_margins(12, 12, 12)
        pdf.set_auto_page_break(True, margin=16)
        kw = {"collection_font_number": 0} if self.font_path.lower().endswith(".ttc") else {}
        pdf.add_font("cjk", "", self.font_path, **kw)
        if self.bold_path:
            kwb = {"collection_font_number": 0} if self.bold_path.lower().endswith(".ttc") else {}
            pdf.add_font("cjk", "B", self.bold_path, **kwb)
        else:
            pdf.add_font("cjk", "B", self.font_path, **kw)
        pdf.alias_nb_pages()
        stage = "測試產物" if c.is_test else {"internal_draft": "內部草案", "for_selection": "可供選擇", "approved": "已選定"}.get(c.stage, c.stage)
        pdf.footer_text = f"{c.project_id}／{c.task_id}｜方案組 v{c.set_version}｜{stage}"
        pdf.set_title(clean(c.document_title))
        pdf.set_creator("Design Master Agent")
        return pdf

    def _h(self, pdf: FPDF, text: str, size: int = 14, space: float = 3) -> None:
        if pdf.get_y() > pdf.h - 55:  # 避免標題孤零零留在頁尾
            pdf.add_page()
        pdf.ln(space)
        pdf.set_font("cjk", "B", size)
        pdf.multi_cell(0, size * 0.55, clean(text), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("cjk", "", 9)
        pdf.ln(1)

    def _p(self, pdf: FPDF, text: str, size: int = 9) -> None:
        if not str(text).strip():
            return
        pdf.set_font("cjk", "", size)
        pdf.multi_cell(0, size * 0.5, clean(text), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(0.8)

    def _bullets(self, pdf: FPDF, items: list[str]) -> None:
        for it in items:
            self._p(pdf, f"•  {it}")

    def _table(self, pdf: FPDF, headers: list[str], rows: list[list[object]], widths: list[float] | None = None, size: int = 7) -> None:
        if not rows:
            self._p(pdf, "（無）")
            return
        pdf.set_font("cjk", "", size)
        total = pdf.w - pdf.l_margin - pdf.r_margin
        widths = widths or [1] * len(headers)
        with pdf.table(
            col_widths=tuple(widths), width=total, line_height=size * 0.48, text_align="LEFT",
            first_row_as_headings=True, headings_style=_heading_style(),
        ) as table:
            r = table.row()
            for h in headers:
                r.cell(clean(h))
            for row in rows:
                r = table.row()
                for cell in row:
                    r.cell(clean(cell))
        pdf.ln(2)

    def _banner(self, pdf: FPDF, text: str, approved: bool) -> None:
        pdf.set_font("cjk", "B", 10)
        if approved:
            pdf.set_fill_color(225, 242, 230)
            pdf.set_draw_color(40, 130, 70)
        else:
            pdf.set_fill_color(253, 232, 230)
            pdf.set_draw_color(190, 50, 40)
        pdf.multi_cell(0, 6, clean(text), border=1, fill=True, align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_draw_color(0)
        pdf.ln(3)

    # ------------------------------------------------------------------
    # 圖形
    # ------------------------------------------------------------------

    def _wireframe(self, pdf: FPDF, screen: Screen) -> None:
        regions = [r for r in screen.layout if r.w >= 1 and r.h >= 1]
        if not regions:
            self._p(pdf, "（無線框圖資料）")
            return
        rows = max(r.y + r.h for r in regions)
        total_w = pdf.w - pdf.l_margin - pdf.r_margin
        row_h = 11 if rows <= 8 else max(6, 90 / rows)
        height = rows * row_h
        if pdf.get_y() + height + 6 > pdf.h - 16:
            pdf.add_page()
        x0, y0 = pdf.l_margin, pdf.get_y()
        col_w = total_w / 12
        pdf.set_draw_color(150)
        pdf.set_fill_color(248, 248, 250)
        pdf.rect(x0, y0, total_w, height, style="DF")
        pdf.set_draw_color(70)
        pdf.set_line_width(0.3)
        for r in regions:
            rx = x0 + max(0, r.x) * col_w
            rw = min(12 - max(0, r.x), r.w) * col_w
            ry = y0 + r.y * row_h
            rh = r.h * row_h
            pdf.set_fill_color(255, 255, 255)
            pdf.rect(rx + 0.6, ry + 0.6, rw - 1.2, rh - 1.2, style="DF")
            pdf.set_font("cjk", "B", 7)
            pdf.set_xy(rx + 1.5, ry + 1.5)
            label = clean(r.name)
            while label and pdf.get_string_width(label) > rw - 3:
                label = label[:-1]
            pdf.cell(rw - 3, 3.5, label)
            if r.component_ids and rh > 7:
                pdf.set_font("cjk", "", 6)
                pdf.set_xy(rx + 1.5, ry + 5.2)
                comp = clean("、".join(c.split("-", 1)[-1] for c in r.component_ids))
                while comp and pdf.get_string_width(comp) > rw - 3:
                    comp = comp[:-1]
                pdf.cell(rw - 3, 3, comp)
        pdf.set_line_width(0.2)
        pdf.set_draw_color(0)
        pdf.set_xy(pdf.l_margin, y0 + height + 2)
        pdf.set_font("cjk", "", 6.5)
        pdf.cell(0, 3, clean(f"線框圖：12 欄網格，{screen.viewport}"), new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(1)

    def _flow(self, pdf: FPDF, flow: Flow) -> None:
        box_w, box_h, gap = 120, 9, 4
        x = pdf.l_margin + (pdf.w - pdf.l_margin - pdf.r_margin - box_w) / 2
        ids = [s.id for s in flow.steps]
        for i, st in enumerate(flow.steps):
            if pdf.get_y() + box_h + gap > pdf.h - 18:
                pdf.add_page()
            y = pdf.get_y()
            pdf.set_fill_color(236, 243, 252)
            pdf.set_draw_color(60, 100, 160)
            pdf.rect(x, y, box_w, box_h, style="DF", round_corners=True, corner_radius=1.5)
            pdf.set_font("cjk", "", 7)
            text = clean(f"{st.id.split('-')[-1]}  {st.actor}：{st.action}" + (f"（{st.screen_id}）" if st.screen_id else ""))
            while text and pdf.get_string_width(text) > box_w - 4:
                text = text[:-1]
            pdf.set_xy(x + 2, y + 2.6)
            pdf.cell(box_w - 4, 4, text)
            branch = [n for n in st.next if n in ids and (i + 1 >= len(ids) or n != ids[i + 1])]
            if branch:
                pdf.set_font("cjk", "", 6)
                pdf.set_xy(x + box_w + 2, y + 2.6)
                pdf.cell(40, 4, clean("分支 → " + "、".join(b.split("-")[-1] for b in branch)))
            pdf.set_draw_color(60, 100, 160)
            if i + 1 < len(flow.steps):
                cx = x + box_w / 2
                pdf.line(cx, y + box_h, cx, y + box_h + gap)
                pdf.line(cx - 1.2, y + box_h + gap - 1.6, cx, y + box_h + gap)
                pdf.line(cx + 1.2, y + box_h + gap - 1.6, cx, y + box_h + gap)
            pdf.set_xy(pdf.l_margin, y + box_h + gap)
        pdf.set_draw_color(0)
        pdf.ln(2)

    def _swatches(self, pdf: FPDF, colors: dict[str, str]) -> None:
        x, y = pdf.l_margin, pdf.get_y()
        if y + 16 > pdf.h - 16:
            pdf.add_page()
            y = pdf.get_y()
        for name, value in list(colors.items())[:12]:
            m = re.match(r"#?([0-9a-fA-F]{6})", value.strip())
            if x + 30 > pdf.w - pdf.r_margin:
                x, y = pdf.l_margin, y + 16
            if m:
                h = m.group(1)
                pdf.set_fill_color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
                pdf.rect(x, y, 28, 8, style="DF")
            pdf.set_font("cjk", "", 6)
            pdf.set_xy(x, y + 8.5)
            pdf.cell(28, 3, clean(f"{name} {value}")[:22])
            x += 31
        pdf.set_xy(pdf.l_margin, y + 14)

    # ------------------------------------------------------------------
    # 方案
    # ------------------------------------------------------------------

    def _proposal(self, pdf: FPDF, p: Proposal, c: CanonicalSpec) -> None:
        spec = c.common_spec
        pdf.add_page()
        s = p.strategy
        self._h(pdf, f"方案 {p.proposal_id}：{s.name}", 16, 0)
        self._p(pdf, f"方案版本 v{p.version}（{p.origin}）｜AI 產生的設計預案（內容需經審核與人工確認）")
        v = c.visuals.get(p.proposal_id)
        if v:
            self._p(pdf, "視覺提案摘要：")
            self._table(pdf, ["項目", "內容"], [["名稱", v["name"]], ["版面", v["layout"] or "—"],
                                              ["色票", "、".join(v["palette"]) or "—"], ["元件", "、".join(v["components"]) or "—"],
                                              ["取捨", v["tradeoff"] or "—"]], [1, 5], 8)
            if v["palette"]:
                self._swatches(pdf, {f"c{i + 1}": col for i, col in enumerate(v["palette"])})
        self._table(pdf, ["項目", "內容"], [
            ["核心策略", s.strategy], ["設計理由", s.rationale], ["取捨", "；".join(s.tradeoffs)],
            ["差異", "；".join(s.differentiators)], ["最適合", s.best_for],
        ], [1, 5], 8)
        pid = p.proposal_id
        self._h(pdf, f"{pid}.1 產品概述", 11); self._p(pdf, p.core.overview)
        self._h(pdf, f"{pid}.2 開發目標", 11); self._bullets(pdf, p.core.goals)
        self._h(pdf, f"{pid}.3 目標使用者", 11); self._bullets(pdf, p.core.target_users)
        cons = {x.id: x for x in spec.constraints}
        self._h(pdf, f"{pid}.4 開發限制與遵守方式", 11)
        self._table(pdf, ["限制", "內容", "遵守方式"],
                    [[cc.constraint_id, cons[cc.constraint_id].text if cc.constraint_id in cons else "", cc.approach]
                     for cc in p.core.constraint_compliance], [1, 3, 4])
        self._h(pdf, f"{pid}.5 術語", 11)
        self._table(pdf, ["術語", "英文", "定義"], [[t.term, t.english, t.definition] for t in spec.glossary], [1.2, 1.2, 4])
        self._h(pdf, f"{pid}.6 需求對應", 11)
        self._table(pdf, ["需求", "優先", "內容", "對應功能"],
                    [[r.id, r.priority, r.text, "、".join(f.id for f in p.core.features if r.id in f.req_ids) or "—"]
                     for r in spec.requirements], [1, 0.7, 4, 1.6])
        self._h(pdf, f"{pid}.7 功能", 11)
        self._table(pdf, ["ID", "功能", "說明", "需求", "優先", "狀態"],
                    [[f.id, f.title, f.description, "、".join(f.req_ids), f.priority, f.status.value] for f in p.core.features],
                    [1.1, 1.6, 4, 1.3, 0.7, 1.1])
        self._h(pdf, f"{pid}.8 非功能需求", 11)
        self._table(pdf, ["ID", "類別", "場景", "指標／目標", "驗證", "狀態"],
                    [[x.id, x.category, x.scenario, f"{x.metric}／{x.target}", x.verification, x.status.value] for x in p.core.nfrs],
                    [1.1, 0.9, 2.4, 2, 2, 1.1])
        self._h(pdf, f"{pid}.9 模組結構", 11)
        self._table(pdf, ["ID", "模組", "職責", "功能"], [[m.id, m.name, m.responsibility, "、".join(m.feature_ids)] for m in p.core.modules], [1.1, 1.5, 4, 2])
        self._h(pdf, f"{pid}.10 介面清單", 11)
        self._table(pdf, ["ID", "介面", "用途", "功能"], [[x.id, x.name, x.purpose, "、".join(x.feature_ids)] for x in p.ux.screens], [1.1, 1.6, 4, 2])
        self._h(pdf, f"{pid}.11 UI/UX 與線框圖", 11)
        for scr in p.ux.screens:
            self._h(pdf, f"{scr.id} {scr.name}", 9.5, 1)
            self._p(pdf, scr.purpose, 8)
            self._wireframe(pdf, scr)
            self._table(pdf, ["狀態", "畫面表現"], [[k, v] for k, v in scr.states.items()], [1, 6], 7)
        self._h(pdf, "元件", 10)
        self._table(pdf, ["ID", "元件", "類型", "狀態", "互動"],
                    [[x.id, x.name, x.type, "、".join(x.states), "、".join(x.interactions)] for x in p.ux.components], [1.2, 1.5, 1, 2, 3])
        t = p.ux.design_tokens
        self._h(pdf, f"{pid}.12 外觀", 11)
        self._p(pdf, t.style_notes)
        if t.colors:
            self._swatches(pdf, t.colors)
        self._table(pdf, ["Token", "值"], [[f"{cat}.{k}", v] for cat, d in (("typography", t.typography), ("spacing", t.spacing),
                                                                           ("radius", t.radius), ("shadow", t.shadow)) for k, v in d.items()], [2, 5])
        self._h(pdf, f"{pid}.13 使用者流程", 11)
        for fl in p.ux.flows:
            self._h(pdf, f"{fl.id} {fl.name}", 9.5, 1)
            self._flow(pdf, fl)
        a = p.system.architecture
        self._h(pdf, f"{pid}.14 系統與資料流", 11)
        self._p(pdf, a.summary)
        self._table(pdf, ["系統元件", "職責", "技術", "狀態"], [[x.name, x.responsibility, x.technology, x.status.value] for x in a.components], [1.6, 3, 2, 1.1])
        self._bullets(pdf, a.data_flows)
        self._h(pdf, f"{pid}.15 資料規格", 11)
        for d in p.system.data_entities:
            self._p(pdf, f"{d.id} {d.name}：{d.description}", 8.5)
            self._table(pdf, ["欄位", "型別", "必填", "說明"], [[f.name, f.type, "是" if f.required else "否", f.description] for f in d.fields], [1.6, 1, 0.6, 4])
        self._h(pdf, f"{pid}.16 初步技術", 11)
        self._table(pdf, ["領域", "選擇", "理由", "狀態"], [[x.area, x.choice, x.reason, x.status.value] for x in p.system.tech_stack], [1.2, 1.6, 4, 1.1])
        self._h(pdf, f"{pid}.17 驗收標準", 11)
        self._table(pdf, ["ID", "功能", "Given", "When", "Then"], [[x.id, x.feature_id, x.given, x.when, x.then] for x in p.core.acceptance], [1.1, 1.1, 2, 2, 2.6])
        e = p.system.estimates
        self._h(pdf, f"{pid}.18 風險與可行性", 11)
        self._table(pdf, ["ID", "風險", "可能性", "影響", "緩解", "狀態"],
                    [[r.id, r.description, r.likelihood, r.impact, r.mitigation, r.status.value] for r in p.system.risks], [1.1, 3, 0.8, 0.8, 3, 1.1])
        self._table(pdf, ["估算", "內容"], [["成本", f"{e.cost_range}［{e.status.value}］"], ["工期", f"{e.duration_range}［{e.status.value}］"],
                                            ["團隊", e.team or "—"], ["依據", e.basis or "—"]], [1, 6], 8)
        self._h(pdf, f"{pid}.19 開發範圍及順序", 11)
        self._table(pdf, ["順序", "階段", "目標", "功能"], [[ph.order, ph.name, ph.goal, "、".join(ph.feature_ids)] for ph in sorted(p.core.roadmap, key=lambda x: x.order)], [0.6, 1.5, 3, 2.5])
        self._p(pdf, "範圍外：" + ("；".join(p.core.out_of_scope) or "—"))
        self._h(pdf, f"{pid}.20 追溯與設計依據", 11)
        self._table(pdf, ["REQ", "FR", "UI", "CMP", "AC"],
                    [[r["req"], r["fr"] or "（未涵蓋）", "、".join(r["ui"]), "、".join(r["cmp"]), "、".join(r["ac"])] for r in c.traceability.get(pid, [])],
                    [1, 1.2, 2, 2.5, 2])
        self._table(pdf, ["決策", "內容", "理由", "需求"], [[d.id, d.decision, d.reason, "、".join(d.req_ids)] for d in p.system.decisions], [1.1, 3, 3, 1.2])

    # ------------------------------------------------------------------

    def render(self, c: CanonicalSpec, title: str | None = None) -> bytes:
        pdf = self._new(c)
        spec = c.common_spec
        pdf.add_page()
        pdf.set_font("cjk", "B", 20)
        pdf.multi_cell(0, 10, clean(title or c.document_title), align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_font("cjk", "", 11)
        pdf.cell(0, 7, clean(f"{c.project_id}／{c.task_id}"), align="C", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.ln(4)
        self._banner(pdf, c.stage_label, c.stage in ("for_selection", "approved") and not c.is_test)
        if c.is_test:
            self._banner(pdf, "本文件為隔離測試產物，內容、審核與選擇都不是正式結果", False)
        self._h(pdf, "文件資訊", 12)
        self._table(pdf, ["項目", "值"], [
            ["研究版本", c.research_version], ["共同規格版本", f"v{c.spec_version}（{c.spec_fingerprint}）"],
            ["方案組版本", f"v{c.set_version}（{c.set_fingerprint}）"], ["LLM 模型", c.llm_model or "—"],
            ["模型路由", c.route or "—"], ["資料分級", c.sensitivity or "—"], ["產生時間", c.generated_at],
        ], [1.5, 5], 8)
        self._h(pdf, "審核狀態", 12)
        self._table(pdf, ["審核", "狀態", "審核者", "分數", "時間", "意見"],
                    [[f"第{'一' if g.gate == 1 else '二'}道", g.status, g.reviewer_label or "—", "—" if g.score is None else g.score,
                      g.decided_at or "—", g.comments or "—"] for g in c.gates], [1, 1, 2, 0.7, 2, 3], 8)
        if c.selection:
            self._h(pdf, "使用者選擇", 12)
            self._table(pdf, ["項目", "值"], [[k, v] for k, v in c.selection.items()], [1.5, 5], 8)

        self._h(pdf, "共同規格摘要", 13)
        self._p(pdf, "產品目標：")
        self._bullets(pdf, [f"{i.id} {i.text}［{i.status.value}］" for i in spec.product_goals])
        self._p(pdf, "目標使用者：")
        self._bullets(pdf, [f"{i.id} {i.text}［{i.status.value}］" for i in spec.target_users])
        self._table(pdf, ["需求", "優先", "內容", "狀態", "來源"],
                    [[r.id, r.priority, r.text, r.status.value, ", ".join(r.source_ids)] for r in spec.requirements], [1, 0.7, 5, 1.2, 1.2])
        if spec.forbidden_features:
            self._p(pdf, "禁止功能：")
            self._bullets(pdf, [f"{f.id} {f.text}" for f in spec.forbidden_features])
        if spec.constraints:
            self._table(pdf, ["限制", "類別", "硬", "內容"], [[x.id, x.category, "是" if x.hard else "否", x.text] for x in spec.constraints], [1, 1, 0.5, 6])

        if c.comparison:
            pdf.add_page()
            self._h(pdf, "三方案比較", 14, 0)
            ids = [p.proposal_id for p in c.proposals]
            self._table(pdf, ["面向"] + [f"方案 {i}" for i in ids],
                        [[r.aspect] + [r.values.get(i, "") for i in ids] for r in c.comparison], [1.2] + [3] * len(ids), 7.5)
            if c.validation.diversity:
                self._p(pdf, "差異度（0＝相同，1＝完全不同）：" + "、".join(f"{k}：{v}" for k, v in c.validation.diversity.items()))

        for p in c.proposals:
            self._proposal(pdf, p, c)

        if c.prototype:
            pr = c.prototype
            pdf.add_page()
            self._h(pdf, "已登錄的互動原型", 14, 0)
            self._table(pdf, ["項目", "值"], [
                ["原型", f"{pr['prototype_id']} v{pr['version']}（方案 {pr['proposal_id']}）"],
                ["產生方式", pr.get("generator", "")], ["sha256", pr.get("bundle_sha256", "")],
                ["登錄者／時間", f"{pr.get('confirmed_by', '')}／{pr.get('confirmed_at', '')}"],
                ["檔案", "prototype.html（單檔，可用瀏覽器開啟）、prototype_preview.html（沙箱預覽）"],
                ["標示", "AI 產生的原型（示範資料）"]], [1.5, 5], 8)
            self._p(pdf, "靜態檢查：" + "、".join(f"{x['rule']}{'通過' if x['passed'] else '未通過'}" for x in pr.get("checks", [])))
            self._table(pdf, ["需求", "內容", "畫面", "狀態"],
                        [[x["req_id"], x["text"], "、".join(x["screen_ids"]) or "—", x["status"]] for x in pr.get("coverage", [])],
                        [1, 4, 2, 1.3], 7.5)

        pdf.add_page()
        self._h(pdf, "待確認與決策項目", 13, 0)
        self._bullets(pdf, c.decision_items or ["無"])
        self._h(pdf, "程式驗證結果", 13)
        self._p(pdf, f"結果：{'通過' if c.validation.passed else '未通過'}")
        if c.validation.issues:
            self._table(pdf, ["嚴重度", "方案", "代碼", "說明"],
                        [[i.severity, i.proposal_id or "—", i.code, i.message] for i in c.validation.issues], [1, 0.7, 2, 6])
        return bytes(pdf.output())


def _heading_style():
    from fpdf.fonts import FontFace

    return FontFace(family="cjk", emphasis="BOLD", fill_color=(232, 236, 242))
