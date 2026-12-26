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


# ---------------------------------------------------------------- 原始碼掃描：之後新增的子程序也要用乾淨環境
LAUNCHERS = {"run", "Popen", "call", "check_call", "check_output", "getoutput", "getstatusoutput",
             "create_subprocess_exec", "create_subprocess_shell"}
OS_LAUNCH = ("exec", "spawn", "posix_spawn", "system", "popen", "fork", "startfile")
BANNED_MODULES = ("multiprocessing", "asyncio.subprocess", "pty")


def violations(source: str) -> list[str]:
    """子程序只能寫成 `subprocess.xxx(..., env=_clean_env())`（或 asyncio.create_subprocess_*），其他寫法一律擋下。
    擋的是手誤與慣性寫法，不防刻意繞過（例如用字串組出模組名稱）。"""
    tree = ast.parse(source)
    bad = []
    annotations = set()   # 型別註記裡提到 subprocess.Popen 不算開子程序
    for node in ast.walk(tree):
        for a in [getattr(node, "annotation", None), getattr(node, "returns", None)]:
            if a is not None:
                annotations |= {id(x) for x in ast.walk(a)}
    called = {id(n.func): n for n in ast.walk(tree) if isinstance(n, ast.Call)}
    attr_bases = {id(n.value) for n in ast.walk(tree) if isinstance(n, ast.Attribute)}

    def flag(node, why):
        bad.append(f"{node.lineno}: {why}")

    for node in ast.walk(tree):
        if id(node) in annotations:
            continue
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name == "_clean_env":
            flag(node, "重新定義 _clean_env")
        elif isinstance(node, ast.Import):
            for a in node.names:
                if a.name.startswith(BANNED_MODULES):
                    flag(node, f"import {a.name}")
                elif a.name in ("subprocess", "os", "asyncio") and a.asname:
                    flag(node, f"import {a.name} as {a.asname}")
        elif isinstance(node, ast.ImportFrom):
            module, names = node.module or "", [a.name for a in node.names]
            if module == "subprocess" or module.startswith(BANNED_MODULES):
                flag(node, f"from {module} import")
            elif module == "os" and any(n.startswith(OS_LAUNCH) or n == "*" for n in names):
                flag(node, f"from os import {names}")
            elif module == "asyncio" and any(n == "subprocess" or n.startswith("create_subprocess") for n in names):
                flag(node, f"from asyncio import {names}")
            elif "ProcessPoolExecutor" in names:
                flag(node, "ProcessPoolExecutor")
            elif "_clean_env" in names and not module.endswith("sandbox"):
                flag(node, f"_clean_env 只能從 sandbox 匯入，不是 {module}")
            elif any(a.asname == "_clean_env" and a.name != "_clean_env" for a in node.names):
                flag(node, "別的東西取名 _clean_env")
        elif isinstance(node, ast.Name):
            if node.id == "subprocess" and id(node) not in attr_bases:
                flag(node, "subprocess 整個模組被當成值傳遞或改名")
            elif node.id == "_clean_env" and isinstance(node.ctx, ast.Store):
                flag(node, "重新定義 _clean_env")
        elif isinstance(node, ast.Attribute):
            base = node.value.id if isinstance(node.value, ast.Name) else None
            if (base == "os" and node.attr.startswith(OS_LAUNCH)) or (base == "asyncio" and node.attr == "subprocess") or node.attr == "ProcessPoolExecutor":
                flag(node, f"{base}.{node.attr}")
            elif (base == "subprocess" and node.attr in LAUNCHERS) or node.attr.startswith("create_subprocess") or node.attr in ("subprocess_exec", "subprocess_shell"):
                call = called.get(id(node))
                if call is None:
                    flag(node, f"{node.attr} 沒有直接呼叫（改名或傳出去）")
                    continue
                env = next((k.value for k in call.keywords if k.arg == "env"), None)
                clean = isinstance(env, ast.Call) and isinstance(env.func, ast.Name) and env.func.id == "_clean_env" and not env.args and not env.keywords
                if not clean:
                    flag(node, f"{node.attr} 的 env 要寫成 env=_clean_env()")
    return bad


