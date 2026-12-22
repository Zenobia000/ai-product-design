"""CMPR-1 的 HTTP 面（記憶體實作）：FR-CMPR-01~05、11，以及無法判定時不能記錄採用（FR-CMPR-12）。

BDD 綁定在 tests/bdd/steps/test_05_v1_v2_comparison_decision.py；這裡驗 BDD 沒覆蓋的 DoD 與失敗路徑。
"""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from insightdock.core.api import build_router, install_error_handlers
from insightdock.core.contracts import Comparison, Decision
from insightdock.modules.cmpr.api import build_router as build_cmpr_router

from ..cmpr_support import make_cmpr_world, ref_dict


@pytest.fixture
def world(env):
    return make_cmpr_world(env)


def make_client(env, world) -> TestClient:
    app = FastAPI()
    install_error_handlers(app)
    app.include_router(build_router(env.core))
    app.include_router(build_cmpr_router(world.cmpr))
    return TestClient(app)


@pytest.fixture
def client(env, world):
    return make_client(env, world)


def h(user: str, key: str | None = None) -> dict:
    headers = {"X-Demo-User": user}
    if key:
        headers["Idempotency-Key"] = key
    return headers


def url(world, suffix: str = "") -> str:
    return f"/api/v1/projects/{world.pid}/comparisons{suffix}"


def body(world, baseline=(5, 2, 5), retest=(5, 4, 5), **extra) -> dict:
    def entry(rnd, c):
        return {
            "round_ref": ref_dict(rnd.ref), "valid_samples": c[0], "completed": c[1],
            "valid_attempts": c[2],
        }

    return {
        "baseline_round_ref": ref_dict(world.baseline_round.ref),
        "retest_round_ref": ref_dict(world.retest_round.ref),
        "rounds": [entry(world.baseline_round, baseline), entry(world.retest_round, retest)],
        "observation": "v2 入口更好找",
        **extra,
    }


def compare(client, world, key="cmp-1", user="alice", **kw):
    return client.post(url(world), headers=h(user, key), json=body(world, **kw))


def decide(client, world, cmp, outcome="adopt", key="dec-1", user="bob", reason="複測達標", **extra):
    return client.post(
        url(world, f"/{cmp['id']}/decision"), headers=h(user, key),
        json={"outcome": outcome, "reason": reason, **extra},
    )


def count(env, world, model) -> int:
    return len(env.core.objects.list_latest("alice", world.pid, model.object_kind))


# ---- FR-CMPR-01~04：對照與判定 ----
def test_comparison_shows_samples_counts_delta_observation_and_met(client, world):
    r = compare(client, world)
    assert r.status_code == 201
    c = r.json()
    by_round = {x["round_ref"]["id"]: x for x in c["rounds"]}
    base, retest = by_round[world.baseline_round.id], by_round[world.retest_round.id]
    assert (base["valid_samples"], base["completed"], base["valid_attempts"]) == (5, 2, 5)
    assert (retest["valid_samples"], retest["completed"], retest["valid_attempts"]) == (5, 4, 5)
    assert c["delta"] == 2 and c["observation"] == "v2 入口更好找"
    assert c["retest_rate"] == 0.8  # 複測 4／5＝80% > 70%，達標（使用者 2026-12-21）
    assert c["result"] == "met" and c["result_reasons"] == []
    assert c["threshold_ref"] == ref_dict(world.plan.ref)  # 判定用的事前標準，不是事後的版本


def test_threshold_is_the_plan_version_pinned_to_the_baseline_round(env, world, client):
    """開測後改計畫（新版本）不影響已固定的輪次：判定仍用開測時的版本。"""
    env.core.objects.new_version("alice", world.pid, world.plan.id, 1, success_criteria="改成 +5")
    c = compare(client, world).json()
    assert c["threshold_ref"] == ref_dict(world.plan.ref) and c["result"] == "met"


def test_not_met_when_the_retest_rate_does_not_exceed_seventy_percent(client, world):
    c = compare(client, world, retest=(5, 3, 5)).json()
    assert c["result"] == "not_met" and c["delta"] == 1 and c["retest_rate"] == 0.6
    assert c["result_reasons"] == ["複測完成比例 60%（3／5），未超過 70%"]
    assert c["decision_status"] == "pending"


