"""DLVR 測試的共用場景：從 CMPR 的採用決策往下，加上跑一次 Worker 的小工具。"""

from __future__ import annotations

from dataclasses import dataclass, field

from insightdock.core.contracts import Decision, Evidence, TaskType
from insightdock.core.runs import Handler
from insightdock.modules.dlvr.context import DraftInputs
from insightdock.modules.dlvr.jobs import DeliverablesJob
from insightdock.modules.dlvr.service import DeliverableService

from .cmpr_support import CmprWorld, make_cmpr_world
from .conftest import Env

REASON = "複測完成比例 80%（4／5），超過 70%；初測 2／5"


@dataclass
class DlvrWorld:
    env: Env
    cmpr: CmprWorld
    adoption: Decision
    service: DeliverableService
    job: DeliverablesJob
    extra: dict = field(default_factory=dict)

    @property
    def pid(self) -> str:
        return self.cmpr.pid

    @property
    def handlers(self) -> dict[TaskType, Handler]:
        return {TaskType.generate_deliverables: self.job}

    def run_worker(self):
        return self.env.core.runs.execute_next(self.handlers)

    def start(self, user: str = "alice"):
        return self.service.start(user, self.pid, self.adoption.ref)

    def inputs(self) -> DraftInputs:
        return self.service._plan("alice", self.pid, self.adoption.ref)  # noqa: SLF001

    def live_evidence(self) -> list[Evidence]:
        return self.inputs().live_evidence

    def round_evidence_id(self) -> str:
        """採用決策引用、但不是問題自己證據的一筆（複測輪的真人證據）。撤回它不會碰到 Judgment。"""
        inputs = self.inputs()
        own = {r.id for r in inputs.issue.evidence_ids}
        return next(r.id for r in inputs.adoption.evidence_ids if r.id not in own)

    def model_output(self, cite: str | None = None, **over) -> dict:
        """依目前的輸入組一份合格的模型輸出（引用的證據 ID 取自輸入；`cite` 指定報告額外引用的證據）。"""
        inputs = self.inputs()
        issue_ev = [r.id for r in inputs.issue.evidence_ids]
        first = issue_ev[0]
        extra = f"\n- 複測觀察：受測者在第 3 輪的觀察 [ev:{cite}]" if cite else ""
        out = {
            "exec_summary": (
                "## 主管摘要\n- 決定：採用改版後的新版本。\n"
                f"- 關鍵發現：舊版受測者在首頁找了 30 秒才看到入口 [ev:{first}]。\n"
                "- 尚待驗證：上線後的實際成效。"
            ),
            "decision_report": (
                "## 決策報告\n- 結果：採用（依決策理由：複測 4／5，初測 2／5）。\n"
                f"- 依據：受測者在首頁找了 30 秒才看到入口 [ev:{first}]。\n"
                f"- 限制：樣本數小（5 位），仍待上線後驗證。{extra}"
            ),
            "requirements_body": f"## 需求草稿\n1. 讓使用者在首頁就能找到入口 [ev:{first}]",
            "requirements": [{"issue_id": inputs.issue.id, "evidence_ids": [first]}],
        }
        out.update(over)
        return out


def make_dlvr_world(env: Env, *, outcome: str = "adopt") -> DlvrWorld:
    """alice＝設計師／研究員，bob＝PM。`outcome` 不是 adopt 時，用來驗只有採用能產生。"""
    cmpr = make_cmpr_world(env)
    comparison, _ = cmpr.cmpr.compare("alice", cmpr.pid, cmpr.draft(), "cmp")
    decided = cmpr.cmpr.decide(
        "bob", cmpr.pid, comparison.comparison.id, outcome, REASON, idempotency_key="adopt"
    )
    assert decided.decision is not None
    core = env.core
    # make_supported_issue 直接用 core 建證據，usable 預設 False；走 TRIA 登錄的證據才會算出 usable。
    # 這裡補成可用（系統欄位只能走 computed），免得模型看不到問題自己的證據。
    proposal = cmpr.extra["proposal"].proposal
    for ref in proposal.evidence_ids:
        ev = core.objects.get("alice", cmpr.pid, ref.id)
        if not ev.usable:
            core.objects.new_version("alice", cmpr.pid, ev.id, ev.version, computed={"usable": True})
    return DlvrWorld(
        env=env, cmpr=cmpr, adoption=decided.decision,
        service=DeliverableService(core.objects, core.access, core.runs, core.decisions, core.exports),
        job=DeliverablesJob(core.objects, core.gateway),
    )
