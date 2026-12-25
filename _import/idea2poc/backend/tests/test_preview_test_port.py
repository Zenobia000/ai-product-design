"""內測專用埠：只開得到登記中的版本，只收 GET/HEAD，三條 AI 路徑不呼叫後端。"""
import json
import urllib.error
import urllib.request

import pytest

from backend.app import db, site_preview, test_grants
from pocrt.preview import PreviewServer  # noqa: E402  (site_preview 已把 poc-runtime 加進路徑)


@pytest.fixture()
def port(tmp_path, monkeypatch):
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "t.db"))
    db.init_db()
    dist = tmp_path / "versions" / "p1" / "v1" / "dist"
    dist.mkdir(parents=True)
    (dist / "index.html").write_text("<h1>v1</h1>", encoding="utf-8")
    s = PreviewServer(tmp_path / "versions", host="127.0.0.1", port=0, fill_backend="http://127.0.0.1:1", test=test_grants).start()
    yield s.port
    s.stop()


def call(port, path="/preview/p1/v1/", method="GET", host="p1-v1.localhost", data=None):
    r = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data, method=method, headers={"Host": f"{host}:4173"})
    try:
        with urllib.request.urlopen(r, timeout=5) as res:
            return res.status, res.read()
    except urllib.error.HTTPError as e:
        return e.code, b""


def test_only_registered_versions_and_only_while_registered(port):
    assert call(port)[0] == 404
    test_grants.grant("run_a", "P1-v1")
    test_grants.grant("observe_b", "p1-v1")
    assert call(port) == (200, b"<h1>v1</h1>")
    test_grants.release("observe_b")                       # 另一個使用者還在
    assert call(port)[0] == 200
    test_grants.release("run_a")
    assert call(port)[0] == 404
    assert call(port, host="127.0.0.1")[0] == 404          # 沒有版本主機名稱：不轉址


def test_grant_expires(port, monkeypatch):
    monkeypatch.setattr(test_grants, "TTL_S", -1)
    test_grants.grant("run_a", "p1-v1")
    assert call(port)[0] == 404


def test_ai_routes_answer_off_and_are_counted(port):
    test_grants.grant("run_a", "p1-v1")
    for route in ("/_ask", "/_fill", "/_ask", "/_tts"):
        status, body = call(port, route, "POST", data=b'{"q":"secret"}')
        out = json.loads(body)
        assert status == 200 and (out.get("source") == "off" or out.get("ok") is False)
    assert test_grants.ai_calls("run_a") == {"/_ask": 2, "/_fill": 1, "/_tts": 1}
    assert call(port, "/preview/p1/v1/", "POST", data=b"x")[0] == 405
    for method in ("PUT", "DELETE", "OPTIONS"):
        assert call(port, method=method)[0] == 405


def test_unreadable_registry_refuses_with_503(port, monkeypatch):
    def broken(label):
        raise OSError("no database")
    monkeypatch.setattr(test_grants, "allow", broken)
    assert call(port)[0] == 503


def test_test_port_needs_its_own_address(monkeypatch):
    monkeypatch.setenv("POC_PREVIEW_TEST_PORT", "4174")
    for bad in ("", "0.0.0.0"):
        monkeypatch.setenv("POC_PREVIEW_TEST_BIND", bad)
        with pytest.raises(RuntimeError):
            site_preview.test_server()


def test_label_comes_from_the_start_url():
    from backend.app.testing import tester
    assert tester.preview_label("http://prj_ab-v2.localhost:4173/preview/prj_ab/v2/#/x") == "prj_ab-v2"
