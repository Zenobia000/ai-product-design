"""假的內測執行器：在程式裡照契約 §3 回答，讓整個流程不必開瀏覽器就能走完。只在沒有接執行器、而且 AI 也是假的時候使用。

它真的會呼叫 decide 與 judge，所以花費、暫停、停止與續跑走的是同一條路。每位人設各點一下；第二位會放棄，才有問題可以整理。
"""
from __future__ import annotations

import base64
import hashlib
import io
import threading
import zipfile
from typing import Any, Optional

from .. import db
from . import agent_steps, stubs

STEP_DELAY = 0.05
TEXT = "圖書館預約網站\n預約座位"
_runs: dict[str, "_Run"] = {}
_lock = threading.Lock()


class NotFound(LookupError):
    pass


class _Run:
    def __init__(self, req: dict) -> None:
        self.req, self.status, self.pause, self.stop = req, "pending", None, threading.Event()
        self.attempts: list[dict] = []
        self.actions: list[dict] = []
        self.evidence: list[dict] = []
        self.at, self.ended = db.now(), None
        self._plan(req["personas"])
        self.go()

    def go(self) -> None:
        self.status, self.pause = "running", None
        threading.Thread(target=self._work, daemon=True).start()

    def _plan(self, personas: list[dict]) -> None:
        for p in personas:
            for t in self.req["tasks"]:
                n = len(self.attempts) + 1
                self.attempts.append({
                    "schemaVersion": "1.2.0", "attemptId": f"att_{self.req['runId'][4:]}-{n}", "runId": self.req["runId"], "personaId": p["personaId"], "taskId": t["taskId"], "order": n, "scheduleStatus": "pending",
                    "scheduleReason": None, "stopReason": None, "judgmentStatus": "not_judged", "judgment": None, "deadEndCount": 0, "previewLimits": [], "outcome": None, "outcomeReason": None, "outcomeMessage": None,
                    "reviewReasons": [], "personaReport": None, "startConditionCheck": {"status": "met", "message": "起始頁已開啟。", "unverified": [], "evidenceIds": []}, "actionCount": 0, "preparationActionCount": 0,
                    "modelTurnCount": 0, "modelRetryCount": 0, "startedAt": None, "endedAt": None, "blockedConnections": []})

    def _end(self, status: str, rest: str) -> None:
        for a in self.attempts:
            if a["scheduleStatus"] in ("pending", "running"):
                a.update(scheduleStatus="interrupted" if a["scheduleStatus"] == "running" else "not_run", scheduleReason=rest)
        self.status, self.ended = status, db.now()

    def _work(self) -> None:
        try:
            for a in self.attempts:
                if a["scheduleStatus"] == "pending":
                    self._attempt(a)
            self._end("completed", "user_stopped")
        except agent_steps.StepError as e:
            now = next(a for a in self.attempts if a["scheduleStatus"] == "running")
            if e.code == "budget_exceeded" and not self.stop.is_set():
                now.update(scheduleStatus="interrupted", scheduleReason="budget_paused", endedAt=db.now())
                self.pause, self.status = {"reason": "budget_exceeded", "personaId": now["personaId"], "pausedAt": db.now()}, "paused"
            elif e.code in ("run_not_active", "budget_exceeded"):
                self._end("stopped", "user_stopped")
            else:
                self.error = {"code": e.code, "message": "測試程式發生問題，請再試一次"}
                self._end("failed", "run_failed")

    def _attempt(self, a: dict) -> None:
        rid, first = self.req["runId"], self.req["personas"]
        p, t = next(x for x in first if x["personaId"] == a["personaId"]), next(x for x in self.req["tasks"] if x["taskId"] == a["taskId"])
        a.update(scheduleStatus="running", startedAt=db.now())
        ids = {"runId": rid, "attemptId": a["attemptId"]}
        body: dict[str, Any] = {"input": {
            "persona_profile": {k: p[k] for k in ("name", "goal", "productFamiliarity", "operationExperience", "explorationPatience")}, "strategy_rules": [p["strategySummary"]], "task_goal": t["goal"],
            "available_data": t["availableData"], "allowed_scope": t["allowedScope"]["description"], "stop_boundaries": [b["description"] for b in t["stopBoundaries"]]}}
        shot, turn, call = self._shot(a), 0, {}
        while call.get("name") != "finish_task":
            if self.stop.wait(STEP_DELAY):
                raise agent_steps.StepError("run_not_active")
            turn += 1
            reply = agent_steps.decide(agent_steps.DecideBody.model_validate({**ids, "turn": turn, **body}))
            call, a["modelTurnCount"] = reply["toolCall"], a["modelTurnCount"] + reply["modelTurns"]
            body = {"toolResult": {"ok": True, "actionStatus": "succeeded", "errorCode": None, "message": "", "visibleChange": False}, "screenshot": self._image()}
        self._click(a, shot, call["input"].get("reason"))
        if first.index(p) == 1:
            end = {"stopReason": "persona_gave_up", "outcome": "not_completed", "outcomeReason": "persona_gave_up", "outcomeMessage": "人設依耐心設定放棄"}
        else:
            r = agent_steps.judge(agent_steps.JudgeBody.model_validate({**ids, "round": 1, "screenshots": [{"evidenceId": shot, "image": self._image()}], "input": {
                "task_goal": t["goal"], "start_conditions": {"status": "met", "message": "", "unverified": []}, "success_criteria": [{k: c[k] for k in ("criterionId", "description")} for c in t["successCriteria"]],
                "executor_stop_reason": "persona_ended", "executor_errors": [], "action_log": [], "evidence": [{"evidenceId": shot, "visibleText": TEXT}]}}))
            met = all(c["verdict"] == "met" for c in r["judgment"]["criteria"])
            a.update(judgmentStatus="judged", judgment={**r["judgment"], "criteria": [{**c, "judgedBy": "model"} for c in r["judgment"]["criteria"]]})
            end = {"stopReason": "persona_claimed_completed", "outcome": "completed" if met else "not_completed", "outcomeReason": "success_criteria_met" if met else "success_unverified",
                   "outcomeMessage": "所有成功條件都有畫面證據" if met else "畫面上看不出是否完成"}
        a.update(end, scheduleStatus="finished", endedAt=db.now())

    def _image(self) -> dict:
        raw = self.png()
        return {"mediaType": "image/png", "sha256": hashlib.sha256(raw).hexdigest(), "data": base64.b64encode(raw).decode()}

    def png(self) -> bytes:
        v = self.req["viewport"]
        return stubs.png(v["width"], v["height"])

    def _shot(self, a: dict) -> str:
        v, eid, raw = self.req["viewport"], f"evd_{self.req['runId'][4:]}-{len(self.evidence) + 1}", self.png()
        same = hashlib.sha256(f"{self.req['target']['startUrl']}{v}".encode()).hexdigest()
        self.evidence.append({
            "schemaVersion": "1.2.0", "evidenceId": eid, "runId": a["runId"], "personaId": a["personaId"], "taskId": a["taskId"], "attemptId": a["attemptId"], "phase": "task", "kind": "screenshot", "capturedAt": db.now(),
            "pageTitle": "圖書館預約網站", "resourcePath": f"evidence/{eid}.png", "mediaType": "image/png", "sha256": hashlib.sha256(raw).hexdigest(), "byteLength": len(raw), "image": {"width": v["width"], "height": v["height"]},
            "viewport": v, "scroll": {"x": 0, "y": 0}, "url": self.req["target"]["startUrl"], "state": {"pageKey": self.req["target"]["startUrl"], "openLayers": [], "layoutSha256": same}, "stateKeySha256": same,
            "progressSha256": same, "screenGroupId": "sgr_" + same[:16], "visibleText": TEXT, "visibleTextTruncated": False, "canScroll": {"up": False, "down": False, "left": False, "right": False},
            "noiseRegionCount": 0, "maskedRegionCount": 0})
        a["startConditionCheck"]["evidenceIds"] = [eid]
        return eid

    def _click(self, a: dict, eid: str, reason: Optional[str]) -> None:
        v, now, url = self.req["viewport"], db.now(), self.req["target"]["startUrl"]
        a["actionCount"] = 1
        self.actions.append({
            "schemaVersion": "1.2.0", "actionId": f"act_{self.req['runId'][4:]}-{len(self.actions) + 1}", "runId": a["runId"], "personaId": a["personaId"], "taskId": a["taskId"], "attemptId": a["attemptId"], "phase": "task",
            "sequence": 1, "modelTurn": 1, "kind": "click", "target": {"elementId": "e1", "role": "link", "label": "預約座位", "region": "navigation", "box": {"x": 100, "y": 220, "width": 120, "height": 40}},
            "modelReason": reason or "先點看起來相關的連結", "params": {"targeting": "element", "requestedPoint": None, "clickCount": 1}, "status": "succeeded", "dispatched": True, "settled": True, "stateChanged": False,
            "progressResult": "no_progress", "sameActionKey": hashlib.sha256(eid.encode()).hexdigest(), "noProgressStreak": 1, "url": url, "urlAfter": url, "beforeEvidenceId": eid, "afterEvidenceId": eid,
            "click": {"point": {"x": 160, "y": 240}, "clickCount": 1, "viewport": v, "scroll": {"x": 0, "y": 0}, "image": {"width": v["width"], "height": v["height"]}, "screenGroupId": self.evidence[-1]["screenGroupId"]},
            "error": None, "startedAt": now, "endedAt": now})

    error: Optional[dict] = None

    def view(self) -> dict:
        now = next((a for a in self.attempts if a["scheduleStatus"] == "running"), None)
        return {"runId": self.req["runId"], "status": self.status, "stopReason": "user_stopped" if self.status == "stopped" else None, "error": self.error, "pause": self.pause, "attempts": [dict(a) for a in self.attempts], "startedAt": self.at,
                "endedAt": self.ended, "progress": {"stage": "executing_task" if now else "ended" if self.ended else "waiting", "currentAttemptId": now and now["attemptId"], "currentActionCount": now and now["actionCount"],
                                                    "currentMaxActions": 30 if now else None, "counts": {s: sum(a["scheduleStatus"] == s for a in self.attempts) for s in ("pending", "running", "finished", "interrupted", "not_run")}}}

    def result(self) -> dict:
        from .runs import latest
        ids = {a["attemptId"] for a in latest(self.attempts)}
        clicks, shots = [x for x in self.actions if x["attemptId"] in ids], [e for e in self.evidence if e["attemptId"] in ids]
        who, what = list(dict.fromkeys(x["personaId"] for x in clicks)), list(dict.fromkeys(x["taskId"] for x in clicks))
        group = [{"screenGroupId": e["screenGroupId"], "pageKey": e["state"]["pageKey"], "pageTitle": e["pageTitle"], "openLayers": [], "viewport": e["viewport"], "scroll": e["scroll"], "representativeEvidenceId": e["evidenceId"],
                  "clickActionIds": [x["actionId"] for x in clicks], "clickCount": len(clicks), "personaIds": who, "taskIds": what} for e in shots[:1]]
        return {"runId": self.req["runId"], "attempts": [dict(a) for a in self.attempts], "actions": list(self.actions), "evidence": list(self.evidence),
                "chart": {"metric": "agent_click_density", "filter": {"personaIds": who, "taskIds": what}, "groups": group, "totals": {"clickCount": len(clicks), "personaCount": len(who), "taskCount": len(what)}}}

    def resume(self) -> None:
        """從停下的那位人設的第一個任務重跑；還沒跑的照原順序排在後面。"""
        if self.status != "paused":
            return
        who = self.pause["personaId"]
        people = self.req["personas"]
        waiting = people[[p["personaId"] for p in people].index(who):]
        self.attempts = [a for a in self.attempts if a["scheduleStatus"] != "pending"]
        self._plan(waiting)
        self.go()


