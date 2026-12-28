"""執行器的 runResult ＋ 問題整理的結果 → 公開的 Report（契約 §2.3、§3.4）。

純函式：不讀資料庫、不碰檔案。runResult 裡的文字（主機名、頁面標題、AI 理由）來自受測網頁或模型，一律只當純文字。
只帶出契約列出的欄位；雜湊、網址、模型回合等內部欄位不帶出。
"""
from __future__ import annotations

from typing import Any, Iterable, Mapping, Optional
from urllib.parse import urlsplit

from .schemas import (Action, ActionClick, ActionInput, ActionTarget, AttemptResult, BlockedConnection, ChartFilter,
                      ChartTotals, ClickChart, ErrorDetail, Evidence, Issue, IssueMarker, ModelsUsed, Observation,
                      Report, Run, ScreenGroup, StaleReason, doubted)

_INPUT = {"text": "text", "sensitive": "sensitive", "clearFirst": "clear_first", "key": "key", "direction": "direction",
          "amountPx": "amount_px", "optionLabel": "option_label", "destination": "destination", "response": "response"}


def _viewport(v: dict) -> dict:
    return {"width": v["width"], "height": v["height"], "device_scale_factor": v["deviceScaleFactor"]}


def _page_key(url: str, prefix: str) -> str:
    """相對於受測版本根目錄的路徑，保留 #。"""
    u = urlsplit(url)
    path = u.path or "/"
    if prefix != "/" and path.startswith(prefix):
        path = "/" + path[len(prefix):]
    return path + (f"#{u.fragment}" if u.fragment else "")


def _blocked(rows: Iterable[dict]) -> list[BlockedConnection]:
    """主機名是受測網頁自己選的字串：含空白或控制字元的不是主機名，丟掉。執行器依資源類型分筆，這裡同一個位置只列一次。"""
    seen: dict[tuple, int] = {}
    for r in rows:
        if r["host"] and r["host"].isprintable() and not any(c in r["host"] for c in " /?#@"):
            key = (r["host"][:253], r["port"], r["reason"])
            seen[key] = seen.get(key, 0) + r["count"]
    return [BlockedConnection(host=h, port=p, reason=why, count=n) for (h, p, why), n in seen.items()]


def _cut(a: dict) -> bool:
    """執行器說清單不完整，或上面丟掉了名稱不正常的主機。舊紀錄沒有這個欄位，視為完整。"""
    rows = a.get("blockedConnections") or []
    return bool(a.get("blockedConnectionsTruncated")) or any(not _blocked([r]) for r in rows)


IMAGE_BLOCKED = "測試時有圖片被擋下，這個問題可能是測試環境造成的，請自己打開網站確認。"


CONNECTION_BLOCKED = "測試時有外部連線被擋下，這個問題可能是測試環境造成的，請自己打開網站確認。"
# 執行器記的資源類型 → 提醒；樣式、字型等其他類型不提醒
_NOTES = {"image": IMAGE_BLOCKED, **dict.fromkeys(("fetch", "xhr", "document", "script", "websocket"), CONNECTION_BLOCKED)}


def _blocked_during(attempts: Iterable[dict]) -> dict[str, set[str]]:
    """操作編號 → 執行期間被我們擋下的請求該有的提醒。只看執行器記的資源類型與操作，不看文字；沒有記的（舊紀錄）就不提醒。"""
    out: dict[str, set[str]] = {}
    for b in (b for a in attempts for b in a.get("blockedConnections") or []):
        note = _NOTES.get(b.get("resourceType") or "")
        for i in (b.get("actionIds") or []) if note else ():
            out.setdefault(i, set()).add(note)
    return out


def _environment_note(action_ids: Iterable[str], blocked: dict[str, set[str]]) -> Optional[str]:
    """只加一行，不影響等級。圖片與其他連線都有時用「外部連線」那句，它也包含圖片。"""
    notes = {n for i in action_ids for n in blocked.get(i, ())}
    return next((n for n in (CONNECTION_BLOCKED, IMAGE_BLOCKED) if n in notes), None)


