"""預檢輸出的斷言 A1～A7（PREC AI 輸出規格 §4.1）：純邏輯，不做 I/O。

和 `evals/checks/check_prec_output.py` 的 `check_issue` 是同一組規則，輸入也是同樣的字典形狀，
所以可以直接拿 evals 的種子資料對照（見 tests/unit/test_prec_checks.py 的對照測試）。
斷言是對「組好的候選問題」跑的：沒通過的降級（畫面標「AI 觀察（證據未通過檢查）」、預設不勾選），
不刪除、不隱藏；降級標示是這裡的衍生結果，記在預檢報告，不寫回 Issue。
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

AI_ORIGIN = "ai_observation"
LABEL = "AI 觀察"
DEGRADED_LABEL = "AI 觀察（證據未通過檢查）"
REQUIRED = (
    "id", "version", "project_id", "origin", "title", "location", "steps",
    "trace_step_ids", "prototype_version_ref", "run_id", "evidence_ids",
)


def check_issue(
    issue: Mapping[str, Any],
    trace: Sequence[Mapping[str, Any]],
    prototype_version_ref: Mapping[str, Any],
    run_id: str,
) -> list[str]:
    """回傳失敗清單（空＝通過）。每條以斷言編號開頭，例如「A5 …」。"""
    steps_by_id = {s["step_id"]: s for s in trace}
    fails: list[str] = []
    missing = [k for k in REQUIRED if k not in issue]
    if missing:
        fails.append(f"A1 缺欄位 {missing}")
    if issue.get("origin") != AI_ORIGIN:
        fails.append(f"A2 origin 須為 {AI_ORIGIN}，實為 {issue.get('origin')!r}")
    if not (issue.get("location") and issue.get("steps") and issue.get("prototype_version_ref")):
        fails.append("A3 位置／步驟／版本有空值（AI-PREC-03）")
    if issue.get("prototype_version_ref") != dict(prototype_version_ref):
        fails.append("A4 prototype_version_ref 與預檢所選版本不符")
    ids = list(issue.get("trace_step_ids") or [])
    unknown = [s for s in ids if s not in steps_by_id]
    if not ids:
        fails.append("A5 trace_step_ids 為空")
    elif unknown:
        fails.append(f"A5 trace_step_ids 不在本次操作紀錄內：{unknown}")
    not_ok = [s for s in ids if s in steps_by_id and steps_by_id[s]["result"] != "ok"]
    if not_ok:
        fails.append(f"A6 引用未成功執行的步驟 {not_ok}")
    if issue.get("evidence_ids"):
        fails.append("A7 預檢階段 evidence_ids 必須為空（AI 軌跡不得當真人證據）")
    if issue.get("run_id") != run_id:
        fails.append("A1 run_id 與本次預檢不符")
    return fails


def label_for(failures: Sequence[str]) -> str:
    """畫面上的標示：通過是「AI 觀察」，沒通過是「AI 觀察（證據未通過檢查）」；永遠不顯示模型給的 origin。"""
    return LABEL if not failures else DEGRADED_LABEL


def default_selected(failures: Sequence[str]) -> bool:
    """FR-PREC-14：沒通過 A1～A7 任一項的候選，進入檢視畫面時預設不勾選（研究員之後仍可手動勾）。"""
    return not failures
