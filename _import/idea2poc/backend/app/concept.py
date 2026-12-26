"""第 7 步概念書（唯讀、即時組、0 次 LLM）：只用已存在的 idea_brief／research_report／select_mvp 決定（以及有的話 persona_debate／evidence_report）。

規則（對照表 §0）：沒有資料的段落不編造——status 寫明 unverified／not_generated；每個 item 帶 source，畫面據此標「AI 推測／AI 模擬／真人驗證」；
數字只放程式數得出來的（stats）。
source：user｜research｜ai_guess｜ai_simulated｜human_verified｜None（不知道來源，畫面不貼標籤）。
"""
from __future__ import annotations

from typing import Optional

from backend.agents.common import place

from . import db


def _src(brief: dict, field: str) -> Optional[str]:
    return (brief.get("field_sources") or {}).get(field)


def _selected_mvp(pid: str) -> Optional[list[dict]]:
    """最新一次已決定、未被作廢的 select_mvp：回 [{id,title}]；還沒決定回 None。"""
    cps = [c for c in db.list_checkpoints(pid) if c["kind"] == "select_mvp" and c["status"] == "decided" and not c.get("superseded")]
    if not cps:
        return None
    cp = cps[-1]
    ids = set((cp.get("user_decision") or {}).get("option_ids") or [])
    return [{"id": o["id"], "title": o["label"]} for o in cp["options"] if o["id"] in ids]


def _pending_regenerated(pid: str) -> list[dict]:
    """停在 select_mvp 且這一版是重新產生的：回決定卡上的候選功能。
    正在重做時，停著的那張已作廢，拿它（上一次的結果）。"""
    cps = [c for c in db.list_checkpoints(pid) if c["kind"] == "select_mvp"]
    last = cps[-1] if cps else None
    if not last or not (last.get("context") or {}).get("regen_note"):
        return []
    redoing = (last.get("user_decision") or {}).get("option_ids") == ["regenerate"]
    return last["options"] if redoing or (last["status"] == "pending" and not last.get("superseded")) else []


SAID = {"support": "支持", "refute": "反駁", "reserved": "有保留", None: "提到"}


def _adopted(pid: str) -> bool:
    """使用者在真人證據頁選了「採納」。略過就不算，即使已經核可過證言（畫面承諾略過會標「尚未用真人驗證」）。"""
    cps = [c for c in db.list_checkpoints(pid) if c["kind"] == "evidence" and c["status"] == "decided" and not c.get("superseded")]
    return bool(cps) and (cps[-1].get("user_decision") or {}).get("option_ids") == ["adopt"]


def _hypotheses(debate: dict, evidence: Optional[dict]) -> tuple[list[dict], list[str]]:
    """辯論留下的假設，一條一項：(items, 要寫進「還沒驗證」的話)。evidence 只在使用者採納後才給。
    證言只靠擷取時標的 hypothesis_ids 連到假設，不用文字比對硬湊。人核可、支持、而且沒有人反駁，才標 human_verified；一位受訪者也算，所以對外只說「N 位受訪者支持」，不說已確認。"""
    hyps = [h for h in debate.get("hypotheses") or [] if h.get("text")]
    uploaded = {f["id"]: f.get("uploaded_at") or "" for f in (evidence or {}).get("files") or []}
    ids, made = {h["id"] for h in hyps}, debate.get("created_at") or ""
    said = [t for t in (evidence or {}).get("testimonies") or [] if t.get("review_status") == "verified"]

    def about(t: dict) -> set[str]:
        """這則證言說的是哪幾條假設。假設的編號每次辯論都從頭編，比這次辯論更早的資料指的不是這幾條。"""
        at = uploaded.get(t.get("file_id")) or ""
        return set() if at and made and at < made else ids & set(t.get("hypothesis_ids") or [])

    items, notes = [], []
    for n, h in enumerate(hyps, 1):
        mine = [t for t in said if h["id"] in about(t)]
        by = {k: [t for t in mine if t.get("stance") == k] for k in SAID}
        people = {k: len({t["respondent_label"] for t in v}) for k, v in by.items() if v}
        item = {"label": f"假設 {n}", "text": h["text"], "source": "ai_simulated"}
        if mine:
            item["testimonies"] = [{"id": t["id"], "quote": t["quote"], "respondent_label": t["respondent_label"], "stance": k} for k, v in by.items() for t in v]
        if by["support"] and not by["refute"]:
            item |= {"source": "human_verified", "evidence_count": people["support"]}
        if set(people) - {"support"}:
            (first, count), *rest = people.items()
            said_so = "、".join([f"{count} 位受訪者{SAID[first]}", *(f"{c} 位{SAID[k]}" for k, c in rest)])
            notes.append(f"假設「{h['text']}」：{said_so}{'' if item['source'] == 'human_verified' else '，說法不一' if by['support'] else '，還沒有人支持'}")
        items.append(item)
    if loose := sum(not about(t) for t in said):
        notes.append(f"有 {loose} 則已核可的證言，沒有對應到任何假設")
    return items, notes


