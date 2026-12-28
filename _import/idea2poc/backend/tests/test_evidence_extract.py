"""第 6 步擷取：只做還沒擷取的檔案，已審核的結果不動；途中新增、失敗重試、舊資料與結束的那一刻。"""
from __future__ import annotations

import threading
import time

import pytest
from fastapi.testclient import TestClient

from backend.app import db, validation
from backend.app.main import app


@pytest.fixture
def pid():
    db.init_db()
    return db.create_project("x", "x", {})["id"]


class Agent:
    """每個檔案一則證言、一條結論；記下送了哪些檔案。"""
    def __init__(self, before=None, quiet=()):
        self.seen, self.before, self.quiet = [], before, quiet

    def __call__(self, pid, file, text, n, hyps):
        self.seen.append(file["name"])
        if self.before:
            self.before(file["name"])
        if file["name"] in self.quiet:
            return {"testimonies": [], "findings": [], "dropped": []}
        return {"testimonies": [{"id": f"T{n}", "quote": text, "respondent_label": file["name"]}],
                "findings": [{"statement": f"結論 {file['name']}", "stance": "support", "testimony_ids": [f"T{n}"]}], "dropped": []}


def add(pid, name):
    return validation.add_file(pid, name, f"{name} 裡說的話", "專案內", None, "")


def said(r):
    return {t["respondent_label"]: t["review_status"] for t in r["testimonies"]}


def wait(pid):
    end = time.monotonic() + 20
    while validation.extracting(pid):
        assert time.monotonic() < end
        time.sleep(0.02)
    return validation.current(pid)


@pytest.mark.parametrize("status", ["verified", "rejected"])
def test_a_second_file_leaves_the_reviewed_first_one_alone(pid, status):
    agent = Agent()
    add(pid, "a.txt")
    validation.extract(pid, agent)
    before = validation.review(pid, "T1", status)
    add(pid, "b.txt")
    r = validation.extract(pid, agent)
    assert agent.seen == ["a.txt", "b.txt"] and said(r) == {"a.txt": status, "b.txt": "pending"}
    assert r["testimonies"][0] == before["testimonies"][0] and r["findings"][0] == before["findings"][0]      # 證言全退回的結論也留著
    assert [f["statement"] for f in r["findings"]] == ["結論 a.txt", "結論 b.txt"] and len({t["id"] for t in r["testimonies"]}) == 2


def test_a_file_added_during_extraction_is_done_in_the_same_round(pid):
    def more(name):
        if name == "a.txt":
            add(pid, "b.txt")
            assert not validation.begin_extract(pid)
    agent = Agent(more)
    add(pid, "a.txt")
    assert validation.begin_extract(pid)
    r = validation.extract(pid, agent)
    assert agent.seen == ["a.txt", "b.txt"] and r["extract_status"] == "idle" and not validation.extracting(pid)


def test_a_file_added_at_the_very_end_can_start_the_next_round(pid, monkeypatch):
    """結束時「確認沒有新檔案」和「放手」在同一個鎖裡：另一個執行緒此時加檔案，begin_extract 一定成功。"""
    agent, got = Agent(), []
    add(pid, "a.txt")
    assert validation.begin_extract(pid)
    save = validation._save
    late: list[threading.Thread] = []

    def other():
        add(pid, "b.txt")
        got.append(validation.begin_extract(pid))

    def saving(p, r):
        if r["extract_status"] == "idle" and not late and r["testimonies"]:
            late.append(threading.Thread(target=other))
            late[0].start()
            time.sleep(0.3)                                 # 讓它先去排隊等鎖
        return save(p, r)
    monkeypatch.setattr(validation, "_save", saving)
    validation.extract(pid, agent)
    late[0].join(10)
    assert got == [True] and validation.extracting(pid)
    assert set(said(validation.extract(pid, agent))) == {"a.txt", "b.txt"} and agent.seen == ["a.txt", "b.txt"]


