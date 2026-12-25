"""tester → backend 的兩個端點：決定下一步、判定結果（契約 §3.2、§3.3）。

這是另一個 app、另一個埠，不掛在公開 API 上：執行器會開別人寫的網頁，要假設它的 token 可能外流。
規則：執行器說的話只當成請求，能不能花錢由這裡的紀錄決定：人設、任務與成功條件要和開始時的快照相同，次數與花費都有上限。
同一次請求只問一次模型；答案先寫進資料庫才回覆；這一輪停止後，還在路上的答案丟棄，但照樣記帳。
"""
from __future__ import annotations

import base64
import hmac
import logging
import os
import shutil
import socket
import threading
import traceback
from pathlib import Path
from typing import Any, Literal, Optional

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, model_validator

from .. import budget, db, lifecycle, runner
from . import ai, store

log = logging.getLogger(__name__)
STEP_SECONDS, MAX_TEXT = 300, 20_000      # 一個畫面的可見文字上限，同 observation.schema.json
STATUS = {"unauthorized": 401, "validation_failed": 422, "not_found": 404, "run_not_active": 409, "turn_conflict": 409, "turn_out_of_order": 409,
          "budget_exceeded": 402, "storage_failed": 500, "internal_error": 500}      # 其餘 model_* 是 502
# common/llm.py 的 error_kind → 內部錯誤碼
KINDS = {"budget": "budget_exceeded", "budget_unknown": "storage_failed", "rate_limit": "model_unavailable", "unavailable": "model_unavailable", "connection": "model_unavailable", "timeout": "model_timeout", "refused": "model_refused",
         "auth": "model_auth_failed", "context": "model_context_exceeded", "billing": "model_quota_exceeded", "quota": "model_quota_exceeded", "spend_limit": "model_quota_exceeded",
         "truncated": "model_output_invalid", "llm": "model_output_invalid"}


class StepError(RuntimeError):
    def __init__(self, code: str, message: str = "", retryable: bool = False, **extra: int) -> None:
        super().__init__(code)
        self.code, self.message, self.retryable, self.extra = code, message or code, retryable, extra


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Shot(Strict):
    mediaType: Literal["image/png"]
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    data: str = Field(min_length=1, max_length=14_000_000)


class PersonaProfile(Strict):
    name: str
    goal: str
    productFamiliarity: Literal["low", "medium", "high"]
    operationExperience: Literal["low", "medium", "high"]
    explorationPatience: Literal["low", "medium", "high"]


class DecideInput(Strict):
    """只有這六項：成功條件、次數上限、網址與停止標籤都不可以給扮演人設的模型。"""
    persona_profile: PersonaProfile
    strategy_rules: list[str]
    task_goal: str
    available_data: list[str]
    allowed_scope: str
    stop_boundaries: list[str]


Id = Field(pattern=r"^[a-z]{3}_[A-Za-z0-9-]{1,40}$")


class DecideBody(Strict):
    runId: str = Id
    attemptId: str = Id
    turn: int = Field(ge=1)
    input: Optional[DecideInput] = None
    toolResult: Optional[dict] = None
    screenshot: Optional[Shot] = None

    @model_validator(mode="after")
    def _parts(self):
        sent = self.model_fields_set & {"input", "toolResult", "screenshot"}
        if sent != ({"input"} if self.turn == 1 else {"toolResult", "screenshot"}) or (self.input if self.turn == 1 else self.toolResult) is None:
            raise ValueError("第 1 次只帶 input，之後只帶 toolResult 與 screenshot")
        return self


class JudgeInput(Strict):
    task_goal: str
    start_conditions: dict
    success_criteria: list[dict]            # 空的＝沒有要看畫面判斷的條件，只問有沒有被擋住
    executor_stop_reason: str
    executor_errors: list[dict]
    action_log: list[dict]
    evidence: list[dict]


class JudgeShot(Strict):
    evidenceId: str = Id
    image: Shot


class JudgeBody(Strict):
    runId: str = Id
    attemptId: str = Id
    round: Literal[1, 2]
    input: Optional[JudgeInput] = None
    screenshots: Optional[list[JudgeShot]] = Field(None, min_length=1, max_length=4)
    problems: Optional[list[str]] = Field(None, min_length=1, max_length=20)

    @model_validator(mode="after")
    def _parts(self):
        sent = {k for k in ("input", "screenshots", "problems") if getattr(self, k) is not None}
        if sent != ({"input", "screenshots"} if self.round == 1 else {"problems"}):
            raise ValueError("第 1 次帶 input 與 screenshots，第 2 次只帶 problems")
        return self


