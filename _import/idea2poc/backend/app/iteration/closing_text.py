"""結案 PRD 裡由程式寫的部分：哪些算證據、每一段的來源、所有數字，以及哪些還沒測過。AI 只寫敘述，不寫來源。

草稿（AI 或假 AI 交的）：
{problem, problemBasis, users, solution, unverified[], requirements[{text, acceptance[], basis}]}
basis 只能填 index() 給的編號。問題編號每一輪都從 iss_01 開始，所以另外編成「R2-P1」（第 2 輪的問題 1），不會混到別輪。
"""
from __future__ import annotations

import json
from typing import Any, Iterable, NamedTuple, Optional

from ..testing import ai
from ..testing.schemas import doubted
from .schemas import PrdRequirement, PrdSection

NONE = "沒有資料"
OUTCOME = {"completed": "完成", "not_completed": "沒有完成"}
SEVERITY = {"blocker": "阻斷", "major": "重大阻礙", "minor": "輕微困擾"}
KINDS = ("issueIds", "attemptIds", "testimonyIds", "criterionIds")
SEND_CHARS = 60_000                 # 內測結果、改版紀錄與真人證言各自最多送出的字數；超過就只送最近的（假設值，還沒用真 AI 量過）
STANCE = {"support": "支持", "refute": "反駁", "reserved": "有保留"}      # 擷取時標的、使用者核可過的立場（對那條假設，不是對這項需求）
_DEVICE = {"mobile": "手機"}


class Proof(NamedTuple):
    label: str                      # 給人看的來源
    evidence: list[str]
    run_id: Optional[str] = None
    who: str = ""                   # 真人證言才有：受訪者。label 是立場，寫出來時才數人頭


def may_send(testimony: dict) -> bool:
    """真人說的話能不能送到雲端 AI。只在這裡判斷。

    只限 MVP：資料全是虛構的，不另外問同意（使用者 2026-12-25 決定），所以核可過就能送，沒有標明的舊資料也一樣；明確標了不同意的仍不送。
    正式環境用真實資料前（D-006），把最後的條件改回 `is True`。"""
    return testimony.get("review_status") == "verified" and testimony.get("external_ok") in (None, True)


def _at(run: dict) -> str:
    return f"第 {run['round']} 輪內測（第 {run['target_version']} 版）"


def _valid(run: dict) -> list[dict]:
    return [x for x in run.get("results") or [] if x.get("outcome") in OUTCOME]


_CLAIM = {"gave_up": "說放棄", "blocked": "說卡住了"}      # 成功條件都符合，但人設說自己沒有做完


def _unsure(x: dict) -> bool:
    return doubted(x["outcome"], x.get("persona_claim"))


def outcome_text(x: dict) -> str:
    return f"條件符合，但人設{_CLAIM[x['persona_claim']]}" if _unsure(x) else OUTCOME[x["outcome"]]


def _done(rows: list[dict], everyone: list[dict]) -> str:
    """「完成 2 次」；有人設說自己沒有做完時是「條件符合 2 次（其中 1 位說放棄）」。一位人設有好幾個任務時，單位是「次」，和報告相同。"""
    n, unsure = sum(x["outcome"] == "completed" for x in rows), [x["persona_claim"] for x in rows if _unsure(x)]
    unit = "次" if len({x.get("persona_id") for x in everyone}) < len(everyone) else "位"
    said = "、".join(f"{unsure.count(claim)} {unit}{word}" for claim, word in _CLAIM.items() if claim in unsure)
    return f"條件符合 {n} 次（其中 {said}）" if said else f"完成 {n} 次"


def _recent(rows: list[dict]) -> list[dict]:
    """最近的幾筆，總長不超過 SEND_CHARS；最近一筆一定保留。"""
    out: list[dict] = []
    size = 0
    for r in reversed(rows):
        size += len(json.dumps(r, ensure_ascii=False))
        if out and size > SEND_CHARS:
            break
        out.append(r)
    return out[::-1]


