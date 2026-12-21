"""KICK-1 的 HTTP 面（記憶體實作）：FR-KICK-01~05，以及資料缺口與草稿（FR-KICK-08、09）。

BDD 綁定在 tests/bdd/steps/test_08_zero_to_one_kickoff.py；這裡驗 BDD 沒覆蓋的 DoD 與失敗路徑。
"""

from datetime import UTC, datetime

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from insightdock.core.api import build_router, install_error_handlers
from insightdock.core.contracts import KickoffSetup, Project
from insightdock.modules.kick.api import build_router as build_kick_router
from insightdock.modules.kick.service import KickService

from ..support import make_prototype

FULL = {
    "segment": "社區長者的家屬",
    "problem": "每週替長輩打電話預約共餐，常佔線",
    "alternatives": ["電話預約", "LINE 群組聯絡", "直接到現場排隊"],
    "need_hypotheses": ["家屬願意線上替長者預約共餐"],
    "business_hypotheses": ["據點願意接受線上代訂以減少電話量"],
    "method": "訪談 6 位家屬與 2 位據點人員",
    "decision_criteria": "至少 4 位家屬表示願意改用線上預約，才推進",
}
NOW = datetime(2026, 12, 21, 12, 0, tzinfo=UTC)


@pytest.fixture
def client(env, two_projects):
    service = KickService(env.core.objects, env.core.access, env.core.projects, lambda: NOW)
    app = FastAPI()
    install_error_handlers(app)
    app.include_router(build_router(env.core))
    app.include_router(build_kick_router(service))
    return TestClient(app)


def h(user: str, key: str | None = None) -> dict:
    headers = {"X-Demo-User": user}
    if key:
        headers["Idempotency-Key"] = key
    return headers


def create(client, setup=None, name="社區共餐預約", key="k-1", user="alice", **extra):
    body = {"name": name, "setup": FULL if setup is None else setup, **extra}
    return client.post("/api/v1/kickoff-projects", headers=h(user, key), json=body)


def setup_url(pid: str, suffix: str = "") -> str:
    return f"/api/v1/projects/{pid}/kickoff-setup{suffix}"


# ---- FR-KICK-01~05：建立並登錄 ----
def test_create_zero_to_one_project_with_all_seven_items_and_read_them_back(client):
    r = create(client)
    assert r.status_code == 201
    out = r.json()
    assert out["project"]["path"] == "zero_to_one" and out["project"]["name"] == "社區共餐預約"
    s = out["setup"]
    for name, value in FULL.items():
        assert s[name] == value  # 客群、問題、替代方案、兩類假設、方法、判定條件
    assert s["gaps"] == [] and s["created_by"] == "alice"
    got = client.get(setup_url(out["project"]["id"]), headers=h("alice")).json()
    for name, value in FULL.items():
        assert got["setup"][name] == value


def test_new_project_is_listed_for_its_members_only(client, env):
    pid = create(client).json()["project"]["id"]
    mine = client.get("/api/v1/projects?path=zero_to_one", headers=h("alice")).json()["items"]
    assert pid in {p["id"] for p in mine}
    other = client.get("/api/v1/projects?path=zero_to_one", headers=h("carol")).json()["items"]
    assert pid not in {p["id"] for p in other}


def test_alternatives_is_a_list_and_hypotheses_are_kept_apart(client):
    s = create(client).json()["setup"]
    assert s["alternatives"] == FULL["alternatives"]
    assert s["need_hypotheses"] == FULL["need_hypotheses"]
    assert s["business_hypotheses"] == FULL["business_hypotheses"]
    assert s["need_hypotheses"] != s["business_hypotheses"]


def test_a_string_where_a_list_is_expected_is_rejected(client):
    r = create(client, setup={**FULL, "alternatives": "電話預約"})
    assert r.status_code == 422 and "alternatives" in r.json()["error"]["param"][0]


# ---- FR-KICK-05：判定條件沒確認，不得 ready ----
def test_all_items_filled_but_unconfirmed_is_awaiting_confirmation_not_ready(client):
    out = create(client).json()
    assert out["project"]["status"] == "awaiting_confirmation"
    assert out["setup"]["criteria_confirmed_by"] is None and out["setup"]["criteria_confirmed_at"] is None


