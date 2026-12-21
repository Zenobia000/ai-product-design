"""PREC 用例：啟動預檢、查進度與結果（PREC-1）。

- 啟動前檢查前置條件：測試計畫已完整、原型版本已授權範圍（`allowed_domains` 非空）；不齊就不建立 run（FR-PREC-01）。
- 受理走 CORE 的 run（任務層冪等：相同條件重複送出只有一份，FR-PREC-07）；執行在 Worker（jobs.py）。
- 失敗後重試、改走人工走 CORE 的 `POST /runs/{id}/fallback`，PREC 不另做。
- 結果＝預檢報告＋候選問題；沒通過檢查的候選降級顯示、預設不勾選，不刪除（FR-PREC-14）。
- 研究員之後在 TRIA 判定，AI 觀察不會自動變成證據（`evidence_ids` 在預檢階段一律為空）。
"""

from __future__ import annotations

from dataclasses import dataclass

from insightdock.core.access import AccessService
from insightdock.core.contracts import (
    Issue,
    PrecheckReport,
    PrototypeVersion,
    Ref,
    Run,
    TaskType,
    TestPlan,
)
from insightdock.core.contracts.plan import Completeness
from insightdock.core.errors import NotFound, PermissionDenied, ValidationFailed
from insightdock.core.runs import RunService
from insightdock.core.versioning import ObjectService

from . import checks


@dataclass(frozen=True)
class Candidate:
    """一筆候選問題與它的檢查結果。畫面標示由 `label`、`degraded` 決定，不看模型給的任何欄位。"""

    issue: Issue
    failures: list[str]

    @property
    def degraded(self) -> bool:
        return bool(self.failures)

    @property
    def label(self) -> str:
        return checks.label_for(self.failures)

    @property
    def default_selected(self) -> bool:
        return checks.default_selected(self.failures)


@dataclass(frozen=True)
class PrecheckView:
    run: Run
    report: PrecheckReport | None  # 還沒完成、或失敗時沒有
    candidates: list[Candidate]


class PrecheckService:
    def __init__(self, objects: ObjectService, access: AccessService, runs: RunService) -> None:
        self._objects = objects
        self._access = access
        self._runs = runs

    def start(
        self, user_id: str, project_id: str, prototype_ref: Ref, test_plan_ref: Ref
    ) -> tuple[PrecheckView, bool]:
        """啟動預檢。回傳 (預檢, reused)；相同條件重複送出回傳既有的那一份。"""
        self._access.require_member(user_id, project_id)
        if user_id.startswith("module:"):
            raise PermissionDenied("預檢只接受人為操作者啟動")
        prototype = self._objects.resolve_as(user_id, project_id, prototype_ref, PrototypeVersion)
        plan = self._objects.resolve_as(user_id, project_id, test_plan_ref, TestPlan)
        if plan.completeness != Completeness.complete:
            raise ValidationFailed(
                "測試計畫還不完整，不能啟動預檢（請先補齊七欄）", param=["test_plan_ref"]
            )
        if not [d for d in prototype.allowed_domains if d.strip()]:
            raise ValidationFailed(
                "這個原型版本尚未授權預檢範圍（allowed_domains 是空的）",
                param=["prototype_version_ref"],
            )
        run, reused = self._runs.create_run(
            user_id, project_id, TaskType.precheck, [prototype.ref, plan.ref],
            sensitivity=prototype.sensitivity,
        )
        return self._view(user_id, project_id, run), reused

    def get(self, user_id: str, project_id: str, run_id: str) -> PrecheckView:
        return self._view(user_id, project_id, self._precheck_run(user_id, project_id, run_id))

    def list_runs(self, user_id: str, project_id: str) -> list[PrecheckView]:
        runs = self._runs.list_runs(user_id, project_id, TaskType.precheck)
        return [self._view(user_id, project_id, r) for r in sorted(runs, key=lambda r: r.created_at)]

    # ---- 內部 ----
    def _precheck_run(self, user_id: str, project_id: str, run_id: str) -> Run:
        run = self._runs.get_run(user_id, run_id)
        if run.project_id != project_id or run.task_type != TaskType.precheck:
            raise NotFound("找不到 run")
        return run

    def _view(self, user_id: str, project_id: str, run: Run) -> PrecheckView:
        report: PrecheckReport | None = None
        for ref in run.result_refs:
            obj = self._objects.get(user_id, project_id, ref.id, ref.version)
            if isinstance(obj, PrecheckReport):
                report = obj
                break
        if report is None:
            return PrecheckView(run=run, report=None, candidates=[])
        failures = {c.issue_ref.key(): list(c.failures) for c in report.checks}
        candidates = [
            Candidate(
                issue=self._objects.resolve_as(user_id, project_id, ref, Issue),
                failures=failures[ref.key()],
            )
            for ref in report.issue_refs
        ]
        return PrecheckView(run=run, report=report, candidates=candidates)
