"""用真的 AI 之前：金鑰與兩個花費上限少一個、或寫錯，就不啟動。不印出金鑰。"""
import os
import re
import sys


def problems(env) -> list[str]:
    out = []
    if not re.fullmatch(r"[A-Za-z0-9_-]{20,}", env.get("ANTHROPIC_API_KEY", "")):
        out.append("ANTHROPIC_API_KEY 沒有設定，或含有空白、引號、換行")
    for name, what in (("IDEA2POC_BUDGET_USD", "0→1 每個專案"), ("UXT_RUN_BUDGET_USD", "1→100 每輪內測")):
        v = env.get(name, "")
        if not re.fullmatch(r"[0-9]{1,3}(\.[0-9]+)?", v) or float(v) <= 0:
            out.append(f"{name}（{what}的花費上限，美元）要是大於 0、小於 1000 的數字")
    return out


if __name__ == "__main__":
    if bad := problems(os.environ):
        sys.exit("沒有啟動：" + "；".join(bad))
    print(f"真的 AI。花費上限（美元）：0→1 每個專案 {os.environ['IDEA2POC_BUDGET_USD']}；1→100 每輪內測 {os.environ['UXT_RUN_BUDGET_USD']}（判定結果最多再多兩成）", flush=True)
