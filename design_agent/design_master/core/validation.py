"""FR-DM-12：需求與規格驗證（一般程式執行，不採信 LLM 自評）。

檢查必要需求覆蓋、禁止功能、硬限制回應、ID 唯一性、參照完整性、
REQ → FR → UI/CMP → AC 追溯鏈、畫面狀態、線框圖、估算狀態與三方案差異度。
"""

from __future__ import annotations

import re
from itertools import combinations

from design_master.core.models import (
    CommonSpec,
    CoreStage,
    InfoStatus,
    Proposal,
    SystemStage,
    UXStage,
    ValidationIssue,
    ValidationReport,
)

REQUIRED_STATES = ("default", "loading", "empty", "error")


def _issue(code: str, msg: str, pid: str = "", refs: list[str] | None = None, severity: str = "error") -> ValidationIssue:
    return ValidationIssue(code=code, severity=severity, message=msg, proposal_id=pid, refs=refs or [])  # type: ignore[arg-type]


def _norm(t: str) -> str:
    return re.sub(r"\s+", "", t or "").lower()


def valid_ref_ids(spec: CommonSpec) -> set[str]:
    """功能可引用的共同規格 ID：需求（REQ）與選配功能（OPT）。禁止功能（FBD）與其他編號不可引用。"""
    return {r.id for r in spec.requirements} | {o.id for o in spec.optional_features}


# 禁止功能比對：否定詞緊貼在關鍵詞前面（中間最多 NEG_GAP 個字）時，視為「聲明不做」而非違規。
# 例：「不涉及原料種植」不算；「不需人工即可自動診斷疾病」（否定詞離關鍵詞 7 個字）仍算。
_NEG_RE = re.compile(r"不包含|不涉及|不提供|不支援|不含|不做|禁止|避免|排除|不|無|非|未")
_NEG_GAP = 4
_NEG_LOOKBACK = 24
_CLAUSE_BREAK = re.compile(r"[，。；,.;：:！!？?]")
_COORD = re.compile(r"[、或及與和/]")


def _negated(text: str, start: int, keywords: list[str]) -> bool:
    prefix = text[max(0, start - _NEG_LOOKBACK):start]
    last = None
    for m in _NEG_RE.finditer(prefix):
        last = m
    if last is None:
        return False
    gap = prefix[last.end():]
    if _CLAUSE_BREAK.search(gap):
        return False
    # 同一條禁令的其他關鍵詞與並列連接詞不算距離（「不涉及原料種植、採集」的「採集」也算被否定）
    for k in keywords:
        gap = gap.replace(k, "")
    gap = _COORD.sub("", gap)
    return len(gap) <= _NEG_GAP


def forbidden_hits(text: str, keywords: list[str]) -> list[str]:
    """回傳在 text 中「非否定」出現的關鍵詞。text 與 keywords 需先經 _norm。"""
    hits = []
    for k in keywords:
        start = text.find(k)
        while start != -1:
            if not _negated(text, start, keywords):
                hits.append(k)
                break
            start = text.find(k, start + 1)
    return hits


# --------------------------------------------------------------------------
# 分階段檢查（生成過程中用來決定是否需要修正）
# --------------------------------------------------------------------------


