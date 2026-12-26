"""改版與結案端點（契約 §2.4）。都是真的；做法在 iteration/changes.py 與 iteration/closing.py。

前端要直接看各種狀態時：方案加 ?_stub=none|generating|ready|not_editable；改版加 ?_stub=1；結案 PRD 加 ?_stub=none|generating|ready|stale。
"""
from __future__ import annotations

import asyncio
from typing import Literal, Optional

from fastapi import APIRouter, Body, Query, Request, Response

from .. import db, lifecycle
from ..iteration import changes, closing, site_edit, stubs
from ..iteration.schemas import (ClosingPrd, ClosingPrdPut, NextBody, NextResult, ProposalCreate, ProposalSelect,
                                 ProposalSet, ReopenBody, Revision)
from ..testing.stubs import RUN_STATES
from .common import READ, WRITE, errors, fail, need, need_write
from ..testing import runs, store
from .testing import START

router = APIRouter(prefix="/api/projects/{pid}/iteration", tags=["iteration"])
VERSION = Query(None, ge=1, description="看舊版；不填＝最新版")
PROPOSE = (*WRITE, "not_found", "run_not_finished", "no_issues", "issues_not_ready", "base_version_unavailable", "revision_running")


def _updated(pid: str, item: str, ref: str, status: str) -> None:
    changes.notify(pid, item, ref, status)


def _demo(ref: str, kind: str) -> bool:
    return ref.startswith(f"{kind}_demo-")


def _propose(pid: str, body: ProposalCreate, orch) -> ProposalSet:
    if not _demo(body.run_id, "run"):
        return changes.propose(need(pid), body, orch)
    if body.run_id not in RUN_STATES:
        raise fail("not_found")
    if RUN_STATES[body.run_id] in ("running", "paused_budget"):
        raise fail("run_not_finished")
    if body.base_version not in (None, 1):
        raise fail("base_version_unavailable", selectable_base_versions=[1])
    d = stubs.proposals("generating")
    _updated(pid, "proposals", str(d.version), "running")
    return d


@router.post("/proposals", status_code=202, response_model=ProposalSet, responses=errors(*PROPOSE))
def create_proposals(pid: str, body: ProposalCreate, request: Request):
    need_write(pid)
    return _propose(pid, body, request.app.state.orch)


@router.get("/proposals", response_model=ProposalSet, responses=errors("project_not_found", "not_found"))
def get_proposals(pid: str, request: Request, version: Optional[int] = VERSION,
                  stub: Optional[Literal["none", "generating", "ready", "not_editable"]] = Query(None, alias="_stub", include_in_schema=False)):
    p = need(pid)
    return stubs.proposals(stub) if stub else changes.read(p, request.app.state.orch, version)


@router.post("/proposals/{proposal_id}/select", status_code=202, response_model=Revision,
             responses=errors(*WRITE, "not_found", "revision_running", "trial_not_waiting", "base_version_unavailable", "not_editable", "run_active", "budget_exceeded"))
def select_proposal(pid: str, proposal_id: str, request: Request, body: Optional[ProposalSelect] = None):
    """改版後可以再選另一案；舊組的方案也可選。"""
    p, body = need_write(pid), body or ProposalSelect()
    if not _demo(proposal_id, "prp"):
        return changes.select(p, proposal_id, body, request.app.state.orch)
    if proposal_id not in {x.id for x in stubs.proposals().proposals}:
        raise fail("not_found")
    r = next(r for r in stubs.revisions(pid) if r.status == "running")
    r = r.model_copy(update={"proposal_id": proposal_id, "base_version": body.base_version or 1, "note": body.note})
    _updated(pid, "revision", r.id, r.status)
    return r


@router.get("/revisions", response_model=list[Revision], responses=READ)
def list_revisions(pid: str, stub: Optional[str] = Query(None, alias="_stub", include_in_schema=False)):
    need(pid)
    return stubs.revisions(pid) if stub else [changes.public(pid, r) for r in store.list_revisions(pid)]


