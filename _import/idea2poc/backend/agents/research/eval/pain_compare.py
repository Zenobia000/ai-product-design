"""Do the quotes hold the pain points up? The old and the new way (extract → group → check) on the same fixed posts, pain_cases.json. Without --pay nothing is sent.

  python -m backend.agents.research.eval.pain_compare                      the posts, and what a comparison costs at most
  python -m backend.agents.research.eval.pain_compare --pay --repeat 3      PAID; use run_paid.py --pains instead, it takes care of the key

Scored by the program against labels a person wrote down first; no model judges."""
from __future__ import annotations

import argparse
import contextlib
import json
import re
from pathlib import Path

from shared.schemas import Evidence, IdeaBrief, PainPoint

from ...common import llm
from ...common.robust import as_dict, as_list, dicts
from .. import agent, mock, prompts
from ..sources.base import Document
from . import pain_before

CASES = json.loads((Path(__file__).parent / "pain_cases.json").read_text("utf-8"))
ERRORS = {"wrong_quotes": "撐不住的引文", "overreach": "痛點超出引文", "leaked": "內部編號外露", "own_missing": "使用者的痛點消失", "own_unfounded": "使用者的痛點用錯引文", "lost": "該收卻沒收"}


def brief_of(case: dict) -> IdeaBrief:
    return IdeaBrief.model_validate({"acceptance_criteria": [{"id": "AC-1", "description": case["brief"]["must_have"][0], "type": "functional", "maps_to_feature": case["brief"]["must_have"][0]}], **case["brief"]})


def docs_of(case: dict) -> list[Document]:
    return [Document(url=f"https://example.com/{case['id']}/{n}", title="", text=p["text"], platform="web", source_type="搜尋") for n, p in enumerate(case["posts"])]


def grouped_before(complaints: list[dict], brief: IdeaBrief, ctx) -> list[PainPoint]:
    """cluster() as it was: only the one-line versions were shown, and nothing was checked afterwards."""
    listing = "\n".join(f"{c['n']}. {c['complaint']}（{c['platform']}）" for c in complaints) or "（沒有蒐集到資料）"
    out = as_dict(agent.complete_json([{"role": "system", "content": pain_before.CLUSTER_SYSTEM.format(product=agent._product(brief))},
                                       {"role": "user", "content": f"需求摘要中使用者自述的痛點：{json.dumps(brief.pain_points, ensure_ascii=False)}\n\n蒐集到的抱怨：\n{listing}"}],
                                      tier="default", agent=agent.AGENT, state=ctx.state, max_tokens=3000, effort=agent.cluster_effort(), mock_response=mock.CLUSTER))
    by_n, used, pains = {c["n"]: c for c in complaints}, set(), []
    for cl in dicts(out.get("clusters")):
        members = [m for m in as_list(cl.get("members")) if type(m) is int and m in by_n and m not in used]
        used.update(members)
        if members:
            ev = {by_n[m]["url"]: Evidence(url=by_n[m]["url"], quote=by_n[m]["quote"], source_type=by_n[m]["source_type"]) for m in members}
            pains.append(PainPoint(summary=str(cl.get("summary", "")).strip(), frequency=len(ev), evidence=list(ev.values())))
    return pains + [PainPoint(summary=str(a["summary"]), frequency=0, evidence=[], unsupported=True, rationale=f"AI 推測：{a.get('reason') or ''}")
                    for a in dicts(out.get("ai_inferred"))[:3] if a.get("summary")]


def score(pains: list[PainPoint], case: dict) -> dict[str, list[str]]:
    """The kinds of mistake, each with what it was found in. A quote supports a pain point when it is about the need most of its quotes are about."""
    posts, needs, own = case["posts"], case["needs"], case["brief"]["pain_points"]
    label = lambda e: posts[int(e.url.rsplit("/", 1)[1])]["need"]                             # noqa: E731
    bad: dict[str, list[str]] = {k: [] for k in ERRORS}
    placed, answered = set(), {}
    for p in pains:
        said = [label(e) for e in p.evidence]
        real = [x for x in said if x not in ("none", "vague")]
        main = max(dict.fromkeys(real), key=real.count) if real else None
        bad["wrong_quotes"] += [f"{p.summary} ← {e.quote}" for e, x in zip(p.evidence, said) if x == "none" or (x != "vague" and x != main)]
        placed |= {e.url for e in p.evidence}
        if main:
            bad["overreach"] += [f"{p.summary}（{w}）" for w in needs[main]["never_say"] if w in p.summary]
            if needs[main].get("own"):
                answered[needs[main]["own"]] = True
        if re.search(r"(?<!\d)\d+\s*(?:號|則)?\s*(?:都|也)?(?:提到|表示|指出|反映|抱怨|談到|講到)|(?:編號|抱怨|意見)\s*\d+", f"{p.summary} {p.rationale}"):
            bad["leaked"].append(f"{p.summary}／{p.rationale}")
    for n, text in enumerate(own, 1):
        listed = next((p for p in pains if p.summary == text), None)
        if not (answered.get(n) or listed):
            bad["own_missing"].append(text)
        if listed and listed.evidence and not any(needs.get(label(e), {}).get("own") == n for e in listed.evidence):
            bad["own_unfounded"].append(text)
    # only what this product is for: a need with "own" has to be found
    bad["lost"] = [p["text"] for d, p in zip(docs_of(case), posts) if needs.get(p["need"], {}).get("own") and d.url not in placed]
    return bad


