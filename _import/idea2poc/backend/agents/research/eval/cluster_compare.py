"""Pain-point clustering at low and at medium effort, on the very same opinions. Without --pay nothing is sent.

  python -m backend.agents.research.eval.cluster_compare <dump.json>                              the numbered list, to mark the off-topic ones by hand first
  python -m backend.agents.research.eval.cluster_compare <dump.json> --pay --off-topic marks.json   PAID calls per effort: grouping, then the check of the quotes

<dump.json> is written by a run with IDEA2POC_CLUSTER_DUMP=<dir>. marks.json: a list of numbers, e.g. [3, 7]."""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

from shared.schemas import IdeaBrief

from ...common import llm
from .. import agent


def one(data: dict, effort: str) -> dict:
    """Runs the real cluster() and reports which numbers it grouped, left out as off-topic, or did not place."""
    seen: dict = {}
    ask = agent.complete_json

    def spy(*a, **k):
        out = ask(*a, **k)
        if a[0][0]["content"] != agent.prompts.SUPPORT_SYSTEM:      # the check of the quotes is a call of its own
            seen["out"] = out
        return out
    state = {"regenerate_note": data.get("note") or ""}
    old = {k: os.environ.get(k) for k in ("IDEA2POC_CLUSTER_EFFORT", "IDEA2POC_CLUSTER_DUMP")}
    os.environ["IDEA2POC_CLUSTER_EFFORT"] = effort
    os.environ.pop("IDEA2POC_CLUSTER_DUMP", None)
    agent.complete_json = spy
    t0 = time.perf_counter()
    try:
        ctx = agent._Ctx(state, None)
        pains = agent.cluster(data["complaints"], IdeaBrief.model_validate(data["brief"]), ctx)
    finally:
        agent.complete_json = ask
        for k, v in old.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
    known = {c["n"] for c in data["complaints"]}
    out = seen.get("out") if isinstance(seen.get("out"), dict) else {}
    nums = lambda x: {n for n in (x if isinstance(x, list) else []) if type(n) is int and n in known}
    groups = [(str(c.get("summary") or ""), sorted(nums(c.get("members")))) for c in out.get("clusters") or [] if isinstance(c, dict)]
    placed = {n for _, m in groups for n in m}
    off = nums(out.get("off_topic")) - placed
    use = state.get("llm_usage") or []
    return {"effort": effort, "groups": groups, "off": sorted(off), "unplaced": sorted(known - placed - off), "placed": sorted(placed), "pains": len(pains),
            "seconds": round(time.perf_counter() - t0, 1), "cost_usd": round(sum(u.get("cost_usd") or 0 for u in use), 5),
            "output_tokens": sum(u.get("completion_tokens") or 0 for u in use), "models": sorted({u.get("model") or "" for u in use})}


def score(r: dict, off_topic: set[int]) -> dict:
    """Against the marks of a person: kept = off-topic but in a group; lost = on topic but left out or not placed."""
    return {"kept": sorted(off_topic & set(r["placed"])), "lost": sorted((set(r["off"]) | set(r["unplaced"])) - off_topic)}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dump", type=Path)
    p.add_argument("--pay", action="store_true", help="really ask the model: per effort one call, and one to check the quotes")
    p.add_argument("--off-topic", type=Path, help="JSON list of the numbers a person marked as off-topic")
    a = p.parse_args(argv)
    data = json.loads(a.dump.read_text("utf-8"))
    for c in data["complaints"]:
        print(f"{c['n']:>3}. {c['complaint']}（{c['platform']}）")
    if not a.pay:
        print("\n沒有送出任何請求。先標出離題的編號，再加 --pay --off-topic <標記檔>。")
        return 0
    marks = {int(n) for n in json.loads(a.off_topic.read_text("utf-8"))} if a.off_topic else None
    if llm.is_mock():
        print("\n!! LLM_MOCK=1：以下是假回覆，不能拿來比較")
    for effort in ("low", "medium"):
        r = one(data, effort)
        print(f"\n== {effort}：{len(r['groups'])} 群、{r['seconds']} 秒、US${r['cost_usd']}、輸出 {r['output_tokens']} token、{'／'.join(r['models'])}")
        for s, m in r["groups"]:
            print(f"   {s}  {m}")
        print(f"   離題排除 {r['off']}　沒有歸群 {r['unplaced']}")
        if marks is not None:
            s = score(r, marks)
            print(f"   離題卻留下 {s['kept']}　切題卻排除或沒歸群 {s['lost']}　合計錯 {len(s['kept']) + len(s['lost'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
