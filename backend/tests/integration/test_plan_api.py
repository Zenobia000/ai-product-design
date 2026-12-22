"""PLAN-1 的 HTTP 面（記憶體實作）：FR-PLAN-01~03、重複送出、他案隔離。

BDD 只涵蓋 happy path；DoD 的其他項目（他案拒絕、重複送出、驗證）在這裡以測試驗收。
"""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from insightdock.core.api import build_router, install_error_handlers
from insightdock.core.contracts import PrototypeVersion
from insightdock.modules.plan.api import build_router as build_plan_router
from insightdock.modules.plan.service import PlanService

SEVEN = {
    "target_segment": "首次使用的新手",
    "research_question": "新手能否在 30 秒內找到入口？",
    "core_tasks": ["找到入口並開始任務"],
    "sample_criteria": "5 位新手",
    "success_criteria": "4 位以上完成",
    "retest_threshold": "完成率低於 60% 就複測",
}


@pytest.fixture
def client(env, two_projects):
    app = FastAPI()
    install_error_handlers(app)
    app.include_router(build_router(env.core))
    app.include_router(build_plan_router(PlanService(env.core.objects, env.core.access)))
    return TestClient(app)


@pytest.fixture
def prototype(env, two_projects):
    pv, _ = env.core.objects.create_v1(
        "alice", PrototypeVersion, two_projects["甲"], "pv", label="v1", url="https://demo.example"
    )
    return pv


def h(user: str, key: str | None = None) -> dict:
    headers = {"X-Demo-User": user}
    if key:
        headers["Idempotency-Key"] = key
    return headers


def url(project_id: str, suffix: str = "") -> str:
    return f"/api/v1/projects/{project_id}/test-plans{suffix}"


def full_body(prototype) -> dict:
    return {**SEVEN, "prototype_version_ref": {"id": prototype.id, "version": prototype.version}}


# ---- FR-PLAN-01：登錄並儲存 ----
def test_create_complete_plan_returns_201_complete_and_reads_back_identical(
    client, two_projects, prototype
):
    pid = two_projects["甲"]
    body = full_body(prototype)
    r = client.post(url(pid), headers=h("alice", "k1"), json=body)
    assert r.status_code == 201
    created = r.json()
    assert created["version"] == 1 and created["prev_version"] is None
    assert created["completeness"] == "complete" and created["missing_fields"] == []
    assert created["created_by"] == "alice" and created["project_id"] == pid

    got = client.get(url(pid, f"/{created['id']}"), headers=h("alice")).json()
    for name, value in body.items():
        assert got[name] == value  # 重新開啟時七欄與輸入一致


# ---- FR-PLAN-02：同專案成員可查閱，他案不行 ----
def test_teammate_sees_same_seven_fields(client, two_projects, prototype):
    pid = two_projects["甲"]
    created = client.post(url(pid), headers=h("alice", "k1"), json=full_body(prototype)).json()
    seen = client.get(url(pid, f"/{created['id']}"), headers=h("bob"))
    assert seen.status_code == 200
    assert seen.json()["completeness"] == "complete"
    for name in (*SEVEN, "prototype_version_ref"):
        assert seen.json()[name] == created[name]


def test_other_project_member_gets_not_found_on_read_list_and_create(
    client, two_projects, prototype
):
    pid = two_projects["甲"]
    created = client.post(url(pid), headers=h("alice", "k1"), json=full_body(prototype)).json()
    attempts = [
        client.get(url(pid, f"/{created['id']}"), headers=h("carol")),
        client.get(url(pid), headers=h("carol")),
        client.post(url(pid), headers=h("carol", "k2"), json=SEVEN),
    ]
    assert [r.status_code for r in attempts] == [404, 404, 404]
    assert all(r.json()["error"]["code"] == "not_found" for r in attempts)
    # 被拒的建立沒有產生任何資料
    assert len(client.get(url(pid), headers=h("alice")).json()["items"]) == 1
    # 與「專案不存在」的回應不可區分
    ghost = client.get(url("project_9999"), headers=h("carol"))
    assert ghost.json()["error"]["message"] == attempts[1].json()["error"]["message"]


def test_plan_id_of_other_project_is_not_readable_via_own_project_path(
    client, two_projects, prototype
):
    created = client.post(
        url(two_projects["甲"]), headers=h("alice", "k1"), json=full_body(prototype)
    ).json()
    r = client.get(url(two_projects["乙"], f"/{created['id']}"), headers=h("carol"))
    assert r.status_code == 404


