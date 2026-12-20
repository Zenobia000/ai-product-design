"""停用模式 Adapter：不存取任何外部位置，只回報「未配置」。"""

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

REASON = "此端點已停用（設定為 disabled）"


class DisabledResearchInput(ResearchInputPort):
    mode = "disabled"
    name = "研究輸入（停用）"

    def list_packages(self) -> PackageListing:
        return PackageListing(status="not_configured", problems=[REASON])

    def load_package(self, ref: PackageRef) -> ResearchPackage:
        raise PortUnavailable("research_input", self.mode, REASON)

    def request_supplement(self, request: SupplementRequest) -> SupplementAck:
        return SupplementAck(request_id=request.request_id, status="not_configured", detail=REASON)


class DisabledReview(ReviewPort):
    mode = "disabled"
    name = "管理審核（停用）"

    def submit(self, request: ReviewRequest) -> ReviewSubmission:
        return ReviewSubmission(request_id=request.request_id, status="not_configured", detail=REASON)

    def fetch_result(self, request_id: str) -> ReviewResult | None:
        raise PortUnavailable("review", self.mode, REASON)


class DisabledOutput(DesignOutputPort):
    mode = "disabled"
    name = "設計輸出（停用）"

    def publish(self, request: PublishRequest) -> PublishResult:
        return PublishResult(status="not_configured", detail=REASON)

    def handoff(self, package: HandoffPackage) -> HandoffResult:
        raise PortUnavailable("design_output", self.mode, REASON)

    def check_receipt(self, handoff_id: str) -> HandoffResult:
        raise PortUnavailable("design_output", self.mode, REASON)
