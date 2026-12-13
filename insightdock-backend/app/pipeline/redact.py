"""⑤ 個資遮蔽：台灣個資規則＋同意書姓名＋（可選）CKIP 中文實體辨識。

設計原則：個資遮蔽看重「召回率」（目標 ≥ 95%），寧可多遮也不要漏。
- 規則：手機、市話、身分證／居留證、Email、中文唸法的手機號碼
- 同意書上的受測者姓名：一定遮
- CKIP NER（USE_CKIP_NER=true）：抓出逐字稿裡提到的其他人名
- 正式版可再包進 Presidio，把以上規則註冊成 Presidio 的 recognizer
"""
import re
from functools import lru_cache

from ..config import settings

PLACEHOLDER = {"姓名": "[姓名]", "電話": "[電話]", "身分證": "[身分證]", "Email": "[Email]", "地址": "[地址]", "其他": "[個資]"}

_CN_DIGIT = "[零〇一二三四五六七八九]"
RULES = [
    ("Email", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("身分證", re.compile(r"(?<![A-Za-z0-9])[A-Za-z][1289]\d{8}(?!\d)")),          # 身分證、新式居留證
    ("電話", re.compile(r"(?<!\d)09\d{2}[-\s]?\d{3}[-\s]?\d{3}(?!\d)")),            # 手機
    ("電話", re.compile(r"(?<!\d)\(?0[2-8]\d?\)?[-\s]?\d{3,4}[-\s]?\d{4}(?!\d)")),  # 市話
    ("電話", re.compile(rf"[零〇]九{_CN_DIGIT}{{8}}")),                               # 口語：零九一二…
]

_ID_LETTER = {c: n for c, n in zip("ABCDEFGHJKLMNPQRSTUVXYWZIO", range(10, 36))}


def is_valid_tw_id(s: str) -> bool:
    """身分證檢查碼驗證（僅供統計，遮蔽時不管檢查碼對不對都會遮）"""
    s = s.upper()
    if not re.fullmatch(r"[A-Z][12]\d{8}", s):
        return False
    n = _ID_LETTER[s[0]]
    total = n // 10 + (n % 10) * 9 + sum(int(d) * w for d, w in zip(s[1:9], range(8, 0, -1))) + int(s[9])
    return total % 10 == 0


@lru_cache(maxsize=1)
def _load_ckip():
    from ckip_transformers.nlp import CkipNerChunker
    return CkipNerChunker(model="bert-base")


def _ckip_names(text: str) -> list[tuple[int, int]]:
    ents = _load_ckip()([text])[0]
    return [(e.idx[0], e.idx[1]) for e in ents if e.ner == "PERSON"]


def find_pii(text: str, known_names: list[str] = ()) -> list[dict]:
    spans = []
    for pii_type, pattern in RULES:
        for m in pattern.finditer(text):
            spans.append({"type": pii_type, "start": m.start(), "end": m.end(), "source": "rule"})
    for name in known_names:
        if not name:
            continue
        for m in re.finditer(re.escape(name), text):
            spans.append({"type": "姓名", "start": m.start(), "end": m.end(), "source": "consent_form"})
        # 只叫名字不叫姓，例如「王小明」被叫成「小明」
        if len(name) == 3:
            for m in re.finditer(re.escape(name[1:]), text):
                spans.append({"type": "姓名", "start": m.start(), "end": m.end(), "source": "consent_form"})
    if settings.USE_CKIP_NER:
        for s, e in _ckip_names(text):
            spans.append({"type": "姓名", "start": s, "end": e, "source": "ckip"})
    return _merge(spans)


def _merge(spans: list[dict]) -> list[dict]:
    """重疊的範圍合併成一個，保留範圍較大的那個類型"""
    spans = sorted(spans, key=lambda s: (s["start"], -(s["end"] - s["start"])))
    merged = []
    for s in spans:
        if merged and s["start"] < merged[-1]["end"]:
            merged[-1]["end"] = max(merged[-1]["end"], s["end"])
        else:
            merged.append(dict(s))
    return merged


def redact(text: str, known_names: list[str] = ()) -> tuple[str, list[dict]]:
    """回傳（遮蔽後文字, 個資位置）。位置是對應原文的。"""
    spans = find_pii(text, known_names)
    out, last = [], 0
    for s in spans:
        out.append(text[last:s["start"]])
        out.append(PLACEHOLDER[s["type"]])
        last = s["end"]
    out.append(text[last:])
    return "".join(out), spans
