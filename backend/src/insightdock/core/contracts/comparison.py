"""v1／v2 比較（ADR-004 附錄 A.5 Comparison，CMPR-1）。

`result`、`delta`、`retest_rate` 是系統依事前標準與兩輪結果算出來的，使用者不能填；每次重新判定（補測）是新版本。
採用決策是獨立的 Decision（decision_type=adoption，target_ref 指向這個版本），不存回這裡：
讀取時取該版本最新一筆採用決策推算（與 RedesignProposal 的核可狀態同一個原則）。
"""

from __future__ import annotations

from enum import StrEnum
from typing import ClassVar

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .envelope import Envelope, Ref


class ComparisonResult(StrEnum):
    met = "met"  # 達標
    not_met = "not_met"  # 未達標
    undeterminable = "undeterminable"  # 無法判定


class RoundResult(BaseModel):
    """一輪的結果。單位：有效樣本數、完成數、有效嘗試數；完成與嘗試並列，不合併成比率。"""

    model_config = ConfigDict(frozen=True, extra="forbid")

    round_ref: Ref
    valid_samples: int = Field(ge=0)
    completed: int = Field(ge=0)
    valid_attempts: int = Field(ge=0)

    @model_validator(mode="after")
    def _completed_within_attempts(self) -> RoundResult:
        if self.completed > self.valid_attempts:
            raise ValueError("完成數不得大於有效嘗試數")
        return self


class Comparison(Envelope):
    object_kind: ClassVar[str] = "comparison"
    system_fields: ClassVar[frozenset[str]] = frozenset(
        {"delta", "retest_rate", "result", "result_reasons"}
    )

    baseline_round_ref: Ref  # 初測輪（v1）
    retest_round_ref: Ref  # 複測輪（v2）
    rounds: list[RoundResult] = Field(min_length=2)
    delta: int  # 差值＝複測完成數 − 初測完成數；參考資訊，不參與判定（使用者 2026-12-21）
    # 複測完成比例＝複測輪完成數 ÷ 有效嘗試數（0～1），只供顯示與紀錄；有效嘗試數為 0 時為 None
    retest_rate: float | None = Field(default=None, ge=0, le=1)
    observation: str | None = None
    threshold_ref: Ref | None = None  # 判定所用的事前標準（初測輪開測時固定的計畫版本）
    result: ComparisonResult
    result_reasons: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _rounds_and_result_are_consistent(self) -> Comparison:
        refs = {r.round_ref.key() for r in self.rounds}
        if self.baseline_round_ref.key() not in refs or self.retest_round_ref.key() not in refs:
            raise ValueError("rounds 必須含初測輪與複測輪的結果")
        if len(refs) != len(self.rounds):
            raise ValueError("同一輪不得重複列入 rounds")
        if self.baseline_round_ref == self.retest_round_ref:
            raise ValueError("初測輪與複測輪不得是同一輪")
        if self.result != ComparisonResult.met and not self.result_reasons:
            raise ValueError("result 不是 met 時必須有 result_reasons")
        if self.result != ComparisonResult.undeterminable and self.threshold_ref is None:
            raise ValueError("已判定（達標或未達標）必須指向判定所用的事前標準 threshold_ref")
        return self
