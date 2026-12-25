"""改版與結案端點（契約 §2.4）。目前回固定假資料：寫入不會保存，GET 不會跟著變。

看其他狀態：方案加 ?_stub=none|generating|ready|not_editable；結案 PRD 加 ?_stub=none|generating|ready|stale。
"""
from __future__ import annotations

from typing import Literal, Optional

from fastapi import APIRouter, Body, Query, Request

from .. import db, events, lifecycle
from ..iteration import stubs
from ..iteration.schemas import (ClosingPrd, ClosingPrdPut, IterationUpdated, NextBody, NextResult, ProposalCreate, ProposalSelect,
                                 ProposalSet, ReopenBody, Revision)
from ..testing.stubs import RUN_STATES
from .common import READ, WRITE, errors, fail, need, need_write
from ..testing import runs
from .testing import START

router = APIRouter(prefix="/api/projects/{pid}/iteration", tags=["iteration"])
VERSION = Query(None, ge=1, description="看舊版；不填＝最新版")
PROPOSE = (*WRITE, "not_found", "run_not_finished", "no_issues", "base_version_unavailable", "revision_running")


def _updated(pid: str, item: str, ref: str, status: str) -> None:
    events.emit(pid, "iteration_updated", IterationUpdated(item=item, ref=ref, status=status).model_dump())


def _base(version: Optional[int]) -> None:
    if version not in (None, 1):
        raise fail("base_version_unavailable", selectable_base_versions=[1])


def _propose(pid: str, body: ProposalCreate) -> ProposalSet:
    if body.run_id not in RUN_STATES:
        raise fail("not_found")
    if RUN_STATES[body.run_id] in ("running", "paused_budget"):
        raise fail("run_not_finished")
    _base(body.base_version)
    d = stubs.proposals("generating")
    _updated(pid, "proposals", str(d.version), "running")
    return d


@router.post("/proposals", status_code=202, response_model=ProposalSet, responses=errors(*PROPOSE))
def create_proposals(pid: str, body: ProposalCreate):
    need_write(pid)
    return _propose(pid, body)


@router.get("/proposals", response_model=ProposalSet, responses=errors("project_not_found", "not_found"))
def get_proposals(pid: str, version: Optional[int] = VERSION,
                  stub: Optional[Literal["none", "generating", "ready", "not_editable"]] = Query(None, alias="_stub", include_in_schema=False)):
    need(pid)
    if (version or 1) != 1:
        raise fail("not_found")
    return stubs.proposals(stub or "ready")


@router.post("/proposals/{proposal_id}/select", status_code=202, response_model=Revision,
             responses=errors(*WRITE, "not_found", "revision_running", "trial_not_waiting", "base_version_unavailable", "not_editable", "run_active"))
def select_proposal(pid: str, proposal_id: str, body: Optional[ProposalSelect] = None):
    """改版後可以再選另一案；舊組的方案也可選。"""
    need_write(pid)
    if proposal_id not in {p.id for p in stubs.proposals().proposals}:
        raise fail("not_found")
    body = body or ProposalSelect()
    _base(body.base_version)
    r = next(r for r in stubs.revisions(pid) if r.status == "running")
    r = r.model_copy(update={"proposal_id": proposal_id, "base_version": body.base_version or 1, "note": body.note})
    _updated(pid, "revision", r.id, r.status)
    return r


@router.get("/revisions", response_model=list[Revision], responses=READ)
def list_revisions(pid: str):
    need(pid)
    return stubs.revisions(pid)


@router.post("/next", status_code=202, response_model=NextResult, responses=errors(*dict.fromkeys((*START, *PROPOSE, "trial_not_waiting"))))
def next_step(pid: str, body: NextBody = Body()):
    """再測、再改、回到前面某一步、結案。"""
    need_write(pid)
    if body.action == "retest":
        return NextResult(action="retest", phase="testing", run=runs.retest(db.get_project(pid), body.budget_usd, body.target_version, body.device))
    if body.action == "revise":
        _propose(pid, body)
        return NextResult(action="revise", phase="iteration")
    if body.action == "finish":
        _updated(pid, "closing_prd", "0", "running")
        return NextResult(action="finish", phase="iteration")      # PRD 產生成功後才會變成 closed
    if body.step == "checkpoint":
        cp = db.get_checkpoint(body.checkpoint_id)
        if not cp or cp["project_id"] != pid:
            raise fail("not_found")
        return NextResult(action="back", phase="discovery")         # 假資料：不會真的撤回
    return NextResult(action="back", phase="iteration" if body.step == "proposals" else "testing")


@router.post("/reopen", status_code=202, response_model=NextResult, responses=errors("project_not_found", "replay_mode", "project_not_closed", "reopen_unavailable", "reopen_failed"))
def reopen_project(pid: str, request: Request, body: Optional[ReopenBody] = None):
    """重新打開已結案的專案：回到結案前的階段，不重跑、不花錢。與撤回決定的 /checkpoints/{cid}/reopen 是兩回事。"""
    need_write(pid)
    lifecycle.reopen(pid, request.app.state.orch, body.reason if body else "")
    from .. import main
    phase = main.snapshot(pid)["phase"]
    _updated(pid, "project", phase, "reopened")
    return NextResult(action="back", phase=phase)


@router.get("/closing-prd", response_model=ClosingPrd, responses=READ)
def get_closing_prd(pid: str, stub: Optional[Literal["none", "generating", "ready", "stale"]] = Query(None, alias="_stub", include_in_schema=False)):
    need(pid)
    return stubs.closing_prd(stub or ("stale" if any(h["action"] == "reopened" for h in lifecycle.history(pid)[-1:]) else "ready"))


@router.put("/closing-prd", response_model=ClosingPrd, responses=errors("project_not_found", "replay_mode", "version_conflict"))
def put_closing_prd(pid: str, body: ClosingPrdPut):
    """結案後也能填：上線成效本來就是結案之後才有。"""
    need_write(pid)
    if body.base_version != 1:
        raise fail("version_conflict", current_version=1)
    d = stubs.closing_prd().model_copy(update={"version": 2, "outcome": body.outcome})
    _updated(pid, "closing_prd", "2", "ready")
    return d
