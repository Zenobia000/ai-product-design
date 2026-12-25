"""內測端點（契約 §2.3）。都是真的；另有固定的假資料讓前端直接看各種狀態。

看其他狀態：人設、計畫加 ?_stub=none|generating|failed|draft|confirmed|stale；
單輪用編號 run_demo-running|paused|completed|stopped|failed|analyzing，清單加 ?_stub=1。這些都不在 OpenAPI 裡。
"""
from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, Path, Query, Response

from ..testing import documents, report_html, runs, shots, store, stubs
from ..testing.schemas import AnalysisBody, ConfirmBody, GenerateBody, PersonaSet, PersonasPut, PlanPut, Report, Run, RunCreate, RunResume, TestPlan
from .common import READ, WRITE, errors, fail, need, need_write

router = APIRouter(prefix="/api/projects/{pid}/testing", tags=["testing"])
Stub = Literal["none", "generating", "failed", "paused", "login", "draft", "confirmed", "stale"]
STUB = Query(None, alias="_stub", include_in_schema=False)
VERSION = Query(None, ge=1, description="看舊版；不填＝最新版")
SAVE = errors(*WRITE, "version_conflict")
START = (*WRITE, "version_conflict", "personas_not_confirmed", "personas_stale", "plan_not_confirmed", "plan_stale",
         "prototype_not_ready", "login_not_supported", "run_active", "run_paused", "tester_unavailable", "upload_preview_missing")


def _demo(rid: str) -> bool:
    """run_demo-… 是固定的假資料，讓前端直接看各種狀態。"""
    return rid in stubs.RUN_STATES


# ---------------------------------------------------------------- 人設
@router.get("/personas", response_model=PersonaSet, responses=errors("project_not_found", "not_found"))
def get_personas(pid: str, version: Optional[int] = VERSION, stub: Optional[Stub] = STUB):
    need(pid)
    return stubs.persona_set(stub) if stub else documents.read(pid, "personas", version)


@router.post("/personas/generate", status_code=202, response_model=PersonaSet, responses=errors(*WRITE, "prototype_not_ready"))
def generate_personas(pid: str, body: Optional[GenerateBody] = None):
    return documents.generate(need_write(pid), "personas", (body and body.note) or "")


@router.put("/personas", response_model=PersonaSet, responses=SAVE)
def put_personas(pid: str, body: PersonasPut):
    need_write(pid)
    return documents.save(pid, "personas", body.base_version, body.personas)


@router.post("/personas/confirm", response_model=PersonaSet, responses=SAVE)
def confirm_personas(pid: str, body: ConfirmBody):
    need_write(pid)
    return documents.confirm(pid, "personas", body.version)


# ---------------------------------------------------------------- 計畫
@router.get("/plan", response_model=TestPlan, responses=errors("project_not_found", "not_found"))
def get_plan(pid: str, version: Optional[int] = VERSION, stub: Optional[Stub] = STUB):
    need(pid)
    return stubs.plan(stub) if stub else documents.read(pid, "plan", version)


@router.post("/plan/generate", status_code=202, response_model=TestPlan, responses=errors(*WRITE, "prototype_not_ready", "personas_not_confirmed", "personas_stale"))
def generate_plan(pid: str, body: Optional[GenerateBody] = None):
    return documents.generate(need_write(pid), "plan", (body and body.note) or "")


@router.put("/plan", response_model=TestPlan, responses=SAVE)
def put_plan(pid: str, body: PlanPut):
    need_write(pid)
    return documents.save(pid, "plan", body.base_version, body.tasks)


@router.post("/plan/confirm", response_model=TestPlan, responses=errors(*WRITE, "version_conflict", "personas_not_confirmed", "personas_stale", "login_not_supported"))
def confirm_plan(pid: str, body: ConfirmBody):
    need_write(pid)
    return documents.confirm(pid, "plan", body.version)


# ---------------------------------------------------------------- 一輪
@router.post("/runs", status_code=202, response_model=Run, responses=errors(*START))
def create_run(pid: str, body: RunCreate):
    return runs.start(need_write(pid), body)


