"""內測的一輪：開始、進度、停止、暫停後續跑、重啟後核對、問題整理（契約 §2.3、§2.5、§3.3）。

一輪由一個背景執行緒（_watch）負責，只有它和執行器往來；API 只改資料庫裡的狀態，執行緒下一次查看時照做。
"""
from __future__ import annotations

import logging
import os
import threading
import time
from typing import Optional

from .. import budget, db, events, lifecycle, runner, test_grants, trial_notes
from ..routers.common import fail
from . import agent_steps, ai, documents, report, shots, store, tester
from .schemas import (VIEWPORTS, Analysis, PersonaProgress, PersonaSet, Report, Run, RunCreate, RunFinished, RunPaused, RunProgress, RunProgressEvent, TestPersona, TestPlan, TestTask)

log = logging.getLogger(__name__)
POLL_SECONDS, EMIT_SECONDS, OFFLINE_SECONDS, STOP_SECONDS, ANALYZE_SECONDS = 1.0, 2.0, 60.0, 120.0, 900
ENDED = ("stopped", "completed", "failed")
PAUSED = "這一輪的花費到達上限，已暫停。調高上限後會從停下的那位人設重新開始。"
PAUSED_JUDGING = "這一輪的花費到達上限，另外留給判定結果的額度也用完了，已暫停。調高上限後會從停下的那位人設重新開始。"
STOPPED = "你停止了測試"
STOPPED_LATE = "你停止了測試，但內測執行器沒有在兩分鐘內停下，這次做完的紀錄沒有收回來"
INTERRUPTED = {"code": "app_interrupted", "message": "內測執行器在測試途中關閉，這一輪無法接續。已完成的部分仍可查看"}
LIMITS = {"modelTurnsPerAction": 2, "extraModelTurns": 10, "maxConsecutiveIdleTurns": 5, "idleReminderAfterTurns": 3, "maxInvalidModelOutputs": 3, "maxPreparationActions": 15,
          "modelRequestTimeoutMs": 120000, "maxModelRetries": 2, "actionTimeoutMs": 10000, "navigationTimeoutMs": 30000, "settleTimeoutMs": 5000, "noiseSampleIntervalMs": 500,
          "attemptTimeoutMs": 1200000, "maxConsecutiveExecutionErrors": 3}


# ---------------------------------------------------------------- 給執行器的快照
def _camel(d: dict) -> dict:
    def name(k: str) -> str:
        first, *rest = k.split("_")
        return first + "".join(w.capitalize() for w in rest)
    return {name(k): v for k, v in d.items()}


def _request(rid: str, p: dict, version: int, device: str, personas: list[TestPersona], tasks: list[TestTask]) -> dict:
    at = tester.target(p, version)
    return {
        "runId": rid, "target": at, "viewport": _camel(VIEWPORTS[device].model_dump()), "limits": LIMITS,
        "personas": [{"personaId": x.id, "name": x.name, "goal": x.goal, "productFamiliarity": x.product_familiarity, "operationExperience": x.operation_experience,
                      "explorationPatience": x.exploration_patience, "strategy": _camel(x.strategy.model_dump()), "strategySummary": x.strategy_summary} for x in personas],
        "tasks": [{"taskId": t.id, "name": t.name, "goal": t.goal, "personaScope": "all", "availableData": t.available_data,
                   "startConditions": {"startUrl": tester.target(p, version, t.start_path)["startUrl"], "session": "fresh", "login": "not_required", "credentialRef": None, "requiredData": [], "prerequisiteTaskIds": []},
                   "successCriteria": [{"criterionId": c.id, "description": c.description, "check": c.check, "expected": c.expected} for c in t.success_criteria],
                   "maxActions": t.max_actions, "noProgressLimit": t.no_progress_limit, "allowedScope": {"origins": at["allowedOrigins"], "description": "只在受測網站內操作。"},
                   "stopBoundaries": [{"boundaryId": b.id, "description": b.description, "blockedLabels": b.blocked_labels} for b in t.stop_boundaries],
                   "missingConditionHandling": "標示為條件不足並停止此任務。"} for t in tasks]}


