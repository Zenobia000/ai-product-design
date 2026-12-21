"""PLAN 用例：登錄測試計畫、查閱（FR-PLAN-01~03，PLAN-1）。

只透過 core 的 service 讀寫，不碰 Repository 與 platform。
完整性（completeness）由 rules.evaluate 推得，不接受輸入。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pydantic import ValidationError

from insightdock.core.access import AccessService
from insightdock.core.contracts import PrototypeVersion, Ref, TestPlan
from insightdock.core.errors import NotFound, ReferenceNotFound, ValidationFailed
from insightdock.core.versioning import ObjectService

from . import rules


@dataclass(frozen=True)
class PlanView:
    """計畫物件加上回應用的缺漏欄位清單（`missing_fields` 是衍生資料，不持久化）。"""

    plan: TestPlan
    missing_fields: list[str]


class PlanService:
    def __init__(self, objects: ObjectService, access: AccessService) -> None:
        self._objects = objects
        self._access = access

    def create_plan(
        self,
        user_id: str,
        project_id: str,
        fields: dict[str, Any],
        idempotency_key: str | None = None,
    ) -> tuple[PlanView, bool]:
        """建立測試計畫 v1。回傳 (計畫, reused)。

        先驗成員身分（非成員不得探測欄位驗證結果），再驗輸入，最後寫入。
        """
        self._access.require_member(user_id, project_id)
        values = self._normalize(user_id, project_id, fields)
        status, missing = rules.evaluate(values)
        plan, reused = self._objects.create_v1(
            user_id, TestPlan, project_id, idempotency_key, completeness=status, **values
        )
        return PlanView(plan=plan, missing_fields=missing), reused  # type: ignore[arg-type]

    def get_plan(
        self, user_id: str, project_id: str, plan_id: str, version: int | None = None
    ) -> PlanView:
        obj = self._objects.get(user_id, project_id, plan_id, version)
        if not isinstance(obj, TestPlan):
            raise NotFound("找不到物件")  # 其他種類的物件 ID 與不存在回應相同
        return self._view(obj)

    def list_plans(self, user_id: str, project_id: str) -> list[PlanView]:
        """各計畫的最新版（歷史版本屬 PLAN-4）。"""
        items = self._objects.list_latest(user_id, project_id, TestPlan.object_kind)
        return [self._view(p) for p in items if isinstance(p, TestPlan)]

    # ---- 內部 ----
    @staticmethod
    def _view(plan: TestPlan) -> PlanView:
        _, missing = rules.evaluate(plan.model_dump())
        return PlanView(plan=plan, missing_fields=missing)

    def _normalize(
        self, user_id: str, project_id: str, fields: dict[str, Any]
    ) -> dict[str, Any]:
        """只收七個內容欄位；缺省或 null 視為空。其餘鍵一律拒絕（含 completeness、id）。"""
        unknown = sorted(set(fields) - set(rules.CONTENT_FIELDS))
        if unknown:
            raise ValidationFailed("不接受的欄位：" + "、".join(unknown), param=unknown)
        values: dict[str, Any] = {}
        for name in rules.CONTENT_FIELDS:
            raw = fields.get(name)
            if raw is None:
                continue  # 用契約預設值（空字串、空清單、無引用）
            values[name] = raw
        ref = values.get("prototype_version_ref")
        if ref is not None:
            values["prototype_version_ref"] = self._resolve_prototype(user_id, project_id, ref)
        return values

    def _resolve_prototype(self, user_id: str, project_id: str, raw: Any) -> Ref:
        """原型版本以引用參照；必須存在於同專案且確實是原型版本。"""
        try:
            ref = Ref.model_validate(raw)
        except ValidationError as exc:
            raise ValidationFailed(
                "prototype_version_ref 格式須為 {id, version}", param=["prototype_version_ref"]
            ) from exc
        try:
            target = self._objects.get(user_id, project_id, ref.id, ref.version)
        except NotFound as exc:
            raise ReferenceNotFound(
                f"引用的物件不存在：{ref.key()}", param=["prototype_version_ref"]
            ) from exc
        if not isinstance(target, PrototypeVersion):
            raise ReferenceNotFound(
                f"{ref.key()} 不是原型版本", param=["prototype_version_ref"]
            )
        return ref
