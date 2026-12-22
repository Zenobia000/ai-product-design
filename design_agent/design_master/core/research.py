"""FR-DM-01～05：研究包驗證、彙整、術語正式化與共同規格建立。"""

from __future__ import annotations

import logging
import re
from difflib import SequenceMatcher
from typing import Callable

from design_master.core.llm import StructuredLLM
from design_master.core.models import (
    CommonSpec,
    ConflictItem,
    Constraint,
    ForbiddenItem,
    InfoStatus,
    MissingItem,
    Requirement,
    SpecItem,
    Term,
)
from design_master.ports.contracts import ResearchPackage, StructuredResearch
from design_master.prompts import render, system_prompt

log = logging.getLogger(__name__)

#: 關鍵缺失清單（SRS §9 Q4）；缺任一項即阻礙設計
CRITICAL_FIELDS = ("product_goals", "target_users", "required_features", "research_version", "sources")

CHUNK_CHARS = 6000


# --------------------------------------------------------------------------
# 研究包層級驗證（不需 LLM）
# --------------------------------------------------------------------------


def validate_package(pkg: ResearchPackage) -> tuple[list[MissingItem], list[str]]:
    """回傳（缺失清單, 格式錯誤）。格式錯誤表示研究包本身不可處理。"""
    missing: list[MissingItem] = []
    format_errors: list[str] = list(pkg.mapping_problems)

    if not pkg.task_id:
        format_errors.append("缺少 task_id")
    if not pkg.research_version:
        missing.append(MissingItem(field="research_version", severity="critical", message="缺少研究版本"))
    if not pkg.sources:
        missing.append(MissingItem(field="sources", severity="critical", message="沒有任何來源文件"))
    ids = [s.source_id for s in pkg.sources]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        format_errors.append(f"來源 ID 重複：{', '.join(sorted(dup))}")
    if pkg.produced_by and pkg.produced_by != "research_master":
        missing.append(
            MissingItem(
                field="produced_by",
                severity="normal",
                message=f"produced_by 為「{pkg.produced_by}」，不是 research_master；請確認資料來源",
            )
        )
    if pkg.sources and not pkg.structured and not any(s.text.strip() for s in pkg.sources):
        missing.append(MissingItem(field="sources", severity="critical", message="來源文件沒有可讀內容"))
    return missing, format_errors


# --------------------------------------------------------------------------
# 抽取與彙整
# --------------------------------------------------------------------------


def _norm(text: str) -> str:
    return re.sub(r"[\s，。、；：:,.;（）()「」『』\"'!！?？\-—_]+", "", text).lower()


def _similar(a: str, b: str) -> bool:
    na, nb = _norm(a), _norm(b)
    if not na or not nb:
        return False
    return na == nb or SequenceMatcher(None, na, nb).ratio() >= 0.85


def _merge_items(items: list, attr: str = "text") -> list:
    out: list = []
    for it in items:
        dup = next((o for o in out if _similar(getattr(o, attr), getattr(it, attr))), None)
        if dup is None:
            out.append(it)
            continue
        dup.source_ids = sorted(set(dup.source_ids) | set(it.source_ids))
        if hasattr(dup, "status") and it.status != dup.status:
            statuses = {dup.status, it.status}
            if InfoStatus.CONFLICT in statuses:
                dup.status = InfoStatus.CONFLICT
            elif InfoStatus.CONFIRMED in statuses:
                dup.status = InfoStatus.CONFIRMED
        if hasattr(dup, "priority") and hasattr(it, "priority"):
            order = {"must": 0, "should": 1, "could": 2}
            if order[it.priority] < order[dup.priority]:
                dup.priority = it.priority
        if hasattr(dup, "keywords"):
            dup.keywords = sorted(set(dup.keywords) | set(it.keywords))
    return out


def _chunks(text: str, size: int = CHUNK_CHARS) -> list[str]:
    text = text.strip()
    if len(text) <= size:
        return [text] if text else []
    parts: list[str] = []
    buf = ""
    for para in re.split(r"\n(?=#)|\n\n", text):
        if len(buf) + len(para) + 2 > size and buf:
            parts.append(buf)
            buf = ""
        while len(para) > size:
            parts.append(para[:size])
            para = para[size:]
        buf = f"{buf}\n\n{para}" if buf else para
    if buf:
        parts.append(buf)
    return parts


def extract_structured(
    pkg: ResearchPackage,
    llm: StructuredLLM,
    progress: Callable[[str], None] | None = None,
) -> StructuredResearch:
    """從非結構化來源文件抽取 StructuredResearch。抽取結果仍須經 Gate 1 審核。"""
    merged = StructuredResearch()
    for src in pkg.sources:
        pieces = _chunks(src.text)
        for idx, piece in enumerate(pieces, 1):
            if progress:
                progress(f"抽取 {src.source_id} 片段 {idx}/{len(pieces)}")
            prompt = render(
                "extract",
                source_id=src.source_id,
                title=src.title or src.location,
                kind=src.kind or "文件",
                part=idx,
                parts=len(pieces),
                text=piece,
            )
            part = llm.generate(system_prompt(), prompt, StructuredResearch, f"extract:{src.source_id}:{idx}")
            for name in (
                "product_goals",
                "target_users",
                "business_requirements",
                "constraints",
                "research_findings",
                "open_issues",
                "glossary",
            ):
                getattr(merged, name).extend(getattr(part, name))
            merged.features.required.extend(part.features.required)
            merged.features.optional.extend(part.features.optional)
            merged.features.forbidden.extend(part.features.forbidden)
    return merged


