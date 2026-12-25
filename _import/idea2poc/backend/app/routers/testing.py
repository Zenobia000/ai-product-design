"""內測端點（契約 §2.3）。目前回固定假資料：寫入不會保存，GET 不會跟著變。

看其他狀態：人設、計畫加 ?_stub=none|generating|failed|draft|confirmed|stale；
單輪用編號 run_demo-running|paused|completed|stopped|failed|analyzing。這兩者都不在 OpenAPI 裡。
"""
from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, Path, Query, Response

from .. import events
from ..testing import stubs
from ..testing.schemas import (Analysis, AnalysisBody, ConfirmBody, GenerateBody, PersonaSet, PersonasPut, PlanPut, Report, Run,
                               RunCreate, RunFinished, RunProgressEvent, RunResume, TestingUpdated, TestPlan)
from .common import READ, WRITE, errors, fail, need, need_write

router = APIRouter(prefix="/api/projects/{pid}/testing", tags=["testing"])
Stub = Literal["none", "generating", "failed", "paused", "login", "draft", "confirmed", "stale"]
STUB = Query(None, alias="_stub", include_in_schema=False)
VERSION = Query(None, ge=1, description="看舊版；不填＝最新版")
SAVE = errors(*WRITE, "version_conflict")
START = (*WRITE, "version_conflict", "personas_not_confirmed", "personas_stale", "plan_not_confirmed", "plan_stale",
         "prototype_not_ready", "login_not_supported", "run_active", "run_paused")


def _updated(pid: str, document: str, d: PersonaSet | TestPlan) -> None:
    events.emit(pid, "testing_updated", TestingUpdated(document=document, version=d.version, status=d.status, stale=d.stale, job=d.job).model_dump())


def _check(sent: int, current: int = 1) -> None:
    if sent != current:
        raise fail("version_conflict", current_version=current)


def _run(pid: str, rid: str) -> Run:
    if rid not in stubs.RUN_STATES:
        raise fail("not_found")
    return stubs.run(pid, rid)


def emit_progress(pid: str, r: Run) -> None:
    events.emit(pid, "run_progress", RunProgressEvent(run_id=r.id, status=r.status, progress=r.progress, cost_usd=r.cost_usd, budget_usd=r.budget_usd).model_dump())


def start_run(pid: str, budget_usd: float, target_version: Optional[int] = None, device: str = "desktop") -> Run:
    r = stubs.run(pid, "run_demo-running" if device == "desktop" else "run_demo-mobile-running", budget_usd=budget_usd, target_version=target_version or 1)
    emit_progress(pid, r)
    return r


# ---------------------------------------------------------------- 人設
@router.get("/personas", response_model=PersonaSet, responses=errors("project_not_found", "not_found"))
def get_personas(pid: str, version: Optional[int] = VERSION, stub: Optional[Stub] = STUB):
    need(pid)
    if (version or 1) != 1:
        raise fail("not_found")
    return stubs.persona_set(stub or "confirmed")


@router.post("/personas/generate", status_code=202, response_model=PersonaSet, responses=errors(*WRITE))
def generate_personas(pid: str, body: Optional[GenerateBody] = None):
    need_write(pid)
    d = stubs.persona_set("generating")
    _updated(pid, "personas", d)
    return d


@router.put("/personas", response_model=PersonaSet, responses=SAVE)
def put_personas(pid: str, body: PersonasPut):
    need_write(pid)
    _check(body.base_version)
    d = stubs.persona_set("draft").model_copy(update={"version": 2, "personas": body.personas})
    _updated(pid, "personas", d)
    return d


@router.post("/personas/confirm", response_model=PersonaSet, responses=SAVE)
def confirm_personas(pid: str, body: ConfirmBody):
    need_write(pid)
    _check(body.version)
    d = stubs.persona_set("confirmed")
    _updated(pid, "personas", d)
    return d


# ---------------------------------------------------------------- 計畫
@router.get("/plan", response_model=TestPlan, responses=errors("project_not_found", "not_found"))
def get_plan(pid: str, version: Optional[int] = VERSION, stub: Optional[Stub] = STUB):
    need(pid)
    if (version or 1) != 1:
        raise fail("not_found")
    return stubs.plan(stub or "confirmed")


@router.post("/plan/generate", status_code=202, response_model=TestPlan, responses=errors(*WRITE, "personas_not_confirmed", "personas_stale"))
def generate_plan(pid: str, body: Optional[GenerateBody] = None):
    need_write(pid)
    d = stubs.plan("generating")
    _updated(pid, "plan", d)
    return d