def check_core(pid: str, core: CoreStage, spec: CommonSpec, forbidden_as_suspect: bool = False) -> list[ValidationIssue]:
    """forbidden_as_suspect=False：生成階段用，命中禁止功能是 error，要求 AI 修正。
    forbidden_as_suspect=True：整組驗證用（修正次數已用完仍命中者），改為 warning「疑似違反」，交第二道審核由人判定。"""
    issues: list[ValidationIssue] = []
    req_ids = valid_ref_ids(spec)
    must = [r for r in spec.requirements if r.priority == "must" and r.status != InfoStatus.INFEASIBLE]
    covered = {rid for f in core.features for rid in f.req_ids}
    feature_ids = {f.id for f in core.features}

    if not core.features:
        issues.append(_issue("NO_FEATURES", "沒有任何功能", pid))
    for r in must:
        if r.id not in covered:
            issues.append(_issue("REQ_NOT_COVERED", f"必要需求 {r.id}「{r.text[:40]}」沒有被任何功能涵蓋", pid, [r.id]))
    for f in core.features:
        unknown = [r for r in f.req_ids if r not in req_ids]
        if unknown:
            issues.append(_issue("UNKNOWN_REQ_REF", f"{f.id} 引用不存在的需求或選配功能 {unknown}（只能引用 REQ-xxx 或 OPT-xxx）", pid, [f.id]))
    # 禁止功能（排除緊貼關鍵詞的否定說法）
    for fb in spec.forbidden_features:
        kws = [_norm(k) for k in fb.keywords if len(_norm(k)) >= 2]
        for f in core.features:
            text = _norm(f.title) + "。" + _norm(f.description)
            hit = forbidden_hits(text, kws)
            if not hit:
                continue
            if forbidden_as_suspect:
                issues.append(_issue(
                    "FORBIDDEN_SUSPECT",
                    f"疑似違反禁止功能，需人工判定：{f.id}「{f.title}」含 {fb.id}「{fb.text}」關鍵詞 {hit}（AI 修正後仍命中）",
                    pid, [f.id, fb.id], "warning"))
            else:
                issues.append(_issue(
                    "FORBIDDEN_FEATURE",
                    f"{f.id}「{f.title}」含禁止功能 {fb.id}「{fb.text}」關鍵詞 {hit}。"
                    f"若此功能確實屬於該禁止功能，請移除；若無關，請改用不會與關鍵詞混淆的用詞",
                    pid, [f.id, fb.id]))
    # 驗收
    ac_by_feature: dict[str, int] = {}
    for ac in core.acceptance:
        if ac.feature_id not in feature_ids:
            issues.append(_issue("DANGLING_AC", f"{ac.id} 指向不存在的功能 {ac.feature_id}", pid, [ac.id]))
        ac_by_feature[ac.feature_id] = ac_by_feature.get(ac.feature_id, 0) + 1
        if not (ac.given.strip() and ac.when.strip() and ac.then.strip()):
            issues.append(_issue("AC_INCOMPLETE", f"{ac.id} 的 given/when/then 不完整", pid, [ac.id]))
    for f in core.features:
        if f.priority == "must" and not ac_by_feature.get(f.id):
            issues.append(_issue("FEATURE_NO_AC", f"{f.id}「{f.title}」沒有驗收標準", pid, [f.id]))
    # 硬限制
    hard = {c.id for c in spec.constraints if c.hard}
    answered = {c.constraint_id for c in core.constraint_compliance if c.approach.strip()}
    for cid in sorted(hard - answered):
        issues.append(_issue("HARD_CONSTRAINT_UNADDRESSED", f"沒有說明如何遵守硬限制 {cid}", pid, [cid]))
    for m in core.modules:
        bad = [x for x in m.feature_ids if x not in feature_ids]
        if bad:
            issues.append(_issue("DANGLING_REF", f"{m.id} 引用不存在的功能 {bad}", pid, [m.id], "warning"))
    for ph in core.roadmap:
        bad = [x for x in ph.feature_ids if x not in feature_ids]
        if bad:
            issues.append(_issue("DANGLING_REF", f"開發階段「{ph.name}」引用不存在的功能 {bad}", pid, severity="warning"))
    for n in core.nfrs:
        if n.status == InfoStatus.CONFIRMED and not n.target:
            issues.append(_issue("NFR_STATUS", f"{n.id} 標 CONFIRMED 卻沒有目標值", pid, [n.id], "warning"))
    return issues


