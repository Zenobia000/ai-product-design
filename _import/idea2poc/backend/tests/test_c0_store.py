"""1→100 的保存層與 AI 介面：同時只有一個、不蓋掉別人的修改、內測花費與專案花費分開。"""
import threading

import pytest

from backend.app import budget, db, usage
from backend.app.testing import ai, fake_ai, store, stubs
from backend.tests.test_bundle import _env  # noqa: F401


@pytest.fixture
def pid(_env):  # noqa: F811
    db.init_db()
    return db.create_project("x", "圖書館", {"budget_usd": 1})["id"]


def new_run(pid, budget_usd=2.0, **kw):
    return store.create_run(pid, **{**dict(device="desktop", target_version=1, persona_version=1, plan_version=1, budget_usd=budget_usd, snapshot={}, progress={}), **kw})


def code(fn, *a, **k):
    with pytest.raises(store.Conflict) as e:
        fn(*a, **k)
    return e.value.code, e.value.extra


def together(fn, n=8):
    """同時呼叫 n 次，回傳（成功的結果, 衝突代碼）。"""
    ok, bad, gate = [], [], threading.Barrier(n)

    def go():
        gate.wait()
        try:
            ok.append(fn())
        except store.Conflict as e:
            bad.append(e.code)
    ts = [threading.Thread(target=go) for _ in range(n)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    return ok, bad


# ---------------------------------------------------------------- 文件與產生工作
def test_documents_keep_every_version_and_refuse_an_old_base(pid):
    assert store.get_doc(pid, "personas") is None
    assert store.save_doc(pid, "personas", 0, "draft", {"n": 1}, [])["version"] == 1
    ok, bad = together(lambda: store.save_doc(pid, "personas", 1, "draft", {"n": 2}, []))
    assert len(ok) == 1 and set(bad) == {"version_conflict"}
    assert code(store.confirm_doc, pid, "personas", 1) == ("version_conflict", {"current_version": 2})
    d = store.confirm_doc(pid, "personas", 2)
    assert d["status"] == "confirmed" and store.confirm_doc(pid, "personas", 2)["confirmed_at"] == d["confirmed_at"]
    assert store.get_doc(pid, "personas", 1)["data"] == {"n": 1} and store.get_doc(pid, "personas", 9) is None
    assert code(store.confirm_doc, pid, "plan", 1)[0] == "version_conflict"


def test_stale_marks_are_added_once_and_keep_the_content(pid):
    store.save_doc(pid, "plan", 0, "confirmed", {"t": 1}, [{"kind": "personas", "ref": "1"}])
    r = {"code": "upstream_changed", "message": "人設改過了"}
    assert store.mark_doc_stale(pid, "plan", r) == 1 and store.mark_doc_stale(pid, "plan", r) == 0
    d = store.get_doc(pid, "plan")
    assert d["stale_reasons"] == [r] and d["data"] == {"t": 1} and d["status"] == "confirmed"


def test_pressing_generate_twice_runs_one_job(pid):
    ok, _ = together(lambda: store.start_job(pid, "personas", {"note": ""}))
    assert sum(new for _, new in ok) == 1 and len({j["token"] for j, _ in ok}) == 1
    token = ok[0][0]["token"]
    assert store.finish_job(pid, "personas", token, "draft", {"n": 1}, [])["version"] == 1
    assert store.finish_job(pid, "personas", token, "draft", {"n": 2}, []) is None          # 同一個結果送兩次
    assert store.get_job(pid, "personas")["status"] == "idle"


def test_a_job_finishing_after_closing_or_restart_is_dropped(pid):
    j, _ = store.start_job(pid, "closing_prd", {})
    db.update_project(pid, status="delivered")
    assert store.finish_job(pid, "closing_prd", j["token"], "ready", {}, []) is None and store.get_doc(pid, "closing_prd") is None
    db.update_project(pid, status="waiting")
    old, _ = store.start_job(pid, "plan", {})
    assert store.interrupted_jobs({"code": "app_interrupted", "message": "重啟"}) == [{"project_id": pid, "kind": "plan"}]
    new, fresh = store.start_job(pid, "plan", {})
    assert fresh and store.finish_job(pid, "plan", old["token"], "draft", {}, []) is None    # 重啟前的舊結果不可以混進來
    assert store.fail_job(pid, "plan", old["token"], "failed", {}) is False and store.get_job(pid, "plan")["status"] == "running"
    assert new["token"] != old["token"]


# ---------------------------------------------------------------- 一輪
def test_only_one_run_uses_the_browser_on_this_machine(pid):
    other = db.create_project("y", "別的專案", {})["id"]
    ok, bad = together(lambda: new_run(pid))
    assert len(ok) == 1 and set(bad) == {"run_active"}
    assert code(new_run, other) == ("run_active", {"project_id": pid, "project_title": "圖書館", "run_id": ok[0]["id"]})


def test_a_paused_run_frees_the_browser_but_blocks_its_own_project(pid):
    other = db.create_project("y", "別的專案", {})["id"]
    a = new_run(pid)
    assert store.move_run(a["id"], ("pending",), status="running") and store.move_run(a["id"], ("pending",), status="running") is None
    store.move_run(a["id"], ("running",), status="paused_budget", reason_code="budget_exceeded")
    assert code(new_run, pid) == ("run_paused", {"run_id": a["id"]})
    b = new_run(other)
    assert code(store.move_run, a["id"], ("paused_budget",), status="running")[0] == "run_active"      # 別人在用，不能繼續
    assert store.get_run(a["id"])["status"] == "paused_budget"
    store.move_run(b["id"], ("pending",), status="stopped")
    assert store.move_run(a["id"], ("paused_budget",), status="running", budget_usd=5)["budget_usd"] == 5
    assert [r["id"] for r in store.list_runs(unfinished=True)] == [a["id"]]
    with pytest.raises(ValueError):
        store.move_run(a["id"], ("running",), project_id="x")


# ---------------------------------------------------------------- 防重送
def test_the_same_question_is_answered_once(pid):
    r, sha = new_run(pid)["id"], store.request_sha({"b": 1, "a": 2})
    assert sha == store.request_sha({"a": 2, "b": 1})
    assert store.answered("att_1", "decide", 1, sha) is None
    store.save_answer(r, "att_1", "decide", 1, sha, {"x": 1}, [{"role": "user"}, {"role": "assistant"}], "haiku")
    assert store.answered("att_1", "decide", 1, sha) == {"x": 1}
    assert code(store.answered, "att_1", "decide", 1, "別的內容")[0] == "turn_conflict"
    assert code(store.answered, "att_1", "decide", 3, sha)[0] == "turn_out_of_order"
    store.save_answer(r, "att_1", "decide", 2, sha, {"x": 2}, [{"role": "user", "n": 2}], "haiku")
    assert store.history("att_1") == ([{"role": "user"}, {"role": "assistant"}, {"role": "user", "n": 2}], "haiku")
    assert store.answered("att_1", "judge", 1, sha) is None                                  # 判定另外編號
    store.forget_history("att_1")
    assert store.history("att_1")[0] == [] and store.answered("att_1", "decide", 2, sha) == {"x": 2}


def test_an_older_database_gets_the_resume_count(pid):
    r = new_run(pid)["id"]
    with db.conn() as c:                      # 還原成更新前的樣子
        c.execute("ALTER TABLE runs DROP COLUMN resumes")
        c.execute("DROP TABLE run_attempts")
    db.init_db()
    assert store.get_run(r)["resumes"] == 0 and store.bind_attempt(r, "att_1", "per_1", "tsk_1") and not store.bind_attempt(r, "att_2", "per_1", "tsk_1")
    store.move_run(r, ("pending",), resumes=1)
    assert store.bind_attempt(r, "att_2", "per_1", "tsk_1")
    db.init_db()                              # 再開一次不會歸零
    assert store.get_run(r)["resumes"] == 1


# ---------------------------------------------------------------- 花費
def test_run_spending_never_uses_up_the_project_budget(pid, monkeypatch):
    r = new_run(pid)["id"]
    usage.set_context(pid, "testing", None, run_id=r, step="decide")
    usage.record_usage("m", 1, 1, 1.5)
    assert budget.provider(pid) == (2.0, 1.5) and budget.status(pid)["spent_usd"] == 0
    budget.check_current(pid)
    usage.record_usage("m", 1, 1, 0.5)
    with pytest.raises(budget.BudgetExceeded):
        budget.check_current(pid)
    usage.set_context(pid, "testing", None, run_id=r, step="judge")                           # 只差判定：再多給上限的 20%
    budget.check_current(pid)
    assert budget.provider(pid) == (2.4, 2.0) and not budget.judging_spent(pid, r)
    monkeypatch.setenv("UXT_JUDGE_EXTRA", "0")
    with pytest.raises(budget.BudgetExceeded):
        budget.check_current(pid)
    for bad in ("x", "-1", "2", "nan"):
        monkeypatch.setenv("UXT_JUDGE_EXTRA", bad)
        assert budget.judge_extra() == 0.2
    monkeypatch.delenv("UXT_JUDGE_EXTRA")
    usage.set_context(pid, "pm", None)
    budget.check_current(pid)
    usage.record_usage("m", 1, 1, 0.25)
    assert budget.provider(pid) == (1.0, 0.25) and db.spent(pid, r) == 2.0
    assert db.usage_summary(pid)["total"]["cost_usd"] == 2.25                                 # 總帳仍看得到全部


# ---------------------------------------------------------------- AI 介面
PRODUCT = ai.Product(title="圖書館", summary="預約座位", source="prototype", acceptance_criteria=[{"id": "AC-1", "description": "能預約"}])


def test_every_step_has_a_fake_that_follows_the_interface(pid):
    r, before = new_run(pid)["id"], usage.context()
    ps = ai.call("personas", pid, ai.PersonasIn(product=PRODUCT, observation={}, debate_personas=[{"id": "P1", "name": "小美"}]))
    assert ps.personas[0].name == "小美" and ps.personas[1].source_persona_id is None
    tasks = ai.call("plan", pid, ai.PlanIn(product=PRODUCT, observation={}, personas=ps.personas)).tasks
    assert tasks[0].acceptance_refs == ["AC-1"]
    first = ai.call("decide", pid, ai.DecideIn(turn=1, history=[], input={}), r, "att_1")
    done = ai.call("decide", pid, ai.DecideIn(turn=2, input={}, history=first.append, tool_result={}, model=first.model, screenshot=ai.Image(id="evd_1", data=b"x")), r, "att_1")
    assert done.tool_call["name"] == "finish_task" and {"type": "image_ref", "id": "evd_1"} in done.append[0]["content"]
    j = ai.call("judge", pid, ai.JudgeIn(round=1, screenshots=[], input={"success_criteria": [{"criterionId": "crt_1"}], "evidence": [{"evidenceId": "evd_1", "visibleText": "預約成功"}]}), r, "att_1")
    assert j.judgment["criteria"][0]["quote"] == "預約成功"
    none = ai.call("analyze", pid, ai.AnalyzeIn(product=PRODUCT, personas=ps.personas, tasks=tasks, attempts=[], actions=[], evidence=[], device="desktop", load_image=lambda i: None), r)
    assert none.analysis["issues"] == []
    two = ai.call("proposals", pid, ai.ProposalsIn(product=PRODUCT, issues=[{"id": "iss_9"}], editable=True)).proposals
    assert [p.label for p in two] == ["A", "B"] and two[0].changes[0].issue_ids == ["iss_9"]
    e = ai.call("edits", pid, ai.EditsIn(plan_items=[{"planItemId": "pli_1"}], source_files=[{"path": "index.html", "content": "<title>館</title>"}])).edits[0]
    assert "<title>館</title>".replace(e["oldText"], e["newText"]) == "<title>館（已修改）</title>"
    assert ai.call("closing_prd", pid, ai.ClosingIn(product=PRODUCT, final_version=2)).requirements[0].source == "ai_inference"
    assert all(callable(getattr(fake_ai, s)) for s in ai.STEPS) and usage.context() == before


def test_a_wrong_answer_or_an_empty_budget_stops_the_step(pid, monkeypatch):
    inp = ai.PersonasIn(product=PRODUCT, observation={})
    monkeypatch.setattr(fake_ai, "personas", lambda i: {"personas": [], "assumptions": []})
    with pytest.raises(ValueError):
        ai.call("personas", pid, inp)
    db.add_usage(pid, "pm", "m", cost_usd=1)
    monkeypatch.setattr(fake_ai, "personas", lambda i: pytest.fail("超過上限不可以再呼叫模型"))
    with pytest.raises(budget.BudgetExceeded):
        ai.call("personas", pid, inp)
    with pytest.raises(TypeError):
        ai.call("plan", pid, inp)


def test_one_revision_at_a_time(pid):
    ok, bad = together(lambda: store.create_revision(pid, 1, "prp_a", {"base_version": 1}))
    assert len(ok) == 1 and set(bad) == {"revision_running"}
    done = store.move_revision(ok[0]["id"], ("running",), "completed", to_version=2)
    assert done["data"] == {"base_version": 1, "to_version": 2} and store.move_revision(ok[0]["id"], ("running",), "failed") is None
    store.create_revision(pid, 1, "prp_b", {})
    assert [r["proposal_id"] for r in store.list_revisions(pid)] == ["prp_a", "prp_b"] and stubs.TASK


def test_a_brand_new_database_can_be_opened_by_several_threads_at_once(tmp_path, monkeypatch):
    errors = []

    def first(gate):
        try:
            gate.wait()
            with db.conn() as c:
                c.execute("CREATE TABLE IF NOT EXISTS t(a)")
        except Exception as e:  # noqa: BLE001
            errors.append(e)
    for n in range(60):
        monkeypatch.setenv("IDEA2POC_DB", str(tmp_path / f"{n}.db"))
        gate = threading.Barrier(4)
        ts = [threading.Thread(target=first, args=(gate,)) for _ in range(4)]
        [t.start() for t in ts]
        [t.join() for t in ts]
    assert not errors