def _apply(body: dict) -> dict:
    """照順序套用；找不到原文就是沒過。不開瀏覽器，前後對照圖是示意。"""
    files = {}
    with zipfile.ZipFile(io.BytesIO(base64.b64decode(body["archive"]))) as z:
        files = {n: z.read(n) for n in z.namelist()}
    for e in body["edits"]:
        text = files.get(e["path"], b"").decode()
        if text.count(e["oldText"]) != 1:
            return {"status": "failed", "archive": None, "files": [], "comparisons": [], "omittedPages": [],
                    "checks": [{"name": "within_scope", "status": "failed", "message": f"「{e['planItemId']}」找不到要改的內容"}]}
        files[e["path"]] = text.replace(e["oldText"], e["newText"]).encode()
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for n, b in files.items():
            z.writestr(n, b)
    png = stubs.png(1280, 800)
    shot = {"mediaType": "image/png", "sha256": hashlib.sha256(png).hexdigest(), "data": base64.b64encode(png).decode()}
    return {"status": "ready", "archive": base64.b64encode(out.getvalue()).decode(), "files": [], "omittedPages": [], "checks": [{"name": "syntax", "status": "passed", "message": "可以開啟"}],
            "comparisons": [{"pagePath": body["entryHtml"], "role": "entry", "visualChange": "changed", "before": shot, "after": shot}]}


def call(method: str, path: str, body: Optional[dict] = None) -> Any:
    parts = path.strip("/").split("/")[1:]          # internal/ 之後
    if parts == ["runs"]:
        with _lock:
            r = _runs.get(body["runId"]) or _runs.setdefault(body["runId"], _Run(body))
        return r.view()
    if parts == ["files", "inspect"]:
        return {"support": {"status": "supported", "reasons": []}}
    if parts == ["files", "apply"]:
        return _apply(body)
    r = _runs.get(parts[1]) if len(parts) > 1 and parts[0] == "runs" else None
    if not r:
        raise NotFound(path)
    if parts[2:] == ["stop"]:
        r.stop.set()
        if r.status == "paused":
            r._end("stopped", "user_stopped")
    elif parts[2:] == ["resume"]:
        r.resume()
    elif parts[2:] == ["result"]:
        return r.result()
    elif parts[-1] == "image":
        return r.png()
    return r.view()