# --------------------------------------------------------------------------
# 共同規格
# --------------------------------------------------------------------------


def _fix_sources(items: list, valid: set[str], problems: list[str], label: str) -> None:
    for it in items:
        bad = [s for s in it.source_ids if s not in valid]
        if bad:
            problems.append(f"{label}「{getattr(it, 'text', getattr(it, 'term', ''))[:30]}」引用不存在的來源 {bad}")
            it.source_ids = [s for s in it.source_ids if s in valid]
        if hasattr(it, "status") and not it.source_ids and it.status == InfoStatus.CONFIRMED:
            it.status = InfoStatus.INFERRED


def _number(items: list, prefix: str) -> None:
    for n, it in enumerate(items, 1):
        it.id = f"{prefix}-{n:03d}"


def normalize_glossary(terms: list[Term]) -> list[Term]:
    out: list[Term] = []
    for t in terms:
        if not t.term.strip():
            continue
        same = next(
            (
                o
                for o in out
                if _norm(o.term) == _norm(t.term)
                or (t.english and o.english and _norm(o.english) == _norm(t.english))
                or _norm(t.term) in {_norm(a) for a in o.aliases}
            ),
            None,
        )
        if same is None:
            out.append(t.model_copy(deep=True))
        else:
            if _norm(t.term) != _norm(same.term) and t.term not in same.aliases:
                same.aliases.append(t.term)
            same.english = same.english or t.english
            same.definition = same.definition or t.definition
            same.source_ids = sorted(set(same.source_ids) | set(t.source_ids))
    return sorted(out, key=lambda t: t.term)


def build_spec(
    pkg: ResearchPackage,
    structured: StructuredResearch,
    spec_version: int,
    base_missing: list[MissingItem],
) -> CommonSpec:
    valid = {s.source_id for s in pkg.sources}
    problems: list[str] = []
    s = structured.model_copy(deep=True)

    goals = _merge_items(s.product_goals)
    users = _merge_items(s.target_users)
    reqs: list[Requirement] = _merge_items(list(s.business_requirements) + list(s.features.required))
    optional = _merge_items(s.features.optional)
    forbidden: list[ForbiddenItem] = _merge_items(s.features.forbidden)
    constraints: list[Constraint] = _merge_items(s.constraints)
    findings = _merge_items(s.research_findings)
    issues = _merge_items(s.open_issues)

    for label, items in (
        ("目標", goals), ("使用者", users), ("需求", reqs), ("選配", optional),
        ("禁止", forbidden), ("限制", constraints), ("發現", findings), ("待決", issues),
    ):
        _fix_sources(items, valid, problems, label)
    glossary = normalize_glossary(s.glossary)
    _fix_sources(glossary, valid, problems, "術語")

    _number(goals, "GOAL")
    _number(users, "USR")
    _number(reqs, "REQ")
    _number(optional, "OPT")
    _number(forbidden, "FBD")
    _number(constraints, "CON")
    _number(findings, "FND")
    _number(issues, "ISS")

    # 沒有關鍵詞的禁止功能：不自行湊關鍵詞（湊出來的幾乎比對不到，等於沒檢查），改列入第一道審核提醒
    no_keyword = [fb for fb in forbidden if not [k for k in fb.keywords if k and k.strip()]]

    conflicts: list[ConflictItem] = []
    # 同一內容同時是必要與禁止 → CONFLICT
    for fb in forbidden:
        for r in reqs:
            if any(k and _norm(k) in _norm(r.text) for k in fb.keywords) and _similar(fb.text, r.text):
                conflicts.append(
                    ConflictItem(topic=f"{r.id} 與 {fb.id}", detail="同一功能同時被列為必要與禁止",
                                 source_ids=sorted(set(r.source_ids) | set(fb.source_ids)))
                )
                r.status = InfoStatus.CONFLICT
    for group in (goals, users, reqs, constraints, findings):
        for it in group:
            if it.status == InfoStatus.CONFLICT and not any(it.id in c.topic for c in conflicts):
                conflicts.append(ConflictItem(topic=it.id, detail=it.text, source_ids=it.source_ids))

    missing = list(base_missing)
    if not goals:
        missing.append(MissingItem(field="product_goals", severity="critical", message="找不到產品目標"))
    if not users:
        missing.append(MissingItem(field="target_users", severity="critical", message="找不到目標使用者"))
    if not [r for r in reqs if r.priority == "must"]:
        missing.append(MissingItem(field="required_features", severity="critical", message="找不到必要（must）需求"))
    if not constraints:
        missing.append(MissingItem(field="constraints", severity="normal", message="沒有技術／預算／期限／平台限制，相關估算將標 UNKNOWN"))
    cats = {c.category for c in constraints}
    for cat, label in (("budget", "預算"), ("deadline", "期限"), ("platform", "平台")):
        if cat not in cats:
            missing.append(MissingItem(field=f"constraints.{cat}", severity="normal", message=f"未提供{label}限制"))
    for p in problems:
        missing.append(MissingItem(field="source_ids", severity="normal", message=p))
    for fb in no_keyword:
        missing.append(MissingItem(
            field=f"forbidden.{fb.id}.keywords", severity="normal",
            message=f"禁止功能 {fb.id}「{fb.text}」沒有關鍵詞，程式無法自動檢查，請人工留意（可請研究大師補上關鍵詞）"))

    return CommonSpec(
        project_id=pkg.project_id,
        task_id=pkg.task_id,
        research_version=pkg.research_version,
        spec_version=spec_version,
        product_goals=goals,
        target_users=users,
        requirements=reqs,
        optional_features=optional,
        forbidden_features=forbidden,
        constraints=constraints,
        glossary=glossary,
        research_findings=findings,
        open_issues=issues,
        missing=missing,
        conflicts=conflicts,
        source_ids=sorted(valid),
        sensitivity=pkg.sensitivity,
        human_evidence_ids=sorted(x.source_id for x in pkg.sources if is_human_evidence(x.kind)),
    )


