"""06-deliverables-export.feature：DLVR-1 綁定「產生可編輯的交付草稿」。

匯出決策報告 Markdown（FR-DLVR-05、06）在 integration 驗（「匯出 Markdown 與 CSV」的 PRD 與 CSV 段屬 DLVR-2、DLVR-4，
該 Scenario 要到那時才算跑完）；CORE-1 的 test_06_deliverables_export.py 綁了「未授權者不可匯出證據索引」。
Background 的 Given 在這個檔案另外實作（pytest-bdd 的步驟以檔案為範圍）。
"""

import pytest
from pytest_bdd import given, scenario, then, when

from insightdock.core.contracts import DocType

from ...dlvr_support import make_dlvr_world

FEATURE = "06-deliverables-export.feature"


@scenario(FEATURE, "產生可編輯的交付草稿")
def test_produce_editable_delivery_drafts():
    pass


@pytest.fixture
def world(env, two_projects):
    return make_dlvr_world(env)


@given("已有採用決策與其證據")
def _adoption_and_evidence(world, ctx):
    assert world.adoption.outcome == "adopt" and world.adoption.evidence_ids
    ctx["world"] = world


@when("PM 要求產生交付物")
def _request(env, ctx):
    world = ctx["world"]
    env.model.queue_response(world.model_output())
    ctx["started"], _ = world.start("bob")  # PM 要求
    world.run_worker()
    ctx["view"] = world.service.get_delivery("bob", world.pid, ctx["started"].run.run_id)


@then("系統產生主管摘要、決策報告與需求草稿")
def _three_drafts(ctx):
    view = ctx["view"]
    assert view.run.status.value == "DONE"
    assert {d.deliverable.doc_type for d in view.drafts} == set(DocType)
    assert view.missing_types == []
    for d in view.drafts:  # 都是 AI 草擬、未審核
        assert d.deliverable.origin.value == "ai_draft"
        assert d.deliverable.review_status.value == "unreviewed"
    requirements = next(d for d in view.drafts if d.deliverable.doc_type == DocType.requirements)
    assert requirements.deliverable.requirements  # 至少一個需求項目
    assert all(r.issue_ref.id for r in requirements.deliverable.requirements)


@then("PM 可編輯這些草稿")
def _editable(ctx):
    world = ctx["world"]
    for d in ctx["view"].drafts:
        edited = world.service.edit(
            "bob", world.pid, d.deliverable.id, d.deliverable.version,
            body=d.deliverable.body + "\n- PM 補充",
        )
        assert edited.deliverable.version == 2 and "PM 補充" in edited.deliverable.body
        assert edited.deliverable.origin.value == "ai_draft"  # 編輯不改 origin
        assert edited.deliverable.review_status.value == "unreviewed"
        original = world.service.get_draft("bob", world.pid, d.deliverable.id, 1)
        assert original.deliverable.body == d.deliverable.body  # 原產出版本仍可查
