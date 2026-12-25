"""專案預算：llm_usage 加總超過上限就不再啟動新的 Agent 任務。
上限：專案 options.budget_usd > 環境變數 IDEA2POC_BUDGET_USD > 預設 5 美元。"""
from __future__ import annotations

import logging
import os

from . import db, events, usage
from .testing import store

log = logging.getLogger(__name__)
DEFAULT_BUDGET = 5.0
JUDGE_EXTRA = 0.2


class BudgetExceeded(RuntimeError):
    pass


def limit_for(options: dict | None) -> float:
    if options and options.get("budget_usd") is not None:
        return float(options["budget_usd"])
    return float(os.environ.get("IDEA2POC_BUDGET_USD") or DEFAULT_BUDGET)


def spent(pid: str) -> float:
    """專案自己的花費；內測每一輪另有上限，不算在這裡。"""
    return round(db.spent(pid), 6)


def run_status(pid: str, run_id: str) -> dict:
    lim, sp = store.run_budget(run_id), round(db.spent(pid, run_id), 6)
    return {"limit_usd": lim, "spent_usd": sp, "remaining_usd": round(max(lim - sp, 0), 6), "exceeded": sp >= lim}


def judge_extra() -> float:
    """操作花到這一輪的上限後，還可以多花多少比例，只給判定用（UXT_JUDGE_EXTRA，0 到 1）。"""
    raw = os.environ.get("UXT_JUDGE_EXTRA") or JUDGE_EXTRA
    try:
        x = float(raw)
    except ValueError:
        x = -1.0
    if 0 <= x <= 1:
        return x
    log.warning("UXT_JUDGE_EXTRA 要在 0 到 1 之間，改用 %s", JUDGE_EXTRA)
    return JUDGE_EXTRA


def _with_extra(limit: float) -> float:
    return round(limit * (1 + judge_extra()), 6)


def judging_spent(pid: str, run_id: str) -> bool:
    """連留給判定的額度也用完了。"""
    st = run_status(pid, run_id)
    return st["spent_usd"] >= _with_extra(st["limit_usd"])


def check_run(pid: str, run_id: str, step: str) -> None:
    """這一輪還能不能花錢；判定另有一小筆額度。"""
    st = run_status(pid, run_id)
    limit = _with_extra(st["limit_usd"]) if step == "judge" else st["limit_usd"]
    if st["spent_usd"] >= limit:
        raise BudgetExceeded(f"這一輪已花費 ${st['spent_usd']}，到達上限 ${limit}")


def check_current(pid: str) -> None:
    """依目前的用量情境檢查該檢查的那個上限；判定另有一小筆額度。"""
    c = usage.context()
    if not c.get("run_id"):
        return check(pid)
    check_run(pid, c["run_id"], c.get("step") or "")


def status(pid: str, options: dict | None = None) -> dict:
    if options is None:                     # 預設一律以 DB 專案選項為準（調高預算後 retry 才會生效）
        options = (db.get_project(pid) or {}).get("options")
    lim, sp = limit_for(options), spent(pid)
    return {"limit_usd": lim, "spent_usd": round(sp, 6), "remaining_usd": round(max(lim - sp, 0), 6),
            "exceeded": sp >= lim}


def check(pid: str, options: dict | None = None) -> None:
    st = status(pid, options)
    if st["exceeded"]:
        events.emit(pid, "budget_exceeded", st)
        raise BudgetExceeded(f"已花費 ${st['spent_usd']} 達預算上限 ${st['limit_usd']}，停止新增 LLM 任務；"
                             f"調高 IDEA2POC_BUDGET_USD 或專案 options.budget_usd 後 POST /retry")


def warn_if_near(pid: str, options: dict | None = None) -> None:
    st = status(pid, options)
    if st["spent_usd"] >= 0.8 * st["limit_usd"] and not st["exceeded"]:
        if not any(e["type"] == "budget_warning" for e in db.events_after(pid, 0)):
            events.emit(pid, "budget_warning", st)


def scope(project_id: str) -> str:
    """現在適用哪一個上限：內測那一輪自己的，或專案的（空字串）。和 provider 的判斷一致。"""
    c = usage.context()
    return c.get("run_id") or "" if c.get("project_id") == project_id else ""


def provider(project_id: str) -> tuple[float, float]:
    """給 agents.common.llm.set_budget_provider 用：回傳 (上限 USD, 目前已花 USD)，以 DB 的 llm_usage 為準。
    後端執行時這是唯一的預算標準（options.budget_usd > IDEA2POC_BUDGET_USD > 預設 5）。"""
    c = usage.context()
    if c.get("run_id") and c.get("project_id") == project_id:
        st = run_status(project_id, c["run_id"])
        return (_with_extra(st["limit_usd"]) if c.get("step") == "judge" else st["limit_usd"]), st["spent_usd"]
    p = db.get_project(project_id) if project_id else {}        # 沒帶編號的請求（原型的問答與填寫）只受每日次數限制
    if p is None:                                               # 不知道上限就不送，不退回環境變數的上限
        raise LookupError("查無這個專案，不知道它的花費上限")
    return limit_for(p.get("options")), spent(project_id)
