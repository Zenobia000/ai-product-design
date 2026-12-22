"""核心錯誤類型。"""

from __future__ import annotations


class DesignMasterError(Exception):
    """設計大師一般錯誤。"""


class PortUnavailable(DesignMasterError):
    """某個 Port 未配置、已停用或正式端點尚未就緒。

    核心收到此錯誤時必須等待或回報，不得改用其他端點、捏造資料或跳過審核。
    """

    def __init__(self, port: str, mode: str, reason: str) -> None:
        self.port = port
        self.mode = mode
        self.reason = reason
        super().__init__(f"[{port}] 模式 {mode}：{reason}")


class IllegalTransition(DesignMasterError):
    """非法狀態轉換。"""


class LLMError(DesignMasterError):
    """LLM 呼叫或輸出錯誤（技術性）。"""


class BudgetExceeded(LLMError):
    """超過 Token 預算。"""


class GenerationFailed(DesignMasterError):
    """三方案生成在重試／修正上限內仍不合格。"""

    def __init__(self, message: str, issues: list[str] | None = None) -> None:
        self.issues = issues or []
        super().__init__(message)


class GateViolation(DesignMasterError):
    """試圖越過審核閘門（例如 Gate 1 未通過就生成）。"""


class ConfirmationRequired(DesignMasterError):
    """缺二次確認（docs CORE confirmation_required）。訊息附確認摘要與確認碼。"""

    code = "confirmation_required"


class ConfirmationMismatch(DesignMasterError):
    """二次確認碼與重算結果不符：確認後內容又變了（docs CORE confirmation_mismatch）。"""

    code = "confirmation_mismatch"
