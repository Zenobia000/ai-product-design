"""交付草稿任務處理器（Worker 端）：讀輸入 → 組提示詞 → 呼叫模型（經閘道）→ 驗 schema → 寫三份草稿。

- 模型只經模型閘道；失敗不改走其他路徑（地端不可用 → run ERROR，可重試或改人工撰寫）。
- 草稿的 `origin`、`review_status`、`is_formal`、決策引用、版本號都由程式補；模型自標的一律不採用。
- 每份草稿用節點層鍵（run＋節點）寫入：Worker 重投或重試不會多出第二份，也不會重複呼叫模型。
- 斷言 L1～L10 不在這裡跑：它們在每次查詢時依目前的證據狀態重算（checks.py）。
"""

from __future__ import annotations

import json
from collections.abc import Sequence

from insightdock.core.contracts import (
    Deliverable,
    DocType,
    Envelope,
    Origin,
    Ref,
    RequirementItem,
    ReviewStatus,
)
from insightdock.core.model_gateway import ModelGateway
from insightdock.core.runs import RunContext
from insightdock.core.versioning import ObjectService

from . import prompt
from .context import DraftInputs, load
from .errors import ModelOutputInvalid

NODES = (DocType.exec_summary, DocType.decision_report, DocType.requirements)


class DeliverablesJob:
    """`TaskType.generate_deliverables` 的處理器；實例本身可當 `Handler` 呼叫。"""

    def __init__(self, objects: ObjectService, gateway: ModelGateway) -> None:
        self._objects = objects
        self._gateway = gateway

    def __call__(self, ctx: RunContext) -> Sequence[Ref]:
        run = ctx.run
        pid = run.project_id
        inputs = load(lambda ref: self._objects.read_run_input(run, ref, Envelope), run.input_refs)

        existing = [
            self._objects.node_result(
                "dlvr", Deliverable, pid, via_run=run.run_id, node_id=t.value
            )
            for t in NODES
        ]
        if all(existing):  # 重投：已有結果就不再呼叫模型
            return [d.ref for d in existing if d is not None]

        parts = prompt.build(
            decision_outcome=inputs.adoption.outcome,
            decision_reason=inputs.adoption.reason or "",
            issues=[{
                "id": inputs.issue.id, "title": inputs.issue.title,
                "evidence_ids": [r.id for r in inputs.issue.evidence_ids],
            }],
            evidence=[{"id": e.id, "content": e.content} for e in inputs.live_evidence],
        )
        result = self._gateway.complete(
            project_id=pid, run_id=run.run_id, sensitivity=inputs.adoption.sensitivity,
            prompt=parts.user, system=parts.system, schema=parts.schema,
        )
        raw = self._parse(result.text, parts.schema)
        return self._write(run.run_id, pid, inputs, raw)

    # ---- 內部 ----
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

    def _write(self, run_id: str, pid: str, inputs: DraftInputs, raw: dict) -> list[Ref]:
        versions = {e.id: e.version for e in inputs.evidence}
        common = {
            "source_decision_ref": inputs.adoption.ref, "origin": Origin.ai_draft,
            "review_status": ReviewStatus.unreviewed, "sensitivity": inputs.adoption.sensitivity,
        }
        items = [
            RequirementItem(
                item_id=f"req-{n:02d}", issue_ref=inputs.issue.ref,
                evidence_ids=[Ref(id=e, version=versions[e]) for e in item["evidence_ids"]],
                decision_ref=inputs.approval.ref, is_formal=False,
            )
            for n, item in enumerate(raw["requirements"], 1)
        ]
        bodies = {
            DocType.exec_summary: raw["exec_summary"],
            DocType.decision_report: raw["decision_report"],
            DocType.requirements: raw["requirements_body"],
        }
        refs: list[Ref] = []
        for doc_type in NODES:
            extra = {"requirements": items} if doc_type == DocType.requirements else {}
            doc, _ = self._objects.create_v1_by_module(
                "dlvr", Deliverable, pid, via_run=run_id, node_id=doc_type.value,
                doc_type=doc_type, body=prompt.add_versions(bodies[doc_type], versions),
                **common, **extra,
            )
            refs.append(doc.ref)
        return refs
