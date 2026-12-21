"""PREC 專屬錯誤。CORE §4.2 沒有這些碼，先放在這裡。"""

from insightdock.core.errors import DomainError


class ModelOutputInvalid(DomainError):
    """模型輸出不是合法 JSON 或不符 schema：整份視同 ERROR（顯示原因，可重試或改人工），不改走其他模型路徑。"""

    code, error_type, http_status = "model_output_invalid", "state_error", 502
