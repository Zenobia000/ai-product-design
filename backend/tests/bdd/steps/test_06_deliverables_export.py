"""06-deliverables-export.feature：CORE-1 綁定「未授權者不可匯出證據索引」。

Background「已有採用決策與其證據」：Decision 契約屬 DLVR／DIRC，CORE-1 未建；
此步驟只建立證據，採用決策未建模（與本 Scenario 的斷言無關）。
"""

from pytest_bdd import given, scenario, then, when

from insightdock.core.errors import NotFound

from ...support import make_human_evidence, make_issue, make_round

FEATURE = "06-deliverables-export.feature"


@scenario(FEATURE, "未授權者不可匯出證據索引")
def test_unauthorized_user_cannot_export_evidence_index():
    pass


@given("已有採用決策與其證據")
def _evidence(env, two_projects, ctx):
    pid = two_projects["甲"]
    ctx.update(pid=pid, exports=[])
    make_human_evidence(
        env, "alice", pid, key="ev", round_ref=make_round(env, "alice", pid),
        question_ref=make_issue(env, "alice", pid),
    )


@given("使用者沒有證據匯出授權")
def _no_authorization(ctx):
    # demo 不分角色、沒有獨立的匯出授權開關（使用者 2026-12-21 決定）：
    # 「沒有授權」＝不是這個專案的成員，例如專案乙的 carol
    ctx["user"] = "carol"


@when("使用者要求匯出 CSV")
def _request_export(env, ctx):
    try:
        env.core.access.require_export(ctx["user"], ctx["pid"])
        ctx["exports"].append("evidence-index.csv")
    except NotFound as exc:
        ctx["error"] = exc


@then("匯出被拒絕")
def _denied(ctx):
    assert isinstance(ctx.get("error"), NotFound)  # 拒絕，且回應同「不存在」
    assert ctx["exports"] == []  # 沒有檔案產生


def test_every_project_member_passes_the_export_gate(env, two_projects):
    for user in ("alice", "bob"):
        env.core.access.require_export(user, two_projects["甲"])
