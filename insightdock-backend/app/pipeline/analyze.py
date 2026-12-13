"""⑥ AI 分析：摘要、話題分類，每一條都附出處（逐字稿段落 id）。

- LLM 模式：把遮蔽後的逐字稿（含段落 id）給模型，要求回傳 JSON。
- fake 模式：用關鍵字規則產生，讓流程能跑完。
- 不論哪種模式，最後都會「檢查出處」：引用了不存在的段落就丟掉，
  這是「摘要出處正確率」的第一道防線（研究員確認是第二道）。
- 模型呼叫失敗時退回規則版，但會在 Finding.generator 標成 rule、並回報原因，
  不會讓規則版結果冒充模型結果。
"""
from dataclasses import dataclass, field
from typing import Optional

from llm import LLMError, LLMProvider, get_llm

from ..schemas import Finding
from ..store import new_id

# 話題分類標籤：正式版由「資料分析與知識庫」組員從人工標註整理出來
TOPIC_KEYWORDS = {
    "操作困難": ["找不到", "卡住", "不知道", "看不懂", "按錯", "很難"],
    "價格與付費": ["價格", "太貴", "付費", "運費", "優惠"],
    "信任與隱私": ["擔心", "安全", "隱私", "個資", "怕"],
    "正面回饋": ["方便", "喜歡", "很快", "清楚", "好用"],
}

SYSTEM_PROMPT = """你是 UX 研究助理，負責整理使用者訪談逐字稿。
規則：
1. 只能根據逐字稿內容，不可以推測逐字稿沒有說的事。
2. 每一條摘要和話題都要列出依據的段落 id（segment_ids），至少一個。
3. 話題只能從這些標籤選：{topics}。
4. 逐字稿中的 [姓名]、[電話] 等是已遮蔽的個資，不要試圖還原。
5. 用繁體中文，回傳 JSON：
{{"summaries": [{{"text": "...", "segment_ids": ["..."]}}],
  "topics": [{{"topic": "...", "text": "...", "segment_ids": ["..."]}}]}}"""


def _format_transcript(segments: list[dict]) -> str:
    return "\n".join(f"[{s['id']}] {s['speaker']}：{s['text_redacted']}" for s in segments)


def _rule_based(segments: list[dict]) -> dict:
    topics, by_topic = [], {}
    for s in segments:
        if s["speaker"] in ("主訪", "副訪"):
            continue
        for topic, kws in TOPIC_KEYWORDS.items():
            if any(k in s["text_redacted"] for k in kws):
                by_topic.setdefault(topic, []).append(s["id"])
                topics.append({"topic": topic, "text": s["text_redacted"], "segment_ids": [s["id"]]})
    summaries = [{"text": f"受訪者有 {len(ids)} 處提到「{t}」相關內容。", "segment_ids": ids}
                 for t, ids in by_topic.items()]
    return {"summaries": summaries, "topics": topics}


@dataclass
class AnalysisResult:
    findings: list[Finding]
    generator: str                              # "llm" 或 "rule"
    warnings: list[str] = field(default_factory=list)


def run_analysis(interview_id: str, segments: list[dict],
                 llm: Optional[LLMProvider] = None) -> AnalysisResult:
    """segments 必須已經遮蔽（text_redacted）。llm 不給就用目前設定的 provider。"""
    llm = llm or get_llm()
    warnings: list[str] = []
    generator = "rule"
    if not llm.enabled:
        raw = _rule_based(segments)
    else:
        try:
            raw = llm.chat_json(SYSTEM_PROMPT.format(topics="、".join(TOPIC_KEYWORDS)),
                                _format_transcript(segments))
            generator = "llm"
        except LLMError as e:
            raw = _rule_based(segments)   # API 失敗時退回規則版，流程不中斷，但要記下來
            warnings.append(f"AI 分析改用關鍵字規則（{llm.name} 呼叫失敗：{e}）")

    findings = _validated_findings(interview_id, segments, raw, generator)
    if generator == "llm" and not findings:
        warnings.append("模型回傳的結果都沒有有效出處，已全部捨棄")
    return AnalysisResult(findings=findings, generator=generator, warnings=warnings)


def analyze(interview_id: str, segments: list[dict],
            llm: Optional[LLMProvider] = None) -> list[Finding]:
    """只要 findings 時用這個；要知道有沒有退回規則版請用 run_analysis。"""
    return run_analysis(interview_id, segments, llm).findings


def _validated_findings(interview_id: str, segments: list[dict], raw: dict,
                        generator: str) -> list[Finding]:
    """檢查出處：引用不存在的段落就丟掉；沒有任何有效出處的整條不採用。"""
    if not isinstance(raw, dict):
        return []
    valid_ids = {s["id"] for s in segments}
    findings = []
    for kind, key in (("summary", "summaries"), ("topic", "topics")):
        items = raw.get(key, [])
        for item in items if isinstance(items, list) else []:
            if not isinstance(item, dict):
                continue
            ids = [i for i in item.get("segment_ids") or [] if i in valid_ids]
            if not ids or not item.get("text"):
                continue   # 沒有有效出處 → 不採用
            findings.append(Finding(id=new_id("fd"), interview_id=interview_id, kind=kind,
                                    text=str(item["text"]), topic=item.get("topic"),
                                    segment_ids=ids, generator=generator))
    return findings
