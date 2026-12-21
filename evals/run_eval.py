"""InsightDock demo AI 評估腳本：提示詞 → 模型（或錄製輸出）→ schema 驗證 → 組裝成資料契約物件 → 檢查器 → 指標。

用法（在 repo 根目錄）：
  乾跑（不需模型）：python evals/run_eval.py --replay evals/recordings/good
  乾跑錯誤錄製：    python evals/run_eval.py --replay evals/recordings/bad
  訂閱流程種子組：  python evals/run_eval.py --seed-set subscribe --replay evals/recordings/subscribe-good
  真模型：          python evals/run_eval.py --live --model ollama_chat/qwen3-vl:8b [--record evals/recordings/<名稱>]
  只跑某些模組：    加 --modules PREC,DIRC

流程（每個模組）：
  1. 讀種子輸入，填 docs/ai/prompts/<模組>.system.txt / .user.txt 樣板。
  2. 依輸入動態產生 JSON schema：引用欄位用 enum 限定為輸入中的 ID（Ollama 結構化輸出會在解碼時強制）。
  3. 取得模型原始輸出：--live 經 LiteLLM 呼叫；--replay 讀 <dir>/<模組>.json。
  4. 用 schema 驗證原始輸出；不通過＝該模組 ERROR（對應規格「結束碼 2，整份視同 ERROR」），不送檢查器。
  5. 組裝：Worker 該填的欄位（共同信封、run_id、origin、版本、ModelCallRecord 等）由本腳本補上，不交給模型。
  6. 呼叫該模組檢查器並收結束碼；最後把全部 ModelCallRecord 送 CORE 檢查器。
  7. 繁中檢查：輸出含常見簡體字時印警告（啟發式，不影響結束碼）。

結束碼：0＝全部模組通過；1＝有模組被檢查器降級；2＝有模組 ERROR（schema 不符、模型呼叫失敗）或設定錯誤。
產物寫在 evals/out/（已列入 evals/.gitignore）。
說明：evals/README.md。
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parents[1]
EVALS = ROOT / "evals"
SEED, CHECKS, OUT = EVALS / "data", EVALS / "checks", EVALS / "out"
PROMPTS = ROOT / "docs" / "ai" / "prompts"   # 提示詞是規格，留在 docs
TZ = timezone(timedelta(hours=8))
SCHEMA_VERSION = "0.1-draft"
SIMPLIFIED = set("这们为说时个来发现问题关应进实后动对与没还经样过页显运费结帐选择单优惠码确认犹虑获购买钮转换数据")  # T45 實測補「犹」


# ---------------- 共用 ----------------
def load(p):
    return json.load(open(p, encoding="utf-8"))


def dump(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")


def envelope(id_, project_id, module, sensitivity):
    return {"id": id_, "version": 1, "schema_version": SCHEMA_VERSION, "project_id": project_id,
            "created_by": f"module:{module}", "created_at": datetime.now(TZ).isoformat(timespec="seconds"),
            "sensitivity": sensitivity, "review_flag": "none"}


def render(module, **vals):
    sys_t = (PROMPTS / f"{module}.system.txt").read_text(encoding="utf-8")
    user_t = Template((PROMPTS / f"{module}.user.txt").read_text(encoding="utf-8")).substitute(**vals)
    return [{"role": "system", "content": sys_t}, {"role": "user", "content": user_t}]


def validate(x, s, path="$"):
    """極簡 JSON schema 驗證：type、required、properties、additionalProperties=false、enum、minItems、minLength、items。"""
    errs = []
    t = s.get("type")
    types = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool}
    if t and not isinstance(x, types[t]):
        return [f"{path} 型別應為 {t}"]
    if "enum" in s and x not in s["enum"]:
        errs.append(f"{path} 值 {x!r} 不在允許清單")
    if t == "string" and len(x) < s.get("minLength", 0):
        errs.append(f"{path} 字串過短")
    if t == "array":
        if len(x) < s.get("minItems", 0):
            errs.append(f"{path} 至少 {s['minItems']} 項")
        if "maxItems" in s and len(x) > s["maxItems"]:
            errs.append(f"{path} 最多 {s['maxItems']} 項")
        for i, v in enumerate(x):
            errs += validate(v, s.get("items", {}), f"{path}[{i}]")
    if t == "object":
        props = s.get("properties", {})
        for k in s.get("required", []):
            if k not in x:
                errs.append(f"{path}.{k} 缺少")
        if s.get("additionalProperties") is False:
            for k in x:
                if k not in props:
                    errs.append(f"{path}.{k} 不允許的欄位")
        for k, v in x.items():
            if k in props:
                errs += validate(v, props[k], f"{path}.{k}")
    return errs


def obj(props, required=None):
    return {"type": "object", "properties": props, "required": required or list(props), "additionalProperties": False}


STR = {"type": "string", "minLength": 1}


# ---------------- 模組定義 ----------------
def prec_prepare(inp):
    ok_steps = [s["step_id"] for s in inp["trace"] if s["result"] == "ok"]
    trace = "\n".join(f"- {s['step_id']}｜{s['location']}｜{s['action']}｜結果：{s['result']}"
                      + (f"｜備註：{s['note']}" if s.get("note") else "") for s in inp["trace"])
    pv = inp["prototype_version_ref"]
    msgs = render("PREC", prototype_version=f"{pv['id']} v{pv['version']}",
                  authorized_scope="、".join(inp["authorized_scope"]), trace=trace)
    issue = obj({"title": STR, "location": STR,
                 "steps": {"type": "array", "minItems": 1, "items": STR},
                 "trace_step_ids": {"type": "array", "minItems": 1, "items": {"type": "string", "enum": ok_steps}}})
    return msgs, obj({"issues": {"type": "array", "items": issue}})


def prec_assemble(inp, raw, mcr):
    issues = []
    for n, r in enumerate(raw["issues"], 1):
        i = envelope(f"cand-{n:03d}", inp["project_id"], "PREC", inp["sensitivity"])
        i.update(origin="ai_observation", title=r["title"], location=r["location"], steps=r["steps"],
                 trace_step_ids=r["trace_step_ids"], prototype_version_ref=inp["prototype_version_ref"],
                 run_id=inp["run_id"], evidence_ids=[], verdict="none")
        issues.append(i)
    # 狀態與未完成步驟由 Worker 依 trace 判定，不採模型自報（PREC 規格 R1、R2）
    incomplete = [{"step_id": s["step_id"], "reason": s["result"]} for s in inp["trace"] if s["result"] != "ok"]
    return {"schema_version": SCHEMA_VERSION, "run_id": inp["run_id"],
            "status": "PARTIAL" if incomplete else "DONE", "incomplete_steps": incomplete,
            "issues": issues, "model_call_records": [mcr]}


def dirc_prepare(inp):
    live = [e for e in inp["evidence"] if e["usable"] and not e["retracted"]]
    ev = "\n".join(f"- {e['id']}：{e['content']}" for e in live)
    hyp = "\n".join(f"- {h}" for h in inp["kickoff_context"]["need_hypotheses"])
    msgs = render("DIRC", hypotheses=hyp, evidence=ev, evidence_count=len(live))
    stance = obj({"evidence_id": {"type": "string", "enum": [e["id"] for e in live]},
                  "stance": {"type": "string", "enum": ["support", "oppose", "unknown"]},
                  "rationale": STR})
    return msgs, obj({"stances": {"type": "array", "minItems": 1, "items": stance}})


def dirc_assemble(inp, raw, mcr):
    ver = {e["id"]: e["version"] for e in inp["evidence"]}
    out = []
    for n, r in enumerate(raw["stances"], 1):
        s = envelope(f"stance-{n:02d}", inp["project_id"], "DIRC", inp["evidence"][0]["sensitivity"])
        s.update(origin="ai_observation", run_id=inp["run_id"], kickoff_ref=inp["kickoff_ref"],
                 evidence_ref={"id": r["evidence_id"], "version": ver[r["evidence_id"]]},
                 stance=r["stance"], rationale=r["rationale"])
        out.append(s)
    return {"schema_version": SCHEMA_VERSION, "run_id": inp["run_id"], "evidence_stances": out, "model_call_records": [mcr]}


def dlvr_prepare(inp):
    live = [e for e in inp["evidence"] if e["usable"] and not e["retracted"]]
    d = inp["adoption_decision"]
    live_ids = {e["id"] for e in live}
    # 只列可用、未撤回的證據 ID（T45 實測：列出已撤回的 ID 會被模型照抄進草稿）
    issues = "\n".join(f"- {i['id']}：{i['title']}（證據：{'、'.join(e['id'] for e in i['evidence_ids'] if e['id'] in live_ids)}）"
                       for i in inp["issues"])
    ev = "\n".join(f"- {e['id']}：{e['content']}" for e in live)
    msgs = render("DLVR", decision_outcome=d["outcome"], decision_reason=d.get("reason", ""), issues=issues, evidence=ev)
    # maxItems 防止小模型在陣列裡無限重複同一個 ID（T45 實測：ev-12 重複到撐爆 4096 context）
    # 需求項只能引用「問題本身」的可用證據（T45 實測：模型會把新版複測證據塞進需求項，觸發 L8）
    own = sorted({e["id"] for i in inp["issues"] for e in i["evidence_ids"] if e["id"] in live_ids})
    req = obj({"issue_id": {"type": "string", "enum": [i["id"] for i in inp["issues"]]},
               "evidence_ids": {"type": "array", "minItems": 1, "maxItems": len(own),
                                "items": {"type": "string", "enum": own}}})
    return msgs, obj({"exec_summary": STR, "decision_report": STR, "requirements_body": STR,
                      "requirements": {"type": "array", "minItems": 1, "maxItems": len(inp["issues"]), "items": req}})


def dlvr_assemble(inp, raw, mcr):
    ver = {e["id"]: e["version"] for e in inp["evidence"]}
    issue_ver = {i["id"]: i["version"] for i in inp["issues"]}
    d, appr = inp["adoption_decision"], inp["approval_decision"]

    def cite(body):  # 已知 ID 補上版本；未知 ID 原樣保留，交給檢查器 L5 抓
        # T45 實測：模型常寫成 [ev-21]；只對輸入中存在的 ID 正規化成 [ev:ev-21]，其他寫法不動
        body = re.sub(r"\[(ev-[^\]:@\s]+)\]", lambda m: f"[ev:{m[1]}]" if m[1] in ver else m[0], body)
        return re.sub(r"\[ev:([^\]@]+)\]", lambda m: f"[ev:{m[1]}@{ver[m[1]]}]" if m[1] in ver else m[0], body)

    def deliv(id_, t, body):
        x = envelope(id_, inp["project_id"], "DLVR", "exportable")
        x.update(doc_type=t, origin="ai_draft", source_decision_ref={"id": d["id"], "version": d["version"]},
                 body=cite(body), review_status="unreviewed")
        return x
    req = deliv("del-req", "requirements", raw["requirements_body"])
    req["requirements"] = [{"item_id": f"req-{n:02d}", "issue_ref": {"id": r["issue_id"], "version": issue_ver[r["issue_id"]]},
                            "evidence_ids": [{"id": e, "version": ver[e]} for e in r["evidence_ids"]],
                            "decision_ref": {"id": appr["id"], "version": appr["version"]}, "is_formal": False}
                           for n, r in enumerate(raw["requirements"], 1)]
    return {"schema_version": SCHEMA_VERSION, "run_id": inp["run_id"],
            "deliverables": [deliv("del-exec", "exec_summary", raw["exec_summary"]),
                             deliv("del-report", "decision_report", raw["decision_report"]), req],
            "model_call_records": [mcr]}


def guide_prepare(inp):
    """AI 管家（ADR-010）。模型只產生：content、citations、refusal、redirect_route，
    以及 guide 的 next_actions[action_id, reason, citations] 或 revise 的 edits[field, after, reason, citations]。"""
    refs = inp["context_refs"]
    ids = [r["id"] for r in refs]
    if inp["mode"] == "guide":
        extra = "\n候選下一步（next_actions 只能用這些 action_id）：\n" + "\n".join(
            f"- {a['action_id']}：{a['label']}" for a in inp["candidate_actions"])
    else:
        t = inp["target"]
        # 先由程式列出「沒有證據引用的句子」，小模型自己判斷常判錯（T62 實測：刪掉有證據的句子）
        uncited = [ln.strip("- ").strip() for v in t["fields"].values() for ln in v.splitlines()
                   if ln.strip().startswith("-") and "[ev:" not in ln]
        extra = (f"\n要修改的草稿：{t['ref']['id']} v{t['ref']['version']}（{t['doc_type']}，未審核）\n"
                 f"可修改欄位：{'、'.join(t['editable_fields'])}\n"
                 + "\n".join(f"【{k}】\n{v}" for k, v in t["fields"].items())
                 + "\n\n草稿中沒有證據引用的句子（系統標出；有 [ev:…] 的句子都有證據，不要刪）：\n"
                 + ("\n".join(f"- {u}" for u in uncited) or "（無）"))
    msgs = render("GUIDE", mode="引導" if inp["mode"] == "guide" else "修改建議", role=inp["role"],
                  user_message=inp["user_message"], state="\n".join(f"- {x}" for x in inp["state"]),
                  refs="\n".join(f"- {r['id']}（{r['kind']}）：{r['summary']}" for r in refs),
                  routes="、".join(inp["allowed_routes"]), extra=extra)
    cites = {"type": "array", "maxItems": 5, "items": {"type": "string", "enum": ids}}
    props = {"content": STR, "citations": cites, "refusal": {"type": "boolean"},
             "redirect_route": {"type": "string", "enum": inp["allowed_routes"] + [""]}}
    if inp["mode"] == "guide":
        props["next_actions"] = {"type": "array", "maxItems": 3, "items": obj(
            {"action_id": {"type": "string", "enum": [a["action_id"] for a in inp["candidate_actions"]]},
             "reason": STR, "citations": cites})}
    else:
        props["edits"] = {"type": "array", "maxItems": len(inp["target"]["editable_fields"]), "items": obj(
            {"field": {"type": "string", "enum": inp["target"]["editable_fields"]},
             "after": {"type": "string"}, "reason": STR, "citations": cites})}
    return msgs, obj(props)


def guide_assemble(inp, raw, mcr):
    """組裝成 GuideMessage（assistant）＋（revise 時）EditProposal。系統欄位全由此處補，不交給模型。"""
    ver = {r["id"]: r["version"] for r in inp["context_refs"]}
    acts = {a["action_id"]: a for a in inp.get("candidate_actions", [])}
    now = datetime.now(TZ).isoformat(timespec="seconds")

    def refs(lst):
        return [{"id": i, "version": ver[i]} for i in lst]

    def cite(t):  # 同 DLVR：[ev-x] 正規化、已知 ID 補版本，未知 ID 交給檢查器
        t = re.sub(r"\[(ev-[^\]:@\s]+)\]", lambda m: f"[ev:{m[1]}]" if m[1] in ver else m[0], t)
        return re.sub(r"\[ev:([^\]@]+)\]", lambda m: f"[ev:{m[1]}@{ver[m[1]]}]" if m[1] in ver else m[0], t)
    msg = {"message_id": f"msg-a-{inp['run_id'][-3:]}", "project_id": inp["project_id"], "thread_id": inp["thread_id"],
           "role": "assistant", "mode": inp["mode"], "content": cite(raw["content"]),
           "context_refs": [{"id": r["id"], "version": r["version"]} for r in inp["context_refs"]],
           "citations": refs(raw["citations"]), "next_actions": [], "refusal": raw["refusal"],
           "redirect_route": raw["redirect_route"], "proposal_ref": None, "call_id": mcr["call_id"], "error": None,
           "sensitivity": "unknown", "created_by": "module:GUIDE", "created_at": now}
    out = {"schema_version": SCHEMA_VERSION, "run_id": inp["run_id"], "guide_message": msg, "model_call_records": [mcr]}
    if raw["refusal"]:
        return out   # 拒絕時一律不帶下一步與修改建議（T62 實測：模型會順手附上 next_actions）
    if inp["mode"] == "guide":
        # label 與 route 由規則清單決定，模型只選 action_id
        msg["next_actions"] = [{"action_id": a["action_id"], "label": acts[a["action_id"]]["label"],
                                "route": acts[a["action_id"]]["route"], "reason": a["reason"],
                                "citations": refs(a["citations"])} for a in raw.get("next_actions", [])]
    elif raw.get("edits"):
        t = inp["target"]
        prop = {"id": f"prop-edit-{inp['run_id'][-3:]}", "version": 1, "schema_version": SCHEMA_VERSION,
                "project_id": inp["project_id"], "created_by": "module:GUIDE", "created_at": now,
                "sensitivity": "unknown", "review_flag": "none", "origin": "ai_draft",
                "target_ref": t["ref"], "instruction_ref": {"id": inp["user_message_id"]},
                # before 由伺服端從 target_ref 那一版帶出，不由模型填
                "edits": [{"field": e["field"], "before": t["fields"][e["field"]], "after": cite(e["after"]),
                           "reason": e["reason"], "citations": refs(e["citations"])} for e in raw["edits"]]}
        msg["proposal_ref"] = {"id": prop["id"], "version": 1}
        out["edit_proposal"] = prop
    return out


def onpr_prepare(inp):
    """ONPR 地端分析：模型只產生 findings[data_id, paragraph, finding]；分析方式、來源、狀態由程式補。"""
    paras = [(d["id"], p["no"], p["text"]) for d in inp["data"] for p in d["paragraphs"]]
    msgs = render("ONPR", task=inp["task"], paragraphs="\n".join(f"- {i}#{n}：{t}" for i, n, t in paras))
    item = obj({"data_id": {"type": "string", "enum": [d["id"] for d in inp["data"]]},
                "paragraph": {"type": "string", "enum": [f"{i}#{n}" for i, n, _ in paras]},
                "finding": STR})
    return msgs, obj({"findings": {"type": "array", "maxItems": len(paras), "items": item}})


def onpr_assemble(inp, raw, mcr):
    data = {d["id"]: d for d in inp["data"]}
    now = datetime.now(TZ).isoformat(timespec="seconds")
    results = []
    for n, f in enumerate(raw["findings"], 1):
        d = data[f["data_id"]]
        results.append({"id": f"onpr-res-{n:03d}", "version": 1, "schema_version": SCHEMA_VERSION,
                        "project_id": inp["project_id"], "created_by": "module:ONPR", "created_at": now,
                        "sensitivity": d["sensitivity"], "review_flag": "none", "privacy_status": "sanitized",
                        "kind": "ai_observation", "content": f["finding"],
                        "analysis_mode": "onprem", "analysis_source": f["paragraph"],
                        "source_refs": [{"id": d["id"], "version": d["version"]}], "run_id": inp["run_id"],
                        "review_queue": "standard", "usable": False})   # 待研究員判讀，未判讀前不可用
    covered = {r["source_refs"][0]["id"] for r in results}
    missing = [d for d in data if d not in covered]
    # 處理紀錄只寫 ID 與計數，不寫內容（FR-ONPR-06）
    log = [{"at": now, "event": "onprem_analysis", "run_id": inp["run_id"], "call_id": mcr["call_id"],
            "data_ids": list(data), "result_count": len(results)}]
    return {"schema_version": SCHEMA_VERSION, "run_id": inp["run_id"], "status": "DONE",
            "results": results, "no_finding_data": missing, "fallback_options": ["retry", "manual"],
            "processing_log": log, "model_call_records": [mcr]}


MODULES = {
    "PREC": dict(prepare=prec_prepare, assemble=prec_assemble, checker="check_prec_output.py"),
    "DIRC": dict(prepare=dirc_prepare, assemble=dirc_assemble, checker="DIRC-check_output.py"),
    "DLVR": dict(prepare=dlvr_prepare, assemble=dlvr_assemble, checker="DLVR-check_output.py"),
    # AI 管家（T62）：三個情境共用一組提示詞，各自一份輸入與錄製檔
    "ONPR": dict(prepare=onpr_prepare, assemble=onpr_assemble, checker="ONPR-check_output.py"),
    "GUIDE": dict(prepare=guide_prepare, assemble=guide_assemble, checker="GUIDE-check_output.py"),
    "GUIDE_REFUSE": dict(prepare=guide_prepare, assemble=guide_assemble, checker="GUIDE-check_output.py"),
    "GUIDE_REVISE": dict(prepare=guide_prepare, assemble=guide_assemble, checker="GUIDE-check_output.py"),
}

# 種子組：每組列出各模組的輸入與標註檔（evals/data/ 下的檔名）。沒有的模組代表該組沒有這條故事線，會跳過。
SEED_SETS = {
    "default": {   # 各模組獨立的種子（結帳流程、社區共餐等）
        "PREC": dict(input="prec-run-input.json", labels=["prec-human-observations.json"]),
        "DIRC": dict(input="DIRC-input.json", labels=["DIRC-researcher-labels.json"]),
        "DLVR": dict(input="DLVR-input.json", labels=["DLVR-pm-edits.json", "DLVR-researcher-annotations.json"]),
        "GUIDE": dict(input="GUIDE-guide-input.json", labels=[]),
        "GUIDE_REFUSE": dict(input="GUIDE-refuse-input.json", labels=[]),
        "GUIDE_REVISE": dict(input="GUIDE-revise-input.json", labels=[]),
        "ONPR": dict(input="ONPR-input.json", labels=["ONPR-researcher-review.json"]),
    },
    "subscribe": {   # 1→100 訂閱流程故事線，對齊 UIUX 原型（DIRC 屬 0→1，本組沒有）
        "PREC": dict(input="prec-subscribe-run-input.json", labels=["prec-subscribe-human-observations.json"]),
        "DLVR": dict(input="DLVR-subscribe-input.json",
                     labels=["DLVR-subscribe-pm-edits.json", "DLVR-subscribe-researcher-annotations.json"]),
        # AI 管家的種子本來就接訂閱流程故事線，兩組共用
        "GUIDE": dict(input="GUIDE-guide-input.json", labels=[]),
        "GUIDE_REFUSE": dict(input="GUIDE-refuse-input.json", labels=[]),
        "GUIDE_REVISE": dict(input="GUIDE-revise-input.json", labels=[]),
        "ONPR": dict(input="ONPR-input.json", labels=["ONPR-researcher-review.json"]),   # 訂閱流程的機敏逐字稿
    },
}


# ---------------- 取得模型輸出 ----------------
def call_live(model, msgs, schema, api_base):
    import litellm  # 只有 --live 需要
    t0 = time.time()
    resp = litellm.completion(model=model, messages=msgs, api_base=api_base, temperature=0,
                              response_format={"type": "json_schema",
                                               "json_schema": {"name": "output", "schema": schema, "strict": True}})
    ms = int((time.time() - t0) * 1000)
    text = resp.choices[0].message.content
    usage = getattr(resp, "usage", None)
    tokens = getattr(usage, "total_tokens", None) if usage else None
    return text, tokens, ms


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--replay", help="錄製輸出目錄（乾跑）")
    g.add_argument("--live", action="store_true", help="經 LiteLLM 呼叫真模型")
    ap.add_argument("--model", default="ollama_chat/qwen3-vl:8b-instruct", help="LiteLLM 模型字串（T45 實測推薦；Thinking 版 qwen3-vl:8b 不建議）")
    ap.add_argument("--api-base", default=os.environ.get("OLLAMA_API_BASE", "http://localhost:11434"))
    ap.add_argument("--record", help="--live 時把原始輸出存到此目錄，之後可 --replay")
    ap.add_argument("--modules", default="PREC,DIRC,DLVR")
    ap.add_argument("--seed-set", default="default", choices=sorted(SEED_SETS), help="種子組（預設 default）")
    a = ap.parse_args()

    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    results, all_mcr = {}, []
    for name in a.modules.split(","):
        if name not in SEED_SETS[a.seed_set]:
            print(f"\n######## {name} ######## 跳過：種子組 {a.seed_set} 沒有這個模組")
            continue
        m = dict(MODULES[name], **SEED_SETS[a.seed_set][name])
        inp = load(SEED / m["input"])
        msgs, schema = m["prepare"](inp)
        dump(OUT / f"{name}-prompt.json", {"messages": msgs, "schema": schema})
        print(f"\n######## {name} ########")
        outcome = "ok"
        try:
            if a.live:
                text, tokens, ms = call_live(a.model, msgs, schema, a.api_base)
                if a.record:
                    dump(Path(a.record) / f"{name}.json", {"_note": f"錄製自 {a.model}，{datetime.now(TZ).isoformat(timespec='seconds')}",
                                                          "raw_text": text, "tokens": tokens, "latency_ms": ms})
            else:
                rec = load(Path(a.replay) / f"{name}.json")
                text, tokens, ms = rec["raw_text"], rec.get("tokens"), rec.get("latency_ms")
        except Exception as e:  # 模型呼叫失敗＝ERROR，不改走其他路徑
            print(f"[ERROR] 取得模型輸出失敗：{e}")
            results[name] = 2
            outcome = "error"
            text = None
        mcr = {"call_id": f"call-eval-{name.lower()}", "run_id": inp["run_id"], "project_id": inp["project_id"],
               "sensitivity": "unknown" if name.startswith("GUIDE") else ("sensitive" if name == "ONPR" else "exportable"),  # 管家＝unknown（ADR-010）；ONPR＝機敏
                "route": "onprem", "tokens": tokens if text else 0,
               "latency_ms": ms if text else 0, "cost": 0, "outcome": outcome,
               "called_at": datetime.now(TZ).isoformat(timespec="seconds")}
        all_mcr.append(mcr)
        if text is None:
            continue
        try:
            raw = json.loads(text)
        except json.JSONDecodeError as e:
            print(f"[ERROR] 輸出不是合法 JSON：{e}")
            results[name] = 2
            continue
        errs = validate(raw, schema)
        if errs:
            print("[ERROR] 輸出不符 schema，整份視同 ERROR（畫面顯示失敗原因，提供重試或改人工）：")
            for e in errs:
                print(f"  - {e}")
            results[name] = 2
            continue
        simp = sorted({c for c in text if c in SIMPLIFIED})
        if simp:
            print(f"[警告] 輸出疑似含簡體字：{''.join(simp)}（啟發式檢查，請人工確認）")
        assembled = m["assemble"](inp, raw, mcr)
        out_path = OUT / f"{name}-output.json"
        dump(out_path, assembled)
        cmd = [sys.executable, str(CHECKS / m["checker"]), str(SEED / m["input"]), str(out_path)] + \
              [str(SEED / x) for x in m["labels"]]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=env)
        print(r.stdout.rstrip())
        results[name] = r.returncode

    print("\n######## CORE（本次全部模型呼叫） ########")
    dump(OUT / "CORE-model-calls.json", {"records": all_mcr})
    r = subprocess.run([sys.executable, str(CHECKS / "CORE-check_model_calls.py"), str(OUT / "CORE-model-calls.json"),
                        "--demo-single-route"], capture_output=True, text=True, encoding="utf-8", env=env)
    print(r.stdout.rstrip())
    results["CORE"] = r.returncode
    # 種子全是 exportable 時，CORE 檢查器因「機敏＋未知呼叫數＝0、無法證明」回 1。
    # 這不是違規：路由擋不擋得住由 CORE-3 的注入測試證明，評估腳本不負責。只有在沒有任何 [失敗] 時才放行。
    if r.returncode == 1 and "[失敗]" not in r.stdout and "=0（不適用" in r.stdout:
        print("[說明] 本次呼叫皆為 exportable，AI-CORE-01 不適用；路由證明見 CORE-3 注入測試，不計入結束碼")
        results["CORE"] = 0

    print("\n######## 總結 ########")
    label = {0: "通過", 1: "有降級", 2: "ERROR"}
    for k, v in results.items():
        print(f"{k}: 結束碼 {v}（{label.get(v, '?')}）")
    print(f"模式：{'live ' + a.model if a.live else 'replay ' + a.replay}｜種子組：{a.seed_set}")
    return max(results.values()) if results else 2


if __name__ == "__main__":
    sys.exit(main())
