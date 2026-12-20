"""設計大師（Design Master Agent）。

核心工作流只依賴 `design_master.ports` 定義的契約；具體傳輸方式由
`design_master.bootstrap` 依設定注入，核心程式不直接 import 任何 Adapter。
"""

__version__ = "0.1.0"
