"""內測的固定假資料。C 線接上真的資料後，整檔刪除。內容是虛構的圖書館預約網站。"""
from __future__ import annotations

import struct
import zlib

from .schemas import (VIEWPORTS, Action, ActionClick, ActionInput, ActionTarget, Analysis, AttemptResult, ChartFilter, ChartTotals, ClickChart, Evidence, Issue, IssueMarker, Job, ModelsUsed, Observation, PersonaProgress, PersonaSet, Point,
                      Report, Run, RunProgress, ScreenGroup, StaleReason, Strategy, SuccessCriterion, TestPersona, TestPlan, TestTask, Upstream)

AT = "2026-12-25T08:00:00Z"
TASK = "tsk_demo-1"
GROUP = "sgr_0000000000000001"
PAUSED = "這一輪的花費到達上限，已暫停。調高上限後會從停下的那位人設重新開始。"
STALE = StaleReason(code="upstream_reopened", message="你撤回了先前的決定，這份內容可能不再適用")
DOC_STATES = ("none", "generating", "failed", "paused", "login", "draft", "confirmed", "stale")
# 一輪的狀態由編號決定，前端可以直接開各種畫面
RUN_STATES = {"run_demo-running": "running", "run_demo-paused": "paused_budget", "run_demo-completed": "completed",
              "run_demo-stopped": "stopped", "run_demo-failed": "failed", "run_demo-analyzing": "completed",
              "run_demo-mobile": "completed", "run_demo-mobile-running": "running"}
INPUTS = {      # 每位人設的第一步各不相同，前端看得到每種操作
    1: ("type_text", ActionInput(text="閱覽座位", clear_first=True)), 3: ("type_text", ActionInput(sensitive=True, clear_first=True)),
    4: ("press_key", ActionInput(key="Enter")), 5: ("select_option", ActionInput(option_label="明天下午")),
}
SCROLL = ("scroll", ActionInput(direction="down", amount_px=600))

_PEOPLE = [
    ("P1", "小青", "大學生", 20, "趕在上課前預約討論室", "high", "high", "low", "search_first", 1, 2),
    ("P2", "阿德", "上班族", 35, "下班後借一本小說", "medium", "high", "medium", "navigation_first", 2, 4),
    ("P3", "美玲", "家長", 42, "幫孩子找繪本活動", "low", "medium", "medium", "content_first", 2, 4),
    ("P4", "國雄", "退休教師", 67, "預約閱覽座位", "medium", "low", "high", "navigation_first", 3, 6),
    ("P5", "雅婷", "研究生", 27, "找館際合作的書", "high", "medium", "high", "search_first", 2, 6),
    (None, "志明", "第一次使用的訪客", 31, "確認開放時間並預約座位", "low", "low", "low", "content_first", 1, 2),
]


def personas() -> list[TestPersona]:
    return [TestPersona(id=f"per_demo-{i}", source_persona_id=src, name=name, role=role, age=age, background=goal, goal=goal,
                        product_familiarity=fam, operation_experience=exp, exploration_patience=pat,
                        strategy=Strategy(scan_scope="viewport_first" if pat == "low" else "full_page_first", entry_preference=entry,
                                          label_matching="literal" if exp == "low" else "inferential", switch_after=sw,
                                          give_up_after=give, review_before_submit=pat == "high"),
                        strategy_summary=f"遇到走不通時，試 {sw} 次就換方法")
            for i, (src, name, role, age, goal, fam, exp, pat, entry, sw, give) in enumerate(_PEOPLE, 1)]


def tasks() -> list[TestTask]:
    return [TestTask(id=TASK, name="預約座位", goal="預約明天下午的一個閱覽座位", available_data=["姓名：王小明"], start_path="/",
                     success_criteria=[SuccessCriterion(id="crt_demo-1", description="看到預約成功的訊息", check="visible_text", expected="預約成功"),
                                       SuccessCriterion(id="crt_demo-2", description="預約的日期是明天下午", check="semantic")],
                     acceptance_refs=["AC-1"])]


