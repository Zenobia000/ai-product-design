"""The old and the new debate prompt on the same made-up topics. Without --pay nothing is sent.

  python -m backend.agents.research.eval.debate_compare                    the topics, and what a comparison costs
  python -m backend.agents.research.eval.debate_compare --pay --repeat 2    PAID; use run_paid.py --debate instead, it takes care of the key

The program counts what it can count. Whether it reads well is for a person: every debate is printed in full."""
from __future__ import annotations

import argparse
import re

from ...common import llm
from .. import zero_to_one as z
from . import debate_before

CASES = [
    {"id": "lunch", "brief": {"title": "午餐比價", "one_liner": "幫上班族找公司附近最便宜的午餐", "target_users": ["上班族"], "must_have": ["列出附近午餐的價格", "依價格排序"]},
     "pains": [("不知道附近哪一家午餐最便宜", "走了三條街才找到一百元以下的"), ("價格要一家一家點進去看", "要比哪家便宜得開十個分頁")]},
    {"id": "tools", "brief": {"title": "社區工具共享", "one_liner": "住戶把很少用到的電鑽、梯子借給鄰居", "target_users": ["社區住戶"], "must_have": ["登記工具借出與歸還", "提醒歸還"]},
     "pains": [("東西借出去忘了還", "電鑽借給樓上三個月都沒還"), ("弄壞了不知道算誰的", "梯子回來的時候腳是歪的，也沒人說")]}]
# words of a researcher, not of someone talking about lunch
_STUDY = re.compile(r"樣本|證據|驗證|門檻|數據|試用|假設|真人|受訪|問卷|訪談|調查|統計|誤差")
_TRADE = re.compile(r"研究|分析|統計|工程師|醫|護理|律師|會計|記者|老師|教授|顧問")            # people whose work it is to talk like that
COUNTS = {"study": "角色講研究用詞", "silent": "有人某一輪沒說話", "dropped": "發言被程式拿掉", "unexplained": "改變立場沒說原因", "one_side_gone": "最後一輪只剩一邊", "long_question": "題目超過 25 字", "no_concern": "少了兩邊在意什麼"}


def state_of(case: dict) -> dict:
    return {"idea_brief": case["brief"], "research_report": {"pain_points": [{"summary": s, "evidence": [{"quote": q, "url": f"https://example.com/{case['id']}/{n}", "source_type": "搜尋"}]}
                                                                              for n, (s, q) in enumerate(case["pains"])]}}


def score(d: dict) -> dict[str, list[str]]:
    bad: dict[str, list[str]] = {k: [] for k in COUNTS}
    who = {p["id"]: p for p in d["personas"]}
    bad["dropped"] = [x["text"] for x in d["dropped"] if x["kind"] == "turn"]
    for q in d["questions"]:
        said = {(t["persona_id"], t["round"]): t for t in q["turns"]}
        for t in q["turns"]:
            p, before = who[t["persona_id"]], said.get((t["persona_id"], t["round"] - 1))
            if _STUDY.search(t["text"]) and not _TRADE.search(p["role"] + p["background"]):
                bad["study"].append(f"{p['name']}：{t['text']}")
            if before and before["stance"] != t["stance"] and not re.search(r"本來|原本|原先|之前", t["text"]):
                bad["unexplained"].append(f"{p['name']}：{t['text']}")
        bad["silent"] += [f"{p['name']} 第 {r} 輪" for p in d["personas"] for r in range(1, z.ROUNDS + 1) if (p["id"], r) not in said]
        last = {t["stance"] for t in q["turns"] if t["round"] == z.ROUNDS}
        if not {"pro", "con"} <= last:
            bad["one_side_gone"].append(q["text"])
        if len(q["text"]) > 25:
            bad["long_question"].append(q["text"])
        bad["no_concern"] += [f"{q['text']}（{q[f'{side}_label']}）" for side in ("pro", "con") if any(t["stance"] == side for t in q["turns"]) and not q[f"{side}_concern"]]
    return bad


