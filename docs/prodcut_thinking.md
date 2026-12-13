
# **InsightDock｜AI 產品領航員：BRD 與系統架構評估**

## **1. Executive Summary｜產品整體判定**

**這個專案不應定位成多 Agent 使用者研究平台，而應定位成 AI 驅動的產品研究與決策驗證平台（AI-powered Product Discovery & Validation Platform）。**

兩者最大的差別是：前者在賣技術能力，後者在解決企業的產品決策成本。

依據你提供的兩張架構圖及《領航員競品調研》，目前產品試圖將市場研究、需求探索、原型測試、真人訪談、介面改版及 PRD 交付串成完整流程。

領航員競品調研.pdf

我對目前規劃的初步評估如下：

| 評估維度   | 判定     | 說明                                 |
| ---------- | -------- | ------------------------------------ |
| 市場需求   | 有潛力   | 產品研究與驗證存在時間及人力成本     |
| 產品定位   | 需要收斂 | 同時涵蓋太多使用情境                 |
| 市場差異化 | 尚待驗證 | 流程整合不等於競爭壁壘               |
| 商業模式   | 尚未明確 | 缺少付費客群與 ROI 定義              |
| 技術可行性 | 中高     | 多數底層技術已有成熟工具             |
| 系統架構   | 需要補強 | 缺少模組介面、資料契約及任務狀態管理 |
| MVP 範圍   | 過大     | 不宜第一階段就開發九個 Agent         |

**建議保留 0→100 作為長期產品願景，但第一階段聚焦於「從產品原型到經過真人驗證的改版決策」。**

## **2. BRD｜商業需求與市場痛點**

### **2.1 產品究竟在解決什麼問題？**

從企業的產品生命週期來看，現有流程最大的潛在問題並不是缺少 AI，而是研究、設計、驗證及開發之間存在大量資訊斷點。

傳統產品開發流程

InsightDock 的目標流程

### **2.2 商業需求定義**

以下為待客戶訪談驗證的市場痛點假設，而非已證實的市場調查結果。

| ID    | 市場痛點             | 商業需求                     | 預期價值           | 優先級 |
| ----- | -------------------- | ---------------------------- | ------------------ | ------ |
| BR-01 | 市場資料分散         | 自動蒐集並歸納需求證據       | 降低研究工時       | P1     |
| BR-02 | 產品需求依賴主觀判斷 | 建立可驗證的需求假設         | 降低錯誤開發風險   | P1     |
| BR-03 | 真人測試成本高       | AI 預檢與真人驗證分工        | 降低無效測試成本   | P0     |
| BR-04 | 訪談品質不一致       | 即時追問與觀察輔助           | 提升研究品質       | P1     |
| BR-05 | 研究結果難以轉成設計 | 自動產出有證據支持的改版方案 | 縮短設計迭代週期   | P0     |
| BR-06 | 研究與開發資訊斷層   | 產出可追溯的 PRD 與驗收條件  | 降低溝通與返工成本 | P0     |
| BR-07 | AI 結論難以信任      | 區分推測、觀察與真人驗證     | 提升決策可信度     | P0     |
| BR-08 | 訪談涉及個人資料     | 去識別化及資料權限管理       | 降低資料外洩風險   | P0     |

### **2.3 目標客群（ICP, Ideal Customer Profile）**

| 客群               | 需求強度假設 | 銷售門檻             | 建議     |
| ------------------ | ------------ | -------------------- | -------- |
| UI/UX 設計顧問公司 | 高           | 中低                 | 第一階段 |
| 軟體產品開發團隊   | 高           | 中                   | 第一階段 |
| 中小型 SaaS 新創   | 中高         | 低                   | 第一階段 |
| 大型企業產品部門   | 高           | 高                   | 第二階段 |
| 個人創業者         | 中           | 低，但客單價可能偏低 | 後續拓展 |

我會優先選擇 **UI/UX 設計顧問公司**。因為這類公司可能重複執行研究、測試、改版、結案流程，具有跨專案使用產品的機會，且研究工時直接影響專案毛利。但實際需求頻率與付費意願仍須驗證。

## **3. Competitive Analysis｜競品分析矩陣**