def sent_runs(i: ai.ClosingIn) -> list[dict]:
    """交給 AI 的幾輪。程式寫的「內測結果」仍列出每一輪。"""
    return _recent([{**r, "results": [{k: x.get(k) for k in ("task_name", "outcome", "persona_claim", "evidence_ids")} for x in r.get("results") or []],
                     "issues": [{k: x.get(k) for k in ("id", "severity", "title", "observed_fact", "impact", "recommendation", "evidence_ids")} for x in r.get("issues") or []]} for r in i.runs])


def sent_testimonies(i: ai.ClosingIn) -> list[dict]:
    """可以外送的證言，只留編號與原話。"""
    return _recent([{"id": t["id"], "quote": t["quote"]} for t in i.human_testimonies if may_send(t)])


def index(i: ai.ClosingIn) -> dict[str, dict[str, Proof]]:
    """basis 的欄位 → 編號 → 依據。"""
    out: dict[str, dict[str, Proof]] = {k: {} for k in KINDS}
    for r in sent_runs(i):
        for n, x in enumerate(r.get("issues") or [], 1):
            out["issueIds"][f"R{r['round']}-P{n}"] = Proof(f"{_at(r)}的問題「{x['title']}」", x.get("evidence_ids") or [], r["run_id"])
        for n, x in enumerate(_valid(r), 1):
            out["attemptIds"][f"R{r['round']}-A{n}"] = Proof(
                f"{_at(r)}：任務「{x.get('task_name') or ''}」{outcome_text(x)}" if _unsure(x) else f"{_at(r)}：模擬使用者{OUTCOME[x['outcome']]}任務「{x.get('task_name') or ''}」", x.get("evidence_ids") or [], r["run_id"])
    said = {t["id"]: t for t in i.human_testimonies}
    out["testimonyIds"] = {t["id"]: Proof(STANCE.get(said[t["id"]].get("stance"), "提到"), [t["id"]], who=said[t["id"]].get("respondent_label") or t["id"]) for t in sent_testimonies(i)}
    out["criterionIds"] = {c["id"]: Proof(f"概念書的驗收條件「{c['description']}」", []) for c in i.product.acceptance_criteria}
    return out


def unknown(basis: dict, known: dict[str, dict[str, Proof]]) -> list[str]:
    return [x for k, ids in basis.items() for x in ids if x not in known.get(k, {})]


def _proofs(basis: dict, known: dict[str, dict[str, Proof]], *kinds: str) -> list[Proof]:
    return [known[k][x] for k in kinds for x in dict.fromkeys(basis.get(k) or []) if x in known[k]]


def _labels(proofs: Iterable[Proof]) -> list[str]:
    """真人證言寫「N 位受訪者支持」：人數由程式數，不寫成「真人確認」。"""
    proofs, people = list(proofs), {}
    for p in proofs:
        if p.who:
            people.setdefault(p.label, set()).add(p.who)
    return list(dict.fromkeys(f"{len(people[p.label])} 位受訪者{p.label}（使用者核可的證言）" if p.who else p.label for p in proofs))


def requirement(n: int, r: dict, i: ai.ClosingIn, known: dict[str, dict[str, Proof]]) -> PrdRequirement:
    """真人優先；模擬的內測永遠不會標成真人；沒有引用任何紀錄就是 AI 自己的推測。"""
    human, tested = _proofs(r["basis"], known, "testimonyIds"), _proofs(r["basis"], known, "issueIds", "attemptIds")
    last = next((x["run_id"] for x in reversed(i.runs) if x["run_id"] in {p.run_id for p in tested}), None)      # 引用好幾輪時，連結到最近的一輪
    source, evidence = ("human_evidence", human) if human else ("ai_test", [p for p in tested if p.run_id == last]) if tested else ("ai_inference", [])
    said = _labels([*human, *tested, *_proofs(r["basis"], known, "criterionIds")])
    return PrdRequirement(id=f"REQ-{n}", text=r["text"].strip(), source=source, acceptance=[x.strip() for x in r["acceptance"] if x.strip()], version=i.final_version,
                          run_id=last if source == "ai_test" else None, evidence_ids=list(dict.fromkeys(e for p in evidence for e in p.evidence)),
                          basis="；".join(said) or "沒有直接對應的紀錄")