def test_exactly_seventy_percent_is_not_met_through_the_api(client, world):
    c = compare(client, world, baseline=(10, 2, 10), retest=(10, 7, 10)).json()
    assert c["result"] == "not_met" and c["retest_rate"] == 0.7
    over = compare(client, world, key="cmp-2", baseline=(100, 2, 100), retest=(100, 71, 100)).json()
    assert over["result"] == "met"


def test_zero_attempts_is_undeterminable_with_a_null_rate(client, world):
    c = compare(client, world, retest=(5, 0, 0)).json()
    assert c["result"] == "undeterminable" and c["retest_rate"] is None
    assert "複測輪沒有有效嘗試" in c["result_reasons"]


def test_result_and_delta_cannot_be_supplied(client, world):
    r = client.post(
        url(world), headers=h("alice", "k"),
        json=body(
            world, result="met", delta=99, retest_rate=1, result_reasons=[],
            threshold_ref=ref_dict(world.plan.ref),
        ),
    )
    assert r.status_code == 422
    assert r.json()["error"]["param"] == [
        "delta", "result", "result_reasons", "retest_rate", "threshold_ref"
    ]


def test_completed_above_attempts_is_rejected(client, world):
    r = compare(client, world, retest=(5, 6, 5))
    assert r.status_code == 422 and r.json()["error"]["code"] == "validation_failed"
    assert compare(client, world, key="neg", retest=(-1, 0, 5)).status_code == 422


def test_rounds_must_be_exactly_the_two_compared_rounds(client, world):
    payload = body(world)
    payload["rounds"] = payload["rounds"][:1]
    r = client.post(url(world), headers=h("alice", "k"), json=payload)
    assert r.status_code == 422 and r.json()["error"]["param"] == ["rounds"]


def test_retest_round_must_come_after_baseline(client, world):
    payload = body(world)
    payload["baseline_round_ref"], payload["retest_round_ref"] = (
        payload["retest_round_ref"], payload["baseline_round_ref"],
    )
    r = client.post(url(world), headers=h("alice", "k"), json=payload)
    assert r.status_code == 422 and r.json()["error"]["param"] == ["retest_round_ref"]


def test_non_round_refs_are_reference_not_found(client, world):
    payload = body(world)
    payload["retest_round_ref"] = ref_dict(world.plan.ref)
    r = client.post(url(world), headers=h("alice", "k"), json=payload)
    assert r.status_code == 422 and r.json()["error"]["code"] == "reference_not_found"


def test_create_requires_idempotency_key(client, world):
    r = client.post(url(world), headers=h("alice"), json=body(world))
    assert r.status_code == 422 and r.json()["error"]["param"] == ["Idempotency-Key"]


def test_duplicate_submit_creates_one_comparison(client, env, world):
    first = compare(client, world, key="form-1")
    again = compare(client, world, key="form-1")
    assert (first.status_code, again.status_code) == (201, 200)
    assert first.json()["id"] == again.json()["id"] and count(env, world, Comparison) == 1
    changed = compare(client, world, key="form-1", retest=(5, 5, 5))
    assert changed.status_code == 409 and changed.json()["error"]["code"] == "version_conflict"


# ---- 複測版本須經 PM 核可（FR-REDS-03）----
def test_retest_on_an_unapproved_version_is_rejected(env):
    world = make_cmpr_world(env, approve=False)
    client = make_client(env, world)
    r = compare(client, world)
    assert r.status_code == 409 and r.json()["error"]["code"] == "retest_version_not_approved"
    assert count(env, world, Comparison) == 0


def test_retest_round_without_a_prototype_version_is_rejected(env, world, client):
    rnd, _ = env.core.rounds.create_round(
        "alice", world.pid, 4, test_plan_ref=world.plan.ref, idempotency_key="no-proto"
    )
    payload = body(world)
    payload["retest_round_ref"] = ref_dict(rnd.ref)
    payload["rounds"][1]["round_ref"] = ref_dict(rnd.ref)
    r = client.post(url(world), headers=h("alice", "k"), json=payload)
    assert r.status_code == 409 and r.json()["error"]["code"] == "retest_version_not_approved"


