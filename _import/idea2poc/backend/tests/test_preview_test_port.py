"""內測專用埠：只開得到登記中的版本，只收 GET/HEAD，三條 AI 路徑不呼叫後端。"""
import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from backend.app import db, site_preview, test_grants
from pocrt import preview  # noqa: E402  (site_preview 已把 poc-runtime 加進路徑)
from pocrt import preview as preview_module  # noqa: E402
from pocrt.preview import PreviewServer  # noqa: E402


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
    assert test_grants.ai_calls("run_a") == {"/_ask": 1, "/_fill": 1, "/_tts": 1}      # 只記有沒有
    assert call(port, "/preview/p1/v1/", "POST", data=b"x")[0] == 405
    for method in ("PUT", "DELETE", "OPTIONS"):
        assert call(port, method=method)[0] == 405


def test_only_prototypes_on_the_tester_port_are_marked(port, tmp_path):
    page, mark = b'<!doctype html>\n<html><head><meta charset="UTF-8"></head><body>v1</body></html>', b'name="insightdock-ai-test"'
    (tmp_path / "versions" / "p1" / "v1" / "dist" / "index.html").write_bytes(page)
    test_grants.grant("run_a", "p1-v1")
    test_grants.grant("run_b", "up-v1")
    for path in ("/preview/p1/v1/", "/preview/p1/v1/index.html?x=1"):
        status, body = call(port, path)
        assert status == 200 and body.count(mark) == 1 and body.replace(preview_module.TEST_MARK, b"") == page
    assert call(port, method="HEAD") == (200, b"")
    site = lambda host, path: (200, page, "text/html", {}, {})      # noqa: E731
    product = PreviewServer(tmp_path / "versions", host="127.0.0.1", port=0, site=site).start()
    tester = PreviewServer(tmp_path / "versions", host="127.0.0.1", port=0, site=site, test=test_grants).start()
    try:
        assert call(product.port) == (200, page)
        assert call(tester.port, "/", host="up-v1.localhost") == call(product.port, "/", host="up-v1.localhost") == (200, page)      # 上傳的網站一個字都不改
        assert mark in call(tester.port)[1]
    finally:
        product.stop(); tester.stop()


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


# ---------------------------------------------------------------- 接真金鑰之前：隔離沒有做好就不啟動
def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture()
def outside():
    """這台機器不是 127.0.0.1 的另一個位址，當成執行器那個網路。"""
    try:
        ip = socket.gethostbyname(socket.gethostname())
    except OSError:
        ip = "127.0.0.1"
    if ip.startswith("127."):
        pytest.skip("這台機器只有 127.0.0.1")
    return ip


