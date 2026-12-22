"""CORE 的 router：專案、物件、run、匯出檢查（docs/06_api/CORE-interface-draft.md）。

身分：demo 不做登入畫面，以 X-Demo-User 標頭切換帳號（ADR-009、使用者 2026-12-21 決定）。
URL 與 HTTP 動詞是提議（CORE 草案本身不綁 URL）。
"""

from __future__ import annotations

import functools
import operator
import uuid
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from .audit import AuditService
from .container import CoreServices
from .contracts import (
    OBJECT_KINDS,
    ApprovalStatus,
    AuditEntry,
    AuditKind,
    DecisionType,
    ExportFormat,
    Fallback,
    Project,
    ProjectPath,
    PrototypeVersion,
    Ref,
    RetractionRecord,
    Round,
    RunStatus,
    Sensitivity,
    TaskType,
)
from .errors import AuthenticationFailed, DomainError, NotFound, ValidationFailed


class CreateProjectBody(BaseModel):
    name: str
    path: ProjectPath


class PrototypeFields(BaseModel):
    """原型版本可由使用者填的欄位（白名單）。信封欄位與其他一律拒絕（extra=forbid）。

    不用 **fields 直接展開：欄位名若和函式參數同名（project_id、idempotency_key、user_id…）
    會在呼叫時炸成 500。先驗成白名單，再用明確的鍵值傳進去。
    """

    model_config = ConfigDict(extra="forbid")

    label: str
    url: str
    allowed_domains: list[str] = Field(default_factory=list)
    sensitivity: Sensitivity = Sensitivity.unknown


class CreateObjectBody(BaseModel):
    kind: str
    fields: dict[str, Any] = Field(default_factory=dict)  # 依 kind 驗；目前只有 prototype_version


class CreateRunBody(BaseModel):
    task_type: TaskType
    input_refs: list[Ref]
    sensitivity: Sensitivity = Sensitivity.unknown


class RecordDecisionBody(BaseModel):
    decision_type: DecisionType
    target_ref: Ref
    outcome: str
    reason: str | None = None
    evidence_ids: list[Ref] = Field(default_factory=list)


class FallbackBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    fallback: Fallback


# ---- 回應模型（OpenAPI 帶出型別，前端可由此產生，不必手寫）----
class PrototypeVersionOut(PrototypeVersion):
    """原型版本＋推算的核可狀態（不存進物件，ADR-004 T38）。"""

    approval_status: ApprovalStatus


class ProjectCreated(BaseModel):
    project: Project
    reused: bool  # true＝同一把 Idempotency-Key 與內容的重送，回傳的是既有專案


class ObjectCreated(BaseModel):
    object: PrototypeVersion
    reused: bool


class ProjectList(BaseModel):
    items: list[Project]


class PrototypeVersionList(BaseModel):
    items: list[PrototypeVersionOut]


class RoundList(BaseModel):
    items: list[Round]


_ObjectKinds = tuple(
    PrototypeVersionOut if cls is PrototypeVersion else cls for cls in OBJECT_KINDS.values()
)
# GET /objects/{id} 可能回任何種類；各契約都 extra=forbid 且必填欄位不同，所以只會對上一種。
ObjectOut = Annotated[functools.reduce(operator.or_, _ObjectKinds), Field(union_mode="smart")]

_REUSED = {200: {"description": "同一把 Idempotency-Key 與內容的重送：回傳既有的，不新建"}}


def available_actions(run) -> list[str]:
    """推算值（不存進物件）：這個 run 現在還能選什麼。地端不可用時也沒有外部選項。"""
    if run.fallback == Fallback.manual:
        return []  # 改走人工是終局
    if run.status == RunStatus.ERROR:
        return ["retry", "manual"]
    if run.status == RunStatus.BLOCKED_BUDGET:
        return ["manual"]  # 預算已達：重試只會再被擋，人工流程照常
    return []


def run_out(run) -> dict:
    out = run.model_dump(mode="json")
    out["available_actions"] = available_actions(run)
    return out


class ResumeBody(BaseModel):
    decision_ref: Ref


class ExportBody(BaseModel):
    target_ref: Ref
    format: ExportFormat


class RetractionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    evidence_ref: Ref  # 使用者看到的那一版
    reason: str | None = None