# ---------------------------------------------------------------- 截圖檔：對話歷史要用，判定完就刪
def _folder(run_id: str, attempt_id: Optional[str] = None) -> Path:
    base = Path(db.db_path()).resolve().parent / "agent_shots" / run_id
    return base / attempt_id if attempt_id else base


def _keep(run_id: str, attempt_id: str, name: str, shot: Shot) -> ai.Image:
    try:
        raw = base64.b64decode(shot.data, validate=True)
    except ValueError:
        raise StepError("validation_failed", "截圖不是 base64") from None
    f = _folder(run_id, attempt_id) / f"{name}.png"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(raw)
    return ai.Image(id=name, data=raw)


def _loader(run_id: str, attempt_id: str) -> ai.LoadImage:
    folder, known = _folder(run_id, attempt_id), {}

    def load(name: str) -> Optional[ai.Image]:
        known.update({} if known else {f.stem: f for f in folder.glob("*.png")})
        return ai.Image(id=name, data=known[name].read_bytes()) if name in known else None
    return load


def forget(run_id: str, attempt_ids: Optional[list[str]] = None) -> None:
    """刪掉對話與截圖副本，只留答案。attempt_ids 不給就是整輪。"""
    gone = set(attempt_ids or store.attempts_with_history(run_id))
    for a in gone:
        store.forget_history(a)
        shutil.rmtree(_folder(run_id, a), ignore_errors=True)
    if not attempt_ids:
        shutil.rmtree(_folder(run_id), ignore_errors=True)
        with _guard:
            for k in [k for k in _locks if k[0] in gone]:
                del _locks[k]


# ---------------------------------------------------------------- 核心：不分 HTTP 或程式內呼叫
_locks: dict[tuple, threading.Lock] = {}
_guard = threading.Lock()


def decide_input(persona: dict, task: dict) -> dict:
    """decide 第 1 次的六項輸入，由快照算出。執行器送來的要完全相同。"""
    from backend.agents.testing import contracts
    rules = []
    for f in contracts.catalog()["fields"]:
        v = persona["strategy"][f["field"]]
        rules.append(next(o["ruleText"] for o in f["options"] if o["value"] == v).replace("{n}", str(v)))
    return {"persona_profile": {k: persona[k] for k in PersonaProfile.model_fields}, "strategy_rules": rules, "task_goal": task["goal"], "available_data": task["availableData"],
            "allowed_scope": task["allowedScope"]["description"], "stop_boundaries": [b["description"] for b in task["stopBoundaries"]]}


def judge_criteria(task: dict) -> list[dict]:
    """要 AI 看畫面判斷的成功條件；其他的由執行器用程式核對。"""
    return [{k: c[k] for k in ("criterionId", "description")} for c in task["successCriteria"] if c["check"] == "semantic"]


def max_turns(task: dict, limits: dict) -> int:
    """一次嘗試最多問幾次，和執行器的回合上限同一個算法。同一回合重送不會多算。"""
    return task["maxActions"] * limits["modelTurnsPerAction"] + limits["extraModelTurns"]


def _check(body: DecideBody | JudgeBody, persona: dict, task: dict, limits: dict) -> None:
    """內容和次數都要符合這一輪開始時存下的快照。"""
    turns = max_turns(task, limits)
    if isinstance(body, DecideBody):
        if body.turn > turns:
            raise StepError("turn_out_of_order", f"這次嘗試最多問 {turns} 次")
        ok = body.input is None or body.input.model_dump(mode="json") == decide_input(persona, task)
    elif body.input is None:
        return
    else:
        i = body.input
        ok = (i.task_goal == task["goal"] and i.success_criteria == judge_criteria(task) and len(i.action_log) <= task["maxActions"] + 1 and len(i.executor_errors) <= task["maxActions"] + 2
              and len(i.evidence) <= 2 * turns + 2 and all(len(str(e.get("visibleText", ""))) <= MAX_TEXT for e in i.evidence))
    if not ok:
        raise StepError("validation_failed", "內容和這一輪開始時的人設或任務不同，或紀錄太多")


