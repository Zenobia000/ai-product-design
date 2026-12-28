"""1→100 的保存層：有版本的文件、產生工作、內測的每一輪、AI 操作決定的防重送、改版紀錄。

只管保存與「同時只能有一個」的保證；規則（能不能開始、過期怎麼算）放在各自的服務裡。
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
from typing import Any, Literal, Optional

from .. import db

Kind = Literal["personas", "plan", "proposals", "closing_prd"]
ACTIVE = ("pending", "running", "stopping")          # 佔用瀏覽器的狀態；整台機器同時只能有一輪
UNFINISHED = (*ACTIVE, "paused_budget")

SCHEMA = f"""
CREATE TABLE IF NOT EXISTS docs(
  project_id TEXT NOT NULL, kind TEXT NOT NULL, version INTEGER NOT NULL, status TEXT NOT NULL,
  data TEXT NOT NULL, based_on TEXT NOT NULL, stale_reasons TEXT NOT NULL DEFAULT '[]',
  created_at TEXT NOT NULL, confirmed_at TEXT, PRIMARY KEY(project_id,kind,version));
CREATE TABLE IF NOT EXISTS jobs(
  project_id TEXT NOT NULL, kind TEXT NOT NULL, token TEXT NOT NULL, status TEXT NOT NULL,
  input TEXT NOT NULL, error TEXT, started_at TEXT NOT NULL, PRIMARY KEY(project_id,kind));
