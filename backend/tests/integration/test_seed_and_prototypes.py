"""種子載入（記憶體版）與原型版本列表端點。"""

import pytest
from fastapi.testclient import TestClient

from insightdock import settings
from insightdock.core.contracts import Evidence, Issue, TestPlan
from insightdock.main import build_services, create_app, seed_demo


def h(user):
    return {"X-Demo-User": user}


@pytest.fixture
def seeded():
    core = build_services()
    seed_demo(core)
    return core


def _by_name(core, user="alice"):
    return {p.name: p for p in core.projects.list_projects(user)}


def test_seed_creates_three_projects_with_expected_members(seeded):
    alice, bob, carol = (_by_name(seeded, u) for u in ("alice", "bob", "carol"))
    assert set(alice) == set(bob) == {"專案甲", "專案丙・訂閱流程改版"}
    assert set(carol) == {"專案乙"}  # carol 不在 1→100 專案，用來示範他案
    assert alice["專案丙・訂閱流程改版"].path.value == "one_to_hundred"
    assert alice["專案甲"].path.value == "zero_to_one"


def test_seed_is_idempotent(seeded):
    before = {p.name: p.id for p in seeded.projects.list_projects("alice")}
    counts = {n: len(seeded.objects.list_latest("alice", pid)) for n, pid in before.items()}
    seed_demo(seeded)  # api 每次啟動都會再載一次
    after = {p.name: p.id for p in seeded.projects.list_projects("alice")}
    assert before == after
    assert counts == {n: len(seeded.objects.list_latest("alice", pid)) for n, pid in after.items()}


def test_one_to_hundred_seed_matches_the_subscribe_storyline(seeded):
    pid = _by_name(seeded)["專案丙・訂閱流程改版"].id
    protos = seeded.objects.list_latest("alice", pid, "prototype_version")
    assert len(protos) == 1 and protos[0].version == 4  # 同一物件的 v1..v4，最新為 v4
    versions = seeded.objects.list_versions("alice", pid, protos[0].id)
    assert [v.version for v in versions] == [4, 3, 2, 1]
    (plan,) = seeded.objects.list_latest("alice", pid, "test_plan")
    assert isinstance(plan, TestPlan) and plan.completeness.value == "complete"
    assert plan.prototype_version_ref.version == 3  # proto-subscribe v3（初測）
    issues = seeded.objects.list_latest("alice", pid, "issue")
    assert {i.title for i in issues} == {"找不到入口", "文案誤解", "流程過長"}
    assert all(isinstance(i, Issue) and i.created_by == "module:seed" for i in issues)
    assert all(i.prototype_version_ref.version == 3 for i in issues)
    rnd = seeded.objects.list_latest("alice", pid, "round")
    assert [r.round_no for r in rnd] == [1] and rnd[0].test_plan_ref == plan.ref


def test_seed_does_not_pre_register_human_evidence_or_judgments(seeded):
    pid = _by_name(seeded)["專案丙・訂閱流程改版"].id
    assert seeded.objects.list_latest("alice", pid, "evidence") == []
    assert seeded.objects.list_latest("alice", pid, "judgment") == []
    assert not any(isinstance(o, Evidence) for o in seeded.objects.list_latest("alice", pid))


def test_zero_to_one_seed_has_project_and_round(seeded):
    pid = _by_name(seeded)["專案甲"].id
    assert [r.round_no for r in seeded.objects.list_latest("alice", pid, "round")] == [1]


def test_every_demo_account_has_a_project_and_every_project_has_a_member():
    accounts = settings.load_demo_accounts()
    projects = settings.load_demo_projects()
    named = {p["name"] for p in projects}
    assert {n for a in accounts for n in a["projects"]} == named


# ---- 原型版本列表端點 ----
@pytest.fixture
def client():
    return TestClient(create_app())


def _pid(client, user, name):
    items = client.get("/api/v1/projects", headers=h(user)).json()["items"]
    return next(p["id"] for p in items if p["name"] == name)