@pytest.fixture()
def real(tmp_path, monkeypatch):
    """接了執行器、用真的 AI 的設定（不會真的呼叫）；結束時收掉開過的伺服器。"""
    monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / "t.db"))
    db.init_db()
    monkeypatch.setenv("LLM_MOCK", "0")
    monkeypatch.setenv("UXT_TESTER_URL", "http://127.0.0.1:9")
    monkeypatch.setenv("IDEA2POC_PREVIEW_AUTOSTART", "1")
    for k in ("POC_PREVIEW_BIND", "POC_PREVIEW_TEST_BIND", "POC_PREVIEW_TEST_PORT"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setattr(preview, "PREVIEW_PORT", free_port())
    monkeypatch.setattr(preview, "VERSIONS_DIR", tmp_path / "versions")
    monkeypatch.setattr(site_preview, "WAIT_SECONDS", 1.0)
    servers, start = [], PreviewServer.start
    monkeypatch.setattr(PreviewServer, "start", lambda self, *a, **k: servers.append(start(self, *a, **k)) or self)
    yield servers
    for s in servers:
        s.stop()


def use(monkeypatch, **env):
    for k, v in env.items():
        monkeypatch.setenv(f"POC_PREVIEW_{k}", str(v))


def test_the_backend_does_not_start_without_the_tester_port(real, monkeypatch):
    from fastapi.testclient import TestClient
    from backend.app.main import app
    with pytest.raises(RuntimeError, match="POC_PREVIEW_TEST_PORT"):
        with TestClient(app):
            pass


def test_the_product_preview_must_not_be_reachable_for_the_tester(real, outside, monkeypatch):
    for bind in ("0.0.0.0", "0", f"127.0.0.1,{outside}"):
        use(monkeypatch, BIND=bind, TEST_BIND=outside, TEST_PORT=free_port())
        assert "執行器也連得到" in site_preview.test_port_problem(0), bind
    use(monkeypatch, BIND="127.0.0.1", TEST_BIND="127.0.0.2")
    assert "同一個位址" in site_preview.test_port_problem(0)
    use(monkeypatch, TEST_BIND=outside, TEST_PORT="abc")
    assert "數字" in site_preview.test_port_problem(0)


def test_a_right_setup_starts_and_a_second_start_reuses_it(real, outside, monkeypatch):
    use(monkeypatch, TEST_BIND=outside, TEST_PORT=free_port())
    site_preview.ensure()
    assert [s.host for s in real] == ["127.0.0.1", outside]
    site_preview.ensure()
    assert len(real) == 2


def test_something_else_on_the_tester_port_stops_the_start(real, outside, monkeypatch, caplog):
    other = PreviewServer(host=outside, port=0).start()                 # 產品那一種也不算
    use(monkeypatch, TEST_BIND=outside, TEST_PORT=other.port)
    with pytest.raises(RuntimeError, match="開不到"):
        site_preview.ensure()
    monkeypatch.setenv("LLM_MOCK", "1")                                  # 示範模式只警告
    site_preview.ensure()
    end = time.time() + 10
    while "內測的隔離沒有做好" not in caplog.text and time.time() < end:
        time.sleep(0.05)
    assert "內測的隔離沒有做好" in caplog.text


def test_every_listed_address_is_opened(real, outside, monkeypatch):
    monkeypatch.delenv("UXT_TESTER_URL")
    use(monkeypatch, BIND=f"{outside}, 127.0.0.1")
    site_preview.ensure()
    assert all(preview._alive(h, preview.PREVIEW_PORT) for h in (outside, "127.0.0.1"))
    site_preview.ensure()
    assert len(real) == 2


@pytest.mark.parametrize("wide", [False, True])
def test_a_preview_in_its_own_process(real, outside, monkeypatch, tmp_path, wide):
    """試用環境的開法：預覽另開程序、和後端同時啟動。預覽程序的設定和後端不同時，要實際連過才知道。"""
    root, test = Path(__file__).resolve().parents[2], free_port()
    use(monkeypatch, BIND="127.0.0.1", TEST_BIND=outside, TEST_PORT=test)
    monkeypatch.setenv("IDEA2POC_PREVIEW_AUTOSTART", "0")
    monkeypatch.setattr(site_preview, "WAIT_SECONDS", 40.0)
    env = {**os.environ, "PYTHONPATH": str(root), "POC_PREVIEW_PORT": str(preview.PREVIEW_PORT), "POC_VERSIONS_DIR": str(tmp_path / "versions"), "POC_PREVIEW_BIND": "0.0.0.0" if wide else "127.0.0.1"}
    p = subprocess.Popen([sys.executable, "-m", "backend.app.site_preview"], cwd=root, env=env)
    try:
        if wide:
            with pytest.raises(RuntimeError, match="連得到產品預覽"):
                site_preview.ensure()
        else:
            site_preview.ensure()
        assert real == []                                                # 後端自己沒有開
    finally:
        p.kill()
        p.wait()


# ---------------------------------------------------------------- 頁面猛送請求
def test_the_same_call_is_written_once(port, monkeypatch):
    writes, conn = [], db.conn

    def watched():
        class C:
            def __enter__(self):
                self.cm = conn()
                c = self.cm.__enter__()
                c.set_trace_callback(lambda q: writes.append(q) if q.lstrip().upper().startswith("INSERT") else None)
                return c

            def __exit__(self, *a):
                return self.cm.__exit__(*a)
        return C()
    test_grants.grant("run_a", "p1-v1")
    monkeypatch.setattr(db, "conn", watched)
    for _ in range(5):
        test_grants.record("p1-v1", "/_ask")
    assert len(writes) == 1
    test_grants.release("run_a")
    test_grants.grant("run_a", "p1-v1")                                  # 續跑：紀錄還在
    test_grants.grant("run_b", "p1-v1")                                  # 同一版的另一輪：自己也要記到
    test_grants.record("p1-v1", "/_ask")
    assert test_grants.ai_calls("run_a") == test_grants.ai_calls("run_b") == {"/_ask": 1}


def test_an_observation_leaves_no_record(port):
    with test_grants.held("observe:x", "p1-v1"):
        test_grants.record("p1-v1", "/_ask")
        assert test_grants.ai_calls("observe:x")
    assert not test_grants.ai_calls("observe:x")


def silent(port, n):
    out = [socket.create_connection(("127.0.0.1", port), 5) for _ in range(n)]
    time.sleep(0.5)
    return out


def test_connections_to_the_tester_port_are_limited(port, tmp_path):
    test_grants.grant("run_a", "p1-v1")
    held = silent(port, preview._TestServer.most)
    try:
        with pytest.raises(OSError):                                     # 直接關掉，不排隊
            call(port)
    finally:
        [s.close() for s in held]
    end = time.time() + 10
    while True:                                                          # 位置會還回來
        try:
            assert call(port)[0] == 200
            break
        except OSError:
            assert time.time() < end
            time.sleep(0.05)
    product = PreviewServer(tmp_path / "versions", host="127.0.0.1", port=0).start()
    held = silent(product.port, preview._TestServer.most + 8)
    try:
        assert call(product.port)[0] == 200                              # 產品用的埠不受限
    finally:
        [s.close() for s in held]
        product.stop()