@router.get("/runs", response_model=list[Run], responses=READ)
def list_runs(pid: str, stub: Optional[str] = STUB):
    need(pid)
    return [stubs.run(pid, rid) for rid in stubs.RUN_STATES] if stub else [runs.public(r) for r in store.list_runs(pid)]


@router.get("/runs/{rid}", response_model=Run, responses=errors("project_not_found", "not_found"))
def get_run(pid: str, rid: str):
    need(pid)
    return stubs.run(pid, rid) if _demo(rid) else runs.public(runs.need_run(pid, rid))


@router.post("/runs/{rid}/stop", status_code=202, response_model=Run, responses=errors("project_not_found", "replay_mode", "not_found"))
def stop_run(pid: str, rid: str):
    """已經結束的一輪再按停止，回原本的結果。"""
    need_write(pid)
    return runs.stop(runs.need_run(pid, rid))


@router.post("/runs/{rid}/resume", status_code=202, response_model=Run,
             responses=errors(*WRITE, "not_found", "run_not_paused", "budget_too_low", "run_active", "prototype_not_ready"))
def resume_run(pid: str, rid: str, body: RunResume):
    """調高上限並繼續。跑完的人設保留；停下時正在跑的那位從頭重跑，會再花一次費用。"""
    need_write(pid)
    return runs.resume(runs.need_run(pid, rid), body.budget_usd)


@router.post("/runs/{rid}/analysis", status_code=202, response_model=Run,
             responses=errors(*WRITE, "not_found", "run_not_finished", "budget_too_low"))
def analyze_run(pid: str, rid: str, body: Optional[AnalysisBody] = None):
    """只重做問題整理，不重測。"""
    need_write(pid)
    return runs.analyze(runs.need_run(pid, rid), body and body.budget_usd)


@router.get("/runs/{rid}/report", response_model=Report, responses=errors("project_not_found", "not_found", "run_not_finished"))
def get_report(pid: str, rid: str):
    need(pid)
    if not _demo(rid):
        return runs.full_report(runs.need_run(pid, rid))
    if stubs.run(pid, rid).ended_at is None:
        raise fail("run_not_finished")
    return stubs.report(pid, rid)


@router.get("/runs/{rid}/report.html", response_class=Response,
            responses={**errors("project_not_found", "not_found", "run_not_finished"),
                       200: {"content": {"text/html": {}}, "description": "可離線開啟的單一 HTML 報告（下載）"}})
def download_report(pid: str, rid: str):
    """AI 模擬測試報告。內容和 /report 同一份；沒有指令碼、沒有外連，不含花費與內部編號。"""
    p = need(pid)
    report = get_report(pid, rid)
    if _demo(rid):
        run = stubs.run(pid, rid)
        image = lambda eid: stubs.png(run.viewport.width, run.viewport.height)            # noqa: E731
    else:
        run = runs.public(runs.need_run(pid, rid))
        image = lambda eid: shots.read(pid, run.id, eid)                                  # noqa: E731
    name = str(p.get("title") or "")
    return Response(report_html.render(name, report, run, image), media_type="text/html; charset=utf-8",
                    headers={"Content-Disposition": report_html.disposition(name, report.target_version), "Cache-Control": "no-store",
                             "X-Content-Type-Options": "nosniff", "Content-Security-Policy": f"{report_html.CSP}; sandbox"})


@router.get("/runs/{rid}/evidence/{eid}.png", response_class=Response,
            responses={**errors("project_not_found", "not_found"), 200: {"content": {"image/png": {}}, "description": "截圖"}})
def get_evidence(pid: str, rid: str, eid: str = Path(pattern=r"^evd_[A-Za-z0-9-]{1,40}$")):
    need(pid)
    if not _demo(rid):
        data = shots.read(pid, runs.need_run(pid, rid)["id"], eid)
        if not data:
            raise fail("not_found")
        return Response(data, media_type="image/png")
    r = stubs.run(pid, rid)
    if eid not in {f"evd_demo-{i}" for i in range(1, 7)}:
        raise fail("not_found")
    return Response(stubs.png(r.viewport.width, r.viewport.height), media_type="image/png")