def _open(run_id: str, attempt_id: str) -> tuple[dict, dict, dict]:
    """這一輪還在跑、嘗試是快照裡的人設與任務，才可以花錢。回傳（這一輪, 人設, 任務）。"""
    from . import runs
    r = store.get_run(run_id)
    if not r:
        raise StepError("not_found", "沒有這一輪")
    p = db.get_project(r["project_id"])
    if not p:
        raise StepError("not_found", "沒有這個專案")
    if lifecycle.is_closed(p):                                # 不等輪詢把這一輪改成停止中
        raise StepError("run_not_active", "這個專案已經結案")
    if r["status"] == "paused_budget":
        raise StepError("budget_exceeded", "這一輪的花費已達上限")
    if r["status"] not in ("pending", "running"):
        raise StepError("run_not_active", "這一輪已經停止或結束")
    a = runs.attempt(r, attempt_id) or runs.attempt(runs.refresh(run_id) or r, attempt_id)
    request = r["snapshot"].get("request") or {}
    persona = next((x for x in request.get("personas", []) if a and x["personaId"] == a["personaId"]), None)
    task = next((x for x in request.get("tasks", []) if a and x["taskId"] == a["taskId"]), None)
    if not persona or not task or not store.bind_attempt(run_id, attempt_id, persona["personaId"], task["taskId"]):
        raise StepError("not_found", "這次嘗試不屬於這一輪")
    return r, persona, task


def _error(e: Exception) -> StepError:
    if isinstance(e, StepError):
        return e
    if isinstance(e, store.Conflict):
        return StepError(e.code)
    code = "budget_exceeded" if isinstance(e, budget.BudgetExceeded) else KINDS.get(getattr(e, "error_kind", None) or "", "internal_error")
    if code == "internal_error":
        from backend.agents.common import llm
        log.error("AI 步驟出錯\n%s", llm.mask("".join(traceback.format_exception(e)))[-llm.RAW_MAX:])
    used = {k: v for k, v in (("modelTurns", getattr(e, "turns", None)), ("retryCount", getattr(e, "retries", None))) if isinstance(v, int)}
    return StepError(code, retryable=code in ("model_unavailable", "model_timeout"), **used)


def _once(step: Literal["decide", "judge"], body: DecideBody | JudgeBody, n: int, ask) -> dict:
    """同一次請求只問一次：第二個相同的請求等第一個做完，拿同一個答案。失敗不存，重送會重問。"""
    sha, key = store.request_sha(body.model_dump(mode="json", exclude_unset=True)), (body.attemptId, step, n)
    try:
        r, persona, task = _open(body.runId, body.attemptId)      # 先檢查才建立鎖：亂編的編號不會佔記憶體
        _check(body, persona, task, r["snapshot"]["request"]["limits"])
        with _guard:
            lock = _locks.setdefault(key, threading.Lock())
        with lock:
            r, *_ = _open(body.runId, body.attemptId)
            old = store.answered(body.attemptId, step, n, sha)
            if old:
                return old["reply"]
            reply, keep, append, model = runner.within(STEP_SECONDS, ask, r)
            _open(body.runId, body.attemptId)                 # 等模型時被停止：丟棄答案，費用已經記了
            store.save_answer(body.runId, body.attemptId, step, n, sha, {"reply": reply, **keep}, append, model)
            return reply
    except Exception as e:  # noqa: BLE001
        raise _error(e) from e


def decide(body: DecideBody) -> dict:
    def ask(r: dict) -> tuple[dict, dict, list[dict], str]:
        history, model = store.history(body.attemptId)
        first = body.input.model_dump(mode="json") if body.turn == 1 else store.saved(body.attemptId, "decide", 1)["input"]
        shot = _keep(body.runId, body.attemptId, f"turn-{body.turn}", body.screenshot) if body.screenshot else None
        out = ai.call("decide", r["project_id"], ai.DecideIn(turn=body.turn, history=history, input=first, load_image=_loader(body.runId, body.attemptId),
                                                             tool_result=body.toolResult, screenshot=shot, model=model, device=r["device"]), body.runId, body.attemptId)
        return ({"toolCall": out.tool_call, "modelTurns": out.model_turns, "retryCount": out.retry_count},
                {"input": first} if body.turn == 1 else {}, out.append, out.model)
    return _once("decide", body, body.turn, ask)


