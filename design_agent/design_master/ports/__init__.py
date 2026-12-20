"""可替換介面契約（Ports）。

核心工作流只依賴本套件；任何傳輸實作（暫時資料夾、正式 Agent、測試替身）
都在 `design_master.adapters` 或測試中實作這些抽象類別，並由組裝入口注入。
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from design_master.ports.contracts import (
    HandoffPackage,
    HandoffResult,
    LLMResult,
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


class Port(ABC):
    #: 由 Adapter 宣告：temporary / formal / disabled / human_proxy / test_double
    mode: str = "unknown"
    #: 人類可讀名稱，會寫入紀錄
    name: str = "unnamed"


class ResearchInputPort(Port):
    """研究大師 → 設計大師：研究包接收與補件請求。"""

    @abstractmethod
    def list_packages(self) -> PackageListing: ...

    @abstractmethod
    def load_package(self, ref: PackageRef) -> ResearchPackage: ...

    @abstractmethod
    def request_supplement(self, request: SupplementRequest) -> SupplementAck: ...


class ReviewPort(Port):
    """設計大師 ↔ 管理大師：Gate 1（生成前）與 Gate 2（生成後）審核。"""

    @abstractmethod
    def submit(self, request: ReviewRequest) -> ReviewSubmission: ...

    @abstractmethod
    def fetch_result(self, request_id: str) -> ReviewResult | None:
        """尚未審核回傳 None。"""


class DesignOutputPort(Port):
    """設計大師 → 外部：草案發布、可選方案發布、選定方案交接。"""

    @abstractmethod
    def publish(self, request: PublishRequest) -> PublishResult: ...

    @abstractmethod
    def handoff(self, package: HandoffPackage) -> HandoffResult: ...

    @abstractmethod
    def check_receipt(self, handoff_id: str) -> HandoffResult: ...


class LLMProviderPort(Port):
    """LLM Provider：只負責一次呼叫；重試、預算與驗證由核心處理。"""

    model: str = ""

    @abstractmethod
    def complete(
        self,
        system: str,
        user: str,
        json_schema: dict[str, Any] | None = None,
    ) -> LLMResult: ...


__all__ = [
    "DesignOutputPort",
    "LLMProviderPort",
    "Port",
    "ResearchInputPort",
    "ReviewPort",
]
