"""把模型回覆的文字整理成 JSON 物件。

常見的干擾：
- 推理模型（DeepSeek-R1、Qwen3 等）會在前面輸出 <think>…</think>
- 很多模型會把 JSON 包在 ```json … ``` 裡
- JSON 前後多了一兩句說明文字
"""
import json
import re

from .base import LLMError

_THINK = re.compile(r"<think>.*?</think>", re.DOTALL | re.IGNORECASE)
_FENCE_START = re.compile(r"^```(?:json)?\s*", re.IGNORECASE)
_FENCE_END = re.compile(r"\s*```\s*$")


def clean_reply(content: str) -> str:
    text = _THINK.sub("", content or "").strip().lstrip("﻿")
    text = _FENCE_START.sub("", text)
    text = _FENCE_END.sub("", text)
    return text.strip()


def parse_json_reply(content: str) -> dict:
    """回傳 dict；找不到合法的 JSON 物件就丟 LLMError。"""
    text = clean_reply(content)
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        value = _first_json_object(text)
    if not isinstance(value, dict):
        raise LLMError(f"模型沒有回傳 JSON 物件：{text[:200]}")
    return value


def _first_json_object(text: str):
    """JSON 前後夾了說明文字時，取第一個完整的 {...}。"""
    decoder = json.JSONDecoder()
    for match in re.finditer(r"\{", text):
        try:
            value, _ = decoder.raw_decode(text[match.start():])
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value
    raise LLMError(f"模型沒有回傳合法 JSON：{text[:200]}")
