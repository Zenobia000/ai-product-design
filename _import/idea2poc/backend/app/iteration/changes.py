"""改版：產生方案、選方案或直接修改、記錄每次改版（契約 §2.4）。

0→1 的修改走原本的試用回饋流程，不另外實作一套。改版的狀態不是自己數的，而是每次流程開始或停下時，看它實際停在哪裡（sync），
所以後端重啟、按重試、調高上限之後都會自己對上。
"""
from __future__ import annotations

import logging
import threading
from typing import Any, Optional

from .. import budget, db, events, failure, lifecycle, runner, uploads
from ..routers.common import fail
from ..testing import ai, documents, runs, store, tester
from ..testing.schemas import Job, StaleReason
from . import fork, site_edit
from .schemas import IterationUpdated, Proposal, ProposalCreate, ProposalSelect, ProposalSet, Revision

log = logging.getLogger(__name__)
STEP_SECONDS = 600
EDIT_SECONDS = 1800
OPEN = ("running", "needs_decision", "paused_budget", "failed")
EDITING = ("editing", "checking")
REOPENED = StaleReason(code="upstream_reopened", message="你重做了先前的決定，這份內容可能不再適用")


def notify(pid: str, item: str, ref: str, status: str, stage: Optional[str] = None) -> None:
    events.emit(pid, "iteration_updated", IterationUpdated(item=item, ref=ref, status=status, stage=stage).model_dump())


# ---------------------------------------------------------------- 可以從哪些版本出發
def bases(p: dict, orch) -> list[int]:
    if p["mode"] == "1to100":
        return list(range(1, (uploads.latest(p["id"]) or 0) + 1))
    return sorted(fork.bases(p["id"], orch))


def _base(p: dict, version: Optional[int], orch) -> int:
    v, ok = version or tester.current_version(p), bases(p, orch)
    if v not in ok:
        raise fail("base_version_unavailable", selectable_base_versions=ok)
    return v


# ---------------------------------------------------------------- 方案
def propose(p: dict, body: ProposalCreate, orch) -> ProposalSet:
    pid, r = p["id"], runs.need_run(p["id"], body.run_id)
    if r["status"] not in runs.ENDED or r["analysis"]["status"] == "running":
        raise fail("run_not_finished")
    if not runs.full_report(r).issues:
        raise fail("no_issues")
    if any(x["status"] == "running" for x in store.list_revisions(pid)):
        raise fail("revision_running")
    _start(p, {"run_id": r["id"], "base_version": _base(p, body.base_version, orch), "note": body.note or ""})
    return read(p, orch)


def _start(p: dict, inp: dict) -> None:
    """產生中再按，回同一個工作，不多花錢。"""
    job, new = store.start_job(p["id"], "proposals", inp)
    if new:
        notify(p["id"], "proposals", str(_version(p["id"])), "running")
        threading.Thread(target=_work, args=(p, job), daemon=True, name=f"proposals-{p['id']}").start()


def _version(pid: str) -> int:
    return (store.get_doc(pid, "proposals") or {}).get("version", 0)


def _work(p: dict, job: dict) -> None:
    pid = p["id"]
    try:
        store.finish_job(pid, "proposals", job["token"], "ready", runner.within(STEP_SECONDS, _generate, p, job["input"]), [{"kind": "run", "ref": job["input"]["run_id"]}])
        status = "ready"
    except Exception as e:  # noqa: BLE001      沒接住就會永遠停在產生中
        log.exception("產生方案失敗：%s", pid)
        status, error = documents.explain(e)
        store.fail_job(pid, "proposals", job["token"], status, error)
    now = db.get_project(pid)
    if now and not lifecycle.is_closed(now):
        notify(pid, "proposals", str(_version(pid)), status)


def _generate(p: dict, inp: dict) -> dict:
    can = site_edit.support(p["id"], inp["base_version"]) if p["mode"] == "1to100" else {"editable": True, "reason_code": None, "reason": None}
    before = [x for d in store.all_docs(p["id"], "proposals") for x in d["data"]["proposals"]]
    out = ai.call("proposals", p["id"], ai.ProposalsIn(product=documents.product(p), issues=[i.model_dump(mode="json") for i in runs.full_report(store.get_run(inp["run_id"])).issues],
                                                       editable=can["editable"], source_files=site_edit.sources(p["id"], inp["base_version"]) if can["editable"] and p["mode"] == "1to100" else [],
                                                       previous=[Proposal(**x) for x in before[-6:]], note=inp["note"]))
    return {**inp, "note": inp["note"] or None, **can,      # 編號由這裡給：舊組的方案也能選，不可以重複
            "proposals": [{**x.model_dump(mode="json"), "id": db.new_id("prp")} for x in out.proposals]}