# ---- 無法判定（FR-CMPR-06、07、12）----
def test_insufficient_samples_is_undeterminable_with_reason_and_blocks_decisions(client, world):
    c = compare(client, world, retest=(3, 4, 5)).json()
    assert c["result"] == "undeterminable"
    assert c["result_reasons"] == ["樣本不足：v2 有效樣本 3／最少 5"]
    assert c["decision_status"] == "blocked"
    r = decide(client, world, c, "adopt")
    assert r.status_code == 409 and r.json()["error"]["code"] == "invalid_state"
    assert "無法判定時不能記錄採用" in r.json()["error"]["message"]
    for outcome in ("adjust", "defer", "end"):
        assert decide(client, world, c, outcome, key=f"k-{outcome}").status_code == 409


def test_conditions_not_comparable_is_undeterminable(env):
    world = make_cmpr_world(env, retest_plan_changes={"sample_criteria": "10 人"})
    client = make_client(env, world)
    c = compare(client, world).json()
    assert c["result"] == "undeterminable"
    assert c["result_reasons"] == ["測試條件不可比：樣本條件不一致"]


def test_missing_standard_is_undeterminable_and_never_shows_met(env):
    """事前標準缺漏：判無法判定、不顯示達標、不能記錄採用（PM 暫定 2026-12-21）。"""
    world = make_cmpr_world(env, baseline_plan_complete=False)
    client = make_client(env, world)
    c = compare(client, world).json()
    assert c["result"] == "undeterminable"
    assert c["result_reasons"][0].startswith("事前標準缺漏")
    assert c["decision_status"] == "blocked"
    assert decide(client, world, c).status_code == 409


def test_undeterminable_writes_no_decision(client, env, world):
    c = compare(client, world, retest=(3, 4, 5)).json()
    before = count(env, world, Decision)  # 已有 REDS 的核可決策
    decide(client, world, c)
    assert count(env, world, Decision) == before


# ---- FR-CMPR-05、11：PM 記錄採用決策 ----
def test_met_is_not_adopted_until_the_pm_records_a_decision(client, world):
    c = compare(client, world).json()
    assert c["result"] == "met"
    assert c["decision"] is None and c["decision_status"] == "pending"  # 判定完成，決策未記錄


def test_pm_records_adoption_with_who_when_version_and_result(client, world):
    c = compare(client, world).json()
    r = decide(client, world, c, "adopt", reason="複測完成數增加 2，達標")
    assert r.status_code == 201
    out = r.json()
    assert out["decision_status"] == "decided"
    d = out["decision"]
    assert d["decided_by"] == "bob" and d["decided_at"]
    assert d["outcome"] == "adopt" and d["reason"] == "複測完成數增加 2，達標"
    assert d["target_ref"] == {"id": c["id"], "version": 1}
    again = client.get(url(world, f"/{c['id']}"), headers=h("alice")).json()
    assert again["decision"]["decided_by"] == "bob"


def test_decision_carries_the_human_evidence_of_both_rounds(client, env, world):
    c = compare(client, world).json()
    decide(client, world, c)
    d = env.core.decisions.list_decisions("alice", world.pid, c["id"])[0]
    assert len(d.evidence_ids) == 2  # 每輪各一筆真人證據，由系統帶入


def test_defer_is_the_way_to_say_not_adopting(client, world):
    c = compare(client, world, retest=(5, 3, 5)).json()  # 未達標
    r = decide(client, world, c, "defer", reason="未達標，先不採用")
    assert r.status_code == 201 and r.json()["decision"]["outcome"] == "defer"


def test_not_met_cannot_be_adopted_but_can_be_adjusted(client, world):
    c = compare(client, world, retest=(5, 3, 5)).json()
    blocked = decide(client, world, c, "adopt")
    assert blocked.status_code == 409 and "未達標不能採用" in blocked.json()["error"]["message"]
    assert decide(client, world, c, "adjust", key="adj", reason="方向對但還要修").status_code == 201


