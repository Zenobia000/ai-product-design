"""互動原型（docs PROT：選定提案後產出可在瀏覽器操作的單檔 HTML）。

- 視覺提案摘要（F08 欄位：名稱、版面、色票、元件、取捨）由程式從方案整理。
- 原型 HTML：預設由程式依 AI 設計的畫面、版面、元件、流程與 Token 排版（generator=template）；
  也可設 PROTOTYPE_GENERATOR=llm 改由模型直接寫 HTML。兩者都要過靜態檢查 H1～H5。
- 覆蓋對照（coverage）一律由程式計算，不採信模型自報。
- 模型寫的 HTML 屬不可信程式碼：H1～H4 不過不得寫入可服務位置；預覽頁以
  iframe sandbox="allow-scripts"（不給 allow-same-origin）＋ CSP 隔離。
"""

from __future__ import annotations

import hashlib
import html as _html
import json
import re
from html.parser import HTMLParser

from design_master.core.models import (
    CommonSpec,
    CoverageItem,
    Hotspot,
    HtmlCheck,
    Proposal,
    PrototypeVersion,
    UXStage,
    VisualSummary,
)

DEMO_MARK = "示範資料"
AI_MARK = "AI 產生的原型（示範資料）"
CSP = ("default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
       "img-src data:; font-src data:; form-action 'none'; base-uri 'none'")
STATE_LABELS = {"default": "預設", "loading": "載入中", "empty": "沒有資料", "error": "錯誤", "success": "成功"}

# --------------------------------------------------------------------------
# 色票與視覺提案摘要
# --------------------------------------------------------------------------

_HEX6 = re.compile(r"^#[0-9a-fA-F]{6}$")
_HEX3 = re.compile(r"^#([0-9a-fA-F])([0-9a-fA-F])([0-9a-fA-F])$")
_RGB = re.compile(r"^rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})(?:\s*,\s*[\d.]+)?\s*\)$", re.I)


def normalize_color(value: str) -> str | None:
    """轉成 #RRGGBB；無法辨識回 None（docs check_proposals：色票格式合法）。"""
    v = (value or "").strip()
    if _HEX6.match(v):
        return v.upper()
    m = _HEX3.match(v)
    if m:
        return ("#" + "".join(c * 2 for c in m.groups())).upper()
    m = _RGB.match(v)
    if m and all(0 <= int(x) <= 255 for x in m.groups()):
        return "#" + "".join(f"{int(x):02X}" for x in m.groups())
    return None


def normalize_palette(ux: UXStage) -> list[str]:
    """把 Design Token 的色彩轉成 #RRGGBB；回傳無法辨識的 Token 名稱。"""
    bad = []
    for k, v in list(ux.design_tokens.colors.items()):
        c = normalize_color(v)
        if c is None:
            bad.append(f"{k}={v}")
        else:
            ux.design_tokens.colors[k] = c
    return bad


def visual_summary(p: Proposal) -> VisualSummary:
    first = p.ux.screens[0] if p.ux.screens else None
    layout = ""
    if first is not None:
        regions = "、".join(r.name for r in first.layout[:6])
        layout = f"{first.name}：{regions}" if regions else first.name
    palette = [c for c in (normalize_color(v) for v in p.ux.design_tokens.colors.values()) if c]
    return VisualSummary(
        name=p.strategy.name, layout=layout, palette=list(dict.fromkeys(palette))[:8],
        components=[c.name for c in p.ux.components[:10]],
        tradeoff="；".join(p.strategy.tradeoffs) or p.strategy.rationale,
    )


# --------------------------------------------------------------------------
# 可點處與覆蓋對照
# --------------------------------------------------------------------------


def flow_hotspots(ux: UXStage) -> list[Hotspot]:
    """依使用者流程產生可點處：流程中從一個畫面走到下一個畫面＝一個可點處。"""
    screens = {s.id for s in ux.screens}
    out: list[Hotspot] = []
    seen: set[tuple[str, str]] = set()
    for fl in ux.flows:
        steps = [st for st in fl.steps if st.screen_id in screens]
        by_id = {st.id: st for st in fl.steps}
        for i, st in enumerate(steps):
            targets = [by_id[n].screen_id for n in st.next if n in by_id and by_id[n].screen_id in screens]
            if not targets and i + 1 < len(steps):
                targets = [steps[i + 1].screen_id]
            for t in targets:
                if t == st.screen_id or (st.screen_id, t) in seen:
                    continue
                seen.add((st.screen_id, t))
                out.append(Hotspot(hotspot_id=f"HS-{len(out) + 1:03d}", screen_id=st.screen_id,
                                   label=st.action[:30] or "下一步", goes_to=t))
    return out


