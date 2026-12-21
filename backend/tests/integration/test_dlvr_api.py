"""DLVR-1 的整合測試（記憶體實作＋模型替身）：FR-DLVR-01~06，以及失敗路徑、冪等、撤回阻擋。

BDD 綁定在 tests/bdd/steps/test_06_deliverables_draft.py；這裡驗 BDD 沒覆蓋的 DoD 與失敗路徑。
模型一律用 FakeModelClient 的 queue_response 餵固定輸出，不呼叫真模型。
"""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from insightdock.core.api import build_router, install_error_handlers
from insightdock.core.contracts import Deliverable, ExportOutcome, RunStatus
from insightdock.modules.dlvr.api import build_router as build_dlvr_router

from ..dlvr_support import make_dlvr_world


@pytest.fixture
def world(env):
    return make_dlvr_world(env)


def make_client(env, world) -> TestClient:
    app = FastAPI()
    install_error_handlers(app)
    app.include_router(build_router(env.core))
    app.include_router(build_dlvr_router(world.service))
    return TestClient(app)


@pytest.fixture
def client(env, world):
    return make_client(env, world)


def h(user: str, key: str | None = None) -> dict:
    headers = {"X-Demo-User": user}
    if key:
        headers["Idempotency-Key"] = key
    return headers


def base(world) -> str:
    return f"/api/v1/projects/{world.pid}"


def start(client, world, user="alice"):
    return client.post(
        f"{base(world)}/deliveries", headers=h(user),
        json={"adoption_ref": {"id": world.adoption.id, "version": world.adoption.version}},
    )


def generate(client, env, world, output=None):
    env.model.queue_response(world.model_output() if output is None else output)
    run_id = start(client, world).json()["run"]["run_id"]
    world.run_worker()
    return client.get(f"{base(world)}/deliveries/{run_id}", headers=h("alice")).json()


def draft_of(out: dict, doc_type: str) -> dict:
    return next(d for d in out["drafts"] if d["doc_type"] == doc_type)


# ---- FR-DLVR-01、02、03：產生三份草稿 ----
def test_start_accepts_the_run_and_returns_it_while_it_runs(client, world):
    r = start(client, world)
    assert r.status_code == 202
    out = r.json()
    assert out["run"]["status"] == "RUNNING" and out["run"]["progress"]
    assert out["drafts"] == [] and out["missing_types"] == []


def test_three_drafts_are_produced_exec_summary_decision_report_and_requirements(client, env, world):
    out = generate(client, env, world)
    assert out["run"]["status"] == "DONE"
    assert {d["doc_type"] for d in out["drafts"]} == {"exec_summary", "decision_report", "requirements"}
    assert out["missing_types"] == []
    for d in out["drafts"]:
        assert d["body"].strip() and d["created_by"] == "module:dlvr"
        assert d["source_decision_ref"] == {"id": world.adoption.id, "version": world.adoption.version}


def test_drafts_are_ai_drafts_that_stay_unreviewed(client, env, world):
    out = generate(client, env, world)
    for d in out["drafts"]:
        assert d["origin"] == "ai_draft" and d["review_status"] == "unreviewed"
        assert d["label"] == "AI 草擬・未審核" and d["edited"] is False
        assert d["degraded"] is False and d["failures"] == []


def test_the_requirements_draft_has_items_with_an_issue_and_the_four_way_trace(client, env, world):
    out = generate(client, env, world)
    items = draft_of(out, "requirements")["requirements"]
    assert items and all(it["issue_ref"]["id"] for it in items)
    inputs = world.inputs()
    for it in items:
        assert it["is_formal"] is False  # 草稿階段不是正式需求
        assert it["decision_ref"] == {"id": inputs.approval.id, "version": inputs.approval.version}
        assert it["evidence_ids"] and all(e["id"] in {x.id for x in inputs.live_evidence}
                                          for e in it["evidence_ids"])
    checks = draft_of(out, "requirements")["item_checks"]
    assert [c["traceable"] for c in checks] == [True] * len(items)