def test_the_finished_round_does_not_let_go_of_the_next_one(pid, monkeypatch):
    """上一輪收尾（寫工作紀錄）時已經開始下一輪：上一輪不可以把下一輪的執行記號拿掉。"""
    with TestClient(app) as c:
        monkeypatch.setattr("backend.app.registry.get_extractor", lambda: (Agent(), False))
        add(pid, "a.txt")
        finish, ended, go = db.finish_task, threading.Event(), threading.Event()

        def slow(*a):
            ended.set()
            go.wait(10)
            finish(*a)
        monkeypatch.setattr(db, "finish_task", slow)
        workers = set(threading.enumerate())
        assert c.post(f"/api/projects/{pid}/real-evidence/extract").status_code == 202 and ended.wait(10)
        mine = set(threading.enumerate()) - workers
        assert validation.begin_extract(pid)
        go.set()
        for t in mine:
            t.join(3)
        assert validation.extracting(pid)
        validation.end_extract(pid)


def test_a_failed_file_does_not_block_others_and_a_retry_does_only_that_one(pid, monkeypatch):
    broken = [True]

    def fail(name):
        if name == "a.txt" and broken[0]:
            raise RuntimeError("斷線")
    agent = Agent(fail)
    monkeypatch.setattr("backend.app.registry.get_extractor", lambda: (agent, False))
    add(pid, "a.txt")
    add(pid, "b.txt")
    with TestClient(app) as c:
        url = f"/api/projects/{pid}/real-evidence"
        assert c.post(f"{url}/extract").status_code == 202
        r = wait(pid)
        assert r["extract_status"] == "error" and "a.txt" in r["extract_error"] and agent.seen == ["a.txt", "b.txt"] and said(r) == {"b.txt": "pending"}
        assert c.post(f"{url}/testimonies/{r['testimonies'][0]['id']}/review", json={"review_status": "verified"}).status_code == 200
        broken[0] = False
        assert c.post(f"{url}/extract").status_code == 202
        r = wait(pid)
    assert r["extract_status"] == "idle" and agent.seen == ["a.txt", "b.txt", "a.txt"] and said(r) == {"a.txt": "pending", "b.txt": "verified"}


def test_a_file_without_testimonies_is_done_once(pid):
    agent = Agent(quiet=("a.txt",))
    add(pid, "a.txt")
    assert not validation.load(pid)["files"][0]["extracted"]
    for _ in range(2):
        r = validation.extract(pid, agent)
    assert agent.seen == ["a.txt"] and r["files"][0]["extracted"] and r["extract_status"] == "idle"


def test_old_files_with_testimonies_count_as_done(pid):
    for name in ("a.txt", "b.txt"):
        add(pid, name)
    validation.extract(pid, Agent(quiet=("b.txt",)))
    validation.review(pid, "T1", "verified")
    old = db.get_artifact(pid, "evidence_report")
    for f in old["files"]:
        del f["extracted"]
    db.save_artifact(pid, "evidence_report", old, "research")
    assert [f["extracted"] for f in validation.current(pid)["files"]] == [True, False]
    agent = Agent(quiet=("b.txt",))
    for _ in range(2):
        r = validation.extract(pid, agent)
    assert agent.seen == ["b.txt"] and said(r) == {"a.txt": "verified"}        # 舊資料的 0 則證言分不出來，補做一次後就記住


def test_deleting_a_file_during_and_after_extraction(pid):
    ids = {}

    def drop(name):
        if name == "a.txt":
            validation.delete_file(pid, ids["a.txt"])
    for name in ("a.txt", "b.txt"):
        ids[name] = add(pid, name)["id"]
    r = validation.extract(pid, Agent(drop))
    assert set(said(r)) == {"b.txt"} and [f["statement"] for f in r["findings"]] == ["結論 b.txt"]
    ids["c.txt"] = add(pid, "c.txt")["id"]

    def fail(name):
        raise RuntimeError("斷線")
    assert validation.extract(pid, Agent(fail))["extract_status"] == "error"
    validation.delete_file(pid, ids["c.txt"])
    assert validation.current(pid)["extract_status"] == "idle"
    validation.delete_file(pid, ids["b.txt"])
    r = validation.current(pid)
    assert r["empty"] and not r["testimonies"] and not r["findings"]