def test_confirming_the_criteria_makes_the_project_ready_and_records_who_and_when(client):
    out = create(client, criteria_confirmed=True).json()
    assert out["project"]["status"] == "ready"
    s = out["setup"]
    assert s["criteria_confirmed_by"] == "alice"
    assert s["criteria_confirmed_at"].startswith("2026-12-21T12:00:00")


def test_the_system_never_writes_the_criteria_or_the_confirmation_on_its_own(client):
    out = create(client, setup={**FULL, "decision_criteria": ""}).json()
    assert out["setup"]["decision_criteria"] == "" and "decision_criteria" in out["setup"]["gaps"]
    assert out["project"]["status"] == "draft"


def mine(client) -> list[str]:
    items = client.get("/api/v1/projects?path=zero_to_one", headers=h("alice")).json()["items"]
    return sorted(p["id"] for p in items)


def test_blank_criteria_cannot_be_confirmed_and_nothing_is_created(client, env):
    before = mine(client)
    r = create(client, setup={**FULL, "decision_criteria": "   "}, criteria_confirmed=True)
    assert r.status_code == 422 and r.json()["error"]["param"] == ["decision_criteria"]
    assert mine(client) == before


def test_confirmation_with_other_gaps_stays_draft(client):
    out = create(client, setup={**FULL, "method": ""}, criteria_confirmed=True).json()
    assert out["project"]["status"] == "draft"  # 有缺口，確認也不會是 ready
    assert out["setup"]["gaps"] == ["method"]
    assert out["setup"]["criteria_confirmed_by"] == "alice"


def test_status_gaps_and_confirmation_cannot_be_supplied(client):
    bad = {"status": "ready", "gaps": [], "criteria_confirmed_by": "alice"}
    r = client.post(
        "/api/v1/kickoff-projects", headers=h("alice", "k"),
        json={"name": "x", "setup": {**FULL, **bad}},
    )
    assert r.status_code == 422
    assert r.json()["error"]["param"] == ["setup.criteria_confirmed_by", "setup.gaps", "setup.status"]
    r = client.post(
        "/api/v1/kickoff-projects", headers=h("alice", "k"),
        json={"name": "x", "status": "ready", "path": "one_to_hundred", "setup": FULL},
    )
    assert r.status_code == 422 and r.json()["error"]["param"] == ["path", "status"]


# ---- FR-KICK-08、09：草稿與資料缺口 ----
def test_only_segment_and_problem_saves_as_draft_with_five_gaps(client):
    out = create(client, setup={"segment": "家屬", "problem": "佔線"}).json()
    assert out["project"]["status"] == "draft"
    assert out["setup"]["gaps"] == [
        "alternatives", "need_hypotheses", "business_hypotheses", "method", "decision_criteria"
    ]


def test_empty_setup_is_still_saved_with_all_seven_gaps(client):
    out = create(client, setup={}).json()
    assert out["project"]["status"] == "draft" and len(out["setup"]["gaps"]) == 7


def test_filling_a_gap_makes_the_marker_disappear_in_a_new_version(client):
    pid = create(client, setup={**FULL, "method": ""}).json()["project"]["id"]
    r = client.post(
        setup_url(pid, "/versions"), headers=h("alice"),
        json={"expected_prev_version": 1, "setup": FULL},
    )
    assert r.status_code == 201
    out = r.json()
    assert out["setup"]["version"] == 2 and out["setup"]["gaps"] == []
    assert out["project"]["status"] == "awaiting_confirmation"
    old = client.get(setup_url(pid) + "?version=1", headers=h("alice")).json()["setup"]
    assert old["gaps"] == ["method"]  # 前版不動


# ---- 編輯與確認失效 ----
def test_editing_invalidates_the_confirmation_until_it_is_confirmed_again(client):
    pid = create(client, criteria_confirmed=True).json()["project"]["id"]
    edited = client.post(
        setup_url(pid, "/versions"), headers=h("alice"),
        json={"expected_prev_version": 1, "setup": {**FULL, "method": "訪談 8 位家屬"}},
    ).json()
    assert edited["project"]["status"] == "awaiting_confirmation"
    assert edited["setup"]["criteria_confirmed_by"] is None
    again = client.post(
        setup_url(pid, "/versions"), headers=h("alice"),
        json={"expected_prev_version": 2, "setup": FULL, "criteria_confirmed": True},
    ).json()
    assert again["project"]["status"] == "ready" and again["setup"]["version"] == 3


