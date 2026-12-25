# 用 API 走一次 0→1，把每一步的真回應存下來，整理成假資料。
# 用法：先啟動後端（假模型），再 python e2e-real/capture.py <空資料夾>，接著 python e2e-real/bundle.py <同一資料夾>
import json, sys, time, urllib.request
BASE = "http://127.0.0.1:18000/api"
OUT = sys.argv[1]
def call(method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method, data=None if body is None else json.dumps(body).encode(), headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            text = r.read().decode()
            return r.status, (json.loads(text) if "json" in r.headers.get("content-type", "") else text)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]
def save(name, value): json.dump(value, open(f"{OUT}/{name}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def settle(pid):
    for _ in range(600):
        _, p = call("GET", f"/projects/{pid}")
        if p["status"] not in ("running", "created"): return p
        time.sleep(0.5)
    return p
_, created = call("POST", "/projects", {"idea": "做一個記帳工具", "options": {"validation": "on"}})
pid = created["id"]; print("pid", pid, sorted(created))
seen = set()
for step in range(30):
    p = settle(pid)
    cp = p.get("pending_checkpoint")
    key = cp["kind"] if cp else ("message" if p.get("waiting_for") else p["status"])
    print(step, p["status"], p.get("stage"), key, p.get("error") or "")
    if key not in seen:
        seen.add(key)
        save(f"{key}.snapshot", p)
        for n in ("messages", "checkpoints", "artifacts", "usage", "tasks", "flow", "concept", "real-evidence", "interview", "poc/controls"):
            code, body = call("GET", f"/projects/{pid}/{n}")
            save(f"{key}.{n.replace('/', '_')}", body)
            if code != 200: print("   GET", n, code, str(body)[:120])
        _, refs = call("GET", f"/projects/{pid}/artifacts")
        for t in {r["type"] for r in refs}:
            _, a = call("GET", f"/projects/{pid}/artifacts/{t}?version={max(r['version'] for r in refs if r['type']==t)}"); save(f"artifact.{t}", a)
    if cp:
        ids = [o["id"] for o in cp["options"]]
        pick = {"confirm_brief": ["approve"], "debate_decide": [i for i in ids if i.startswith("hyp-")][:1], "expert_decide": ["export"], "evidence": ["skip"], "trial": ["revise"]}.get(cp["kind"], ids[:1])
        if cp["kind"] == "trial" and "trial_done" in seen: break
        text = "首頁的按鈕放大一點" if cp["kind"] == "trial" else ""
        if cp["kind"] == "trial": seen.add("trial_done")
        print("   options", ids, "->", pick)
        code, body = call("POST", f"/projects/{pid}/checkpoints/{cp['id']}/decision", {"option_ids": pick or ids[:1], "text": text} if text else {"option_ids": pick or ids[:1]})
        if code >= 300: print("   decision", code, body); break
    elif p.get("waiting_for"):
        code, body = call("POST", f"/projects/{pid}/messages", {"content": "剛出社會的人", "start_now": True})
        if code >= 300: print("   message", code, body); break
    else: break
code, events = 0, None
_, p = call("GET", f"/projects/{pid}"); print("final", p["status"], p.get("stage"), p.get("stale_artifacts"), p.get("pending_action"))
