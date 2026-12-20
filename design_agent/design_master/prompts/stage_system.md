任務：為「方案 {{ pid }}：{{ strategy.name }}」撰寫系統、資料、技術、風險與估算（第 3 部分，共 3 部分）。

方案策略：{{ strategy.strategy }}

本方案的功能：
{% for f in features %}- {{ f.id }}｜{{ f.title }}
{% endfor %}
本方案的畫面：{{ screens | join("、") }}

輸出要求：
- architecture：summary（架構概述）、components（系統元件：name、responsibility、technology、status）、data_flows（資料流，每項一句，例如「瀏覽器 → API Gateway → 研究服務：上傳逐字稿」）。
- data_entities：資料實體，id 用 DATA-1…，fields（name、type、required、description），feature_ids 用功能 ID。
- tech_stack：初步技術選擇（area、choice、reason、status）。技術選擇是建議，status 用 PROPOSED，除非規格明確指定。
- risks：風險，id 用 RISK-1…，寫 likelihood（low/medium/high）、impact、mitigation、status。
- estimates：cost_range、duration_range、team、basis。**沒有預算／工期資料就寫範圍並把 status 設為 INFERRED 或 UNKNOWN，不得寫成 CONFIRMED 或虛構精確數字。**
- decisions：關鍵設計決策，id 用 DEC-1…，寫 decision、reason、alternatives、req_ids（REQ-xxx）。
- 必須遵守硬限制：{{ hard_text or "無" }}
{% if instructions %}
必須處理的修正指示：
{% for i in instructions %}- {{ i }}
{% endfor %}{% endif %}{% if previous %}
上一版內容（依指示修改，未被要求修改的部分保持一致）：
<proposal>
{{ previous }}
</proposal>
{% endif %}
<spec>
{{ spec_text }}
</spec>
