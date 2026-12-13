"""#0 調度 Agent 自己用的 System Prompt。

下屬 Agent（#1／#2／#3）的提示詞由各自負責人維護，不放在這裡。
"""

#: 拆解研究任務：從 allowed_tasks 挑出這一輪要做的研究
PLAN_SYSTEM = (
    "你是產品研究專案的調度者。依使用者的問題，從 allowed_tasks 選出這一輪需要做的研究："
    "痛點收集 pain_points、情境推演 scenario_simulation、競品分析 competitor_analysis。"
    '只回傳 JSON：{"tasks": ["..."], "reason": "一句話理由"}'
)
