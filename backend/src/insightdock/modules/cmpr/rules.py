"""CMPR 的判定規則：純邏輯，不做 I/O。

**待確認（Q-002）**：最小有效樣本數、達標門檻、差值計算式、「條件可比」的檢核欄位都還沒定。
demo 照 UIUX 種子的寫法，並且全部集中在這個檔案的常數與單一函式，之後換算法只改這裡：
- 差值＝複測完成數 − 初測完成數（`compute_delta`）
- 達標＝差值 ≥ `REQUIRED_DELTA`（+2）
- 有效樣本最少 `MIN_VALID_SAMPLES`（5）
- 條件可比＝兩輪所用計畫版本在 `COMPARABLE_FIELDS` 上完全相同
"""

from __future__ import annotations

from dataclasses import dataclass

from insightdock.core.contracts import ComparisonResult, RoundResult, TestPlan
from insightdock.core.contracts.plan import Completeness

MIN_VALID_SAMPLES = 5  # 待確認（Q-002）：SRS §6.2 #1 建議 5 人
REQUIRED_DELTA = 2  # 待確認（Q-002）：UIUX 種子的「完成數 +2」

# 兩輪「測試條件」是否一致要比的計畫欄位（待確認 Q-002）。
# 至少涵蓋受測族群、核心任務、樣本條件（SRS §1.4）；成功條件與複測門檻也要一致，
# 否則等於門檻在開測後被改過（門檻在測試前定好，事後不能改）。
COMPARABLE_FIELDS: dict[str, str] = {
    "target_segment": "受測族群",
    "core_tasks": "核心任務",
    "sample_criteria": "樣本條件",
    "success_criteria": "成功條件",
    "retest_threshold": "複測門檻",
}

REASON_STANDARD_MISSING = "事前標準缺漏"
REASON_SAMPLE = "樣本不足"
REASON_CONDITIONS = "測試條件不可比"


@dataclass(frozen=True)
class Judgement:
    result: ComparisonResult
    reasons: list[str]
    delta: int


def compute_delta(baseline: RoundResult, retest: RoundResult) -> int:
    """差值（待確認 Q-002）。換算法只改這個函式。"""
    return retest.completed - baseline.completed


def standard_missing(plan: TestPlan | None) -> bool:
    """事前標準缺漏：該輪沒有固定的計畫版本，或計畫版本不完整（七欄沒填齊）。"""
    return plan is None or plan.completeness != Completeness.complete


def differing_conditions(baseline: TestPlan, retest: TestPlan) -> list[str]:
    """兩輪計畫版本不一致的欄位（中文名，依 COMPARABLE_FIELDS 順序）。空清單＝條件可比。"""
    return [
        label
        for name, label in COMPARABLE_FIELDS.items()
        if getattr(baseline, name) != getattr(retest, name)
    ]


def judge(
    baseline: RoundResult,
    retest: RoundResult,
    baseline_plan: TestPlan | None,
    retest_plan: TestPlan | None,
) -> Judgement:
    """依事前標準判定。三種結果：達標／未達標／無法判定（附原因）。

    無法判定的原因可以同時有多個（一次列出，不只第一個）：事前標準缺漏、樣本不足、條件不可比。
    只有三者皆無，才會依差值判「達標」或「未達標」。
    """
    delta = compute_delta(baseline, retest)
    reasons: list[str] = []
    if standard_missing(baseline_plan) or standard_missing(retest_plan):
        reasons.append(f"{REASON_STANDARD_MISSING}：兩輪都須固定一份完整的測試計畫版本")
    for label, counts in (("v1", baseline), ("v2", retest)):
        if counts.valid_samples < MIN_VALID_SAMPLES:
            reasons.append(
                f"{REASON_SAMPLE}：{label} 有效樣本 {counts.valid_samples}／最少 {MIN_VALID_SAMPLES}"
            )
    if baseline_plan is not None and retest_plan is not None and not (
        standard_missing(baseline_plan) or standard_missing(retest_plan)
    ):
        differing = differing_conditions(baseline_plan, retest_plan)
        if differing:
            reasons.append(f"{REASON_CONDITIONS}：{'、'.join(differing)}不一致")
    if reasons:
        return Judgement(ComparisonResult.undeterminable, reasons, delta)
    if delta >= REQUIRED_DELTA:
        return Judgement(ComparisonResult.met, [], delta)
    return Judgement(
        ComparisonResult.not_met,
        [f"完成數增加 {delta}，未達複測門檻（需增加 {REQUIRED_DELTA}）"],
        delta,
    )


def adoption_block(result: ComparisonResult, outcome: str) -> str | None:
    """這個判定結果下能不能記錄這個決策；不能就回原因（FR-CMPR-12、PRD §4.2）。

    - 無法判定：任何決策都不能記錄（先補測或補標準）。
    - 未達標：不能採用；可調整、暫緩、結束。
    - 達標：四種都可以；達標不等於採用，採用一定由 PM 記錄。
    """
    if result == ComparisonResult.undeterminable:
        return "無法判定時不能記錄採用。請先補測，或補齊事前標準"
    if result == ComparisonResult.not_met and outcome == "adopt":
        return "未達標不能採用；可選調整、暫緩或結束"
    return None