def check_ux(pid: str, ux: UXStage, core: CoreStage, strict_palette: bool = False) -> list[ValidationIssue]:
    """strict_palette=True（生成階段）：色票不是 #RRGGBB 為 error，要求 AI 修正（docs check_proposals）；
    整組驗證時為 warning，避免舊版存檔因新規則失效。"""
    from design_master.core.prototype import normalize_color

    issues: list[ValidationIssue] = []
    feature_ids = {f.id for f in core.features}
    cmp_ids = {c.id for c in ux.components}
    screen_ids = {s.id for s in ux.screens}
    if not ux.screens:
        issues.append(_issue("NO_SCREENS", "沒有任何介面", pid))
    on_screen = {fid for s in ux.screens for fid in s.feature_ids}
    for f in core.features:
        if f.kind == "ui" and f.id not in on_screen:
            issues.append(_issue("FEATURE_NO_UI", f"UI 功能 {f.id}「{f.title}」沒有出現在任何畫面", pid, [f.id]))
    for s in ux.screens:
        bad_f = [x for x in s.feature_ids if x not in feature_ids]
        bad_c = [x for x in s.component_ids if x not in cmp_ids]
        if bad_f:
            issues.append(_issue("DANGLING_REF", f"{s.id} 引用不存在的功能 {bad_f}", pid, [s.id]))
        if bad_c:
            issues.append(_issue("DANGLING_REF", f"{s.id} 引用不存在的元件 {bad_c}", pid, [s.id]))
        if not s.layout:
            issues.append(_issue("NO_WIREFRAME", f"{s.id}「{s.name}」沒有線框圖區塊", pid, [s.id]))
        for r in s.layout:
            if r.x < 0 or r.w < 1 or r.x + r.w > 12 or r.h < 1 or r.y < 0:
                issues.append(_issue("BAD_LAYOUT", f"{s.id} 區塊「{r.name}」超出 12 欄網格（x={r.x}, w={r.w}）", pid, [s.id], "warning"))
        states = {k.lower() for k in s.states}
        lacking = [st for st in REQUIRED_STATES if st not in states]
        if lacking:
            issues.append(_issue("MISSING_STATES", f"{s.id} 缺少狀態 {lacking}", pid, [s.id]))
    for fl in ux.flows:
        if not fl.steps:
            issues.append(_issue("EMPTY_FLOW", f"{fl.id} 沒有步驟", pid, [fl.id]))
        for st in fl.steps:
            if st.screen_id and st.screen_id not in screen_ids:
                issues.append(_issue("DANGLING_REF", f"{st.id} 指向不存在的畫面 {st.screen_id}", pid, [st.id], "warning"))
    if not ux.flows:
        issues.append(_issue("NO_FLOWS", "沒有使用者流程", pid))
    if not ux.design_tokens.colors:
        issues.append(_issue("NO_TOKENS", "沒有色彩 Token（視覺提案沒有色票）", pid, severity="error" if strict_palette else "warning"))
    bad = [f"{k}={v}" for k, v in ux.design_tokens.colors.items() if normalize_color(v) is None]
    if bad:
        issues.append(_issue("BAD_PALETTE", f"色票格式不合法（須為 #RRGGBB）：{bad[:6]}", pid,
                             severity="error" if strict_palette else "warning"))
    return issues


def check_system(pid: str, system: SystemStage, core: CoreStage, spec: CommonSpec) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    feature_ids = {f.id for f in core.features}
    if not system.architecture.components:
        issues.append(_issue("NO_ARCHITECTURE", "沒有系統元件", pid))
    if not system.data_entities:
        issues.append(_issue("NO_DATA", "沒有資料規格", pid))
    if not system.risks:
        issues.append(_issue("NO_RISKS", "沒有風險分析", pid))
    for d in system.data_entities:
        bad = [x for x in d.feature_ids if x not in feature_ids]
        if bad:
            issues.append(_issue("DANGLING_REF", f"{d.id} 引用不存在的功能 {bad}", pid, [d.id], "warning"))
    cats = {c.category for c in spec.constraints}
    if system.estimates.status == InfoStatus.CONFIRMED and not ({"budget", "deadline"} & cats):
        issues.append(_issue("ESTIMATE_OVERCLAIM", "規格沒有預算或期限資料，估算不可標 CONFIRMED", pid))
    req_ids = valid_ref_ids(spec)
    for dec in system.decisions:
        bad = [r for r in dec.req_ids if r not in req_ids]
        if bad:
            issues.append(_issue("UNKNOWN_REQ_REF", f"{dec.id} 引用不存在的需求 {bad}", pid, [dec.id], "warning"))
    return issues


# --------------------------------------------------------------------------
# 整組檢查
# --------------------------------------------------------------------------


def _all_ids(p: Proposal) -> list[str]:
    ids = [f.id for f in p.core.features] + [a.id for a in p.core.acceptance] + [n.id for n in p.core.nfrs]
    ids += [m.id for m in p.core.modules] + [s.id for s in p.ux.screens] + [c.id for c in p.ux.components]
    ids += [f.id for f in p.ux.flows] + [d.id for d in p.system.data_entities] + [r.id for r in p.system.risks]
    ids += [d.id for d in p.system.decisions]
    return ids


def _tokens(texts: list[str]) -> set[str]:
    out: set[str] = set()
    for t in texts:
        t = re.sub(r"\s+", "", t.lower())
        # 中文以 2-gram 切分，英數以詞切分
        out |= {t[i : i + 2] for i in range(max(0, len(t) - 1))}
    return out


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 1.0
    return len(a & b) / max(1, len(a | b))


