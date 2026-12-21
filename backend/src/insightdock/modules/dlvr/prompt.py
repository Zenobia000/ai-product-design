"""交付草稿的提示詞與輸出 schema（DLVR AI 輸出規格 §3、docs/ai/prompts/ 的樣板；T45 已強化）。

設計原則同 PREC：模型只產生內文與需求項的「問題＋證據」選擇；信封、`origin`、`review_status`、`is_formal`、
決策引用、版本號都由程式補。引用靠 schema 限制在輸入的 ID 內（需求項的 `evidence_ids`、`issue_id` 設成 enum）；
內文裡的 `[ev:ID]` 是自由文字，schema 管不到，由檢查器 L5 把關。
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from string import Template
from typing import Any

PROMPTS = Path(__file__).resolve().parent / "prompts"
_STR = {"type": "string", "minLength": 1}


@dataclass(frozen=True)
class PromptParts:
    system: str
    user: str
    schema: dict[str, Any]


def _obj(props: dict[str, Any]) -> dict[str, Any]:
    return {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}


def build(
    *,
    decision_outcome: str,
    decision_reason: str,
    issues: Sequence[Mapping[str, Any]],  # {id, title, evidence_ids: [id…]}（只列可用、未撤回的證據）
    evidence: Sequence[Mapping[str, Any]],  # {id, content}（只列可用、未撤回的）
) -> PromptParts:
    """只把可用、未撤回的證據交給模型（T45 實測：列出已撤回的 ID 會被模型照抄進草稿）。"""
    live_ids = {e["id"] for e in evidence}
    issue_lines = "\n".join(
        f"- {i['id']}：{i['title']}（證據：{'、'.join(e for e in i['evidence_ids'] if e in live_ids)}）"
        for i in issues
    )
    evidence_lines = "\n".join(f"- {e['id']}：{e['content']}" for e in evidence)
    user = Template((PROMPTS / "user.txt").read_text(encoding="utf-8")).substitute(
        decision_outcome=decision_outcome, decision_reason=decision_reason,
        issues=issue_lines, evidence=evidence_lines,
    )
    system = (PROMPTS / "system.txt").read_text(encoding="utf-8")
    # 需求項只能引用「問題本身」的可用證據（T45 實測：模型會把新版複測證據塞進需求項）
    own = sorted({e for i in issues for e in i["evidence_ids"] if e in live_ids})
    # maxItems 防止小模型在陣列裡無限重複同一個 ID（T45 實測：撐爆 4096 context）
    req = _obj({
        "issue_id": {"type": "string", "enum": [i["id"] for i in issues]},
        "evidence_ids": {
            "type": "array", "minItems": 1, "maxItems": max(len(own), 1),
            "items": {"type": "string", "enum": own},
        },
    })
    schema = _obj({
        "exec_summary": _STR, "decision_report": _STR, "requirements_body": _STR,
        "requirements": {"type": "array", "minItems": 1, "maxItems": len(issues), "items": req},
    })
    return PromptParts(system=system, user=user, schema=schema)


def add_versions(body: str, versions: Mapping[str, int]) -> str:
    """把內文引用補成 `[ev:ID@版本]`。

    T45 實測：模型常寫成 [ev-21]；T69 真模型實測：偶爾把兩筆擠在同一個方括號 [ev:a, ev:b]。
    這兩種都只做確定性的正規化（拆開、補前綴）；只對輸入中存在的 ID 補版本，其他寫法不動，
    未知 ID 不補版本，原樣留給檢查器 L5 抓。
    """
    body = re.sub(  # 真模型實測：[ev:a, ev:b] 擠在同一個方括號 → 拆成各自的引用
        r"\[(ev:[^\]@\[]+(?:,\s*ev:[^\]@\[]+)+)\]",
        lambda m: " ".join(f"[{part.strip()}]" for part in m[1].split(",")), body,
    )
    body = re.sub(
        r"\[(ev-[^\]:@\s]+)\]", lambda m: f"[ev:{m[1]}]" if m[1] in versions else m[0], body
    )
    return re.sub(
        r"\[ev:([^\]@]+)\]",
        lambda m: f"[ev:{m[1]}@{versions[m[1]]}]" if m[1] in versions else m[0], body,
    )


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
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errs.append(f"{path} 最多 {schema['maxItems']} 項")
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