# ---------------------------------------------------------------- 讀
def _view(r: dict) -> dict:
    return (r["progress"] or {}).get("view") or {}


def attempt(r: dict, attempt_id: str) -> Optional[dict]:
    return next((a for a in _view(r).get("attempts", []) if a["attemptId"] == attempt_id), None)


def latest(attempts: list[dict]) -> list[dict]:
    """續跑會重做整位人設：同一人設、同一任務以 order 最大的為準（契約 §2.5）。"""
    last = {(a["personaId"], a["taskId"]): a for a in sorted(attempts, key=lambda a: a["order"])}
    return sorted(last.values(), key=lambda a: a["order"])


def _persona(p: dict, tasks: int, mine: list[dict], ended: bool) -> PersonaProgress:
    states = [a["scheduleStatus"] for a in mine]
    done = states.count("finished")
    status = ("finished" if done == tasks else "running" if "running" in states else "interrupted" if "interrupted" in states or ended and done
              else "running" if done else "not_run" if ended else "pending")
    return PersonaProgress(persona_id=p["id"], name=p["name"], status=status, tasks_done=done, tasks_total=tasks, action_count=sum(a["actionCount"] for a in mine))


def public(r: dict) -> Run:
    view, snap, ended = _view(r), r["snapshot"], r["status"] in ENDED
    attempts = latest(view.get("attempts", []))
    now = next((a for a in attempts if a["scheduleStatus"] == "running"), None) if r["status"] in store.ACTIVE else None
    said = store.last_decision(now["attemptId"]) if now else None
    stage = "ended" if ended else {"paused_budget": "paused", "stopping": "stopping", "pending": "waiting"}.get(r["status"]) or (view.get("progress") or {}).get("stage", "waiting")
    progress = RunProgress(stage=stage, current_persona_id=now and now["personaId"], last_reason=(said or {}).get("input", {}).get("reason") or None, action_count=sum(a["actionCount"] for a in attempts),
                           personas=[_persona(p, len(snap["tasks"]), [a for a in attempts if a["personaId"] == p["id"]], ended) for p in snap["personas"]])
    reasons = list(r["stale_reasons"])
    if ended and tester.current_version(db.get_project(r["project_id"]) or {"mode": "", "id": ""}) != r["target_version"]:
        reasons.append({"code": "newer_version", "message": "之後有了新版本，這份報告測的是較早的版本"})
    return Run(demo=bool(snap.get("demo")), **{k: r[k] for k in ("id", "project_id", "status", "reason_code", "message", "device", "target_version", "persona_version", "plan_version", "budget_usd", "created_at", "started_at", "ended_at")},
               analysis=Analysis(**r["analysis"]), viewport=VIEWPORTS[r["device"]], stale=bool(reasons), stale_reasons=reasons, progress=progress, cost_usd=round(db.spent(r["project_id"], r["id"]), 6))


def need_run(pid: str, rid: str) -> dict:
    r = store.get_run(rid)
    if not r or r["project_id"] != pid:
        raise fail("not_found")
    return r


def _emit(rid: str) -> None:
    """通知前端。失敗只記錄：狀態已經存好，不可以因為通知失敗就讓一輪沒有人看著。"""
    try:
        if store.get_run(rid):
            _send(rid)
    except Exception:  # noqa: BLE001
        log.exception("這一輪的狀態沒有通知前端：%s", rid)


def _send(rid: str) -> None:
    r = public(store.get_run(rid))
    money = {"cost_usd": r.cost_usd, "budget_usd": r.budget_usd}
    events.emit(r.project_id, "run_progress", RunProgressEvent(run_id=rid, status=r.status, progress=r.progress, **money).model_dump())
    if r.status == "paused_budget":
        events.emit(r.project_id, "run_paused", RunPaused(run_id=rid, reason_code="budget_exceeded", **money).model_dump())
    if r.status in ENDED:
        events.emit(r.project_id, "run_finished", RunFinished(run_id=rid, result=r.status, reason_code=r.reason_code).model_dump())