def _doc(state: str) -> dict:
    job = {"generating": Job(status="running"),
           "failed": Job(status="failed", error={"code": "model_unavailable", "message": "重試後仍連不上 Claude"}),
           "paused": Job(status="paused_budget", error={"code": "budget_exceeded", "message": "花費到達專案上限，已暫停"}),
           "login": Job(status="failed", error={"code": "login_not_supported", "message": "這個版本要登入才能操作，目前不能測試"})}.get(state, Job())
    empty = state in ("none", "generating", "failed", "paused", "login")
    done = state in ("confirmed", "stale")
    return {"version": 0 if empty else 1, "status": "none" if empty else "confirmed" if done else "draft", "job": job,
            "stale": state == "stale", "stale_reasons": [STALE] if state == "stale" else [], "confirmed_at": AT if done else None}


def persona_set(state: str = "confirmed") -> PersonaSet:
    d = _doc(state)
    return PersonaSet(**d, personas=personas() if d["version"] else [], assumptions=["假設使用者都有借書證"] if d["version"] else [],
                      based_on=[Upstream(kind="checkpoint", ref="cp_demo-brief")] if d["version"] else [])


def plan(state: str = "confirmed") -> TestPlan:
    d = _doc(state)
    return TestPlan(**d, persona_version=1 if d["version"] else None, tasks=tasks() if d["version"] else [],
                    based_on=[Upstream(kind="personas", ref="1"), Upstream(kind="checkpoint", ref="cp_demo-mvp")] if d["version"] else [])


def _attempt_states(rid: str) -> list[str]:
    status = RUN_STATES[rid]
    if status == "completed":
        return ["finished"] * 6
    third = "running" if status == "running" else "interrupted"
    rest = "pending" if status in ("running", "paused_budget") else "not_run"
    return ["finished", "finished", third, rest, rest, rest]


def run(pid: str, rid: str = "run_demo-completed", **over) -> Run:
    status = RUN_STATES[rid]
    states = _attempt_states(rid)
    ended = status in ("completed", "stopped", "failed")
    reason, message = {"paused_budget": ("budget_exceeded", PAUSED), "stopped": ("user_stopped", "你停止了測試"),
                       "failed": ("app_interrupted", "本工具在測試途中關閉")}.get(status, (None, None))
    progress = RunProgress(
        stage={"running": "executing_task", "paused_budget": "paused"}.get(status, "ended"),
        current_persona_id="per_demo-3" if status == "running" else None,
        last_reason="首頁沒有看到預約，先往下找。" if status == "running" else None, action_count=sum(2 for s in states if s == "finished") + ("running" in states or "interrupted" in states),
        personas=[PersonaProgress(persona_id=p.id, name=p.name, status=s, tasks_done=int(s == "finished"),
                                  action_count={"finished": 2, "running": 1, "interrupted": 1}.get(s, 0)) for p, s in zip(personas(), states)])
    device = "mobile" if "mobile" in rid else "desktop"
    data = dict(id=rid, project_id=pid, status=status, device=device, viewport=VIEWPORTS[device], reason_code=reason, message=message,
                analysis=Analysis(status="running" if rid == "run_demo-analyzing" else "completed" if ended else "not_started"),
                target_version=1, persona_version=1, plan_version=1, progress=progress,
                cost_usd=5.02 if status == "paused_budget" else 1.84, budget_usd=5.0, created_at=AT, started_at=AT, ended_at=AT if ended else None)
    return Run(**{**data, **over})