def compute_coverage(spec: CommonSpec, p: Proposal, hotspots: list[Hotspot], screens: list[str] | None = None) -> list[CoverageItem]:
    """共同規格每條需求（REQ）→ 功能 → 畫面；有流程可點處進出該畫面＝點得動（系統欄位）。"""
    present = set(screens if screens is not None else [s.id for s in p.ux.screens])
    linked = {h.screen_id for h in hotspots} | {h.goes_to for h in hotspots}
    out = []
    for r in spec.requirements:
        feats = [f for f in p.core.features if r.id in f.req_ids]
        scr = sorted({s.id for s in p.ux.screens for f in feats if f.id in s.feature_ids} & present)
        if not scr:
            status = "沒有對應畫面"
        elif set(scr) & linked:
            status = "點得動"
        else:
            status = "只有畫面"
        out.append(CoverageItem(req_id=r.id, text=r.text, feature_ids=[f.id for f in feats], screen_ids=scr, status=status))  # type: ignore[arg-type]
    return out


# --------------------------------------------------------------------------
# 靜態檢查 H1～H5（純函式）
# --------------------------------------------------------------------------


class _Scan(HTMLParser):
    """收集 data-screen、data-hotspot（含所在畫面與按鈕文字）與可見文字。"""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.screens: list[str] = []
        self.hotspots: dict[str, str] = {}
        self.hotspot_screen: dict[str, str] = {}
        self.hotspot_label: dict[str, str] = {}
        self.text: list[str] = []
        self.tags = 0
        self._skip = 0
        self._screen_stack: list[list] = []  # [tag, screen_id, 同名標籤深度]
        self._open_hotspot: str = ""

    def handle_starttag(self, tag, attrs):
        self.tags += 1
        a = dict(attrs)
        if tag in ("script", "style"):
            self._skip += 1
        for entry in self._screen_stack:
            if entry[0] == tag:
                entry[2] += 1
        if a.get("data-screen"):
            self.screens.append(a["data-screen"] or "")
            self._screen_stack.append([tag, a["data-screen"], 0])
        if a.get("data-hotspot"):
            hid = a["data-hotspot"] or ""
            self.hotspots[hid] = a.get("data-goes-to") or ""
            self.hotspot_screen[hid] = self._screen_stack[-1][1] if self._screen_stack else ""
            self._open_hotspot = hid

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        for entry in reversed(self._screen_stack):
            if entry[0] == tag:
                if entry[2] == 0:
                    self._screen_stack.remove(entry)
                else:
                    entry[2] -= 1
                break
        if tag in ("button", "a"):
            self._open_hotspot = ""

    def handle_data(self, data):
        if not self._skip:
            self.text.append(data)
            if self._open_hotspot and data.strip():
                self.hotspot_label.setdefault(self._open_hotspot, data.strip()[:30])


_H3_RULES = [
    (re.compile(r"""\b(?:src|href|action|poster|data)\s*=\s*["']?\s*(?:https?:)?//""", re.I), "外部資源網址（http(s):// 或 //）"),
    (re.compile(r"""url\(\s*["']?\s*(?:https?:)?//""", re.I), "CSS 載入外部網址"),
    (re.compile(r"\bfetch\s*\(", re.I), "fetch()"),
    (re.compile(r"XMLHttpRequest", re.I), "XMLHttpRequest"),
    (re.compile(r"\bWebSocket\b"), "WebSocket"),
    (re.compile(r"\bEventSource\b"), "EventSource"),
    (re.compile(r"sendBeacon", re.I), "navigator.sendBeacon"),
    (re.compile(r"<form\b[^>]*\baction\s*=", re.I), "<form action>"),
    (re.compile(r"\beval\s*\(", re.I), "eval()"),
    (re.compile(r"\bnew\s+Function\s*\(", re.I), "new Function()"),
    (re.compile(r"\bimport\s*\(", re.I), "動態 import()"),
]


def scan_html(html: str) -> _Scan:
    sc = _Scan()
    sc.feed(html)
    sc.close()
    return sc