def proposal_signature(p: Proposal) -> dict[str, set[str]]:
    return {
        "features": _tokens([f.title for f in p.core.features]),
        "screens": _tokens([s.name for s in p.ux.screens]),
        "flows": _tokens([st.action for fl in p.ux.flows for st in fl.steps]),
        "architecture": _tokens([c.name + c.technology for c in p.system.architecture.components]),
        "strategy": _tokens([p.strategy.strategy]),
    }


def diversity(a: Proposal, b: Proposal) -> float:
    """0 = 完全相同，1 = 完全不同；取各面向差異的平均。"""
    sa, sb = proposal_signature(a), proposal_signature(b)
    return round(sum(1 - _jaccard(sa[k], sb[k]) for k in sa) / len(sa), 3)


def trace_chain(p: Proposal, spec: CommonSpec) -> list[dict]:
    """REQ → FR → UI/CMP → AC 追溯矩陣。"""
    rows = []
    for r in spec.requirements:
        feats = [f for f in p.core.features if r.id in f.req_ids]
        for f in feats or [None]:
            if f is None:
                rows.append({"req": r.id, "fr": "", "ui": [], "cmp": [], "ac": []})
                continue
            screens = [s for s in p.ux.screens if f.id in s.feature_ids]
            rows.append(
                {
                    "req": r.id,
                    "fr": f.id,
                    "ui": [s.id for s in screens],
                    "cmp": sorted({c for s in screens for c in s.component_ids}),
                    "ac": [a.id for a in p.core.acceptance if a.feature_id == f.id],
                    "kind": f.kind,
                }
            )
    return rows


def validate_set(
    proposals: list[Proposal],
    spec: CommonSpec,
    min_diversity: float,
    original_ids: tuple[str, ...] = ("A", "B", "C"),
) -> ValidationReport:
    issues: list[ValidationIssue] = []
    for p in proposals:
        # 能走到整組驗證的方案，core 階段都已通過或已用完修正次數；禁止功能命中在此一律列為「疑似違反」交人判定
        issues += check_core(p.proposal_id, p.core, spec, forbidden_as_suspect=True)
        issues += check_ux(p.proposal_id, p.ux, p.core)
        issues += check_system(p.proposal_id, p.system, p.core, spec)
        ids = _all_ids(p)
        dups = sorted({i for i in ids if ids.count(i) > 1})
        if dups:
            issues.append(_issue("DUPLICATE_ID", f"ID 重複：{dups}", p.proposal_id, dups))
        wrong = [i for i in ids if not i.startswith(f"{p.proposal_id}-")]
        if wrong:
            issues.append(_issue("ID_PREFIX", f"方案專屬 ID 沒有方案前綴：{wrong[:5]}", p.proposal_id, wrong[:5]))
        for row in trace_chain(p, spec):
            req = next(r for r in spec.requirements if r.id == row["req"])
            if req.priority != "must" or not row["fr"]:
                continue
            if row.get("kind") == "ui" and not row["ui"]:
                issues.append(_issue("TRACE_BROKEN", f"{row['req']} → {row['fr']} 沒有對應畫面", p.proposal_id, [row["req"], row["fr"]]))
            if not row["ac"]:
                issues.append(_issue("TRACE_BROKEN", f"{row['req']} → {row['fr']} 沒有驗收標準", p.proposal_id, [row["req"], row["fr"]]))

    originals = [p for p in proposals if p.proposal_id in original_ids]
    if len(originals) < 3 and len(proposals) >= 3:
        issues.append(_issue("PROPOSAL_COUNT", f"原始方案只有 {len(originals)} 個（需要 3 個）"))
    scores: dict[str, float] = {}
    for a, b in combinations(originals, 2):
        d = diversity(a, b)
        scores[f"{a.proposal_id}-{b.proposal_id}"] = d
        if d < min_diversity:
            issues.append(
                _issue("LOW_DIVERSITY", f"方案 {a.proposal_id} 與 {b.proposal_id} 差異度 {d} 低於門檻 {min_diversity}",
                       b.proposal_id, [a.proposal_id, b.proposal_id])
            )
    names = [_norm(p.strategy.name) for p in originals]
    if len(set(names)) < len(names):
        issues.append(_issue("DUPLICATE_STRATEGY", "方案名稱重複"))

    # 同一 ID 在不同方案指向不同物件是允許的（有前綴區隔）；共同 REQ 必須一致
    passed = not any(i.severity == "error" for i in issues)
    return ValidationReport(passed=passed, issues=issues, diversity=scores)


def suspects(report: ValidationReport) -> list[ValidationIssue]:
    return [i for i in report.issues if i.code == "FORBIDDEN_SUSPECT"]