def report(pid: str, rid: str) -> Report:
    r = run(pid, rid)
    states = _attempt_states(rid)
    shot = lambda i: f"evd_demo-{i}"  # noqa: E731
    results, evidence = [], []
    for i, (p, s) in enumerate(zip(personas(), states), 1):
        fin, ok = s == "finished", i not in (2, 6)
        seen = s != "not_run"
        results.append(AttemptResult(
            attempt_id=f"att_demo-{i}", persona_id=p.id, persona_name=p.name, task_id=TASK, task_name="預約座位", status=s,
            outcome=("completed" if ok else "not_completed") if fin else None,
            reason_code=("success_criteria_met" if ok else "persona_gave_up") if fin else r.reason_code,
            message=("所有成功條件都有畫面證據" if ok else "人設依耐心設定放棄") if fin else r.message,
            persona_claim=("completed" if ok else "gave_up") if fin else None, needs_review=fin and i == 6, models_used=ModelsUsed(decide=["claude-haiku-5-5"] if seen else [], judge=["claude-haiku-5-5"] if fin else []), action_count=2 if fin else 1 if seen else 0, evidence_ids=[shot(i)] if seen else []))
        if seen:
            evidence.append(Evidence(id=shot(i), image_url=f"/api/projects/{pid}/testing/runs/{rid}/evidence/{shot(i)}.png",
                                     captured_at=AT, persona_id=p.id, task_id=TASK))
    seen_rows = [(i, x) for i, x in enumerate(results, 1) if x.evidence_ids]
    step = lambda i, n: ("click", ActionInput()) if n == 2 else INPUTS.get(i, SCROLL)  # noqa: E731
    vp = r.viewport
    actions = [Action(action_id=f"act_demo-{i}-{n}", attempt_id=x.attempt_id, persona_id=x.persona_id, task_id=TASK, sequence=n, kind=step(i, n)[0], input=step(i, n)[1],
                      target=ActionTarget(role="link", label="空間服務") if n == 2 else ActionTarget(role="textbox", label="搜尋") if step(i, n)[0] == "type_text" else None, model_reason=why, status="succeeded",
                      progress_result="progress" if n == 2 else "no_progress", before_evidence_id=shot(i), after_evidence_id=shot(i),
                      click=ActionClick(point=Point(x=round(vp.width * (i - 0.4) / 6.2, 1), y=240), click_count=1, viewport=vp, screen_group_id=GROUP) if n == 2 else None,
                      started_at=AT, ended_at=AT)
               for i, x in seen_rows for n, why in enumerate(["首頁沒有看到預約，先找找看。", "這個選單可能有座位。"], 1) if n <= x.action_count]
    clicks = [a for a in actions if a.click]
    ready = r.analysis.status == "completed"
    hit = ["per_demo-2"] + (["per_demo-6"] if states[5] == "finished" else [])
    ids = [shot(2)] + ([shot(6)] if states[5] == "finished" else [])
    return Report(
        run_id=rid, device=r.device, viewport=vp, target_version=1, completeness="full" if r.status == "completed" else "partial", analysis=r.analysis, results=results,
        issues=[Issue(id="iss_demo-1", severity="major", title="找不到預約入口", observed_fact=f"{len(hit)} 位人設在首頁來回捲動，沒有點到「空間服務」",
                      impact="沒有完成座位預約", possible_cause="「空間服務」沒有提到座位", recommendation="首頁直接放「預約座位」按鈕",
                      affected_persona_ids=hit, evidence_ids=ids,
                      related_action_ids=[a.action_id for a in actions if a.persona_id in hit and a.sequence == 1],
                      markers=[IssueMarker(screen_group_id=GROUP, point=Point(x=vp.width / 2, y=240), persona_ids=hit)])] if ready else [],
        observations=[Observation(id="obs_demo-1", title="時段說明可能太小", description="有一位人設停下來重看時段", why_unverified="只發生一次",
                                  how_to_verify="改版後再測一次", evidence_ids=[shot(1)])] if ready else [],
        actions=actions,
        chart=ClickChart(filter=ChartFilter(persona_ids=[x.persona_id for _, x in seen_rows], task_ids=[TASK]),
                         groups=[ScreenGroup(screen_group_id=GROUP, page_key="/", page_title="首頁", viewport=vp, representative_evidence_id=shot(1), click_action_ids=[a.action_id for a in clicks],
                                             click_count=len(clicks), persona_ids=[a.persona_id for a in clicks], task_ids=[TASK])],
                         totals=ChartTotals(click_count=len(clicks), persona_count=len(seen_rows), task_count=1)),
        evidence=evidence)


def png(width: int, height: int) -> bytes:
    """淺灰色的空白截圖。"""
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = (b"\x00" + b"\xe8" * width) * height
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")
