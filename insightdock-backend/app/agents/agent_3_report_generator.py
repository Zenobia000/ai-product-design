"""Agent 3：產生並修訂附出處連結的研究報告。"""
from datetime import datetime, timezone
from typing import Optional
import uuid

from llm import LLMProvider

from ._common import _ask, _clean
from .schemas import ReportDraft, ReportSection

APPROVED = ("accepted", "edited")

def build_report_draft(interview_id: str, title: str, segments: list[dict],
                       approved_findings: list, created_by: str,
                       llm: Optional[LLMProvider] = None,
                       known_names: Optional[list[str]] = None) -> ReportDraft:
    """模型 3：只用遮蔽後的逐字稿和已核准的 findings 起草報告。"""
    def clean(text: str) -> str:
        return _clean(text, known_names or [])

    all_safe_segments = [
        {"id": str(s["id"]), "speaker": clean(str(s["speaker"])),
         "text": clean(str(s["text_redacted"]))}
        for s in segments
    ]
    segments_by_id = {s["id"]: s for s in all_safe_segments}
    findings = []
    for f in approved_findings:
        if f.status not in APPROVED:
            continue
        ids = [sid for sid in f.segment_ids if sid in segments_by_id]
        if ids:
            findings.append({"text": clean(f.text), "topic": f.topic,
                             "source_segment_ids": ids})

    if not findings:
        raise ValueError("沒有可用的已核准分析結果，無法產生報告草稿")

    # 只把已核准 findings 引用到的逐字稿段落送給模型。
    allowed_ids = list(dict.fromkeys(
        sid for finding in findings for sid in finding["source_segment_ids"]
    ))
    valid_ids = set(allowed_ids)
    safe_segments = [segments_by_id[sid] for sid in allowed_ids]

    result, warnings = _ask(
        "你是研究報告助理。只能根據提供的已核准 findings 和遮蔽後逐字稿撰寫。"
        "不得增加無來源的事實；每個 section 至少引用一個 source_segment_ids。"
        "回傳 JSON：{\"title\":\"...\",\"executive_summary\":\"...\","
        "\"sections\":[{\"heading\":\"...\",\"text\":\"...\",\"source_segment_ids\":[\"...\"]}]}",
        {"title": clean(title), "approved_findings": findings,
         "redacted_transcript": safe_segments},
        llm,
    )

    sections: list[ReportSection] = []
    summary = ""
    report_title = clean(title)
    if result:
        summary = clean(str(result.get("executive_summary", "")))
        report_title = clean(str(result.get("title") or report_title))
        raw_sections = result.get("sections", [])
        if isinstance(raw_sections, list):
            for item in raw_sections:
                if not isinstance(item, dict):
                    continue
                raw_ids = item.get("source_segment_ids", [])
                if not isinstance(raw_ids, list):
                    continue
                ids = [sid for sid in raw_ids if sid in valid_ids]
                text = clean(str(item.get("text", "")))
                heading = clean(str(item.get("heading", "研究發現")))
                if ids and text:
                    sections.append(ReportSection(heading=heading, text=text,
                                                  source_segment_ids=ids))

    generator = "llm" if sections else "rule"
    if result is not None and not sections:
        warnings.append("模型產生的段落都沒有有效來源，已改用已核准結論直接排版")

    # fake 模式或 API 呼叫失敗時，流程仍能繼續，並保留出處引用。
    if not sections:
        sections = [ReportSection(
            heading=clean(str(f.topic or "研究發現")),
            text=clean(f.text),
            source_segment_ids=[sid for sid in f.segment_ids if sid in valid_ids],
        ) for f in approved_findings if f.status in APPROVED
            and any(sid in valid_ids for sid in f.segment_ids)]
    if not summary:
        summary = "；".join(section.text for section in sections[:3])
    if not sections:
        raise ValueError("模型報告沒有可驗證的來源段落")

    sections, coverage_warnings = _link_findings(sections, approved_findings, valid_ids)
    return ReportDraft(
        id=f"rd_{uuid.uuid4().hex[:12]}", interview_id=interview_id,
        title=report_title, executive_summary=summary, sections=sections,
        generator=generator, warnings=warnings + coverage_warnings,
        created_by=created_by,
        created_at=datetime.now(timezone.utc),
    )

def allowed_segment_ids(segments: list[dict], approved_findings: list) -> set[str]:
    """報告能引用的段落：已核准 findings 引用、且確實存在於這場訪談的段落。"""
    existing = {str(s["id"]) for s in segments}
    return {sid for f in approved_findings if f.status in APPROVED
            for sid in f.segment_ids if sid in existing}

def revise_report_draft(draft: ReportDraft, segments: list[dict], approved_findings: list, *,
                        title: Optional[str] = None, executive_summary: Optional[str] = None,
                        sections: Optional[list] = None,
                        known_names: Optional[list[str]] = None) -> ReportDraft:
    """研究員修改草稿（報告優化）。來源 ID 仍限制在已核准 findings 引用的段落，文字一律再遮蔽。"""
    def clean(text: str) -> str:
        return _clean(text, known_names or [])

    if title is None and executive_summary is None and sections is None:
        raise ValueError("修改時至少要提供 title、executive_summary 或 sections 其中一項")
    valid_ids = allowed_segment_ids(segments, approved_findings)
    new_sections = draft.sections
    if sections is not None:
        new_sections = []
        for i, s in enumerate(sections, 1):
            bad = [sid for sid in s.source_segment_ids if sid not in valid_ids]
            if bad:
                raise ValueError(f"第 {i} 段引用了不允許的段落：{'、'.join(bad)}"
                                 "（只能引用已核准 findings 的出處）")
            new_sections.append(ReportSection(heading=clean(s.heading), text=clean(s.text), source_segment_ids=list(dict.fromkeys(s.source_segment_ids))))
    new_sections, coverage_warnings = _link_findings(new_sections, approved_findings, valid_ids)
    return draft.model_copy(update={
        "title": clean(title) if title is not None else draft.title,
        "executive_summary": clean(executive_summary) if executive_summary is not None
                             else draft.executive_summary,
        "sections": new_sections,
        "warnings": coverage_warnings,      # 研究員改過後，舊的模型提醒不再適用
        "updated_at": datetime.now(timezone.utc),
    })

def _link_findings(sections: list[ReportSection], approved_findings: list,
                   valid_ids: set) -> tuple[list[ReportSection], list[str]]:
    """每段補上依據的 finding ID；列出沒被任何段落引用的已核准結論。"""
    approved = [f for f in approved_findings if f.status in APPROVED
                and any(sid in valid_ids for sid in f.segment_ids)]
    linked = []
    for s in sections:
        ids = set(s.source_segment_ids)
        linked.append(s.model_copy(update={
            "source_finding_ids": [f.id for f in approved if ids & set(f.segment_ids)]}))
    cited = {fid for s in linked for fid in s.source_finding_ids}
    missing = [f for f in approved if f.id not in cited]
    warnings = [f"有 {len(missing)} 條已核准結論沒有被報告引用，請確認是否遺漏"] if missing else []
    return linked, warnings