def test_citations_in_the_body_carry_the_version(client, env, world):
    out = generate(client, env, world)
    body = draft_of(out, "decision_report")["body"]
    assert "[ev:" in body
    import re

    assert all(m[1] for m in re.findall(r"\[ev:([^\]@]+)(?:@(\d+))?\]", body))  # 每筆引用都帶版本


def test_the_model_is_asked_through_the_gateway_with_schema_and_without_retracted_ids(client, env, world):
    generate(client, env, world)
    (request,) = env.model.requests
    assert request["system"] and request["schema"]
    inputs = world.inputs()
    assert all(e.id in request["prompt"] for e in inputs.live_evidence)
    assert "採用決策：adopt" in request["prompt"]


# ---- 只有採用決策能產生 ----
@pytest.mark.parametrize("outcome", ["adjust", "defer", "end"])
def test_only_an_adoption_can_produce_deliverables(env, two_projects, outcome):
    world = make_dlvr_world(env, outcome=outcome) if outcome != "adopt" else None
    assert world is not None
    client = make_client(env, world)
    r = start(client, world)
    assert r.status_code == 409 and r.json()["error"]["code"] == "invalid_state"
    assert "只有「採用」" in r.json()["error"]["message"]
    assert env.core.runs.list_runs("alice", world.pid) == []  # 沒有建立 run


def test_the_decision_must_be_an_adoption_decision(client, world):
    inputs = world.inputs()
    r = client.post(
        f"{base(world)}/deliveries", headers=h("alice"),
        json={"adoption_ref": {"id": inputs.approval.id, "version": inputs.approval.version}},
    )
    assert r.status_code == 422 and r.json()["error"]["param"] == ["adoption_ref"]


def test_a_ref_that_is_not_a_decision_is_not_found(client, world):
    r = client.post(
        f"{base(world)}/deliveries", headers=h("alice"),
        json={"adoption_ref": {"id": world.cmpr.plan.id, "version": 1}},
    )
    assert r.status_code == 422 and r.json()["error"]["code"] == "reference_not_found"


# ---- FR-DLVR-04：PM 編輯 ----
def test_editing_writes_a_new_version_keeps_the_original_and_keeps_origin(client, env, world):
    out = generate(client, env, world)
    report = draft_of(out, "decision_report")
    r = client.post(
        f"{base(world)}/deliverables/{report['id']}/versions", headers=h("bob"),
        json={"expected_prev_version": 1, "body": report["body"] + "\n- PM 補充：待上線後驗證。"},
    )
    assert r.status_code == 201
    edited = r.json()
    assert edited["version"] == 2 and edited["prev_version"] == 1
    assert edited["created_by"] == "bob" and "PM 補充" in edited["body"]
    assert edited["origin"] == "ai_draft"  # 編輯不改 origin
    assert edited["review_status"] == "unreviewed"  # 審核前仍是未審核
    assert edited["edited"] is True and edited["label"] == "AI 草擬（PM 已編輯）・未審核"
    original = client.get(f"{base(world)}/deliverables/{report['id']}?version=1", headers=h("alice")).json()
    assert original["body"] == report["body"] and original["edited"] is False  # 原產出版本仍可查
    latest = client.get(f"{base(world)}/deliverables/{report['id']}", headers=h("alice")).json()
    assert latest["version"] == 2


def test_the_delivery_view_shows_the_latest_edited_version(client, env, world):
    out = generate(client, env, world)
    exec_doc = draft_of(out, "exec_summary")
    client.post(
        f"{base(world)}/deliverables/{exec_doc['id']}/versions", headers=h("bob"),
        json={"expected_prev_version": 1, "body": "## 主管摘要\n- 改寫過"},
    )
    again = client.get(f"{base(world)}/deliveries/{out['run']['run_id']}", headers=h("alice")).json()
    assert draft_of(again, "exec_summary")["body"].endswith("改寫過")