def check_html(html: str, screens: list[str], hotspots: list[Hotspot], coverage: list[CoverageItem]) -> list[HtmlCheck]:
    out: list[HtmlCheck] = []
    try:
        sc = scan_html(html)
        found_screens, found_hs, text, tags, parse_err = sc.screens, sc.hotspots, " ".join(sc.text), sc.tags, ""
    except Exception as exc:  # HTMLParser 很寬鬆，仍保留失敗路徑
        found_screens, found_hs, text, tags, parse_err = [], {}, "", 0, str(exc)
    r1 = []
    if parse_err or tags == 0 or not re.search(r"<html\b", html, re.I):
        r1.append(f"HTML 無法解析或不是完整文件{('：' + parse_err) if parse_err else ''}")
    r1 += [f"畫面 {s} 在 HTML 沒有對應的 data-screen 元素" for s in screens if s not in found_screens]
    out.append(HtmlCheck(rule="H1", passed=not r1, reasons=r1))
    valid = set(screens)
    r2 = []
    for h in hotspots:
        if h.hotspot_id not in found_hs:
            r2.append(f"可點處 {h.hotspot_id} 在 HTML 沒有對應的 data-hotspot 元素")
        if h.goes_to not in valid:
            r2.append(f"可點處 {h.hotspot_id} 的 goes_to 指向不存在的畫面 {h.goes_to}")
    for hid, target in found_hs.items():
        if target and target not in valid:
            r2.append(f"HTML 的可點處 {hid} 指向不存在的畫面 {target}")
    out.append(HtmlCheck(rule="H2", passed=not r2, reasons=r2))
    r3 = [f"禁止的外部存取：{label}" for rx, label in _H3_RULES if rx.search(html)]
    out.append(HtmlCheck(rule="H3", passed=not r3, reasons=r3))
    r4 = [] if DEMO_MARK in text else [f"頁面上沒有可見的「{DEMO_MARK}」標示"]
    out.append(HtmlCheck(rule="H4", passed=not r4, reasons=r4))
    missing = [f"{c.req_id}「{c.text[:30]}」沒有對應畫面" for c in coverage if c.status == "沒有對應畫面"]
    out.append(HtmlCheck(rule="H5", passed=True, reasons=missing))  # H5 只出報告，不擋
    return out


def blocking(checks: list[HtmlCheck]) -> list[str]:
    """H1～H4 未過的原因；非空＝model_output_invalid，不得進沙箱或寫入可服務位置。"""
    return [f"{c.rule}：{r}" for c in checks if c.rule != "H5" and not c.passed for r in c.reasons]


# --------------------------------------------------------------------------
# 程式排版（generator=template）
# --------------------------------------------------------------------------


def _e(t: object) -> str:
    return _html.escape(str(t or ""), quote=True)


def _token(colors: dict[str, str], keys: tuple[str, ...], default: str) -> str:
    for k, v in colors.items():
        if any(x in k.lower() for x in keys):
            c = normalize_color(v)
            if c:
                return c
    return default


