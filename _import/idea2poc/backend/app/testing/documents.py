"""人設與測試計畫：產生、修改、確認、過期（契約 §2.2、§2.3）。

過期不存旗標，每次讀取時拿 based_on 和目前的上游比對。再按一次確認，表示看過、仍適用，based_on 就更新成目前的上游。
"""
from __future__ import annotations

import logging
import threading
import traceback
from typing import Any, Literal, Optional

from fastapi import HTTPException

from .. import budget, db, events, lifecycle, runner, trial_notes, versions
from ..routers.common import CODES, fail
from . import ai, store, tester
from .schemas import Job, PersonaSet, StaleReason, TestingUpdated, TestPlan

Doc = Literal["personas", "plan"]
CHECKPOINTS = {"personas": ("confirm_brief", "debate_decide"), "plan": ("select_mvp",)}
STEP_SECONDS = 600
log = logging.getLogger(__name__)
# common/llm.py 的 error_kind → 給使用者的說明；沒列到的一律是「程式出錯」
MODEL_ERRORS = {"rate_limit": "AI 服務暫時限速，請等一下再試", "unavailable": "AI 服務暫時過載，請等一下再試", "timeout": "等太久沒有回應，請再試一次",
                "refused": "AI 拒絕回答這次的內容，請改寫意見後再試", "billing": "Claude 帳戶的額度用完了，請先加值再試", "quota": "今天的 AI 額度用完了，請明天再試",
                "connection": "連不上 AI 服務，請確認網路，或稍後再試",
                "auth": "AI 服務的金鑰或帳號有問題，要先改好設定，再試才有用", "context": "內容太長，AI 一次處理不完，請減少內容後再試",
                "budget_unknown": "讀不到或寫不進花費記錄，為了不超支先停下。請確認磁碟空間後再試",
                "truncated": "內容太長，AI 沒有寫完，所以這次沒有存下任何部分。先前的資料都還在，請再試一次",
                "spend_limit": "已達 Anthropic 帳戶設定的花費上限。再試也沒有用，請先到 Anthropic Console 調整",
                "price_unknown": "查不到這個 AI 型號的單價，無法計算花費，所以沒有送出。再試也沒有用，請先檢查型號設定",
                "model_setting": "AI 型號設定錯誤，用了這個專案不使用的型號，所以沒有送出。再試也沒有用，請先檢查設定",
                "llm": "AI 這次的回覆沒辦法採用，請再試一次"}


def log_failure(what: str, ref: str) -> None:
    """在 except 裡用。錯誤內容可能帶著金鑰或貼上的圖片：先遮蔽、再截短，才寫進日誌。"""
    from backend.agents.common import llm
    log.error("%s：%s\n%s", what, ref, llm.mask(traceback.format_exc())[-llm.RAW_MAX:])


# ---------------------------------------------------------------- 上游與過期
def _upstream(pid: str, kind: Doc) -> list[dict]:
    cps = {c["kind"]: c["id"] for c in db.list_checkpoints(pid) if c["status"] == "decided" and not c["superseded"]}
    up = [{"kind": "checkpoint", "ref": cps[k]} for k in CHECKPOINTS[kind] if k in cps]
    if kind == "plan":
        up.insert(0, {"kind": "personas", "ref": str((store.get_doc(pid, "personas") or {}).get("version", 0))})
    return up


def _stale(pid: str, kind: Doc, based_on: list[dict]) -> list[StaleReason]:
    now, out = _upstream(pid, kind), []
    old = {b["ref"] for b in based_on if b["kind"] == "checkpoint"}
    if old != {b["ref"] for b in now if b["kind"] == "checkpoint"}:
        undone = any((db.get_checkpoint(ref) or {}).get("superseded") for ref in old)
        out.append(StaleReason(code="upstream_reopened", message="你重做了先前的決定，這份內容可能不再適用") if undone else
                   StaleReason(code="upstream_changed", message="先前的決定有變動，這份內容可能不再適用"))
    if kind == "plan" and [b for b in based_on if b["kind"] == "personas"] != now[:1]:
        out.append(StaleReason(code="newer_version", message="人設已有新版本，請確認計畫是否仍適用"))
    return out


def _job(pid: str, kind: Doc) -> Job:
    j = store.get_job(pid, kind)
    return Job(status=j["status"], error=j["error"]) if j else Job()


def read(pid: str, kind: Doc, version: Optional[int] = None) -> PersonaSet | TestPlan:
    job = _job(pid, kind)                    # 先讀工作再讀內容：反過來的話，剛好在中間完成就會變成「做完了，但沒有內容」
    d = store.get_doc(pid, kind, version)
    cls = PersonaSet if kind == "personas" else TestPlan
    if d is None:
        if version:
            raise fail("not_found")
        return cls(version=0, status="none", job=job)
    reasons = _stale(pid, kind, d["based_on"])
    return cls(version=d["version"], status=d["status"], based_on=d["based_on"], stale=bool(reasons), stale_reasons=reasons,
               job=job, confirmed_at=d["confirmed_at"], **d["data"])


