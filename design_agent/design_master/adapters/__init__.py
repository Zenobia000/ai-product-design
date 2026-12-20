"""Port 的具體實作。核心程式不得 import 本套件；只有 `design_master.bootstrap` 依設定以字串路徑動態載入。

- temporary/：暫時資料夾交換（可整個刪除）
- review/：人工暫代管理大師審核
- formal/：正式 Agent 介面的佔位（尚未就緒時明確回報）
- disabled.py：停用模式
- llm/：LLM Provider
"""