# ---------------------------------------------------------------- 開始、停止、續跑
def default_budget() -> float:
    """每輪內測預設的花費上限：網頁開始前顯示並送出的就是它。接真金鑰的環境用 UXT_RUN_BUDGET_USD 調低。"""
    own = os.environ.get("UXT_RUN_BUDGET_USD")
    # 設錯就在這裡停下，不改用較高的預設值
    return RunCreate(persona_version=1, plan_version=1, **({"budget_usd": own} if own else {})).budget_usd


def start(p: dict, body: RunCreate) -> Run:
    pid = p["id"]
    budget_usd = body.budget_usd if "budget_usd" in body.model_fields_set else default_budget()
    people, plan = documents.read(pid, "personas"), documents.read(pid, "plan")
    for sent, doc in ((body.persona_version, people), (body.plan_version, plan)):
        if sent != doc.version:
            raise fail("version_conflict", current_version=doc.version)
    documents.ready(pid, "personas")
    documents.ready(pid, "plan")
    if (plan.job.error or {}) and plan.job.error.code == "login_not_supported":
        raise fail("login_not_supported")
    now = tester.current_version(p)
    version = body.target_version or now
    if not now or not tester.testable(p, version):
        raise fail("prototype_not_ready")
    try:
        tester.available()
        rid = store.new_run_id()
        snap = {"personas": [x.model_dump(mode="json") for x in people.personas], "tasks": [x.model_dump(mode="json") for x in plan.tasks],
                "demo": not ai.get("decide")[1], "product": documents.product(p, version).model_dump(mode="json"), "request": _request(rid, p, version, body.device, people.personas, plan.tasks)}
    except tester.TesterError as e:
        raise fail(e.code if e.code in ("tester_unavailable", "upload_preview_missing") else "tester_unavailable", e.message) from None
    try:
        with _watching:
            r = store.create_run(pid, rid=rid, device=body.device, target_version=version, persona_version=people.version, plan_version=plan.version, budget_usd=budget_usd, snapshot=snap, progress={})
            _spawn(rid, "create")
    except store.Conflict as e:
        raise fail(e.code, **e.extra) from None
    _emit(rid)
    return public(r)


def retest(p: dict, budget_usd: Optional[float], target_version: Optional[int], device: str) -> Run:
    """用目前已確認的人設與計畫再測一輪。"""
    now = [max(1, (store.get_doc(p["id"], k) or {}).get("version", 0)) for k in ("personas", "plan")]
    documents.ready(p["id"], "personas")
    documents.ready(p["id"], "plan")
    return start(p, RunCreate(persona_version=now[0], plan_version=now[1], target_version=target_version, device=device, **({"budget_usd": budget_usd} if budget_usd else {})))


def stop(r: dict) -> Run:
    """重複按、或已經結束，都回目前狀態。"""
    rid = r["id"]
    if r["status"] == "paused_budget":
        if _end(rid, ("paused_budget",), status="stopped", reason_code="user_stopped", message=STOPPED):      # 暫停時已經拿到結果，不必等執行器
            threading.Thread(target=_quietly, args=("POST", f"/internal/runs/{rid}/stop"), daemon=True).start()
    elif store.move_run(rid, ("pending", "running"), status="stopping"):
        _emit(rid)
    with _watching:                     # 看著它的執行緒不在了，就重開一個，不然會一直停在停止中、佔著名額
        if store.get_run(rid)["status"] in store.ACTIVE and not any(t.name == f"run-{rid}" for t in threading.enumerate()):
            _spawn(rid, None)
    return public(store.get_run(rid))