# ---------------------------------------------------------------- 各段內容
def _with_source(body: str, *sources: str) -> str:
    if body.strip().rstrip("。") == NONE:           # 沒有資料就沒有來源
        return f"{NONE}。"
    return f"{body}\n來源：{'；'.join(dict.fromkeys(sources))}"


def _names(rows: list) -> str:
    return "、".join(dict.fromkeys(rows)) or "沒有列出"


def _features(i: ai.ClosingIn) -> str:
    if not i.features:
        return f"{NONE}：{'上傳的網站沒有功能清單' if i.product.source == 'upload' else '這一版沒有功能清單'}。"
    return _with_source("\n".join(f"- {label}：{_names(i.features.get(k) or [])}" for k, label in (("usable", "可以試用"), ("simulated", "以模擬方式呈現"), ("not_implemented", "還沒有做"))),
                        f"第 {i.final_version} 版原型的功能清單")


def completed(i: ai.ClosingIn) -> list[dict]:
    return [r for r in i.revisions if r.get("status") == "completed"]


def included(i: ai.ClosingIn) -> list[dict]:
    """最終版本真的包含的改版：從最終版本沿著「從哪一版改來」往回找。改選另一案、重新上傳或退回重做之後，之前的改版就不在裡面。"""
    by, out, v = {r["to_version"] or r.get("made_version"): r for r in i.revisions if r.get("status") == "completed" or r.get("made_version")}, [], i.final_version
    while (r := by.pop(v, None)) is not None:            # 用過就拿掉，紀錄有問題也不會繞圈
        if r["status"] == "completed":                   # 沒改到內容的那次也會多一版：經過它繼續往回找，但不算做了什麼
            out.append(r)
        v = r["base_version"]
    return out[::-1]


def sent_revisions(i: ai.ClosingIn) -> list[dict]:
    return _recent(included(i))


def _unrecorded(i: ai.ClosingIn) -> list[str]:
    """0→1 原型階段改出來的版本：沒有改版紀錄，但不能說沒有改過。沒有說明的連在一起寫。"""
    known, lines, bare = {r.get("to_version") or r.get("made_version") for r in i.revisions}, [], []

    def flush() -> None:
        if bare:
            lines.append(f"{'、'.join(f'第 {v} 版' for v in bare)}：在開發原型時修改，這裡沒有逐項紀錄。")
            bare.clear()
    for v in range(2, i.final_version + 1):
        if v in known:
            flush()
        elif said := " ".join(i.version_notes.get(v, "").split()):
            flush()
            lines.append(f"第 {v} 版：在開發原型時修改。使用者寫的說明：「{said}」")
        else:
            bare.append(v)
    flush()
    return lines


def _revisions(i: ai.ClosingIn) -> str:
    kept = [r["to_version"] for r in included(i)]
    lines, titles = [], {(r["run_id"], x["id"]): f"{_at(r)}的問題「{x['title']}」" for r in i.runs for x in r.get("issues") or []}
    if i.product.source != "upload":
        lines += _unrecorded(i)
    for r in i.revisions:
        if r.get("status") != "completed":
            if r.get("made_version"):
                lines.append(f"第 {r['made_version']} 版：沒有改到內容，和第 {r['base_version']} 版相同。")
            continue
        lines.append(f"第 {r['base_version']} 版 → 第 {r['to_version']} 版：" + ("" if r["to_version"] in kept else "（沒有包含在最終版本）"))
        if r.get("source") == "direct" or not r.get("changes"):
            lines.append(f"- 使用者要求的修改：{r.get('note') or NONE}")
        for c in r.get("changes") or []:
            why = [titles[k] for k in ((r.get("run_id"), x) for x in c.get("issue_ids") or []) if k in titles]
            lines.append(f"- 改了：{c['text']}" + (f"（依據{'、'.join(why)}）" if why else ""))
        lines += [f"- 沒有做到：{x['text']}（{x['reason']}）" for x in r.get("not_done") or []]
        lines += [f"- 先前的修正可能沒有保留：{x.get('text') or f'第 {x["version"]} 版的修正'}" for x in r.get("lost_fixes") or []]
        if r.get("acceptance_verdict") == "fail":
            lines.append("- 自動驗收沒有通過。")
    if i.product.source == "upload":
        made = {r["to_version"] for r in completed(i)}
        lines += [f"第 {v} 版：使用者重新上傳的檔案，沒有修改內容的紀錄。" for v in range(2, i.final_version + 1) if v not in made]
    return _with_source("\n".join(lines), "改版紀錄") if lines else f"{NONE}：這個專案沒有改版紀錄。"