def render_template_html(spec: CommonSpec, p: Proposal, ux: UXStage, hotspots: list[Hotspot], is_test: bool) -> str:
    colors = ux.design_tokens.colors
    primary = _token(colors, ("primary", "brand", "main", "accent"), "#2F5DA8")
    bg = _token(colors, ("background", "bg", "surface"), "#F7F8FA")
    text = _token(colors, ("text", "fg", "foreground", "ink"), "#1F2328")
    font = next((v for k, v in ux.design_tokens.typography.items() if "family" in k.lower() or "font" in k.lower()), "")
    font = re.sub(r"[^\w\s,\-\"'\u4e00-\u9fff]", "", font)[:80] or "'Noto Sans TC', 'Microsoft JhengHei', sans-serif"
    cmp = {c.id: c for c in ux.components}
    by_screen: dict[str, list[Hotspot]] = {}
    for h in hotspots:
        by_screen.setdefault(h.screen_id, []).append(h)
    names = {s.id: s.name for s in ux.screens}

    sections = []
    for i, s in enumerate(ux.screens):
        regions = []
        for r in s.layout:
            items = "".join(
                f'<div class="cmp"><b>{_e(cmp[c].name)}</b><small>{_e(cmp[c].type)}</small>'
                f'<span>{_e(cmp[c].description)}</span></div>' for c in r.component_ids if c in cmp
            ) or f'<div class="cmp"><span>{_e(r.note) or "（區塊內容為示範資料）"}</span></div>'
            col = f"{max(1, r.x + 1)} / span {max(1, min(12, r.w))}"
            regions.append(f'<div class="region" style="grid-column:{col};grid-row:span {max(1, min(6, r.h))}">'
                           f'<div class="rname">{_e(r.name)}</div>{items}</div>')
        state_btns = "".join(
            f'<button type="button" class="st" data-state-btn="{_e(k)}">{_e(STATE_LABELS.get(k.lower(), k))}</button>'
            for k in s.states)
        state_panels = "".join(f'<div class="state" data-state="{_e(k)}" hidden>{_e(v)}</div>' for k, v in s.states.items())
        hs = "".join(
            f'<button type="button" class="hs" data-hotspot="{_e(h.hotspot_id)}" data-goes-to="{_e(h.goes_to)}">'
            f'{_e(h.label)} → {_e(names.get(h.goes_to, h.goes_to))}</button>' for h in by_screen.get(s.id, []))
        sections.append(
            f'<section class="screen" data-screen="{_e(s.id)}" {"hidden" if i else ""} aria-label="{_e(s.name)}">'
            f'<header><h2>{_e(s.name)}</h2><p>{_e(s.purpose)}</p>'
            f'<div class="states">{state_btns}</div></header>{state_panels}'
            f'<div class="grid">{"".join(regions)}</div>'
            f'<nav class="hotspots" aria-label="可點處">{hs}</nav></section>')
    nav = "".join(f'<button type="button" class="nav" data-nav="{_e(s.id)}">{_e(s.name)}</button>' for s in ux.screens)
    test = "（隔離測試產物）" if is_test else ""
    return f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_e(p.strategy.name)}｜互動原型</title>
