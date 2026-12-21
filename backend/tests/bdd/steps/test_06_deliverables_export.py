"""06-deliverables-export.feature：CORE-1 綁定「未授權者不可匯出證據索引」。

Background「已有採用決策與其證據」：Decision 契約屬 DLVR／DIRC，CORE-1 未建；
此步驟只建立證據，採用決策未建模（與本 Scenario 的斷言無關）。
"""

import pytest
from pytest_bdd import given, scenario, then, when

from insightdock.core.errors import PermissionDenied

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
    ctx["user"] = "bob"  # 專案甲成員，但 can_export_evidence=False


@when("使用者要求匯出 CSV")
def _request_export(env, ctx):
    try:
        env.core.access.require_export(ctx["user"], ctx["pid"])
        ctx["exports"].append("evidence-index.csv")
    except PermissionDenied as exc:
        ctx["error"] = exc


@then("匯出被拒絕")
def _denied(ctx):
    assert isinstance(ctx.get("error"), PermissionDenied)
    assert ctx["exports"] == []  # 沒有檔案產生


def test_authorized_user_passes_the_gate(env, two_projects):
    env.core.access.require_export("alice", two_projects["甲"])


def test_non_member_with_export_authorization_elsewhere_is_still_rejected(env, two_projects):
    from insightdock.core.errors import NotFound

    with pytest.raises(NotFound):
        env.core.access.require_export("carol", two_projects["甲"])
