"""demo 種子載入：專案、成員、種子內容。全部經 core 的 service，與記憶體／PostgreSQL 無關。

冪等：每筆都帶固定的建立層鍵（seed:…），重複載入不會多建（api 每次啟動都會呼叫）。
種子物件的建立者：專案與使用者可見的內容由專案建立者（第一位成員）寫入；
AI 產出（候選問題）以 module:seed 寫入，不冒用 module:prec。
資料全是虛構、去識別化；真人證據與判定刻意不預建，留給 TRIA 示範現場登錄。
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from insightdock.core.container import CoreServices
from insightdock.core.contracts import (
    Completeness,
    ProjectPath,
    PrototypeVersion,
    Ref,
    TestPlan,
)
from insightdock.modules.kick.service import KickService, SetupInput
from insightdock.modules.tria.seed import seed_candidate_issues


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def seed_demo(
    core: CoreServices,
    projects: list[dict[str, Any]],
    accounts: list[dict[str, Any]],
    seed_root: Path,
) -> dict[str, str]:
    """回傳 專案名 → project_id。"""
    members: dict[str, list[str]] = {p["name"]: [] for p in projects}
    for acct in accounts:
        for name in acct.get("projects", []):
            members[name].append(acct["user_id"])

    ids: dict[str, str] = {}
    for spec in projects:
        name, users = spec["name"], members[spec["name"]]
        if not users:
            raise ValueError(f"種子專案沒有任何成員：{name}")
        owner = users[0]
        project, _ = core.projects.create_project(
            owner, name, ProjectPath(spec["path"]), f"seed:project:{name}"
        )
        ids[name] = project.id
        for other in users[1:]:
            core.projects.add_member(owner, project.id, other)
        if spec.get("seed"):
            _seed_content(core, owner, project.id, ProjectPath(spec["path"]), seed_root / spec["seed"])
    return ids


def _seed_content(
    core: CoreServices, owner: str, pid: str, path: ProjectPath, seed_path: Path
) -> None:
    data = _load(seed_path / "project.json")
    if path == ProjectPath.zero_to_one:
        core.rounds.create_round(owner, pid, data["round"]["round_no"], idempotency_key="seed:round-1")
        if "kickoff" in data:  # 研究設定走 KICK 的服務：缺口與專案狀態由它算，不在這裡另寫一份
            kick = KickService(core.objects, core.access, core.projects, lambda: datetime.now(UTC))
            kick.register_setup(
                owner, pid, SetupInput(**data["kickoff"]), True, "seed:kickoff"
            )
        return

    # 1→100：原型版本 v1..v4（同一物件的四個版本）→ 測試計畫 → 第 1 輪 → 候選問題
    versions = data["prototype"]["versions"]
    first, _ = core.objects.create_v1(
        owner, PrototypeVersion, pid, "seed:prototype", **versions[0]
    )
    latest = first
    for spec in versions[1:]:
        key_version = latest.version + 1
        existing = core.objects.list_versions(owner, pid, first.id)
        if any(v.version == key_version for v in existing):
            latest = next(v for v in existing if v.version == key_version)
            continue
        latest = core.objects.new_version(owner, pid, first.id, latest.version, **spec)
    proto_v = {v.version: v.ref for v in core.objects.list_versions(owner, pid, first.id)}

    plan_in = dict(data["test_plan"])
    plan_proto: Ref = proto_v[plan_in.pop("prototype_version")]
    plan, _ = core.objects.create_v1(
        owner, TestPlan, pid, "seed:test-plan", prototype_version_ref=plan_proto,
        completeness=Completeness.complete, **plan_in,
    )
    rnd_in = data["round"]
    core.rounds.create_round(
        owner, pid, rnd_in["round_no"], prototype_version_ref=proto_v[rnd_in["prototype_version"]],
        test_plan_ref=plan.ref, idempotency_key="seed:round-1",
    )
    seed_candidate_issues(
        core.objects, pid, proto_v[rnd_in["prototype_version"]],
        path=seed_path / "tria-candidate-issues.json",
    )

