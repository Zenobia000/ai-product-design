"""PREC AI 輸出檢查（demo 用，無外部依賴）。

用法：
  python docs/ai/checks/check_prec_output.py <run-input.json> <output.json> [human-observations.json]

對每筆候選問題跑斷言 A1~A6，失敗的候選標上降級標示（不刪除、不靜默展示），
再跑 run 層斷言 R1~R2，最後算 AI-PREC-01~05。
結束碼：0＝全部通過；1＝有斷言失敗（已降級）；2＝輸入格式錯誤。
規格見 docs/ai/PREC-ai-output-spec.md。
"""
import json
import sys

AI_LABEL = "AI 觀察"
DEGRADED_LABEL = "AI 觀察（證據未通過檢查）"
FORBIDDEN_LABELS = {"已證實", "已證實問題", "確認問題", "verified"}
REQUIRED = ["candidate_id", "source_label", "location", "steps", "prototype_version_id", "evidence_ids", "summary"]


def ratio(num, den):
    return "不適用（分母為 0）" if den == 0 else f"{num}/{den} = {num / den:.0%}"


def check_candidate(c, run_input):
    step_ids = {s["step_id"] for s in run_input["trace"]}
    fails = []
    missing = [k for k in REQUIRED if k not in c]
    if missing:
        fails.append(f"A1 缺欄位 {missing}")
    if c.get("source_label") != AI_LABEL:
        fails.append(f"A2 來源標籤須為「{AI_LABEL}」，實為「{c.get('source_label')}」")
    if not (c.get("location") and c.get("steps") and c.get("prototype_version_id")):
        fails.append("A3 位置／步驟／版本有空值（AI-PREC-03）")
    if c.get("prototype_version_id") != run_input["prototype_version_id"]:
        fails.append("A4 原型版本與啟動時所選不符")
    ev = c.get("evidence_ids") or []
    if not ev:
        fails.append("A5 evidence_ids 為空")
    bad_ev = [e for e in ev if e not in step_ids]
    bad_steps = [s for s in (c.get("steps") or []) if s not in step_ids]
    if bad_ev or bad_steps:
        fails.append(f"A5 引用不在本次操作紀錄內：evidence={bad_ev} steps={bad_steps}")
    blocked = {s["step_id"] for s in run_input["trace"] if s["result"] != "ok"}
    if set(ev) & blocked:
        fails.append(f"A6 證據引用未成功執行的步驟 {sorted(set(ev) & blocked)}")
    return fails


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    try:
        run_input = json.load(open(argv[1], encoding="utf-8"))
        output = json.load(open(argv[2], encoding="utf-8"))
        human = json.load(open(argv[3], encoding="utf-8")) if len(argv) > 3 else None
    except (OSError, json.JSONDecodeError) as e:
        print(f"輸入錯誤：{e}")
        return 2

    any_fail = False
    cands = output.get("candidates", [])
    complete = 0
    for c in cands:
        fails = check_candidate(c, run_input)
        if not any(f.startswith("A3") or f.startswith("A1") for f in fails):
            complete += 1
        if fails:
            any_fail = True
            c["display_label"] = DEGRADED_LABEL
            print(f"[降級] {c.get('candidate_id')}: " + "；".join(fails))
        else:
            c["display_label"] = AI_LABEL
            print(f"[通過] {c['candidate_id']}")
        if c.get("source_label") in FORBIDDEN_LABELS:
            print(f"        └ 禁用標籤「{c['source_label']}」不得出現在畫面（FR-PREC-05）")

    # run 層
    not_ok = {s["step_id"] for s in run_input["trace"] if s["result"] != "ok"}
    reported = {s["step_id"] for s in output.get("incomplete_steps", [])}
    status = output.get("status")
    if not_ok and status == "DONE":
        any_fail = True
        print(f"[失敗] R1 有未完成步驟 {sorted(not_ok)} 卻標 DONE，應為 PARTIAL（FR-PREC-12）")
    if not_ok - reported:
        any_fail = True
        print(f"[失敗] R2 未完成步驟未逐項列原因：{sorted(not_ok - reported)}")
    if output.get("model_route", {}).get("assumption") is not True:
        any_fail = True
        print("[失敗] R3 model_route 未標 assumption=true（demo 單一路由假設須顯示）")

    print("\n== 指標 ==")
    print(f"AI-PREC-03 欄位完整率：{ratio(complete, len(cands))}（demo 門檻 100%）")
    if human:
        j = {x["candidate_id"]: x["verdict"] for x in human["judgments"]}
        decidable = [k for k, v in j.items() if v in ("supported", "not_supported")]
        supported = [k for k, v in j.items() if v == "supported"]
        print(f"AI-PREC-01 真人確認率：{ratio(len(supported), len(decidable))}（樣本 n={len(decidable)}；只記錄，待 Q-002）")
        print(f"AI-PREC-02 判定覆蓋率：{ratio(len(decidable), len(cands))}（只記錄，待 Q-002）")
        if not human.get("recorded_before_comparison"):
            print("        └ 警告：真人觀察未標示先記錄後比對，01／02 不可採信")
    print(f"AI-PREC-04 完成情形：{status}（只記錄，待 Q-004）")
    mr = output.get("model_route", {})
    print(f"AI-PREC-05 路徑與成本：path={mr.get('path')} tokens={mr.get('tokens')} latency_ms={mr.get('latency_ms')} cost={mr.get('cost')}（只記錄，待 Q-004／Q-005）")
    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
