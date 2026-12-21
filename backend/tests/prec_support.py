"""PREC 測試的共用場景：1→100 專案、已授權範圍的原型版本、完整測試計畫，以及跑一次 Worker 的小工具。"""

from __future__ import annotations

from dataclasses import dataclass, field

from insightdock.core.contracts import PrototypeVersion, TaskType, TestPlan, TraceStep
from insightdock.core.contracts.project import ProjectPath
from insightdock.core.runs import Handler
from insightdock.modules.prec.jobs import PrecheckJob
from insightdock.modules.prec.service import PrecheckService
from insightdock.modules.prec.trace import SeedTraceProvider

from .conftest import Env
from .support import make_complete_plan


@dataclass
class PrecWorld:
    env: Env
    pid: str
    prototype: PrototypeVersion
    plan: TestPlan
    service: PrecheckService
    job: PrecheckJob
    extra: dict = field(default_factory=dict)

    @property
    def handlers(self) -> dict[TaskType, Handler]:
        return {TaskType.precheck: self.job}

    def run_worker(self):
        """跑一次 Worker（取一個 run 執行）。"""
        return self.env.core.runs.execute_next(self.handlers)

    def start(self, user: str = "alice"):
        return self.service.start(user, self.pid, self.prototype.ref, self.plan.ref)


class FixedTrace:
    """測試用的操作紀錄來源。"""

    def __init__(self, steps: list[TraceStep]) -> None:
        self._steps = steps

    def load(self, prototype: PrototypeVersion) -> list[TraceStep]:
        return list(self._steps)


GOOD_OUTPUT = {
    "issues": [
        {
            "title": "年繳入口在頁面下方，可能不容易找到",
            "location": "/subscribe/plans",
            "steps": ["開啟方案頁", "尋找年繳方案入口"],
            "trace_step_ids": ["step-01"],
        },
        {
            "title": "年繳價格只寫每日金額，未標示一次付清總額",
            "location": "/subscribe/plans",
            "steps": ["點擊「年繳方案」", "閱讀價格說明"],
            "trace_step_ids": ["step-02"],
        },
        {
            "title": "表單有 3 個與訂閱無直接關係的欄位",
            "location": "/subscribe/form",
            "steps": ["填寫姓名與電話"],
            "trace_step_ids": ["step-03", "step-04"],
        },
    ]
}


def make_prec_world(
    env: Env,
    *,
    allowed_domains: list[str] | None = None,
    plan_complete: bool = True,
    provider=None,
) -> PrecWorld:
    """alice 與 bob 在專案內；專案外的 carol 用來驗隔離。"""
    core = env.core
    project, _ = core.projects.create_project(
        "alice", "專案丙", ProjectPath.one_to_hundred, "proj-prec"
    )
    core.projects.add_member("alice", project.id, "bob")
    pid = project.id
    domains = ["demo.example"] if allowed_domains is None else allowed_domains
    prototype, _ = core.objects.create_v1(
        "alice", PrototypeVersion, pid, "pv", label="訂閱流程原型 v3",
        url="https://demo.example/subscribe/v3", allowed_domains=domains,
    )
    if plan_complete:
        plan = make_complete_plan(env, "alice", pid, prototype)
    else:
        plan, _ = core.objects.create_v1("alice", TestPlan, pid, "plan", target_segment="新手")
    from insightdock.modules.prec.service import PrecheckService as Service

    job = PrecheckJob(core.objects, core.gateway, provider or SeedTraceProvider())
    return PrecWorld(
        env=env, pid=pid, prototype=prototype, plan=plan,
        service=Service(core.objects, core.access, core.runs), job=job,
    )