class RetractionOut(BaseModel):
    retraction: RetractionRecord
    reused: bool  # true＝這個證據早就撤回過，回傳的是既有紀錄


class RetractionList(BaseModel):
    items: list[RetractionRecord]


class AuditList(BaseModel):
    items: list[AuditEntry]


class CreateRoundBody(BaseModel):
    round_no: int
    prototype_version_ref: Ref | None = None
    test_plan_ref: Ref | None = None


class MarkOfficialBody(BaseModel):
    expected_prev_version: int
    evidence_ids: list[Ref] = Field(default_factory=list)
    decision_ref: Ref | None = None


def current_user(x_demo_user: str | None = Header(default=None)) -> str:
    if not x_demo_user:
        raise AuthenticationFailed("缺少 X-Demo-User 標頭（demo 帳號切換）")
    return x_demo_user


def error_response(exc: DomainError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.http_status,
        content={
            "error": {
                "type": exc.error_type,
                "code": exc.code,
                "message": exc.message,
                "param": exc.param,
                "request_id": f"req_{uuid.uuid4().hex[:12]}",
            }
        },
    )


def build_router(core: CoreServices) -> APIRouter:
    router = APIRouter(prefix="/api/v1")

    @router.post("/projects", response_model=ProjectCreated, status_code=201, responses=_REUSED)
    def create_project(
        body: CreateProjectBody,
        response: Response,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> ProjectCreated:
        project, reused = core.projects.create_project(
            user, body.name, body.path, idempotency_key
        )
        if reused:
            response.status_code = 200
        return ProjectCreated(project=project, reused=reused)

    @router.get("/projects", response_model=ProjectList)
    def list_projects(
        path: ProjectPath | None = None, user: str = Depends(current_user)
    ) -> ProjectList:
        return ProjectList(items=core.projects.list_projects(user, path))

    @router.post(
        "/projects/{project_id}/objects", response_model=ObjectCreated, status_code=201,
        responses=_REUSED,
    )
    def create_object(
        project_id: str,
        body: CreateObjectBody,
        response: Response,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> ObjectCreated:
        # 通用端點只收 CORE 自己擁有的種類。其他種類（test_plan、evidence、decision、round…）
        # 各有模組規則（完整性、血緣、核可），不得從這裡繞過，一律走各自的專屬路由。
        if body.kind != PrototypeVersion.object_kind:
            raise ValidationFailed(f"通用端點不收這個種類：{body.kind}", param=["kind"])
        try:
            fields = PrototypeFields.model_validate(body.fields)
        except ValidationError as exc:
            params = sorted({".".join(str(p) for p in e["loc"]) or "fields" for e in exc.errors()})
            raise ValidationFailed("欄位驗證失敗：" + "、".join(params), param=params) from exc
        obj, reused = core.objects.create_v1(
            user, PrototypeVersion, project_id, idempotency_key,
            label=fields.label, url=fields.url, allowed_domains=fields.allowed_domains,
            sensitivity=fields.sensitivity,
        )
        if reused:
            response.status_code = 200
        return ObjectCreated(object=obj, reused=reused)

    @router.get("/projects/{project_id}/objects/{obj_id}", response_model=ObjectOut)
    def get_object(
        project_id: str, obj_id: str, version: int | None = None,
        user: str = Depends(current_user),
    ) -> Any:
        obj = core.objects.get(user, project_id, obj_id, version)
        if isinstance(obj, PrototypeVersion):  # 核可狀態是推算值，不存進物件（ADR-004 T38）
            state = core.decisions.approval_state(user, project_id, obj.ref)
            return PrototypeVersionOut(**obj.model_dump(), approval_status=state.status)
        return obj

    @router.get("/projects/{project_id}/prototype-versions", response_model=PrototypeVersionList)
    def list_prototype_versions(
        project_id: str, user: str = Depends(current_user)
    ) -> PrototypeVersionList:
        """各原型物件的最新版內容，附推算出來的核可狀態（給 PLAN 表單的下拉選單用）。

        非本專案成員一律 not_found（同「不存在」）。核可狀態是推算值，不存進物件（ADR-004 T38）。
        """
        items = []
        for obj in core.objects.list_latest(user, project_id, PrototypeVersion.object_kind):
            state = core.decisions.approval_state(user, project_id, obj.ref)
            items.append(PrototypeVersionOut(**obj.model_dump(), approval_status=state.status))
        items.sort(key=lambda o: (o.created_at, o.id))
        return PrototypeVersionList(items=items)

    @router.get(
        "/projects/{project_id}/prototype-versions/{obj_id}/versions",
        response_model=PrototypeVersionList,
    )
    def list_prototype_object_versions(
        project_id: str, obj_id: str, user: str = Depends(current_user)
    ) -> PrototypeVersionList:
        """單一原型物件的**所有版本**（新到舊），每版附推算核可狀態（PLAN 表單要選 v3 時用）。

        obj_id 不是原型物件、不存在、或他案，一律 not_found。
        """
        items = []
        for obj in core.objects.list_versions(user, project_id, obj_id):
            if not isinstance(obj, PrototypeVersion):
                break
            state = core.decisions.approval_state(user, project_id, obj.ref)
            items.append(PrototypeVersionOut(**obj.model_dump(), approval_status=state.status))
        if not items:
            raise NotFound("找不到原型版本")
        return PrototypeVersionList(items=items)

    @router.post("/projects/{project_id}/runs")
    def create_run(
        project_id: str, body: CreateRunBody, user: str = Depends(current_user)
    ) -> JSONResponse:
        run, reused = core.runs.create_run(
            user, project_id, body.task_type, body.input_refs, body.sensitivity
        )
        return JSONResponse(
            status_code=200 if reused else 202,
            content={"run": run_out(run), "reused": reused},
        )

    @router.post("/projects/{project_id}/decisions")
    def record_decision(
        project_id: str,
        body: RecordDecisionBody,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> JSONResponse:
        decision, reused = core.decisions.record_decision(
            user, project_id, body.decision_type, body.target_ref, body.outcome,
            reason=body.reason, evidence_ids=body.evidence_ids, idempotency_key=idempotency_key,
        )
        return JSONResponse(
            status_code=200 if reused else 201,
            content={"decision": decision.model_dump(mode="json"), "reused": reused},
        )

    @router.get("/projects/{project_id}/decisions")
    def list_decisions(
        project_id: str, target_id: str | None = None, user: str = Depends(current_user)
    ) -> dict:
        items = core.decisions.list_decisions(user, project_id, target_id)
        return {"items": [d.model_dump(mode="json") for d in items]}

    @router.post("/projects/{project_id}/rounds")
    def create_round(
        project_id: str,
        body: CreateRoundBody,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> JSONResponse:
        rnd, reused = core.rounds.create_round(
            user, project_id, body.round_no, prototype_version_ref=body.prototype_version_ref,
            test_plan_ref=body.test_plan_ref, idempotency_key=idempotency_key,
        )
        return JSONResponse(
            status_code=200 if reused else 201,
            content={"round": rnd.model_dump(mode="json"), "reused": reused},
        )

    @router.get("/projects/{project_id}/rounds", response_model=RoundList)
    def list_rounds(project_id: str, user: str = Depends(current_user)) -> RoundList:
        """專案內各輪次（輪次寫入後固定，所以就是各自的最新版），依 round_no 排序。

        TRIA 登錄證據時 round_ref 必填，畫面靠這支取輪次 id。非成員 404。
        """
        rounds = [
            r for r in core.objects.list_latest(user, project_id, Round.object_kind)
            if isinstance(r, Round)
        ]
        rounds.sort(key=lambda r: r.round_no)
        return RoundList(items=rounds)

    @router.get("/projects/{project_id}/audit-records", response_model=AuditList)
    def list_audit_records(
        project_id: str,
        actor: str | None = None,
        kind: AuditKind | None = None,
        limit: int = 200,
        user: str = Depends(current_user),
    ) -> AuditList:
        """專案操作紀錄（新到舊）：被拒絕的請求、決策、匯出（含被拒）、撤回，合成一份。非成員 404。"""
        return AuditList(items=core.audit.list_audit_records(
            user, project_id, actor_id=actor, kind=kind, limit=max(1, min(limit, 1000))
        ))

    @router.post(
        "/projects/{project_id}/retractions", response_model=RetractionOut, status_code=201,
        responses=_REUSED,
    )
    def withdraw_evidence(
        project_id: str, body: RetractionBody, response: Response,
        user: str = Depends(current_user),
    ) -> RetractionOut:
        """撤回證據（FR-CORE-15）：證據標已撤回、引用它的結論標待複核、受影響的匯出被擋、留紀錄。

        對已撤回的證據再撤回回 200（回傳既有紀錄）。撤回政策（誰可撤回、保存期限）demo 不做。
        """
        record, reused = core.retractions.withdraw(
            user, project_id, body.evidence_ref, body.reason
        )
        if reused:
            response.status_code = 200
        return RetractionOut(retraction=record, reused=reused)

    @router.get("/projects/{project_id}/retractions", response_model=RetractionList)
    def list_retractions(project_id: str, user: str = Depends(current_user)) -> RetractionList:
        return RetractionList(items=core.retractions.list_retractions(user, project_id))

    @router.post("/projects/{project_id}/deliverables/{deliverable_id}/requirements/{item_id}/mark-official")
    def mark_official(
        project_id: str, deliverable_id: str, item_id: str, body: MarkOfficialBody,
        user: str = Depends(current_user),
    ) -> dict:
        new = core.requirements.mark_official(
            user, project_id, deliverable_id, body.expected_prev_version, item_id,
            body.evidence_ids, body.decision_ref,
        )
        return new.model_dump(mode="json")

    @router.post("/runs/{run_id}/resume")
    def resume_run(run_id: str, body: ResumeBody, user: str = Depends(current_user)) -> dict:
        return core.runs.resume_run(user, run_id, body.decision_ref).model_dump(mode="json")

    @router.get("/runs/{run_id}")
    def get_run(run_id: str, user: str = Depends(current_user)) -> dict:
        return run_out(core.runs.get_run(user, run_id))

    @router.post("/runs/{run_id}/fallback")
    def choose_fallback(
        run_id: str, body: FallbackBody, user: str = Depends(current_user)
    ) -> dict:
        """失敗或預算已達後的選擇：retry（重試）或 manual（改走人工）。沒有「改走外部」。"""
        return run_out(core.runs.choose_fallback(user, run_id, body.fallback))

    @router.post("/projects/{project_id}/exports")
    def request_export(
        project_id: str,
        body: ExportBody,
        user: str = Depends(current_user),
        idempotency_key: str | None = Header(default=None),
    ) -> JSONResponse:
        """匯出前檢查（CORE 只判斷並留紀錄，不產生檔案；檔案屬 DLVR）。非成員的嘗試也會留紀錄。"""
        record, reused = core.exports.request_export(
            user, project_id, body.target_ref, body.format, idempotency_key
        )
        return JSONResponse(
            status_code=200 if reused else 201,
            content={"export": record.model_dump(mode="json"), "reused": reused},
        )

    return router


def _audit_rejection(audit: AuditService | None, request: Request, code: str, params: list[str]) -> None:
    """被拒絕的請求一律留紀錄（只存操作者、操作、錯誤碼、欄位名，不存內容）。

    只寫有 project_id 的路徑；匯出路徑已有 ExportRecord，不重複寫。
    """
    if audit is None:
        return
    route = request.scope.get("route")
    template = getattr(route, "path", request.url.path)
    if template.endswith("/exports"):
        return
    audit.record_rejected(
        request.path_params.get("project_id"), request.headers.get("x-demo-user"),
        f"{request.method} {template}", code, params,
    )


def install_error_handlers(app: Any, audit: AuditService | None = None) -> None:
    @app.exception_handler(DomainError)
    async def _domain(request: Request, exc: DomainError) -> JSONResponse:
        if 400 <= exc.http_status < 500 and not isinstance(exc, AuthenticationFailed):
            _audit_rejection(audit, request, exc.code, exc.param)
        return error_response(exc)

    @app.exception_handler(RequestValidationError)
    async def _request_validation(request: Request, exc: RequestValidationError) -> JSONResponse:
        """請求格式錯（例如 body 不是 JSON 物件、缺必填欄位）也回統一錯誤格式（CORE §4.1）。"""
        params = sorted({
            ".".join(str(p) for p in e["loc"] if p != "body") or "body" for e in exc.errors()
        })
        _audit_rejection(audit, request, "validation_failed", params)
        return error_response(ValidationFailed("請求格式不正確：" + "、".join(params), param=params))
