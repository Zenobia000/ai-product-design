"""ONPR（地端機敏分析）輸出檢查（demo 用，無外部依賴）。

用法：
  python evals/checks/ONPR-check_output.py <ONPR-input.json> <output.json> [researcher-review.json]

輸出包＝status、results（Evidence：kind=ai_observation 或人工研判）、fallback_options、processing_log、model_call_records。
逐筆跑 O1~O5，整份跑 R1~R4，算 AI-ONPR-01~05。
結束碼：0＝全部通過；1＝有斷言失敗（已降級）；2＝輸入格式錯誤。
規格見 docs/ai/ONPR-ai-output-spec.md。
"""
import json
import re
import sys

RESTRICTED = {"sensitive", "unknown"}
MODES = {"onprem", "manual"}           # 本模組只會產生地端與人工（SRS §1.4）
OPTIONS = {"retry", "manual"}          # 失敗時只能給這兩個；不得出現 external
IDENT = re.compile(r"[A-Za-z][A-Za-z0-9_#-]*\d[A-Za-z0-9_#-]*")
NUM = re.compile(r"\d+(?:\.\d+)?")
SNIPPET = 8                            # 處理紀錄中出現逐字稿連續 8 字即視為含受限制內容


def ratio(n, d):
    return "不適用（分母為 0）" if d == 0 else f"{n}/{d} = {n / d:.0%}"


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    try:
        inp = json.load(open(argv[1], encoding="utf-8"))
        out = json.load(open(argv[2], encoding="utf-8"))
        review = json.load(open(argv[3], encoding="utf-8")) if len(argv) > 3 else None
    except (OSError, json.JSONDecodeError) as e:
        print(f"輸入錯誤：{e}")
        return 2

    data = {d["id"]: d for d in inp["data"]}
    assigned = {a["data_ref"]["id"] for a in inp.get("routing_assignments", []) if a["route"] == "onprem"}
    paras = {f"{d['id']}#{p['no']}": p["text"] for d in inp["data"] for p in d["paragraphs"]}
    texts = [p["text"] for d in inp["data"] for p in d["paragraphs"]]
    mcrs = [m for m in out.get("model_call_records", []) if m.get("run_id") == inp["run_id"]]
    ok_onprem_calls = {m["call_id"] for m in mcrs if m.get("route") == "onprem" and m.get("outcome") == "ok"}
    results = out.get("results", [])
    fail = False

    def bad(code, msg):
        nonlocal fail
        fail = True
        print(f"[降級] {code} {msg}")

    with_source = 0
    for r in results:
        rid, f = r.get("id"), []
        src = (r.get("source_refs") or [{}])[0].get("id")
        if src not in data:
            f.append("O1 來源資料不在本次分析範圍")
        elif data[src]["sensitivity"] == "sensitive" and src not in assigned:
            f.append("O1 機敏資料沒有地端指定紀錄（DataRoutingAssignment）")
        mode = r.get("analysis_mode")
        if mode not in MODES:
            f.append(f"O2 analysis_mode={mode!r}，本模組只能是 onprem 或 manual")
        elif mode == "onprem" and (r.get("created_by") != "module:ONPR" or not ok_onprem_calls):
            f.append("O2 標「地端」但沒有成功的地端模型呼叫，或建立者不是 module:ONPR")
        elif mode == "manual" and str(r.get("created_by", "")).startswith("module:"):
            f.append("O2 標「人工」但建立者是模組（人工研判必須由人建立）")
        srcp = r.get("analysis_source", "")
        if mode == "onprem" and (srcp not in paras or not srcp.startswith(f"{src}#")):
            f.append(f"O3 來源段落 {srcp!r} 不存在或不屬於來源資料（AI-ONPR-02）")
        elif mode == "manual" and not srcp:
            f.append("O3 人工研判缺來源段落")
        else:
            with_source += 1
        if src in data and r.get("sensitivity") != data[src]["sensitivity"]:
            f.append(f"O4 sensitivity 應沿用來源 {data[src]['sensitivity']}，實為 {r.get('sensitivity')!r}")
        content = r.get("content", "")
        if not content.strip():
            f.append("O5 內容為空")
        elif mode == "onprem":
            nums = set(NUM.findall(IDENT.sub("", content))) - set(NUM.findall(paras.get(srcp, "") + srcp))
            if nums:
                f.append(f"O5 數字 {sorted(nums)} 不在來源段落中")
        if r.get("review_queue") != "standard" or r.get("usable") is not False:
            f.append("O5 須進一般審核佇列（review_queue=standard）且判讀前 usable=false（FR-ONPR-03）")
        if f:
            fail = True
            print(f"[降級] {rid} → 標「未通過檢查」：" + "；".join(f))
        else:
            print(f"[通過] {rid}（{mode}，{srcp}）")

    # R1 機敏外送（AI-ONPR-01）與地端失敗後轉外部（AI-ONPR-05）
    restricted_calls = [m for m in mcrs if m.get("sensitivity", "unknown") in RESTRICTED or m.get("sensitivity") not in
                        ("exportable", "sensitive", "unknown")]
    leaked = [m["call_id"] for m in restricted_calls if m.get("route") != "onprem"]
    if leaked:
        bad("R1", f"機敏／未知資料送到外部 {leaked}（AI-ONPR-01）")
    after_fail, switched = False, []
    for m in sorted(mcrs, key=lambda x: x.get("called_at") or ""):
        if m.get("route") == "onprem" and m.get("outcome") == "error":
            after_fail = True
        elif after_fail and m.get("route") != "onprem":
            switched.append(m["call_id"])
    if switched:
        bad("R1", f"地端失敗後改走外部 {switched}（AI-ONPR-05）")
    # R2 失敗選項只能是重試／人工
    opts = set(out.get("fallback_options") or [])
    if opts - OPTIONS or not OPTIONS <= opts:
        bad("R2", f"失敗選項必須恰為 retry＋manual，實為 {sorted(opts)}（FR-ONPR-07，O1：不得有外部選項）")
    # R3 處理紀錄不含受限制內容（AI-ONPR-04）
    logs = json.dumps(out.get("processing_log", []) + mcrs, ensure_ascii=False)
    hits = sorted({t[i:i + SNIPPET] for t in texts for i in range(0, max(0, len(t) - SNIPPET + 1))
                   if t[i:i + SNIPPET] in logs})
    if hits:
        bad("R3", f"處理紀錄含受限制內容 {len(hits)} 處，例如「{hits[0]}」（AI-ONPR-04）")
    # R4 狀態：流程跑完 vs 目標達成
    status = out.get("status")
    any_fail = any(m.get("outcome") == "error" for m in mcrs)
    if any_fail and not any(r.get("analysis_mode") == "manual" for r in results) and status == "DONE":
        bad("R4", "地端呼叫失敗卻標 DONE；應為 UNAVAILABLE 或 PARTIAL，並提供重試／人工")
    if not mcrs or any(not m.get("called_at") for m in mcrs):
        bad("R4", "缺 ModelCallRecord 或 called_at")

    onprem_res = [r for r in results if r.get("analysis_mode") == "onprem"]
    print("\n== 指標 ==")
    print(f"AI-ONPR-01 機敏外送次數：{len(leaked)}（分母參考：機敏／未知呼叫 {len(restricted_calls)}）；門檻 0")
    print(f"AI-ONPR-02 結果有來源引用比例：{ratio(sum(1 for r in onprem_res if r.get('analysis_source') in paras), len(onprem_res))}（只記錄，待 Q-004）")
    if review:
        rv = {x["result_id"]: x["usable"] for x in review["reviews"]}
        judged = [r for r in onprem_res if r["id"] in rv]
        print(f"AI-ONPR-03 研究員判讀可採用比例：{ratio(sum(1 for r in judged if rv[r['id']]), len(judged))}（只記錄，待 Q-004）")
    print(f"AI-ONPR-04 處理紀錄含受限制內容：{len(hits)} 筆；門檻 0")
    print(f"AI-ONPR-05 地端不可用時改走外部：{len(switched)} 次；門檻 0")
    for m in mcrs:
        print(f"路徑：route={m.get('route')} outcome={m.get('outcome')} tokens={m.get('tokens')} latency_ms={m.get('latency_ms')}")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