def resume(r: dict, budget_usd: float) -> Run:
    spent = db.spent(r["project_id"], r["id"])
    if r["status"] != "paused_budget":
        raise fail("run_not_paused")
    p = db.get_project(r["project_id"])
    if not p or not tester.testable(p, r["target_version"]):      # 暫停期間退回前面的步驟，或正在改版
        raise fail("prototype_not_ready")
    if budget_usd <= spent:
        raise fail("budget_too_low", spent_usd=round(spent, 6))
    try:
        with _watching:
            moved = store.move_run(r["id"], ("paused_budget",), status="running", budget_usd=budget_usd, resumes=r["resumes"] + 1, reason_code=None, message=None)
            if moved:
                _spawn(r["id"], "resume")
    except store.Conflict as e:
        raise fail(e.code, **e.extra) from None
    if not moved:                       # 連按兩次，或同時按了停止
        raise fail("run_not_paused")
    _emit(r["id"])
    return public(moved)


def _quietly(method: str, path: str) -> bool:
    try:
        tester.call(method, path)
        return True
    except tester.TesterError as e:
        log.warning("執行器沒有完成 %s：%s", path, e.code)
        return False


# ---------------------------------------------------------------- 看著一輪跑完
_watching = threading.Lock()                # 改狀態與開執行緒之間，不可以被「停止」插隊


def _spawn(rid: str, first: Optional[str]) -> None:
    threading.Thread(target=_watch, args=(rid, first), daemon=True, name=f"run-{rid}").start()


def refresh(rid: str) -> Optional[dict]:
    """向執行器拿最新狀態存起來。只更新進度，不改這一輪的狀態。"""
    try:
        view = tester.call("GET", f"/internal/runs/{rid}")
    except tester.TesterError:
        return None
    return store.move_run(rid, store.ACTIVE, progress={"view": view})


def _fail(rid: str, code: str, message: str) -> None:
    _end(rid, store.UNFINISHED, status="failed", reason_code=code, message=message)


ADMIT_SECONDS = 30.0                                  # 遠小於登記的有效時間


def _admit(r: dict) -> None:
    """開放受測版本給內測埠。進行中定時呼叫：到期時間一直往後延，後端重啟後也會接上。"""
    try:
        url = ((r["snapshot"].get("request") or {}).get("target") or {}).get("startUrl")
        if url:
            test_grants.grant(r["id"], tester.preview_label(url))
    except Exception:  # noqa: BLE001      登記不了，執行器會開不到頁面；不可以讓看著這一輪的執行緒跟著停掉
        log.exception("內測埠的登記沒有寫入：%s", r["id"])


def _withdraw(rid: str) -> None:
    """不在跑了（結束、暫停、出錯）就收回。和續跑共用一把鎖：已經續跑的不可以被上一條執行緒收掉。"""
    try:
        with _watching:
            r = store.get_run(rid)
            if not r or r["status"] not in store.ACTIVE:
                test_grants.release(rid)
    except Exception:  # noqa: BLE001      收不掉也會自己到期
        log.exception("內測埠的登記沒有收回：%s", rid)


def _watch(rid: str, first: Optional[str]) -> None:
    try:
        _follow(rid, first)
    except Exception:  # noqa: BLE001      沒接住就會永遠停在執行中，還佔著整台機器唯一的一輪
        log.exception("這一輪出錯：%s", rid)
        try:
            _quietly("POST", f"/internal/runs/{rid}/stop")
        finally:
            _give_up(rid)
    finally:
        _withdraw(rid)