DOUBTED = {"gave_up": "畫面符合所有成功條件，但人設認為自己沒有做完，回報放棄。請看操作紀錄確認。",
           "blocked": "畫面符合所有成功條件，但人設說自己卡住了，沒有做完。請看操作紀錄確認。"}


def _claim(a: dict) -> Optional[str]:
    return (a.get("personaReport") or {}).get("claim")


def _results(attempts: list[dict], names: Mapping[str, str], tasks: Mapping[str, str], shots: dict[str, list[str]],
             models: Mapping[str, dict]) -> list[AttemptResult]:
    return [AttemptResult(
        attempt_id=a["attemptId"], persona_id=a["personaId"], persona_name=names.get(a["personaId"], a["personaId"]),
        task_id=a["taskId"], task_name=tasks.get(a["taskId"], a["taskId"]), status=a["scheduleStatus"], outcome=a["outcome"],
        reason_code=a["outcomeReason"] or a["stopReason"] or a["scheduleReason"], message=DOUBTED[_claim(a)] if doubted(a["outcome"], _claim(a)) else a["outcomeMessage"],
        persona_claim=_claim(a), needs_review=bool(a["reviewReasons"]) or doubted(a["outcome"], _claim(a)), models_used=ModelsUsed(**models.get(a["attemptId"], {})),
        blocked_connections=_blocked(a.get("blockedConnections") or []), blocked_connections_truncated=_cut(a), action_count=a["actionCount"],
        evidence_ids=shots.get(a["attemptId"], [])) for a in sorted(attempts, key=lambda a: a["order"])]


def _action(x: dict) -> Action:
    t, c, params = x["target"], x["click"], x["params"]
    given = {new: params[old] for old, new in _INPUT.items() if old in params}
    if given.get("sensitive"):
        given["text"] = None
    return Action(
        action_id=x["actionId"], attempt_id=x["attemptId"], persona_id=x["personaId"], task_id=x["taskId"], sequence=x["sequence"],
        kind=x["kind"], target=ActionTarget(role=t["role"], label=t["label"]) if t else None, input=ActionInput(**given),
        model_reason=x["modelReason"], status=x["status"], progress_result=x["progressResult"],
        before_evidence_id=x["beforeEvidenceId"], after_evidence_id=x["afterEvidenceId"],
        click=ActionClick(point=c["point"], click_count=c["clickCount"], viewport=_viewport(c["viewport"]), scroll=c["scroll"],
                          screen_group_id=c["screenGroupId"]) if c else None,
        error=ErrorDetail(code=x["error"]["code"], message=x["error"]["message"]) if x["error"] else None,
        started_at=x["startedAt"], ended_at=x["endedAt"])


def _chart(chart: dict, prefix: str, have: set[str]) -> ClickChart:
    groups = [ScreenGroup(
        screen_group_id=g["screenGroupId"], page_key=_page_key(g["pageKey"], prefix), page_title=g["pageTitle"],
        open_layers=g["openLayers"], viewport=_viewport(g["viewport"]), scroll=g["scroll"],
        representative_evidence_id=g["representativeEvidenceId"], click_action_ids=g["clickActionIds"], click_count=g["clickCount"],
        persona_ids=g["personaIds"], task_ids=g["taskIds"]) for g in chart["groups"] if g["representativeEvidenceId"] in have]
    f, t = chart["filter"], chart["totals"]
    return ClickChart(filter=ChartFilter(persona_ids=f["personaIds"], task_ids=f["taskIds"]), groups=groups,
                      totals=ChartTotals(click_count=t["clickCount"], persona_count=t["personaCount"], task_count=t["taskCount"]))


