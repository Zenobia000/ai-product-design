"""TRIA-1 的 HTTP 面（記憶體實作）：FR-TRIA-01~07、09、重複送出、他案隔離。

BDD 綁定的 Scenario 在 tests/bdd/steps/test_03_*；這裡驗 BDD 沒覆蓋的 DoD 項目與失敗路徑。
"""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from insightdock.core.api import build_router, install_error_handlers
from insightdock.core.contracts import (
    AnalysisMode,
    Evidence,
    EvidenceKind,
    Issue,
    PrototypeVersion,
    Round,
    TestPlan,
)
from insightdock.modules.tria.api import build_router as build_tria_router
from insightdock.modules.tria.seed import seed_candidate_issues
from insightdock.modules.tria.service import TriaService


@pytest.fixture
def world(env, two_projects):
    """專案甲：原型版本、輪次、三個種子候選問題。"""
    pid = two_projects["甲"]
    pv, _ = env.core.objects.create_v1(
        "alice", PrototypeVersion, pid, "pv", label="v3", url="https://demo.example/subscribe"
    )
    rnd, _ = env.core.objects.create_v1("alice", Round, pid, "round-1", round_no=1)
    plan, _ = env.core.objects.create_v1(
        "alice", TestPlan, pid, "plan-1", research_question="新手能否在 30 秒內找到入口？"
    )
    issues = seed_candidate_issues(env.core.objects, pid, pv.ref)
    return {"pid": pid, "prototype": pv, "round": rnd, "plan": plan, "issues": issues}


@pytest.fixture
def client(env, two_projects, world):
    app = FastAPI()
    install_error_handlers(app)
    app.include_router(build_router(env.core))
    app.include_router(build_tria_router(TriaService(env.core.objects, env.core.access)))
    return TestClient(app)


def h(user: str, key: str | None = None) -> dict:
    headers = {"X-Demo-User": user}
    if key:
        headers["Idempotency-Key"] = key
    return headers


def base(pid: str) -> str:
    return f"/api/v1/projects/{pid}"


def ref(obj) -> dict:
    if isinstance(obj, dict):
        return {"id": obj["id"], "version": obj["version"]}
    return {"id": obj.id, "version": obj.version}


def evidence_body(world, **over) -> dict:
    body = {
        "content": "P1、P2 在方案頁找了 30 秒才看到年繳入口",
        "question_or_task_ref": ref(world["plan"]),  # 限定為 TestPlan（D9）
        "round_ref": ref(world["round"]),
        "consent_scope": "已簽署同意書",
        "reviewer_id": "reviewer_1",
        "prototype_version_ref": ref(world["prototype"]),
    }
    return {**body, **over}


def register(client, world, key="ev-1", user="alice", **over) -> dict:
    r = client.post(
        f"{base(world['pid'])}/evidence", headers=h(user, key), json=evidence_body(world, **over)
    )
    assert r.status_code == 201, r.text
    return r.json()


def link(client, world, issue, evidence, expected_prev=None, user="alice"):
    return client.post(
        f"{base(world['pid'])}/issues/{issue.id}/evidence-links", headers=h(user),
        json={
            "evidence_ref": {"id": evidence["id"], "version": evidence["version"]},
            "expected_prev_version": expected_prev or issue.version,
        },
    )


def judge(client, world, issue, verdict, reason="觀察支持", evidence=None, key="j-1", user="alice"):
    body = {"verdict": verdict, "reason": reason}
    if evidence is not None:
        body["evidence_ids"] = [{"id": e["id"], "version": e["version"]} for e in evidence]
    return client.post(
        f"{base(world['pid'])}/issues/{issue.id}/judgments", headers=h(user, key), json=body
    )


def issue_view(client, world, issue, user="alice") -> dict:
    return client.get(f"{base(world['pid'])}/issues/{issue.id}", headers=h(user)).json()


# ---- FR-TRIA-01~04：登錄可回查的真人證據 ----
def test_register_evidence_is_traceable_and_usable(client, world):
    ev = register(client, world)
    assert ev["kind"] == "human_observation" and ev["usable"] is True
    assert ev["round_ref"] == ref(world["round"])
    assert ev["consent_scope"] and ev["reviewer_id"]
    assert ev["prototype_version_ref"] == ref(world["prototype"])
    got = client.get(
        f"{base(world['pid'])}/evidence/{ev['id']}?include_lineage=true", headers=h("bob")
    ).json()
    assert got["lineage"]["round_ref"]["id"] == world["round"].id
    assert got["lineage"]["question_or_task_ref"]["research_question"].startswith("新手能否")
    assert got["lineage"]["prototype_version_ref"]["label"] == "v3"


