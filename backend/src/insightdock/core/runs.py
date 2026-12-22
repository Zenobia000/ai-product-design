"""Run 狀態機與受理（FR-CORE-08、09；ADR-009 §2.3 應用層狀態機）。

CORE-1 只做 RUNNING → DONE／ERROR／PARTIAL 與把關點狀態；重試與改走人工屬 CORE-3。
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta

from .access import AccessService
from .contracts import Decision, Fallback, Ref, Run, RunStatus, Sensitivity, TaskType
from .errors import (
    BudgetExhausted,
    DomainError,
    InvalidState,
    NotFound,
    ReferenceNotFound,
    ValidationFailed,
)
from .idempotency import task_key
from .ports import JobQueue, Repository

# 允許的轉移
TRANSITIONS: dict[RunStatus, set[RunStatus]] = {
    RunStatus.RUNNING: {
        RunStatus.AWAITING_HUMAN,
        RunStatus.DONE,
        RunStatus.PARTIAL,
        RunStatus.ERROR,
        RunStatus.BLOCKED_BUDGET,
    },
    RunStatus.AWAITING_HUMAN: {RunStatus.RUNNING, RunStatus.ERROR},
    RunStatus.DONE: set(),
    RunStatus.PARTIAL: set(),
    RunStatus.ERROR: {RunStatus.RUNNING},  # 失敗後選「重試」（CORE-3）
    RunStatus.BLOCKED_BUDGET: set(),  # 預算已達：只能改走人工；重試只會再被擋
}


class AwaitHuman(Exception):  # noqa: N818  控制流程用，不是錯誤
    """處理器在人工把關點拋出：run 轉為 AWAITING_HUMAN，等指定對象版本被核可（FR-CORE-14）。"""

    def __init__(self, target_ref: Ref, role: str | None = None) -> None:
        super().__init__(f"等待核可 {target_ref.key()}")
        self.target_ref = target_ref
        self.role = role


@dataclass(frozen=True)
class RunContext:
    """交給任務處理器的上下文。處理器是模組的 jobs.py；CORE-1 以測試替身示範。"""

    run: Run


@dataclass(frozen=True)
class PartialResult:
    """處理器回報「流程跑完但目標未全達」（FR-CORE-16）：run 轉 PARTIAL，逐項列未達原因。"""

    result_refs: Sequence[Ref]
    reasons: Sequence[str]


Handler = Callable[[RunContext], Sequence[Ref] | PartialResult]


def transition(run: Run, to: RunStatus, **changes: object) -> Run:
    """依轉移表改變狀態；重新驗證（ERROR 必須有原因、PARTIAL 必須有未達項）。"""
    if to not in TRANSITIONS[run.status]:
        raise InvalidState(f"run 不可從 {run.status} 轉為 {to}")
    return Run.model_validate({**run.model_dump(), "status": to, **changes})


class RunService:
    def __init__(
        self,
        repo: Repository,
        queue: JobQueue,
        access: AccessService,
        clock: Callable[[], datetime],
        new_id: Callable[[str], str],
    ) -> None:
        self._repo = repo
        self._queue = queue
        self._access = access
        self._clock = clock
        self._new_id = new_id

    def create_run(
        self,
        user_id: str,
        project_id: str,
        task_type: TaskType,
        input_refs: Sequence[Ref],
        sensitivity: Sensitivity = Sensitivity.unknown,
    ) -> tuple[Run, bool]:
        """受理（同步回應）；執行為非同步。回傳 (run, reused)。

        sensitivity 目前由輸入物件決定，此參數保留給 CORE-3；缺省視同 unknown。
        """
        self._access.require_member(user_id, project_id)
        if not input_refs:
            raise ValidationFailed("input_refs 不可為空", param=["input_refs"])
        missing = [
            r.key() for r in input_refs if self._repo.get(project_id, r.id, r.version) is None
        ]
        if missing:
            raise ReferenceNotFound("輸入物件不存在：" + "、".join(missing), param=missing)
        key = task_key(project_id, task_type, input_refs)

        def build() -> Run:
            return Run(
                run_id=self._new_id("run"), project_id=project_id, task_type=task_type,
                input_refs=list(input_refs), idempotency_key=key, status=RunStatus.RUNNING,
                progress="已受理，排隊中", created_at=self._clock(),
                updated_at=self._clock(),
            )

        run, reused = self._repo.create_run_once(project_id, key, build)
        if not reused:
            self._queue.enqueue(run.run_id)
        return run, reused

    def get_run(self, user_id: str, run_id: str) -> Run:
        run = self._repo.get_run(run_id)
        if run is None:
            raise NotFound("找不到 run")
        self._access.require_member(user_id, run.project_id)  # 他案回應同「不存在」
        return run

    def list_runs(
        self, user_id: str, project_id: str, task_type: TaskType | None = None
    ) -> list[Run]:
        self._access.require_member(user_id, project_id)
        return self._repo.list_runs(project_id, task_type)

    def choose_fallback(self, user_id: str, run_id: str, fallback: Fallback) -> Run:
        """失敗後的選擇（FR-CORE-10、12）。

        retry：只有 ERROR 可重試；重新排入佇列、回到 RUNNING 並重新回報進度。
        manual：ERROR 或 BLOCKED_BUDGET 都可改走人工；run 維持原狀態（不假裝成功），
        `fallback=manual` 記下選擇；之後沒有任何流程可以把這個 run 當成完成（require_done）。
        地端不可用時永遠沒有「改走外部」這個選項。
        """
        run = self.get_run(user_id, run_id)
        if run.fallback == Fallback.manual:
            raise InvalidState("已選擇改走人工，不能再重試")  # 改走人工是終局；重試則可重複
        if fallback == Fallback.retry:
            if run.status != RunStatus.ERROR:
                raise InvalidState(f"run 目前是 {run.status}，只有 ERROR 可以重試")
            retried = transition(
                run, RunStatus.RUNNING, error_reason=None, fallback=Fallback.retry,
                progress="重新執行中", updated_at=self._clock(),
            )
            self._repo.save_run(retried)
            self._queue.enqueue(run_id)
            return retried
        if fallback == Fallback.manual:
            if run.status not in (RunStatus.ERROR, RunStatus.BLOCKED_BUDGET):
                raise InvalidState(f"run 目前是 {run.status}，只有失敗或預算已達的 run 可以改走人工")
            manual = Run.model_validate({
                **run.model_dump(), "fallback": Fallback.manual, "progress": "改走人工",
                "updated_at": self._clock(),
            })
            self._repo.save_run(manual)
            return manual
        raise ValidationFailed("fallback 只能是 retry 或 manual", param=["fallback"])

    def require_done(self, user_id: str, run_id: str) -> Run:
        """下游動作的入口檢查：只有 DONE 才放行。PARTIAL、ERROR、BLOCKED_BUDGET 一律擋下
        （FR-CORE-16 (c)；失敗的結果也不能被當成前置條件，FR-CORE-10 (b)）。"""
        run = self.get_run(user_id, run_id)
        if run.status != RunStatus.DONE:
            raise InvalidState(f"run 目前是 {run.status}，不是 DONE，不能作為下游的前置條件")
        return run

    def resume_run(self, user_id: str, run_id: str, decision_ref: Ref) -> Run:
        """人工把關點核可後恢復（FR-CORE-14）。

        核可必須針對「當前等待的版本」，且結果為放行類（approved 等）；
        被駁回或針對舊版的決策不恢復。恢復後重新排入佇列，由處理器從把關點之後繼續。
        """
        run = self.get_run(user_id, run_id)
        if run.status != RunStatus.AWAITING_HUMAN:
            raise InvalidState(f"run 目前是 {run.status}，不在等待人工核可")
        decision = self._repo.get(run.project_id, decision_ref.id, decision_ref.version)
        if not isinstance(decision, Decision):
            raise ReferenceNotFound("找不到核可決策", param=["decision_ref"])
        if decision.target_ref != run.awaiting_target_ref:
            raise ValidationFailed(
                f"此決策針對 {decision.target_ref.key()}，run 等待的是 "
                f"{run.awaiting_target_ref.key() if run.awaiting_target_ref else '?'}",
                param=["decision_ref"],
            )
        if not decision.positive:
            raise InvalidState(f"決策結果為 {decision.outcome}，不恢復 run")
        resumed = transition(
            run, RunStatus.RUNNING, awaiting_target_ref=None, awaiting_role=None,
            resume_decision_ref=decision.ref, progress="已核可，恢復中",
            updated_at=self._clock(),
        )
        self._repo.save_run(resumed)
        self._queue.enqueue(run_id)
        return resumed

    def recover_stalled(self, stale_after: timedelta) -> list[str]:
        """把卡住的 RUNNING run 重新排入佇列，回傳被重排的 run_id（NFR-02：重啟後不留殭屍 run）。

        條件：狀態是 RUNNING、`updated_at` 早於 now - stale_after、而且佇列裡沒有對應的 job。
        兩種成因都涵蓋：Worker 取走 job 後當機；API 寫了 run 卻在排入 job 之前當機。
        重投是安全的：execute_next 只處理 RUNNING 的 run，處理器靠節點層鍵不重複產生結果。
        門檻 5 分鐘是暫定（待確認，ADR-006 demo 註記），由設定提供。
        """
        cutoff = self._clock() - stale_after
        pending = self._queue.pending_run_ids()
        requeued = []
        for run in self._repo.list_running_runs():
            if run.updated_at < cutoff and run.run_id not in pending:
                self._queue.enqueue(run.run_id)
                requeued.append(run.run_id)
        return requeued

    # ---- Worker 端 ----
    def execute_next(self, handlers: dict[TaskType, Handler]) -> Run | None:
        """取一個 run 執行（單一 Worker 輪詢的一步）。無工作回傳 None。"""
        run_id = self._queue.dequeue()
        if run_id is None:
            return None
        run = self._repo.get_run(run_id)
        if run is None or run.status != RunStatus.RUNNING:
            return run  # 重投：已處理過的 run 不重做（節點層冪等）
        run = run.model_copy(update={"progress": "執行中", "updated_at": self._clock()})
        self._repo.save_run(run)
        handler = handlers.get(run.task_type)
        if handler is None:  # 還沒有這種任務的處理器（例如 PREC／ONPR 尚未實作）：明確失敗，不假裝成功
            run = transition(
                run, RunStatus.ERROR, error_reason=f"目前沒有「{run.task_type}」的處理器",
                progress="失敗", updated_at=self._clock(),
            )
            self._repo.save_run(run)
            return run
        try:
            outcome = handler(RunContext(run))
        except AwaitHuman as gate:
            run = transition(
                run, RunStatus.AWAITING_HUMAN, awaiting_target_ref=gate.target_ref,
                awaiting_role=gate.role, progress="等待人工核可", updated_at=self._clock(),
            )
        except BudgetExhausted as exc:  # 預算已達：不是失敗，也不重試；人工流程照常
            run = transition(
                run, RunStatus.BLOCKED_BUDGET, progress=exc.message, updated_at=self._clock()
            )
        except DomainError as exc:
            run = transition(
                run, RunStatus.ERROR, error_reason=exc.message, progress="失敗",
                updated_at=self._clock(),
            )
        except Exception as exc:  # noqa: BLE001  未預期錯誤也必須有原因，不得停在 RUNNING
            run = transition(
                run, RunStatus.ERROR, error_reason=f"未預期錯誤：{type(exc).__name__}",
                progress="失敗", updated_at=self._clock(),
            )
        else:
            if isinstance(outcome, PartialResult) and not outcome.reasons:
                # PARTIAL 必須逐項列出未達原因（FR-CORE-16 (b)）；沒有原因＝處理器有誤，不假裝成功
                run = transition(
                    run, RunStatus.ERROR, error_reason="PARTIAL 必須列出未達原因，處理器沒有給",
                    progress="失敗", updated_at=self._clock(),
                )
                self._repo.save_run(run)
                return run
            if isinstance(outcome, PartialResult):
                run = transition(
                    run, RunStatus.PARTIAL, result_refs=list(outcome.result_refs),
                    partial_reasons=list(outcome.reasons), progress="部分完成",
                    updated_at=self._clock(),
                )
                self._repo.save_run(run)
                return run
            result_refs = list(outcome)
            if result_refs:
                run = transition(
                    run, RunStatus.DONE, result_refs=result_refs, progress="完成",
                    updated_at=self._clock(),
                )
            else:  # DONE 至少要有一筆結果（ADR-004 A.7）；沒有就是失敗，不能停在 RUNNING
                run = transition(
                    run, RunStatus.ERROR, error_reason="任務結束但沒有產出任何結果",
                    progress="失敗", updated_at=self._clock(),
                )
        self._repo.save_run(run)
        return run