CREATE TABLE IF NOT EXISTS runs(
  id TEXT PRIMARY KEY, project_id TEXT NOT NULL, status TEXT NOT NULL, reason_code TEXT, message TEXT,
  analysis TEXT NOT NULL, device TEXT NOT NULL, target_version INTEGER NOT NULL, persona_version INTEGER NOT NULL,
  plan_version INTEGER NOT NULL, budget_usd REAL NOT NULL, snapshot TEXT NOT NULL, progress TEXT NOT NULL,
  result TEXT, report TEXT, stale_reasons TEXT NOT NULL DEFAULT '[]', created_at TEXT NOT NULL, started_at TEXT, ended_at TEXT, resumes INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS ix_runs_p ON runs(project_id,created_at);
CREATE UNIQUE INDEX IF NOT EXISTS ux_runs_active ON runs((1)) WHERE status IN {ACTIVE};
CREATE UNIQUE INDEX IF NOT EXISTS ux_runs_unfinished ON runs(project_id) WHERE status IN {UNFINISHED};
CREATE TABLE IF NOT EXISTS ai_turns(
  attempt_id TEXT NOT NULL, step TEXT NOT NULL, n INTEGER NOT NULL, run_id TEXT NOT NULL, request_sha TEXT NOT NULL,
  response TEXT NOT NULL, append TEXT NOT NULL DEFAULT '[]', model TEXT, created_at TEXT NOT NULL, PRIMARY KEY(attempt_id,step,n));
CREATE TABLE IF NOT EXISTS dropped_replies(          -- 模型回了、付了錢，但不能用的回覆：查原因用
  id INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL, attempt_id TEXT NOT NULL, step TEXT NOT NULL, n INTEGER NOT NULL,
  reason TEXT NOT NULL, stop_reason TEXT NOT NULL, tool_call INTEGER NOT NULL, excerpt TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS ix_dropped_r ON dropped_replies(run_id);
CREATE TABLE IF NOT EXISTS run_attempts(
  attempt_id TEXT PRIMARY KEY, run_id TEXT NOT NULL, persona_id TEXT NOT NULL, task_id TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS revisions(
  id TEXT PRIMARY KEY, project_id TEXT NOT NULL, proposal_version INTEGER NOT NULL, proposal_id TEXT NOT NULL, status TEXT NOT NULL,
  data TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS ix_revisions_p ON revisions(project_id,created_at);
CREATE UNIQUE INDEX IF NOT EXISTS ux_revisions_running ON revisions(project_id) WHERE status='running';
"""


class Conflict(RuntimeError):
    """版本舊了、已經有一個在跑、或同一次請求的內容不同。code 對應公開或內部的錯誤碼。"""

    def __init__(self, code: str, **extra: Any) -> None:
        super().__init__(code)
        self.code, self.extra = code, extra


def _load(r: Optional[sqlite3.Row], *cols: str) -> Optional[dict]:
    if r is None:
        return None
    d = dict(r)
    for k in cols:
        d[k] = json.loads(d[k]) if d[k] is not None else None
    return d


# ---------------------------------------------------------------- 有版本的文件
_DOC = ("data", "based_on", "stale_reasons")


def _latest(c: sqlite3.Connection, pid: str, kind: str) -> int:
    return c.execute("SELECT COALESCE(MAX(version),0) FROM docs WHERE project_id=? AND kind=?", (pid, kind)).fetchone()[0]


def _insert(c: sqlite3.Connection, pid: str, kind: str, status: str, data: dict, based_on: list[dict]) -> int:
    v = _latest(c, pid, kind) + 1
    c.execute("INSERT INTO docs(project_id,kind,version,status,data,based_on,created_at) VALUES(?,?,?,?,?,?,?)",
              (pid, kind, v, status, db._j(data), db._j(based_on), db.now()))
    return v


def get_doc(pid: str, kind: Kind, version: Optional[int] = None) -> Optional[dict]:
    with db.conn() as c:
        return _load(c.execute("SELECT * FROM docs WHERE project_id=? AND kind=? AND version=?", (pid, kind, version or _latest(c, pid, kind))).fetchone(), *_DOC)


def save_doc(pid: str, kind: Kind, base_version: int, status: str, data: dict, based_on: list[dict]) -> dict:
    """存成新的一版。base_version 不是最新版就拒絕，不會蓋掉別人的修改。"""
    with db.conn() as c:
        c.execute("BEGIN IMMEDIATE")
        now = _latest(c, pid, kind)
        if base_version != now:
            raise Conflict("version_conflict", current_version=now)
        _insert(c, pid, kind, status, data, based_on)
    return get_doc(pid, kind)


def confirm_doc(pid: str, kind: Kind, version: int, based_on: Optional[list[dict]] = None, changes: Optional[dict] = None) -> dict:
    """based_on：確認當下的上游。同一版再確認一次，表示看過、仍適用，所以跟著更新。"""
    with db.conn() as c:
        c.execute("BEGIN IMMEDIATE")
        now = _latest(c, pid, kind)
        if version != now or not now:
            raise Conflict("version_conflict", current_version=now)
        where = (pid, kind, version)
        c.execute("UPDATE docs SET status='confirmed',confirmed_at=COALESCE(confirmed_at,?) WHERE project_id=? AND kind=? AND version=?", (db.now(), *where))
        if based_on is not None:
            c.execute("UPDATE docs SET based_on=? WHERE project_id=? AND kind=? AND version=?", (db._j(based_on), *where))
        if changes:
            data = json.loads(c.execute("SELECT data FROM docs WHERE project_id=? AND kind=? AND version=?", where).fetchone()[0])
            c.execute("UPDATE docs SET data=? WHERE project_id=? AND kind=? AND version=?", (db._j({**data, **changes}), *where))
    return get_doc(pid, kind)


def _add_reason(c: sqlite3.Connection, table: str, where: str, args: tuple, reason: dict) -> int:
    n = 0
    for r in c.execute(f"SELECT rowid,stale_reasons FROM {table} WHERE {where}", args).fetchall():
        have = json.loads(r["stale_reasons"])
        if reason["code"] not in {x["code"] for x in have}:
            c.execute(f"UPDATE {table} SET stale_reasons=? WHERE rowid=?", (db._j([*have, reason]), r["rowid"]))
            n += 1
    return n


def mark_doc_stale(pid: str, kind: Kind, reason: dict) -> int:
    """只標示，不刪除。同一個原因不重複。回傳新標示了幾版。"""
    with db.conn() as c:
        c.execute("BEGIN IMMEDIATE")
        return _add_reason(c, "docs", "project_id=? AND kind=?", (pid, kind), reason)


def mark_runs_stale(pid: str, reason: dict) -> int:
    with db.conn() as c:
        c.execute("BEGIN IMMEDIATE")
        return _add_reason(c, "runs", "project_id=?", (pid,), reason)


def all_docs(pid: str, kind: Kind) -> list[dict]:
    """每一版，舊的在前。"""
    with db.conn() as c:
        return [_load(r, *_DOC) for r in c.execute("SELECT * FROM docs WHERE project_id=? AND kind=? ORDER BY version", (pid, kind)).fetchall()]


# ---------------------------------------------------------------- 產生工作：每種文件同時一個
def start_job(pid: str, kind: Kind, inp: dict) -> tuple[dict, bool]:
    """回傳（工作, 是不是新開的）。已經在跑就回同一個，不會多花一次錢。"""
    with db.conn() as c:
        c.execute("BEGIN IMMEDIATE")
        r = c.execute("SELECT * FROM jobs WHERE project_id=? AND kind=?", (pid, kind)).fetchone()
        new = not r or r["status"] != "running"
        if new:
            c.execute("INSERT OR REPLACE INTO jobs(project_id,kind,token,status,input,error,started_at) VALUES(?,?,?,?,?,NULL,?)",
                      (pid, kind, db.new_id("job"), "running", db._j(inp), db.now()))
        return _load(c.execute("SELECT * FROM jobs WHERE project_id=? AND kind=?", (pid, kind)).fetchone(), "input", "error"), new


def get_job(pid: str, kind: Kind) -> Optional[dict]:
    with db.conn() as c:
        return _load(c.execute("SELECT * FROM jobs WHERE project_id=? AND kind=?", (pid, kind)).fetchone(), "input", "error")


def paused_jobs(pid: str) -> list[str]:
    with db.conn() as c:
        return [r[0] for r in c.execute("SELECT kind FROM jobs WHERE project_id=? AND status='paused_budget'", (pid,))]


def finish_job(pid: str, kind: Kind, token: str, status: str, data: dict, based_on: list[dict]) -> Optional[dict]:
    """存成新的一版並結束工作，兩件事同一個交易。工作已被取代或專案已結案，就丟棄結果並回 None。"""
    with db.conn() as c:
        c.execute("BEGIN IMMEDIATE")
        closed = c.execute("SELECT 1 FROM projects WHERE id=? AND status='delivered'", (pid,)).fetchone()
        done = c.execute("UPDATE jobs SET status='idle',error=NULL WHERE project_id=? AND kind=? AND token=? AND status='running'", (pid, kind, token)).rowcount
        if closed or not done:
            return None
        _insert(c, pid, kind, status, data, based_on)
    return get_doc(pid, kind)


def fail_job(pid: str, kind: Kind, token: str, status: Literal["failed", "paused_budget"], error: dict) -> bool:
    with db.conn() as c:
        return c.execute("UPDATE jobs SET status=?,error=? WHERE project_id=? AND kind=? AND token=? AND status='running'", (status, db._j(error), pid, kind, token)).rowcount == 1


def drop_paused_job(pid: str, kind: Kind, error: Optional[dict]) -> bool:
    """暫停中的工作前提已經不成立：標成失敗並寫原因，不接續。使用者自己放棄的不算失敗，error 給 None。"""
    with db.conn() as c:
        return c.execute("UPDATE jobs SET status=?,error=? WHERE project_id=? AND kind=? AND status='paused_budget'", ("failed" if error else "idle", db._j(error) if error else None, pid, kind)).rowcount == 1


def interrupted_jobs(error: dict) -> list[dict]:
    """後端啟動時呼叫：上次沒跑完的工作標成失敗，使用者可以再按一次。"""
    with db.conn() as c:
        c.execute("BEGIN IMMEDIATE")
        rows = [dict(r) for r in c.execute("SELECT project_id,kind FROM jobs WHERE status='running'")]
        c.execute("UPDATE jobs SET status='failed',error=? WHERE status='running'", (db._j(error),))
    return rows


# ---------------------------------------------------------------- 內測的每一輪
_RUN = ("analysis", "snapshot", "progress", "result", "report", "stale_reasons")
_RUN_FIELDS = {"status", "reason_code", "message", "analysis", "budget_usd", "progress", "result", "report", "started_at", "ended_at", "resumes"}


def _busy(c: sqlite3.Connection, pid: str) -> Optional[Conflict]:
    own = c.execute("SELECT id FROM runs WHERE project_id=? AND status='paused_budget'", (pid,)).fetchone()
    r = c.execute(f"SELECT r.id,r.project_id,p.title FROM runs r LEFT JOIN projects p ON p.id=r.project_id WHERE r.status IN {ACTIVE}").fetchone()
    if r:
        return Conflict("run_active", project_id=r["project_id"], project_title=r["title"] or "", run_id=r["id"])
    return Conflict("run_paused", run_id=own["id"]) if own else None


def busy(pid: str) -> Optional[Conflict]:
    """現在不能開始新的一輪的原因：有一輪在跑（可能是別的專案），或這個專案有一輪暫停中。"""
    with db.conn() as c:
        return _busy(c, pid)


def new_run_id() -> str:
    return "run_" + db.new_id("x")[2:]


def create_run(pid: str, *, rid: Optional[str] = None, device: str, target_version: int, persona_version: int, plan_version: int, budget_usd: float, snapshot: dict, progress: dict) -> dict:
    """已經有一輪在跑就丟 run_active（附是哪個專案、哪一輪）；同專案暫停中丟 run_paused。"""
    rid = rid or new_run_id()
    with db.conn() as c:
        c.execute("BEGIN IMMEDIATE")
        busy = _busy(c, pid)
        if busy:
            raise busy
        c.execute("INSERT INTO runs(id,project_id,status,analysis,device,target_version,persona_version,plan_version,budget_usd,snapshot,progress,created_at)"
                  " VALUES(?,?,'pending',?,?,?,?,?,?,?,?,?)",
                  (rid, pid, db._j({"status": "not_started", "message": None}), device, target_version, persona_version, plan_version, budget_usd, db._j(snapshot), db._j(progress), db.now()))
    return get_run(rid)


def get_run(rid: str) -> Optional[dict]:
    with db.conn() as c:
        return _load(c.execute("SELECT * FROM runs WHERE id=?", (rid,)).fetchone(), *_RUN)


def list_runs(pid: Optional[str] = None, unfinished: bool = False) -> list[dict]:
    q, args = "SELECT * FROM runs WHERE 1=1", []
    if pid:
        q, args = q + " AND project_id=?", [pid]
    if unfinished:
        q += f" AND status IN {UNFINISHED}"
    with db.conn() as c:
        return [_load(r, *_RUN) for r in c.execute(q + " ORDER BY created_at,rowid", args).fetchall()]


def move_run(rid: str, frm: tuple[str, ...], **fields: Any) -> Optional[dict]:
    """狀態仍在 frm 裡才更新；不在就回 None，表示別處已經先改了。回到執行中時若別的專案在跑，丟 run_active。"""
    if not fields or not set(fields) <= _RUN_FIELDS:
        raise ValueError(f"不能更新的欄位：{set(fields) - _RUN_FIELDS}")
    vals = [db._j(v) if k in _RUN and v is not None else v for k, v in fields.items()]
    with db.conn() as c:
        c.execute("BEGIN IMMEDIATE")
        try:
            n = c.execute(f"UPDATE runs SET {','.join(f'{k}=?' for k in fields)} WHERE id=? AND status IN ({','.join('?' * len(frm))})", (*vals, rid, *frm)).rowcount
        except sqlite3.IntegrityError:
            raise _busy(c, "") or Conflict("run_active") from None
    return get_run(rid) if n else None


def run_budget(rid: str) -> float:
    with db.conn() as c:
        r = c.execute("SELECT budget_usd FROM runs WHERE id=?", (rid,)).fetchone()
    if not r:                           # 不可以回 0：模型層把 0 當成沒有上限
        raise LookupError(f"查不到這一輪的花費上限：{rid}")
    return float(r["budget_usd"])


# ---------------------------------------------------------------- AI 操作決定與判定：同一次請求只問一次
def request_sha(body: dict) -> str:
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def bind_attempt(rid: str, attempt_id: str, persona_id: str, task_id: str) -> bool:
    """第一次要花錢時，記下這次嘗試是哪一輪、哪位人設、哪個任務，之後不能換。
    每位人設的每個任務最多 1 ＋ 續跑次數：執行器只有在使用者按續跑時才會重做。False＝換了對象或超過次數。"""
    who = (rid, persona_id, task_id)
    with db.conn() as c:
        c.execute("BEGIN IMMEDIATE")
        r = c.execute("SELECT run_id,persona_id,task_id FROM run_attempts WHERE attempt_id=?", (attempt_id,)).fetchone()
        if r:
            return tuple(r) == who
        used = c.execute("SELECT COUNT(*) FROM run_attempts WHERE run_id=? AND persona_id=? AND task_id=?", who).fetchone()[0]
        run = c.execute("SELECT resumes FROM runs WHERE id=?", (rid,)).fetchone()
        if not run or used > run["resumes"]:
            return False
        c.execute("INSERT INTO run_attempts(attempt_id,run_id,persona_id,task_id) VALUES(?,?,?,?)", (attempt_id, *who))
        return True


def answered(attempt_id: str, step: str, n: int, sha: str) -> Optional[dict]:
    """已經答過就回存好的答案；內容不同丟 turn_conflict；跳號丟 turn_out_of_order；還沒答過回 None。"""
    with db.conn() as c:
        r = c.execute("SELECT * FROM ai_turns WHERE attempt_id=? AND step=? AND n=?", (attempt_id, step, n)).fetchone()
        last = c.execute("SELECT COALESCE(MAX(n),0) FROM ai_turns WHERE attempt_id=? AND step=?", (attempt_id, step)).fetchone()[0]
    if r:
        if r["request_sha"] != sha:
            raise Conflict("turn_conflict")
        return json.loads(r["response"])
    if n != last + 1:
        raise Conflict("turn_out_of_order", expected=last + 1)
    return None


def save_answer(run_id: str, attempt_id: str, step: str, n: int, sha: str, response: dict, append: list[dict], model: Optional[str]) -> None:
    """要在回覆 tester 之前呼叫；失敗就不能回覆，否則重啟後接不起來。"""
    with db.conn() as c:
        c.execute("INSERT INTO ai_turns(attempt_id,step,n,run_id,request_sha,response,append,model,created_at) VALUES(?,?,?,?,?,?,?,?,?)",
                  (attempt_id, step, n, run_id, sha, db._j(response), db._j(append), model, db.now()))


def add_dropped(run_id: str, attempt_id: str, step: str, n: int, replies: list[dict]) -> None:
    """replies：llm_tools 整理好的 {reason, stop_reason, tool_call, excerpt}，已遮蔽、已截短。"""
    if replies:
        with db.conn() as c:
            c.executemany("INSERT INTO dropped_replies(run_id,attempt_id,step,n,reason,stop_reason,tool_call,excerpt,created_at) VALUES(?,?,?,?,?,?,?,?,?)",
                          [(run_id, attempt_id, step, n, d["reason"], d["stop_reason"], int(d["tool_call"]), d["excerpt"], db.now()) for d in replies])


def dropped_replies(run_id: str) -> list[dict]:
    with db.conn() as c:
        return [dict(r) for r in c.execute("SELECT * FROM dropped_replies WHERE run_id=? ORDER BY id", (run_id,))]


def history(attempt_id: str) -> tuple[list[dict], Optional[str]]:
    """（到目前為止的對話, 第一次用的模型）。"""
    with db.conn() as c:
        rows = c.execute("SELECT append,model FROM ai_turns WHERE attempt_id=? AND step='decide' ORDER BY n", (attempt_id,)).fetchall()
    return [m for r in rows for m in json.loads(r["append"])], rows[0]["model"] if rows else None


def saved(attempt_id: str, step: str, n: int) -> dict:
    with db.conn() as c:
        return json.loads(c.execute("SELECT response FROM ai_turns WHERE attempt_id=? AND step=? AND n=?", (attempt_id, step, n)).fetchone()[0])


def last_decision(attempt_id: str) -> Optional[dict]:
    with db.conn() as c:
        r = c.execute("SELECT response FROM ai_turns WHERE attempt_id=? AND step='decide' ORDER BY n DESC LIMIT 1", (attempt_id,)).fetchone()
    return json.loads(r[0])["reply"]["toolCall"] if r else None


def delete_project(pid: str) -> None:
    from . import agent_steps, shots
    with db.conn() as c:
        rids = [r[0] for r in c.execute("SELECT id FROM runs WHERE project_id=?", (pid,))]
    for rid in rids:
        agent_steps.forget(rid)
    with db.conn() as c:
        for t in ("test_grants", "test_ai_calls"):
            c.execute(f"DELETE FROM {t} WHERE owner IN (SELECT id FROM runs WHERE project_id=?)", (pid,))
        for t in ("ai_turns", "dropped_replies", "run_attempts"):
            c.execute(f"DELETE FROM {t} WHERE run_id IN (SELECT id FROM runs WHERE project_id=?)", (pid,))
        for t in ("docs", "jobs", "runs", "revisions"):
            c.execute(f"DELETE FROM {t} WHERE project_id=?", (pid,))
    shots.delete(pid)


def attempts_with_history(run_id: str) -> list[str]:
    with db.conn() as c:
        return [r[0] for r in c.execute("SELECT DISTINCT attempt_id FROM ai_turns WHERE run_id=? AND append<>'[]'", (run_id,))]


def models_used(run_id: str) -> dict[str, dict[str, list[str]]]:
    """每次嘗試實際用過的模型：{attempt_id: {decide: [...], judge: [...]}}，依第一次使用的順序。"""
    out: dict[str, dict[str, list[str]]] = {}
    with db.conn() as c:
        for r in c.execute("SELECT attempt_id,step,model FROM ai_turns WHERE run_id=? ORDER BY rowid", (run_id,)):
            seen = out.setdefault(r["attempt_id"], {"decide": [], "judge": []})[r["step"]]
            if r["model"] and r["model"] not in seen:
                seen.append(r["model"])
    return out


def forget_history(attempt_id: str) -> None:
    """判定完就刪掉對話（含模型的 thinking），只留答案與用量。"""
    with db.conn() as c:
        c.execute("UPDATE ai_turns SET append='[]' WHERE attempt_id=?", (attempt_id,))


# ---------------------------------------------------------------- 改版
def create_revision(pid: str, proposal_version: int, proposal_id: str, data: dict) -> dict:
    rid = "rev_" + db.new_id("x")[2:]
    try:
        with db.conn() as c:
            c.execute("INSERT INTO revisions(id,project_id,proposal_version,proposal_id,status,data,created_at) VALUES(?,?,?,?,'running',?,?)",
                      (rid, pid, proposal_version, proposal_id, db._j(data), db.now()))
    except sqlite3.IntegrityError:
        raise Conflict("revision_running") from None
    return get_revision(rid)


def get_revision(rid: str) -> Optional[dict]:
    with db.conn() as c:
        return _load(c.execute("SELECT * FROM revisions WHERE id=?", (rid,)).fetchone(), "data")


def drop_revision(rid: str) -> None:
    """還沒交給流程就不能開始：當作沒按過。"""
    with db.conn() as c:
        c.execute("DELETE FROM revisions WHERE id=?", (rid,))


def projects_with_revisions() -> list[str]:
    with db.conn() as c:
        return [r[0] for r in c.execute("SELECT DISTINCT project_id FROM revisions")]


def list_revisions(pid: str) -> list[dict]:
    with db.conn() as c:
        return [_load(r, "data") for r in c.execute("SELECT * FROM revisions WHERE project_id=? ORDER BY created_at,rowid", (pid,)).fetchall()]


def move_revision(rid: str, frm: tuple[str, ...], status: str, **changes: Any) -> Optional[dict]:
    with db.conn() as c:
        c.execute("BEGIN IMMEDIATE")
        r = c.execute(f"SELECT data FROM revisions WHERE id=? AND status IN ({','.join('?' * len(frm))})", (rid, *frm)).fetchone()
        if not r:
            return None
        c.execute("UPDATE revisions SET status=?,data=? WHERE id=?", (status, db._j({**json.loads(r["data"]), **changes}), rid))
    return get_revision(rid)
