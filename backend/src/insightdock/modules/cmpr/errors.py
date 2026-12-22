"""CMPR 專屬錯誤。CORE §4.2 沒有「複測版本尚未核可」的錯誤碼，先放在這裡。"""

from insightdock.core.errors import DomainError


class RetestVersionNotApproved(DomainError):
    """複測輪使用的原型版本不是 PM 核可的可複測版本（FR-REDS-03：核可前不可進入複測）。"""

    code, error_type, http_status = "retest_version_not_approved", "state_error", 409