def test_edit_cannot_set_origin_status_or_formal_requirements(client, env, world):
    out = generate(client, env, world)
    doc = draft_of(out, "requirements")
    url = f"{base(world)}/deliverables/{doc['id']}/versions"
    r = client.post(url, headers=h("bob"), json={"expected_prev_version": 1, "body": "x",
                                                   "origin": "human", "review_status": "reviewed"})
    assert r.status_code == 422 and r.json()["error"]["param"] == ["origin", "review_status"]
    item = doc["requirements"][0]
    r = client.post(url, headers=h("bob"), json={
        "expected_prev_version": 1,
        "requirements": [{**{k: item[k] for k in ("item_id", "issue_ref", "evidence_ids", "decision_ref")},
                          "is_formal": True}],
    })
    assert r.status_code == 422  # 正式需求只能經逐項審核


def test_editing_the_requirement_items_keeps_them_informal(client, env, world):
    out = generate(client, env, world)
    doc = draft_of(out, "requirements")
    item = doc["requirements"][0]
    r = client.post(f"{base(world)}/deliverables/{doc['id']}/versions", headers=h("bob"), json={
        "expected_prev_version": 1,
        "requirements": [{k: item[k] for k in ("item_id", "issue_ref", "evidence_ids", "decision_ref")}],
    })
    assert r.status_code == 201 and r.json()["requirements"][0]["is_formal"] is False


def test_editing_requires_content_and_a_stale_version_is_blocked(client, env, world):
    out = generate(client, env, world)
    doc = draft_of(out, "decision_report")
    url = f"{base(world)}/deliverables/{doc['id']}/versions"
    assert client.post(url, headers=h("bob"), json={"expected_prev_version": 1}).status_code == 422
    blank = client.post(url, headers=h("bob"), json={"expected_prev_version": 1, "body": "   "})
    assert blank.status_code == 422 and blank.json()["error"]["param"] == ["body"]
    client.post(url, headers=h("bob"), json={"expected_prev_version": 1, "body": "第一次改"})
    stale = client.post(url, headers=h("bob"), json={"expected_prev_version": 1, "body": "第二次改"})
    assert stale.status_code == 409 and stale.json()["error"]["code"] == "stale_version"
    str_version = client.post(url, headers=h("bob"), json={"expected_prev_version": "2", "body": "x"})
    assert str_version.status_code == 422


def test_requirement_edit_only_applies_to_the_requirements_draft(client, env, world):
    out = generate(client, env, world)
    report = draft_of(out, "decision_report")
    item = draft_of(out, "requirements")["requirements"][0]
    r = client.post(f"{base(world)}/deliverables/{report['id']}/versions", headers=h("bob"), json={
        "expected_prev_version": 1,
        "requirements": [{k: item[k] for k in ("item_id", "issue_ref", "evidence_ids", "decision_ref")}],
    })
    assert r.status_code == 422 and r.json()["error"]["param"] == ["requirements"]


# ---- 斷言與降級（L1～L10，每次查詢重算）----
def test_an_invented_number_degrades_the_draft_but_it_is_kept_and_editable(client, env, world):
    first = world.inputs().issue.evidence_ids[0].id
    bad = world.model_output(exec_summary=f"## 主管摘要\n- 轉換率提升 73.5% [ev:{first}]。")
    out = generate(client, env, world, bad)
    doc = draft_of(out, "exec_summary")
    assert doc["degraded"] and doc["label"] == "AI 草稿（未通過檢查）"
    assert any(f.startswith("L10") and "73.5" in f for f in doc["failures"])
    assert doc["body"]  # 不刪除
    assert client.post(f"{base(world)}/deliverables/{doc['id']}/versions", headers=h("bob"),
                       json={"expected_prev_version": 1, "body": "## 主管摘要\n- 人工改寫"}).status_code == 201


def test_a_citation_to_a_missing_evidence_degrades_it(client, env, world):
    bad = world.model_output(decision_report="## 決策報告\n- 依據 [ev:ev-99]。")
    out = generate(client, env, world, bad)
    doc = draft_of(out, "decision_report")
    assert doc["degraded"] and any(f.startswith("L5") for f in doc["failures"])


