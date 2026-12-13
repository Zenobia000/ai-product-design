"""② AI 漏問檢核：對照訪談大綱，找出還沒問到的核心題目。

規則版（預設）：用中文字的雙字組（bigram）重疊度，比對大綱題目和主訪說過的話。
LLM 版：LLM_PROVIDER 不是 fake 時改問模型，語意比對比較準。
不論哪種，結果只是「提醒」，要不要補問由主訪決定。
"""
import re

from typing import Optional

from llm import LLMError, LLMProvider, get_llm

THRESHOLD = 0.35   # 用真實訪談調整


def _bigrams(text: str) -> set[str]:
    t = re.sub(r"[\s，。？！、,.?!：:「」]", "", text)
    return {t[i:i + 2] for i in range(len(t) - 1)}


def _score(question: str, utterance: str) -> float:
    q = _bigrams(question)
    return len(q & _bigrams(utterance)) / len(q) if q else 0.0


def check_rule_based(outline: list[str], utterances: list[str]) -> list[dict]:
    items = []
    for q in outline:
        best, evidence = 0.0, None
        for u in utterances:
            sc = _score(q, u)
            if sc > best:
                best, evidence = sc, u
        items.append({"question": q, "covered": best >= THRESHOLD,
                      "score": round(best, 2), "evidence": evidence if best >= THRESHOLD else None})
    return items


LLM_PROMPT = """判斷訪談大綱的每一題，主訪是否已經問過（意思相同即可，不必字字相同）。
回傳 JSON：{"items": [{"question": "原題目", "covered": true/false, "evidence": "主訪問過的那句話或 null"}]}"""


def check(outline: list[str], utterances: list[str]) -> list[dict]:
    return check_with_generator(outline, utterances)[0]


def check_with_generator(outline: list[str], utterances: list[str],
                         llm: Optional[LLMProvider] = None) -> tuple[list[dict], str]:
    """回傳（檢核結果, "llm" 或 "rule"），讓前端知道這次是誰判斷的。"""
    llm = llm or get_llm()
    if llm.enabled:
        try:
            user = "大綱：\n" + "\n".join(f"- {q}" for q in outline) + "\n\n主訪說過的話：\n" + "\n".join(utterances)
            raw = llm.chat_json(LLM_PROMPT, user)
            items = [{"question": i["question"], "covered": bool(i["covered"]),
                      "score": 1.0 if i["covered"] else 0.0, "evidence": i.get("evidence")}
                     for i in raw.get("items", [])]
            return items, "llm"
        except (LLMError, KeyError, TypeError, AttributeError):
            pass
    return check_rule_based(outline, utterances), "rule"
