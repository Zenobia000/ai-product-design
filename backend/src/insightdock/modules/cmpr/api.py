"""CMPR 的 router（docs/06_api/CMPR-api-draft.md §3）。URL 與狀態碼是提議。

請求與回應都用 Pydantic 模型，OpenAPI 會帶出型別。
新建回 201，同一個 Idempotency-Key 與內容重複送出回 200。
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from fastapi import APIRouter, Depends, Header, Response
from pydantic import BaseModel, ConfigDict, Field, model_validator

from insightdock.core.api import current_user
from insightdock.core.contracts import Comparison, Ref, RoundResult

from .service import ComparisonDraft, ComparisonService, ComparisonView, DecisionStatus


class RoundResultInput(BaseModel):
    """一輪的結果（研究員填）。完成數不得大於有效嘗試數。"""

    model_config = ConfigDict(extra="forbid")

    round_ref: Ref
    valid_samples: int = Field(ge=0)
    completed: int = Field(ge=0)
    valid_attempts: int = Field(ge=0)

    @model_validator(mode="after")
    def _completed_within_attempts(self) -> RoundResultInput:
        if self.completed > self.valid_attempts:
            raise ValueError("完成數不得大於有效嘗試數")
        return self


class ComparisonInput(BaseModel):
    """建立對照。`delta`、`result`、`result_reasons`、`threshold_ref` 由系統算，多給會被擋。"""

    model_config = ConfigDict(extra="forbid")

    baseline_round_ref: Ref
    retest_round_ref: Ref
    rounds: list[RoundResultInput]
    observation: str | None = None


class AdoptionOutcome(StrEnum):
    adopt = "adopt"  # 採用
    adjust = "adjust"  # 調整
    defer = "defer"  # 暫緩（「不採用」一律記為暫緩）
    end = "end"  # 結束


class AdoptionInput(BaseModel):
    """PM 記錄採用決策。`comparison_ref` 是 PM 看到的版本，不是最新版會被擋（stale_version）。"""

    model_config = ConfigDict(extra="forbid")

    outcome: AdoptionOutcome
    reason: str
    comparison_ref: Ref | None = None


class DecisionInfo(BaseModel):
    """該版本最新一筆採用決策：決策人、時間、對象版本、結果、理由。"""

    decision_ref: Ref
    outcome: str
    decided_by: str
    decided_at: datetime
    target_ref: Ref
    reason: str | None = None


class ComparisonOut(Comparison):
    """對照本體加讀取時推算的欄位（決策不儲存在對照上）。"""

    decision: DecisionInfo | None = None
    decision_status: DecisionStatus


class ComparisonList(BaseModel):
    items: list[ComparisonOut]


def _out(view: ComparisonView) -> ComparisonOut:
    d = view.decision
    info = (
        DecisionInfo(
            decision_ref=d.ref, outcome=d.outcome, decided_by=d.decided_by,
            decided_at=d.decided_at, target_ref=d.target_ref, reason=d.reason,
        )
        if d is not None
        else None
    )
    return ComparisonOut.model_validate({
        **view.comparison.model_dump(),
        "decision": info,
        "decision_status": view.decision_status,
    })


_REUSED: dict[int | str, dict[str, Any]] = {
    200: {
        "model": ComparisonOut,
        "description": "同一個 Idempotency-Key 與內容重複送出：回傳既有對照",
    },
}


def build_router(service: ComparisonService) -> APIRouter:
    router = APIRouter(prefix="/api/v1/projects/{project_id}/comparisons", tags=["cmpr"])

    @router.post("", response_model=ComparisonOut, status_code=201, responses=_REUSED)
    def compare(
        project_id: str,
        body: ComparisonInput,
        response: Response,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> ComparisonOut:
        draft = ComparisonDraft(
            baseline_round_ref=body.baseline_round_ref,
            retest_round_ref=body.retest_round_ref,
            rounds=[RoundResult(**r.model_dump()) for r in body.rounds],
            observation=body.observation,
        )
        view, reused = service.compare(user, project_id, draft, idempotency_key)
        if reused:
            response.status_code = 200
        return _out(view)

    @router.get("", response_model=ComparisonList)
    def list_comparisons(project_id: str, user: str = Depends(current_user)) -> ComparisonList:
        return ComparisonList(items=[_out(v) for v in service.list_comparisons(user, project_id)])

    @router.get("/{comparison_id}", response_model=ComparisonOut)
    def get_comparison(
        project_id: str,
        comparison_id: str,
        version: int | None = None,
        user: str = Depends(current_user),
    ) -> ComparisonOut:
        return _out(service.get_comparison(user, project_id, comparison_id, version))

    @router.post("/{comparison_id}/decision", response_model=ComparisonOut, status_code=201)
    def decide(
        project_id: str,
        comparison_id: str,
        body: AdoptionInput,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> ComparisonOut:
        view = service.decide(
            user, project_id, comparison_id, body.outcome.value, body.reason,
            comparison_ref=body.comparison_ref, idempotency_key=idempotency_key,
        )
        return _out(view)

    return router
