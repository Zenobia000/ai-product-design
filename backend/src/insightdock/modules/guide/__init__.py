"""GUIDE：AI 管家與階段軌（docs/06_api/GUIDE-api-draft.md、ADR-010）。

GUIDE 是最下游的模組：可以讀其他模組產生的物件，其他模組、core、platform 都不得依賴它
（pyproject 的 import-linter 規則）。AI 唯一的寫入能力是產生建議；套用由人按、由擁有模組寫。
"""