def test_edit_on_a_stale_version_is_blocked(client):
    pid = create(client).json()["project"]["id"]
    client.post(
        setup_url(pid, "/versions"), headers=h("alice"),
        json={"expected_prev_version": 1, "setup": FULL},
    )
    stale = client.post(
        setup_url(pid, "/versions"), headers=h("alice"),
        json={"expected_prev_version": 1, "setup": {**FULL, "problem": "別的"}},
    )
    assert stale.status_code == 409 and stale.json()["error"]["code"] == "stale_version"


def test_expected_prev_version_must_be_an_integer(client):
    pid = create(client).json()["project"]["id"]
    r = client.post(
        setup_url(pid, "/versions"), headers=h("alice"),
        json={"expected_prev_version": "1", "setup": FULL},
    )
    assert r.status_code == 422 and r.json()["error"]["param"] == ["expected_prev_version"]


# ---- 已有原型的專案 ----
def test_a_project_that_already_has_a_prototype_cannot_get_a_zero_to_one_setup(client, env):
    project, _ = env.core.projects.create_project(
        "alice", "已有原型", env_path_zero(), "p-proto"
    )
    make_prototype(env, "alice", project.id, key="proto")
    r = client.post(setup_url(project.id), headers=h("alice", "s-1"), json={"setup": FULL})
    assert r.status_code == 409 and r.json()["error"]["code"] == "kick_project_has_prototype"
    assert env.core.objects.list_latest("alice", project.id, KickoffSetup.object_kind) == []


def env_path_zero():
    from insightdock.core.contracts import ProjectPath

    return ProjectPath.zero_to_one


def test_one_to_hundred_project_cannot_take_a_zero_to_one_setup(client, two_projects):
    r = client.post(setup_url(two_projects["乙"]), headers=h("carol", "s-1"), json={"setup": FULL})
    assert r.status_code == 422 and r.json()["error"]["param"] == ["path"]


def test_registering_into_an_existing_zero_to_one_project_then_a_second_time_is_refused(client, env):
    project, _ = env.core.projects.create_project("alice", "空專案", env_path_zero(), "p-empty")
    first = client.post(setup_url(project.id), headers=h("alice", "s-1"), json={"setup": FULL})
    assert first.status_code == 201 and first.json()["project"]["status"] == "awaiting_confirmation"
    second = client.post(setup_url(project.id), headers=h("alice", "s-2"), json={"setup": FULL})
    assert second.status_code == 409 and second.json()["error"]["code"] == "invalid_state"
    again = client.post(setup_url(project.id), headers=h("alice", "s-1"), json={"setup": FULL})
    assert again.status_code == 200 and again.json()["setup"]["id"] == first.json()["setup"]["id"]


# ---- 重複送出、必帶鍵、隔離 ----
def test_duplicate_submit_creates_one_project_and_one_setup(client, env):
    first = create(client, key="form-1")
    again = create(client, key="form-1")
    assert (first.status_code, again.status_code) == (201, 200)
    assert first.json()["project"]["id"] == again.json()["project"]["id"]
    assert first.json()["setup"]["id"] == again.json()["setup"]["id"]
    pid = first.json()["project"]["id"]
    assert len(env.core.objects.list_latest("alice", pid, KickoffSetup.object_kind)) == 1
    assert env.core.objects.get("alice", pid, pid).version == first.json()["project"]["version"]


def test_duplicate_confirmed_submit_does_not_conflict_on_the_confirmation_time(client):
    first = create(client, key="form-2", criteria_confirmed=True)
    again = create(client, key="form-2", criteria_confirmed=True)
    assert (first.status_code, again.status_code) == (201, 200)
    assert again.json()["project"]["status"] == "ready"


