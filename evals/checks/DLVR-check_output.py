"""DLVR AI 交付草稿檢查（demo 用，無外部依賴）。

用法：
  python evals/checks/DLVR-check_output.py <DLVR-input.json> <output.json> [pm-edits.json] [researcher-annotations.json]

AI 依採用決策與證據產生三份草稿（ADR-004 附錄 A Deliverable、RequirementItem）。
整份跑 L1、L2，逐份跑 L3~L5、L10（數字只能照抄），逐項需求跑L6~L9，失敗者降級（不刪、不靜默），
最後算 AI-DLVR-01（規則檢查）、02（需 PM 編輯紀錄）、03（需研究員標註）。
結束碼：0＝全部通過；1＝有斷言失敗（已降級）；2＝輸入格式錯誤。
規格見 docs/ai/DLVR-ai-output-spec.md。
"""
import json
import re
import sys

DOC_TYPES = {"exec_summary", "decision_report", "requirements"}
ADOPTION = {"adopt", "adjust", "defer", "end"}   # ADR-004 A.5 AdoptionOutcome
APPROVAL = {"approved", "rejected"}
CITE = re.compile(r"\[ev:([^\]@]+)(?:@(\d+))?\]")
IDENT = re.compile(r"[A-Za-z][A-Za-z0-9_-]*\d[A-Za-z0-9_-]*")   # v4、P1、dec-adopt-01 這類識別字不算數字陳述
LIST_MARK = re.compile(r"^\s*\d+\.\s", re.M)
NUM = re.compile(r"\d+(?:\.\d+)?")


def numbers_in_body(body):
    """內文中的數字陳述：去掉引用標記、識別字、有序清單編號後剩下的數字。"""
    t = LIST_MARK.sub("", CITE.sub("", body))
    return set(NUM.findall(IDENT.sub("", t)))


def ratio(n, d):
    return "不適用（分母為 0）" if d == 0 else f"{n}/{d} = {n / d:.0%}"