@contextlib.contextmanager
def _as(arm: str, case: dict):
    old = {(m, k): getattr(m, k) for m, k in ((prompts, "EXTRACT_SYSTEM"), (agent, "MAX_EVIDENCE_PER_PAIN"), (agent, "complete_json"), (mock, "extract_for"), (mock, "CLUSTER"))}
    agent.MAX_EVIDENCE_PER_PAIN = 99                                                            # every quote is scored, not only the three shown
    if arm == "before":
        prompts.EXTRACT_SYSTEM = pain_before.EXTRACT_SYSTEM
    if llm.is_mock():                                                                          # a rehearsal: the labels are the answer
        posts = case["posts"]
        mock.extract_for = lambda ns: {"items": [{"seg": f"{n}.0", "complaint": posts[n]["text"][:30]} for n in ns]}
        mock.CLUSTER = {"clusters": [{"summary": f"（預演）{k}", "guess": "", "members": [n for n, p in enumerate(posts, 1) if p["need"] == k], "covers": [v["own"]] if v.get("own") else []}
                                     for k, v in case["needs"].items()], "off_topic": [n for n, p in enumerate(posts, 1) if p["need"] == "none"], "ai_inferred": []}
    try:
        yield
    finally:
        for (m, k), v in old.items():
            setattr(m, k, v)


def one(arm: str, case: dict) -> dict:
    state: dict = {}
    ctx, brief = agent._Ctx(state, None), brief_of(case)
    with _as(arm, case):
        complaints = agent.extract_complaints(docs_of(case), brief, ctx)
        failed = [x for x in ctx.rs["log"] if "分析失敗" in x]
        pains = (grouped_before if arm == "before" else agent.cluster)(complaints, brief, ctx)
    use = state.get("llm_usage") or []
    return {"pains": pains, "bad": score(pains, case), "notes": [*failed, *(w for w in ctx.warnings if "沒有核對完引用" in w)], "cost": sum(u.get("cost_usd") or 0 for u in use),
            "calls": len(use), "tokens": (sum(u.get("prompt_tokens") or 0 for u in use), sum(u.get("completion_tokens") or 0 for u in use))}


def estimate(repeat: int) -> tuple[int, float]:
    """(calls, US$), on the high side: 2 tokens a character, 1,500 tokens out per call with its thinking. An assumption, not a measurement."""
    price, calls, usd = llm.PRICES["claude-haiku-5-5"][0], 0, 0.0
    for case in CASES:
        batches, posts = -(-len(case["posts"]) // agent.EXTRACT_BATCH), sum(len(p["text"]) for p in case["posts"])
        for ask, group, check in ((pain_before.EXTRACT_SYSTEM, pain_before.CLUSTER_SYSTEM, ""), (prompts.EXTRACT_SYSTEM, prompts.CLUSTER_SYSTEM, prompts.SUPPORT_SYSTEM)):
            n = batches + 1 + bool(check)
            chars = batches * len(ask) + posts + len(group) + 2 * posts + (len(check) + 3 * posts if check else 0) + 400
            calls += n * repeat
            usd += repeat * (chars * 2 * price[0] + n * 1500 * price[4]) / 1e6
    return calls, usd


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pay", action="store_true")
    p.add_argument("--repeat", type=int, default=3, choices=range(1, 6))
    a = p.parse_args(argv)
    calls, usd = estimate(a.repeat)
    for case in CASES:
        print(f"\n# {case['id']}：{case['about']}\n  使用者的痛點：{'；'.join(case['brief']['pain_points'])}")
        for x in case["posts"]:
            print(f"  [{x['need']}] {x['text']}")
    print(f"\n新舊各 {a.repeat} 次：約 {calls} 次呼叫，估計 US${usd:.3f}（假設值，偏高估）", flush=True)
    if not a.pay:
        print("沒有送出任何請求。")
        return 0
    if llm.is_mock():
        print("!! 預演：以下是照標記編的假回覆，不能拿來比較")
    total = {arm: dict.fromkeys(ERRORS, 0) for arm in ("before", "after")}
    done, spent = {"before": 0, "after": 0}, 0.0
    for case in CASES:
        for n in range(1, a.repeat + 1):
            for arm in total:
                try:
                    r = one(arm, case)
                except llm.LLMError as e:                                                      # never counted as a clean run
                    print(f"\n== {case['id']} 第 {n} 次 {arm}：沒有完成（{type(e).__name__}），不列入比較", flush=True)
                    continue
                spent += r["cost"]
                print(f"\n== {case['id']} 第 {n} 次 {arm}：{r['calls']} 次呼叫、US${r['cost']:.5f}、輸入 {r['tokens'][0]}／輸出 {r['tokens'][1]} token", flush=True)
                for x in r["pains"]:
                    print(f"   {'○' if x.unsupported else '●'} {x.summary}" + (f"　[{x.rationale}]" if x.rationale else ""))
                    for e in x.evidence:
                        print(f"        「{e.quote}」")
                for k, found in r["bad"].items():
                    for f in found:
                        print(f"   ✗ {ERRORS[k]}：{f}")
                if r["notes"]:
                    print(f"   不列入比較：{'；'.join(r['notes'])}")
                    continue
                done[arm] += 1
                for k, found in r["bad"].items():
                    total[arm][k] += len(found)
    print(f"\n合計（花費 US${spent:.5f}）\n{'錯誤':<14}舊（{done['before']} 次）　新（{done['after']} 次）")
    for k, name in ERRORS.items():
        print(f"{name:<14}{total['before'][k]}　{total['after'][k]}")
    print("完成次數不同，或差距只有一兩個時，不能說誰比較好。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
