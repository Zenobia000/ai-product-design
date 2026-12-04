
# **AI Product Discovery：0 → 1 產品研究與 Agent 架構規劃**

**建議將 Phase A 定義為一套以證據為核心的多 Agent 產品探索引擎（Evidence-driven Product Discovery Engine），而不是單純的市場調研自動化工具。**

它的核心價值是在投入產品開發成本之前，持續蒐集市場訊號、辨識使用者痛點、建立產品假設、尋找反證，最後判斷這個產品是否值得開發。

你目前圖片中的四個階段方向正確，但存在幾個架構上的缺口：

- 過度依賴社群資料，缺少獨立的市場研究與商業可行性分析。
- Persona、競品分析、專家問卷應拆成不同的研究節點，而非同一個節點。
- 缺少假設驗證、反證搜尋及證據品質審查機制。
- 缺少條件分支與迭代回路，容易形成「無論研究結果如何，都會產出產品規劃」的問題。
- 缺少真人研究與 AI 模擬研究之間的證據分級。

因此，我建議將原本的四個線性階段，擴展為 **六個研究階段、34 個功能節點、四個決策閘門（Decision Gate）**，以具備共享狀態的有向圖（Stateful Directed Graph）進行編排。

## **1. 傳統的 0 → 1 產品研究流程**

傳統產品探索（Product Discovery）可參考英國 Design Council 的雙鑽石模型（Double Diamond），其核心是先發散探索問題，再收斂定義問題，接著探索與驗證解決方案。這本身並非單向線性流程。

