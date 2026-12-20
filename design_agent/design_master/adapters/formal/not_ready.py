"""正式模式佔位 Adapter：正式 Agent 尚未就緒時明確回報，不讀取任何暫時資料夾、不捏造資料。

日後以真正的實作取代本模組中的類別（或在設定中指向新類別）即可。
"""

from __future__ import annotations

from design_master.core.errors import PortUnavailable
from design_master.ports import DesignOutputPort, ResearchInputPort, ReviewPort
from design_master.ports.contracts import (
    HandoffPackage,
    HandoffResult,
    PackageListing,
    PackageRef,
    PublishRequest,
    PublishResult,
    ResearchPackage,
    ReviewRequest,
    ReviewResult,
    ReviewSubmission,
    SupplementAck,
    SupplementRequest,
)

REASON = "正式 Agent 介面尚未實作／未就緒"


class FormalResearchInputNotReady(ResearchInputPort):
    mode = "formal"
    name = "研究大師（正式，未就緒）"

    def list_packages(self) -> PackageListing:
        return PackageListing(status="not_configured", problems=[f"研究大師：{REASON}"])

    def load_package(self, ref: PackageRef) -> ResearchPackage:
        raise PortUnavailable("research_input", self.mode, REASON)

    def request_supplement(self, request: SupplementRequest) -> SupplementAck:
        return SupplementAck(request_id=request.request_id, status="not_configured", detail=f"研究大師：{REASON}")


class FormalReviewNotReady(ReviewPort):
    mode = "formal"
    name = "管理大師（正式，未就緒）"

    def submit(self, request: ReviewRequest) -> ReviewSubmission:
        return ReviewSubmission(request_id=request.request_id, status="not_configured", detail=f"管理大師：{REASON}")

    def fetch_result(self, request_id: str) -> ReviewResult | None:
        raise PortUnavailable("review", self.mode, REASON)


class FormalOutputNotReady(DesignOutputPort):
    mode = "formal"
    name = "開發大師（正式，未就緒）"

    def publish(self, request: PublishRequest) -> PublishResult:
        return PublishResult(status="not_configured", detail=f"正式輸出端：{REASON}")

    def handoff(self, package: HandoffPackage) -> HandoffResult:
        raise PortUnavailable("design_output", self.mode, f"開發大師：{REASON}")

    def check_receipt(self, handoff_id: str) -> HandoffResult:
        raise PortUnavailable("design_output", self.mode, f"開發大師：{REASON}")