def _round(r: dict) -> list[str]:
    every, rows, name = len(r.get("results") or []), _valid(r), f"第 {r['round']} 輪，測第 {r['target_version']} 版（{_DEVICE.get(r.get('device') or '', '電腦')}尺寸）："
    if not every:
        return [name + ("到花費上限暫停了，這份文件沒有包含它的結果。" if r.get("status") == "paused_budget" else "沒有結果。")]
    odd = every - len(rows)
    lines = [f"{name}共 {every} 次嘗試，{_done(rows, r["results"])}，沒有完成 {sum(x['outcome'] == 'not_completed' for x in rows)} 次"
             + (f"，另外 {odd} 次沒有有效結果" if odd else "") + "。" + ("這一輪提早停止。" if r.get("status") == "stopped" else "")]
    lines += [f"- 問題 {n}：{x['title']}（{SEVERITY.get(x['severity'], x['severity'])}）" for n, x in enumerate(r.get("issues") or [], 1)]
    if r.get("analysis") != "completed":
        lines.append("- 這一輪的問題沒有整理完成，不代表沒有問題。")
    elif not r.get("issues"):
        lines.append("- 沒有列出問題，不代表網站沒有問題。")
    return lines


def _results(i: ai.ClosingIn) -> str:
    if not i.runs:
        return f"{NONE}：這個專案沒有做過內測。"
    return _with_source("\n".join(["以下是 AI 模擬的使用者操作的結果，不是真人。", *(x for r in i.runs for x in _round(r))]), *(f"{_at(r)}報告" for r in i.runs))


def _unverified(items: list[str], i: ai.ClosingIn, left_out: int) -> str:
    said, last, people = [], next((r for r in reversed(i.runs) if _valid(r)), None), any(may_send(t) for t in i.human_testimonies)
    if last and last["target_version"] != i.final_version:
        said.append(f"最後一次有結果的內測測的是第 {last['target_version']} 版，第 {i.final_version} 版還沒有測過。")
    if last and last.get("preview_ai_off"):
        said.append("內測時原型裡的 AI 功能是關的，AI 的回答還沒有測過。")
    skipped, older = [r["round"] for r in i.runs][:len(i.runs) - len(sent_runs(i))], len(included(i)) - len(sent_revisions(i))
    if skipped:
        said.append(f"內測輪數太多，AI 整理敘述與需求時沒有看第 {skipped[0]}{f' 到 {skipped[-1]}' if len(skipped) > 1 else ''} 輪；這幾輪只列在「內測結果」。")
    if older:
        said.append(f"改版次數太多，AI 整理敘述時沒有看最早的 {older} 次；這幾次只列在「改版紀錄」。")
    if unseen := sum(may_send(t) for t in i.human_testimonies) - len(sent_testimonies(i)):
        said.append(f"真人證言太多，AI 整理時沒有看較早的 {unseen} 則。")
    if left_out:
        said.append(f"有 {left_out} 則真人證言沒有納入：還沒核可、沒有通過審核，或標明不同意送到雲端 AI。")
    if not people:
        said.append("這份文件沒有引用任何真人證言。" if left_out else "還沒有真人測試或真人證言。")
    elif i.runs:
        said.append("真人證言來自訪談或上傳的資料，不是真人操作這個版本的結果。")
    return "\n".join(f"- {x}" for x in dict.fromkeys([*said, *(x.strip() for x in items if x.strip())]))


