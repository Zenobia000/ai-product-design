任務：從下列研究大師提供的文件片段，抽取產品設計需要的結構化資訊。這是資料整理，不是創作。

規則：
- 只抽取片段中**明確寫到**或可直接推論的內容；沒寫到的欄位留空陣列，不要補。
- 每一項都要填 source_ids，只能使用：{{ source_id }}。
- status：文件明確陳述 → CONFIRMED；由文件內容推論 → INFERRED；文件中互相矛盾 → CONFLICT；文件指出待確認 → UNKNOWN。
- business_requirements 的 priority：文件標示 P0／必要／MVP → must；P1／次要 → should；其他 → could。
- features.forbidden：文件明確說「不做」「範圍外」「禁止」的功能，keywords 填 1～4 個可用來比對的關鍵詞。
- constraints.category 只能是 technical / budget / deadline / platform / legal / other；hard 表示是否為不可違反的硬限制。
- glossary：文件中的專有名詞，english 填英文原文（若有）。
- 描述要簡潔，一項一句，不要整段照抄。

文件：{{ title }}（{{ kind }}），片段 {{ part }}/{{ parts }}

<research_data>
{{ text }}
</research_data>
