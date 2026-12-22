任務：依選定的「方案 {{ pid }}：{{ pname }}」產出一個可在瀏覽器操作的**單檔 HTML 互動原型**，以 JSON 輸出：{{ schema_hint }}

硬性規則（程式會逐條檢查，不過就退回）：
- H1：完整 HTML 文件；下列每個畫面都要有一個元素帶 data-screen="畫面 ID"：{% for s in screens %}{{ s.id }}（{{ s.name }}）{% if not loop.last %}、{% endif %}{% endfor %}
- H2：hotspots 裡每個可點處，HTML 都要有元素帶 data-hotspot="可點處 ID" 與 data-goes-to="目的畫面 ID"，目的畫面必須是上面的畫面之一；點了要切換到該畫面。
- H3：不得載入任何外部資源：不得出現 http:// 或 https:// 的 src／href、fetch、XMLHttpRequest、WebSocket、<form action>、eval。CSS、JS、圖片（data: URI）都內嵌。
- H4：頁面上要有可見的「示範資料」字樣，並標示「AI 產生的原型（示範資料）」。
- 畫面文字一律是示範資料，不得放入真人研究原文。

本方案的畫面設計（版面、元件、狀態、Token、流程）：
<ux>
{{ ux_json }}
</ux>
{% if instructions %}
設計師的修改指示：
{% for i in instructions %}- {{ i }}
{% endfor %}{% endif %}{% if previous_html %}
上一版 HTML（依指示修改，其他部分保持一致）：
<html_prev>
{{ previous_html }}
</html_prev>
{% endif %}{% if feedback %}
上一次輸出未通過檢查，必須全部修正：
{% for i in feedback %}- {{ i }}
{% endfor %}{% endif %}
