任務：為「方案 {{ pid }}：{{ strategy.name }}」設計 UI/UX、外觀與操作流程（第 2 部分，共 3 部分）。

方案策略：{{ strategy.strategy }}

本方案的功能（只能引用這些 ID）：
{% for f in features %}- {{ f.id }}｜{{ f.title }}（{{ f.kind }}）
{% endfor %}
輸出要求：
- screens：主要介面。id 用 UI-1…。feature_ids 填此畫面實現的功能 ID；**每個 kind=ui 的功能都必須出現在至少一個畫面。**
  - component_ids：此畫面使用的元件 ID（CMP-x）。
  - layout：線框圖區塊，以 12 欄網格表示：x（0～11）、y（列，從 0 起）、w（寬，欄數）、h（高，列數），name 寫區塊名稱，component_ids 寫區塊內元件；區塊不可超出 12 欄。
  - states：至少包含 default、loading、empty、error 四種狀態的畫面表現說明（可再加 success 等）。
  - viewport：例如 desktop 1440x900 或 mobile 390x844。
- components：元件。id 用 CMP-1…；寫 type、description、states（例如 default/hover/disabled/error）、interactions、使用的 tokens 名稱。
- design_tokens：colors（名稱 → 6 位十六進位色碼 #RRGGBB，例如 #2F5DA8；不要用 rgb()、色名或漸層，至少包含 primary、background、text）、typography（名稱 → 字體/大小/字重）、spacing、radius、shadow，以及 style_notes 說明外觀風格與理由。外觀要配合本方案的策略，不要套用通用配色。
- flows：主要使用者流程。id 用 FLOW-1…；feature_ids 用功能 ID；steps 的 id 用 S1、S2…，寫 actor、action、screen_id（UI-x，可空）、next（下一步的 step id，可多個表示分支）。
{% if instructions %}
必須處理的修正指示：
{% for i in instructions %}- {{ i }}
{% endfor %}{% endif %}{% if previous %}
上一版內容（依指示修改，未被要求修改的部分保持一致）：
<proposal>
{{ previous }}
</proposal>
{% endif %}
