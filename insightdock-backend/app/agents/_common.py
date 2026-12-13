"""三個模型共用的輔助工具：模型供應者、個資遮蔽、回覆格式。"""
from dataclasses import dataclass, field
import json
from typing import Optional

from llm import LLMError, LLMProvider, get_llm

from ..pipeline.redact import redact

@dataclass
class ModelReply:
    """模型 1、2 的回覆。generator=rule 代表沒有呼叫模型或呼叫失敗，內容來自規則版。"""
    text: str
    generator: str = "rule"
    warnings: list[str] = field(default_factory=list)

def _clean(text: str, known_names=()) -> str:
    """遮蔽個資。known_names＝同意書上的受測者姓名；規則本身抓不到人名，報告一定要傳。"""
    return redact(text, list(known_names))[0]

def _ask(system: str, payload: dict,
         llm: Optional[LLMProvider] = None) -> tuple[Optional[dict], list[str]]:
    """呼叫模型，回傳（結果或 None, 提醒）。fake 模式不呼叫也不提醒；呼叫失敗會記下原因。"""
    llm = llm or get_llm()
    if not llm.enabled:
        return None, []
    try:
        result = llm.chat_json(system, json.dumps(payload, ensure_ascii=False))
    except (LLMError, ValueError) as e:
        return None, [f"{llm.name} 呼叫失敗，改用規則版：{e}"]
    if not isinstance(result, dict):
        return None, ["模型回傳格式不符，改用規則版"]
    return result, []
