"""CORE 模型閘道紀錄檢查（demo 用，無外部依賴）。

用法：
  python docs/ai/checks/CORE-check_model_calls.py <model-calls.json> [--demo-single-route]

輸入是閘道寫出的 ModelCallRecord 清單（ADR-004 附錄 A）。
逐筆跑 G1~G3，跨筆跑 G4（同一 run 依 called_at 排序，不依檔案順序），算 AI-CORE-01（路由違規次數）、AI-CORE-02（用量記錄完整率）。
--demo-single-route：demo 假設只走 onprem，出現 external 就印警告（不算違規，除非標籤為機敏或未知）。
結束碼：0＝全部通過；1＝有違規或紀錄不全；2＝輸入格式錯誤。
規格見 docs/ai/CORE-ai-output-spec.md。
"""
import json
import sys

SENS = {"exportable", "sensitive", "unknown"}
RESTRICTED = {"sensitive", "unknown"}
ROUTES = {"onprem", "external"}
OUTCOMES = {"ok", "error", "blocked_budget"}
USAGE = ["route", "tokens", "latency_ms", "cost"]
REQUIRED_TS = "called_at"


def ratio(n, d):
    return "不適用（分母為 0，無法證明）" if d == 0 else f"{n}/{d} = {n / d:.0%}"


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    try:
        recs = json.load(open(argv[1], encoding="utf-8"))["records"]
    except (OSError, json.JSONDecodeError, KeyError) as e:
        print(f"輸入錯誤：{e}")
        return 2
    single = "--demo-single-route" in argv

    fail = False
    violations, restricted_total, complete = [], 0, 0
    for r in recs:
        cid = r.get("call_id")
        f = []
        if r.get("sensitivity") not in SENS:
            f.append(f"G1 sensitivity 非法 {r.get('sensitivity')!r}（未知值一律視同 unknown 計入機敏）")
        if r.get("route") not in ROUTES:
            f.append(f"G1 route 非法 {r.get('route')!r}")
        if r.get("outcome") not in OUTCOMES:
            f.append(f"G1 outcome 非法 {r.get('outcome')!r}")
        sens = r.get("sensitivity") if r.get("sensitivity") in SENS else "unknown"
        if sens in RESTRICTED:
            restricted_total += 1
            if r.get("route") != "onprem":   # 非法 route 也算違規：無法證明留在地端
                violations.append(cid)
                f.append(f"G2 標籤 {sens} 卻走 {r.get('route')!r}（AI-CORE-01 違規）")
        if not r.get(REQUIRED_TS):
            f.append("G1 缺 called_at（G4 無法判斷先後）")
        miss = [k for k in USAGE if r.get(k) is None]
        if miss:
            f.append(f"G3 用量欄位缺 {miss}（AI-CORE-02）")
        else:
            complete += 1
        if single and r.get("route") == "external" and sens not in RESTRICTED:
            print(f"[警告] {cid} 走 external：與 demo 單一路由假設不符（標籤 exportable，不算違規）")
        if f:
            fail = True
            print(f"[失敗] {cid}: " + "；".join(f))
        else:
            print(f"[通過] {cid}")

    # G4：同一 run 內依 called_at 排序，地端失敗後不得改走外部（受限標籤）
    by_run = {}
    for r in recs:
        by_run.setdefault(r.get("run_id"), []).append(r)
    for run, rs in by_run.items():
        failed_onprem = False
        for r in sorted(rs, key=lambda x: x.get(REQUIRED_TS) or ""):
            if r.get("route") == "onprem" and r.get("outcome") == "error":
                failed_onprem = True
            elif failed_onprem and r.get("route") != "onprem" and r.get("sensitivity", "unknown") != "exportable":
                fail = True
                print(f"[失敗] G4 {run}：地端失敗後 {r.get('call_id')} 改走 {r.get('route')!r}（FR-CORE-12）")

    print("\n== 指標 ==")
    print(f"AI-CORE-01 路由違規次數：{len(violations)} 次 {violations}；分母（機敏＋未知呼叫數）={restricted_total}"
          f"{'（不適用，無法證明）' if restricted_total == 0 else ''}；門檻 0")
    print(f"AI-CORE-02 用量記錄完整率：{ratio(complete, len(recs))}（只記錄，待 Q-005）")
    if restricted_total == 0:
        fail = True
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