def read(p: dict, orch, version: Optional[int] = None) -> ProposalSet:
    pid = p["id"]
    j = store.get_job(pid, "proposals")                 # 先讀工作再讀內容，理由同 documents.read
    job = Job(status=j["status"], error=j["error"]) if j else Job()
    d = store.get_doc(pid, "proposals", version)
    if d is None:
        if version:
            raise fail("not_found")
        return ProposalSet(version=0, status="none", job=job)
    done = [r["id"] for r in store.list_runs(pid) if r["status"] in runs.ENDED and r["result"]]
    reasons = [StaleReason(**x) for x in d["stale_reasons"]]
    if done and d["data"]["run_id"] in done and max(done, key=lambda i: store.get_run(i)["created_at"]) != d["data"]["run_id"]:
        reasons.append(StaleReason(code="newer_version", message="之後又測過一輪，這組方案依據的是較早的結果"))
    chosen = [r["proposal_id"] for r in store.list_revisions(pid) if r["proposal_id"]]
    return ProposalSet(version=d["version"], status="ready", based_on=d["based_on"], stale=bool(reasons), stale_reasons=reasons, job=job, selected_ids=list(dict.fromkeys(chosen)),
                       selectable_base_versions=bases(p, orch), **d["data"])


# ---------------------------------------------------------------- 選方案、直接修改
def _find(pid: str, proposal_id: str) -> tuple[int, dict, Proposal]:
    for d in store.all_docs(pid, "proposals"):
        for x in d["data"]["proposals"]:
            if x["id"] == proposal_id:
                return d["version"], d["data"], Proposal(**x)
    raise fail("not_found")


def feedback(x: Proposal, note: Optional[str]) -> str:
    """方案寫成一則試用回饋。逐項編號，分流與驗收才會各自對上一項。"""
    return "\n".join([f"請照方案「{x.title}」修改：", *(f"{n}. {c.text}" for n, c in enumerate(x.changes, 1)), *([f"補充：{note}"] if note else [])])


def _trial(p: dict) -> Optional[dict]:
    cid = (p["waiting_for"] or {}).get("checkpoint_id") if p["status"] == "waiting" else None
    cp = db.get_checkpoint(cid) if cid else None
    return cp if cp and cp["kind"] == "trial" and cp["status"] == "pending" else None


def select(p: dict, proposal_id: str, body: ProposalSelect, orch) -> Revision:
    pid = p["id"]
    group, data, x = _find(pid, proposal_id)
    upload = p["mode"] == "1to100"
    if not upload and not data["editable"]:
        raise fail("not_editable", data["reason"])
    if any(r["status"] == "running" for r in store.list_revisions(pid)):
        raise fail("revision_running")
    if testing_now(pid):
        raise fail("run_active")
    if not upload and not _trial(p):
        raise fail("trial_not_waiting")
    _affordable(p)
    base = _base(p, body.base_version or (data["base_version"] if data["base_version"] in bases(p, orch) else None), orch)
    if upload and not (can := site_edit.support(pid, base))["editable"]:      # 看實際出發的那一版
        raise fail("not_editable", can["reason"])
    try:
        r = store.create_revision(pid, group, x.id, {"summary": x.summary, "expected_effect": x.expected_effect, "source": "proposal", "base_version": base, "note": body.note, "changes": [c.model_dump() for c in x.changes], "unverified": x.unverified, "sent": False})
    except store.Conflict as e:
        raise fail(e.code) from None
    if upload:
        sent(r["id"])
        _spawn_edit(p, r["id"])
        return public(pid, store.get_revision(r["id"]))
    text = feedback(x, body.note)
    try:
        cp = fork.start_from(pid, base, orch)
        decision = {"option_ids": ["revise"], "text": text}
        if not db.claim_decision(pid, cp["id"], decision):
            raise fork.CannotFork("別處已經先作答")
    except fork.CannotFork:
        store.drop_revision(r["id"])
        raise fail("trial_not_waiting") from None
    except Exception:
        store.drop_revision(r["id"])
        raise
    sent(r["id"])
    db.add_message(pid, "user", text, meta={"checkpoint_id": cp["id"], "proposal_id": x.id})
    events.emit(pid, "checkpoint_decided", db.get_checkpoint(cp["id"]))
    orch.resume(pid, {**decision, "images": []})
    return public(pid, store.get_revision(r["id"]))