你原先只比較 UDE 和 Useberry，容易高估產品的差異化。附件 PDF 第 1 頁已經擴大到合成使用者、易用性測試、訪談、研究庫、輿情工具及原型工具等類別，方向是正確的。

領航員競品調研.pdf

但重新查核官網後，有兩個重要發現：

- **Uxia** 已經具備 AI 使用者、真人測試、AI 主持訪談、結果整合，以及合成使用者校準。

  [image](https://www.google.com/s2/favicons?domain=https://www.uxia.app\&sz=32)

  uxia.app
- **Dovetail** 已經具備 AI Agents、客戶證據追溯、PRD 生成，以及將需求交付至 Jira、Linear、Figma、Claude、Cursor 等工具。

  [image](https://www.google.com/s2/favicons?domain=https://dovetail.com\&sz=32)

  Dovetail+2

因此，「多 Agent 協作」及「研究結果轉 PRD」已不能單獨作為市場獨有的差異化論述。

### **3.1 核心競品功能矩陣**

已確認具備

◐

部分具備

—

未查得

P

本案規劃

| 判定維度               | UDE | Useberry | Synthetic Users | Uxia | Maze | Outset | Dovetail | InsightDock |
| ---------------------- | --- | -------- | --------------- | ---- | ---- | ------ | -------- | ----------- |
| 繁中社群痛點蒐集       | ◐  | —       | —              | —   | —   | —     | ◐       | P           |
| AI 人物誌              |     | —       |                 |      | —   |        |          | P           |
| AI 模擬訪談            | —  | —       |                 | ◐   | —   |        |          | P           |
| AI 操作原型測試        | —  | —       | —              |      | —   | —     | ◐       | P           |
| 真人易用性測試         | —  |          | —              |      |      |        | —       | P           |
| AI 主持真人訪談        | —  | —       | —              |      |      |        | —       | P           |
| 真人主訪 AI 副手       | —  | —       | —              | —   | —   | ◐     | —       | P           |
| AI 研究報告            |     | ◐       |                 |      |      |        |          | P           |
| 個資去識別化           | —  | —       | —              | —   | —   | —     |          | P           |
| AI／真人結果校準       | —  | —       | ◐              |      | —   | ◐     | —       | P           |
| 研究證據追溯           | ◐  | ◐       | —              |      |      |        |          | P           |
| 依測試結果生成改版原型 | —  | —       | —              | —   | —   | —     | ◐       | P           |
| 生成 PRD               | —  | —       | —              | —   | —   | —     |          | P           |
| 可配置 Agent 工作流    | —  | —       | —              | —   | —   | ◐     |          | P           |

依附件調研及 2026-12-04 官網公開資訊整理。「未查得」不代表功能不存在；本案尚屬規劃，不能與已上線功能視為同等成熟度。

[image](https://www.google.com/s2/favicons?domain=https://datatools.rdlab.tw\&sz=32)

TDRI 數位設計工具+5

### **3.2 競爭威脅與市場切入點**

Uxia

直接競品

AI 內測與真人測試整合，與本案核心流程高度重疊。

Dovetail

直接競品

研究證據、Agent 自動化與產品開發交付。

Outset

直接競品

AI 訪談、真人研究、合成使用者與分析平台。

Maze / Useberry

功能競品

成熟的易用性測試與設計驗證流程。

Figma Make / v0

替代方案

快速生成原型，可能直接承接研究分析結果。

UDE / Synthetic Users

功能競品

前期研究、人物誌與模擬需求探索。

長條為本次定性競爭威脅評估，並非實測分數或市場占有率。

尤其需要注意，Dovetail 與 Figma Make 的組合，也可能成為客戶既有的替代工作流程。

[image](https://www.google.com/s2/favicons?domain=https://dovetail.com\&sz=32)

Customer Intelligence Platform+1

真正值得驗證的市場切入點，是能否將**具體研究證據 → 改版假設 → 新原型 → 真人複測 → 開發需求**做成更低成本、更有效率且可追溯的閉環，而不只是把功能放在同一個平台。

## **4. Product Strategy｜從 YC 的角度重新定義專案**

YC（Y Combinator）的創業邏輯強調：先解決一個客戶願意付費的問題，以最少的功能驗證市場需求，而不是先建立完整平台。

[image](https://www.google.com/s2/favicons?domain=https://www.ycombinator.com\&sz=32)

Y Combinator+1

### **4.1 專案題目重新定義**

建議正式專案名稱

# **InsightDock — AI 產品決策驗證平台**

AI-powered Product Discovery & Validation Platform

**核心價值主張（Value Proposition）**

協助產品經理與設計團隊，將使用者研究轉化為經過驗證的產品改版方案與開發需求，降低錯誤決策、研究成本及開發返工。

**產品願景（Vision）**

讓每一項產品需求都有證據，每一項設計決策都經過驗證。

### **4.2 YC 創業評估框架**

以下為我的定性評分，並非 YC 官方評級。

| 評估維度                | 目前評分 | 判定依據                     |
| ----------------------- | -------- | ---------------------------- |
| Problem：問題強度       | 8/10     | 錯誤產品決策可能造成大量返工 |
| Market：市場機會        | 7/10     | 適用於多類型數位產品團隊     |
| Timing：市場時機        | 9/10     | AI 降低研究與原型生成成本    |
| Differentiation：差異化 | 5/10     | 國際競品已涵蓋多數功能       |
| Monetization：商業模式  | 5/10     | 尚未驗證付費意願             |
| Defensibility：競爭壁壘 | 4/10     | 目前以既有套件整合為主       |
| Feasibility：技術可行性 | 8/10     | 基礎工具及框架相對成熟       |
| Focus：產品聚焦程度     | 4/10     | 功能及目標客群過於廣泛       |

### **4.3 MVP 應該怎麼定義？**

**Phase 1｜MVP：原型驗證與改版**

先證明客戶願意付費

**Phase 2｜市場與需求探索**

擴大至 0→1 產品研究

社群痛點蒐集、競品研究、Persona、專家問卷、概念書。

**Phase 3｜企業產品研究平台**

建立長期競爭壁壘

跨專案研究記憶、企業知識庫、客戶模型校準、持續產品研究與第三方工具整合。

### **4.4 商業價值與驗證指標**

企業購買這套系統的理由，應該是可量化的效益，而非 Agent 的數量。

| KPI                         | 建議初期驗證目標 |
| --------------------------- | ---------------- |
| 研究至改版交付工時          | 降低 50%         |
| AI 預檢問題的真人確認精確率 | ≥ 70%           |
| PRD 需求可追溯率            | 100%             |
| 改版前後任務完成率          | 可量測且改善     |
| 真人測試及 AI 運算總成本    | 低於原流程       |
| 首批付費驗證客戶            | 3 家             |

以上為建議的 PoC 驗證目標，並非目前產品已達成的成效。合成使用者和真人結果應分開計算，不能直接用模擬結果宣稱市場需求成立。

\*\*長期護城河（Moat）\*\*應是經過真人驗證的研究證據、改版決策及改善結果所形成的專有資料資產，而不是 Prompt、LangGraph 或多 Agent 本身。

## **5. System Architecture｜系統架構與資訊流**

目前簡報第 6 頁是**技術堆疊圖（Technology Stack）**，第 7 頁是**商業流程圖（Business Process Flow）**。

兩張圖都尚未完整回答系統如何落地，主要缺少執行元件、模組輸入輸出、資料傳輸協定、狀態管理及安全邊界。

### **5.1 建議系統總體架構**

採用模組化單體（Modular Monolith）搭配非同步工作程序（Async Worker）。第一階段不需要將每個 Agent 拆成微服務。

邏輯分層架構：新增工作佇列、持久化執行狀態、瀏覽器操作工具及標準化模型介面。各模組依授權讀寫資料層，不必逐層轉送所有資料。

### **5.2 核心業務資訊流（End-to-End Data Flow）**

這張才是建議用於後續開發的核心系統流程圖。除了描述 Agent 如何接力，也明確定義人在哪裡介入，以及系統如何形成迭代閉環。

MVP 可直接從 Phase B 進入，不強制先執行市場研究。每個階段產出的資料物件均需持久化與版本管理。

### **5.3 模組輸入、處理與輸出（IPO）**

這張表可直接作為工程團隊拆分開發任務的依據。九個 Agent 應先被定義為九個邏輯模組，而不是九個獨立部署服務。

| 模組           | Input                       | 核心處理／工具                                | Output                  |
| -------------- | --------------------------- | --------------------------------------------- | ----------------------- |
| M01 市場蒐集   | 研究題目、關鍵字            | 搜尋 API、資料擷取、去重                      | Evidence[]              |
| M02 痛點分析   | Evidence[]                  | Embedding、分群、LLM                          | PainPoint[]             |
| M03 角色與競品 | 痛點、客群、競品資料        | LiteLLM、選配 MiroFish                        | Persona[]、Hypothesis[] |
| M04 研究規劃   | 假設、專家回答、原型        | LLM、人工確認                                 | ResearchPlan、TestPlan  |
| M05 AI 內測    | 原型 URL、Persona、測試計畫 | Playwright＋VLM＋LLM                          | SyntheticObservation[]  |
| M06 真人測試   | 測試任務、影音、操作事件    | WebSocket、Whisper、pyannote、Privacy Service | SanitizedEvidence[]     |
| M07 證據分析   | AI 與真人觀察紀錄           | LLM、規則、統計分析                           | Finding[]、Issue[]      |
| M08 改版設計   | Issue[]、原型版本、設計限制 | Design Adapter、程式碼生成                    | PrototypeCandidate[]    |
| M09 結案交付   | 核准方案、複測結果          | LLM、報告與圖表生成                           | PRD、Report、Clips      |

其中 M01–M03 屬於第二階段擴充；M04–M09 是 MVP 主體。

### **5.4 真人訪談與去識別化資訊流**

原簡報存在一個關鍵矛盾：真人測試階段已有 AI 即時摘要及追問，但去識別化閘門卻在其後。

如果即時追問使用雲端 LLM，原始個資可能已經在進入閘門之前被送出。因此需要將即時處理與離線分析的安全邊界重新設計。

Presidio＋CKIP 只能作為個資風險緩解（Mitigation），不能保證所有個資都被辨識。影片及音訊還需要額外遮蔽處理與發布前人工審核。原始影音若不得離開企業環境，Storage 就不能直接採用外部雲端儲存。

### **5.5 資料架構：Agent 之間如何傳遞資訊？**

不建議讓 Agent 直接交換自由格式文字，也不應將全部研究資料塞入每一次 Prompt。

應建立統一的資料契約（Data Contract），透過 ID 傳遞結構化研究物件。

資料血緣（Data Lineage）：最終的產品需求必須能回溯至支持該需求的使用者證據、測試結果與人工決策。

例如，M07 分析模組輸出一筆 Issue，M08 改版模組便以此作為輸入：

```
{
  "schema_version": "1.0",
  "project_id": "PRJ-001",
  "issue_id": "IS-001",
  "prototype_version": "v1.0",
  "description": "使用者無法找到結帳入口",
  "severity": "high",
  "evidence_ids": ["EV-001", "EV-003"],
  "evidence_type": "human_observation",
  "validation_status": "human_confirmed",
  "recommendation": "提高結帳按鈕可見性",
  "acceptance_criteria": {
    "metric": "task_completion_rate",
    "target": 0.9
  },
  "privacy_status": "sanitized"
}
```

當原型完成改版，產生新版本及對應的測試紀錄，而非覆寫原本的研究結果。

### **5.6 API 與工作流程狀態**

FastAPI 負責接收請求，Worker 負責長時間任務，LangGraph 負責工作流狀態及流程轉移。

| API Endpoint                            | 用途               |
| --------------------------------------- | ------------------ |
| `POST /api/v1/projects`               | 建立研究專案       |
| `POST /api/v1/prototypes`             | 上傳原型及建立版本 |
| `POST /api/v1/runs`                   | 建立非同步研究任務 |
| `GET /api/v1/runs/{id}`               | 查詢執行狀態       |
| `POST /api/v1/runs/{id}/approve`      | 人工審核及恢復執行 |
| `WS /api/v1/runs/{id}/events`         | 即時任務進度       |
| `WS /api/v1/sessions/{id}/live`       | 逐字稿與訪談追問   |
| `GET /api/v1/projects/{id}/artifacts` | 查詢研究交付物     |

\#chatgpt-mermaid-\_r_oi\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(13, 13, 13);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_oi\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_oi\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_oi\_ .error-icon{fill:rgb(243, 243, 243);}#chatgpt-mermaid-\_r_oi\_ .error-text{fill:rgb(13, 13, 13);stroke:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_oi\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_oi\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_oi\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_oi\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_oi\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_oi\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_oi\_ .marker{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_oi\_ .marker.cross{stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_oi\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_oi\_ p{margin:0;}#chatgpt-mermaid-\_r_oi\_ defs [id$="-barbEnd"]{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_oi\_ g.stateGroup text{fill:rgb(83, 154, 248);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_oi\_ g.stateGroup text{fill:rgb(13, 13, 13);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_oi\_ g.stateGroup .state-title{font-weight:bolder;fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_oi\_ g.stateGroup rect{fill:rgb(222, 234, 251);stroke:rgb(83, 154, 248);}#chatgpt-mermaid-\_r_oi\_ g.stateGroup line{stroke:rgb(143, 143, 143);stroke-width:1;}#chatgpt-mermaid-\_r_oi\_ .transition{stroke:rgb(143, 143, 143);stroke-width:1;fill:none;}#chatgpt-mermaid-\_r_oi\_ .stateGroup .composit{fill:transparent;border-bottom:1px;}#chatgpt-mermaid-\_r_oi\_ .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#chatgpt-mermaid-\_r_oi\_ .state-note{stroke:rgb(107, 198, 127);fill:rgb(243, 243, 243);}#chatgpt-mermaid-\_r_oi\_ .state-note text{fill:rgb(13, 13, 13);stroke:none;font-size:10px;}#chatgpt-mermaid-\_r_oi\_ .stateLabel .box{stroke:none;stroke-width:0;fill:rgb(222, 234, 251);opacity:0.5;}#chatgpt-mermaid-\_r_oi\_ .edgeLabel .label rect{fill:rgb(222, 234, 251);opacity:0.5;}#chatgpt-mermaid-\_r_oi\_ .edgeLabel{background-color:rgb(252, 252, 252);text-align:center;}#chatgpt-mermaid-\_r_oi\_ .edgeLabel p{background-color:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_oi\_ .edgeLabel rect{opacity:0.5;background-color:rgb(252, 252, 252);fill:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_oi\_ .edgeLabel .label text{fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_oi\_ .label div .edgeLabel{color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_oi\_ .stateLabel text{fill:rgb(13, 13, 13);font-size:10px;font-weight:bold;}#chatgpt-mermaid-\_r_oi\_ .node circle.state-start{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_oi\_ .node .fork-join{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_oi\_ .node circle.state-end{fill:rgb(83, 154, 248);stroke:transparent;stroke-width:1.5;}#chatgpt-mermaid-\_r_oi\_ .end-state-inner{fill:transparent;stroke-width:1.5;}#chatgpt-mermaid-\_r_oi\_ .node rect{fill:rgb(222, 234, 251);stroke:rgb(83, 154, 248);stroke-width:1px;}#chatgpt-mermaid-\_r_oi\_ .node polygon{fill:rgb(222, 234, 251);stroke:rgb(83, 154, 248);stroke-width:1px;}#chatgpt-mermaid-\_r_oi\_ [id$="-barbEnd"]{fill:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_oi\_ .statediagram-cluster rect{fill:rgb(222, 234, 251);stroke:rgb(83, 154, 248);stroke-width:1px;}#chatgpt-mermaid-\_r_oi\_ .cluster-label,#chatgpt-mermaid-\_r_oi\_ .nodeLabel{color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_oi\_ .statediagram-cluster rect.outer{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_oi\_ .statediagram-state .divider{stroke:rgb(83, 154, 248);}#chatgpt-mermaid-\_r_oi\_ .statediagram-state .title-state{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_oi\_ .statediagram-cluster.statediagram-cluster .inner{fill:transparent;}#chatgpt-mermaid-\_r_oi\_ .statediagram-cluster.statediagram-cluster-alt .inner{fill:rgb(243, 243, 243);}#chatgpt-mermaid-\_r_oi\_ .statediagram-cluster .inner{rx:0;ry:0;}#chatgpt-mermaid-\_r_oi\_ .statediagram-state rect.basic{rx:5px;ry:5px;}#chatgpt-mermaid-\_r_oi\_ .statediagram-state rect.divider{stroke-dasharray:10,10;fill:rgb(243, 243, 243);}#chatgpt-mermaid-\_r_oi\_ .note-edge{stroke-dasharray:5;}#chatgpt-mermaid-\_r_oi\_ .statediagram-note rect{fill:rgb(243, 243, 243);stroke:rgb(107, 198, 127);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-\_r_oi\_ .statediagram-note rect{fill:rgb(243, 243, 243);stroke:rgb(107, 198, 127);stroke-width:1px;rx:0;ry:0;}#chatgpt-mermaid-\_r_oi\_ .statediagram-note text{fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_oi\_ .statediagram-note .nodeLabel{color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_oi\_ .statediagram .edgeLabel{color:red;}#chatgpt-mermaid-\_r_oi\_ [id$="-dependencyStart"],#chatgpt-mermaid-\_r_oi\_ [id$="-dependencyEnd"]{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);stroke-width:1;}#chatgpt-mermaid-\_r_oi\_ .statediagramTitleText{text-anchor:middle;font-size:18px;fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_oi\_ [data-look="neo"].statediagram-cluster rect{fill:rgb(222, 234, 251);stroke:url(#chatgpt-mermaid-\_r_oi\_-gradient);stroke-width:1;}#chatgpt-mermaid-\_r_oi\_ [data-look="neo"].statediagram-cluster rect.outer{rx:5px;ry:5px;filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_oi\_ .node .neo-node{stroke:rgb(83, 154, 248);}#chatgpt-mermaid-\_r_oi\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_oi\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_oi\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_oi\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_oi\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_oi\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_oi\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_oi\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_oi\_ [data-look="neo"].node .neo-line path{stroke:rgb(83, 154, 248);filter:none;}#chatgpt-mermaid-\_r_oi\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_oi\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_oi\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_oi\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_oi\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_oi\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_oi\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_oi\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}CreatedQueuedRunningWaitingApprovalRejectedCompletedFailedCancelledApproveRejectRetry

LangGraph 支援透過 Checkpointer 與 `interrupt()` 持久化執行狀態及人工審核。恢復執行時可能重新執行節點，因此寫入資料庫、建立原型及呼叫外部 API 等操作必須具備冪等性（Idempotency）。

[image](https://www.google.com/s2/favicons?domain=https://docs.langchain.com\&sz=32)

Docs by LangChain

## **6. Technical Review｜技術選型與落地建議**

### **6.1 原有套件的保留與調整**

| 技術               | 判定       | 實際用途                   |
| ------------------ | ---------- | -------------------------- |
| React + TypeScript | 保留       | 研究、測試、決策操作介面   |
| FastAPI            | 保留       | API Gateway 與業務服務     |
| LangGraph          | 保留       | 工作流、條件分支、人工審核 |
| MiroFish           | 延後       | 群體意見模擬及需求探索實驗 |
| LiteLLM            | 保留       | 多模型路由及統一呼叫介面   |
| Whisper            | 保留       | 地端語音轉錄               |
| pyannote           | 保留       | 說話者分離                 |
| Presidio + CKIP    | 保留並強化 | 繁中個資辨識及遮蔽         |
| Open Design        | 待驗證     | 原型生成介面               |
| diagram-design     | 選配       | 報告圖表生成               |
| Supabase           | 有條件保留 | Auth、PostgreSQL、Storage  |
| pgvector           | 延後       | 跨專案語意檢索             |
| Playwright         | 新增       | AI 實際操作瀏覽器原型      |
| Redis + Celery     | 新增       | 非同步任務佇列             |
| Pydantic           | 新增       | 模組資料契約與結構驗證     |
| FFmpeg             | 新增       | 音訊、影片及精華剪輯       |
| Docker Compose     | 新增       | 初期服務部署               |

MiroFish 本身是群體智能模擬引擎，並不是經過驗證的使用者行為測試模型，且原始專案採用 AGPL-3.0 授權，商業整合前需要評估授權義務。

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub

Open Design 與 diagram-design 未提供確切 Repository 和版本，因此目前尚未驗證其 API、部署需求及相容性。

### **6.2 建議部署拓撲**

\#chatgpt-mermaid-\_r_p1\_{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;fill:rgb(13, 13, 13);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-\_r_p1\_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_p1\_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-\_r_p1\_ .error-icon{fill:rgb(243, 243, 243);}#chatgpt-mermaid-\_r_p1\_ .error-text{fill:rgb(13, 13, 13);stroke:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_p1\_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-\_r_p1\_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-\_r_p1\_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-\_r_p1\_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-\_r_p1\_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-\_r_p1\_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-\_r_p1\_ .marker{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_p1\_ .marker.cross{stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_p1\_ svg{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:16px;}#chatgpt-mermaid-\_r_p1\_ p{margin:0;}#chatgpt-mermaid-\_r_p1\_ .label{font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_p1\_ .cluster-label text{fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_p1\_ .cluster-label span{color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_p1\_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-\_r_p1\_ .label text,#chatgpt-mermaid-\_r_p1\_ span{fill:rgb(13, 13, 13);color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_p1\_ .node rect,#chatgpt-mermaid-\_r_p1\_ .node circle,#chatgpt-mermaid-\_r_p1\_ .node ellipse,#chatgpt-mermaid-\_r_p1\_ .node polygon,#chatgpt-mermaid-\_r_p1\_ .node path{fill:rgb(222, 234, 251);stroke:rgb(83, 154, 248);stroke-width:1px;}#chatgpt-mermaid-\_r_p1\_ .rough-node .label text,#chatgpt-mermaid-\_r_p1\_ .node .label text,#chatgpt-mermaid-\_r_p1\_ .image-shape .label,#chatgpt-mermaid-\_r_p1\_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-\_r_p1\_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-\_r_p1\_ .rough-node .label,#chatgpt-mermaid-\_r_p1\_ .node .label,#chatgpt-mermaid-\_r_p1\_ .image-shape .label,#chatgpt-mermaid-\_r_p1\_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-\_r_p1\_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-\_r_p1\_ .root .anchor path{fill:rgb(143, 143, 143)!important;stroke-width:0;stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_p1\_ .arrowheadPath{fill:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_p1\_ .edgePath .path{stroke:rgb(143, 143, 143);stroke-width:1px;}#chatgpt-mermaid-\_r_p1\_ .flowchart-link{stroke:rgb(143, 143, 143);fill:none;}#chatgpt-mermaid-\_r_p1\_ .edgeLabel{background-color:rgb(252, 252, 252);text-align:center;}#chatgpt-mermaid-\_r_p1\_ .edgeLabel p{background-color:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_p1\_ .edgeLabel rect{opacity:0.5;background-color:rgb(252, 252, 252);fill:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_p1\_ .labelBkg{background-color:rgba(252, 252, 252, 0.5);}#chatgpt-mermaid-\_r_p1\_ .cluster rect{fill:rgb(243, 243, 243);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_p1\_ .cluster text{fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_p1\_ .cluster span{color:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_p1\_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";font-size:12px;background:rgb(243, 243, 243);border:1px solid rgba(0, 0, 0, 0.1);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-\_r_p1\_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(13, 13, 13);}#chatgpt-mermaid-\_r_p1\_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-\_r_p1\_ .icon-shape,#chatgpt-mermaid-\_r_p1\_ .image-shape{background-color:rgb(252, 252, 252);text-align:center;}#chatgpt-mermaid-\_r_p1\_ .icon-shape p,#chatgpt-mermaid-\_r_p1\_ .image-shape p{background-color:rgb(252, 252, 252);padding:2px;}#chatgpt-mermaid-\_r_p1\_ .icon-shape .label rect,#chatgpt-mermaid-\_r_p1\_ .image-shape .label rect{opacity:0.5;background-color:rgb(252, 252, 252);fill:rgb(252, 252, 252);}#chatgpt-mermaid-\_r_p1\_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-\_r_p1\_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-\_r_p1\_ .node .neo-node{stroke:rgb(83, 154, 248);}#chatgpt-mermaid-\_r_p1\_ [data-look="neo"].node rect,#chatgpt-mermaid-\_r_p1\_ [data-look="neo"].cluster rect,#chatgpt-mermaid-\_r_p1\_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-\_r_p1\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p1\_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-\_r_p1\_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-\_r_p1\_-gradient);stroke-width:1px;}#chatgpt-mermaid-\_r_p1\_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p1\_ [data-look="neo"].node .neo-line path{stroke:rgb(83, 154, 248);filter:none;}#chatgpt-mermaid-\_r_p1\_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-\_r_p1\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p1\_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-\_r_p1\_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-\_r_p1\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p1\_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-\_r_p1\_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-\_r_p1\_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(65, 65, 65);}#chatgpt-mermaid-\_r_p1\_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(65, 65, 65);}#chatgpt-mermaid-\_r_p1\_ .node tspan[font-weight="normal"],#chatgpt-mermaid-\_r_p1\_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-\_r_p1\_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(252, 252, 252);stroke:rgb(219, 219, 219);stroke-width:1px;}#chatgpt-mermaid-\_r_p1\_ .node rect,#chatgpt-mermaid-\_r_p1\_ .node circle,#chatgpt-mermaid-\_r_p1\_ .node ellipse,#chatgpt-mermaid-\_r_p1\_ .node polygon,#chatgpt-mermaid-\_r_p1\_ .node path{fill:rgb(243, 243, 243);stroke:rgba(0, 0, 0, 0.1);stroke-width:1px;}#chatgpt-mermaid-\_r_p1\_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-\_r_p1\_ .mermaid-decision .label-container{fill:rgb(249, 249, 249);stroke:rgb(219, 219, 219);stroke-dasharray:2,2;}#chatgpt-mermaid-\_r_p1\_ .edgePaths .flowchart-link{stroke:rgb(143, 143, 143);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-\_r_p1\_ .marker{fill:rgb(143, 143, 143);stroke:rgb(143, 143, 143);}#chatgpt-mermaid-\_r_p1\_ :root{--mermaid-font-family:-apple-system-body,ui-sans-serif,-apple-system,system-ui,"Segoe UI",Helvetica,"Apple Color Emoji",Arial,sans-serif,"Segoe UI Emoji","Segoe UI Symbol";}React Web AppFastAPI ServerSupabase AuthPostgreSQLRedis Job QueueCelery WorkerLangGraph RuntimePlaywright SandboxDesign SandboxPrivacy GatewayLiteLLMCloud LLM APIsLocal AI WorkerWhisper / pyannotePrivate Raw StorageSanitized StorageWebSocket Events

原始影音須在受控環境處理；瀏覽器和生成原型的執行環境應沙箱隔離。Supabase RLS（Row-Level Security）則用於專案及租戶層級的資料存取限制，後端高權限角色仍須另外實施授權檢查。

[image](https://www.google.com/s2/favicons?domain=https://supabase.com\&sz=32)

Supabase Docs

### **6.3 MVP 開發驗收順序**

### **MVP 開發檢核表**

0 / 13

Sprint 1｜核心資料與專案管理

定義 Pydantic Schema 與資料庫

完成專案、原型、研究任務 API

建立 LangGraph 與 Worker 執行環境

Sprint 2｜AI 原型內測

完成 Playwright 原型操作

輸出操作紀錄與問題清單

完成問題與證據關聯

Sprint 3｜真人測試

完成錄影、轉錄與去識別化

完成測試結果分析

完成 AI 與真人結果比較

Sprint 4｜改版與交付閉環

生成至少兩種改版方案

完成真人核准與複測

產出可追溯 PRD 與結案報告

進行實際客戶效益驗證

目前建議的開發順序、客群、KPI 及新增套件均為架構評估後的設計提案，尚未取得客戶驗證或完成實際套件整合測試。Sprint 代表開發順序，不代表已評估的交付工期。

如果我是這個專案的產品負責人，我會將期末展示的核心場景定為：

> 輸入一個購物網站原型，AI 找出操作問題，真人確認問題是否存在，系統生成兩套改版方案，透過複測證明改善效益，最後自動交付具有研究證據及驗收條件的 PRD。

這個場景能同時驗證商業價值、AI 能力、資訊流、系統整合及產品決策品質，比單純展示九個 Agent 互相對話更有說服力。

**心法：** 不需要先蓋一整座醫院。先證明你能找出病因、提出治療方法，並確認病人真的變好了，才值得擴大規模。

**口訣：**

- 先驗證痛點，再開發功能。
- 每項決策皆可追溯。
- 改版完成必須複測。

Thinking about this conversation so far, how satisfied are you with ChatGPT’s help with **product strategy and architecture planning**?

Very satisfied

Somewhat satisfied

Neither satisfied nor dissatisfied

Somewhat dissatisfied

Very dissatisfied
