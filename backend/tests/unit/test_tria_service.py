"""TRIA service 的人工把關：module:* 身分不得登錄證據或下判定（FR-TRIA-07）。"""

import pytest

from insightdock.core.contracts import ProjectMember, PrototypeVersion, Round
from insightdock.core.errors import PermissionDenied
from insightdock.modules.tria.seed import seed_candidate_issues
from insightdock.modules.tria.service import TriaService


def test_module_identity_cannot_judge_or_register(env, two_projects):
    pid = two_projects["甲"]
    env.repo.add_member(ProjectMember(project_id=pid, user_id="module:prec"))  # 即使在專案內
    pv, _ = env.core.objects.create_v1("alice", PrototypeVersion, pid, "pv", label="v", url="u")
    issue = seed_candidate_issues(env.core.objects, pid, pv.ref)[0]
    service = TriaService(env.core.objects, env.core.access)
    with pytest.raises(PermissionDenied):
        service.judge("module:prec", pid, issue.id, {"verdict": "insufficient", "reason": "x"}, "k")
    rnd, _ = env.core.objects.create_v1("alice", Round, pid, "r", round_no=1)
    with pytest.raises(PermissionDenied):
        service.register_evidence(
            "module:prec", pid,
            {"content": "c", "question_or_task_ref": issue.ref.model_dump(),
             "round_ref": rnd.ref.model_dump(), "consent_scope": "s", "reviewer_id": "r"},
            "k",
        )
    assert service.list_judgments("alice", pid, issue.id) == []  # 沒有任何判定被寫入


def test_seed_loader_is_idempotent_and_matches_bdd_examples(env, two_projects):
    pid = two_projects["甲"]
    pv, _ = env.core.objects.create_v1("alice", PrototypeVersion, pid, "pv", label="v", url="u")
    first = seed_candidate_issues(env.core.objects, pid, pv.ref)
    second = seed_candidate_issues(env.core.objects, pid, pv.ref)
    assert [i.title for i in first] == ["找不到入口", "文案誤解", "流程過長"]
    assert [i.id for i in first] == [i.id for i in second]
    assert all(i.origin.value == "ai_observation" and i.created_by == "module:prec" for i in first)