def test_outcome_must_be_one_of_the_four_and_reason_is_required(client, world):
    c = compare(client, world).json()
    bad = client.post(
        url(world, f"/{c['id']}/decision"), headers=h("bob", "k1"),
        json={"outcome": "reject", "reason": "x"},
    )
    assert bad.status_code == 422 and bad.json()["error"]["param"] == ["outcome"]
    blank = decide(client, world, c, reason="   ", key="k2")
    assert blank.status_code == 422 and blank.json()["error"]["param"] == ["reason"]
    assert client.get(url(world, f"/{c['id']}"), headers=h("bob")).json()["decision"] is None


def test_decision_requires_idempotency_key_and_dedupes(client, env, world):
    c = compare(client, world).json()
    none = client.post(
        url(world, f"/{c['id']}/decision"), headers=h("bob"),
        json={"outcome": "adopt", "reason": "x"},
    )
    assert none.status_code == 422 and none.json()["error"]["param"] == ["Idempotency-Key"]
    decide(client, world, c, key="same")
    decide(client, world, c, key="same")
    assert len(env.core.decisions.list_decisions("alice", world.pid, c["id"])) == 1


def test_decision_on_a_stale_comparison_version_is_blocked(client, env, world):
    c = compare(client, world).json()
    env.core.objects.new_version("alice", world.pid, c["id"], 1, observation="補了一句觀察")
    stale = decide(client, world, c, comparison_ref={"id": c["id"], "version": 1}, key="k")
    assert stale.status_code == 409 and stale.json()["error"]["code"] == "stale_version"
    fresh = decide(client, world, c, key="k2")  # 不給 ref＝對最新版
    assert fresh.status_code == 201 and fresh.json()["version"] == 2


def test_comparison_ref_must_match_the_path(client, world):
    c = compare(client, world).json()
    r = decide(client, world, c, comparison_ref={"id": "other", "version": 1})
    assert r.status_code == 422 and r.json()["error"]["param"] == ["comparison_ref"]


# ---- 隔離與列表 ----
def test_other_project_member_gets_not_found_everywhere(client, world):
    c = compare(client, world).json()
    attempts = [
        client.get(url(world), headers=h("carol")),
        client.get(url(world, f"/{c['id']}"), headers=h("carol")),
        compare(client, world, key="c", user="carol"),
        decide(client, world, c, user="carol", key="d"),
    ]
    assert {r.status_code for r in attempts} == {404}
    assert client.get(url(world, f"/{c['id']}"), headers=h("alice")).json()["decision"] is None


def test_list_and_get_of_wrong_kind(client, world):
    compare(client, world)
    items = client.get(url(world), headers=h("bob")).json()["items"]
    assert len(items) == 1 and items[0]["result"] == "met"
    r = client.get(url(world, f"/{world.plan.id}"), headers=h("alice"))
    assert r.status_code == 404


def test_openapi_declares_typed_models_for_cmpr(client):
    spec = client.get("/openapi.json").json()
    schemas = spec["components"]["schemas"]
    assert {"ComparisonInput", "RoundResultInput", "AdoptionInput", "ComparisonOut",
            "DecisionInfo"} <= set(schemas)
    assert {"result", "delta", "decision_status", "decision"} <= set(schemas["ComparisonOut"]["properties"])
    assert "decision" not in schemas["ComparisonInput"]["properties"]
    op = spec["paths"]["/api/v1/projects/{project_id}/comparisons"]["post"]
    assert "201" in op["responses"] and "200" in op["responses"]


# ---- 系統欄位只能走 computed（core 強制，ADR-004 A.1）----
def test_comparison_results_cannot_be_written_as_plain_fields(env, world):
    from insightdock.core.errors import ValidationFailed

    fields = {
        "baseline_round_ref": world.baseline_round.ref, "retest_round_ref": world.retest_round.ref,
        "rounds": world.draft().rounds,
    }
    with pytest.raises(ValidationFailed) as exc:
        env.core.objects.create_v1(
            "alice", Comparison, world.pid, "direct", delta=9, result="met", **fields
        )
    assert set(exc.value.param) == {"delta", "result"}
