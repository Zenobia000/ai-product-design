"""GET /demo/accounts：前端帳號選單。用真實的 main.create_app()（含種子帳號）。"""

from fastapi.testclient import TestClient

from insightdock.main import create_app


def _client() -> TestClient:
    return TestClient(create_app())


def test_accounts_list_matches_seed_without_needing_an_identity():
    r = _client().get("/demo/accounts")  # 不帶 X-Demo-User 也要能載入選單
    assert r.status_code == 200
    accounts = {a["user_id"]: a["projects"] for a in r.json()["accounts"]}
    assert accounts == {
        "alice": ["專案甲", "專案丙・訂閱流程改版"],
        "bob": ["專案甲", "專案丙・訂閱流程改版"],
        "carol": ["專案乙"],
    }


def test_switching_account_header_changes_what_is_visible():
    c = _client()
    names = {
        user: sorted(
            p["name"] for p in c.get("/api/v1/projects", headers={"X-Demo-User": user}).json()["items"]
        )
        for user in ("alice", "bob", "carol")
    }
    both = ["專案丙・訂閱流程改版", "專案甲"]
    assert names == {"alice": both, "bob": both, "carol": ["專案乙"]}


def test_api_identity_is_read_from_x_demo_user_header_only():
    c = _client()
    assert c.get("/api/v1/projects").status_code == 401  # 沒有標頭
    assert c.get("/api/v1/projects", headers={"Authorization": "alice"}).status_code == 401


def test_carol_cannot_read_project_a_objects_by_guessing_ids():
    c = _client()
    items = c.get("/api/v1/projects", headers={"X-Demo-User": "alice"}).json()["items"]
    pid = next(p["id"] for p in items if p["name"] == "專案甲")
    r = c.get(f"/api/v1/projects/{pid}/objects/anything", headers={"X-Demo-User": "carol"})
    assert r.status_code == 404