@pytest.mark.parametrize("source", [
    "import subprocess\nsubprocess.run(['node'])",
    "import os, subprocess\nsubprocess.run(['node'], env=os.environ)",
    "import os, subprocess\nsubprocess.run(['node'], env={**os.environ, 'CI': '1'})",
    "import subprocess\nsubprocess.run(['node'], env=None)",
    "import subprocess\nsubprocess.run(['node'], env={**_clean_env(), 'X': '1'})",
    "import subprocess\nsubprocess.run(['node'], env=_clean_env() | os.environ)",
    "import subprocess\nsubprocess.run(['node'], **options)",
    "import subprocess\nsubprocess.check_output(['node'])",
    "import subprocess\nsubprocess.getoutput('node x')",
    "from subprocess import run\nrun(['node'])",
    "from subprocess import Popen as P\nP(['node'])",
    "import subprocess as sp\nsp.run(['node'])",
    "import subprocess\nsp = subprocess\nsp.run(['node'])",
    "import subprocess\nstart = subprocess.Popen\nstart(['node'])",
    "import subprocess\ngetattr(subprocess, 'run')(['node'])",
    "import asyncio\nasync def f():\n    await asyncio.create_subprocess_exec('node')",
    "import asyncio\nasync def f():\n    await asyncio.subprocess.create_subprocess_exec('node', env=_clean_env())",
    "from asyncio import create_subprocess_shell",
    "from asyncio import subprocess",
    "import asyncio.subprocess",
    "async def f(loop):\n    await loop.subprocess_exec(P, 'node')",
    "import os\nos.system('node x')",
    "import os\nos.popen('node x')",
    "import os\nos.execv('/usr/bin/node', [])",
    "import os\nos.spawnl(os.P_WAIT, '/usr/bin/node')",
    "import os\nos.posix_spawn('/usr/bin/node', [], os.environ)",
    "from os import execvp",
    "import os as o\no.system('x')",
    "import multiprocessing",
    "from multiprocessing import Process",
    "from concurrent.futures import ProcessPoolExecutor",
    "import subprocess\ndef _clean_env():\n    return None\nsubprocess.run(['node'], env=_clean_env())",
    "from .other import _clean_env",
])
def test_the_scan_catches(source):
    assert violations(source), source


@pytest.mark.parametrize("source", [
    "import subprocess\nfrom .sandbox import _clean_env\nsubprocess.run(['node'], env=_clean_env())",
    "import subprocess\nfrom pocrt.sandbox import _clean_env\np: subprocess.Popen | None = None\ndef f(p: subprocess.Popen) -> subprocess.Popen:\n    try:\n        p.wait()\n    except subprocess.TimeoutExpired:\n        pass",
    "import subprocess\nsubprocess.Popen(['x'], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL, env=_clean_env())",
    "import os\nos.environ.get('X')",
])
def test_the_scan_allows(source):
    assert not violations(source), violations(source)


def test_every_launch_uses_the_clean_environment():
    """之後新增的子程序如果沒用乾淨環境，會拿到後端的金鑰：在這裡擋下。"""
    files = [*(ROOT / "poc-runtime" / "pocrt").rglob("*.py"), *(ROOT / "backend" / "app").rglob("*.py"),
             *(p for p in (ROOT / "backend" / "agents").rglob("*.py") if not {"tests", "eval"} & set(p.parts)),
             ROOT / "backend" / "agents" / "dev" / "tests" / "stress_matrix.py"]   # 工具放在 tests/，但一樣會開 AI 頁面
    definition = ROOT / "poc-runtime" / "pocrt" / "sandbox.py"      # _clean_env 就定義在這裡
    bad = [f"{f.relative_to(ROOT)}:{v}" for f in files for v in violations(f.read_text(encoding="utf-8")) if not (f == definition and "重新定義" in v)]
    assert not bad, bad
