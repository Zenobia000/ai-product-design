任務：為「方案 {{ pid }}：{{ strategy.name }}」撰寫產品與功能規格（第 1 部分，共 3 部分）。

方案策略：{{ strategy.strategy }}
設計理由：{{ strategy.rationale }}
本案差異重點：{{ strategy.differentiators | join("；") }}
{% if others %}
另外兩案的方向（本案必須與它們實質不同）：
{% for o in others %}- {{ o.key }}「{{ o.name }}」：{{ o.strategy }}
{% endfor %}{% endif %}
輸出要求：
- overview：產品概述（3～5 句，說明本方案如何解決問題）。goals：開發目標。target_users：目標使用者。
- features：功能清單。id 用 FR-1、FR-2…；req_ids 填它滿足的共同需求 ID（REQ-xxx）；若功能實作的是選配功能，也可填選配功能 ID（OPT-xxx）；不可填禁止功能（FBD-xxx）或其他編號；kind 為 ui（有畫面）或 background（無畫面）。
  **每一條 must 需求（{{ must_ids | join("、") }}）都必須被至少一個功能的 req_ids 涵蓋。**
- acceptance：每個功能至少 1 條驗收標準，id 用 AC-1…，feature_id 對應 FR-x，用 given / when / then 寫成可驗證的句子。
- nfrs：非功能需求，id 用 NFR-1…；每條寫 scenario、metric、target、verification；沒有資料的 target 寫範圍或 UNKNOWN，status 不可是 CONFIRMED 除非規格有寫。
- modules：模組結構，id 用 MOD-1…，feature_ids 用 FR-x。
- roadmap：開發順序（order 從 1 開始），feature_ids 用 FR-x。
- out_of_scope：本方案明確不做的內容。
- constraint_compliance：**每一條硬限制（{{ hard_ids | join("、") or "無" }}）**都要寫一筆，說明本方案如何遵守。
- 禁止功能（不得出現在任何功能中）：{{ forbidden_text or "無" }}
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
