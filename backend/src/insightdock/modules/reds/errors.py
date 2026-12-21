"""REDS 專屬錯誤。CORE §4.2 沒有「問題未判定為支持」的錯誤碼，先放在這裡。"""

from insightdock.core.errors import DomainError


class IssueNotSupported(DomainError):
    """只有判定為「支持」的問題能提交改版方案（FR-REDS-01）。message 說明目前的判定。"""

    code, error_type, http_status = "issue_not_supported", "state_error", 409
