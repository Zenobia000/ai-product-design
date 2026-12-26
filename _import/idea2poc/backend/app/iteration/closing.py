"""結案（契約 §2.4）：先產生結案 PRD，存好才結案。PRD 失敗、或產生期間專案有變動，就不結案。

內容只來自這個專案（哪些由程式寫，見 closing_text）。使用者填的成效不交給 AI，原樣帶到新版。
"""
from __future__ import annotations

import logging
import threading
from typing import Optional

from .. import db, events, lifecycle, runner, trial_notes, validation, versions
from ..routers.common import CODES, fail
from ..testing import ai, documents, runs, store, tester
from ..testing.schemas import Job, StaleReason
from . import changes
from .schemas import ClosingEdition, ClosingOutcome, ClosingPrd

KIND = "closing_prd"
CHANGED = {"code": "project_changed", "message": "產生結案 PRD 期間專案有變動，所以沒有結案。請確認內容後再結案一次"}
OUTCOME = ("outcome", "outcome_filled_at", "outcome_version")
log = logging.getLogger(__name__)


def _version(pid: str) -> int:
    return (store.get_doc(pid, KIND) or {}).get("version", 0)


def _blocked(p: dict) -> str:
    """現在不能結案的原因代碼；可以就是空字串。"""
    pid = p["id"]
    if changes.testing_now(pid):
        return "run_active"
    if any(r["analysis"]["status"] == "running" for r in store.list_runs(pid)):      # 問題還在整理，現在寫會少一輪的問題
        return "run_not_finished"
    if any(r["status"] == "running" for r in store.list_revisions(pid)):
        return "revision_running"
    return "" if p["mode"] == "1to100" or changes._trial(p) else "trial_not_waiting"


def can_finish(p: dict) -> bool:
    j = store.get_job(p["id"], KIND)
    return not (j and j["status"] == "running") and not _blocked(p)


def finish(p: dict, orch, note: str = "") -> None:
    """連按兩次是同一個工作，不多花錢。"""
    pid = p["id"]
    if code := _blocked(p):
        raise fail(code)
    changes._affordable(p)
    trial = changes._trial(p) if p["mode"] != "1to100" else None
    job, new = store.start_job(pid, KIND, {"final_version": tester.current_version(p), "checkpoint_id": trial and trial["id"], "note": note})
    if new:
        changes.notify(pid, KIND, str(_version(pid)), "running")
        threading.Thread(target=_work, args=(p, job, orch), daemon=True, name=f"closing-{pid}").start()


# ---------------------------------------------------------------- 產生
def _rounds(pid: str) -> list[dict]:
    """第幾輪的算法和報告頁相同：每一輪都算，包含失敗的。"""
    out = []
    for n, r in enumerate(store.list_runs(pid), 1):
        if r["status"] not in runs.ENDED:            # 只會是因上限暫停的一輪：還沒有結果，但要寫出來
            out.append({"round": n, "run_id": r["id"], "target_version": r["target_version"], "device": r["device"], "status": r["status"], "results": [], "issues": []})
            continue
        rep = runs.full_report(r).model_dump(mode="json")
        out.append({"round": n, "run_id": r["id"], "target_version": r["target_version"], "device": r["device"], "status": r["status"], "analysis": rep["analysis"]["status"],
                    "preview_ai_off": r["snapshot"]["product"]["source"] == "prototype" and trial_notes.uses_ai(pid, r["target_version"]), "results": rep["results"], "issues": rep["issues"]})
    return out


def _revisions(pid: str) -> list[dict]:
    """方案的問題編號每一輪都從頭算，所以附上方案依據的是哪一輪。"""
    where = {x["id"]: d["data"]["run_id"] for d in store.all_docs(pid, "proposals") for x in d["data"]["proposals"]}
    return [{**changes.public(pid, r).model_dump(mode="json"), "run_id": where.get(r["proposal_id"] or "")} for r in store.list_revisions(pid)]


def _upstream(p: dict) -> list[dict]:
    return [*({"kind": "run", "ref": r["id"]} for r in store.list_runs(p["id"]) if r["status"] in runs.ENDED), {"kind": "prototype", "ref": str(tester.current_version(p))}]


def _generate(p: dict, version: int, note: str) -> tuple[dict, list[dict]]:
    pid, up, rounds = p["id"], _upstream(p), _rounds(p["id"])
    product = documents.product(p, version)
    if p["mode"] != "1to100":            # source=feedback 是改版時由程式加給驗收用的（graph._fix_acs），改版紀錄已經有
        added = {c["id"] for c in versions.materials(pid, version)["idea_brief"].get("acceptance_criteria") or [] if c.get("source") == "feedback"}
        product.acceptance_criteria = [c for c in product.acceptance_criteria if c["id"] not in added]
    out = ai.call(KIND, pid, ai.ClosingIn(
        product=product, final_version=version, features=documents.features(p, version), runs=rounds, revisions=_revisions(pid), note=note,
        human_testimonies=[] if p["mode"] == "1to100" else validation.load(pid)["testimonies"]))      # 全部交給步驟，由它只留核可而且同意外送的
    before = (store.get_doc(pid, KIND) or {}).get("data") or {}
    last = next((r["run_id"] for r in reversed(rounds) if r["results"]), None)
    return ({"run_id": last, "target_version": version, "title": out.title, "sections": [x.model_dump(mode="json") for x in out.sections],
             "requirements": [x.model_dump(mode="json") for x in out.requirements], "generated_at": db.now(), **{k: before.get(k) for k in OUTCOME}}, up)


