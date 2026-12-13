"""#0 調度 Agent 的例外。

API 層（app/routers/orchestrator.py）的對應：RunNotFound → 404、RunConflict → 409、InvalidSubmission → 422。
"""
from .schemas import FailureKind

class AgentTaskError(Exception):
    """派工失敗。流程會停在這一步，等研究員重試或人工處理。"""

    def __init__(self, kind: FailureKind, reason: str, *, retryable: bool = True):
        super().__init__(reason)
        self.kind, self.reason, self.retryable = kind, reason, retryable

class LocalModelUnavailable(RuntimeError):
    """機敏資料只能送地端，但地端模型沒設定或連不上。

    串接大語言模型後改回繼承 llm 的 LLMError（目前尚未串接，見 README）。
    """

class RunNotFound(Exception):
    """找不到研究任務，或不是這位使用者的任務（404）。"""

class RunConflict(Exception):
    """目前的狀態不允許這個動作（409）。"""

class InvalidSubmission(Exception):
    """送出的內容和目前的流程對不上（422）。"""