<style>
:root{{--primary:{primary};--bg:{bg};--text:{text}}}
*{{box-sizing:border-box}}body{{margin:0;font-family:{font};background:var(--bg);color:var(--text)}}
.banner{{background:#FFF4CE;border-bottom:2px solid #E0B400;padding:8px 16px;font-weight:bold}}
.topnav{{display:flex;flex-wrap:wrap;gap:6px;padding:8px 16px;background:#fff;border-bottom:1px solid #ddd}}
button{{font:inherit;cursor:pointer;border-radius:6px;border:1px solid #bbb;background:#fff;padding:6px 10px}}
button:focus-visible{{outline:3px solid var(--primary);outline-offset:2px}}
.nav[aria-current="page"]{{background:var(--primary);color:#fff;border-color:var(--primary)}}
.screen{{padding:16px}}.screen header h2{{margin:0 0 4px}}.screen header p{{margin:0 0 8px;opacity:.8}}
.states{{display:flex;gap:4px;flex-wrap:wrap;margin-bottom:8px}}.st{{font-size:12px;padding:3px 8px}}
.state{{background:#fff;border-left:4px solid var(--primary);padding:8px;margin-bottom:8px}}
.grid{{display:grid;grid-template-columns:repeat(12,1fr);gap:8px}}
.region{{background:#fff;border:1px dashed #9aa4b2;border-radius:8px;padding:8px;min-height:64px}}
.rname{{font-size:12px;color:var(--primary);font-weight:bold;margin-bottom:4px}}
.cmp{{display:flex;flex-direction:column;border:1px solid #e3e6ea;border-radius:6px;padding:6px;margin-bottom:6px}}
.cmp small{{opacity:.6}}.hotspots{{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}}
.hs{{background:var(--primary);color:#fff;border-color:var(--primary)}}
@media (max-width:700px){{.region{{grid-column:1 / -1 !important}}}}
</style></head>
<body>
<div class="banner" role="note">{AI_MARK}{test}：畫面上的文字都是{DEMO_MARK}，不是真人研究內容｜方案 {_e(p.proposal_id)}「{_e(p.strategy.name)}」</div>
<nav class="topnav" aria-label="畫面">{nav}</nav>
<main>{"".join(sections)}</main>
<script>
(function(){{
  function show(id){{
    document.querySelectorAll('[data-screen]').forEach(function(s){{s.hidden = s.getAttribute('data-screen') !== id;}});
    document.querySelectorAll('[data-nav]').forEach(function(b){{
      if (b.getAttribute('data-nav') === id) b.setAttribute('aria-current','page'); else b.removeAttribute('aria-current');}});
  }}
  document.addEventListener('click', function(ev){{
    var t = ev.target.closest('button'); if (!t) return;
    var to = t.getAttribute('data-goes-to') || t.getAttribute('data-nav');
    if (to) {{ show(to); return; }}
    var st = t.getAttribute('data-state-btn');
    if (st) {{ var sec = t.closest('[data-screen]');
      sec.querySelectorAll('[data-state]').forEach(function(p){{p.hidden = p.getAttribute('data-state') !== st;}}); }}
  }});
  var first = document.querySelector('[data-screen]'); if (first) show(first.getAttribute('data-screen'));
}})();
</script>
</body></html>
"""


def bundle_hash(html: str) -> str:
    return hashlib.sha256(html.encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------
# 預覽頁（沙箱 iframe＋可點處文字清單＋覆蓋對照，docs FR-PROT-10、11）
# --------------------------------------------------------------------------


def render_preview(proto: PrototypeVersion, html: str, screen_names: dict[str, str]) -> str:
    rows = "".join(
        f"<tr><td>{_e(c.req_id)}</td><td>{_e(c.text)}</td><td>{_e('、'.join(c.feature_ids) or '—')}</td>"
        f"<td>{_e('、'.join(c.screen_ids) or '—')}</td><td>{_e(c.status)}</td></tr>" for c in proto.coverage)
    hs = "".join(f"<li>{_e(screen_names.get(h.screen_id, h.screen_id))}：「{_e(h.label)}」→ "
                 f"{_e(screen_names.get(h.goes_to, h.goes_to))}</li>" for h in proto.hotspots)
    checks = "".join(f"<li>{c.rule}：{'通過' if c.passed else '未通過'}{('｜' + _e('；'.join(c.reasons))) if c.reasons else ''}</li>"
                     for c in proto.checks)
    status = f"已登錄（{_e(proto.confirmed_by)}，{_e(proto.confirmed_at)}）" if proto.confirmed_at else "尚未登錄（設計師可修改或確認）"
    return f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; frame-src 'self' data: about:; child-src 'self' data: about:">
<title>原型檢視｜{_e(proto.prototype_id)} v{proto.version}</title>
<style>body{{font-family:'Noto Sans TC','Microsoft JhengHei',sans-serif;margin:16px;color:#1F2328}}
.wrap{{display:grid;grid-template-columns:minmax(0,3fr) minmax(260px,1fr);gap:16px}}
iframe{{width:100%;height:78vh;border:1px solid #999;border-radius:8px;background:#fff}}
table{{border-collapse:collapse;width:100%;font-size:13px}}td,th{{border:1px solid #ccc;padding:4px;text-align:left}}
.note{{background:#FFF4CE;padding:8px;border-radius:6px}}</style></head>
<body>
<h1>原型檢視：{_e(proto.prototype_id)} v{proto.version}（方案 {_e(proto.proposal_id)}）</h1>
<p class="note">{AI_MARK}。狀態：{status}。產生方式：{_e(proto.generator)}。原型在沙箱 iframe 內執行（不給 allow-same-origin），
讀不到本頁與平台資料，也不能對外連線。若無法預覽，請直接用瀏覽器開啟同資料夾的 prototype.html。</p>
<div class="wrap">
<iframe title="互動原型 {_e(proto.prototype_id)} v{proto.version}" sandbox="allow-scripts" srcdoc="{_e(html)}"></iframe>
<aside><h2>可點處（不必在原型內找）</h2><ul>{hs or '<li>無</li>'}</ul>
<h2>靜態檢查</h2><ul>{checks}</ul></aside>
</div>
<h2>覆蓋對照（共同規格需求 → 畫面）</h2>
<table><tr><th>需求</th><th>內容</th><th>功能</th><th>畫面</th><th>狀態</th></tr>{rows}</table>
</body></html>
"""


def ux_from_snapshot(data: dict) -> UXStage:
    return UXStage.model_validate(data)


def summarize_checks(checks: list[HtmlCheck]) -> str:
    return "、".join(f"{c.rule}{'✓' if c.passed else '✗'}" for c in checks)


def html_json_schema_hint() -> str:
    return json.dumps({"html": "<完整單檔 HTML>", "hotspots": [
        {"hotspot_id": "HS-001", "screen_id": "畫面 ID", "label": "按鈕文字", "goes_to": "目的畫面 ID"}]}, ensure_ascii=False)