def test_citations_to_evidence_retracted_after_generation_show_up_at_the_next_read(client, env, world):
    ev = world.round_evidence_id()
    out = generate(client, env, world, world.model_output(cite=ev))
    report = draft_of(out, "decision_report")
    assert report["blocked_by"] == [] and not report["degraded"]
    retract(env, world, ev)
    again = client.get(f"{base(world)}/deliverables/{report['id']}", headers=h("alice")).json()
    assert again["blocked_by"] == [ev] and again["degraded"]
    assert any(f.startswith("L5") for f in again["failures"])  # 已撤回的證據不能被引用


def retract(env, world, evidence_id: str):
    """撤回一筆證據（走 core 的撤回流程）。選採用決策引用、但不被 Judgment 引用的那一筆。"""
    latest = env.core.objects.get("alice", world.pid, evidence_id)  # 使用者看到的是最新版
    env.core.retractions.withdraw("alice", world.pid, latest.ref, "測試撤回")


# ---- 失敗路徑 ----
def test_a_model_failure_fails_the_run_with_a_reason_and_no_half_result(client, env, world):
    env.model.onprem_available = False
    run_id = start(client, world).json()["run"]["run_id"]
    world.run_worker()
    out = client.get(f"{base(world)}/deliveries/{run_id}", headers=h("alice")).json()
    assert out["run"]["status"] == "ERROR" and out["run"]["error_reason"]
    assert out["run"]["available_actions"] == ["retry", "manual"]
    assert out["drafts"] == [] and env.model.external_call_count() == 0
    assert env.core.objects.list_latest("alice", world.pid, Deliverable.object_kind) == []


def test_retry_produces_exactly_three_drafts(client, env, world):
    env.model.onprem_available = False
    run_id = start(client, world).json()["run"]["run_id"]
    world.run_worker()
    env.model.onprem_available = True
    env.model.queue_response(world.model_output())
    r = client.post(f"/api/v1/runs/{run_id}/fallback", headers=h("alice"), json={"fallback": "retry"})
    assert r.status_code == 200
    world.run_worker()
    out = client.get(f"{base(world)}/deliveries/{run_id}", headers=h("alice")).json()
    assert out["run"]["status"] == "DONE" and len(out["drafts"]) == 3
    assert len(env.core.objects.list_latest("alice", world.pid, Deliverable.object_kind)) == 3


@pytest.mark.parametrize("bad_text", ["不是 JSON", "[]", '{"exec_summary": "x"}'])
def test_malformed_model_output_is_an_error_with_a_reason(client, env, world, bad_text):
    out = generate(client, env, world, bad_text)
    assert out["run"]["status"] == "ERROR" and out["run"]["error_reason"].startswith("模型輸出")
    assert out["drafts"] == []


def test_a_model_cannot_set_review_status_or_cite_foreign_evidence(client, env, world):
    sneaky = {**world.model_output(), "review_status": "reviewed"}
    assert generate(client, env, world, sneaky)["run"]["status"] == "ERROR"


def test_a_foreign_evidence_id_in_the_requirement_items_is_rejected_by_the_schema(client, env, world):
    out = world.model_output()
    out["requirements"][0]["evidence_ids"] = ["ev-99"]
    run = generate(client, env, world, out)
    assert run["run"]["status"] == "ERROR" and "不在允許清單" in run["run"]["error_reason"]


# ---- 冪等與重投 ----
def test_the_same_decision_twice_is_one_run(client, world):
    first, second = start(client, world), start(client, world)
    assert (first.status_code, second.status_code) == (202, 200)
    assert first.json()["run"]["run_id"] == second.json()["run"]["run_id"]


def test_worker_redelivery_neither_calls_the_model_nor_writes_a_second_set(client, env, world):
    out = generate(client, env, world)
    env.core.runs._queue.enqueue(out["run"]["run_id"])  # noqa: SLF001  重投：同一個 run 再進佇列
    world.run_worker()
    assert len(env.model.requests) == 1
    assert len(env.core.objects.list_latest("alice", world.pid, Deliverable.object_kind)) == 3


