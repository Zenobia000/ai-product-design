"""預檢任務處理器（Worker 端）：讀輸入 → 取操作紀錄 → 範圍守門 → 呼叫模型 → 檢查 → 寫入。

- 模型只經模型閘道（唯一入口）；失敗不改走其他路徑（地端不可用 → run ERROR，可重試或改人工）。
- 完成狀態由程式依操作紀錄判定（有未完成步驟就是 PARTIAL），不採模型自報。
- 每筆結果用節點層鍵（run＋節點）寫入：Worker 重投或重試不會多出第二份結果，也不會重複呼叫模型。
"""

from __future__ import annotations

import json
from collections.abc import Sequence

from insightdock.core.contracts import (
    CandidateCheck,
    Envelope,
    IncompleteStep,
    Issue,
    IssueOrigin,
    PrecheckReport,
    PrecheckStatus,
    PrototypeVersion,
    Ref,
    StepResult,
    TestPlan,
)
from insightdock.core.errors import ReferenceNotFound
from insightdock.core.model_gateway import ModelGateway
from insightdock.core.runs import PartialResult, RunContext
from insightdock.core.versioning import ObjectService

from . import checks, prompt, trace
from .errors import ModelOutputInvalid

_STEP_LABEL = {
    StepResult.blocked_out_of_scope: "被擋（範圍外）",
    StepResult.timeout: "逾時",
    StepResult.error: "錯誤",
}


class PrecheckJob:
    """`TaskType.precheck` 的處理器；實例本身可當 `Handler` 呼叫。"""

    def __init__(
        self, objects: ObjectService, gateway: ModelGateway, provider: trace.TraceProvider
    ) -> None:
        self._objects = objects
        self._gateway = gateway
        self._provider = provider

    def __call__(self, ctx: RunContext) -> Sequence[Ref] | PartialResult:
        run = ctx.run
        pid = run.project_id
        prototype, plan_ref = self._inputs(ctx)
        existing = self._objects.node_result(
            "prec", PrecheckReport, pid, via_run=run.run_id, node_id="report"
        )
        if existing is not None:  # 重投：已有結果就不再呼叫模型
            return self._outcome(existing)

        steps = trace.guard(self._provider.load(prototype), prototype.url, prototype.allowed_domains)
        parts = prompt.build(prototype.label, prototype.allowed_domains, steps)
        result = self._gateway.complete(
            project_id=pid, run_id=run.run_id, sensitivity=prototype.sensitivity,
            prompt=parts.user, system=parts.system, schema=parts.schema,
        )
        raw = self._parse(result.text, parts.schema)

        issues: list[Issue] = []
        failures: list[list[str]] = []
        run_input_trace = [s.model_dump(mode="json") for s in steps]
        for n, item in enumerate(raw["issues"], 1):
            candidate = self._candidate(item, prototype, run.run_id, pid, n)
            failures.append(
                checks.check_issue(candidate, run_input_trace, prototype.ref.model_dump(), run.run_id)
            )
            issue, _ = self._objects.create_v1_by_module(
                "prec", Issue, pid, via_run=run.run_id, node_id=f"issue-{n:03d}",
                title=item["title"], origin=IssueOrigin.ai_observation, location=item["location"],
                steps=item["steps"], trace_step_ids=item["trace_step_ids"],
                prototype_version_ref=prototype.ref, run_id=run.run_id, evidence_ids=[],
                sensitivity=prototype.sensitivity,
            )
            issues.append(issue)
        incomplete = [
            IncompleteStep(step_id=s.step_id, reason=s.result)
            for s in steps if s.result != StepResult.ok
        ]
        report, _ = self._objects.create_v1_by_module(
            "prec", PrecheckReport, pid, via_run=run.run_id, node_id="report",
            run_id=run.run_id, prototype_version_ref=prototype.ref, test_plan_ref=plan_ref,
            authorized_scope=list(prototype.allowed_domains), trace=steps,
            issue_refs=[i.ref for i in issues], sensitivity=prototype.sensitivity,
            computed={
                "status": PrecheckStatus.PARTIAL if incomplete else PrecheckStatus.DONE,
                "incomplete_steps": incomplete,
                "checks": [
                    CandidateCheck(issue_ref=i.ref, failures=f) for i, f in zip(issues, failures, strict=True)
                ],
            },
        )
        return self._outcome(report)

    # ---- 內部 ----
    def _inputs(self, ctx: RunContext) -> tuple[PrototypeVersion, Ref]:
        """run 的輸入是 [原型版本, 測試計畫]（順序不拘）；只能讀這兩個。"""
        prototype: PrototypeVersion | None = None
        plan_ref: Ref | None = None
        for ref in ctx.run.input_refs:
            obj = self._objects.read_run_input(ctx.run, ref, Envelope)
            if isinstance(obj, PrototypeVersion):
                prototype = obj
            elif isinstance(obj, TestPlan):
                plan_ref = obj.ref
        if prototype is None or plan_ref is None:
            raise ReferenceNotFound("預檢的輸入必須是一個原型版本與一份測試計畫")
        return prototype, plan_ref

    @staticmethod
    def _parse(text: str, schema: dict) -> dict:
        try:
            raw = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ModelOutputInvalid("模型輸出不是合法 JSON") from exc
        errors = prompt.validate(raw, schema)
        if errors:
            raise ModelOutputInvalid("模型輸出不符 schema：" + "；".join(errors[:3]))
        return raw

    @staticmethod
    def _candidate(item: dict, prototype: PrototypeVersion, run_id: str, pid: str, n: int) -> dict:
        """組出完整的候選問題（模型只給四欄，其餘由程式補），供斷言檢查。"""
        return {
            "id": f"candidate-{n}", "version": 1, "project_id": pid,
            "origin": IssueOrigin.ai_observation.value, "title": item["title"],
            "location": item["location"], "steps": item["steps"],
            "trace_step_ids": item["trace_step_ids"],
            "prototype_version_ref": prototype.ref.model_dump(), "run_id": run_id,
            "evidence_ids": [],
        }

    @staticmethod
    def _outcome(report: PrecheckReport) -> Sequence[Ref] | PartialResult:
        refs = [report.ref, *report.issue_refs]
        if report.status == PrecheckStatus.DONE:
            return refs
        reasons = [
            f"{s.step_id}：{_STEP_LABEL.get(s.reason, s.reason.value)}"
            for s in report.incomplete_steps
        ]
        return PartialResult(result_refs=refs, reasons=reasons)