def key(r):
    return (r["id"], r["version"]) if r else None


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    try:
        inp = json.load(open(argv[1], encoding="utf-8"))
        out = json.load(open(argv[2], encoding="utf-8"))
        edits = json.load(open(argv[3], encoding="utf-8")) if len(argv) > 3 else None
        notes = json.load(open(argv[4], encoding="utf-8")) if len(argv) > 4 else None
    except (OSError, json.JSONDecodeError) as e:
        print(f"輸入錯誤：{e}")
        return 2

    ev = {e["id"]: e for e in inp["evidence"]}
    live_ev = {i for i, e in ev.items() if e["usable"] and not e["retracted"]}
    issues = {i["id"]: i for i in inp["issues"]}
    decisions = {d["id"]: d for d in (inp["adoption_decision"], inp["approval_decision"])}
    pvs = {key(p) for p in inp["prototype_versions"]}
    adopt = inp["adoption_decision"]
    fail = False

    docs = out.get("deliverables", [])
    present = {d.get("doc_type") for d in docs}
    if DOC_TYPES - present:
        fail = True
        print(f"[失敗] L1 缺草稿類型 {sorted(DOC_TYPES - present)}（FR-DLVR-01~03）；畫面顯示「未產生」，PM 可手寫")
    if adopt.get("outcome") not in ADOPTION:
        fail = True
        print(f"[失敗] L2 採用決策 outcome 非法 {adopt.get('outcome')!r}（應為 {sorted(ADOPTION)}）")
    elif adopt.get("outcome") != "adopt":
        fail = True
        print("[失敗] L2 依據的決策不是「採用」，不得產生交付草稿")
    appr = inp["approval_decision"]
    if appr.get("outcome") not in APPROVAL:
        fail = True
        print(f"[失敗] L2 方案核可決策 outcome 非法 {appr.get('outcome')!r}（應為 {sorted(APPROVAL)}）")
    elif appr.get("outcome") != "approved":
        fail = True
        print("[失敗] L2 方案核可決策不是 approved，需求項不得以它為核可依據")

    # L10 的允許數字：決策理由＋可用證據內容＋原型版本號（啟發式，見規格 §4）
    sources = [adopt.get("reason", "")] + [ev[i]["content"] for i in live_ev]
    allowed_nums = set(NUM.findall(" ".join(sources))) | {str(p["version"]) for p in inp["prototype_versions"]}
    items_total = items_traceable = 0
    for d in docs:
        f = []
        if d.get("source_decision_ref") != {"id": adopt["id"], "version": adopt["version"]}:
            f.append("L3 source_decision_ref 不是本次採用決策")
        if d.get("review_status") != "unreviewed":
            f.append(f"L4 review_status 須為 unreviewed，實為 {d.get('review_status')!r}（審核只能由 PM 做，FR-DLVR-04）")
        if d.get("origin") != "ai_draft":
            f.append(f"L4 origin 須為 ai_draft，實為 {d.get('origin')!r}（AI 草稿不得冒充人工撰寫）")
        cites = CITE.findall(d.get("body", ""))
        no_ver = [c for c, v in cites if not v]
        if no_ver:
            f.append(f"L5 引用未帶版本 {no_ver}（格式 [ev:<ID>@<版本>]）")
        bad = [f"{c}@{v}" for c, v in cites if v and (c not in live_ev or int(v) != ev[c]["version"])]
        if bad:
            f.append(f"L5 內文引用不存在、已撤回或版本不符的證據 {bad}")
        invented = sorted(numbers_in_body(d.get("body", "")) - allowed_nums)
        if invented:
            f.append(f"L10 內文數字 {invented} 不在決策理由或證據內容中（數字只能照抄證據）")
        if f:
            fail = True
            print(f"[降級] {d.get('id')}（{d.get('doc_type')}）→ 標「AI 草稿（未通過檢查）」：" + "；".join(f))
        else:
            print(f"[通過] {d.get('id')}（{d.get('doc_type')}）")

        for it in d.get("requirements", []) or []:
            items_total += 1
            g = []
            iss = issues.get((it.get("issue_ref") or {}).get("id"))
            evs = [e["id"] for e in it.get("evidence_ids") or []]
            dec = decisions.get((it.get("decision_ref") or {}).get("id"))
            if it.get("is_formal") is not False:
                g.append("L6 草稿階段 is_formal 必須為 false（正式需求須經 PM 審核）")
            if not iss:
                g.append("L7 issue_ref 不存在")
            if not evs or any(e not in live_ev for e in evs):
                g.append(f"L8 evidence_ids 空、不存在或已撤回 {[e for e in evs if e not in live_ev]}")
            elif iss and not set(evs) <= {e["id"] for e in iss["evidence_ids"]}:
                g.append(f"L8 evidence_ids 不屬於該問題 {sorted(set(evs) - {e['id'] for e in iss['evidence_ids']})}")
            if not dec:
                g.append("L9 decision_ref 缺或不存在")
            # AI-DLVR-01：問題、版本、測試證據、核可決策四項皆可解析
            version_ok = bool(iss) and key(iss.get("prototype_version_ref")) in pvs
            if iss and version_ok and evs and all(e in live_ev for e in evs) and dec:
                items_traceable += 1
            if g:
                fail = True
                print(f"    [降級] {it.get('item_id')}：" + "；".join(g))
            else:
                print(f"    [通過] {it.get('item_id')}")

    mcrs = [m for m in out.get("model_call_records", []) if m.get("run_id") == inp["run_id"]]
    if not mcrs or any(not m.get("called_at") for m in mcrs):
        fail = True
        print("[失敗] S1 缺 ModelCallRecord 或缺 called_at")

    print("\n== 指標 ==")
    print(f"AI-DLVR-01 需求草稿回查完整率：{ratio(items_traceable, items_total)}（demo 門檻 100%）")
    if edits:
        orig = {it["item_id"]: d["body"] for d in docs for it in (d.get("requirements") or [])}
        changed = sum(1 for e in edits["edited_requirements"] if e["item_id"] in orig)
        print(f"AI-DLVR-02 草稿人工修改率：{ratio(changed, items_total)}（需求項）；"
              f"其他草稿是否被改 {edits.get('edited_docs')}（只記錄，待 Q-006）")
    if notes:
        st = notes["statements"]
        ungrounded = [s for s in st if not s["grounded"]]
        print(f"AI-DLVR-03 無依據陳述率：{ratio(len(ungrounded), len(st))}（研究員抽樣，n={len(st)}；只記錄，待 Q-006）")
    for m in mcrs:
        print(f"路徑：route={m.get('route')} tokens={m.get('tokens')} latency_ms={m.get('latency_ms')}")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