# ---------------------------------------------------------------- 上傳專案：沒有流程，自己跑完
def _spawn_edit(p: dict, rid: str) -> None:
    notify(p["id"], "revision", rid, "running", "editing")
    threading.Thread(target=_edit, args=(p, rid), daemon=True, name=f"revision-{rid}").start()


def _edit(p: dict, rid: str) -> None:
    pid = p["id"]

    def stage(name: str) -> None:
        store.move_revision(rid, ("running",), "running", stage=name)
        notify(pid, "revision", rid, "running", name)
    try:
        done = runner.within(EDIT_SECONDS, site_edit.edit, p, store.get_revision(rid), stage)
        store.move_revision(rid, ("running",), "completed", **done)
    except site_edit.EditFailed as e:
        store.move_revision(rid, ("running",), "failed", closed=True, error={"code": "edit_failed", "message": str(e)})
    except Exception as e:  # noqa: BLE001      沒接住就會永遠停在修改中
        log.exception("修改上傳的網站失敗：%s", rid)
        status, error = documents.explain(e)
        store.move_revision(rid, ("running",), status, closed=status == "failed", error=error)
    now, r = db.get_project(pid), store.get_revision(rid)
    if now and r and not lifecycle.is_closed(now):
        notify(pid, "revision", rid, r["status"])


# ---------------------------------------------------------------- 直接修改
def direct(p: dict, cp: dict, option_ids: list[str], text: str) -> Optional[str]:
    """已進入內測時，在原型頁直接寫的修改也記成一筆改版。回傳編號；不用記就是 None。流程還沒開始，之後要呼叫 sent 或 store.drop_revision。"""
    if cp["kind"] != "trial" or not documents.started(p["id"]) or (option_ids == ["accept"] and not text.strip()):
        return None
    _affordable(p)
    label = next((o["label"] for o in cp["options"] if o["id"] == option_ids[0]), "")
    try:
        return store.create_revision(p["id"], 0, "", {"source": "direct", "base_version": (cp["context"] or {}).get("poc_version") or 1, "note": text.strip() or label, "changes": [], "unverified": [], "sent": False})["id"]
    except store.Conflict as e:
        raise fail(e.code) from None


def sent(rid: str) -> None:
    store.move_revision(rid, ("running",), "running", sent=True)


def _affordable(p: dict) -> None:
    """已到上限就先說，不要開始：分流遇到上限時不會暫停，而是退回重選功能範圍（graph.triage_feedback），使用者會不知道為什麼。"""
    b = budget.status(p["id"], p["options"])
    if b["exceeded"]:
        raise fail("budget_exceeded", limit_usd=b["limit_usd"], spent_usd=b["spent_usd"])


def testing_now(pid: str) -> bool:
    return any(r["status"] in store.ACTIVE for r in store.list_runs(pid, unfinished=True))


# ---------------------------------------------------------------- 狀態跟著流程走
def current(pid: str) -> Optional[dict]:
    """還沒結束的那一筆。"""
    return next((r for r in reversed(store.list_revisions(pid)) if r["status"] in OPEN and r["data"]["sent"] and not r["data"].get("closed")), None)


def _where(p: dict, r: dict) -> tuple[str, dict]:
    pid, base = p["id"], r["data"]["base_version"]
    if p["status"] == "running":
        return "running", {"error": None, "checkpoint_id": None}
    if p["status"] == "failed":
        f = failure.for_project(p) or {}
        if f.get("kind") == "budget":
            return "paused_budget", {"error": {"code": "budget_exceeded", "message": "已達專案花費上限，調高上限後會繼續"}}
        return "failed", {"error": {"code": f.get("kind") or "internal_error", "message": f.get("message") or "修改途中出錯，請按重試"}}
    cp = _trial(p)
    if not cp:
        return "needs_decision", {"checkpoint_id": (p["waiting_for"] or {}).get("checkpoint_id"), "error": None}
    context = cp["context"] or {}
    if context.get("poc_version") == base:
        said = next((m["content"] for m in reversed(db.list_messages(pid)) if m["role"] == "assistant"), "")
        return "no_change", {"checkpoint_id": None, "error": {"code": "unsupported_capability", "message": said or "這項修改原型做不到，沒有產生新版本"}}
    verdict = context.get("acceptance_verdict")
    return "completed", {"checkpoint_id": None, "error": None, "to_version": context.get("poc_version"), "acceptance_verdict": verdict if verdict in ("pass", "fail") else None}