def test_evidence_without_prototype_version_is_not_blocked(client, world):
    body = {k: v for k, v in evidence_body(world).items() if k != "prototype_version_ref"}
    r = client.post(f"{base(world['pid'])}/evidence", headers=h("alice", "ev-n"), json=body)
    assert r.status_code == 201 and r.json()["prototype_version_ref"] is None


def test_missing_required_fields_are_listed_all_at_once_and_nothing_is_written(client, world):
    r = client.post(
        f"{base(world['pid'])}/evidence", headers=h("alice", "ev-x"),
        json={"content": "只有內容", "consent_scope": "  "},
    )
    assert r.status_code == 422
    assert r.json()["error"]["param"] == [
        "question_or_task_ref", "round_ref", "consent_scope", "reviewer_id"
    ]
    assert client.get(f"{base(world['pid'])}/evidence", headers=h("alice")).json()["items"] == []


def test_system_fields_cannot_be_supplied_on_evidence(client, world):
    r = client.post(
        f"{base(world['pid'])}/evidence", headers=h("alice", "ev-x"),
        json=evidence_body(world, kind="ai_observation", usable=True, retracted=True),
    )
    assert r.status_code == 422
    assert r.json()["error"]["param"] == ["kind", "retracted", "usable"]


def test_evidence_refs_must_exist_and_have_the_right_kind(client, world):
    ghost = {"id": "round_zzz", "version": 1}
    r = client.post(
        f"{base(world['pid'])}/evidence", headers=h("alice", "a"),
        json=evidence_body(world, round_ref=ghost),
    )
    assert r.status_code == 422 and r.json()["error"]["code"] == "reference_not_found"
    wrong = ref(world["prototype"])  # 不是輪次
    r = client.post(
        f"{base(world['pid'])}/evidence", headers=h("alice", "b"),
        json=evidence_body(world, round_ref=wrong),
    )
    assert r.json()["error"]["code"] == "reference_not_found"
    r = client.post(
        f"{base(world['pid'])}/evidence", headers=h("alice", "c"),
        json=evidence_body(world, prototype_version_ref=ref(world["round"])),
    )
    assert r.json()["error"]["code"] == "reference_not_found"


def test_create_requires_idempotency_key(client, world):
    r = client.post(f"{base(world['pid'])}/evidence", headers=h("alice"), json=evidence_body(world))
    assert r.status_code == 422 and r.json()["error"]["param"] == ["Idempotency-Key"]
    r = judge(client, world, world["issues"][0], "insufficient", key=None)
    assert r.status_code == 422 and r.json()["error"]["param"] == ["Idempotency-Key"]


def test_duplicate_evidence_submit_creates_one(client, world):
    first = register(client, world, key="form-1")
    again = client.post(
        f"{base(world['pid'])}/evidence", headers=h("alice", "form-1"), json=evidence_body(world)
    )
    assert again.status_code == 200 and again.json()["id"] == first["id"]
    assert len(client.get(f"{base(world['pid'])}/evidence", headers=h("alice")).json()["items"]) == 1
    changed = client.post(
        f"{base(world['pid'])}/evidence", headers=h("alice", "form-1"),
        json=evidence_body(world, content="另一段內容"),
    )
    assert changed.status_code == 409 and changed.json()["error"]["code"] == "version_conflict"


def test_evidence_list_filters_by_kind_and_keeps_ai_separate(client, env, world):
    register(client, world)
    env.core.objects.create_v1_by_module(
        "prec", Evidence, world["pid"], via_run="run-test", node_id="ai-ev",
        kind=EvidenceKind.ai_observation,
        content="AI 觀察", question_or_task_ref=world["issues"][0].ref, round_ref=world["round"].ref,
        consent_scope="無此項", reviewer_id="無此項",
        analysis_mode=AnalysisMode.onprem, analysis_source="gateway:test",
    )
    url = f"{base(world['pid'])}/evidence"
    human = client.get(url + "?kind=human_observation", headers=h("alice")).json()["items"]
    ai = client.get(url + "?kind=ai_observation", headers=h("alice")).json()["items"]
    assert [e["kind"] for e in human] == ["human_observation"]
    assert [e["kind"] for e in ai] == ["ai_observation"]