def build(pid: str, regenerated: Optional[list[dict]] = None) -> Optional[dict]:
    """regenerated：重新產生後的候選功能（[{label, recommended}]）；不給就看停著的把關點。"""
    brief = db.get_artifact(pid, "idea_brief")
    if not brief:
        return None
    rr = db.get_artifact(pid, "research_report") or {}
    debate = db.get_artifact(pid, "persona_debate")
    evidence = db.get_artifact(pid, "evidence_report")
    chosen = _selected_mvp(pid)
    sugg = rr.get("mvp_suggestions") or []
    comps = rr.get("competitors") or []
    pains = rr.get("pain_points") or []
    adopted = evidence if evidence and _adopted(pid) else None
    human = any(t.get("review_status") == "verified" for t in (adopted or {}).get("testimonies") or [])
    hyp_items, hyp_notes = _hypotheses(debate or {}, adopted)

    users = [u for u in brief.get("target_users") or [] if u]
    pain_txt = [p for p in brief.get("pain_points") or [] if p]
    must = [m for m in brief.get("must_have") or [] if m]
    five = [
        {"key": "who", "text": "；".join(users) or None, "source": _src(brief, "target_users") if users else None},
        {"key": "when", "text": None, "source": None},          # 需求書沒有這一格：不編造
        {"key": "where", "text": None, "source": None},
        {"key": "what", "text": (pain_txt[0] if pain_txt else None), "source": _src(brief, "pain_points") if pain_txt else None},
        {"key": "why", "text": "；".join(pain_txt) or None, "source": _src(brief, "pain_points") if pain_txt else None},
        {"key": "how", "text": "；".join(must) or None, "source": _src(brief, "must_have") if must else None},
    ]
    sections = []
    one = brief.get("one_liner")
    sections.append({"id": "one_liner", "title": "一句話概念與痛點", "status": "partial" if any(f["text"] is None for f in five) else "ready",
                     "items": ([{"label": "一句話概念", "text": one, "source": None}] if one else [])})
    aud = [{"label": "目標客群", "text": u, "source": _src(brief, "target_users")} for u in users]
    if debate:
        aud += [{"label": p.get("name", "Persona"), "text": f"{p.get('role', '')}：{p.get('background', '')}".strip("："), "source": "ai_simulated"}
                for p in debate.get("personas") or []]
    sections.append({"id": "audience", "title": "目標受眾與使用情境", "status": "ready" if debate else ("partial" if aud else "unverified"), "items": aud})
    value = []
    opp = rr.get("opportunities") or []
    if opp:
        value.append({"label": "和現有做法的差別", "text": opp[0], "kind": "statement", "source": "research"})
        value += [{"label": f"機會 {i}", "text": o, "kind": "highlight", "source": "research"} for i, o in enumerate(opp[1:], 2)]
    for c in comps:
        w = "、".join(c.get("weaknesses") or [])
        if w:
            value.append({"label": c.get("name", "競品"), "text": w, "kind": "highlight", "source": "research" if c.get("url") else "ai_guess"})
    sections.append({"id": "value", "title": "價值主張與差異化", "status": "ready" if value else "unverified", "items": value})
    sections.append({"id": "feasibility", "title": "可行性三向檢核", "status": "not_generated", "items": []})
    road = [{"label": s.get("title", ""), "text": s.get("rationale", ""), "group": s.get("priority", "should"), "source": "research"} for s in sugg]
    sections.append({"id": "roadmap", "title": "Roadmap（依研究報告的建議）", "status": "ready" if road else "unverified", "items": road})
    mvp_items = []
    if chosen is not None:
        ids = {m["id"] for m in chosen}
        mvp_items += [{"label": m["title"], "text": "這次要做", "kind": "do", "source": "user"} for m in chosen]
        mvp_items += [{"label": s.get("title", ""), "text": "這次不做", "kind": "dont", "source": "user"} for s in sugg if s.get("id") not in ids]
    elif rows := (_pending_regenerated(pid) if regenerated is None else regenerated):
        # 重新產生只改候選功能；不寫進來的話，概念書看起來完全沒變
        mvp_items += [{"label": o["label"], "text": "建議做（還沒選）" if o.get("recommended") else "建議先不做（還沒選）",
                       "kind": "do" if o.get("recommended") else "dont", "source": "research"} for o in rows]
    else:
        mvp_items += [{"label": s.get("title", ""), "text": "研究報告建議（還沒選）", "kind": "do" if s.get("priority") == "must" else "dont",
                       "source": "research"} for s in sugg]
    for ac in brief.get("acceptance_criteria") or []:
        mvp_items.append({"label": ac.get("id", ""), "text": ac.get("description", ""), "kind": "ac", "source": None})
    sections.append({"id": "mvp", "title": "MVP 範圍與驗收", "status": "ready" if chosen else ("partial" if mvp_items else "unverified"), "items": mvp_items})
    sections.append({"id": "risks", "title": "人機協作與風險控管", "status": "not_generated", "items": []})
    if hyp_items:
        done = sum(i["source"] == "human_verified" for i in hyp_items)
        sections.append({"id": "hypotheses", "title": "要驗證的假設", "status": "ready" if done == len(hyp_items) else "partial" if done else "unverified", "items": hyp_items})

    unverified = []
    for field, label in (("target_users", "目標客群"), ("pain_points", "想解決的問題"), ("must_have", "必要功能"), ("constraints", "限制")):
        if _src(brief, field) == "ai_guess" and brief.get(field):
            unverified.append({"text": f"{label}是 AI 先假設的，使用者沒有明說：{'；'.join(map(str, brief[field]))}", "reason": "ai_guess"})
    for a in brief.get("assumptions") or []:
        if a.get("source") == "ai_guess":
            unverified.append({"text": a.get("text", ""), "reason": "ai_guess"})
    no_quote = [p.get("summary", "") for p in pains if not [e for e in p.get("evidence") or [] if e.get("source_type") != "AI推測"]]
    for s in no_quote:
        unverified.append({"text": f"痛點「{s}」沒有真實引用（AI 推測）", "reason": "ai_guess"})
    for q in brief.get("open_questions") or []:
        unverified.append({"text": q, "reason": "open_question"})
    if debate:
        unverified.append({"text": "Persona 辯論是 AI 模擬的，不是真人說的", "reason": "simulated"})
    for c in place.constraints(brief):
        if str(c).startswith("POC 以模擬方式呈現："):
            unverified.append({"text": str(c)[len("POC 以模擬方式呈現："):], "reason": "simulated"})
    unverified += [{"text": x, "reason": "no_human_evidence"} for x in hyp_notes]
    if not human:
        unverified.append({"text": "目前沒有任何真人資料驗證這份概念書（沒有採納已核可的訪談或問卷回覆）", "reason": "no_human_evidence"})

    items = [i for s in sections if s["id"] != "hypotheses" for i in s["items"]]      # 假設另外計數，不讓「有研究依據 x／y 項」的 y 變大
    stats = {"items": len(items), **{k: sum(1 for i in items if i.get("source") == k) for k in ("user", "research", "ai_guess", "ai_simulated")},
             "hypotheses": len(hyp_items), "human_verified": sum(1 for i in hyp_items if i["source"] == "human_verified"),
             "unknown_source": sum(1 for i in items if i.get("source") is None)}
    return {"version": 1, "project_id": pid,
            "built_from": {"brief_version": brief.get("version"), "research_version": rr.get("version"),
                           "mvp_selected": [m["title"] for m in chosen] if chosen is not None else None,
                           "persona_debate_version": (debate or {}).get("version"), "evidence_version": (evidence or {}).get("version")},
            "quality_warnings": [str(w) for w in brief.get("quality_warnings") or [] if str(w).strip()],
            "five_w1h": five, "sections": sections, "unverified": unverified, "stats": stats}