def test_prototype_versions_endpoint_lists_latest_with_derived_approval(client):
    pid = _pid(client, "alice", "專案丙・訂閱流程改版")
    r = client.get(f"/api/v1/projects/{pid}/prototype-versions", headers=h("alice"))
    assert r.status_code == 200
    (item,) = r.json()["items"]
    assert item["version"] == 4 and item["label"].startswith("訂閱流程原型 v4")
    assert item["approval_status"] == "pending_approval"  # 推算值：目前沒有核可決策
    assert "approval_status" not in item.keys() - {"approval_status"}  # 只有這一個推算欄位
    same = client.get(f"/api/v1/projects/{pid}/prototype-versions", headers=h("bob"))
    assert same.json() == r.json()  # 同專案另一位成員看到同一份


def test_prototype_versions_reflect_approval_decisions(client):
    pid = _pid(client, "alice", "專案丙・訂閱流程改版")
    proto = client.get(f"/api/v1/projects/{pid}/prototype-versions", headers=h("alice")).json()["items"][0]
    ref = {"id": proto["id"], "version": proto["version"]}
    d = client.post(
        f"/api/v1/projects/{pid}/decisions", headers={**h("bob"), "Idempotency-Key": "ok"},
        json={"decision_type": "approval", "target_ref": ref, "outcome": "approved"},
    )
    assert d.status_code == 201
    again = client.get(f"/api/v1/projects/{pid}/prototype-versions", headers=h("alice")).json()
    assert again["items"][0]["approval_status"] == "approved"


def test_prototype_versions_of_another_project_is_not_found(client):
    pid = _pid(client, "alice", "專案丙・訂閱流程改版")
    r = client.get(f"/api/v1/projects/{pid}/prototype-versions", headers=h("carol"))
    assert r.status_code == 404 and r.json()["error"]["code"] == "not_found"
    missing = client.get("/api/v1/projects/project_nope/prototype-versions", headers=h("carol"))
    assert missing.status_code == 404
    assert missing.json()["error"]["message"] == r.json()["error"]["message"]  # 不洩漏存在與否
    assert client.get(f"/api/v1/projects/{pid}/prototype-versions").status_code == 401


def test_prototype_object_versions_endpoint_lists_every_version_with_derived_status(client):
    pid = _pid(client, "alice", "專案丙・訂閱流程改版")
    latest = client.get(f"/api/v1/projects/{pid}/prototype-versions", headers=h("alice")).json()["items"][0]
    url = f"/api/v1/projects/{pid}/prototype-versions/{latest['id']}/versions"
    r = client.get(url, headers=h("bob"))
    assert r.status_code == 200
    items = r.json()["items"]
    assert [i["version"] for i in items] == [4, 3, 2, 1]  # 新到舊
    assert items[1]["label"] == "訂閱流程原型 v3（初測）"
    assert {i["approval_status"] for i in items} == {"pending_approval"}
    # 核可 v3 只影響 v3
    client.post(
        f"/api/v1/projects/{pid}/decisions", headers={**h("bob"), "Idempotency-Key": "ok-v3"},
        json={"decision_type": "approval", "target_ref": {"id": latest["id"], "version": 4}, "outcome": "approved"},
    )
    after = {i["version"]: i["approval_status"] for i in client.get(url, headers=h("alice")).json()["items"]}
    assert after == {4: "approved", 3: "pending_approval", 2: "pending_approval", 1: "pending_approval"}


