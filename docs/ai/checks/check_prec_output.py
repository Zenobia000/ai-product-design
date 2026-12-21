"""PREC AI 輸出檢查（demo 用，無外部依賴）。

用法：
  python docs/ai/checks/check_prec_output.py <run-input.json> <output.json> [human-observations.json]

欄位名依 ADR-004 附錄 A（Issue、ModelCallRecord）。
對每筆 Issue 跑斷言 A1~A7，失敗的標上降級顯示（不刪除、不靜默展示）；
降級標示是檢查器的衍生結果，只印在檢查紀錄，不寫回 Issue（附錄 A 不含此欄）。
再跑 run 層斷言 R1~R3，最後算 AI-PREC-01~05。
結束碼：0＝全部通過；1＝有斷言失敗（已降級）；2＝輸入格式錯誤。
規格見 docs/ai/PREC-ai-output-spec.md。
"""
import json
import sys

AI_ORIGIN = "ai_observation"
OK_LABEL = "AI 觀察"
DEGRADED_LABEL = "AI 觀察（證據未通過檢查）"
REQUIRED = ["id", "version", "project_id", "origin", "title", "location", "steps",
            "trace_step_ids", "prototype_version_ref", "run_id", "evidence_ids"]
ROUTES = {"onprem", "external"}
MCR_REQUIRED = ["call_id", "run_id", "project_id", "sensitivity", "route", "tokens", "latency_ms", "cost", "outcome", "called_at"]


def ratio(num, den):
    return "不適用（分母為 0）" if den == 0 else f"{num}/{den} = {num / den:.0%}"


def check_issue(i, run_input):
    trace = {s["step_id"]: s for s in run_input["trace"]}
    fails = []
    missing = [k for k in REQUIRED if k not in i]
    if missing:
        fails.append(f"A1 缺欄位 {missing}")
    if i.get("origin") != AI_ORIGIN:
        fails.append(f"A2 origin 須為 {AI_ORIGIN}，實為 {i.get('origin')!r}")
    if not (i.get("location") and i.get("steps") and i.get("prototype_version_ref")):
        fails.append("A3 位置／步驟／版本有空值（AI-PREC-03）")
    if i.get("prototype_version_ref") != run_input["prototype_version_ref"]:
        fails.append("A4 prototype_version_ref 與預檢所選版本不符")
    ts = i.get("trace_step_ids") or []
    unknown = [s for s in ts if s not in trace]
    if not ts:
        fails.append("A5 trace_step_ids 為空")
    elif unknown:
        fails.append(f"A5 trace_step_ids 不在本次操作紀錄內：{unknown}")
    not_ok = [s for s in ts if s in trace and trace[s]["result"] != "ok"]
    if not_ok:
        fails.append(f"A6 引用未成功執行的步驟 {not_ok}")
    if i.get("evidence_ids"):
        fails.append("A7 預檢階段 evidence_ids 必須為空（AI 軌跡不得當真人證據）")
    if i.get("run_id") != run_input["run_id"]:
        fails.append("A1 run_id 與本次預檢不符")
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
    issues = output.get("issues", [])
    complete = 0
    for i in issues:
        fails = check_issue(i, run_input)
        if not any(f.startswith(("A1", "A3")) for f in fails):
            complete += 1
        if fails:
            any_fail = True
            print(f"[降級] {i.get('id')} → 顯示「{DEGRADED_LABEL}」：" + "；".join(fails))
        else:
            print(f"[通過] {i['id']} → 顯示「{OK_LABEL}」")

    # run 層
    not_ok = {s["step_id"] for s in run_input["trace"] if s["result"] != "ok"}
    reported = {s["step_id"] for s in output.get("incomplete_steps", [])}
    status = output.get("status")
    if not_ok and status == "DONE":
        any_fail = True
        print(f"[失敗] R1 有未完成步驟 {sorted(not_ok)} 卻標 DONE，畫面改顯示 PARTIAL（FR-PREC-12）")
    if not_ok - reported:
        any_fail = True
        print(f"[失敗] R2 未完成步驟未逐項列原因：{sorted(not_ok - reported)}")
    mcrs = [m for m in output.get("model_call_records", []) if m.get("run_id") == run_input["run_id"]]
    if not mcrs:
        any_fail = True
        print("[失敗] R3 本次預檢沒有 ModelCallRecord")
    for m in mcrs:
        miss = [k for k in MCR_REQUIRED if k not in m]
        if miss or m.get("route") not in ROUTES:
            any_fail = True
            print(f"[失敗] R3 {m.get('call_id')} 缺欄位 {miss} 或 route={m.get('route')!r} 不在 {sorted(ROUTES)}")

    print("\n== 指標 ==")
    print(f"AI-PREC-03 欄位完整率：{ratio(complete, len(issues))}（demo 門檻 100%）")
    if human:
        j = {x["issue_id"]: x["verdict"] for x in human["judgments"]}
        decidable = [k for k, v in j.items() if v in ("supported", "refuted")]
        supported = [k for k, v in j.items() if v == "supported"]
        routes = sorted({m.get("route") for m in mcrs})
        print(f"AI-PREC-01 真人確認率：{ratio(len(supported), len(decidable))}（n={len(decidable)}，路徑 {routes}；只記錄，待 Q-002）")
        print(f"AI-PREC-02 判定覆蓋率：{ratio(len(decidable), len(issues))}（只記錄，待 Q-002）")
        if not human.get("recorded_before_comparison"):
            print("        └ 警告：真人觀察未標示先記錄後比對，01／02 不可採信")
    print(f"AI-PREC-04 完成情形：{'PARTIAL' if (not_ok and status == 'DONE') else status}（只記錄，待 Q-004）")
    for m in mcrs:
        print(f"AI-PREC-05 路徑與成本：route={m.get('route')} tokens={m.get('tokens')} latency_ms={m.get('latency_ms')} cost={m.get('cost')} outcome={m.get('outcome')}（只記錄，待 Q-004／Q-005）")
    return 1 if any_fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
