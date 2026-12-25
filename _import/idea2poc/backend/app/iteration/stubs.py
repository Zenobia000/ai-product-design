"""改版的固定假資料。C 線接上真的資料後，整檔刪除。"""
from __future__ import annotations

from ..testing.schemas import Job, Upstream
from ..testing.stubs import AT, STALE
from .schemas import ClosingPrd, Comparison, PrdRequirement, PrdSection, Proposal, ProposalSet, ProposedChange, Revision

PROPOSAL_STATES = ("none", "generating", "ready", "not_editable")
PRD_STATES = ("none", "generating", "ready", "stale")


def proposals(state: str = "ready") -> ProposalSet:
    if state in ("none", "generating"):
        return ProposalSet(status="none", version=0, job=Job(status="running" if state == "generating" else "idle"))
    base = dict(status="ready", version=1, run_id="run_demo-completed", base_version=1, selectable_base_versions=[1],
                based_on=[Upstream(kind="run", ref="run_demo-completed")])
    if state == "not_editable":              # 方案照常顯示，使用者可以自己改完再上傳
        base |= dict(editable=False, reason_code="bundled_output", reason="你上傳的是編譯後的檔案，AI 不能直接改。可以依方案自行修改後重新上傳。")
    issue = ["iss_demo-1"]
    return ProposalSet(**base, proposals=[
        Proposal(id="prp_demo-a", label="A", title="首頁直接放預約按鈕", summary="在首頁最上方加一個入口",
                 changes=[ProposedChange(text="首頁上方新增「預約座位」按鈕", issue_ids=issue)], expected_effect="不必猜入口在哪個選單", unverified=["按鈕放上方會不會擠掉公告"], tradeoff="首頁多一個按鈕"),
        Proposal(id="prp_demo-b", label="B", title="把選單名稱改清楚", summary="版面不動，只改文字",
                 changes=[ProposedChange(text="「空間服務」改為「座位與空間預約」", issue_ids=issue)], expected_effect="照選單找的人較容易找到", tradeoff="只看首頁的人仍可能錯過")])


def revisions(pid: str) -> list[Revision]:
    """六種狀態各一筆，讓前端把每種畫面都做出來。"""
    def rev(n: int, status: str, **kw) -> Revision:
        return Revision(id=f"rev_demo-{status.replace('_', '-')}", status=status, proposal_id="prp_demo-a", base_version=n, created_at=AT, **kw)
    shot = f"/api/projects/{pid}/testing/runs/run_demo-completed/evidence/evd_demo-1.png"
    return [
        rev(1, "completed", to_version=2, changes=[ProposedChange(text="首頁上方新增「預約座位」按鈕", issue_ids=["iss_demo-1"])], unverified=["還沒有真人測試"], acceptance_verdict="pass",
            comparisons=[Comparison(page="首頁", before_url=shot, after_url=shot)]),
        rev(2, "running", stage="editing"),
        rev(2, "needs_decision", checkpoint_id="cp_demo-mvp"),
        rev(2, "no_change", error={"code": "unsupported_capability", "message": "原型執行時不能連網，這項修改做不到"}),
        rev(2, "paused_budget", error={"code": "budget_exceeded", "message": "專案的花費到達上限，已暫停"}),
        rev(2, "failed", error={"code": "model_unavailable", "message": "重試後仍連不上 Claude"}),
    ]


def closing_prd(state: str = "ready") -> ClosingPrd:
    if state in ("none", "generating"):
        return ClosingPrd(status="none", version=0, job=Job(status="running" if state == "generating" else "idle"))
    stale = state == "stale"
    return ClosingPrd(status="ready", version=1, run_id="run_demo-completed", target_version=2, title="圖書館座位預約",
                      based_on=[Upstream(kind="run", ref="run_demo-completed"), Upstream(kind="prototype", ref="2")],
                      stale=stale, stale_reasons=[STALE.model_copy(update={"code": "project_reopened", "message": "專案重新打開了，下次結案會產生新版"})] if stale else [],
                      requirements=[PrdRequirement(id="REQ-1", text="首頁要能直接預約座位", source="ai_test", acceptance=["首頁看得到「預約座位」按鈕"], version=2,
                                                   run_id="run_demo-completed", evidence_ids=["evd_demo-2"])],
                      sections=[PrdSection(title="要解決的問題", body="第一次使用的人找不到預約座位的入口。"),
                                PrdSection(title="這一版做了什麼", body="首頁上方新增「預約座位」按鈕。"),
                                PrdSection(title="還沒驗證的事", body="內測使用 AI 模擬的人設，還沒有真人測試。")])