def test_non_plan_object_id_is_not_found_through_plan_endpoint(client, two_projects, prototype):
    r = client.get(url(two_projects["甲"], f"/{prototype.id}"), headers=h("alice"))
    assert r.status_code == 404


def test_list_returns_latest_summaries_only_for_own_project(client, two_projects, prototype):
    pid_a, pid_b = two_projects["甲"], two_projects["乙"]
    client.post(url(pid_a), headers=h("alice", "k1"), json=full_body(prototype))
    client.post(url(pid_b), headers=h("carol", "k9"), json=SEVEN)
    items = client.get(url(pid_a), headers=h("bob")).json()["items"]
    assert len(items) == 1
    assert set(items[0]) == {
        "id", "version", "completeness", "missing_fields", "created_by", "created_at"
    }
    assert "target_segment" not in items[0]  # 摘要不含七欄全文


def test_unauthenticated_request_is_401(client, two_projects):
    assert client.get(url(two_projects["甲"])).status_code == 401


# ---- 重複送出只存一份（NFR-02，建立層 Idempotency-Key）----
def test_duplicate_submit_with_same_key_creates_one_plan(client, two_projects, prototype):
    pid = two_projects["甲"]
    body = full_body(prototype)
    first = client.post(url(pid), headers=h("alice", "form-1"), json=body)
    again = client.post(url(pid), headers=h("alice", "form-1"), json=body)
    assert (first.status_code, again.status_code) == (201, 200)
    assert first.json()["id"] == again.json()["id"]
    assert len(client.get(url(pid), headers=h("alice")).json()["items"]) == 1


def test_same_key_different_content_is_version_conflict(client, two_projects, prototype):
    pid = two_projects["甲"]
    client.post(url(pid), headers=h("alice", "form-1"), json=full_body(prototype))
    r = client.post(
        url(pid), headers=h("alice", "form-1"), json={**full_body(prototype), "problem": "x"}
    )
    assert r.status_code == 422  # problem 不是合法欄位，先被擋
    r = client.post(
        url(pid), headers=h("alice", "form-1"),
        json={**full_body(prototype), "success_criteria": "全部完成"},
    )
    assert r.status_code == 409 and r.json()["error"]["code"] == "version_conflict"


def test_different_keys_with_same_content_create_two_plans(client, two_projects, prototype):
    """刻意再建一個（不同表單送出）不算重複。"""
    pid = two_projects["甲"]
    client.post(url(pid), headers=h("alice", "form-1"), json=full_body(prototype))
    client.post(url(pid), headers=h("alice", "form-2"), json=full_body(prototype))
    assert len(client.get(url(pid), headers=h("alice")).json()["items"]) == 2


def test_without_key_is_a_validation_error_and_writes_nothing(client, two_projects, prototype):
    """建立 v1 一律要帶 Idempotency-Key（PM 決定 M3，CORE 草案 §3.0）。"""
    pid = two_projects["甲"]
    r = client.post(url(pid), headers=h("alice"), json=full_body(prototype))
    assert r.status_code == 422 and r.json()["error"]["param"] == ["Idempotency-Key"]
    assert client.get(url(pid), headers=h("alice")).json()["items"] == []


# ---- FR-PLAN-03：完整／不完整由七欄判定 ----
def test_missing_field_saves_as_incomplete_and_lists_it(client, two_projects, prototype):
    """PLAN-1 示範只走完整分支；判定規則本身對缺欄也成立（草稿流程屬 PLAN-2）。"""
    pid = two_projects["甲"]
    body = {k: v for k, v in full_body(prototype).items() if k != "retest_threshold"}
    r = client.post(url(pid), headers=h("alice", "k1"), json=body)
    assert r.status_code == 201
    assert r.json()["completeness"] == "incomplete"
    assert r.json()["missing_fields"] == ["retest_threshold"]


def test_null_and_whitespace_count_as_empty(client, two_projects, prototype):
    pid = two_projects["甲"]
    body = {**full_body(prototype), "sample_criteria": "  ", "success_criteria": None}
    r = client.post(url(pid), headers=h("alice", "k1"), json=body)
    assert r.json()["missing_fields"] == ["sample_criteria", "success_criteria"]


# ---- 輸入驗證 ----
def test_completeness_and_system_fields_cannot_be_supplied(client, two_projects, prototype):
    pid = two_projects["甲"]
    r = client.post(
        url(pid), headers=h("alice", "k1"),
        json={**full_body(prototype), "completeness": "complete", "id": "mine", "version": 9},
    )
    assert r.status_code == 422
    err = r.json()["error"]
    assert err["code"] == "validation_failed"
    assert err["param"] == ["completeness", "id", "version"]


