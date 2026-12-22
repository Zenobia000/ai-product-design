"""領域錯誤。code 對應 docs/06_api/CORE-interface-draft.md §4.2。"""

from __future__ import annotations


class DomainError(Exception):
    code = "internal_server_error"
    error_type = "internal_error"
    http_status = 500

    def __init__(self, message: str, param: list[str] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.param = param or []


class ValidationFailed(DomainError):
    code, error_type, http_status = "validation_failed", "invalid_request_error", 422


class PermissionDenied(DomainError):
    code, error_type, http_status = "permission_denied", "permission_error", 403


class NotFound(DomainError):
    """他案物件與不存在的物件回應相同，不洩漏存在與否（暫定，CORE §4.1）。"""

    code, error_type, http_status = "not_found", "not_found_error", 404


class ReferenceNotFound(DomainError):
    code, error_type, http_status = "reference_not_found", "invalid_request_error", 422


class VersionConflict(DomainError):
    code, error_type, http_status = "version_conflict", "state_error", 409


class StaleVersion(DomainError):
    code, error_type, http_status = "stale_version", "state_error", 409


class InvalidState(DomainError):
    code, error_type, http_status = "invalid_state", "state_error", 409


class BudgetExhausted(InvalidState):
    """案預算已達，新增計費的模型呼叫被擋（FR-CORE-13）。run 轉 BLOCKED_BUDGET；人工流程不受影響。"""


class ExportBlocked(InvalidState):
    """匯出涉及已撤回的證據或待複核的結論（FR-CORE-15 (b)）；param 列出受影響的引用。"""

    code = "export_blocked_pending_review"


class LocalModelUnavailable(DomainError):
    code, error_type, http_status = "local_model_unavailable", "state_error", 503


class AuthenticationFailed(DomainError):
    code, error_type, http_status = "authentication_failed", "authentication_error", 401
