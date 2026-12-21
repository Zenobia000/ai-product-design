"""預檢的提示詞與輸出 schema（PREC AI 輸出規格 §3、docs/ai/prompts/ 的樣板）。

三個設計原則（docs/ai/prompts/README.md §2）：
1. 模型只產生它該判斷的欄位（title、location、steps、trace_step_ids）；信封、`run_id`、`origin`、
   版本、`evidence_ids`、狀態由 Worker 補，所以模型「越權填欄位」在結構上不會發生。
2. 引用限制在輸入的 ID 內，靠 schema 強制：`trace_step_ids` 設成 enum，只列 `result=ok` 的步驟，
   被擋或逾時的步驟選不到。
3. 狀態與未完成步驟由程式依操作紀錄判定，不採模型自報。
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from string import Template
from typing import Any

from insightdock.core.contracts import StepResult, TraceStep

PROMPTS = Path(__file__).resolve().parent / "prompts"
_STR = {"type": "string", "minLength": 1}


@dataclass(frozen=True)
class PromptParts:
    system: str
    user: str
    schema: dict[str, Any]


def trace_lines(trace: Sequence[TraceStep]) -> str:
    return "\n".join(
        f"- {s.step_id}｜{s.location}｜{s.action}｜結果：{s.result.value}"
        + (f"｜備註：{s.note}" if s.note else "")
        for s in trace
    )


def output_schema(trace: Sequence[TraceStep]) -> dict[str, Any]:
    """依這次的操作紀錄動態產生；`trace_step_ids` 只能選成功執行的步驟。"""
    ok_steps = [s.step_id for s in trace if s.result == StepResult.ok]
    issue = {
        "type": "object",
        "properties": {
            "title": _STR,
            "location": _STR,
            "steps": {"type": "array", "minItems": 1, "items": _STR},
            "trace_step_ids": {
                "type": "array", "minItems": 1, "items": {"type": "string", "enum": ok_steps},
            },
        },
        "required": ["title", "location", "steps", "trace_step_ids"],
        "additionalProperties": False,
    }
    return {
        "type": "object",
        "properties": {"issues": {"type": "array", "items": issue}},
        "required": ["issues"],
        "additionalProperties": False,
    }


def build(
    prototype_label: str, authorized_scope: Sequence[str], trace: Sequence[TraceStep]
) -> PromptParts:
    system = (PROMPTS / "system.txt").read_text(encoding="utf-8")
    user = Template((PROMPTS / "user.txt").read_text(encoding="utf-8")).substitute(
        prototype_version=prototype_label,
        authorized_scope="、".join(authorized_scope),
        trace=trace_lines(trace),
    )
    return PromptParts(system=system, user=user, schema=output_schema(trace))


def validate(value: Any, schema: dict[str, Any], path: str = "$") -> list[str]:
    """極簡 JSON schema 驗證（與 evals/run_eval.py 同一組規則）：模型輸出不符就整份視同 ERROR。"""
    errs: list[str] = []
    kind = schema.get("type")
    types = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool}
    if kind and not isinstance(value, types[kind]):
        return [f"{path} 型別應為 {kind}"]
    if "enum" in schema and value not in schema["enum"]:
        errs.append(f"{path} 值 {value!r} 不在允許清單")
    if kind == "string" and len(value) < schema.get("minLength", 0):
        errs.append(f"{path} 字串過短")
    if kind == "array":
        if len(value) < schema.get("minItems", 0):
            errs.append(f"{path} 至少 {schema['minItems']} 項")
        for i, v in enumerate(value):
            errs += validate(v, schema.get("items", {}), f"{path}[{i}]")
    if kind == "object":
        props = schema.get("properties", {})
        errs += [f"{path}.{k} 缺少" for k in schema.get("required", []) if k not in value]
        if schema.get("additionalProperties") is False:
            errs += [f"{path}.{k} 不允許的欄位" for k in value if k not in props]
        for k, v in value.items():
            if k in props:
                errs += validate(v, props[k], f"{path}.{k}")
    return errs
