"""缺截圖工具時要講明，不能安靜地讓驗收全部變成「無法判定」。"""
import subprocess

import pytest
from fastapi.testclient import TestClient

from backend.app import toolcheck
from backend.app.main import app


@pytest.fixture(autouse=True)
def fresh():
    toolcheck.screenshot.cache_clear()
    yield
    toolcheck.screenshot.cache_clear()


@pytest.mark.parametrize("result,ok,word", [(0, True, None), (3, False, "Chromium"), (1, False, "playwright"), (FileNotFoundError(), False, "node"),
                                            (subprocess.TimeoutExpired("node", 20), False, "沒有回應")])
def test_health_says_whether_screenshots_work(monkeypatch, tmp_path, caplog, result, ok, word):
    def run(cmd, **k):
        if isinstance(result, Exception):
            raise result
        return subprocess.CompletedProcess(cmd, result)
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "t.db"))
    monkeypatch.setattr(toolcheck.subprocess, "run", run)
    with TestClient(app, base_url="http://127.0.0.1") as c:
        h = c.get("/api/health").json()
    assert h["ok"] is True and h["screenshot"]["ok"] is ok
    if word:
        assert word in h["screenshot"]["reason"] and "npm ci" in h["screenshot"]["reason"] and "無法判定" in caplog.text


def test_missing_package_is_found_for_real(monkeypatch, tmp_path):
    monkeypatch.setattr(toolcheck, "DIR", tmp_path)
    assert toolcheck.screenshot()["ok"] is False