def judge(body: JudgeBody) -> dict:
    def ask(r: dict) -> tuple[dict, dict, list[dict], str]:
        if body.round == 1:
            given, previous = body.input.model_dump(mode="json"), None
            shots = [_keep(body.runId, body.attemptId, s.evidenceId, s.image) for s in body.screenshots]
        else:
            before = store.saved(body.attemptId, "judge", 1)
            given, previous = before["input"], before["reply"]["judgment"]
            load = _loader(body.runId, body.attemptId)
            shots = [s for s in map(load, before["shots"]) if s]
        out = ai.call("judge", r["project_id"], ai.JudgeIn(round=body.round, input=given, screenshots=shots, previous=previous, problems=body.problems or []), body.runId, body.attemptId)
        return ({"judgment": out.judgment, "retryCount": out.retry_count}, {"input": given, "shots": [s.id for s in shots]} if body.round == 1 else {}, [], out.models[-1] if out.models else "")
    return _once("judge", body, body.round, ask)


# ---------------------------------------------------------------- HTTP
def tokens_ok() -> bool:
    a, b = os.environ.get("UXT_INTERNAL_TOKEN", ""), os.environ.get("UXT_BACKEND_TOKEN", "")
    if not ai.mocked() and any(t.startswith("link-test-only-") for t in (a, b)):      # scripts/link 的固定值是公開的
        return False
    return len(a) >= 32 and len(b) >= 32 and a != b


def _reply(e: StepError) -> JSONResponse:
    return JSONResponse({"error": {"code": e.code, "message": e.message, "retryable": e.retryable, **e.extra}}, STATUS.get(e.code, 502))


app = FastAPI(title="InsightDock agent steps", docs_url=None, redoc_url=None, openapi_url=None)


@app.middleware("http")
async def _auth(request: Request, call_next):
    """先於讀取內容與路由；帶 Origin 的一律是網頁送的，拒絕。"""
    want, got = os.environ.get("UXT_BACKEND_TOKEN", ""), request.headers.get("x-internal-token", "")
    if len(want) < 32 or "origin" in request.headers or not hmac.compare_digest(got.encode(), want.encode()):
        return _reply(StepError("unauthorized"))
    return await call_next(request)


@app.exception_handler(StepError)
def _failed(_: Request, e: StepError):
    return _reply(e)


@app.exception_handler(RequestValidationError)
def _invalid(_: Request, e: RequestValidationError):
    return _reply(StepError("validation_failed", "欄位不符：" + "、".join(sorted({".".join(map(str, x["loc"][1:])) or "內容" for x in e.errors()}))[:300]))


@app.post("/internal/agent-steps/decide")
def post_decide(body: DecideBody) -> dict[str, Any]:
    return decide(body)


@app.post("/internal/agent-steps/judge")
def post_judge(body: JudgeBody) -> dict[str, Any]:
    return judge(body)


def serve() -> Optional[Any]:
    """有接執行器時，在另一個埠提供上面兩個端點；回傳可以停止的伺服器。token 沒設好就拒絕啟動。"""
    if not os.environ.get("UXT_TESTER_URL"):
        return None
    if not tokens_ok():
        raise RuntimeError("UXT_INTERNAL_TOKEN 與 UXT_BACKEND_TOKEN 都要設定、至少 32 個字元，而且不可以相同；link-test-only- 開頭的測試值只能在 LLM_MOCK=1 時使用")
    import uvicorn
    host, port = os.environ.get("UXT_STEPS_BIND", "127.0.0.1"), int(os.environ.get("UXT_STEPS_PORT") or 8001)
    sock = socket.socket(socket.AF_INET6 if ":" in host else socket.AF_INET)
    try:                                        # 在這裡先佔住埠：交給背景執行緒才失敗的話，後端會照常啟動，但每一輪都不會動
        if os.name != "nt":
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind((host, port))
        sock.listen(128)
    except OSError as e:
        sock.close()
        raise RuntimeError(f"內測 AI 步驟要用的 {host}:{port} 不能使用，可能已被別的程式佔用：{e.strerror or e}") from None
    server = uvicorn.Server(uvicorn.Config(app, host=host, port=port, log_level="warning"))
    threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True, name="agent-steps").start()
    return server