def test_wrong_type_is_validation_failed_with_param(client, two_projects, prototype):
    pid = two_projects["甲"]
    r = client.post(
        url(pid), headers=h("alice", "k1"),
        json={**full_body(prototype), "core_tasks": "不是清單"},
    )
    assert r.status_code == 422
    assert r.json()["error"]["param"] == ["core_tasks"]


def test_prototype_ref_to_missing_object_is_reference_not_found(client, two_projects):
    pid = two_projects["甲"]
    body = {**SEVEN, "prototype_version_ref": {"id": "prototype_version_zzz", "version": 1}}
    r = client.post(url(pid), headers=h("alice", "k1"), json=body)
    assert r.status_code == 422 and r.json()["error"]["code"] == "reference_not_found"
    assert client.get(url(pid), headers=h("alice")).json()["items"] == []  # 沒有半份資料


def test_prototype_ref_must_point_to_a_prototype_version(client, env, two_projects):
    pid = two_projects["甲"]
    created = client.post(  # round 有專屬端點；通用端點只收 prototype_version
        f"/api/v1/projects/{pid}/rounds", headers=h("alice", "r1"), json={"round_no": 1},
    ).json()["round"]
    body = {**SEVEN, "prototype_version_ref": {"id": created["id"], "version": 1}}
    r = client.post(url(pid), headers=h("alice", "k1"), json=body)
    assert r.status_code == 422 and r.json()["error"]["code"] == "reference_not_found"


def test_prototype_ref_of_other_project_is_rejected(client, env, two_projects, prototype):
    """乙專案不能引用甲專案的原型版本。"""
    body = {**SEVEN, "prototype_version_ref": {"id": prototype.id, "version": 1}}
    r = client.post(url(two_projects["乙"]), headers=h("carol", "k1"), json=body)
    assert r.status_code == 422 and r.json()["error"]["code"] == "reference_not_found"


def test_malformed_prototype_ref_is_validation_failed(client, two_projects):
    r = client.post(
        url(two_projects["甲"]), headers=h("alice", "k1"),
        json={**SEVEN, "prototype_version_ref": "pv_1@1"},
    )
    assert r.status_code == 422 and r.json()["error"]["param"] == ["prototype_version_ref"]


def test_get_unknown_plan_and_unknown_version_are_404(client, two_projects, prototype):
    pid = two_projects["甲"]
    created = client.post(url(pid), headers=h("alice", "k1"), json=full_body(prototype)).json()
    assert client.get(url(pid, "/nope"), headers=h("alice")).status_code == 404
    assert client.get(url(pid, f"/{created['id']}?version=2"), headers=h("alice")).status_code == 404
    assert client.get(url(pid, f"/{created['id']}?version=1"), headers=h("alice")).status_code == 200


def test_non_member_cannot_probe_service_level_checks(client, two_projects):
    """非成員看不到「原型版本存在與否」這類要查庫的檢查結果，只看到「找不到專案」。"""
    r = client.post(
        url(two_projects["甲"]), headers=h("carol", "k1"),
        json={"prototype_version_ref": {"id": "prototype_version_zzz", "version": 1}},
    )
    assert r.status_code == 404 and r.json()["error"]["code"] == "not_found"


def test_request_shape_errors_are_the_same_for_everyone_and_use_the_unified_format(
    client, two_projects
):
    """請求格式錯（型別、多餘欄位）在進入 service 前就擋下，不涉及專案資料，成員與否一樣。"""
    for user in ("alice", "carol"):
        r = client.post(
            url(two_projects["甲"]), headers=h(user, "k1"),
            json={"core_tasks": "壞資料", "x": 1},
        )
        assert r.status_code == 422
        assert r.json()["error"]["code"] == "validation_failed"
        assert r.json()["error"]["param"] == ["core_tasks", "x"]


def test_openapi_declares_typed_request_and_response_models(client):
    spec = client.get("/openapi.json").json()
    schemas = spec["components"]["schemas"]
    assert set(schemas["TestPlanInput"]["properties"]) == {
        "target_segment", "research_question", "prototype_version_ref", "core_tasks",
        "sample_criteria", "success_criteria", "retest_threshold",
    }
    path = spec["paths"]["/api/v1/projects/{project_id}/test-plans"]["post"]
    assert path["requestBody"]["content"]["application/json"]["schema"]["$ref"].endswith(
        "/TestPlanInput"
    )
    assert path["responses"]["201"]["content"]["application/json"]["schema"]["$ref"].endswith(
        "/PlanOut"
    )
    assert "missing_fields" in schemas["PlanOut"]["properties"]