#: 真人證據的來源類型（docs ADR-004：可用證據只認真人觀察與問卷回覆）；其他（PRD、競品、市場、AI 產出）不算
HUMAN_EVIDENCE_KINDS = {"interview", "human_observation", "observation", "usability_test", "survey", "survey_response", "field_study"}


def is_human_evidence(kind: str) -> bool:
    return (kind or "").strip().lower() in HUMAN_EVIDENCE_KINDS


def has_structured_content(s: StructuredResearch | None) -> bool:
    if s is None:
        return False
    return bool(s.product_goals or s.business_requirements or s.features.required or s.target_users)


# --------------------------------------------------------------------------
# 給 LLM／審核者看的規格文字
# --------------------------------------------------------------------------


def spec_to_text(spec: CommonSpec, include_findings: bool = True) -> str:
    lines = [f"專案 {spec.project_id}｜任務 {spec.task_id}｜研究版本 {spec.research_version}｜共同規格 v{spec.spec_version}"]

    def block(title: str, items: list[SpecItem], extra: Callable[[SpecItem], str] = lambda _: "") -> None:
        if not items:
            return
        lines.append(f"\n## {title}")
        for it in items:
            lines.append(f"- {it.id} [{it.status.value}]{extra(it)} {it.text}（來源：{', '.join(it.source_ids) or '無'}）")

    block("產品目標", spec.product_goals)
    block("目標使用者", spec.target_users)
    block("需求", spec.requirements, lambda r: f" ({r.priority})")  # type: ignore[attr-defined]
    block("選配功能", spec.optional_features)
    block("禁止功能", spec.forbidden_features)
    block("限制", spec.constraints, lambda c: f" ({c.category}{'，硬限制' if c.hard else ''})")  # type: ignore[attr-defined]
    if include_findings:
        block("研究發現", spec.research_findings)
    block("待決議題", spec.open_issues)
    if spec.glossary:
        lines.append("\n## 術語")
        for t in spec.glossary:
            lines.append(f"- {t.term}{f'（{t.english}）' if t.english else ''}：{t.definition}")
    return "\n".join(lines)


SENSITIVITY_TEXT = {
    "exportable": "可外送，可走雲端模型",
    "sensitive": "機敏，只走地端模型",
    "unknown": "未知，視同機敏，只走地端模型",
}


def gate1_summary(spec: CommonSpec, pkg: ResearchPackage) -> str:
    lines = [
        f"# 第一道管理審核：研究資料與共同規格",
        f"- 任務：{spec.task_id}｜研究版本：{spec.research_version}｜共同規格 v{spec.spec_version}（指紋 {spec.fingerprint()}）",
        f"- 研究來源：{len(pkg.sources)} 份（{pkg.received_via}）",
        f"- 資料分級：{spec.sensitivity}（{SENSITIVITY_TEXT.get(spec.sensitivity, '')}）",
        f"- 真人證據來源：{'、'.join(spec.human_evidence_ids) or '無'}",
        "- 對應 docs：本關等同「確認概念書」（CNPT），由人工暫代管理大師判定共同規格可否作為設計依據",
        "",
        "## 缺失",
    ]
    lines += [f"- [{m.severity}] {m.field}：{m.message}" for m in spec.missing] or ["- 無"]
    lines += ["", "## 矛盾"]
    lines += [f"- {c.topic}：{c.detail}" for c in spec.conflicts] or ["- 無"]
    lines += ["", "## 來源"]
    lines += [f"- {s.source_id}：{s.title}（{s.kind}）" for s in pkg.sources]
    lines += ["", spec_to_text(spec)]
    return "\n".join(lines)
