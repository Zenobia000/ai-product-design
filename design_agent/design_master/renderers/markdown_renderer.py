"""Markdown 渲染：供 AI／管理大師審閱的完整可解析規格（FR-DM-14）。

文末附 Canonical Specification 的 JSON 區塊（`<!-- canonical-spec -->` 標記），
可直接解析，並保留可供 Figma 等工具重建介面的結構資料。
"""

from __future__ import annotations

import json

from design_master.core.canonical import CanonicalSpec, REVIEWER_LABELS
from design_master.core.models import Proposal
from design_master.renderers.diagrams import ascii_wireframe, mermaid_flow

CANONICAL_MARK = "<!-- canonical-spec:begin -->"
CANONICAL_END = "<!-- canonical-spec:end -->"


def _cell(text: object) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _table(headers: list[str], rows: list[list[object]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    out += ["| " + " | ".join(_cell(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def _proposal_md(p: Proposal, c: CanonicalSpec, n: int) -> list[str]:
    spec = c.common_spec
    L: list[str] = []
    s = p.strategy
    L += [f"## 方案 {p.proposal_id}：{s.name}", "", "> 🤖 AI 產生的設計預案（內容需經審核與人工確認）", ""]
    v = c.visuals.get(p.proposal_id)
    if v:
        L += ["**視覺提案摘要**（名稱、版面、色票、元件、取捨）", "",
              _table(["項目", "內容"], [["名稱", v["name"]], ["版面", v["layout"] or "—"],
                                      ["色票", "、".join(v["palette"]) or "—"], ["元件", "、".join(v["components"]) or "—"],
                                      ["取捨", v["tradeoff"] or "—"]]), ""]
    L += [f"- 方案版本：v{p.version}（{p.origin}{'，源自 ' + '、'.join(p.derived_from) if p.derived_from else ''}）"]
    L += [f"- 核心策略：{s.strategy}", f"- 設計理由：{s.rationale}", f"- 取捨：{'；'.join(s.tradeoffs)}",
          f"- 與其他方案的差異：{'；'.join(s.differentiators)}", f"- 最適合：{s.best_for}", ""]

    L += [f"### {p.proposal_id}.1 產品概述", "", p.core.overview, ""]
    L += [f"### {p.proposal_id}.2 開發目標", ""] + [f"- {g}" for g in p.core.goals] + [""]
    L += [f"### {p.proposal_id}.3 目標使用者", ""] + [f"- {u}" for u in p.core.target_users] + [""]
    L += [f"### {p.proposal_id}.4 開發限制與遵守方式", ""]
    cons = {x.id: x for x in spec.constraints}
    L += [_table(["限制", "內容", "類別", "硬限制", "本方案遵守方式"],
                 [[cc.constraint_id, cons[cc.constraint_id].text if cc.constraint_id in cons else "（未知限制）",
                   cons[cc.constraint_id].category if cc.constraint_id in cons else "",
                   "是" if cc.constraint_id in cons and cons[cc.constraint_id].hard else "否", cc.approach]
                  for cc in p.core.constraint_compliance]) if p.core.constraint_compliance else "（無）", ""]
    L += [f"### {p.proposal_id}.5 術語", ""]
    L += [_table(["術語", "英文", "定義"], [[t.term, t.english, t.definition] for t in spec.glossary]) if spec.glossary else "（沿用共同規格，無新增）", ""]
    L += [f"### {p.proposal_id}.6 需求對應", ""]
    L += [_table(["需求", "優先級", "內容", "對應功能"],
                 [[r.id, r.priority, r.text, "、".join(f.id for f in p.core.features if r.id in f.req_ids) or "—"]
                  for r in spec.requirements]), ""]
    L += [f"### {p.proposal_id}.7 功能", ""]
    L += [_table(["ID", "功能", "說明", "需求", "優先級", "類型", "狀態"],
                 [[f.id, f.title, f.description, "、".join(f.req_ids), f.priority, f.kind, f.status.value]
                  for f in p.core.features]), ""]
    L += [f"### {p.proposal_id}.8 非功能需求", ""]
    L += [_table(["ID", "類別", "場景", "指標", "目標", "驗證方式", "狀態"],
                 [[x.id, x.category, x.scenario, x.metric, x.target, x.verification, x.status.value] for x in p.core.nfrs])
          if p.core.nfrs else "（無）", ""]
    L += [f"### {p.proposal_id}.9 模組結構", ""]
    L += [_table(["ID", "模組", "職責", "功能"], [[m.id, m.name, m.responsibility, "、".join(m.feature_ids)] for m in p.core.modules])
          if p.core.modules else "（無）", ""]
    L += [f"### {p.proposal_id}.10 介面清單", ""]
    L += [_table(["ID", "介面", "用途", "功能", "元件", "視窗"],
                 [[x.id, x.name, x.purpose, "、".join(x.feature_ids), "、".join(x.component_ids), x.viewport] for x in p.ux.screens]), ""]
    L += [f"### {p.proposal_id}.11 UI/UX 與線框圖", ""]
    for scr in p.ux.screens:
        L += [f"#### {scr.id} {scr.name}", "", scr.purpose, "", "```text", ascii_wireframe(scr), "```", ""]
        L += ["操作狀態：", ""] + [f"- **{k}**：{v}" for k, v in scr.states.items()] + [""]
        layout = {"screen_id": scr.id, "viewport": scr.viewport, "grid": {"columns": 12},
                  "regions": [r.model_dump() for r in scr.layout]}
        L += ["<details><summary>版面結構資料（可供 Figma 重建）</summary>", "", "```json",
              json.dumps(layout, ensure_ascii=False, indent=1), "```", "</details>", ""]
    L += ["#### 元件", ""]
    L += [_table(["ID", "元件", "類型", "說明", "狀態", "互動", "Token"],
                 [[x.id, x.name, x.type, x.description, "、".join(x.states), "、".join(x.interactions), "、".join(x.tokens)]
                  for x in p.ux.components]) if p.ux.components else "（無）", ""]
    t = p.ux.design_tokens
    L += [f"### {p.proposal_id}.12 外觀（Design Tokens）", "", t.style_notes, ""]
    for label, d in (("色彩", t.colors), ("字體", t.typography), ("間距", t.spacing), ("圓角", t.radius), ("陰影", t.shadow)):
        if d:
            L += [f"**{label}**", "", _table(["Token", "值"], [[k, v] for k, v in d.items()]), ""]
    L += [f"### {p.proposal_id}.13 使用者流程", ""]
    for fl in p.ux.flows:
        L += [f"#### {fl.id} {fl.name}（功能：{'、'.join(fl.feature_ids) or '—'}）", "", "```mermaid", mermaid_flow(fl), "```", ""]
        L += [f"{i}. {st.actor}：{st.action}{'（' + st.screen_id + '）' if st.screen_id else ''}" for i, st in enumerate(fl.steps, 1)] + [""]
    a = p.system.architecture
    L += [f"### {p.proposal_id}.14 系統與資料流", "", a.summary, ""]
    L += [_table(["系統元件", "職責", "技術", "狀態"], [[x.name, x.responsibility, x.technology, x.status.value] for x in a.components]) if a.components else "", ""]
    L += [f"- {d}" for d in a.data_flows] + [""]
    L += [f"### {p.proposal_id}.15 資料規格", ""]
    for d in p.system.data_entities:
        L += [f"**{d.id} {d.name}**：{d.description}（功能：{'、'.join(d.feature_ids) or '—'}）", ""]
        L += [_table(["欄位", "型別", "必填", "說明"], [[f.name, f.type, "是" if f.required else "否", f.description] for f in d.fields]), ""]
    L += [f"### {p.proposal_id}.16 初步技術", ""]
    L += [_table(["領域", "選擇", "理由", "狀態"], [[x.area, x.choice, x.reason, x.status.value] for x in p.system.tech_stack])
          if p.system.tech_stack else "（無）", ""]
    L += [f"### {p.proposal_id}.17 驗收標準", ""]
    L += [_table(["ID", "功能", "Given", "When", "Then"], [[x.id, x.feature_id, x.given, x.when, x.then] for x in p.core.acceptance]), ""]
    e = p.system.estimates
    L += [f"### {p.proposal_id}.18 風險與可行性", ""]
    L += [_table(["ID", "風險", "可能性", "影響", "緩解", "狀態"],
                 [[r.id, r.description, r.likelihood, r.impact, r.mitigation, r.status.value] for r in p.system.risks]), ""]
    L += [f"- 成本估算：{e.cost_range}［{e.status.value}］", f"- 工期估算：{e.duration_range}［{e.status.value}］",
          f"- 團隊：{e.team or '—'}", f"- 估算依據：{e.basis or '—'}", ""]
    L += [f"### {p.proposal_id}.19 開發範圍及順序", ""]
    L += [_table(["順序", "階段", "目標", "功能"], [[ph.order, ph.name, ph.goal, "、".join(ph.feature_ids)] for ph in sorted(p.core.roadmap, key=lambda x: x.order)])
          if p.core.roadmap else "（無）", ""]
    L += ["**範圍外**：" + ("；".join(p.core.out_of_scope) or "—"), ""]
    L += [f"### {p.proposal_id}.20 追溯與設計依據", ""]
    L += [_table(["REQ", "FR", "UI", "CMP", "AC"],
                 [[r["req"], r["fr"] or "（未涵蓋）", "、".join(r["ui"]), "、".join(r["cmp"]), "、".join(r["ac"])]
                  for r in c.traceability.get(p.proposal_id, [])]), ""]
    L += [_table(["決策", "內容", "理由", "替代方案", "需求"],
                 [[d.id, d.decision, d.reason, "；".join(d.alternatives), "、".join(d.req_ids)] for d in p.system.decisions])
          if p.system.decisions else "", ""]
    return L


def render_markdown(c: CanonicalSpec, title: str | None = None) -> str:
    spec = c.common_spec
    L: list[str] = []
    L += [f"# {title or c.document_title}｜{c.project_id} / {c.task_id}", ""]
    L += [f"> **文件狀態：{c.stage_label}**", ""]
    if c.is_test:
        L += ["> ⚠️ 本文件為隔離測試產物，內容、審核與選擇都不是正式結果。", ""]
    L += ["## 文件資訊", ""]
    L += [_table(["項目", "值"], [
        ["專案", c.project_id], ["任務", c.task_id], ["研究版本", c.research_version],
        ["共同規格版本", f"v{c.spec_version}（{c.spec_fingerprint}）"],
        ["方案組版本", f"v{c.set_version}（{c.set_fingerprint}）"],
        ["LLM 模型", c.llm_model or "—"], ["模型路由", c.route or "—"],
        ["資料分級", c.sensitivity or "—"], ["產生時間", c.generated_at],
    ]), ""]
    L += ["## 審核狀態", ""]
    L += [_table(["審核", "狀態", "審核者", "分數", "請求 ID", "時間", "意見"],
                 [[f"第{'一' if g.gate == 1 else '二'}道", g.status, g.reviewer_label or "—",
                   "—" if g.score is None else g.score, g.request_id or "—", g.decided_at or "—", g.comments or "—"]
                  for g in c.gates]), ""]
    if c.selection:
        L += ["## 使用者選擇", ""]
        L += [_table(["項目", "值"], [[k, v] for k, v in c.selection.items()]), ""]

    L += ["## 共同規格摘要", ""]
    for label, items in (("產品目標", spec.product_goals), ("目標使用者", spec.target_users)):
        L += [f"**{label}**", ""] + [f"- {i.id} {i.text} ［{i.status.value}；{', '.join(i.source_ids) or '無來源'}］" for i in items] + [""]
    L += ["**需求**", "", _table(["ID", "優先級", "內容", "狀態", "來源"],
                                [[r.id, r.priority, r.text, r.status.value, ", ".join(r.source_ids)] for r in spec.requirements]), ""]
    if spec.forbidden_features:
        L += ["**禁止功能**", ""] + [f"- {f.id} {f.text}" for f in spec.forbidden_features] + [""]
    if spec.constraints:
        L += ["**限制**", "", _table(["ID", "類別", "硬限制", "內容", "狀態"],
                                   [[x.id, x.category, "是" if x.hard else "否", x.text, x.status.value] for x in spec.constraints]), ""]

    if c.comparison:
        ids = [p.proposal_id for p in c.proposals]
        L += ["## 方案比較", "", _table(["面向"] + [f"方案 {i}" for i in ids],
                                     [[r.aspect] + [r.values.get(i, "") for i in ids] for r in c.comparison]), ""]
        if c.validation.diversity:
            L += ["差異度（0＝相同，1＝完全不同）：" + "、".join(f"{k}：{v}" for k, v in c.validation.diversity.items()), ""]

    for n, p in enumerate(c.proposals, 1):
        L += _proposal_md(p, c, n)

    if c.prototype:
        pr = c.prototype
        L += ["## 已登錄的互動原型", "",
              _table(["項目", "值"], [
                  ["原型", f"{pr['prototype_id']} v{pr['version']}（方案 {pr['proposal_id']}）"],
                  ["產生方式", pr.get("generator", "")], ["sha256", pr.get("bundle_sha256", "")],
                  ["登錄者／時間", f"{pr.get('confirmed_by', '')}／{pr.get('confirmed_at', '')}"],
                  ["檔案", "同資料夾的 prototype.html（單檔，可直接用瀏覽器開啟）、prototype_preview.html（沙箱預覽）"],
                  ["標示", "AI 產生的原型（示範資料）"],
              ]), ""]
        L += ["**靜態檢查**", ""] + [f"- {x['rule']}：{'通過' if x['passed'] else '未通過'}"
                                   + (f"｜{'；'.join(x['reasons'])}" if x["reasons"] else "") for x in pr.get("checks", [])] + [""]
        L += ["**覆蓋對照（共同規格需求 → 畫面）**", "",
              _table(["需求", "內容", "功能", "畫面", "狀態"],
                     [[x["req_id"], x["text"], "、".join(x["feature_ids"]) or "—", "、".join(x["screen_ids"]) or "—", x["status"]]
                      for x in pr.get("coverage", [])]), ""]
        L += ["**可點處**", ""] + [f"- {h['hotspot_id']}：{h['screen_id']}「{h['label']}」→ {h['goes_to']}"
                                 for h in pr.get("hotspots", [])] + [""]

    L += ["## 待確認與決策項目", ""] + ([f"- {i}" for i in c.decision_items] or ["- 無"]) + [""]
    L += ["## 程式驗證結果", "", f"結果：{'通過' if c.validation.passed else '未通過'}", ""]
    if c.validation.issues:
        L += [_table(["嚴重度", "方案", "代碼", "說明"], [[i.severity, i.proposal_id or "—", i.code, i.message] for i in c.validation.issues]), ""]
    L += ["## 機器可讀規格", "", "以下 JSON 與本文件及同批 PDF 同源，可直接解析。", "", CANONICAL_MARK, "```json",
          c.model_dump_json(indent=1), "```", CANONICAL_END, ""]
    return "\n".join(L)


def parse_canonical(markdown: str) -> dict:
    start = markdown.index(CANONICAL_MARK)
    end = markdown.index(CANONICAL_END)
    block = markdown[start:end]
    body = block.split("```json", 1)[1].rsplit("```", 1)[0]
    return json.loads(body)
