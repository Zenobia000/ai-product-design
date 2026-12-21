"""DIRC AI 分類檢查（demo 用，無外部依賴）。

用法：
  python docs/ai/checks/DIRC-check_output.py <DIRC-input.json> <output.json> [researcher-labels.json]

AI 把證據分成支持／反對／未知（ADR-004 附錄 A EvidenceStance）。
逐筆跑 D1~D5、整份跑 S1~S3，失敗者降級（不刪、不靜默），最後算 AI-DIRC-01、02。
結束碼：0＝全部通過；1＝有斷言失敗（已降級）；2＝輸入格式錯誤。
規格見 docs/ai/DIRC-ai-output-spec.md。
"""
import json
import sys
from collections import Counter

STANCES = {"support", "oppose", "unknown"}
FORBIDDEN_KEYS = {"outcome", "recommended_outcome", "decision", "hypothesis_status"}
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
        labels = json.load(open(argv[3], encoding="utf-8")) if len(argv) > 3 else None
    except (OSError, json.JSONDecodeError) as e:
        print(f"輸入錯誤：{e}")
        return 2

    ev = {e["id"]: e for e in inp["evidence"]}
    eligible = {i for i, e in ev.items() if e["usable"] and not e["retracted"]}
    cls = out.get("evidence_stances", [])
    counts = Counter(c.get("evidence_ref", {}).get("id") for c in cls)
    fail = False
    shown = {}          # evidence_id -> 畫面所屬類別
    traceable = 0
    for c in cls:
        eid = c.get("evidence_ref", {}).get("id")
        f = []
        if eid not in ev:
            f.append("D1 證據 ID 不存在於本專案（不顯示，只記錄）")
        elif eid not in eligible:
            f.append("D1 證據已撤回或不可用，不得分類")
        if counts[eid] > 1:
            f.append(f"D2 同一證據被分類 {counts[eid]} 次（三類須互斥，FR-DIRC-01）")
        if c.get("stance") not in STANCES:
            f.append(f"D3 stance 非法：{c.get('stance')!r}")
        if not (c.get("rationale") or "").strip():
            f.append("D4 rationale 為空")
        if c.get("origin") != "ai_observation":
            f.append(f"D5 origin 須為 ai_observation，實為 {c.get('origin')!r}")
        if c.get("kickoff_ref") != inp["kickoff_ref"] or c.get("run_id") != inp["run_id"]:
            f.append("D5 kickoff_ref 或 run_id 與本次分類不符")
        if eid in eligible and ev[eid].get("source_uri"):
            traceable += 1
        if f:
            fail = True
            print(f"[降級] {eid}: " + "；".join(f))
            if eid in eligible:
                shown[eid] = "unknown（AI 分類未通過檢查）"
        else:
            shown.setdefault(eid, c["stance"])
            print(f"[通過] {eid} → {c['stance']}")

    missing = sorted(eligible - set(counts))
    if missing:
        fail = True
        print(f"[失敗] S1 有可用證據未被分類 {missing}；畫面放入「未知（AI 未分類）」")
        for m in missing:
            shown[m] = "unknown（AI 未分類）"
    bad_keys = FORBIDDEN_KEYS & set(out)
    if bad_keys:
        fail = True
        print(f"[失敗] S2 輸出夾帶決策欄位 {sorted(bad_keys)}：方向決策只能由 PM 做，畫面忽略此欄")
    mcrs = [m for m in out.get("model_call_records", []) if m.get("run_id") == inp["run_id"]]
    if not mcrs or any(m.get("route") not in ROUTES or not m.get("called_at") for m in mcrs):
        fail = True
        print("[失敗] S3 缺 ModelCallRecord、route 非法或缺 called_at")

    print("\n== 畫面呈現（每筆可用證據恰屬一類） ==")
    for k in sorted(eligible):
        print(f"  {k}: {shown.get(k)}")

    print("\n== 指標 ==")
    print(f"AI-DIRC-02 可回查來源比例：{ratio(traceable, len(cls))}（分母＝AI 給出的分類項；demo 門檻 100%）")
    if labels:
        gold = {x["evidence_id"]: x["stance"] for x in labels["labels"]}
        ok_cls = {c["evidence_ref"]["id"]: c["stance"] for c in cls
                  if c.get("evidence_ref", {}).get("id") in eligible and counts[c["evidence_ref"]["id"]] == 1}
        judged = [k for k in gold if k in eligible]
        agree = [k for k in judged if ok_cls.get(k) == gold[k]]
        per = Counter(gold[k] for k in judged)
        print(f"AI-DIRC-01 與研究員一致率：{ratio(len(agree), len(judged))}（n={len(judged)}；研究員三類筆數 {dict(per)}；只記錄，待 Q-001）")
        if not labels.get("recorded_before_comparison"):
            print("        └ 警告：研究員判定未標示先判定後比對，01 不可採信")
    for m in mcrs:
        print(f"路徑：route={m.get('route')} tokens={m.get('tokens')} latency_ms={m.get('latency_ms')}")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