def sync(pid: str) -> None:
    """流程開始、停下、失敗時呼叫。"""
    r, p = current(pid), db.get_project(pid)
    if not r or not p or lifecycle.is_closed(p) or p["mode"] == "1to100":
        return
    status, changes = _where(p, r)
    if status != r["status"] or any(r["data"].get(k) != v for k, v in changes.items()):
        store.move_revision(r["id"], OPEN, status, **changes)
        notify(pid, "revision", r["id"], status, public(pid, store.get_revision(r["id"])).stage)


def reopened(pid: str, kind: str) -> None:
    """撤回 0→1 的決定：進行中的改版到此為止；撤回的不是試用時，測過的內容都標過期。"""
    r = current(pid)
    if r:
        store.move_revision(r["id"], OPEN, "failed", closed=True, checkpoint_id=None, error={"code": REOPENED.code, "message": "你重做了先前的決定，這次改版沒有做完"})
        notify(pid, "revision", r["id"], "failed")
    if kind != "trial":
        store.mark_runs_stale(pid, REOPENED.model_dump())
        store.mark_doc_stale(pid, "proposals", REOPENED.model_dump())


def after_restart() -> None:
    for pid in store.projects_with_revisions():
        for r in store.list_revisions(pid):
            if r["status"] == "running" and (not r["data"]["sent"] or (db.get_project(pid) or {}).get("mode") == "1to100"):       # 還沒交給流程就被關掉；上傳專案改到一半也只能重來
                store.move_revision(r["id"], ("running",), "failed", closed=True, error={"code": "interrupted", "message": "後端重新啟動，這次修改沒有做完，請再選一次"})
        sync(pid)


def resume_paused(p: dict) -> bool:
    out, j, r = False, store.get_job(p["id"], "proposals"), current(p["id"])
    if j and j["status"] == "paused_budget":
        _start(p, j["input"])
        out = True
    if p["mode"] == "1to100" and r and store.move_revision(r["id"], ("paused_budget",), "running", error=None):
        _spawn_edit(p, r["id"])
        out = True
    return out


# ---------------------------------------------------------------- 給前端
def public(pid: str, r: dict) -> Revision:
    d: dict[str, Any] = r["data"]
    stage = None
    if r["status"] == "running":
        stage = d.get("stage") or "checking" if d.get("stage") or (db.get_project(pid) or {}).get("stage") == "verify" else "editing"
    return Revision(id=r["id"], status=r["status"], stage=stage, source=d["source"], proposal_id=r["proposal_id"] or None, created_at=r["created_at"],
                    **{k: d[k] for k in ("note", "base_version", "to_version", "changes", "unverified", "checkpoint_id", "acceptance_verdict", "comparisons", "error") if d.get(k) is not None})


def last_step(pid: str) -> Optional[str]:
    """最後做的是內測還是改版；都還沒做就是 None。"""
    at = {"testing": max((r["created_at"] for r in store.list_runs(pid)), default=""),
          "iteration": max([r["created_at"] for r in store.list_revisions(pid)] + [d["created_at"] for d in store.all_docs(pid, "proposals")], default="")}
    if not any(at.values()):
        return "testing" if documents.started(pid) else None
    return max(at, key=lambda k: at[k])


def actions(p: dict) -> list[str]:
    """報告出來以後可以做的事；可不可以再測由 /flow 依阻擋原因決定。"""
    pid = p["id"]
    if p["mode"] != "1to100" and not _trial(p):
        return []
    done = [r for r in store.list_runs(pid) if r["status"] in runs.ENDED]
    if not done or testing_now(pid):
        return []
    last = max(done, key=lambda r: r["created_at"])
    out = ["propose", "revise"] if ((last["report"] or {}).get("analysis") or {}).get("issues") else []
    d = store.get_doc(pid, "proposals")
    return out + (["select_proposal"] if d and d["data"]["editable"] and not any(r["status"] == "running" for r in store.list_revisions(pid)) else [])