[image](https://www.google.com/s2/favicons?domain=https://www.designcouncil.org.uk\&sz=32)

Design Council+1

問題是否值得解決？

解決方案是否成立？

Phase A 涵蓋完整問題探索，以及初步概念與商業驗證；不包含正式產品開發。

### **1.1 傳統流程與 Agent 導入機會**

| 傳統研究流程 | 傳統執行方式           | Agent 導入方式              | 自動化程度 |
| ------------ | ---------------------- | --------------------------- | ---------- |
| 研究問題定義 | PM、主管訪談、Workshop | 引導式需求釐清              | 高         |
| 研究計畫     | 人工設計研究方法       | 自動拆解研究任務            | 高         |
| 市場趨勢研究 | 搜尋報告、產業資料     | Market Research Agent       | 高         |
| 社群輿情蒐集 | 人工閱讀論壇、留言     | Social Listening Agent      | 高         |
| 競品研究     | 試用產品、整理功能     | Competitor Agent            | 高         |
| 使用者訪談   | 招募真人、深度訪談     | 訪綱生成、訪談輔助          | 中         |
| 問卷調查     | 設計問卷、發放回收     | 問卷生成、統計分析          | 中         |
| 痛點歸納     | 人工編碼、親和圖法     | 語意分群、主題分析          | 高         |
| Persona 建立 | 根據使用者研究歸納     | Evidence-grounded Persona   | 高         |
| 使用者旅程   | Workshop、人工繪製     | Journey Mapping Agent       | 高         |
| 機會識別     | 研究員與 PM 討論       | Opportunity Discovery Agent | 高         |
| 假設驗證     | 實驗、訪談、專家評估   | 假設生成、反證搜尋          | 中         |
| 商業可行性   | 市場規模、成本分析     | Business Analysis Agent     | 中高       |
| 產品概念     | 腦力激盪、設計工作坊   | Concept Generation Agent    | 高         |
| 產品決策     | 決策者審查             | 決策輔助與人工核可          | 低         |

表中的自動化程度為建議的系統設計定位，並非已實測的替代率。

**關鍵界線：Agent 可以替代大量資訊處理工作，但不能把 AI 生成的使用者意見當成真實市場需求。** Nielsen Norman Group 亦指出，合成使用者（Synthetic Users）適合輔助桌面研究與假設生成，但不應取代真人研究。

[image](https://www.google.com/s2/favicons?domain=https://www.nngroup.com\&sz=32)

NN/G

## **2. Phase A：完整 Agent Graph 架構**

我建議採用混合式 Agent 工作流程（Hybrid Agentic Workflow），由外層 Graph 控制研究流程，內層 Agent 負責具備不確定性的研究任務。

不需要讓每隻 Agent 都有自主決策權，也不需要讓所有 Agent 彼此對話。

Agent 研究

程式處理／審查

決策閘門

人工核可

虛線代表研究回路。各閘門皆允許暫停或終止研究，不保證一定會進入下一階段。圖中 34 個功能節點不含四個閘門及執行器內部控制節點。

這個架構採用五種 Agent 編排模式：

| Graph Pattern         | 使用時機             | 對應階段           |
| --------------------- | -------------------- | ------------------ |
| Sequential Chain      | 任務具有明確前後依賴 | 研究問題定義       |
| Fan-out / Fan-in      | 多項獨立研究並行     | 市場、社群、競品   |
| Orchestrator–Workers | 動態產生研究子任務   | 大規模資料蒐集     |
| Evaluator–Optimizer  | 評估結果後反覆修正   | 證據不足、假設驗證 |
| Human-in-the-loop     | 高風險或不可自動決策 | 真人研究、最終核可 |

上述模式也符合 Anthropic 對 Agentic Workflow 的架構分類。

[image](https://www.google.com/s2/favicons?domain=https://www.anthropic.com\&sz=32)

Anthropic+1

## **3. 34 個研究功能節點詳細規格**

以下每個節點都有明確的責任、輸入與輸出，可以直接轉為後端的 Node Definition。

執行類型分為四種：

- **Agent**：具有工具使用、搜尋、規劃及局部自主判斷能力。
- **LLM**：固定輸入輸出的語意分析或生成任務。
- **Code**：確定性程式、統計、資料處理及規則引擎。
- **Human**：需要真實受訪者、領域專家或決策者參與。

### **A1. 研究問題與研究計畫（Research Framing）**

目的：避免一開始就帶著既定產品方案去尋找支持自己的證據。

N01 · 產品方向輸入

N02 · 問題重構

N03 · 假設與風險拆解

N04 · 研究計畫生成

G1 · 研究範圍核可

| Node | 核心任務                               | Input → Output                    | 類型        |
| ---- | -------------------------------------- | ---------------------------------- | ----------- |
| N01  | 蒐集產品構想、目標、限制、預算         | UserInput → ResearchIntent        | Human + LLM |
| N02  | 將產品構想重構成待解決問題             | ResearchIntent → ProblemStatement | LLM         |
| N03  | 拆解市場、需求、商業及技術假設         | ProblemStatement → AssumptionList | LLM         |
| N04  | 定義研究方法、來源、抽樣條件、停止條件 | AssumptionList → ResearchPlan     | Agent       |

假設使用者輸入：

> 我想開發一款協助 PM 進行市場研究的 AI 工具。

系統不應直接研究「AI 市場研究工具有哪些功能」，而應拆解成以下可研究的問題：

| 研究維度             | 待回答問題                                     |
| -------------------- | ---------------------------------------------- |
| Target User          | 哪一類 PM 最需要市場研究？                     |
| Existing Workflow    | 他們現在如何完成研究？                         |
| Pain Point           | 哪些工作最耗時或容易出錯？                     |
| Existing Alternative | 為何現有 ChatGPT、搜尋工具、研究平台無法滿足？ |
| Business Value       | 降低研究成本是否能帶來商業價值？               |
| Willingness to Pay   | 誰有預算購買這項服務？                         |

\*\*G1 通過條件：\*\*研究範圍、研究對象、核心問題、來源限制、預算及完成標準皆已定義，並經使用者核可。

### **A2. 多來源研究與資料蒐集（Evidence Acquisition）**

這是最適合導入多 Agent 平行處理的階段，也是相較人工研究最有機會縮短工時的部分。

| Node | 核心任務                                   | Input → Output                       | 類型          |
| ---- | ------------------------------------------ | ------------------------------------- | ------------- |
| N05  | 市場趨勢、產業規模、需求變化               | ResearchPlan → MarketSignals         | Agent         |
| N06  | 論壇、社群、產品評論、公開留言             | ResearchPlan → SocialEvidence        | Agent         |
| N07  | 競品功能、定價、定位、負評                 | ResearchPlan → CompetitorEvidence    | Agent         |
| N08  | 學術研究、官方統計、產業報告、授權內部資料 | ResearchPlan → DeskEvidence          | Agent         |
| N09  | 設計真人訪綱、招募條件及問卷               | ResearchPlan → ResearchInstrument    | LLM           |
| N10  | 真人訪談、觀察、問卷回收                   | ResearchInstrument → PrimaryEvidence | Human + Agent |
| N11  | 合併、格式標準化、原始資料入庫             | AllEvidence → RawEvidence            | Code          |

#### **A2 Agent 的工具配置**

| Agent               | Data Source                      | Tool                          |
| ------------------- | -------------------------------- | ----------------------------- |
| Market Agent        | 官方統計、產業報告、搜尋趨勢     | Search API、資料 API          |
| Social Agent        | Reddit、論壇、公開社群、評論網站 | 授權 API、Web Retrieval       |
| Competitor Agent    | 官網、定價頁、說明文件、產品試用 | Browser、Search、Parser       |
| Desk Research Agent | 論文、研究報告、內部研究成果     | Document Parser、RAG          |
| Interview Agent     | 真實研究參與者                   | Interview UI、STT、Survey API |

社群資料的可取得程度取決於各平台的 API、授權條件及存取限制，不應假設所有平台都可以完整爬取。

#### **平行化的核心價值**

例如研究計畫中有四個使用者族群、五個資料來源，每組需執行三個搜尋任務，便可動態拆解出：

\\[ 4 \times 5 \times 3 = 60 \\]

個研究子任務。

這 60 個任務不需要對應 60 個不同 Agent，而是由同類型的 Worker 根據不同的 Task Payload 並行執行，並透過併發限制控制 API 與 Token 成本。

### **A3. 證據處理與使用者洞察（Insight Extraction）**

A2 蒐集到的是原始資料，還不是可以用於產品決策的洞察（Insight）。這一層是整套系統最關鍵的資料處理管線（Data Pipeline）。

N12 · 來源驗證與證據稽核

N13 · 去重與獨立來源識別

N14 · 結構化痛點擷取

N15 · 語意分群與主題分析

N16 · Persona / JTBD

N17 · Journey Map

G2 · Evidence Gate

| Node | 核心任務                                    | Input → Output                     | 類型         |
| ---- | ------------------------------------------- | ----------------------------------- | ------------ |
| N12  | 驗證原文、發布時間、資料來源及引用一致性    | RawEvidence → VerifiedEvidence     | Code + Agent |
| N13  | 移除轉載、重複留言、相同來源引用            | VerifiedEvidence → UniqueEvidence  | Code         |
| N14  | 擷取角色、情境、任務、痛點、影響、替代方案  | UniqueEvidence → PainPointRecord   | LLM          |
| N15  | 語意分群、主題分類、樣本內頻率統計          | PainPointRecord → PainPointCluster | ML + LLM     |
| N16  | 建立使用者分群、Persona、待完成任務（JTBD） | PainPointCluster → Persona / JTBD  | LLM          |
| N17  | 建立現行工作流程、使用者旅程與替代方案      | PainPointCluster → JourneyMap      | LLM          |

#### **N14：痛點擷取的核心邏輯**

以下為虛構的社群留言：

> 我每次做競品分析都要開十幾個網頁，再把資料貼到 Excel。真正困難的是每家產品的功能定義都不一樣，很難直接比較。

LLM 應將它轉換為結構化研究物件：

```
{
  "pain_point_id": "PP-001",
  "evidence_ids": ["EV-001"],
  "user_role": "Product Manager",
  "context": "Competitor Research",
  "job_to_be_done": "建立一致的競品比較",
  "pain_point": "競品功能定義不一致",
  "current_workaround": "人工整理至試算表",
  "impact": "增加研究時間與比較難度",
  "severity": null,
  "frequency": null,
  "willingness_to_pay": null
}
```

原始留言沒有提供的資訊應為 `null`，不能由 Agent 自行推測填補。

#### **N15：語意分群**

示意：以 Embedding 及語意聚類將大量分散的文字轉為候選痛點群組；非實際市場研究結果。

建議處理流程為 Embedding → HDBSCAN 或階層式分群 → LLM 主題命名 → 原始證據回查 → 人工抽查。

社群留言的出現次數只能代表所蒐集樣本中的提及頻率，不能直接解讀為整體市場需求占比。

#### **N16：Persona 不應從零生成**

Persona 必須有可追溯的來源，其生成順序應為：

\\[ Evidence \rightarrow PainPoint \rightarrow Segment \rightarrow Persona \\]

而不是先請 AI 想像十種使用者，再由這些使用者產生痛點。

前者是從資料歸納使用者模型，後者只是建立待驗證的假想人物。

\*\*G2 通過條件：\*\*核心痛點具備可追溯的原始資料、來源獨立性符合研究計畫，並完成資料缺口與抽樣偏差檢查。若不足，返回 A2 針對缺口補充研究；通過僅代表足以提出假設，尚不代表市場需求已獲驗證。

### **A4. 產品機會識別與假設設計（Opportunity Discovery）**

這一層開始將使用者問題轉化為潛在產品方向，但仍然不進入正式開發。

N18 · 產品機會識別

N19 · 目標族群優先排序

N20 · 市場規模評估

N21 · 產品方案生成

N22 · 可驗證假設矩陣

N23 · 驗證實驗設計

| Node | 核心任務                             | Input → Output                            | 類型         |
| ---- | ------------------------------------ | ------------------------------------------ | ------------ |
| N18  | 比較未被滿足的需求與現有替代方案     | PainPoint + Competitor → Opportunity      | Agent        |
| N19  | 評估需求強度、族群可觸及性、採購權限 | Opportunity + Persona → TargetSegment     | LLM + Code   |
| N20  | 市場規模、TAM／SAM／SOM 情境估算     | TargetSegment + MarketData → MarketSizing | Agent + Code |
| N21  | 針對同一問題提出多個解決方案         | Opportunity → ConceptCandidates           | LLM          |
| N22  | 建立可證偽假設及風險優先級           | ConceptCandidates → HypothesisList        | LLM          |
| N23  | 設計驗證方法、衡量指標與通過門檻     | HypothesisList → ExperimentPlan           | Agent        |

#### **N18：從競品功能轉向產品機會**

競品沒有某項功能，不一定代表市場機會。必須確認缺少該功能是否造成真實使用者損失。

| 痛點                 | 現有替代方案       | 可能的產品機會     |
| -------------------- | ------------------ | ------------------ |
| 蒐集大量市場資訊耗時 | 人工搜尋、通用 AI  | 自動化多來源研究   |
| 競品資訊難以比較     | Excel、人工分類    | 統一競品資料模型   |
| AI 研究報告容易失真  | 人工逐項確認       | 可追溯證據鏈       |
| 缺乏產品方向判斷依據 | Workshop、專家意見 | 假設驗證與決策輔助 |

以上為假設示例，不是已確認的市場缺口。

#### **N22：建立四類產品假設**

| 假設類型            | 核心問題                       | 驗證方式             |
| ------------------- | ------------------------------ | -------------------- |
| Desirability 需求性 | 使用者真的有這個問題嗎？       | 真人訪談、行為紀錄   |
| Feasibility 可行性  | 技術與資料取得是否可行？       | 技術查證、小型 PoC   |
| Viability 商業性    | 是否有付費者與可持續收入？     | 採購訪談、價格測試   |
| Usability 易用性    | 使用者能理解及操作解決方案嗎？ | 低擬真原型、概念測試 |

其中易用性可在 Phase A 進行初步概念驗證，更完整的互動測試則留給 Phase B。

### **A5. 多維度假設驗證（Hypothesis Validation）**

這是原本架構中 Persona、競品、專家問卷之外，最需要補強的部分。

傳統研究的重要原則是：使用者聲稱會購買，與實際付出時間、資源或金錢，具有不同的證據強度。

[image](https://www.google.com/s2/favicons?domain=https://www.strategyzer.com\&sz=32)

strategyzer.com+1

N23 · ExperimentPlan

N24

**反證搜尋 Agent**

主動找出假設不成立的理由

N25

**合成使用者 Agent**

模擬質疑、預演研究問題

N26

**真人使用者驗證**

訪談與概念測試

N27

**領域專家驗證**

實務與產業知識審查

N28

**市場需求實驗**

候補名單、試用申請、採購意向

N29

**可行性與成本分析**

技術限制、營運與單位經濟

N30 · Validation Aggregator

支持、反對、證據不足、證據衝突

G3 · Validation Gate

| Node | 核心任務                                 | Input → Output                        | 類型          |
| ---- | ---------------------------------------- | -------------------------------------- | ------------- |
| N24  | 搜尋相反案例、替代方案、失敗原因         | Hypothesis → CounterEvidence          | Agent         |
| N25  | 模擬不同 Persona 的疑問、情境與反應      | Persona + Concept → SyntheticFeedback | Agent         |
| N26  | 邀請真人驗證問題與產品概念               | ExperimentPlan → UserValidation       | Human + Agent |
| N27  | 驗證產業、技術、法規與採購限制           | Hypothesis → ExpertAnswer             | Human         |
| N28  | 測試市場行為與付費意願                   | ExperimentPlan → BehavioralEvidence   | Human + Code  |
| N29  | 技術架構、成本、資料可得性、單位經濟分析 | Concept → FeasibilityReport           | Agent + Code  |
| N30  | 整合支持、反對、衝突及未決證據           | ValidationEvidence → ValidationResult | LLM + Code    |

#### **N25：Synthetic Persona Agent 的正確定位**

假設你建立五個 AI Persona，分別扮演：

| Persona       | 模擬評估角度         |
| ------------- | -------------------- |
| 新創 PM       | 時間與人力限制       |
| 大型企業 PM   | 資安與企業採購       |
| UX Researcher | 研究方法與資料可信度 |
| 產品主管      | ROI 與產品決策效率   |
| 公司創辦人    | 付費意願及商業回報   |

這些 Agent 可以用於問卷預演、提出可能的拒絕理由、辨識研究盲點，以及生成下一輪研究問題。

但五個 AI Persona 都表示願意購買產品，不等於五個真實使用者願意購買。即使增加至一萬個 AI Persona，也不會增加真實市場樣本數。

#### **N30：證據分級機制**

**E4 · 真實承諾與交易**

付費試用、採購承諾、實際資源投入

**E3 · 真實市場行為**

可驗證的試用申請、使用與轉換行為

**E2 · 真人研究與現場觀察**

訪談、問卷、實際工作流程紀錄

**E1 · 次級市場證據**

公開評論、產業報告、社群資料

**E0 · AI 生成假設**

Synthetic Persona、模型推測

建議的內部證據分級，長條表示相對層級，非統計權重或可信機率。證據強度仍取決於研究問題、抽樣及實驗品質。

對於每一項假設，N30 都應產出三態判定：

- `SUPPORTED`：現有證據達到預先定義的支持條件。
- `REFUTED`：現有證據達到否定條件。
- `INCONCLUSIVE`：證據不足或相互衝突，尚不能判定。

\*\*G3 通過條件：\*\*關鍵需求假設具備真人或真實行為證據；商業假設與技術假設達到各自的驗證門檻，且不存在未處理的重大反證。否則進入重測、轉向或暫停流程。

### **A6. 產品決策與 Roadmap（Product Strategy）**

最後才根據已累積的研究證據，決定應該開發什麼。

N31 · 產品機會優先排序

N32 · 產品概念與價值主張

N33 · MVP Scope 與 Roadmap

N34 · 決策報告與證據鏈

G4 · Human Approval

Go

核可

Pivot

轉向

Hold

暫停

Stop

終止

| Node | 核心任務                           | Input → Output                       | 類型       |
| ---- | ---------------------------------- | ------------------------------------- | ---------- |
| N31  | 依需求、證據、商業價值、成本排序   | ValidationResult → RankedOpportunity | Code + LLM |
| N32  | 定義產品定位、核心價值、差異化     | RankedOpportunity → ProductConcept   | LLM        |
| N33  | 定義 MVP 範圍、功能依賴及里程碑    | ProductConcept → Roadmap             | Agent      |
| N34  | 整合研究結果、風險、成本及決策建議 | AllArtifacts → DecisionPackage       | LLM        |
| G4   | 人工核可是否進入產品開發           | DecisionPackage → ProductDecision    | Human      |

#### **產品機會評估器（Opportunity Scoring）**

互動式評分示例，可調整五項指標。權重為本方案建議值。

加權產品機會分數

# **79.0**

/ 100

需求痛點強度（30%）

85

商業價值（25%）

70

競品差異化（20%）

80

技術可行性（15%）

90

目標族群可觸及性（10%）

65

關鍵假設的證據狀態

僅有初步市場資料或 AI 模擬

存在重大反證或關鍵假設未成立

已達預先設定的驗證標準

建議決策

### **Hold · 補充證據**

評估公式為：

\\[ S(o)=\sum\_{i=1}^{5}w_i x_i \\]

其中，\\(o\\) 為產品機會、\\(x_i\\) 為各維度分數、\\(w_i\\) 為權重。

**評分和驗證門檻必須分開。** 即使產品機會得分為 95 分，關鍵假設沒有真實證據，也不能進入 Go 狀態。

上述權重及分數門檻是供原型設計使用的建議參數，尚未經實際產品研究資料校準。

## **4. Agent Graph 的工程實作方式**

### **4.1 Node 不等於 Agent**

這是整套系統在工程設計上最重要的觀念。34 個 Node 並不代表需要部署 34 個獨立 Agent。

我建議初期採用 **一個研究編排器（Orchestrator）、六類專業 Agent、多個 LLM 與確定性處理節點**。

### **Application Layer**

研究專案管理 · 研究進度 · 證據審查 · 人工核可

### **Graph Orchestration Layer**

LangGraph · Router · Checkpoint · Budget Control

StateGraph

Task Scheduler

Decision Gate

State Reducer

Retry Policy

Human Interrupt

### **Agent Execution Layer**

Research Planner

研究規劃與任務拆解

Research Collector

市場、社群、競品、文獻

Insight Analyst

痛點、分群、Persona

Opportunity Strategist

機會、概念、商業分析

Validation Critic

反證搜尋、模擬與審查

Product Strategist

產品定位與 Roadmap

### **Tool & Model Layer**

LLM Gateway

Web Search

Browser

Embedding

Clustering

Survey / STT

### **Data & Persistence Layer**

PostgreSQL

結構化研究資料

Object Storage

原文、錄音、文件

Vector Store

語意檢索與分群

Checkpoint Store

Graph 狀態與恢復

六類 Agent 是六種責任與工具配置，不需要是六個常駐服務。初期可以在同一個 Python Backend 內運行，根據 Node 的設定建立 Agent instance 或呼叫共用執行器。

### **4.2 Agent 選型**

| 架構                           | 優點                                         | 缺點                           | 適用性               |
| ------------------------------ | -------------------------------------------- | ------------------------------ | -------------------- |
| Sequential Pipeline            | 簡單、低成本、易除錯                         | 無法靈活回查及補充研究         | 適合早期 POC         |
| LangGraph + Specialized Agents | 支援共享狀態、平行、條件分支、迴圈、人工介入 | 需設計資料契約與狀態管理       | **推薦**       |
| Fully Autonomous Multi-Agent   | 高度動態、自主協作                           | 成本、延遲及結果一致性較難控制 | 不建議作為第一版核心 |

LangGraph 的核心抽象由 State、Node、Edge 組成，並提供 `Send` 動態任務分派、`Command` 狀態與路由控制，以及人工介入（Human-in-the-loop）等機制。

[image](https://www.google.com/s2/favicons?domain=https://langchain-ai.github.io\&sz=32)

Docs by LangChain+2

### **4.3 Graph State 設計**

各個 Agent 不應透過聊天紀錄作為主要的資料交換介面，而應透過共享狀態與結構化物件傳遞結果。

```
from typing import TypedDict, Literal, Annotateddef merge_refs(    left: dict[str, str],    right: dict[str, str]) -> dict[str, str]:    merged = left.copy()    for key, value in right.items():        if key in merged and merged[key] != value:            raise ValueError(f"Artifact conflict: {key}")        merged[key] = value    return mergedclass DiscoveryState(TypedDict, total=False):    project_id: str    run_id: str    research_brief_id: str    research_plan_id: str    artifact_refs: Annotated[        dict[str, str], merge_refs    ]    evidence_ids: list[str]    pain_point_ids: list[str]    persona_ids: list[str]    opportunity_ids: list[str]    hypothesis_ids: list[str]    validation_ids: list[str]    active_task_ids: list[str]    research_round: int    remaining_budget: float    gate_action: Literal[        "proceed", "revise", "repair",        "retest", "research", "pivot",        "hold", "stop", "go"    ]    approved_concept_id: str
```

大型原始資料、錄音、網頁內容、Embedding 不應全部存入 Graph State，應存入獨立資料庫或物件儲存，Graph State 僅保留 ID、版本、狀態及必要資訊。

平行節點共同寫入的欄位必須設置合適的 Reducer，避免 State Update Conflict。上述範例中的 `artifact_refs` 可合併各 Worker 的產出引用，並拒絕同一 ID 的衝突寫入；其他欄位則應由指定的聚合節點更新。

### **4.4 Graph Wiring：34 個節點如何串接**

以下是完整的邏輯拓撲。執行器需要額外提供任務排程、重試及資料聚合等控制能力。

```
START
  |
  N01 -> N02 -> N03 -> N04
  |
  G1 (Scope Gate)
  |
  A2_ENTRY
  |-- N05 Market Research -------+
  |-- N06 Social Research -------+
  |-- N07 Competitor Research ---+--> N11
  |-- N08 Desk Research ---------+
  +-- N09 -> N10 ----------------+
                                      |
  N12 -> N13 -> N14 -> N15 <----------+
                         |
                         |-- N16 --+
                         +-- N17 --+--> G2
                                         |
  N18 -> N19 <--------------------------+
          |
          |-- N20 --+
          +-- N21 --+--> N22 -> N23
                                  |
                 +----------------+
                 |
                 |-- N24 Counter Evidence
                 |-- N25 Synthetic Persona
                 |-- N26 User Validation
                 |-- N27 Expert Validation
                 |-- N28 Demand Experiment
                 +-- N29 Feasibility Analysis
                            |
                           N30
                            |
                            G3
                            |
  N31 -> N32 -> N33 -> N34
                         |
                         G4
                         |
                        END
```

各閘門的條件路由（Conditional Routing）另外定義如下：

| Gate   | 判定結果         | 下一節點         |
| ------ | ---------------- | ---------------- |
| G1     | 核可             | A2_ENTRY         |
| G1     | 研究方向不完整   | N02              |
| G2     | 證據足夠提出假設 | N18              |
| G2     | 需補充研究       | A2_ENTRY         |
| G3     | 關鍵假設達標     | N31              |
| G3     | 驗證方法不足     | N23              |
| G3     | 市場證據不足     | A2_ENTRY         |
| G3     | 核心假設被推翻   | N18，或 Stop     |
| G4     | Go               | ApprovedConcept  |
| G4     | Pivot            | N18              |
| G4     | 要求補充驗證     | N23              |
| G1–G4 | Hold／Stop       | 結束當前執行輪次 |

因此，整體 Graph 不是純有向無環圖（DAG），而是允許有限次數循環的有向圖（Directed Graph with Bounded Cycles）。

### **4.5 LangGraph 編排骨架**

以下提供 Node Wiring 的工程實作骨架。各節點的研究邏輯透過 `handlers` 注入，不將特定 LLM Provider 或搜尋服務綁死在 Graph 中。

```
from typing import Any, Callable, Mappingfrom langgraph.graph import StateGraph, START, ENDfrom langgraph.checkpoint.base import BaseCheckpointSaverNodeHandler = Callable[    [DiscoveryState],    dict[str, Any]]def build_graph(    handlers: Mapping[str, NodeHandler],    checkpointer: BaseCheckpointSaver) -> Any:    graph = StateGraph(DiscoveryState)    node_ids = [        f"N{i:02d}" for i in range(1, 35)    ]    for node_id in node_ids:        graph.add_node(node_id, handlers[node_id])    for gate_id in ["G1", "G2", "G3", "G4"]:        graph.add_node(gate_id, handlers[gate_id])    graph.add_node("A2_ENTRY", lambda state: {})    # Sequential chains    chains = [        [START, "N01", "N02", "N03", "N04", "G1"],        ["N09", "N10"],        ["N11", "N12", "N13", "N14", "N15"],        ["N18", "N19"],
```

此骨架已定義固定節點的依賴與路由，但尚未實作各個研究 Handler、Gate 規則、動態 Worker 子圖及持久化配置，也未進行實際執行測試。

補充研究時，應透過 `active_task_ids` 只執行受影響的研究任務；未被要求重跑的分支須回傳可追蹤的跳過狀態，以維持聚合條件。

對於真人訪談或專家問卷等長時間等待的任務，應透過持久化 Checkpoint 搭配 `interrupt()` 暫停研究，而不是讓一個 Python Worker 持續等待回覆。

## **5. 核心資料契約與研究品質管理**

如果要將這套系統做成長期經營的 SaaS 產品，我認為真正的技術壁壘不是 Agent 數量，而是**研究證據鏈（Evidence Chain）及其累積的結構化知識資產**。

### **5.1 Domain Model：研究知識圖譜**

這是知識物件的關聯圖，不是 Agent 的執行流程圖。初期可透過 PostgreSQL 關聯表實現，不一定需要導入 Graph Database。

| Entity           | 核心欄位                             |
| ---------------- | ------------------------------------ |
| ResearchBrief    | 研究問題、目標市場、研究範圍、限制   |
| ResearchTask     | 任務類型、來源、Query、狀態、成本    |
| Evidence         | 來源 URL、原文、時間、方法、證據等級 |
| PainPoint        | 痛點內容、族群、影響、Evidence IDs   |
| Persona          | 使用者特徵、目標、行為、痛點 IDs     |
| Competitor       | 產品定位、功能、定價、替代方案       |
| Opportunity      | 未滿足需求、目標族群、差異化         |
| Hypothesis       | 假設內容、通過門檻、否定條件         |
| Experiment       | 驗證方法、樣本條件、衡量指標         |
| ValidationResult | 支持證據、反對證據、判定             |
| ApprovedConcept  | 核可方向、MVP 範圍、風險             |
| Roadmap          | 功能優先級、依賴、里程碑             |

需要特別區分兩種 Graph：

| 比較項目 | Workflow Graph        | Knowledge Graph               |
| -------- | --------------------- | ----------------------------- |
| 核心用途 | 控制任務如何執行      | 描述研究知識如何關聯          |
| Node     | Function、Agent、Gate | Evidence、Persona、Hypothesis |
| Edge     | 執行順序、條件路由    | 支持、反對、衍生關係          |
| 技術     | LangGraph             | PostgreSQL 或 Neo4j           |
| 生命週期 | 一次或多輪研究        | 長期累積、跨專案重用          |

### **5.2 每個 Node 的標準執行契約**

建議所有 Node 共用一套 Schema，讓未來可以透過設定檔組裝不同研究流程，而不需要每次修改核心 Graph。

```
node:
  id: N06
  name: Social Research
  execution_type: agent

  input_schema: ResearchPlan
  output_schema: SocialEvidence

  tools:
    - web_search
    - authorized_social_api
    - content_parser

  execution_policy:
    max_concurrency: 5
    max_iterations: 3
    max_retries: 2
    timeout_seconds: 120

  quality_rules:
    require_source_url: true
    require_original_excerpt: true
    allow_synthetic_evidence: false

  on_failure: record_and_route
```

以上執行參數是初始設定示例，實際需要根據資料來源、模型速度及 API Rate Limit 調整。

未來若研究 Planner 動態產生 60 個搜尋任務，可以在 N06 的子圖中透過 LangGraph `Send` 分派 Worker，個別執行後，再將結果聚合成 SocialEvidence。這樣便能同時支援固定工作流程與動態 Agent 研究。

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub

### **5.3 Decision Gate 的品質管理規格**

| Gate | 審查項目                                   | 失敗處理         |
| ---- | ------------------------------------------ | ---------------- |
| G1   | 研究目標與範圍是否明確                     | 重新定義問題     |
| G2   | 來源是否真實、證據是否足夠、族群是否有偏差 | 針對性補充研究   |
| G3   | 關鍵假設是否達標、是否存在重大反證         | 重測、轉向或終止 |
| G4   | 商業價值、資源投入及剩餘風險是否可接受     | 人工決策         |

系統應額外具備全域執行限制（Global Execution Constraints），包括 Token 預算、搜尋次數、研究迭代上限、併發數、資料授權、個資脫敏、真人研究同意與外部操作核可。

一旦超過研究預算或迭代上限，系統應回傳 `INCONCLUSIVE` 或 `HOLD`，而不是持續要求 Agent 搜尋，直到產生符合期待的結果。

### **5.4 效能與品質 KPI**

不能只用產生報告的速度，衡量 Agent 是否成功取代研究人員。

| KPI                        | 衡量目的                       |
| -------------------------- | ------------------------------ |
| Research Lead Time         | 完成同等研究範圍所需時間       |
| Human Labor Hours          | 人工研究與整理工時             |
| Cost per Validated Insight | 每個有效洞察的研究成本         |
| Citation Accuracy          | 引用是否正確支持研究結論       |
| Evidence Traceability      | 研究結論可回溯原始證據的比例   |
| Pain Point Extraction F1   | 相對人工標註的痛點擷取品質     |
| Source Diversity           | 獨立來源與使用者族群覆蓋程度   |
| Unsupported Claim Rate     | 缺乏證據支持的結論比例         |
| Hypothesis Resolution Rate | 成功判定的假設占比             |
| Human Acceptance Rate      | 研究人員接受系統研究成果的比例 |

建議使用相同研究問題及資料範圍，建立人工研究 Baseline，分別比較人工作業、單 Agent 和 Graph-based Multi-Agent 三種架構，而不是直接假定導入 Agent 就會節省 80% 的研究時間。

## **6. 建議的產品開發 Roadmap**

不建議第一版就完整實作 34 個節點，應優先驗證系統能否從大量市場資訊中產出可靠、可追溯且具有產品價值的洞察。

#### **V0**

## **Research Intelligence**

**第一階段：自動化市場研究**

驗證資料蒐集及洞察品質

- 研究問題定義、研究計畫
- 社群、競品、市場平行研究
- 證據驗證、去重、痛點分群

  交付：Market Research Report + Evidence Repository

#### **V1**

## **Product Opportunity Engine**

**第二階段：從市場研究轉向產品機會**

驗證 AI 能否識別有價值的未滿足需求

- Persona、JTBD、Journey Map
- 產品機會識別與市場規模評估
- 假設生成與產品方案比較

  交付：Opportunity Map + Product Hypotheses

#### **V2**

## **Validation Engine**

**第三階段：建立研究驗證閉環**

驗證產品假設能否透過多輪研究收斂

- Synthetic Persona 與反證 Agent
- 真人訪談、專家問卷及市場實驗
- Evidence Gate 與 Validation Gate

  交付：Validation Report + Go / Pivot / Hold / Stop 建議

#### **V3**

## **AI Product Navigator**

**第四階段：完整 0 → 1 產品領航員**

串接產品策略與後續產品設計

- 自動生成產品概念與價值主張
- MVP Scope、BRD、Roadmap
- 人工核可後交接 Phase B

  交付：ApprovedConcept + Product Decision Package

### **最優先開發的七個節點**

如果現在要開始做 POC，我會選擇以下七個核心節點，其他基礎資料處理與審查先以簡化程式及人工方式補足。

| 優先級 | Node                      | 驗證價值                   |
| ------ | ------------------------- | -------------------------- |
| P0     | N04 Research Planner      | 能否有效拆解研究任務       |
| P0     | N06 Social Research       | 能否蒐集真實市場痛點       |
| P0     | N07 Competitor Research   | 能否識別現有替代方案       |
| P0     | N12 Evidence Verification | 能否確保研究可信度         |
| P0     | N14 Pain Point Extraction | 能否擷取結構化需求         |
| P0     | N15 Semantic Clustering   | 能否從大量資料識別共通問題 |
| P0     | N18 Opportunity Discovery | 能否將痛點轉化為產品機會   |

這七個節點可以構成最小可驗證產品（MVP）的核心研究能力，但仍需要人工設定研究範圍、基本資料聚合、去重及結果核可。

從產品定位來看，**AI 產品領航員真正應該出售的不是市場調研報告，而是降低產品開發方向錯誤的風險（Product Discovery Risk Reduction）**。

34 個功能節點是本次提出的目標架構，並非業界規定的標準節點數。Agent 配置、評分權重、驗證門檻與開發順序均屬設計建議，尚須經 POC 與真人研究校準。

\*\*心法：\*\*就像準備開一家餐廳，先去看看大家缺什麼料理、其他店家賣什麼，再請真人試吃，確定有人願意買，最後才花錢開店。

**口訣**

- 先找問題，再找解法。
- 每個結論皆能回查。
- 真人驗證，通過才開發。
