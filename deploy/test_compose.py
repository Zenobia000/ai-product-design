"""啟動設定的檢查（只讀設定，不開容器）：python -m pytest deploy/test_compose.py。需要 docker compose。"""
import json
import os
import subprocess
from pathlib import Path

import pytest

from real_check import problems

ROOT = Path(__file__).resolve().parents[1]
REAL = {"ANTHROPIC_API_KEY": "x" * 24, "IDEA2POC_BUDGET_USD": "1.2", "UXT_RUN_BUDGET_USD": "0.8"}      # 假的金鑰


def config(real=False, **env):
    files = ["-f", "compose.yaml"] + (["-f", "compose.real.yaml"] if real else [])
    clean = {k: v for k, v in os.environ.items() if k not in REAL}
    return subprocess.run(["docker", "compose", "--env-file", os.devnull, *files, "config", "--format", "json"], cwd=ROOT, env={**clean, **env}, capture_output=True)


def services(*a, **k):
    out = config(*a, **k)
    assert out.returncode == 0, out.stderr.decode()
    return json.loads(out.stdout)["services"]


def test_only_the_frontend_opens_ports_and_only_on_this_machine():
    s = services()
    assert [n for n in s if s[n].get("ports")] == ["frontend"]
    assert {p["host_ip"] for p in s["frontend"]["ports"]} == {"127.0.0.1"}


def test_the_tester_is_on_its_own_network_and_only_told_about_the_test_port():
    s = services()
    env, nets = s["backend"]["environment"], s["backend"]["networks"]
    assert list(s["tester"]["networks"]) == ["link"] and s["preview"]["network_mode"] == "service:backend"
    assert env["POC_PREVIEW_BIND"].split(",") == [nets["web"]["ipv4_address"], "127.0.0.1"]
    assert env["POC_PREVIEW_TEST_BIND"] == nets["link"]["ipv4_address"] == env["UXT_STEPS_BIND"]
    assert env["HOST"] == nets["web"]["ipv4_address"]
    assert s["tester"]["environment"]["UXT_PREVIEW_UPSTREAM"] == f"backend:{env['POC_PREVIEW_TEST_PORT']}"
    assert all(s["preview"]["environment"][k] == env[k] for k in env if k.startswith("POC_"))


def test_the_demo_has_no_key_and_real_ai_gives_it_to_the_backend_only():
    demo, real = services(ANTHROPIC_API_KEY=REAL["ANTHROPIC_API_KEY"]), services(True, **REAL)
    assert REAL["ANTHROPIC_API_KEY"] not in json.dumps(demo) and demo["backend"]["environment"]["LLM_MOCK"] == "1"
    assert [n for n in real if REAL["ANTHROPIC_API_KEY"] in json.dumps(real[n])] == ["backend"]
    assert real["backend"]["environment"]["LLM_MOCK"] == "0"


@pytest.mark.parametrize("name", REAL)
def test_real_ai_needs_the_key_and_both_caps(name):
    for value in ({}, {name: ""}):
        out = config(True, **{**{k: v for k, v in REAL.items() if k != name}, **value})
        assert out.returncode and name in out.stderr.decode()


def test_wrong_values_are_refused_before_the_backend_starts():
    assert problems(REAL) == []
    for name, bad in [("ANTHROPIC_API_KEY", 'x "y"' + "x" * 20), ("IDEA2POC_BUDGET_USD", "0"), ("UXT_RUN_BUDGET_USD", "abc"), ("UXT_RUN_BUDGET_USD", "-1")]:
        assert name in "".join(problems({**REAL, name: bad}))