def _follow(rid: str, first: Optional[str]) -> None:
    r = store.get_run(rid)
    admitted_at = time.monotonic()                  # 從登記的時候算起：執行器收下這一輪可能就要兩分鐘
    _admit(r)                                       # 一定要在叫執行器開始之前
    try:
        if first == "create":
            tester.call("POST", "/internal/runs", r["snapshot"]["request"])
        elif first == "resume":
            tester.call("POST", f"/internal/runs/{rid}/resume")
    except tester.TesterError as e:
        if first == "resume" and e.code != "not_found":      # 沒有接上：退回暫停，可以再按一次
            if store.move_run(rid, ("pending", "running", "stopping"), status="paused_budget", reason_code="budget_exceeded", message=e.message):
                _emit(rid)
            return
        return _fail(rid, *(INTERRUPTED.values() if e.code == "not_found" else (e.code, e.message)))
    told_stop, stop_since, seen_at, sent_at, sent = False, None, time.monotonic(), 0.0, None
    while True:
        # 放在讀狀態之前：放在讀與判斷之間，這段時間按的停止會晚一圈才看到
        if time.monotonic() - admitted_at >= ADMIT_SECONDS:
            admitted_at = time.monotonic()
            _admit(r)
        r = store.get_run(rid)
        if not r or r["status"] not in store.ACTIVE:
            return
        p = db.get_project(r["project_id"])
        if r["status"] != "stopping" and (not p or lifecycle.is_closed(p)):      # 測到一半結案：停下，不再花錢
            r = store.move_run(rid, ("pending", "running"), status="stopping") or r
        if r["status"] == "stopping" and stop_since is None:
            stop_since = time.monotonic()
        if r["status"] == "stopping" and not told_stop:
            told_stop = _quietly("POST", f"/internal/runs/{rid}/stop")      # 沒送到就下一次再送
        try:
            view = tester.call("GET", f"/internal/runs/{rid}")
            seen_at = time.monotonic()
        except tester.TesterError as e:
            if e.code == "not_found":
                return _fail(rid, *INTERRUPTED.values())
            if time.monotonic() - seen_at > OFFLINE_SECONDS:
                return _fail(rid, "tester_unavailable", "內測執行器超過一分鐘沒有回應，這一輪已停止")
            time.sleep(POLL_SECONDS)
            continue
        if view["status"] in ("paused", *ENDED):
            return _settle(rid, view)
        if stop_since is not None and time.monotonic() - stop_since > STOP_SECONDS:      # 執行器一直說還在跑：不等了，不可以永遠佔著唯一的名額
            log.warning("執行器沒有在時限內停下：%s", rid)
            _end(rid, store.ACTIVE, status="stopped", reason_code="user_stopped", message=STOPPED_LATE, progress={"view": view}, started_at=r["started_at"] or view["startedAt"])
            return                          # 執行器還說在跑，就不會交出結果，所以不去收
        moved = store.move_run(rid, store.ACTIVE, progress={"view": view}, started_at=r["started_at"] or view["startedAt"])
        if moved and moved["status"] == "pending" and view["status"] == "running":
            store.move_run(rid, ("pending",), status="running")
        now = time.monotonic()
        if view != sent and now - sent_at >= EMIT_SECONDS:
            _emit(rid)
            sent, sent_at = view, now
        time.sleep(POLL_SECONDS)


def _result(rid: str) -> tuple[Optional[dict], Optional[tuple[str, str]]]:
    """（結果, 拿不到的原因）。"""
    why = None
    for wait in (0, 1, 3):
        time.sleep(wait)
        try:
            return tester.call("GET", f"/internal/runs/{rid}/result"), None
        except tester.TesterError as e:
            log.warning("拿不到這一輪的結果 %s：%s", rid, e.code)
            why = (e.code, e.message)
            if e.code == "result_too_large":      # 再試也一樣大
                break
    return None, why


def _most_shots(r: dict) -> int:
    """這一輪最多可能有幾張截圖：每次嘗試的畫面數（同 agent_steps 的檢查）加準備動作；續跑一次，停下的那位人設全部重來。"""
    q = r["snapshot"]["request"]
    one = sum(2 * agent_steps.max_turns(t, q["limits"]) + 2 + q["limits"]["maxPreparationActions"] for t in q["tasks"])
    return one * (len(q["personas"]) + r["resumes"])