# ---- FR-DLVR-05、06：匯出決策報告 Markdown 與匯出紀錄 ----
def export(client, world, doc_id, key="exp-1", user="bob", version=None):
    suffix = f"?version={version}" if version else ""
    return client.post(f"{base(world)}/deliverables/{doc_id}/export{suffix}", headers=h(user, key))


def test_the_decision_report_exports_to_markdown_with_footnotes(client, env, world):
    out = generate(client, env, world)
    report = draft_of(out, "decision_report")
    r = export(client, world, report["id"])
    assert r.status_code == 201
    res = r.json()
    assert res["filename"] == "decision-report-v1.md" and res["reused"] is False
    assert "[ev:" not in res["content"] and "[^1]" in res["content"]
    assert "[^1]: " in res["content"] and "30 秒" in res["content"]  # 註腳帶證據原文
    first_line = report["body"].splitlines()[0]
    assert res["content"].startswith(first_line)  # 內容與該版本決策報告一致


def test_the_export_record_has_who_when_version_and_result(client, env, world):
    out = generate(client, env, world)
    report = draft_of(out, "decision_report")
    res = export(client, world, report["id"]).json()
    rec = res["record"]
    assert rec["actor_id"] == "bob" and rec["at"] and rec["outcome"] == ExportOutcome.success.value
    assert rec["target_ref"] == {"id": report["id"], "version": 1} and rec["format"] == "markdown"
    assert len(env.core.exports.list_exports("alice", world.pid)) == 1


def test_exporting_the_same_version_again_reuses_the_record_and_the_text(client, env, world):
    out = generate(client, env, world)
    report = draft_of(out, "decision_report")
    first = export(client, world, report["id"], key="exp-1").json()
    again = export(client, world, report["id"], key="exp-2", user="alice")  # 不同的鍵、不同的人
    assert again.status_code == 200 and again.json()["reused"] is True
    assert again.json()["content"] == first["content"]  # 逐字相同
    assert again.json()["record"] == first["record"]
    assert len(env.core.exports.list_exports("alice", world.pid)) == 1  # 不新增紀錄


def test_an_edited_version_is_a_new_export_with_its_own_record(client, env, world):
    out = generate(client, env, world)
    report = draft_of(out, "decision_report")
    export(client, world, report["id"], key="exp-1")
    client.post(f"{base(world)}/deliverables/{report['id']}/versions", headers=h("bob"),
                json={"expected_prev_version": 1, "body": report["body"] + "\n- 補充"})
    second = export(client, world, report["id"], key="exp-2")
    assert second.status_code == 201 and second.json()["filename"] == "decision-report-v2.md"
    assert "補充" in second.json()["content"]
    assert len(env.core.exports.list_exports("alice", world.pid)) == 2


def test_the_old_version_can_still_be_exported_by_asking_for_it(client, env, world):
    out = generate(client, env, world)
    report = draft_of(out, "decision_report")
    client.post(f"{base(world)}/deliverables/{report['id']}/versions", headers=h("bob"),
                json={"expected_prev_version": 1, "body": "改過的報告"})
    old = export(client, world, report["id"], key="exp-old", version=1)
    assert old.status_code == 201 and old.json()["filename"] == "decision-report-v1.md"


def test_export_requires_an_idempotency_key(client, env, world):
    report = draft_of(generate(client, env, world), "decision_report")
    r = client.post(f"{base(world)}/deliverables/{report['id']}/export", headers=h("bob"))
    assert r.status_code == 422 and r.json()["error"]["param"] == ["Idempotency-Key"]
    assert env.core.exports.list_exports("alice", world.pid) == []


def test_only_the_decision_report_can_be_exported_in_this_slice(client, env, world):
    out = generate(client, env, world)
    for kind in ("exec_summary", "requirements"):
        r = export(client, world, draft_of(out, kind)["id"], key=f"exp-{kind}")
        assert r.status_code == 409 and r.json()["error"]["code"] == "invalid_state"
    assert env.core.exports.list_exports("alice", world.pid) == []