# ---- 隔離 ----
def test_other_project_member_gets_not_found_everywhere(client, world):
    ev = register(client, world)
    issue = world["issues"][0]
    pid = base(world["pid"])
    attempts = [
        client.get(f"{pid}/evidence", headers=h("carol")),
        client.get(f"{pid}/evidence/{ev['id']}", headers=h("carol")),
        client.post(f"{pid}/evidence", headers=h("carol", "k"), json=evidence_body(world)),
        client.get(f"{pid}/issues", headers=h("carol")),
        client.get(f"{pid}/issues/{issue.id}", headers=h("carol")),
        link(client, world, issue, ev, user="carol"),
        judge(client, world, issue, "insufficient", user="carol"),
        client.get(f"{pid}/issues/{issue.id}/judgments", headers=h("carol")),
    ]
    assert {r.status_code for r in attempts} == {404}
    assert {r.json()["error"]["code"] for r in attempts} == {"not_found"}
    assert issue_view(client, world, issue)["verdict"] == "none"  # 沒有任何資料被改


def test_unauthenticated_is_401(client, world):
    assert client.get(f"{base(world['pid'])}/issues").status_code == 401


# ---- 連結證據到問題 ----
def test_link_evidence_writes_a_new_issue_version(client, world):
    issue = world["issues"][0]
    ev = register(client, world)
    r = link(client, world, issue, ev)
    assert r.status_code == 201
    new = r.json()
    assert new["version"] == issue.version + 1 and new["prev_version"] == issue.version
    assert new["evidence_ids"] == [{"id": ev["id"], "version": ev["version"]}]
    view = issue_view(client, world, issue)
    assert view["human_evidence_count"] == 1 and view["verdict"] == "none"


def test_link_is_idempotent_and_stale_prev_version_is_rejected(client, world):
    issue = world["issues"][0]
    ev = register(client, world)
    link(client, world, issue, ev)
    again = link(client, world, issue, ev)  # 重送：前版已過期，但證據已連結 → 回傳既有版本
    assert again.status_code == 200 and again.json()["version"] == issue.version + 1
    ev2 = register(client, world, key="ev-2", content="第二筆")
    stale = link(client, world, issue, ev2)  # 仍帶舊的 expected_prev_version
    assert stale.status_code == 409 and stale.json()["error"]["code"] == "stale_version"
    assert issue_view(client, world, issue)["human_evidence_count"] == 1


def test_link_rejects_non_human_or_unusable_evidence(client, env, world):
    issue = world["issues"][0]
    ai, _ = env.core.objects.create_v1_by_module(
        "prec", Evidence, world["pid"], via_run="run-test", node_id="ai-ev",
        kind=EvidenceKind.ai_observation,
        content="AI 觀察", question_or_task_ref=issue.ref, round_ref=world["round"].ref,
        consent_scope="無此項", reviewer_id="無此項",
        analysis_mode=AnalysisMode.onprem, analysis_source="gateway:test",
    )
    r = link(client, world, issue, {"id": ai.id, "version": 1})
    assert r.status_code == 422 and r.json()["error"]["param"] == ["evidence_ref"]
    r = client.post(
        f"{base(world['pid'])}/issues/{issue.id}/evidence-links", headers=h("alice"),
        json={"evidence_ref": {"id": "nope", "version": 1}, "expected_prev_version": 1},
    )
    assert r.json()["error"]["code"] == "reference_not_found"
    bad = client.post(
        f"{base(world['pid'])}/issues/{issue.id}/evidence-links", headers=h("alice"),
        json={"evidence_ref": ref(register(client, world)), "expected_prev_version": "1"},
    )
    assert bad.status_code == 422 and bad.json()["error"]["param"] == ["expected_prev_version"]


# ---- FR-TRIA-05、06、07：判定 ----
@pytest.mark.parametrize(
    ("index", "verdict"), [(0, "supported"), (1, "refuted"), (2, "insufficient")]
)
def test_judging_updates_status_and_keeps_reason(client, world, index, verdict):
    issue = world["issues"][index]
    ev = register(client, world)
    link(client, world, issue, ev)
    r = judge(client, world, issue, verdict, reason="P1、P2 皆提到", evidence=[ev])
    assert r.status_code == 201
    j = r.json()
    # 判定人與時間就是 created_by／created_at（ADR-004 A.4），回應不另列 judged_*
    assert j["created_by"] == "alice" and j["created_at"] and "judged_by" not in j  # FR-TRIA-07
    view = issue_view(client, world, issue, user="bob")
    assert view["verdict"] == verdict
    assert view["latest_judgment"]["reason"] == "P1、P2 皆提到"


