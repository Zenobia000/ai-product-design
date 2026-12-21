"""輪次（CORE 實體，CORE 草案 §3.13）。開始即固定：記下「第 N 輪使用計畫版本 V」。"""

from __future__ import annotations

from collections.abc import Sequence

from .access import AccessService
from .contracts import Project, ProjectPath, Ref, Round, TestPlan
from .contracts.project import CarriedItem
from .errors import NotFound, ValidationFailed
from .ports import Repository
from .versioning import ObjectService


class RoundService:
    def __init__(self, repo: Repository, access: AccessService, objects: ObjectService) -> None:
        self._repo = repo
        self._access = access
        self._objects = objects

    def create_round(
        self,
        user_id: str,
        project_id: str,
        round_no: int,
        *,
        prototype_version_ref: Ref | None = None,
        test_plan_ref: Ref | None = None,
        carried_items: Sequence[CarriedItem] = (),
        idempotency_key: str | None,
    ) -> tuple[Round, bool]:
        self._access.require_member(user_id, project_id)
        project = self._repo.get(project_id, project_id)
        if not isinstance(project, Project):
            raise NotFound("找不到專案")
        if project.path == ProjectPath.one_to_hundred and test_plan_ref is None:
            raise ValidationFailed("1→100 的輪次必須指定測試計畫版本", param=["test_plan_ref"])
        if test_plan_ref is not None:
            plan = self._repo.get(project_id, test_plan_ref.id, test_plan_ref.version)
            if not isinstance(plan, TestPlan):
                raise ValidationFailed("test_plan_ref 必須指向測試計畫版本", param=["test_plan_ref"])
        # 順序：先查冪等（同鍵重送回傳既有輪次），再查重號（不同鍵撞到既有 round_no 一律拒絕）
        if idempotency_key and self._objects.existing_by_key(
            user_id, Round, project_id, idempotency_key
        ):
            return self._objects.create_v1(
                user_id, Round, project_id, idempotency_key,
                round_no=round_no, prototype_version_ref=prototype_version_ref,
                test_plan_ref=test_plan_ref, carried_items=list(carried_items),
            )
        taken = {
            r.round_no for r in self._repo.list_latest(project_id, Round.object_kind)
            if isinstance(r, Round)
        }
        if round_no in taken:
            raise ValidationFailed(f"第 {round_no} 輪已存在", param=["round_no"])
        return self._objects.create_v1(
            user_id, Round, project_id, idempotency_key,
            round_no=round_no, prototype_version_ref=prototype_version_ref,
            test_plan_ref=test_plan_ref, carried_items=list(carried_items),
        )
