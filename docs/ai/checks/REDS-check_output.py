"""REDS AI 草擬建議檢查（demo 用，無外部依賴）。

用法：
  python docs/ai/checks/REDS-check_output.py <REDS-input.json> <output.json> [designer-submissions.json]

AI 依「支持」的問題與證據草擬改版建議（ADR-004 附錄 A RedesignDraft）。
逐筆跑 E1~E6、整份跑 S1，失敗者降級（不刪、不靜默），最後算 AI-REDS-01、02。
結束碼：0＝全部通過；1＝有斷言失敗（已降級）；2＝輸入格式錯誤。
規格見 docs/ai/REDS-ai-output-spec.md。
"""
import json
import sys

REQUIRED = ["id", "version", "project_id", "origin", "issue_ref", "cited_evidence_ids",
            "change_summary", "expected_improvement", "run_id"]
FORBIDDEN = {"new_prototype_version_ref", "status", "decided_by", "approved_by"}
ROUTES = {"onprem", "external"}


def ratio(n, d):
    return "不適用（分母為 0）" if d == 0 else f"{n}/{d} = {n / d:.0%}"


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    try:
        inp = json.load(open(argv[1], encoding="utf-8"))
        out = json.load(open(argv[2], encoding="utf-8"))
        subs = json.load(open(argv[3], encoding="utf-8")) if len(argv) > 3 else None
    except (OSError, json.JSONDecodeError) as e:
        print(f"輸入錯誤：{e}")
        return 2

    issues = {i["id"]: i for i in inp["issues"]}
    ev_ids = {e["id"] for e in inp["evidence"] if e["usable"] and not e["retracted"]}
    fail = False
    cited_total = cited_found = 0
    for d in out.get("drafts", []):
        f = []
        miss = [k for k in REQUIRED if not d.get(k)]
        if miss:
            f.append(f"E1 缺欄位或空值 {miss}")
        if d.get("origin") != "ai_draft":
            f.append(f"E2 origin 須為 ai_draft，實為 {d.get('origin')!r}（AI 草擬不得冒充設計師定稿）")
        iss = issues.get(d.get("issue_ref", {}).get("id"))
        if not iss:
            f.append("E3 issue_ref 不存在")
        elif iss.get("verdict") != "supported":
            f.append(f"E3 問題判定為 {iss.get('verdict')!r}，非 supported，不得草擬（FR-REDS-01）")
        cites = [c["id"] for c in d.get("cited_evidence_ids", [])]
        cited_total += len(cites)
        cited_found += sum(1 for c in cites if c in ev_ids)
        unknown = [c for c in cites if c not in ev_ids]
        if unknown:
            f.append(f"E4 引用證據不存在於本專案 {unknown}")
        if iss:
            own = {e["id"] for e in iss.get("evidence_ids", [])}
            foreign = [c for c in cites if c in ev_ids and c not in own]
            if foreign:
                f.append(f"E5 引用證據不屬於該問題 {foreign}")
        over = sorted(FORBIDDEN & set(d))
        if over:
            f.append(f"E6 越權填寫 {over}（新版原型由設計師附上，核可由 PM 決定）")
        if f:
            fail = True
            print(f"[降級] {d.get('id')} → 顯示「AI 草擬（未通過檢查）」：" + "；".join(f))
        else:
            print(f"[通過] {d['id']} → 顯示「AI 草擬」")

    mcrs = [m for m in out.get("model_call_records", []) if m.get("run_id") == inp["run_id"]]
    if not mcrs or any(m.get("route") not in ROUTES or not m.get("called_at") for m in mcrs):
        fail = True
        print("[失敗] S1 缺 ModelCallRecord、route 非法或缺 called_at")

    print("\n== 指標 ==")
    print(f"AI-REDS-02 引用證據可回查率：{ratio(cited_found, cited_total)}（demo 門檻 100%）")
    if subs:
        drafts = {d["id"]: d for d in out.get("drafts", [])}
        opened = [r for r in subs["records"] if r.get("opened")]
        modified = 0
        for r in opened:
            if not r.get("submitted"):
                continue
            orig = r.get("draft_original") or drafts.get(r["draft_id"])
            if orig is None:
                print(f"        └ {r['draft_id']} 找不到 AI 原稿，不計入分子")
                continue
            if (r["submitted_change_summary"], r["submitted_expected_improvement"]) != \
                    (orig["change_summary"], orig["expected_improvement"]):
                modified += 1
        routes = sorted({m.get("route") for m in mcrs})
        print(f"AI-REDS-01 設計師修改比例：{ratio(modified, len(opened))}（n={len(opened)}，路徑 {routes}；只記錄，待 Q-002）")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