def one(arm: str, case: dict) -> dict:
    state, new = state_of(case), z.DEBATE_SYSTEM
    if arm == "before":
        z.DEBATE_SYSTEM = debate_before.DEBATE_SYSTEM
    try:
        d = z.persona_debate(state)
    finally:
        z.DEBATE_SYSTEM = new
    use = state.get("llm_usage") or []
    return {"debate": d, "bad": score(d), "cost": sum(u.get("cost_usd") or 0 for u in use), "output": sum(u.get("completion_tokens") or 0 for u in use)}


def estimate(repeat: int) -> tuple[int, float]:
    """(calls, US$): 4,000 tokens in and 8,000 out per call. The real run of 2026-12-26 used 7,470 out for US$0.0039."""
    price, calls = llm.PRICES["claude-haiku-5-5"][0], len(CASES) * 2 * repeat
    return calls, calls * (4000 * price[0] + 8000 * price[4]) / 1e6


def show(d: dict) -> None:
    who = {p["id"]: p for p in d["personas"]}
    print("   " + "；".join(f"{p['name']}（{p['role']}）" for p in d["personas"]))
    for q in d["questions"]:
        print(f"   # {q['text']}　[{q['pro_label']}] 或 [{q['con_label']}]")
        for t in q["turns"]:
            print(f"     {t['round']} {who[t['persona_id']]['name']}（{ {'pro': q['pro_label'], 'con': q['con_label'], 'neutral': '沒有選邊'}[t['stance']]}）{t['text']}")
        print(f"     [{q['pro_label']}] 在意：{q['pro_concern'] or '（空）'}\n     [{q['con_label']}] 在意：{q['con_concern'] or '（空）'}\n     都同意：{'；'.join(q['common_ground']) or '（空）'}")
    print("   要問真人的：" + "；".join(h["text"] for h in d["hypotheses"]))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pay", action="store_true")
    p.add_argument("--repeat", type=int, default=2, choices=range(1, 6))
    a = p.parse_args(argv)
    calls, usd = estimate(a.repeat)
    for case in CASES:
        print(f"# {case['id']}：{case['brief']['one_liner']}（編的題目）")
    print(f"新舊各 {a.repeat} 次：{calls} 次呼叫，估計 US${usd:.3f}", flush=True)
    if not a.pay:
        print("沒有送出任何請求。")
        return 0
    if llm.is_mock():
        print("!! 預演：以下是假回覆，新舊一樣，不能拿來比較")
    total, done, spent = {arm: dict.fromkeys(COUNTS, 0) for arm in ("before", "after")}, {"before": 0, "after": 0}, 0.0
    for case in CASES:
        for n in range(1, a.repeat + 1):
            for arm in total:
                try:
                    r = one(arm, case)
                except llm.LLMError as e:                      # never counted as a clean run
                    print(f"\n== {case['id']} 第 {n} 次 {arm}：沒有完成（{type(e).__name__}），不列入比較", flush=True)
                    continue
                spent += r["cost"]
                print(f"\n== {case['id']} 第 {n} 次 {arm}：US${r['cost']:.5f}、輸出 {r['output']} token", flush=True)
                show(r["debate"])
                if not any(q["turns"] for q in r["debate"]["questions"]):
                    print("   沒有可用的辯論，不列入比較")
                    continue
                done[arm] += 1
                for k, found in r["bad"].items():
                    total[arm][k] += len(found)
                    for f in found:
                        print(f"   ✗ {COUNTS[k]}：{f}")
    print(f"\n合計（花費 US${spent:.5f}）\n{'項目':<14}舊（{done['before']} 次）　新（{done['after']} 次）")
    for k, name in COUNTS.items():
        print(f"{name:<14}{total['before'][k]}　{total['after'][k]}")
    print("舊的提示詞沒有要求「兩邊在意什麼」，那一項一定比較多。好不好懂要由人讀上面的內容判斷。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
