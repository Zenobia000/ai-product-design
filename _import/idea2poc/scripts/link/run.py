"""對接用：自己走完一圈並印出每一步。`run.py proto` 從想法開始；`run.py upload` 上傳 book-site；`run.py prj_…` 從現有專案接著走（0→1 要停在原型頁）。最後一行是 OK 或停下的原因。
一圈＝人設與計畫 → 內測 → 報告 → 選第一個方案 → 新版 → 用同樣的人設與計畫再測。"""
import base64
import io
import json
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

API = "http://127.0.0.1:8000"
SITE = Path(__file__).resolve().parent / "book-site"


def call(method, path, body=None):
    req = urllib.request.Request(API + "/api" + path, method=method, data=json.dumps(body).encode() if body is not None else None, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"停在 {method} {path} → {e.code} {e.read().decode()[:600]}")


def until(what, path, ok, pick=lambda r: r, seconds=1200):
    end, r = time.time() + seconds, None
    while time.time() < end:
        r = pick(call("GET", path))
        if ok(r):
            return r
        time.sleep(1)
    sys.exit(f"停在「{what}」：等太久 {json.dumps(r, ensure_ascii=False)[:800]}")


def say(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def proto():
    s = call("POST", "/projects", {"idea": "幫大學生交換二手教科書的平台"})
    pid = s["id"]
    for _ in range(40):
        s = until("0→1", f"/projects/{pid}", lambda r: r["status"] in ("waiting", "failed", "delivered"))
        cp = s["pending_checkpoint"]
        say("0→1", s["status"], cp and cp["kind"])
        if s["status"] != "waiting":
            sys.exit(f"停在 0→1：{s['error']}")
        if not cp:
            call("POST", f"/projects/{pid}/messages", {"content": "同校大學生，手機為主"})
        elif cp["kind"] == "trial":
            return pid
        else:
            ids = [o["id"] for o in cp["options"]]
            call("POST", f"/projects/{pid}/checkpoints/{cp['id']}/decision", {"option_ids": [next((x for x in ("approve", "skip") if x in ids), ids[0])]})
        time.sleep(1)
    sys.exit("停在 0→1：步驟太多")


def upload():
    packed = io.BytesIO()
    with zipfile.ZipFile(packed, "w") as z:
        for f in sorted(SITE.iterdir()):
            z.write(f, f.name)
    return call("POST", "/projects/upload", {"name": "書換書", "description": "同校學生交換二手課本", "external_ok": True,
                                             "file": {"name": "book-site.zip", "data": base64.b64encode(packed.getvalue()).decode()}})["id"]


def test(pid):
    t = f"/projects/{pid}/testing"
    use = {}
    for kind in ("personas", "plan"):
        d = call("GET", f"{t}/{kind}")
        if not d["version"]:
            call("POST", f"{t}/{kind}/generate", {"note": None})
            d = until(kind, f"{t}/{kind}", lambda r: r["job"]["status"] != "running")
            if d["job"]["status"] != "idle":
                sys.exit(f"停在 {kind}：{d['job']}")
        call("POST", f"{t}/{kind}/confirm", {"version": d["version"]})
        use[kind] = d["version"]
    r = call("POST", f"{t}/runs", {"persona_version": use["personas"], "plan_version": use["plan"]})
    r = until("內測", f"{t}/runs/{r['id']}", lambda r: r["ended_at"] and r["analysis"]["status"] != "running")
    if r["status"] != "completed" or r["analysis"]["status"] != "completed":
        sys.exit(f"停在內測：{json.dumps({k: r[k] for k in ('status', 'reason_code', 'message', 'analysis')}, ensure_ascii=False)}")
    rep = call("GET", f"{t}/runs/{r['id']}/report")
    shots = 0
    for e in rep["evidence"]:
        with urllib.request.urlopen(API + e["image_url"], timeout=30) as x:
            shots += x.read(4) == b"\x89PNG"
    say("報告 版本", r["target_version"], [x["outcome"] for x in rep["results"]], "問題", [x["title"] for x in rep["issues"]], "截圖", f"{shots}/{len(rep['evidence'])}", "假 AI", r["demo"])
    return r["id"], rep


def change(pid, rid):
    i = f"/projects/{pid}/iteration"
    call("POST", f"{i}/proposals", {"run_id": rid})
    d = until("方案", f"{i}/proposals", lambda r: r["status"] in ("ready", "failed", "paused_budget"))
    if d["status"] != "ready":
        sys.exit(f"停在方案：{d}")
    x = d["proposals"][0]
    say("方案", x["summary"], "可自動修改", d["editable"], d["reason"])
    call("POST", f"{i}/proposals/{x['id']}/select", {})
    r = until("改版", f"{i}/revisions", lambda r: r["status"] != "running", pick=lambda rows: rows[-1])
    say("改版", r["status"], r["base_version"], "→", r["to_version"], "對照圖", len(r["comparisons"]), r["error"])
    if r["status"] != "completed":
        sys.exit(f"停在改版：{json.dumps(r, ensure_ascii=False)[:800]}")


def ready():
    for _ in range(120):
        try:
            return urllib.request.urlopen(API + "/api/projects", timeout=2).close()
        except OSError:
            time.sleep(1)
    sys.exit("backend 沒有起來")


if __name__ == "__main__":
    ready()
    kind = (sys.argv[1:] or ["proto"])[0]
    pid = kind if kind.startswith("prj_") else {"proto": proto, "upload": upload}[kind]()
    say(kind, "專案", pid)
    rid, before = test(pid)
    if not before["issues"]:
        sys.exit("停在報告：第一輪沒有找到問題")
    change(pid, rid)
    _, after = test(pid)
    count = [sum(x["outcome"] == "completed" for x in rep["results"]) for rep in (before, after)]
    say("OK" if count[1] > count[0] else "走完了，但再測沒有變好", "完成的任務", count[0], "→", count[1])