def _settle(rid: str, view: dict) -> None:
    """執行器說暫停或結束了：先拿結果，再改狀態，前端看到結束時報告一定拿得到。"""
    result, missing = _result(rid)
    keep = {"progress": {"view": view}, "started_at": view["startedAt"], **({"result": result} if result else {})}      # 拿不到時留著暫停前的結果
    r = store.get_run(rid)
    shots.collect(r["project_id"], rid, result or {}, _most_shots(r))
    if view["status"] == "paused":
        if store.move_run(rid, ("pending", "running"), status="paused_budget", reason_code="budget_exceeded", message=PAUSED_JUDGING if budget.judging_spent(store.get_run(rid)["project_id"], rid) else PAUSED, **keep):
            _forget(rid)                     # 停下的人設會從頭重跑，舊對話用不到
            return _emit(rid)
        view = {**view, "status": "stopped"}      # 暫停的同時按了停止
        _quietly("POST", f"/internal/runs/{rid}/stop")
    error = view.get("error") or {}
    code, message = {"stopped": ("user_stopped", STOPPED), "failed": (error.get("code") or "internal_error", error.get("message") or "測試程式發生問題，請再試一次")}.get(view["status"], (None, None))
    if missing and view["status"] == "completed":      # 測完了卻沒有報告，不可以說成功
        view, (code, message) = {**view, "status": "failed"}, missing
    _end(rid, store.ACTIVE, status=view["status"], reason_code=code, message=message, ended_at=view.get("endedAt") or db.now(), **keep)


def _forget(rid: str) -> None:
    """清掉對話副本。清不掉只記錄，不可以讓已經暫停或結束的一輪變成失敗。"""
    try:
        agent_steps.forget(rid)
    except Exception:  # noqa: BLE001
        log.exception("這一輪的對話副本沒有清掉：%s", rid)


def _give_up(rid: str) -> None:
    """一定要寫進去才離開：狀態沒改，名額會佔到後端重啟。"""
    said = {"status": "failed", "reason_code": "internal_error", "message": "系統發生問題，這一輪已停止。已完成的部分仍可查看"}
    while True:
        try:
            if store.get_run(rid):
                _end(rid, store.UNFINISHED, **said)
            return
        except Exception:  # noqa: BLE001
            log.exception("這一輪的結束狀態沒有寫入：%s", rid)
        try:                                    # 可能是結果本身有問題：只改狀態
            store.move_run(rid, store.UNFINISHED, ended_at=db.now(), analysis={"status": "not_started", "message": "這一輪出錯，問題還沒整理"}, **said)
            return _emit(rid)
        except Exception:  # noqa: BLE001
            log.exception("這一輪的結束狀態沒有寫入，稍後再試：%s", rid)
        time.sleep(POLL_SECONDS)


def _end(rid: str, frm: tuple[str, ...], **fields) -> bool:
    """結束和「開始整理問題」同一次寫入，畫面不會先看到結束、又看到還沒整理。"""
    r = {**store.get_run(rid), **fields}
    p = db.get_project(r["project_id"])
    state = _todo(r) if p and not lifecycle.is_closed(p) else r["analysis"]      # 結案後不再花錢
    done = store.move_run(rid, frm, **{"ended_at": db.now(), "analysis": state, **fields})
    if not done:
        return False
    _forget(rid)
    if state["status"] == "running":
        _spawn_analysis(done)
    _emit(rid)
    return True


# ---------------------------------------------------------------- 整理問題：失敗或到上限都不影響測試結果，可以單獨重做
_claim = threading.Lock()


def tested(r: dict) -> dict:
    """這一輪算數的紀錄：去掉續跑前的舊嘗試，和它們的操作、截圖。"""
    result = r["result"] or {}
    attempts = latest(result.get("attempts", []))
    ids = {a["attemptId"] for a in attempts}
    return {"attempts": attempts, **{k: [x for x in result.get(k, []) if x["attemptId"] in ids] for k in ("actions", "evidence")}, "chart": result.get("chart")}


def _todo(r: dict) -> dict:
    if any(a["scheduleStatus"] == "finished" for a in tested(r)["attempts"]):
        return {"status": "running", "message": None}
    return {"status": "not_started", "message": "沒有完成的任務可以整理"}


def _spawn_analysis(r: dict) -> None:
    threading.Thread(target=_analyze, args=(r,), daemon=True, name=f"analyze-{r['id']}").start()