def test_same_key_with_a_different_setup_is_a_conflict(client):
    create(client, key="form-3")
    changed = create(client, key="form-3", setup={**FULL, "problem": "別的問題"})
    assert changed.status_code == 409 and changed.json()["error"]["code"] == "version_conflict"


def test_create_requires_idempotency_key_and_leaves_no_project(client):
    before = mine(client)
    r = client.post("/api/v1/kickoff-projects", headers=h("alice"), json={"name": "x", "setup": FULL})
    assert r.status_code == 422 and r.json()["error"]["param"] == ["Idempotency-Key"]
    assert mine(client) == before


def test_other_project_member_gets_not_found_everywhere(client, env):
    pid = create(client).json()["project"]["id"]
    attempts = [
        client.get(setup_url(pid), headers=h("carol")),
        client.post(
            setup_url(pid, "/versions"), headers=h("carol"),
            json={"expected_prev_version": 1, "setup": FULL},
        ),
        client.post(setup_url(pid), headers=h("carol", "c-1"), json={"setup": FULL}),
    ]
    assert {r.status_code for r in attempts} == {404}
    assert client.get(setup_url(pid), headers=h("alice")).json()["setup"]["version"] == 1


def test_teammate_can_read_and_edit_without_roles(client, env):
    out = create(client).json()
    pid = out["project"]["id"]
    env.core.projects.add_member("alice", pid, "bob")
    assert client.get(setup_url(pid), headers=h("bob")).json()["setup"]["segment"] == FULL["segment"]
    r = client.post(
        setup_url(pid, "/versions"), headers=h("bob"),
        json={"expected_prev_version": 1, "setup": FULL, "criteria_confirmed": True},
    )
    assert r.status_code == 201 and r.json()["setup"]["criteria_confirmed_by"] == "bob"


def test_project_without_a_setup_is_not_found(client, env):
    project, _ = env.core.projects.create_project("alice", "沒設定", env_path_zero(), "p-none")
    assert client.get(setup_url(project.id), headers=h("alice")).status_code == 404


def test_project_and_setup_status_are_stored_not_derived(client, env):
    pid = create(client, criteria_confirmed=True).json()["project"]["id"]
    stored = env.core.objects.get("alice", pid, pid)
    assert isinstance(stored, Project) and stored.status.value == "ready"


def test_openapi_declares_typed_models_for_kick(client):
    spec = client.get("/openapi.json").json()
    schemas = spec["components"]["schemas"]
    assert {"KickProjectInput", "SetupBody", "SetupRegistration", "SetupEdit", "KickOut"} <= set(schemas)
    assert "gaps" not in schemas["SetupBody"]["properties"]  # 缺口由系統算，不接受輸入
    assert schemas["SetupBody"]["properties"]["alternatives"]["anyOf"][0]["type"] == "array"
    op = spec["paths"]["/api/v1/kickoff-projects"]["post"]
    assert "201" in op["responses"] and "200" in op["responses"]


# ---- 系統欄位只能走 computed（core 強制，ADR-004 A.1）----
def test_gaps_and_confirmation_cannot_be_written_as_plain_fields(env, two_projects):
    from insightdock.core.errors import ValidationFailed

    pid = two_projects["甲"]
    for bad in ({"gaps": []}, {"criteria_confirmed_by": "alice"}):
        with pytest.raises(ValidationFailed) as exc:
            env.core.objects.create_v1("alice", KickoffSetup, pid, f"k-{len(bad)}", **bad)
        assert set(exc.value.param) == set(bad)
    with pytest.raises(ValidationFailed):  # 計算結果的入口只收該模型的系統欄位
        env.core.objects.create_v1(
            "alice", KickoffSetup, pid, "k-extra", computed={"segment": "偷渡"}
        )


def test_project_status_can_only_be_changed_through_computed(env, two_projects):
    from insightdock.core.errors import ValidationFailed

    pid = two_projects["甲"]
    with pytest.raises(ValidationFailed) as exc:
        env.core.objects.new_version("alice", pid, pid, 1, status="ready")
    assert exc.value.param == ["status"]
    ok = env.core.objects.new_version("alice", pid, pid, 1, computed={"status": "ready"})
    assert ok.status.value == "ready"
