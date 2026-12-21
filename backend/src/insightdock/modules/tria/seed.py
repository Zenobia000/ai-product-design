"""TRIA-1 的候選問題種子載入（demo：用種子資料，不依賴 PREC 先跑）。

對齊 BDD feature 03 的三個範例（找不到入口、文案誤解、流程過長）與 UIUX 原型。
以 `seed_key` 為建立層冪等鍵，重複載入不會多建。問題 origin 為 ai_observation，
是種子資料而非真的預檢產出，故以 module:seed 寫入（不冒用 module:prec）。
"""

from __future__ import annotations

import json
from pathlib import Path

from insightdock.core.contracts import Issue, IssueOrigin, Ref
from insightdock.core.versioning import ObjectService

DEFAULT_SEED = (
    Path(__file__).resolve().parents[4] / "seed" / "one_to_hundred" / "tria-candidate-issues.json"
)


def seed_candidate_issues(
    objects: ObjectService,
    project_id: str,
    prototype_version_ref: Ref,
    path: Path = DEFAULT_SEED,
) -> list[Issue]:
    data = json.loads(path.read_text(encoding="utf-8"))
    issues: list[Issue] = []
    for item in data["issues"]:
        issue, _ = objects.create_v1_by_module(
            "seed", Issue, project_id, via_run=data["run_id"], node_id=f"seed:{item['seed_key']}",
            title=item["title"], origin=IssueOrigin.ai_observation,
            location=item.get("location"), steps=item.get("steps", []),
            trace_step_ids=item.get("trace_step_ids", []),
            prototype_version_ref=prototype_version_ref, run_id=data["run_id"],
        )
        issues.append(issue)  # type: ignore[arg-type]
    return issues
