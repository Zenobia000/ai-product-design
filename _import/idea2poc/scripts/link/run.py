"""對接執行器。不給參數：建立示範專案並真的建置一個原型。給專案編號（可再給這一輪的花費上限，例如 0.05，會暫停後自動續跑）：產生人設與計畫、開始一輪、等它結束、印出報告摘要。"""
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "http://127.0.0.1:8000/api"
ROOT = Path(__file__).resolve().parents[2]


def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {path} → {e.code} {e.read().decode()[:600]}")


def until(path, ok, seconds=900):
    end, last = time.time() + seconds, None
    while time.time() < end:
        r = call("GET", path)
        now = (r.get("status"), (r.get("job") or {}).get("status"))
        if now != last:
            print("  ", path.rsplit("/", 1)[-1], *now, flush=True)
            last = now
        if ok(r):
            return r
        time.sleep(1)
    sys.exit(f"等太久：{path}")


def prepare():
    for _ in range(60):
        try:
            urllib.request.urlopen(API + "/projects", timeout=2)
            break
        except OSError:
            time.sleep(1)
    s = call("POST", "/projects?wait=true", {"idea": "二手書交換", "options": {"fake_rejections": 0}})
    for t in ("大學生", "手機為主"):
        s = call("POST", f"/projects/{s['id']}/messages?wait=true", {"content": t})
    while s["pending_checkpoint"]["kind"] != "trial":
        cp = s["pending_checkpoint"]
        s = call("POST", f"/projects/{s['id']}/checkpoints/{cp['id']}/decision?wait=true", {"option_ids": ["approve" if cp["kind"] == "confirm_brief" else cp["options"][0]["id"]]})
    from backend.agents.dev import agent
    built = agent.build_poc(json.loads((ROOT / "poc-runtime/fixtures/demo_design_spec.json").read_text("utf-8")), project_id=s["id"], serve=False)
    if built["status"] != "success":
        sys.exit(built["build_log"][-800:])
    print(f"READY 專案 {s['id']}　原型 {built['preview_url']}", flush=True)


def go(pid, usd):
    base = f"/projects/{pid}/testing"
    docs = {}
    for kind in ("personas", "plan"):
        call("POST", f"{base}/{kind}/generate", {"note": None})
        docs[kind] = until(f"{base}/{kind}", lambda r: r["job"]["status"] != "running")
        if docs[kind]["job"]["status"] != "idle":
            sys.exit(json.dumps(docs[kind]["job"], ensure_ascii=False))
        call("POST", f"{base}/{kind}/confirm", {"version": docs[kind]["version"]})
    r = call("POST", f"{base}/runs", {"persona_version": docs["personas"]["version"], "plan_version": docs["plan"]["version"], "budget_usd": usd})
    while True:
        r = until(f"{base}/runs/{r['id']}", lambda r: r["status"] == "paused_budget" or r["ended_at"] and r["analysis"]["status"] != "running")
        if r["status"] != "paused_budget":
            break
        print("   花費到上限，暫停；已花", r["cost_usd"], "，5 秒後調高到 2 續跑", flush=True)
        time.sleep(5)
        call("POST", f"{base}/runs/{r['id']}/resume", {"budget_usd": 2})
    print(json.dumps({k: r[k] for k in ("id", "status", "reason_code", "message", "analysis")}, ensure_ascii=False, indent=1))
    rep = call("GET", f"{base}/runs/{r['id']}/report")
    ok = 0
    for e in rep["evidence"]:
        with urllib.request.urlopen("http://127.0.0.1:8000" + e["image_url"], timeout=30) as x:
            ok += x.read(8) == b"\x89PNG\r\n\x1a\n"
    print(json.dumps({"completeness": rep["completeness"], "results": len(rep["results"]), "actions": len(rep["actions"]), "issues": len(rep["issues"]), "clicks": rep["chart"]["totals"], "evidence": len(rep["evidence"]), "images_ok": ok}, ensure_ascii=False))


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))
    go(sys.argv[1], float((sys.argv[2:] or [2])[0])) if len(sys.argv) > 1 else prepare()