def test_judging_does_not_create_a_new_issue_version(client, world):
    issue = world["issues"][0]
    ev = register(client, world)
    link(client, world, issue, ev)
    before = issue_view(client, world, issue)["version"]
    judge(client, world, issue, "supported", evidence=[ev])
    after = issue_view(client, world, issue)
    assert after["version"] == before and after["verdict"] == "supported"


def test_stored_issue_has_no_verdict_field(client, env, world):
    issue = world["issues"][0]
    ev = register(client, world)
    link(client, world, issue, ev)
    judge(client, world, issue, "supported", evidence=[ev])
    stored = env.core.objects.get("alice", world["pid"], issue.id)
    assert isinstance(stored, Issue) and "verdict" not in stored.model_dump()


def test_only_supported_requires_human_evidence(client, world):
    issues = world["issues"]
    r = judge(client, world, issues[1], "refuted", reason="三位皆自行修正", key="j-r")
    assert r.status_code == 201
    r = judge(client, world, issues[2], "insufficient", reason="本輪皆大螢幕", key="j-i")
    assert r.status_code == 201
    assert issue_view(client, world, issues[1])["verdict"] == "refuted"
    assert issue_view(client, world, issues[2])["verdict"] == "insufficient"


def test_supported_without_human_evidence_is_blocked_and_writes_nothing(client, world):
    issue = world["issues"][0]  # 只有 AI 觀察、沒有連結任何真人觀察
    r = judge(client, world, issue, "supported", key="j-s")
    assert r.status_code == 409
    err = r.json()["error"]
    assert err["code"] == "human_evidence_required" and "真人觀察" in err["message"]
    assert issue_view(client, world, issue)["verdict"] == "none"
    assert client.get(
        f"{base(world['pid'])}/issues/{issue.id}/judgments", headers=h("alice")
    ).json()["items"] == []


def test_blank_reason_and_bad_verdict_are_rejected(client, world):
    issue = world["issues"][1]
    r = judge(client, world, issue, "refuted", reason="   ", key="j-a")
    assert r.status_code == 422 and r.json()["error"]["param"] == ["reason"]
    r = judge(client, world, issue, "maybe", key="j-b")
    assert r.status_code == 422 and r.json()["error"]["param"] == ["verdict"]
    r = judge(client, world, issue, "none", key="j-c")
    assert r.status_code == 422
    assert issue_view(client, world, issue)["verdict"] == "none"


def test_evidence_not_linked_to_the_issue_cannot_support_a_judgment(client, world):
    ev = register(client, world)  # 登錄了但沒連結到問題
    r = judge(client, world, world["issues"][0], "supported", evidence=[ev], key="j-u")
    assert r.status_code == 422 and r.json()["error"]["param"] == ["evidence_ids"]


def test_judgment_input_cannot_set_the_judge(client, world):
    r = client.post(
        f"{base(world['pid'])}/issues/{world['issues'][1].id}/judgments", headers=h("alice", "j"),
        json={"verdict": "refuted", "reason": "x", "judged_by": "bob", "created_by": "bob"},
    )
    assert r.status_code == 422 and r.json()["error"]["param"] == ["created_by", "judged_by"]


def test_issue_ref_must_match_the_path_issue(client, world):
    r = client.post(
        f"{base(world['pid'])}/issues/{world['issues'][1].id}/judgments", headers=h("alice", "j"),
        json={"verdict": "refuted", "reason": "x", "issue_ref": ref(world["issues"][2])},
    )
    assert r.status_code == 422 and r.json()["error"]["param"] == ["issue_ref"]


def test_latest_judgment_decides_verdict_and_history_is_kept(client, world):
    issue = world["issues"][0]
    ev = register(client, world)
    link(client, world, issue, ev)
    judge(client, world, issue, "insufficient", reason="先看看", key="j-1")
    judge(client, world, issue, "supported", reason="補了證據", evidence=[ev], key="j-2")
    assert issue_view(client, world, issue)["verdict"] == "supported"
    items = client.get(
        f"{base(world['pid'])}/issues/{issue.id}/judgments", headers=h("alice")
    ).json()["items"]
    assert [j["verdict"] for j in items] == ["supported", "insufficient"]  # 新到舊，全部保留


