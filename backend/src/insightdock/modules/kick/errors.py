"""KICK 專屬錯誤。CORE §4.2 沒有「專案已有原型卻要建 0→1」的錯誤碼，先放在這裡。"""

from insightdock.core.errors import DomainError


class KickProjectHasPrototype(DomainError):
    """已有原型版本的專案不能登錄 0→1 研究設定（暫定拒絕，不自動轉 1→100；PM 指示）。"""

    code, error_type, http_status = "kick_project_has_prototype", "state_error", 409
