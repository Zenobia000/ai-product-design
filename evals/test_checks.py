"""evals 總執行入口：驗證檢查器本身與評估管線（乾跑）。

兩種跑法，結果相同：
  pytest evals                     # CI 用（docs/08 §CI 第 2 步）
  python evals/test_checks.py      # 沒裝 pytest 時；結束碼 0＝全過、1＝有失敗

每個案例用子行程跑檢查器或 run_eval.py，比對結束碼：
  - 合格資料 → 0；錯誤資料 → 1（檢查器必須抓得到錯）。
  - run_eval 乾跑：合格錄製 → 0、錯誤錄製 → 2（含 schema 擋下的 ERROR）。
新增種子組時，在 CASES 加一列即可。
"""
import os
import subprocess
import sys
from pathlib import Path

EVALS = Path(__file__).resolve().parent
D, C = EVALS / "data", EVALS / "checks"
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")


def _checker(script, inp, out, *labels):
    return [str(C / script), str(D / inp), str(D / out), *[str(D / x) for x in labels]]


# (案例名稱, 參數, 預期結束碼)
CASES = []
for tag, inp, labels in [("", "prec-run-input.json", ["prec-human-observations.json"]),
                         ("-subscribe", "prec-subscribe-run-input.json", ["prec-subscribe-human-observations.json"])]:
    CASES += [(f"PREC{tag}-good", _checker("check_prec_output.py", inp, f"prec{tag}-output-good.json", *labels), 0),
              (f"PREC{tag}-bad", _checker("check_prec_output.py", inp, f"prec{tag}-output-bad.json"), 1)]
CASES += [
    ("DIRC-good", _checker("DIRC-check_output.py", "DIRC-input.json", "DIRC-output-good.json", "DIRC-researcher-labels.json"), 0),
    ("DIRC-bad", _checker("DIRC-check_output.py", "DIRC-input.json", "DIRC-output-bad.json"), 1),
    ("REDS-good", _checker("REDS-check_output.py", "REDS-input.json", "REDS-output-good.json", "REDS-designer-submissions.json"), 0),
    ("REDS-bad", _checker("REDS-check_output.py", "REDS-input.json", "REDS-output-bad.json"), 1),
    ("CORE-good", [str(C / "CORE-check_model_calls.py"), str(D / "CORE-model-calls-good.json"), "--demo-single-route"], 0),
    ("CORE-bad", [str(C / "CORE-check_model_calls.py"), str(D / "CORE-model-calls-bad.json"), "--demo-single-route"], 1),
]
for tag in ["", "-subscribe"]:
    CASES += [(f"DLVR{tag}-good", _checker("DLVR-check_output.py", f"DLVR{tag}-input.json", f"DLVR{tag}-output-good.json",
                                           f"DLVR{tag}-pm-edits.json", f"DLVR{tag}-researcher-annotations.json"), 0),
              (f"DLVR{tag}-bad", _checker("DLVR-check_output.py", f"DLVR{tag}-input.json", f"DLVR{tag}-output-bad.json"), 1)]
for f in ["guide", "refuse", "revise"]:   # AI 管家（T62，ADR-010）
    CASES += [(f"GUIDE-{f}-good", _checker("GUIDE-check_output.py", f"GUIDE-{f}-input.json", f"GUIDE-{f}-output-good.json"), 0),
              (f"GUIDE-{f}-bad", _checker("GUIDE-check_output.py", f"GUIDE-{f}-input.json", f"GUIDE-{f}-output-bad.json"), 1)]
for k in ["output", "down-output"]:   # ONPR 地端機敏分析（T71）：成功與地端不可用兩種情境
    CASES += [(f"ONPR-{k}-good", _checker("ONPR-check_output.py", "ONPR-input.json", f"ONPR-{k}-good.json",
                                          "ONPR-researcher-review.json"), 0),
              (f"ONPR-{k}-bad", _checker("ONPR-check_output.py", "ONPR-input.json", f"ONPR-{k}-bad.json"), 1)]
RUN = str(EVALS / "run_eval.py")
GUIDE_MODS = "PREC,DLVR,GUIDE,GUIDE_REFUSE,GUIDE_REVISE"
CASES += [
    ("run_eval-replay-good", [RUN, "--replay", str(EVALS / "recordings" / "good")], 0),
    ("run_eval-replay-bad", [RUN, "--replay", str(EVALS / "recordings" / "bad")], 2),
    ("run_eval-replay-subscribe", [RUN, "--seed-set", "subscribe", "--replay", str(EVALS / "recordings" / "subscribe-good")], 0),
    # T45 真模型錄製（qwen3-vl:8b-instruct）回歸：組裝邏輯或檢查器改動後，真輸出仍應通過
    ("run_eval-replay-instruct-real", [RUN, "--replay", str(EVALS / "recordings" / "qwen3-vl-8b-instruct-r1")], 0),
    # T62：AI 管家真模型錄製、展示備援（人工檢查版）、拒絕分類評估集
    ("run_eval-replay-guide-real", [RUN, "--modules", "GUIDE,GUIDE_REFUSE,GUIDE_REVISE", "--replay",
                                    str(EVALS / "recordings" / "qwen3-vl-8b-instruct-guide")], 0),
    ("demo-backup-subscribe", [RUN, "--seed-set", "subscribe", "--modules", GUIDE_MODS, "--replay",
                               str(EVALS / "recordings" / "demo-backup")], 0),
    ("demo-backup-dirc", [RUN, "--modules", "DIRC", "--replay", str(EVALS / "recordings" / "demo-backup")], 0),
    ("run_eval-replay-onpr-real", [RUN, "--modules", "ONPR", "--replay", str(EVALS / "recordings" / "qwen3-vl-8b-instruct-onpr")], 0),
    ("demo-backup-onpr", [RUN, "--modules", "ONPR", "--replay", str(EVALS / "recordings" / "demo-backup")], 0),
    ("guide-classify-real", [str(EVALS / "classify_eval.py"), "--replay",
                             str(EVALS / "recordings" / "qwen3-vl-8b-instruct-guide" / "GUIDE_CLASSIFY.json")], 0),
]


def _run(args):
    r = subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding="utf-8", env=ENV)
    return r.returncode, r.stdout + r.stderr


def _make_test(args, expected):
    def test():
        code, out = _run(args)
        assert code == expected, f"結束碼 {code}，預期 {expected}\n{out[-2000:]}"
    return test


# 讓 pytest 每個案例各收成一個測試
for _name, _args, _exp in CASES:
    globals()["test_" + _name.replace("-", "_")] = _make_test(_args, _exp)


if __name__ == "__main__":
    failed = 0
    for name, args, exp in CASES:
        code, out = _run(args)
        ok = code == exp
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name:28s} 結束碼 {code}（預期 {exp}）")
        if not ok:
            print(out[-2000:])
    print(f"\n{len(CASES) - failed}/{len(CASES)} 通過")
    sys.exit(1 if failed else 0)
