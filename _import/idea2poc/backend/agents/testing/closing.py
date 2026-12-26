"""The closing PRD. The model writes the prose; the program decides what counts as evidence, writes every number and says what was not tested."""
from __future__ import annotations

from typing import Any, Optional

from .analysis import overclaims
from .asking import Checked, ask, fill, prompt
from .revise import _TEXT, _list, _obj, shape_errors

AGENT, PROMPT = "testing", "closing-prd"
SCHEMA = _obj(problem=_TEXT, users=_TEXT, solution=_TEXT, unverified=_list(_TEXT),
              requirements=_list(_obj(text=_TEXT, acceptance=_list(_TEXT), basis=_obj(issueIds=_list(_TEXT), attemptIds=_list(_TEXT), testimonyIds=_list(_TEXT)))))
_OUTCOME = {"completed": "完成", "not_completed": "沒有完成"}
_SEVERITY = {"blocker": "阻斷", "major": "重大阻礙", "minor": "輕微困擾"}


def may_send(testimony: dict) -> bool:
    """Someone's own words leave this machine only when a person approved them and they agreed to it. A field that is not there means no."""
    return testimony.get("review_status") == "verified" and testimony.get("external_ok") is True


def _known(run: Optional[dict], testimonies: list[dict]) -> dict[str, dict[str, list[str]]]:
    """basis field → id → the evidence behind it."""
    run = run or {}
    return {"issueIds": {x["id"]: x.get("evidence_ids") or [] for x in run.get("issues") or []},
            "attemptIds": {x["attempt_id"]: x.get("evidence_ids") or [] for x in run.get("results") or [] if x.get("outcome") in _OUTCOME},
            "testimonyIds": {x["id"]: [x["id"]] for x in testimonies}}


def accept(draft: Any, *, run: Optional[dict], testimonies: list[dict], final_version: int) -> Checked:
    wrong = shape_errors(SCHEMA, draft)
    if wrong:
        return Checked(problems=wrong)
    known, problems, requirements = _known(run, testimonies), [], []
    if not all(draft[k].strip() for k in ("problem", "users", "solution")):
        problems.append("problem、users、solution 都要有內容")
    if not 1 <= len(draft["requirements"]) <= 12:
        problems.append("需求要 3 到 12 項")
    soft = []
    for n, r in enumerate(draft["requirements"], 1):
        acceptance = [x.strip() for x in r["acceptance"] if x.strip()]
        if not r["text"].strip() or not 1 <= len(acceptance) <= 5:
            problems.append(f"第 {n} 項需求：要有說明與 1 到 5 條驗收條件")
        odd = [i for k, ids in r["basis"].items() for i in ids if i not in known[k]]
        if odd:
            soft.append(f"第 {n} 項需求引用了不存在的編號：{'、'.join(odd)[:200]}")
        proof = {k: list(dict.fromkeys(e for i in ids if i in known[k] for e in known[k][i])) for k, ids in r["basis"].items()}
        # People first; a simulated test is never called human, and nothing cited means the AI's own inference.
        tested = list(dict.fromkeys(proof["issueIds"] + proof["attemptIds"]))
        source, evidence = ("human_evidence", proof["testimonyIds"]) if proof["testimonyIds"] else ("ai_test", tested) if tested else ("ai_inference", [])
        requirements.append({"id": f"REQ-{n}", "text": r["text"].strip(), "source": source, "acceptance": acceptance, "version": final_version,
                             "run_id": run["run_id"] if run and source == "ai_test" else None, "evidence_ids": evidence})
    if overclaims(draft["problem"], draft["users"], draft["solution"], *draft["unverified"], *(t for r in draft["requirements"] for t in (r["text"], *r["acceptance"]))):
        problems.append("文字推論了真人的比例、注意力、感受、時間或轉換率，請拿掉")
    if problems:
        return Checked(problems=problems + soft)
    return Checked({"draft": draft, "requirements": requirements}, soft)