def _findings(analysis: dict, actions: dict[str, Action], attempts: dict[str, str], have: set[str], blocked: dict[str, set[str]]) -> tuple[list[Issue], list[Observation]]:
    """對不到任何操作或截圖的問題，降為待驗證觀察（analysis.schema.json 的規定）。"""
    issues, observations = [], []
    for o in analysis.get("observations") or []:
        observations.append(dict(title=o["title"], description=o["description"], why_unverified=o["whyUnverified"],
                                 how_to_verify=o["howToVerify"], evidence_ids=[e for e in o["evidenceIds"] if e in have]))
    for raw in analysis.get("issues") or []:
        acts = [actions[a] for a in raw["relatedActionIds"] if a in actions]
        shots = [e for e in raw["evidenceIds"] if e in have]
        people = list(dict.fromkeys(attempts[a] for a in raw["affectedAttemptIds"] if a in attempts))
        if not acts or not shots or not people:
            observations.append(dict(title=raw["title"], description=raw["observedFact"], why_unverified="找不到可以對照的操作紀錄或截圖",
                                     how_to_verify="再測一次確認", evidence_ids=shots))
            continue
        marks: dict[str, tuple[Any, list[str]]] = {}
        for a in acts:
            if a.click:
                marks.setdefault(a.click.screen_group_id, (a.click.point, []))[1].append(a.persona_id)
        issues.append(Issue(
            id=raw.get("issueId") or f"iss_{len(issues) + 1}", severity=raw["severity"], title=raw["title"],
            observed_fact=raw["observedFact"], impact=raw["impact"], possible_cause=raw["possibleCause"],
            recommendation=raw["recommendation"], environment_note=_environment_note(raw["relatedActionIds"], blocked), affected_persona_ids=people, related_action_ids=[a.action_id for a in acts],
            markers=[IssueMarker(screen_group_id=g, point=p, persona_ids=list(dict.fromkeys(who))) for g, (p, who) in marks.items()],
            evidence_ids=shots))
    return issues, [Observation(id=f"obs_{n}", **o) for n, o in enumerate(observations, 1)]


def build(run: Run, result: dict, analysis: Optional[dict] = None, *, task_names: Mapping[str, str], path_prefix: str = "/",
          models_used: Optional[Mapping[str, dict]] = None, stored: Optional[set[str]] = None,
          stale_reasons: Iterable[StaleReason] = (), preview_ai_called: bool = False) -> Report:
    """result＝runResult；analysis＝model-outputs#/$defs/analysis（還沒整理就不給）。
    stored＝已經存下截圖的證據編號；不給就當全部都在。"""
    if result["runId"] != run.id:
        raise ValueError("結果不是這一輪的")
    rows = [e for e in result["evidence"] if e["runId"] == run.id and (stored is None or e["evidenceId"] in stored)]
    have = {e["evidenceId"] for e in rows}
    missing = len({e["evidenceId"] for e in result["evidence"] if e["runId"] == run.id} - have)
    shots: dict[str, list[str]] = {}
    for e in rows:
        shots.setdefault(e["attemptId"], []).append(e["evidenceId"])
    attempts = [a for a in result["attempts"] if a["runId"] == run.id]
    ours = {a["attemptId"]: a["personaId"] for a in attempts}
    # 準備階段是執行器自己做的事，不算人設的操作
    actions = [_action(x) for x in result["actions"] if x["phase"] == "task" and x["status"] != "in_progress" and x["attemptId"] in ours]
    order = {a["attemptId"]: a["order"] for a in attempts}
    actions.sort(key=lambda a: (order[a.attempt_id], a.sequence))
    issues, observations = _findings(analysis or {}, {a.action_id: a for a in actions}, ours, have, _blocked_during(attempts))
    names = {p.persona_id: p.name for p in run.progress.personas}
    reasons = list(stale_reasons) or run.stale_reasons
    return Report(
        run_id=run.id, target_version=run.target_version, device=run.device, viewport=run.viewport,
        completeness="full" if run.status == "completed" and all(a["scheduleStatus"] == "finished" for a in attempts) else "partial",
        stale=bool(reasons) or run.stale, stale_reasons=reasons, preview_ai_called=preview_ai_called, analysis=run.analysis,
        results=_results(attempts, names, task_names, shots, models_used or {}), issues=issues, observations=observations,
        chart=_chart(result["chart"], path_prefix, have), actions=actions,
        evidence=[Evidence(id=e["evidenceId"], image_url=f"/api/projects/{run.project_id}/testing/runs/{run.id}/evidence/{e['evidenceId']}.png",
                           captured_at=e["capturedAt"], persona_id=e["personaId"], task_id=e["taskId"]) for e in rows], evidence_missing=missing)