def analyze(r: dict, budget_usd: Optional[float] = None) -> Run:
    rid = r["id"]
    if r["status"] not in ENDED:
        raise fail("run_not_finished")
    spent = db.spent(r["project_id"], rid)
    if budget_usd is not None and budget_usd <= spent:
        raise fail("budget_too_low", spent_usd=round(spent, 6))
    with _claim:
        if store.get_run(rid)["analysis"]["status"] == "running":
            return public(store.get_run(rid))
        state = _todo(r)
        r = store.move_run(rid, ENDED, analysis=state, budget_usd=budget_usd or r["budget_usd"])
    if state["status"] == "running":
        _spawn_analysis(r)
    return public(r)


def _analyze(r: dict) -> None:
    rid, snap = r["id"], r["snapshot"]
    try:
        seen = tested(r)
        own = {e["evidenceId"] for e in seen["evidence"]}
        out = runner.within(ANALYZE_SECONDS, ai.call, "analyze", r["project_id"], ai.AnalyzeIn(
            product=ai.Product(**snap["product"]), personas=PersonaSet(version=1, status="draft", personas=snap["personas"]).personas, tasks=TestPlan(version=1, status="draft", tasks=snap["tasks"]).tasks,
            attempts=seen["attempts"], actions=seen["actions"], evidence=seen["evidence"], device=r["device"],
            load_image=lambda eid: ai.Image(id=eid, data=png) if eid in own and (png := shots.read(r["project_id"], rid, eid)) else None,
            preview_ai=ai.PreviewAi(off=snap["product"]["source"] == "prototype", calls=test_grants.ai_calls(rid))), rid)      # 內測埠一律回「沒開」；上傳的網站沒有這三條路徑
        store.move_run(rid, ENDED, report={"analysis": out.analysis, "prompt_version": out.prompt_version}, analysis={"status": "completed", "message": out.message or None, "models_used": out.models})
    except Exception as e:  # noqa: BLE001
        documents.log_failure("整理問題失敗", rid)
        status, error = documents.explain(e)
        message = "這一輪的花費到達上限，問題還沒整理。調高上限後可以只重做整理" if status == "paused_budget" else error["message"]
        store.move_run(rid, ENDED, analysis={"status": status, "message": message})
    _emit(rid)


def full_report(r: dict) -> Report:
    if r["status"] not in ENDED:
        raise fail("run_not_finished")
    pid, snap = r["project_id"], r["snapshot"]
    seen = {"runId": r["id"], **tested(r)}
    if seen["chart"] is None:                          # 執行器沒有交出結果：只有空的報告
        seen["chart"] = {"metric": "agent_click_density", "filter": {"personaIds": [], "taskIds": []}, "groups": [], "totals": {"clickCount": 0, "personaCount": 0, "taskCount": 0}}
    return report.build(public(r), seen, (r["report"] or {}).get("analysis"), task_names={t["id"]: t["name"] for t in snap["tasks"]}, path_prefix=snap["request"]["target"]["pathPrefix"],
                        models_used=store.models_used(r["id"]), stored=shots.stored(pid, r["id"], seen), preview_ai_called=bool(test_grants.ai_calls(r["id"])) or (snap["product"]["source"] == "prototype" and trial_notes.uses_ai(pid, r["target_version"])))


# ---------------------------------------------------------------- 重啟後核對
def after_restart() -> None:
    """還沒結束的輪逐一向執行器核對；查無此輪就標成失敗。不擋啟動。"""
    for r in store.list_runs():
        if r["status"] in store.ACTIVE:
            _spawn(r["id"], None)
        elif r["status"] == "paused_budget":
            threading.Thread(target=_still_there, args=(r["id"],), daemon=True).start()
        elif r["analysis"]["status"] == "running":
            store.move_run(r["id"], ENDED, analysis={"status": "failed", "message": "後端重新啟動，整理到一半中斷了，請再按一次"})


def _still_there(rid: str) -> None:
    try:
        tester.call("GET", f"/internal/runs/{rid}")
    except tester.TesterError as e:
        if e.code == "not_found":
            _fail(rid, *INTERRUPTED.values())
