"""後端開的子程序（node、Chromium、語音引擎）拿不到金鑰與內部 token。

不是檢查呼叫時傳了什麼，而是讓真的子程序把自己的環境寫下來再看。假的金鑰字串，不會呼叫任何模型。
"""
import ast
import os
import stat
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "poc-runtime"))
from pocrt import audit, export, sandbox, screenshot, tts, ttsd   # noqa: E402

from backend.app import toolcheck   # noqa: E402

SECRETS = {"ANTHROPIC_API_KEY": "sk-ant-FAKE-must-not-reach-a-child", "OPENAI_API_KEY": "sk-FAKE-must-not-reach-a-child",
           "UXT_INTERNAL_TOKEN": "FAKE-internal-token", "UXT_BACKEND_TOKEN": "FAKE-backend-token"}


@pytest.fixture
def child(tmp_path, monkeypatch):
    """假的 node（放在 PATH 最前面），也當假的語音引擎用：把收到的環境寫進檔案。回傳讀那個檔案的函式。"""
    if os.name == "nt":
        pytest.skip("假的執行檔是 shell 腳本")
    dump = tmp_path / "env.txt"
    exe = tmp_path / "node"
    exe.write_text(f"#!/bin/sh\n{{ echo \"RAN=$1\"; env; }} > '{dump}'\ncat > /dev/null\necho '{{\"pages\": []}}'\n")
    exe.chmod(exe.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{tmp_path}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", "/somewhere/browsers")
    for k, v in SECRETS.items():
        monkeypatch.setenv(k, v)

    def seen() -> dict:
        for _ in range(100):   # 常駐引擎不等子程序結束就回來
            if dump.exists() and "PATH=" in dump.read_text():
                break
            time.sleep(0.05)
        env = dict(line.split("=", 1) for line in dump.read_text().splitlines() if "=" in line)
        dump.unlink()
        return env
    seen.exe = str(exe)
    return seen


def check(env: dict):
    text = "\n".join(f"{k}={v}" for k, v in env.items())
    leaked = [k for k, v in SECRETS.items() if k in env or v in text]
    assert not leaked, f"子程序拿到了 {leaked}"
    assert env["PATH"] and env["PLAYWRIGHT_BROWSERS_PATH"] == "/somewhere/browsers"


def browser_script(env: dict, name: str):
    """四支會用 Chromium 開 AI 頁面的腳本：確認真的跑到那一支，而且環境是乾淨的。"""
    assert env["RAN"].endswith(name), env["RAN"]
    check(env)


def test_audit(child):
    audit.audit_poc("http://127.0.0.1:1/", routes=[{"pattern": "/", "visit": "/"}])
    browser_script(child(), "audit.mjs")


def test_screenshot(child, tmp_path):
    screenshot.run_steps("http://127.0.0.1:1/", [], str(tmp_path / "out"))
    browser_script(child(), "shot.mjs")


def test_export(child, tmp_path):
    export._shoot(tmp_path / "poc.html", [])
    browser_script(child(), "pages.mjs")


def test_stress_detector(child):
    sys.path.insert(0, str(ROOT / "backend" / "agents" / "dev" / "tests"))
    import stress_matrix
    stress_matrix.run_detector({"url": "http://127.0.0.1:1/"})
    browser_script(child(), "stress.mjs")


def test_toolcheck(child):
    toolcheck.screenshot.cache_clear()
    try:
        toolcheck.screenshot()
        check(child())
    finally:
        toolcheck.screenshot.cache_clear()


def test_build_commands(child, tmp_path):
    sandbox._run(["node"], tmp_path, 10)
    check(child())


def test_tts_engine(child):
    tts.VitsEngine(child.exe, "model")._run([], [(1, "好")], time.time() + 10, lambda line: None)
    check(child())


def test_guahang_engine(child, tmp_path):
    tts.GuaHangEngine(child.exe, "code", None).synthesize([("a", "好")], tmp_path / "wav", time.time() + 10)
    check(child())


def test_command_engine(child, tmp_path):
    tts.CmdNanEngine(f"{child.exe} {{out}}").synthesize([("a", "好")], tmp_path / "wav", time.time() + 10)
    check(child())


def test_warm_engine(child):
    ttsd._Warm([child.exe])._start()
    check(child())


def test_every_launch_passes_an_environment():
    """之後新增的子程序如果沒給 env，會整包繼承後端的環境：在這裡擋下。"""
    files = [*(ROOT / "poc-runtime" / "pocrt").rglob("*.py"), *(ROOT / "backend" / "app").rglob("*.py"),
             *(p for p in (ROOT / "backend" / "agents").rglob("*.py") if not {"tests", "eval"} & set(p.parts)),
             ROOT / "backend" / "agents" / "dev" / "tests" / "stress_matrix.py"]   # 工具放在 tests/，但一樣會開 AI 頁面
    bare = []
    for f in files:
        for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name)):
                continue
            name = f"{node.func.value.id}.{node.func.attr}"
            launches = name.startswith(("subprocess.", "asyncio.create_subprocess")) or name in ("os.system", "os.popen")
            if launches and not any(k.arg == "env" for k in node.keywords):
                bare.append(f"{f.relative_to(ROOT)}:{node.lineno} {name}")
    assert not bare, bare