@router.get("/revisions/{revision_id}/{name}.png", response_class=Response, responses={200: {"content": {"image/png": {}}}, **errors("project_not_found", "not_found")})
def revision_image(pid: str, revision_id: str, name: str):
    """改版前後的對照圖；網址由 Revision.comparisons 給。"""
    need(pid)
    f = site_edit.path(pid, revision_id, name)
    if not f or not f.is_file():
        raise fail("not_found")
    return Response(f.read_bytes(), media_type="image/png")


@router.post("/next", status_code=202, response_model=NextResult, responses=errors(*dict.fromkeys((*START, *PROPOSE, "trial_not_waiting", "budget_exceeded"))))
def next_step(pid: str, request: Request, body: NextBody = Body()):
    """再測、再改、回到前面某一步、結案。budget_exceeded 只有 revise 會回；finish 到上限時照樣回 202，工作直接是 paused_budget。"""
    p = need_write(pid)
    if body.action == "retest":
        return NextResult(action="retest", phase="testing", run=runs.retest(p, body.budget_usd if "budget_usd" in body.model_fields_set else None, body.target_version, body.device))
    if body.action == "revise":
        _propose(pid, body, request.app.state.orch)
        return NextResult(action="revise", phase="iteration")
    if body.action == "finish":
        closing.finish(p, request.app.state.orch, body.note or "")
        return NextResult(action="finish", phase="iteration")      # PRD 產生成功後才會變成 closed
    if body.step == "checkpoint":
        from .. import main
        cp = db.get_checkpoint(body.checkpoint_id)
        if not cp or cp["project_id"] != pid:
            raise fail("not_found")
        if any(r["status"] == "running" for r in store.list_revisions(pid)):
            raise fail("revision_running")
        asyncio.run(main.reopen(pid, cp["id"], main.ReopenBody(reason=body.reason, acknowledge_cost=True), request))      # 與「撤回決定」同一套
        return NextResult(action="back", phase="discovery")
    return NextResult(action="back", phase="iteration" if body.step == "proposals" else "testing")      # 只是回到那一頁；改了內容才會標過期


@router.post("/reopen", status_code=202, response_model=NextResult, responses=errors("project_not_found", "replay_mode", "project_not_closed", "reopen_unavailable", "reopen_failed"))
def reopen_project(pid: str, request: Request, body: Optional[ReopenBody] = None):
    """重新打開已結案的專案：回到結案前的階段，不重跑、不花錢。與撤回決定的 /checkpoints/{cid}/reopen 是兩回事。"""
    need_write(pid)
    lifecycle.reopen(pid, request.app.state.orch, body.reason if body else "")
    from .. import main
    phase = main.snapshot(pid)["phase"]
    _updated(pid, "project", phase, "reopened")
    return NextResult(action="back", phase=phase)


@router.get("/closing-prd", response_model=ClosingPrd, responses=errors("project_not_found", "not_found"))
def get_closing_prd(pid: str, version: Optional[int] = VERSION, stub: Optional[Literal["none", "generating", "ready", "stale"]] = Query(None, alias="_stub", include_in_schema=False)):
    p = need(pid)
    return stubs.closing_prd(stub) if stub else closing.read(p, version)


@router.post("/closing-prd/cancel", response_model=ClosingPrd, responses=errors(*WRITE))
def cancel_closing(pid: str):
    """放棄因花費上限停下的結案，專案照常可以改。沒有停下的結案時，只回目前的內容。"""
    return closing.cancel(need_write(pid))


@router.put("/closing-prd", response_model=ClosingPrd, responses=errors("project_not_found", "replay_mode", "not_found", "version_conflict"))
def put_closing_prd(pid: str, body: ClosingPrdPut):
    """結案後也能填：上線成效本來就是結案之後才有。"""
    return closing.put_outcome(need_write(pid), body.base_version, body.outcome)