def notify(pid: str, kind: Doc) -> PersonaSet | TestPlan:
    d = read(pid, kind)
    events.emit(pid, "testing_updated", TestingUpdated(document=kind, version=d.version, status=d.status, stale=d.stale, job=d.job).model_dump())
    return d


def ready(pid: str, kind: Doc) -> None:
    """已確認、沒過期，才能往下一步。"""
    d = read(pid, kind)
    if d.status != "confirmed":
        raise fail(f"{kind}_not_confirmed")
    if d.stale:
        raise fail(f"{kind}_stale", stale_reasons=[r.model_dump() for r in d.stale_reasons])


def started(pid: str) -> bool:
    """有沒有進入內測準備：產生過人設，或正在產生。"""
    return bool(store.get_job(pid, "personas") or store.get_doc(pid, "personas"))


def blockers(pid: str) -> list[str]:
    """現在不能開始一輪的原因；代碼與 POST /testing/runs 相同。"""
    out = []
    for kind in ("personas", "plan"):
        d = read(pid, kind)
        if d.status != "confirmed":
            out.append(f"{kind}_not_confirmed")
        elif d.stale:
            out.append(f"{kind}_stale")
    return out


# ---------------------------------------------------------------- 修改與確認
def _conflict(e: store.Conflict) -> Exception:
    return fail(e.code, **e.extra)


def save(pid: str, kind: Doc, base_version: int, items: list) -> PersonaSet | TestPlan:
    old = (store.get_doc(pid, kind) or {}).get("data") or {}
    key = "personas" if kind == "personas" else "tasks"
    data = {**old, key: [i.model_dump(mode="json") for i in items]}
    up = _upstream(pid, kind)
    if kind == "plan":
        ids = {i.id for i in items}
        data.update(persona_version=int(up[0]["ref"]) or None, review_items=[r for r in old.get("review_items", []) if r["task_id"] in ids])
    try:
        store.save_doc(pid, kind, base_version, "draft", data, up)
    except store.Conflict as e:
        raise _conflict(e) from None
    return notify(pid, kind)


def confirm(pid: str, kind: Doc, version: int) -> PersonaSet | TestPlan:
    up = _upstream(pid, kind)
    if kind == "plan":
        ready(pid, "personas")
    try:
        store.confirm_doc(pid, kind, version, up, {"persona_version": int(up[0]["ref"])} if kind == "plan" else {})
    except store.Conflict as e:
        raise _conflict(e) from None
    return notify(pid, kind)


# ---------------------------------------------------------------- 產生
def product(p: dict, version: Optional[int] = None) -> ai.Product:
    """version：要說明的是哪一版；不填＝目前的版本。"""
    if p["mode"] == "1to100":
        return ai.Product(title=p["title"], summary=p["idea"] or "", source="upload")
    pid = p["id"]
    version = version or tester.current_version(p)
    poc, then = (db.get_artifact(pid, "poc_build", version) if version else None) or {}, versions.materials(pid, version)
    brief = then["idea_brief"]
    lines = [f"{label}：{'；'.join(map(str, v)) if isinstance(v, list) else v}" for label, v in (
        ("一句話", brief.get("one_liner")), ("目標客群", brief.get("target_users")), ("想解決的問題", brief.get("pain_points")), ("主要功能", brief.get("must_have"))) if v]
    n = features(p, version)
    limits = trial_notes.known_limits(pid, poc) if n is None else [*n["not_implemented"], *n["simulated"]]
    return ai.Product(title=brief.get("title") or p["title"], summary="\n".join(lines) or p["idea"] or p["title"], source="prototype",
                      acceptance_criteria=[{"id": a["id"], "description": a["description"]} for a in brief.get("acceptance_criteria") or []], known_limits=limits,
                      data_counts=_data_counts(then["design_spec"]))


def _data_counts(design: dict) -> dict[str, int]:
    """原型一打開就有的示範資料，每一種幾筆。"""
    model = design.get("data_model")
    rows = {k: v.get("rows") for k, v in model.items() if isinstance(v, dict)} if isinstance(model, dict) else {}
    return {str(k): len(v) for k, v in rows.items() if isinstance(v, list) and v}


def features(p: dict, version: int) -> Optional[dict[str, list[str]]]:
    """這一版原型的功能名稱；上傳的網站沒有，整理不出來也是 None。"""
    if p["mode"] == "1to100":
        return None
    pid, then = p["id"], versions.materials(p["id"], version)
    try:
        n = trial_notes.build(pid, (db.get_artifact(pid, "poc_build", version) if version else None) or {}, then["idea_brief"], then["design_spec"], then["acceptance_report"])
        return {k: [x["name"] for x in n.get(k) or []] for k in ("usable", "simulated", "not_implemented")}
    except Exception:  # noqa: BLE001       說明做不出來不影響產生人設
        log.exception("整理原型功能失敗：%s", pid)
        return None