def _results(run: Optional[dict]) -> str:
    if not run:
        return "這個專案沒有做過內測。"
    rows = [x for x in run.get("results") or [] if x.get("outcome") in _OUTCOME]
    every = len(run.get("results") or [])
    lines = [f"最後一輪內測測的是第 {run['target_version']} 版（{'手機' if run.get('device') == 'mobile' else '電腦'}尺寸），由 AI 模擬的人設操作，不是真人。",
             f"共 {every} 次嘗試：完成 {sum(x['outcome'] == 'completed' for x in rows)} 次，沒有完成 {sum(x['outcome'] == 'not_completed' for x in rows)} 次"
             + (f"，另外 {every - len(rows)} 次沒有有效結果" if every > len(rows) else "") + "。"]
    issues = run.get("issues") or []
    lines += ["發現的問題："] + [f"- {x['title']}（{_SEVERITY.get(x['severity'], x['severity'])}）" for x in issues] if issues else ["沒有列出問題。這不代表網站沒有問題。"]
    return "\n".join(lines)


def _unverified(items: list[str], run: Optional[dict], testimonies: list[dict], final_version: int, left_out: int) -> str:
    said = []
    if run and run["target_version"] != final_version:
        said.append(f"最後一輪內測測的是第 {run['target_version']} 版，之後到第 {final_version} 版的修改還沒有測過。")
    if left_out:
        said.append(f"有 {left_out} 則真人證言沒有納入：還沒核可、沒有通過審核，或沒有標明同意送到雲端 AI。")
    if not testimonies:
        said.append("這份文件沒有引用任何真人證言。" if left_out else "還沒有真人測試或真人證言。")
    elif run:
        said.append("真人證言來自訪談或上傳的資料，不是真人操作這個版本的結果。")
    return "\n".join(f"- {x}" for x in dict.fromkeys([*said, *(i.strip() for i in items if i.strip())])) or "- 沒有列出。"


def generate_closing(*, title: str, project_brief: str, acceptance_criteria: list[dict], final_version: int, run: Optional[dict], revisions: list[dict],
                     testimonies: list[dict], state: Optional[dict] = None) -> dict:
    """testimonies: every one the project has; those that may not be sent are left out here and counted."""
    given = len(testimonies)
    testimonies = [t for t in testimonies if may_send(t)]
    left_out = given - len(testimonies)
    version, _, template = prompt(PROMPT)
    made = [{"fromVersion": r["base_version"], "toVersion": r.get("to_version"), "userNote": r.get("note"), "changes": [c["text"] for c in r.get("changes") or []], "unverified": r.get("unverified") or []}
            for r in revisions if r.get("status") == "completed"]
    last = {"targetVersion": run["target_version"], "attempts": [{"id": x["attempt_id"], "task": x.get("task_name"), "outcome": _OUTCOME[x["outcome"]]} for x in run.get("results") or [] if x.get("outcome") in _OUTCOME],
            "issues": [{k: x.get(k) for k in ("id", "severity", "title", "observed_fact", "impact")} for x in run.get("issues") or []]} if run else None
    text = fill(template, {"project_brief": project_brief, "acceptance_criteria": [{"id": c["id"], "description": c["description"]} for c in acceptance_criteria], "revisions": made, "last_run": last,
                           "human_testimonies": [{"id": t["id"], "quote": t["quote"]} for t in testimonies]})
    asked = ask(PROMPT, [{"type": "text", "text": text}], SCHEMA, lambda d: accept(d, run=run, testimonies=testimonies, final_version=final_version), agent=AGENT, state=state, mock=_MOCK)
    d = asked.value["draft"]
    sections = [("要解決的問題", d["problem"].strip()), ("給誰用", d["users"].strip()), (f"最終版本（第 {final_version} 版）做了什麼", d["solution"].strip()), ("內測結果", _results(run)),
                ("還沒驗證的事", _unverified(d["unverified"], run, testimonies, final_version, left_out))]
    return {"title": title, "sections": [{"title": a, "body": b} for a, b in sections], "requirements": asked.value["requirements"], "testimonies_left_out": left_out,
            "prompt_version": f"{PROMPT}-{version}", "models": asked.models, "cost_usd": asked.cost_usd}


_MOCK = {"problem": "（示意資料，未呼叫模型）", "users": "示意", "solution": "示意", "unverified": [],
         "requirements": [{"text": "示意需求", "acceptance": ["示意驗收條件"], "basis": {"issueIds": [], "attemptIds": [], "testimonyIds": []}}]}