def test_duplicate_judgment_submit_creates_one(client, world):
    issue = world["issues"][1]
    first = judge(client, world, issue, "refuted", reason="r", key="j-dup")
    again = judge(client, world, issue, "refuted", reason="r", key="j-dup")
    assert (first.status_code, again.status_code) == (201, 200)
    assert first.json()["id"] == again.json()["id"]
    items = client.get(
        f"{base(world['pid'])}/issues/{issue.id}/judgments", headers=h("alice")
    ).json()["items"]
    assert len(items) == 1
    conflict = judge(client, world, issue, "insufficient", reason="r", key="j-dup")
    assert conflict.status_code == 409 and conflict.json()["error"]["code"] == "version_conflict"


def test_issue_list_separates_human_evidence_count_from_ai_trace(client, world):
    ev = register(client, world)
    link(client, world, world["issues"][0], ev)
    items = {i["title"]: i for i in client.get(
        f"{base(world['pid'])}/issues", headers=h("bob")).json()["items"]}
    assert items["找不到入口"]["human_evidence_count"] == 1
    assert items["文案誤解"]["human_evidence_count"] == 0
    assert items["找不到入口"]["trace_step_ids"] == ["step-01", "step-02"]  # AI 軌跡另列，不計數
    assert [i["origin"] for i in items.values()] == ["ai_observation"] * 3


def test_non_issue_id_is_not_found_through_issue_endpoints(client, world):
    r = client.get(f"{base(world['pid'])}/issues/{world['round'].id}", headers=h("alice"))
    assert r.status_code == 404


def test_openapi_declares_typed_models_for_tria(client):
    spec = client.get("/openapi.json").json()
    schemas = spec["components"]["schemas"]
    assert {"EvidenceInput", "EvidenceLink", "JudgmentInput", "IssueOut", "Judgment"} <= set(schemas)
    assert "verdict" in schemas["IssueOut"]["properties"]  # 讀取時推算的欄位有型別
    assert "verdict" not in schemas["Issue"]["properties"]  # 儲存的 Issue 沒有 verdict
    judge_op = spec["paths"]["/api/v1/projects/{project_id}/issues/{issue_id}/judgments"]["post"]
    assert judge_op["requestBody"]["content"]["application/json"]["schema"]["$ref"].endswith(
        "/JudgmentInput"
    )
    assert "201" in judge_op["responses"] and "200" in judge_op["responses"]


def test_missing_link_fields_use_the_unified_error_format(client, world):
    r = client.post(
        f"{base(world['pid'])}/issues/{world['issues'][0].id}/evidence-links",
        headers=h("alice"), json={},
    )
    assert r.status_code == 422
    assert r.json()["error"]["param"] == ["evidence_ref", "expected_prev_version"]


def test_question_or_task_ref_must_be_a_test_plan(client, world):
    """D9（架構師 T43）：demo 的研究問題或任務只能指向 TestPlan，不能是問題、證據、輪次。"""
    for wrong in (world["issues"][0], world["round"], world["prototype"]):
        r = client.post(
            f"{base(world['pid'])}/evidence", headers=h("alice", f"q-{wrong.id}"),
            json=evidence_body(world, question_or_task_ref=ref(wrong)),
        )
        assert r.status_code == 422 and r.json()["error"]["code"] == "reference_not_found"
    ok = client.post(
        f"{base(world['pid'])}/evidence", headers=h("alice", "q-ok"), json=evidence_body(world)
    )
    assert ok.status_code == 201


def test_question_or_task_ref_may_also_be_a_kickoff_setup(client, env, world):
    """0→1：研究問題在研究設定裡（KickoffSetup）；其他種類仍然不行。"""
    from insightdock.core.contracts import KickoffSetup

    setup, _ = env.core.objects.create_v1(
        "alice", KickoffSetup, world["pid"], "kick", segment="家屬", problem="佔線",
        computed={
            "gaps": ["alternatives", "need_hypotheses", "business_hypotheses", "method", "decision_criteria"]
        },
    )
    ok = client.post(
        f"{base(world['pid'])}/evidence", headers=h("alice", "q-kick"),
        json=evidence_body(world, question_or_task_ref=ref(setup)),
    )
    assert ok.status_code == 201
    bad = client.post(
        f"{base(world['pid'])}/evidence", headers=h("alice", "q-issue"),
        json=evidence_body(world, question_or_task_ref=ref(world["issues"][0])),
    )
    assert bad.status_code == 422 and bad.json()["error"]["code"] == "reference_not_found"