def _look(p: dict, step: str) -> tuple[dict, Optional[ai.Image], bool]:
    """看一次起始頁。假 AI 不看畫面，所以執行器沒開也能走完流程。"""
    if not tester.configured() and not ai.get(step)[1]:
        return {}, None, False
    return tester.observe(p, tester.current_version(p))


def _personas(p: dict, note: str) -> tuple[str, dict]:
    seen, shot, login = _look(p, "personas")
    if login:
        raise tester.TesterError("login_not_supported", CODES["login_not_supported"][1])
    old = store.get_doc(p["id"], "personas")
    debate = (db.current_artifact(p["id"], "persona_debate") or {}) if p["mode"] == "0to1" else {}
    r = ai.call("personas", p["id"], ai.PersonasIn(product=product(p), observation=seen, screenshot=shot, debate_personas=debate.get("personas") or [],
                                                   previous=PersonaSet(version=1, status="draft", **old["data"]).personas if old else [], note=note))
    return "draft", {"personas": [x.model_dump(mode="json") for x in r.personas], "assumptions": [*r.assumptions, *r.warnings]}


def _plan(p: dict, note: str) -> tuple[str, dict]:
    seen, shot, login = _look(p, "plan")
    if login:
        raise tester.TesterError("login_not_supported", CODES["login_not_supported"][1])
    people, old = store.get_doc(p["id"], "personas"), store.get_doc(p["id"], "plan")
    r = ai.call("plan", p["id"], ai.PlanIn(product=product(p), observation=seen, screenshot=shot, note=note,
                                           personas=PersonaSet(version=1, status="draft", **people["data"]).personas,
                                           previous=TestPlan(version=1, status="draft", **old["data"]).tasks if old else []))
    if r.login_required:
        raise tester.TesterError("login_not_supported", CODES["login_not_supported"][1])
    if not r.tasks:
        raise ValueError("計畫沒有任務")
    return "draft", {"persona_version": people["version"], "tasks": [x.model_dump(mode="json") for x in r.tasks], "review_items": [x.model_dump(mode="json") for x in r.review_items]}


def explain(e: Exception) -> tuple[str, dict]:
    """（工作狀態, 給使用者的錯誤）。花費到上限是暫停，不是失敗。"""
    kind = getattr(e, "error_kind", None)
    if isinstance(e, budget.BudgetExceeded) or kind == "budget":
        return "paused_budget", {"code": "budget_exceeded", "message": "已達專案花費上限，調高上限後會繼續"}
    if isinstance(e, tester.TesterError):
        return "failed", {"code": e.code, "message": e.message}
    if kind in MODEL_ERRORS:
        return "failed", {"code": f"model_{kind}", "message": MODEL_ERRORS[kind]}
    return "failed", {"code": "internal_error", "message": "系統發生問題，這次沒有產生，請再試一次"}


def _work(p: dict, kind: Doc, job: dict, up: list[dict]) -> None:
    pid = p["id"]
    try:
        status, data = runner.within(STEP_SECONDS, _personas if kind == "personas" else _plan, p, job["input"]["note"])
        store.finish_job(pid, kind, job["token"], status, data, up)       # 期間人改了內容也不會蓋掉：存成更新的一版，舊版仍可看
    except Exception as e:  # noqa: BLE001      沒接住就會永遠停在產生中
        log_failure(f"產生 {kind} 失敗", pid)
        store.fail_job(pid, kind, job["token"], *explain(e))
    now = db.get_project(pid)
    if now and not lifecycle.is_closed(now):
        notify(pid, kind)


def generate(p: dict, kind: Doc, note: str = "") -> PersonaSet | TestPlan:
    """產生中再按，回同一個工作，不多花錢。"""
    pid = p["id"]
    if not tester.current_version(p):
        raise fail("prototype_not_ready")
    if kind == "plan":
        ready(pid, "personas")
    up = _upstream(pid, kind)
    job, new = store.start_job(pid, kind, {"note": note})
    d = notify(pid, kind) if new else read(pid, kind)
    if new:
        threading.Thread(target=_work, args=(p, kind, job, up), daemon=True, name=f"{kind}-{pid}").start()
    return d


def resume_paused(p: dict) -> bool:
    """調高專案上限後，接著做因上限停下的產生工作。"""
    out = False
    for kind in ("personas", "plan"):
        j = store.get_job(p["id"], kind)
        if j and j["status"] == "paused_budget":
            try:
                generate(p, kind, j["input"]["note"])
                out = True
            except HTTPException as e:          # 例如暫停期間改了人設，計畫就要等重新確認；其他工作照常接續
                store.drop_paused_job(p["id"], kind, {"code": e.detail["code"], "message": f"沒有接著產生：{e.detail['message']}"})
                notify(p["id"], kind)
    return out


def after_restart() -> None:
    for r in store.interrupted_jobs({"code": "interrupted", "message": "後端重新啟動，產生到一半中斷了，請再按一次"}):
        if r["kind"] in ("personas", "plan"):
            notify(r["project_id"], r["kind"])