def build(i: ai.ClosingIn, draft: dict, **paid: Any) -> ai.ClosingOut:
    known, v = index(i), i.final_version
    left_out = sum(not may_send(t) for t in i.human_testimonies)
    brief = "概念書" if i.product.source == "prototype" else "上傳時填的說明"
    made = [f"第 {r['base_version']} 版到第 {r['to_version']} 版的改版紀錄" for r in included(i)]
    unsaid = not i.product.summary.strip()          # 上傳時沒有寫說明：給誰用就是沒有資料，不讓 AI 猜
    cited = _labels(_proofs(draft["problemBasis"], known, "testimonyIds", "issueIds", "attemptIds", "criterionIds"))
    problem = f"{NONE}：上傳時沒有寫說明。" if unsaid and not cited else _with_source(draft["problem"].strip(), *([] if unsaid else [brief]), *cited)
    sections = [("要解決的問題", problem),
                ("給誰用", f"{NONE}：上傳時沒有寫說明。" if unsaid else _with_source(draft["users"].strip(), brief)),
                (f"最終版本（第 {v} 版）做了什麼", _with_source(draft["solution"].strip(), *([] if unsaid else [brief]), *([f"第 {v} 版原型的功能清單"] if i.features else []), *made) if made or i.features or not unsaid
                 else f"{NONE}：沒有說明，也沒有改版紀錄。"),
                (f"原型功能（第 {v} 版）", _features(i)), ("改版紀錄", _revisions(i)), ("內測結果（模擬使用者）", _results(i)),
                ("還沒驗證的事", _with_source(_unverified(draft["unverified"], i, left_out), "程式核對紀錄", *(["AI 依改版與內測紀錄整理"] if any(x.strip() for x in draft["unverified"]) else [])))]
    if i.note.strip():
        sections.append(("產生這份文件時加註的意見", _with_source(i.note.strip(), "使用者填寫（原文，不是測試結果）")))
    return ai.ClosingOut(title=i.product.title, sections=[PrdSection(title=a, body=b) for a, b in sections], testimonies_left_out=left_out,
                         requirements=[requirement(n, r, i, known) for n, r in enumerate(draft["requirements"], 1)], **paid)


def _can(i: ai.ClosingIn) -> list[str]:
    """有功能清單就只說清單裡的；概念書的主要功能不一定都做了。"""
    f = i.features or {}
    return [f"{label}：{_names(f[k])}" for k, label in (("usable", "可以試用"), ("simulated", "以模擬方式呈現")) if f.get(k)]


def plain_draft(i: ai.ClosingIn) -> dict:
    """假 AI 用：不呼叫模型，只把專案自己的資料照順序排好。"""
    def lines(label: str) -> str:
        return next((x.split("：", 1)[1] for x in i.product.summary.splitlines() if x.startswith(label + "：")), "")
    issues = [(f"R{r['round']}-P{n}", x) for r in sent_runs(i) for n, x in enumerate(r.get("issues") or [], 1)]
    basis = dict.fromkeys(KINDS, [])
    wants = [{"text": f"解決「{x['title']}」", "acceptance": [x.get("recommendation") or "重新測試時不再出現這個問題"], "basis": {**basis, "issueIds": [k]}} for k, x in issues]
    wants += [{"text": c["description"], "acceptance": ["試用時可以照這句話做到"], "basis": {**basis, "criterionIds": [c["id"]]}} for c in i.product.acceptance_criteria]
    done = [c["text"] for r in included(i) for c in r.get("changes") or []] + [r["note"] for r in included(i) if not r.get("changes") and r.get("note")]
    return {"problem": lines("想解決的問題") or i.product.summary.strip() or NONE, "problemBasis": {**basis, "issueIds": [k for k, _ in issues[:1]], "testimonyIds": [x["id"] for x in sent_testimonies(i)]}, "users": lines("目標客群") or NONE,
            "solution": "；".join([*done, *_can(i)]) or lines("主要功能") or "沒有改版，維持原本的內容。",
            "unverified": ["這份文件由示範用的假 AI 依專案紀錄排列，沒有呼叫模型。", *(u for r in included(i) for u in r.get("unverified") or [])],
            "requirements": wants[:12] or [{"text": f"維持「{i.product.title}」目前的功能", "acceptance": ["網站可以打開"], "basis": basis}]}
