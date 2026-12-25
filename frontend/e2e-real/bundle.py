# 把 capture.py 的輸出合成一份假資料，並去掉容器路徑與工具錯誤訊息
import io, json, os, re, sys

src = sys.argv[1]
out = os.path.join(os.path.dirname(__file__), "..", "src", "features", "discovery", "fixtures", "real.json")
GATES = ["confirm_brief", "select_pain", "debate_decide", "expert_decide", "evidence", "select_mvp", "select_style", "trial"]
load = lambda name: json.load(open(f"{src}/{name}.json", encoding="utf-8"))
READS = {"snapshot": "snapshot", "messages": "messages", "checkpoints": "checkpoints", "artifacts": "artifacts", "usage": "usage",
         "tasks": "tasks", "concept": "concept", "evidence": "real-evidence", "controls": "poc_controls"}

def clean(value):
    if isinstance(value, dict):
        return {k: ("" if k in ("source_path", "build_log") else "/demo-prototype.html" if k == "preview_url" and v else clean(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [clean(v) for v in value]
    if isinstance(value, str) and re.search(r"node:internal|/app/|/tmp/|Traceback", value):
        return "（工具錯誤訊息已移除）"
    return value

bundle = {
    "gates": {g: {key: load(f"{g}.{name}") for key, name in READS.items()} for g in GATES},
    "artifacts": {f[len("artifact."):-len(".json")]: load(f[:-len(".json")]) for f in sorted(os.listdir(src)) if f.startswith("artifact.")},
}
text = json.dumps(clean(bundle), ensure_ascii=False, indent=1)
assert not re.search(r"[A-Za-z]:\\\\|/Users/|/home/|blght", text), "假資料裡還有本機路徑或帳號名稱"
io.open(out, "w", encoding="utf-8", newline="\n").write(text + "\n")
print(out, len(text), sorted(bundle["artifacts"]))
