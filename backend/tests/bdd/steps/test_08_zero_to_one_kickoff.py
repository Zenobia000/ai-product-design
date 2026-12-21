"""08-zero-to-one-kickoff.feature：KICK-1 綁定「登錄構想與研究設定」。

另綁「材料不足時存草稿並標示缺口」：缺口與草稿是研究設定儲存的一部分（FR-KICK-08、09，
SRS 排在 KICK-3），專案狀態規則要靠它才完整，所以一併綁定。
未綁：「加入具來源的資料」（KICK-2，尚未實作）。
"""

from datetime import UTC, datetime

import pytest
from pytest_bdd import given, scenario, then, when

from insightdock.core.contracts import ProjectPath, ProjectStatus
from insightdock.modules.kick.service import KickService, SetupInput

FEATURE = "08-zero-to-one-kickoff.feature"


@scenario(FEATURE, "登錄構想與研究設定")
def test_register_idea_and_research_setup():
    pass


@scenario(FEATURE, "材料不足時存草稿並標示缺口")
def test_draft_with_gaps_when_material_is_short():
    pass


@pytest.fixture
def kick(env):
    clock = lambda: datetime(2026, 12, 21, 12, 0, tzinfo=UTC)  # noqa: E731
    return KickService(env.core.objects, env.core.access, env.core.projects, clock)


@given("專案尚無原型")
def _no_prototype(ctx):
    ctx["prototypes"] = []  # 新專案天然沒有原型版本


@when("研究員登錄客群、問題、現有替代方案、需求與商業假設、研究方法與判定條件")
def _register(kick, ctx):
    ctx["setup"] = SetupInput(
        segment="社區長者的家屬", problem="每週替長輩打電話預約共餐，常佔線",
        alternatives=["電話預約", "LINE 群組聯絡", "直接到現場排隊"],
        need_hypotheses=["家屬願意線上替長者預約共餐"],
        business_hypotheses=["據點願意接受線上代訂以減少電話量"],
        method="訪談 6 位家屬與 2 位據點人員", decision_criteria="至少 4 位家屬願意改用線上預約",
    )
    ctx["view"], _ = kick.create_project("alice", "社區共餐預約", ctx["setup"], True, "kick-1")


@then("0→1 專案被建立")
def _created(env, ctx):
    project = ctx["view"].project
    assert project.path == ProjectPath.zero_to_one and project.status == ProjectStatus.ready
    listed = env.core.projects.list_projects("alice", ProjectPath.zero_to_one)
    assert project.id in {p.id for p in listed}  # 可由專案清單查到
    setup = ctx["view"].setup
    s = ctx["setup"]
    assert (setup.segment, setup.problem) == (s.segment, s.problem)
    assert setup.alternatives == s.alternatives
    assert setup.need_hypotheses == s.need_hypotheses  # 兩類假設分開保存
    assert setup.business_hypotheses == s.business_hypotheses
    assert (setup.method, setup.decision_criteria) == (s.method, s.decision_criteria)
    assert setup.gaps == []


@given("研究員只有客群與問題")
def _only_segment_and_problem(ctx):
    ctx["setup"] = SetupInput(segment="社區長者的家屬", problem="每週替長輩打電話預約共餐，常佔線")


@when("研究員儲存")
def _save(kick, ctx):
    ctx["view"], _ = kick.create_project("alice", "社區共餐預約", ctx["setup"], False, "kick-2")


@then("專案以草稿保存")
def _saved_as_draft(ctx):
    assert ctx["view"].project.status == ProjectStatus.draft


@then("缺少的資料被標記為「資料缺口」")
def _gaps_marked(ctx):
    assert ctx["view"].setup.gaps == [
        "alternatives", "need_hypotheses", "business_hypotheses", "method", "decision_criteria"
    ]