@router.put("/plan", response_model=TestPlan, responses=SAVE)
def put_plan(pid: str, body: PlanPut):
    need_write(pid)
    _check(body.base_version)
    d = stubs.plan("draft").model_copy(update={"version": 2, "tasks": body.tasks})
    _updated(pid, "plan", d)
    return d


@router.post("/plan/confirm", response_model=TestPlan, responses=errors(*WRITE, "version_conflict", "personas_not_confirmed", "personas_stale", "login_not_supported"))
def confirm_plan(pid: str, body: ConfirmBody):
    need_write(pid)
    _check(body.version)
    d = stubs.plan("confirmed")
    _updated(pid, "plan", d)
    return d


# ---------------------------------------------------------------- 一輪
@router.post("/runs", status_code=202, response_model=Run, responses=errors(*START))
def create_run(pid: str, body: RunCreate):
    need_write(pid)
    _check(body.persona_version)
    _check(body.plan_version)
    return start_run(pid, body.budget_usd, body.target_version, body.device)


@router.get("/runs", response_model=list[Run], responses=READ)
def list_runs(pid: str):
    need(pid)
    return [stubs.run(pid, rid) for rid in stubs.RUN_STATES]


@router.get("/runs/{rid}", response_model=Run, responses=errors("project_not_found", "not_found"))
def get_run(pid: str, rid: str):
    need(pid)
    return _run(pid, rid)


@router.post("/runs/{rid}/stop", status_code=202, response_model=Run, responses=errors("project_not_found", "replay_mode", "not_found"))
def stop_run(pid: str, rid: str):
    """已經結束的一輪再按停止，回原本的結果。"""
    need_write(pid)
    r = _run(pid, rid)
    if r.status not in ("running", "paused_budget"):
        return r
    done = stubs.run(pid, "run_demo-stopped", id=rid, device=r.device, viewport=r.viewport)
    events.emit(pid, "run_finished", RunFinished(run_id=rid, result="stopped", reason_code="user_stopped").model_dump())
    return done


@router.post("/runs/{rid}/resume", status_code=202, response_model=Run,
             responses=errors(*WRITE, "not_found", "run_not_paused", "budget_too_low", "run_active"))
def resume_run(pid: str, rid: str, body: RunResume):
    """調高上限並繼續。跑完的人設保留；停下時正在跑的那位從頭重跑，會再花一次費用。"""
    need_write(pid)
    r = _run(pid, rid)
    if r.status != "paused_budget":
        raise fail("run_not_paused")
    if body.budget_usd <= r.cost_usd:
        raise fail("budget_too_low", spent_usd=r.cost_usd)
    r = stubs.run(pid, "run_demo-running", id=rid, cost_usd=r.cost_usd, budget_usd=body.budget_usd, device=r.device, viewport=r.viewport)
    emit_progress(pid, r)
    return r


@router.post("/runs/{rid}/analysis", status_code=202, response_model=Run,
             responses=errors(*WRITE, "not_found", "run_not_finished", "budget_too_low"))
def analyze_run(pid: str, rid: str, body: Optional[AnalysisBody] = None):
    """只重做問題整理，不重測。"""
    need_write(pid)
    r = _run(pid, rid)
    if r.ended_at is None:
        raise fail("run_not_finished")
    if body and body.budget_usd is not None and body.budget_usd <= r.cost_usd:
        raise fail("budget_too_low", spent_usd=r.cost_usd)
    return r.model_copy(update={"analysis": Analysis(status="running")})


@router.get("/runs/{rid}/report", response_model=Report, responses=errors("project_not_found", "not_found", "run_not_finished"))
def get_report(pid: str, rid: str):
    need(pid)
    if _run(pid, rid).ended_at is None:
        raise fail("run_not_finished")
    return stubs.report(pid, rid)


@router.get("/runs/{rid}/evidence/{eid}.png", response_class=Response,
            responses={**errors("project_not_found", "not_found"), 200: {"content": {"image/png": {}}, "description": "截圖"}})
def get_evidence(pid: str, rid: str, eid: str = Path(pattern=r"^evd_[A-Za-z0-9-]{1,40}$")):
    need(pid)
    r = _run(pid, rid)
    if eid not in {f"evd_demo-{i}" for i in range(1, 7)}:
        raise fail("not_found")
    return Response(stubs.png(r.viewport.width, r.viewport.height), media_type="image/png")
