"""backend 送給執行器的內容要符合執行器自己的契約檔；任一邊改了格式、另一邊沒跟上，這裡就會失敗。
走真的流程，只在送出的地方檢查；網址用真的組法（不是假執行器的 preview.invalid）。"""
import copy

import pytest

from backend.agents.testing import contracts
from backend.app.testing import fake_tester, tester
from backend.tests.test_c1_documents import ready
from backend.tests.test_c3_runs import begin, done, quick, until  # noqa: F401
from backend.tests.test_c5_changes import choose, last, proposed, uploaded
from backend.tests.test_mvp_contract import client, drive, pid  # noqa: F401

SHAPE = {"/internal/observe": "observeRequest", "/internal/runs": "createRunRequest", "/internal/files/inspect": "inspectRequest", "/internal/files/apply": "applyRequest"}


def problems(path, body):
    return contracts.errors(f"internal.schema.json#/$defs/{SHAPE[path]}", body)


@pytest.fixture
def sent(monkeypatch):
    """[(路徑, 內容)]。背景工作也會送，所以先收下來，最後一起檢查。"""
    got = []

    def call(method, path, body=None, timeout=120, raw=False):
        if body is not None:
            got.append((path, copy.deepcopy(body)))
        return {} if path == "/internal/observe" else fake_tester.call(method, path, body)      # 假執行器沒有這一項；假 AI 不看畫面
    monkeypatch.setenv("UXT_PREVIEW_URL", "http://{host}.localhost:4173")
    monkeypatch.delenv("UXT_SITE_URL", raising=False)
    monkeypatch.setenv("UXT_TESTER_URL", "http://tester.invalid")      # 當成已接執行器；call 換掉了，不會真的連
    monkeypatch.setattr(tester, "call", call)
    return got


def check(sent, *paths):
    assert {p for p, _ in sent} == set(paths)
    assert [(p, e) for p, body in sent if (e := problems(p, body))] == []
    targets = [b["target"] for _, b in sent if "target" in b]
    assert targets and all(t["network"] == "preview" and ".localhost:4173" in t["startUrl"] for t in targets)


@pytest.mark.parametrize("device", ["desktop", "mobile"])
def test_a_prototype_run_is_sent_as_the_tester_expects(client, sent, device):      # noqa: F811
    p = drive(client, until="trial")["id"]
    ready(client, p)
    until(client, begin(client, p, device=device), done)
    check(sent, "/internal/observe", "/internal/runs")


def test_an_uploaded_site_is_sent_as_the_tester_expects(client, pid, sent):      # noqa: F811
    d = proposed(client, pid, uploaded(client, pid))
    choose(client, pid, d["proposals"][0]["id"])
    assert last(client, pid, "completed", "failed")["status"] == "completed"
    check(sent, *SHAPE)


def test_a_request_without_network_is_refused(client, pid, sent):      # noqa: F811
    uploaded(client, pid)
    bodies = [(p, b) for p, b in sent if "target" in b]
    assert {p for p, _ in bodies} == {"/internal/observe", "/internal/runs"}
    for path, body in bodies:
        assert not problems(path, body)
        body["target"].pop("network")
        assert problems(path, body)