def test_export_is_blocked_when_the_report_cites_retracted_evidence(client, env, world):
    ev = world.round_evidence_id()
    out = generate(client, env, world, world.model_output(cite=ev))
    report = draft_of(out, "decision_report")
    retract(env, world, ev)
    r = export(client, world, report["id"])
    assert r.status_code == 409 and r.json()["error"]["code"] == "export_blocked_pending_review"
    assert ev in r.json()["error"]["param"]
    assert env.core.exports.list_exports("alice", world.pid) == []  # 沒有成功的匯出


def test_core_also_blocks_when_the_decisions_own_evidence_is_retracted_even_if_the_body_does_not_cite_it(
    client, env, world
):
    """CORE 的匯出閘沿引用鏈檢查（報告 → 採用決策 → 決策依據的證據），所以決策依據的證據被撤回，
    報告就算沒引用它也會被擋；內文引用另由 DLVR 檢查（`blocked_by`）。兩層互補。"""
    ev = world.round_evidence_id()
    report = draft_of(generate(client, env, world), "decision_report")
    retract(env, world, ev)
    fresh = client.get(f"{base(world)}/deliverables/{report['id']}", headers=h("alice")).json()
    assert fresh["blocked_by"] == []  # 內文沒引用它
    r = export(client, world, report["id"])
    assert r.status_code == 409 and r.json()["error"]["code"] == "export_blocked_pending_review"


# ---- 隔離與權限 ----
def test_other_project_member_gets_not_found_everywhere(client, env, world):
    out = generate(client, env, world)
    report = draft_of(out, "decision_report")
    attempts = [
        start(client, world, user="carol"),
        client.get(f"{base(world)}/deliveries/{out['run']['run_id']}", headers=h("carol")),
        client.get(f"{base(world)}/deliverables", headers=h("carol")),
        client.get(f"{base(world)}/deliverables/{report['id']}", headers=h("carol")),
        client.post(f"{base(world)}/deliverables/{report['id']}/versions", headers=h("carol"),
                    json={"expected_prev_version": 1, "body": "x"}),
        export(client, world, report["id"], user="carol"),
    ]
    assert {r.status_code for r in attempts} == {404}
    assert client.get(f"{base(world)}/deliverables/{report['id']}", headers=h("alice")).json()["version"] == 1


def test_list_filters_by_decision_and_wrong_ids_are_not_found(client, env, world):
    generate(client, env, world)
    items = client.get(f"{base(world)}/deliverables?decision_id={world.adoption.id}", headers=h("bob")).json()["items"]
    assert len(items) == 3
    assert client.get(f"{base(world)}/deliverables?decision_id=nope", headers=h("bob")).json()["items"] == []
    assert client.get(f"{base(world)}/deliverables/{world.cmpr.plan.id}", headers=h("alice")).status_code == 404
    assert client.get(f"{base(world)}/deliveries/nope", headers=h("alice")).status_code == 404


def test_the_run_of_another_task_type_is_not_a_delivery(client, env, world):
    from insightdock.core.contracts import TaskType

    run, _ = env.core.runs.create_run("alice", world.pid, TaskType.onprem_analysis, [world.cmpr.plan.ref])
    assert client.get(f"{base(world)}/deliveries/{run.run_id}", headers=h("alice")).status_code == 404


def test_openapi_declares_typed_models_for_dlvr(client):
    spec = client.get("/openapi.json").json()
    schemas = spec["components"]["schemas"]
    assert {"DeliveryInput", "DraftEdit", "DraftOut", "DeliveryOut", "ExportOut", "RequirementEdit"} <= set(schemas)
    assert {"label", "edited", "degraded", "failures", "item_checks", "blocked_by"} <= set(schemas["DraftOut"]["properties"])
    assert "is_formal" not in schemas["RequirementEdit"]["properties"]
    assert "origin" not in schemas["DraftEdit"]["properties"]
    op = spec["paths"]["/api/v1/projects/{project_id}/deliveries"]["post"]
    assert "202" in op["responses"] and "200" in op["responses"]


def test_run_status_enum_is_exposed(client, world):
    assert start(client, world).json()["run"]["status"] == RunStatus.RUNNING.value