def _work(p: dict, job: dict, orch) -> None:
    pid, want = p["id"], job["input"]
    try:
        data, based_on = runner.within(changes.STEP_SECONDS, _generate, p, want["final_version"], want["note"])
        now = db.get_project(pid)
        trial = now and now["mode"] != "1to100" and changes._trial(now)
        if not now or lifecycle.is_closed(now) or _blocked(now) or _upstream(now) != based_on or (trial and trial["id"] != want["checkpoint_id"]):
            store.fail_job(pid, KIND, job["token"], "failed", CHANGED)
        elif store.finish_job(pid, KIND, job["token"], "ready", data, based_on):
            _close(now, orch)
    except Exception as e:  # noqa: BLE001      沒接住就會永遠停在產生中
        documents.log_failure("結案失敗", pid)
        store.fail_job(pid, KIND, job["token"], *documents.explain(e))
    if db.get_project(pid):
        j = store.get_job(pid, KIND)
        changes.notify(pid, KIND, str(_version(pid)), "ready" if j["status"] == "idle" else j["status"])


def _close(p: dict, orch) -> None:
    """PRD 已經存好。最後一刻被別處搶先作答時不結案，PRD 會顯示成過期。"""
    pid = p["id"]
    if p["mode"] == "1to100":
        lifecycle.close_upload(pid)
        return
    cp, decision = changes._trial(p), {"option_ids": ["accept"], "text": ""}      # 帶文字會被當成要調整
    if not cp or not db.claim_decision(pid, cp["id"], decision):
        return
    events.emit(pid, "checkpoint_decided", db.get_checkpoint(cp["id"]))
    orch.resume(pid, {**decision, "images": []})


def resume_paused(p: dict, orch) -> bool:
    j = store.get_job(p["id"], KIND)
    if not j or j["status"] != "paused_budget":
        return False
    if code := _blocked(p):          # 暫停期間又在測或改版：不接著結案，也不要一直顯示暫停
        store.drop_paused_job(p["id"], KIND, {"code": code, "message": f"沒有接著結案：{CODES[code][1]}"})
        changes.notify(p["id"], KIND, str(_version(p["id"])), "failed")
        return False
    finish(p, orch, j["input"]["note"])
    return True


# ---------------------------------------------------------------- 讀取與人填的成效
def _editions(pid: str) -> list[ClosingEdition]:
    last = {d["data"]["generated_at"]: d["version"] for d in store.all_docs(pid, KIND)}
    return [ClosingEdition(number=n, version=v, generated_at=at) for n, (at, v) in enumerate(last.items(), 1)]


def _stale(p: dict, d: dict, editions: list[ClosingEdition]) -> list[StaleReason]:
    out, closed = [], lifecycle.is_closed(p)
    if d["data"]["generated_at"] != editions[-1].generated_at:
        out.append(StaleReason(code="newer_version", message="這是較早的一份，之後有新的一份"))
    if d["based_on"] != _upstream(p):
        out.append(StaleReason(code="upstream_changed", message="產生之後又改版或再測過，這份內容沒有包含"))
    reopened = [h["at"] for h in lifecycle.history(p["id"]) if h["action"] == "reopened"][-1:]
    if not closed and reopened and reopened[0] > d["data"]["generated_at"]:
        out.append(StaleReason(code="project_reopened", message="專案重新打開了，下次結案會產生新的一份"))
    if not closed and not out and p["status"] != "running":      # running：剛送出結案，流程還在收尾
        out.append(StaleReason(code="upstream_changed", message="這份文件存好了，但專案還沒有結案；下次結案會產生新的一份"))
    return out


def read(p: dict, version: Optional[int] = None) -> ClosingPrd:
    pid = p["id"]
    j = store.get_job(pid, KIND)                 # 先讀工作再讀內容，理由同 documents.read
    job = Job(status=j["status"], error=j["error"]) if j else Job()
    d = store.get_doc(pid, KIND, version)
    if d is None:
        if version:
            raise fail("not_found")
        return ClosingPrd(version=0, status="none", job=job)
    editions = _editions(pid)
    why = _stale(p, d, editions)
    return ClosingPrd(version=d["version"], status="ready", based_on=d["based_on"], stale=bool(why), stale_reasons=why, job=job, editions=editions, **{k: v for k, v in d["data"].items() if k != "generated_at"})


def put_outcome(p: dict, base_version: int, outcome: ClosingOutcome) -> ClosingPrd:
    d = store.get_doc(p["id"], KIND)
    if d is None:
        raise fail("not_found")
    said = outcome.model_dump(mode="json")
    filled = {"outcome": said, "outcome_filled_at": db.now(), "outcome_version": d["data"]["target_version"]} if any(said.values()) else dict.fromkeys(OUTCOME)
    try:
        store.save_doc(p["id"], KIND, base_version, "ready", {**d["data"], **filled}, d["based_on"])
    except store.Conflict as e:
        raise fail(e.code, **e.extra) from None
    out = read(db.get_project(p["id"]))
    changes.notify(p["id"], KIND, str(out.version), "ready")
    return out
