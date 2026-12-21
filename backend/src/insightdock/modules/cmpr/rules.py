"""CMPR 的判定規則：純邏輯，不做 I/O。

達標門檻（使用者 2026-12-21 決定，Q-002）：複測輪的任務完成比例（完成數 ÷ 有效嘗試數）
**嚴格大於** 70% 才算達標，剛好 70% 不算。差值（複測完成數 − 初測完成數）照算、照顯示，
當參考資訊，不再當判定依據。

**待確認（PM 假設）**：每輪最少有效樣本數（`MIN_VALID_SAMPLES`＝5）、「條件可比」的檢核欄位
（`COMPARABLE_FIELDS`）。判定算法與門檻全部集中在這個檔案，之後要改只改這裡：
- 達標＝`completion_rate_exceeds_threshold`（比例 > `REQUIRED_RATE`）
- 差值＝`compute_delta`（參考資訊）
- 條件可比＝兩輪所用計畫版本在 `COMPARABLE_FIELDS` 上完全相同
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from insightdock.core.contracts import ComparisonResult, RoundResult, TestPlan
from insightdock.core.contracts.plan import Completeness

REQUIRED_RATE = 0.70  # 使用者決定（2026-12-21）：複測完成比例須嚴格大於 70%
MIN_VALID_SAMPLES = 5  # 待確認（PM 假設）：每輪至少 5 位有效樣本；SRS §6.2 #1 建議 5 人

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
    delta: int  # 參考資訊
    rate: float | None  # 複測完成比例（0～1）；有效嘗試數為 0 時 None


def compute_delta(baseline: RoundResult, retest: RoundResult) -> int:
    """差值＝複測完成數 − 初測完成數。參考資訊，不是判定依據（使用者 2026-12-21）。"""
    return retest.completed - baseline.completed


def retest_rate(retest: RoundResult) -> float | None:
    """複測完成比例，只供顯示與紀錄；判定不用這個浮點數。"""
    if retest.valid_attempts == 0:
        return None
    return retest.completed / retest.valid_attempts


def completion_rate_exceeds_threshold(retest: RoundResult) -> bool:
    """複測完成比例是否嚴格大於 `REQUIRED_RATE`。用分數比較，不用浮點數（7/10 剛好不算）。

    有效嘗試數為 0 時比例無意義，回 False；`judge` 會在那之前先判無法判定。
    """
    if retest.valid_attempts == 0:
        return False
    return Fraction(retest.completed, retest.valid_attempts) > Fraction(str(REQUIRED_RATE))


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
    只有三者皆無，才會依複測完成比例判「達標」（> 70%）或「未達標」。
    """
    delta = compute_delta(baseline, retest)
    rate = retest_rate(retest)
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
    if retest.valid_attempts == 0:
        reasons.append("複測輪沒有有效嘗試")
    if reasons:
        return Judgement(ComparisonResult.undeterminable, reasons, delta, rate)
    if completion_rate_exceeds_threshold(retest):
        return Judgement(ComparisonResult.met, [], delta, rate)
    percent = int(REQUIRED_RATE * 100)
    shown = f"{(rate or 0) * 100:.0f}%"
    return Judgement(
        ComparisonResult.not_met,
        [f"複測完成比例 {shown}（{retest.completed}／{retest.valid_attempts}），未超過 {percent}%"],
        delta,
        rate,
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
