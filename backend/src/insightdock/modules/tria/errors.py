"""TRIA 專屬錯誤。CORE §4.2 目前沒有「缺真人證據」的錯誤碼（TRIA 草案 D3），先放在這裡。"""

from insightdock.core.errors import DomainError


class HumanEvidenceRequired(DomainError):
    """判「支持」但沒有可回查的真人觀察（FR-TRIA-09，SRS 狀態 BLOCKED）：不寫入判定。"""

    code, error_type, http_status = "human_evidence_required", "state_error", 409