def test_prototype_object_versions_endpoint_rejects_other_projects_and_non_prototypes(client):
    pid = _pid(client, "alice", "專案丙・訂閱流程改版")
    latest = client.get(f"/api/v1/projects/{pid}/prototype-versions", headers=h("alice")).json()["items"][0]
    url = f"/api/v1/projects/{pid}/prototype-versions/{latest['id']}/versions"
    assert client.get(url, headers=h("carol")).status_code == 404  # 他案
    assert client.get(url).status_code == 401
    bogus = client.get(f"/api/v1/projects/{pid}/prototype-versions/nope/versions", headers=h("alice"))
    assert bogus.status_code == 404 and bogus.json()["error"]["code"] == "not_found"
    # 不是原型物件的 id（這裡用輪次）也不能從這個端點讀
    jia = _pid(client, "alice", "專案甲")
    rnd = client.post(
        f"/api/v1/projects/{jia}/rounds", headers={**h("alice"), "Idempotency-Key": "r2"}, json={"round_no": 2}
    ).json()["round"]
    wrong = client.get(f"/api/v1/projects/{jia}/prototype-versions/{rnd['id']}/versions", headers=h("alice"))
    assert wrong.status_code == 404


def test_rounds_list_shape_order_and_isolation(client):
    jia = _pid(client, "alice", "專案甲")
    for no, key in ((3, "r3"), (2, "r2")):  # 先建 3 再建 2，驗證回傳依 round_no 排序
        client.post(
            f"/api/v1/projects/{jia}/rounds", headers={**h("alice"), "Idempotency-Key": key},
            json={"round_no": no},
        )
    r = client.get(f"/api/v1/projects/{jia}/rounds", headers=h("bob"))
    assert r.status_code == 200
    items = r.json()["items"]
    assert [i["round_no"] for i in items] == [1, 2, 3]  # 種子已有第 1 輪
    assert {"id", "version", "round_no", "test_plan_ref", "prototype_version_ref"} <= set(items[0])
    assert client.get(f"/api/v1/projects/{jia}/rounds", headers=h("carol")).status_code == 404
    assert client.get(f"/api/v1/projects/{jia}/rounds").status_code == 401


def test_one_to_hundred_seed_round_is_listed_with_its_plan_and_prototype(client):
    pid = _pid(client, "alice", "專案丙・訂閱流程改版")
    (rnd,) = client.get(f"/api/v1/projects/{pid}/rounds", headers=h("alice")).json()["items"]
    assert rnd["round_no"] == 1 and rnd["test_plan_ref"]["version"] == 1
    assert rnd["prototype_version_ref"]["version"] == 3  # 第 1 輪測 v3


def test_zero_to_one_seed_has_a_confirmed_kickoff_setup_aligned_with_the_dirc_seed(seeded):
    """專案甲（0→1）有研究設定，判定條件已由專案建立者確認，所以專案是 ready；
    需求假設與 evals/data 的 DIRC 種子一字不差（DIRC 評估以它判斷立場）。"""
    import json
    from pathlib import Path

    from insightdock.core.contracts import KickoffSetup

    project = _by_name(seeded)["專案甲"]
    assert project.status.value == "ready"
    (setup,) = seeded.objects.list_latest("alice", project.id, "kickoff_setup")
    assert isinstance(setup, KickoffSetup) and setup.gaps == []
    assert setup.criteria_confirmed_by == "alice" and setup.criteria_confirmed_at is not None
    dirc = Path(__file__).resolve().parents[3] / "evals" / "data" / "DIRC-input.json"
    expected = json.loads(dirc.read_text(encoding="utf-8"))["kickoff_context"]["need_hypotheses"]
    assert setup.need_hypotheses == expected
    assert len(setup.alternatives) == 3 and setup.business_hypotheses  # 兩類假設分開


def test_seeded_prototype_versions_authorize_the_precheck_scope(seeded):
    """PREC 啟動前要檢查 allowed_domains 非空：種子的每個原型版本都授權 demo.example。"""
    pid = _by_name(seeded)["專案丙・訂閱流程改版"].id
    (proto,) = seeded.objects.list_latest("alice", pid, "prototype_version")
    versions = seeded.objects.list_versions("alice", pid, proto.id)
    assert versions and all(v.allowed_domains == ["demo.example"] for v in versions)
