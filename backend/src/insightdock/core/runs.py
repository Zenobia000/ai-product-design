"""Run 狀態機與受理（FR-CORE-08、09；ADR-009 §2.3 應用層狀態機）。

CORE-1 只做 RUNNING → DONE／ERROR／PARTIAL 與把關點狀態；重試與改走人工屬 CORE-3。
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta

from .access import AccessService
from .contracts import Decision, Ref, Run, RunStatus, Sensitivity, TaskType
from .errors import (
    DomainError,
    InvalidState,
    NotFound,
    ReferenceNotFound,
    ValidationFailed,
)
from .idempotency import task_key
from .ports import JobQueue, Repository

# 允許的轉移（CORE-1 範圍；ERROR 的重試屬 CORE-3，現為終態）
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
    RunStatus.ERROR: set(),
    RunStatus.BLOCKED_BUDGET: set(),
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


Handler = Callable[[RunContext], Sequence[Ref]]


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
            result_refs = list(handler(RunContext(run)))
        except AwaitHuman as gate:
            run = transition(
                run, RunStatus.AWAITING_HUMAN, awaiting_target_ref=gate.target_ref,
                awaiting_role=gate.role, progress="等待人工核可", updated_at=self._clock(),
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
