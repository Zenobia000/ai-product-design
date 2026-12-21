"""03-human-evidence-triage.feature：CORE-1 綁定「登錄可回查的真人證據」。"""

from pytest_bdd import given, scenario, then, when

from insightdock.core.contracts import PrototypeVersion

from ...support import make_human_evidence, make_issue, make_round

FEATURE = "03-human-evidence-triage.feature"


@scenario(FEATURE, "登錄可回查的真人證據")
def test_register_traceable_human_evidence():
    pass


@given("專案已有候選問題清單")
def _issues(env, two_projects, ctx):
    pid = two_projects["甲"]
    ctx.update(pid=pid, issue=make_issue(env, "alice", pid), round=make_round(env, "alice", pid))
    pv, _ = env.core.objects.create_v1(
        "alice", PrototypeVersion, pid, "pv", label="v1", url="https://demo.example/app"
    )
    ctx["prototype"] = pv


@given("研究員已確認參與者的同意或授權範圍")
def _consent(ctx):
    ctx["consent_confirmed"] = True


@when("研究員登錄一筆真人觀察")
def _register(env, ctx):
    ctx["evidence"] = make_human_evidence(
        env, "alice", ctx["pid"], key="ev", round_ref=ctx["round"],
        question_ref=ctx["issue"], prototype_version_ref=ctx["prototype"].ref,
    )


@then("該證據可回查研究問題或任務、測試輪次、同意或授權範圍與審核人")
def _traceable(env, ctx):
    ev = env.core.objects.get("bob", ctx["pid"], ctx["evidence"].id)  # 同專案他人也能回查
    assert env.core.objects.resolve("bob", ctx["pid"], ev.question_or_task_ref).ref == ctx["issue"]
    assert env.core.objects.resolve("bob", ctx["pid"], ev.round_ref).ref == ctx["round"]
    assert ev.consent_scope and ev.reviewer_id


@then("若有產品版本，證據記錄對應版本")
def _has_version(ctx):
    assert ctx["evidence"].prototype_version_ref == ctx["prototype"].ref
