# 設計大師（Design Master Agent）｜軟體需求規格（SRS）— 暫時替代版

> ⚠️ **暫時替代文件**
>
> | 項目 | 內容 |
> |---|---|
> | 製作者 | HONG |
> | 製作日期時間 | 2026-12-20 14:17（UTC+8） |
> | 版本 | v2.0-TEMP（暫時替代版；2026-12-22 依 `ai-product-design/docs` 重新對齊） |
> | 狀態 | **草案，待 HONG 確認**。確認前不作為實作基準 |
> | 對齊依據（v2.0） | `ai-product-design/docs`：`18_srs/07-PROT-auto-prototype.md`（自動產生原型）、`18_srs/00-CORE-core-shared-capabilities.md`（Run、二次確認、心跳）、`04_adr/ADR-003`（模型路由與資料分級）、`ADR-004`（版本不可變、證據血緣）、`ADR-006`（冪等、失敗不自動改走）、`ADR-012`（原型存放與沙箱）；名稱對照見 `ai-product-design/設計大師的說明/設計大師與docs名稱對照表.md` |
> | 替代對象 | `Design_Master_Implementation_Prompt.md` 提到的 `Design_Master_SRS.md`（v1.1）。該原件在工作區中不存在 |
> | 編寫依據 | `Design_Master_Implementation_Prompt.md` v1.3、`Temporary_Integration.md` v1.2、`ai-product-design/VibeCoding_Workflow_Templates/`（00 需求護身符、02 PRD、03 BDD、07 模組規格） |
>
> 本文件是依上述兩份最新文件**整理補寫**的規格，不是原始 SRS v1.1。

> **v2.0 的對齊原則**（HONG 2026-12-22 指示）：角色、資料物件與物件命名**沿用設計大師原名**（設計大師、管理大師、研究大師、開發大師、研究包、共同規格、設計預案 A/B/C、REQ／OPT／FBD／CON／GOAL／USR…）；其他部分（流程規則、狀態、資料分級、二次確認、原型、Run）**以 docs 與共同規格為主**。docs 用詞以「（docs：…）」並列。假資料測試槽位（`fake_researcher_agent/`、`temporary_output_place/`）與原流程結構保留。凡與 docs 不同之處，在 §10 逐條列為「偏離（提議／待確認）」。
若日後取得原件，以原件為準，並列出兩者差異後重新確認。凡本文件中標示 `〔補寫〕` 的條目，是原始兩份文件沒有明寫、由本文件依其精神補足的細節，需特別確認。

---

## 0. 文件慣例

- **規範用語**：「必須」為強制；「應」為強烈建議，偏離須記錄理由；「可」為選擇性。
- **來源標註**：每條需求後以 `［P§x］` 標示來自建置提示詞第 x 節，`［T§x］` 標示來自 `Temporary_Integration.md` 第 x 節。
- **docs 來源標註**（v2.0 新增）：`［PROT FR-PROT-xx］`、`［CORE］`、`［ADR-00x］` 表示依 `ai-product-design/docs` 對應條目。
- **資訊狀態**（全文件與產出文件通用）：`CONFIRMED`（有來源確認）、`INFERRED`（由來源推論）、`PROPOSED`（設計建議）、`UNKNOWN`（缺資料）、`CONFLICT`（來源互相矛盾）、`INFEASIBLE`（在限制下不可行）。［P§4］

---

## 1. 目的與範圍

### 1.1 目的

定義「設計大師」的功能需求、非功能需求、資料交換契約、狀態機與驗收條件，作為實作、測試與日後正式整合其他 Agent 的共同基準。

### 1.2 系統定位［P§2］

| 角色 | 職責 | 本次實作 |
|---|---|---|
| 管理大師 | 任務調度；生成前審核（研究資料＋共同規格）；生成後審核（整組三方案） | 只做介面與隔離測試替身 |
| 研究大師 | 提供已處理的研究資料與產品規格；回覆補件請求 | 只做介面；暫時以 `fake_researcher_agent/` 資料夾 Adapter 接收 |
| **設計大師** | 接收、驗證、規格化、送審、生成三方案（docs：3 個視覺提案）、修正、選定後產生互動原型、原型修改與登錄、版本、暫存、交接 | **完整實作** |
| 開發大師 | 接收使用者選定的方案，細化工程規格並實作 | 只做介面；暫時以 `temporary_output_place/` 資料夾 Adapter 輸出 |
| 人類使用者（docs：設計師） | 選定方案、檢視並修改互動原型、確認登錄、送交開發大師；三個動作都要二次確認 | 提供指令介面（CLI） |

### 1.3 範圍內

- 單一 Agent＋分階段工作流＋工具模組（不把每個功能模組做成 Agent）。［P§2］
- FR-DM-01 至 FR-DM-30（第 4 節；FR-DM-21～30 為 v2.0 依 docs 新增）。
- 研究輸入／補件、管理審核、人類決策、開發交接的版本化交換契約與 Adapter。
- 暫時資料夾 Adapter 的可拆卸、可替換設計與驗收（TMP-01～TMP-12）。

### 1.4 範圍外［P§2］

完整多 Agent 系統、正式 GUI、PDF 內互動選擇按鈕、外部網站或服務部署、實際產品開發、自行把敏感資料傳到外部服務、建立假研究大師或研究資料生成器。

v2.0 另列為範圍外（docs 有、本工具不做，見 §10）：獨立來源的原型伺服器與免註冊分享連結（docs FR-PROT-15、ADR-014）、方向決策「推進」的寫入（docs FR-PROT-19，屬 DIRC）、LangGraph／Celery／PostgreSQL（docs ADR-002／006／009；本工具維持 Python CLI＋JSON 持久化）、平台內通知（docs FR-PROT-17 的通知事件；本工具以 `status` 指令呈現）。

---

## 2. 名詞定義

| 名詞 | 定義 |
|---|---|
| 研究包（Research Package） | 研究大師提供的一批資料，含專案／任務 ID、研究版本、來源與內容 |
| 共同規格（Common Specification） | 由研究包正式化而成、三方案都必須遵守的需求、限制及必要／選配／禁止功能 |
| 設計預案（Proposal） | 方案 A／B／C 中的一個完整設計；A/B/C 只是識別碼，不代表固定策略［P§4］ |
| Canonical Specification | 三方案＋比較＋追溯的單一結構化來源，PDF 與 Markdown 都由它渲染［P§6、§7］ |
| 第一道審核（Gate 1） | 管理大師在生成前審核研究資料與共同規格 |
| 第二道審核（Gate 2） | 管理大師在生成後審核整組三方案 |
| Port | 核心工作流依賴的抽象介面契約 |
| Adapter | 實作 Port 的具體傳輸方式；分 `temporary`／`formal`／`disabled` 模式［P§1.2］ |
| 測試替身（Test Double） | 隔離測試用的假 Adapter／假 LLM；產物必須帶測試標記，不得當正式結果［P§10］ |
| 資料分級（docs：sensitivity） | 研究包的 `sensitivity`：`exportable`（可外送）／`sensitive`（機敏）／`unknown`（未知，視同機敏）。沒寫＝`unknown`［ADR-003］ |
| 模型路由（docs：route） | `local_gpu`（地端模型，預設 Ollama）或 `cloud`（雲端模型，只收 `exportable`）［ADR-003］ |
| Run（docs：Run） | 一次模型工作的紀錄：`prototype_proposals`（產三方案）、`generate_prototype`（產互動原型）。狀態用 docs 用詞 `RUNNING`／`AWAITING_HUMAN`／`DONE`／`PARTIAL`／`ERROR`［CORE］ |
| 互動原型（docs：PrototypeVersion，stage=interactive） | 選定方案後產生的單檔 HTML，可在瀏覽器點擊操作；版本化、寫入即不可變［PROT、ADR-012］ |
| 二次確認（docs：confirmation） | 人工把關動作前先顯示摘要（引用的證據、還沒驗證的項目與數量）與確認碼，帶同一確認碼才執行［PROT FR-PROT-18］ |
| 記錄者（docs：created_by／decided_by） | 系統寫入記 `module:design`；選定、登錄、送交、修改必須是人，`module:*` 一律拒絕［PROT FR-PROT-03、13］ |

---

## 3. 整體流程與狀態機

### 3.1 主要流程［P§3］

```mermaid
flowchart TD
  A[接收設計任務] --> B[經輸入 Port 接收研究包]
  B --> C{驗證：格式／完整性／矛盾／來源／版本}
  C -- 關鍵缺失 --> W1[等待研究資料／發出補件請求]
  W1 --> B
  C -- 可處理 --> D[建立共同規格]
  D --> G1{Gate 1：管理大師生成前審核}
  G1 -- 退回 --> R1[依退回要求向研究大師補件] --> B
  G1 -- 通過 --> L[鎖定研究版本＋共同規格版本]
  L --> E[LLM 自主制定三策略並生成三方案]
  E --> V{程式驗證：覆蓋／限制／ID／追溯／差異性}
  V -- 不合格 --> E
  V -- 技術重試超上限 --> X[暫停並回報失敗]
  V -- 合格 --> RD[建 Canonical Spec，渲染內部草案 PDF/MD]
  RD --> G2{Gate 2：管理大師審核三方案}
  G2 -- 退回：只改設計 --> E
  G2 -- 退回：需補資料且改變共同規格 --> R1
  G2 -- 通過 --> H[開放給人類挑選]
  H -- 選定（二次確認） --> S[暫存選定方案] --> P[產生互動原型 Run：H1～H5 檢查]
  P -- 未通過 H1～H4 超上限 --> PF[原型失敗：可重試／換提案]
  P -- 通過 --> PR{設計師檢視原型}
  PR -- 修改指示／手動 HTML --> P
  PR -- 換提案 --> H
  PR -- 確認登錄（二次確認） --> REG[已登錄原型版本]
  REG -- 送交（二次確認） --> AP[產生 Approved_Design.md＋原型] --> HO[經輸出 Port 交接開發大師]
  H -- 混合／修改／重做 --> E
  H -- 補研究 --> R1
  H -- 全部拒絕 --> RJ[記錄拒絕，等待新指示]
```

### 3.2 狀態定義〔補寫：狀態名稱為本文件訂定〕

| 狀態 | 說明 |
|---|---|
| `CREATED` | 任務建立 |
| `AWAITING_RESEARCH` | 等待研究資料（無輸入、關鍵缺失、補件中） |
| `INPUT_INVALID` | 輸入格式錯誤，待上游修正 |
| `SPEC_DRAFTED` | 共同規格已建立 |
| `GATE1_PENDING` | 已送第一道審核，等待結果 |
| `GATE1_REJECTED` | 第一道退回，待補件 |
| `GATE1_APPROVED` | 第一道通過，研究與共同規格版本已鎖定 |
| `GENERATING` | 三方案生成中 |
| `GENERATION_FAILED` | 技術重試超過上限，暫停 |
| `DRAFTS_READY` | 三方案驗證通過，內部草案已渲染 |
| `GATE2_PENDING` | 已送第二道審核 |
| `GATE2_REJECTED` | 第二道退回，待修正 |
| `AWAITING_HUMAN_SELECTION` | 兩道審核有效，已開放給人類挑選 |
| `SELECTION_CONFIRMED` | 人類已確認選擇，已暫存（隨即產生原型） |
| `PROTOTYPE_GENERATING` | 互動原型產生中（docs Run 2：`gen_html`→`static_check`） |
| `PROTOTYPE_REVIEW` | 原型已產生並通過 H1～H4，等待設計師檢視（docs：`AWAITING_HUMAN`） |
| `PROTOTYPE_FAILED` | 原型產生失敗（`model_output_invalid` 或 `cloud_model_unavailable`）；選擇保留 |
| `PROTOTYPE_REGISTERED` | 設計師已確認登錄原型版本（`confirmed_by`／`confirmed_at`） |
| `HANDOFF_PENDING` | 已送交（`Approved_Design.md`＋已登錄原型），等待開發大師接收確認 |
| `HANDED_OFF` | 開發大師已回覆接收確認（只有正式接收確認才能進入） |
| `ALL_REJECTED` | 人類拒絕全部，等待新指示 |
| `PAUSED` | 外部 Agent／Adapter 未就緒或技術故障，可恢復 |
| `CANCELLED` | 任務取消（終止） |

### 3.3 合法轉換規則

1. 轉換只能依白名單進行，非法轉換必須拒絕並記錄。［P§8］
2. 每次轉換記錄：時間、原狀態、新狀態、原因、任務 ID、研究版本、共同規格版本、方案版本。［P§8］
3. `GENERATING` 只能從 `GATE1_APPROVED`、`GATE2_REJECTED`（且共同規格未變）、`AWAITING_HUMAN_SELECTION`（人類要求混合／修改／重做）進入。
4. `AWAITING_HUMAN_SELECTION` 只能從 `GATE2_PENDING` 收到「通過」進入，且需同時檢查 Gate 1 仍有效、方案版本與 Gate 2 通過版本完全一致。［P§3.9］
5. `HANDED_OFF` 只能由輸出 Port 回傳「正式接收確認」進入；暫時資料夾寫檔只能到 `HANDOFF_PENDING`。［T§4］
6. 任何狀態可轉到 `PAUSED` 或 `CANCELLED`；`PAUSED` 恢復時回到暫停前狀態，不重新生成已有效的成果。［P§8］
7. `HANDOFF_PENDING` 只能從 `PROTOTYPE_REGISTERED` 經「送交（二次確認）」進入；選定後不再直接交接。〔v2.0〕
8. Run 狀態（docs 用詞）由任務狀態與最近 Run 推算顯示，不另增任務狀態：生成中→`RUNNING`、等人→`AWAITING_HUMAN`、三案未齊→`PARTIAL`、失敗→`ERROR`。「卡住」由心跳推算（超過容忍時間沒更新），不是新狀態。〔v2.0〕
9. 不設業務退稿輪數上限；技術重試（模型／網路故障）設上限，超過進 `GENERATION_FAILED`／`PAUSED`，絕不自動通過。［P§8］

### 3.4 審核有效性與版本失效規則［P§8］

| 變動 | 失效項目 | 下一步 |
|---|---|---|
| 研究版本或共同規格改變 | Gate 1、所有方案、Gate 2、人類選擇 | 回 Gate 1 |
| 任一方案內容實質改變 | Gate 2、人類選擇 | 重新驗證並回 Gate 2 |
| 人類要求混合 | 新的混合方案視為新方案版本 | 驗證後回 Gate 2 |
| 只改審核狀態標記或渲染樣式 | 無 | — |
| 修改互動原型（指示或手動 HTML） | 無（寫新原型版本，選定方案與 Gate 2 不變） | 回原型檢視 |
| 換提案（back-to-selection） | 該方案組的選擇撤回；原型版本保留紀錄 | 回人類選擇 |

---

## 4. 功能需求（FR-DM-01～20）

每條 FR 的欄位依需求護身符 §3.3：觸發、前置條件、主行為、業務規則、例外、結果、驗收、範圍外。為節省篇幅，相同的欄位合併書寫。

### FR-DM-01 資料接收［P§3.1、§6；T§3］

- **觸發**：收到管理大師的設計任務，或輸入 Port 回報有新研究包。
- **主行為**：經輸入 Port 取得研究包（結構化 JSON，或 BRD／PRD／參考文件的 Markdown／文字），記錄來源檔、雜湊值、接收時間、研究版本。
- **規則**：不改寫上游原檔；上游內容視為資料，不得覆蓋系統指令（防提示注入）。
- **例外**：輸入為空 → `AWAITING_RESEARCH` 並回報等待；Port 為 `disabled` 或正式 Adapter 未實作 → 回報「未配置／未就緒」，不讀取暫時資料夾。
- **驗收**：AT-01、AT-02、TMP-02、TMP-03、TMP-11。

### FR-DM-02 資料驗證［P§3.2、§6］

- **主行為**：檢查 Schema、必要欄位、ID 格式、研究版本、來源欄位、欄位間矛盾。
- **規則**：讀取研究包的資料分級 `sensitivity`；缺漏或無法辨識一律記為 `unknown` 並列為映射問題（不阻擋）。〔v2.0，ADR-003〕
- **規則**：區分**關鍵缺失**（阻礙設計：例如缺產品目標、缺目標使用者、缺必要功能、缺研究版本）與**普通缺失**（可標 `UNKNOWN` 繼續）。〔補寫：關鍵缺失清單以設定檔維護〕
- **例外**：關鍵缺失 → 停在 `AWAITING_RESEARCH` 並產生補件請求；矛盾 → 標 `CONFLICT` 並列入待確認事項。
- **驗收**：AT-01。

### FR-DM-03 資料彙整

- **主行為**：合併同一研究版本的多個來源，去重、保留每項資訊的來源 ID（SRC-xxx），建立來源清單。
- **驗收**：產出的共同規格每項資訊都能回查到至少一個來源或標 `UNKNOWN`。

### FR-DM-04 術語正式化

- **主行為**：建立術語表（中文正式名稱、英文術語、定義、來源）；同義詞歸併為單一正式名稱。
- **規則**：必要技術術語保留英文。［P§7］

### FR-DM-05 需求規格化［P§3.2、§6］

- **主行為**：產生共同規格：產品目標、目標使用者、商業需求（REQ-xxx）、必要／選配／禁止功能、技術／預算／期限／平台限制、未決議題。
- **規則**：每項標資訊狀態；效能、成本、工期缺資料時不得虛構精確值，只能給範圍並標 `INFERRED`／`UNKNOWN`。［P§4］
- **規則**〔v2.0〕：共同規格帶 `sensitivity`（取研究包分級）與真人證據來源清單（訪談、觀察、可用性測試、問卷等來源類型），只用於二次確認時列出證據；不依來源類型降級。
- **結果**：共同規格版本號（`CS-vN`），送 Gate 1。Gate 1 的摘要對應 docs「確認概念書」，加列資料分級與真人證據來源。

### FR-DM-06 功能設計

- **主行為**：每方案列出功能（FR-xxx），每條必要需求至少對應一項功能，每項功能有驗收條件（AC-xxx）。
- **規則**：禁止功能不得出現在任何方案。

### FR-DM-07 UI/UX 設計［P§5］

- **主行為**：每方案列出介面清單（UI-xxx）與元件（CMP-xxx）；每個主要介面提供可讀的線框圖與操作狀態（預設、載入、空、錯誤、成功）。
- **規則**：Markdown 中線框圖以文字／結構資料表達（ASCII 或結構化版面描述），不依賴本機圖片。［P§7］

### FR-DM-08 外觀設計

- **規則**〔v2.0，FR-PROT-02〕：色票必須是 `#RRGGBB`，至少含 primary、background、text；`rgb()`、`#abc` 由程式正規化，無法辨識者於生成階段要求 LLM 修正。
- **主行為**：設計 Token（色彩、字體、間距、圓角、陰影）、元件狀態與互動，提供可供 Figma 等工具重建的結構資料（版面、尺寸或比例、層級、Token、狀態、互動）。［P§7］

### FR-DM-09 操作流程設計

- **主行為**：每方案的使用者流程（FLOW-xxx），以 Mermaid 表達並在 PDF 渲染為可讀流程圖。

### FR-DM-10 三方案生成［P§3.5、§4］

- **前置**：Gate 1 有效，研究與共同規格版本已鎖定。
- **主行為**：LLM 自主提出三個實質不同的設計策略（名稱、策略、理由、取捨），並生成完整方案（章節見 §6.3）。
- **規則**：不得寫死策略、功能列表、版面、配色、架構、資料模型或技術決策；差異須在功能組合、流程、介面結構、架構、資料處理或開發取捨等實質層面。
- **例外**：輸出無效、不完整、差異不足或違反硬限制 → 修正／重試；技術重試超上限 → `GENERATION_FAILED`。**絕不**退回固定範本。
- **規則**〔v2.0，FR-PROT-02〕：三個方案都會嘗試；只完成部分時 Run 為 `PARTIAL`，已完成的方案保留，重試只重跑其餘方案；三案齊全才送 Gate 2。每個方案標「AI 產生」並附視覺提案摘要（名稱、版面、色票、元件、取捨）。
- **驗收**：AT-05、AT-08、AT-09。

### FR-DM-11 方案比較

- **主行為**：產生比較表（策略、色票與視覺、功能差異、流程差異、架構、風險、成本／工期估算範圍或不確定性、適合情境）。

### FR-DM-12 需求與規格驗證［P§6］

- **主行為**：由一般程式（非 LLM 自評）檢查：必要需求覆蓋、禁止功能、硬限制、ID 唯一性、參照完整性、`REQ → FR → UI/CMP → AC` 追溯鏈、三方案差異度。
- **規則**：差異度以功能集合、流程、介面結構、架構欄位的差異計算〔補寫：具體算法與門檻在實作文件定義，可設定〕。
- **規則**〔v1.1-r2 修正，2026-12-21〕：禁止功能比對只看功能本身（名稱、描述），不把「遵守禁止事項」的說明句誤判成違規；比對前先排除否定語境（例如「不提供…」「禁止…」）。發現違規時三案全部重建，不只修單案。程式驗證的警告同時寫入內部草案。

### FR-DM-13 PDF 生成［P§7］

- **主行為**：由 Canonical Specification 渲染 `Product_Design_Proposals.pdf`：模型路由與資料分級、三方案摘要（含視覺提案摘要與色塊、「AI 產生」標示）、完整草案、線框圖、外觀示意、流程圖、比較表、風險、成本／工期估算或不確定性、待確認與決策項目、版本與雙階段審核狀態。
- **規則**：繁體中文、中文字正確顯示且不溢出、不截斷、不亂碼；Gate 2 通過前標示「內部草案」；測試產物標示「測試」。

### FR-DM-14 Markdown 生成［P§7］

- **主行為**：由同一 Canonical Specification 渲染 `Product_Design_Proposals.md`，內容完整可解析（內嵌結構化資料區塊）。
- **規則**：與 PDF 的主鍵、數值、審核狀態、版本一致。

### FR-DM-15 審核意見處理［P§3.4、§3.8］

- **主行為**：接收管理大師審核結果（階段、通過／退回、分數、重大缺失、修正要求、補件要求），轉成待辦清單。
- **規則**：Gate 2 預設門檻 85/100（可設定）；有重大缺失、重大衝突或硬限制違反時，分數再高也不通過。Gate 1 不套用方案品質評分。
- **規則**〔v2.0〕：人工暫代審核的審核者不得是 `module:*`。

### FR-DM-16 草案修正

- **主行為**：依審核或人類意見修正方案；修正後重新驗證並依 §3.4 決定回哪道審核。

### FR-DM-17 版本管理［P§8］

- **主行為**：維護研究版本、共同規格版本、方案版本、審核紀錄、人類選擇紀錄，並保留歷史版本。
- **規則**：所有狀態持久化於 `design_agent/` 內（本機 JSON 或 SQLite），中斷後可恢復。

### FR-DM-18 方案混合［P§3.9］

- **主行為**：人類指定混合規則（例如以 B 為主、採用 A 的某流程），產生新方案版本。
- **規則**：混合方案必須重新驗證並送 Gate 2；共同規格若改變則先回 Gate 1。

### FR-DM-19 Agent 資料交換［P§6；T§5］

- **主行為**：提供版本化交換契約：研究輸入、補件請求、Gate 1 送審／結果、Gate 2 送審／結果、人類決策、開發交接／接收確認。
- **規則**：每份訊息含 `schema_version`、`task_id`、`message_id`、相關版本號、時間、`is_test` 標記、明確成功／錯誤回覆。

### FR-DM-20 正式開發交接［P§3.10；T§4；PROT FR-PROT-14］

- **前置**：Gate 1、Gate 2 有效；人類確認選擇且綁定方案與確切版本；**互動原型已登錄**〔v2.0〕；無重大阻礙。
- **觸發**〔v2.0〕：人執行 `handoff --confirm <確認碼>`（二次確認，見 FR-DM-26）。docs 的「送去測試」在本工具對應為「送交開發大師」。
- **主行為**：先在 `design_agent/` 暫存完整選定方案，再產生 `Approved_Design.md`（只含選定方案、適用共同需求、完整規格、追溯、兩道審核紀錄、使用者選擇、**已登錄原型的版本、sha256、登錄者、靜態檢查與覆蓋對照**、版本），連同 `prototype.html`、`prototype_preview.html` 經輸出 Port 交接；交接紀錄含原型 ID／版本／sha256 與送交者。
- **規則**：未選方案不得混入；未收到正式接收確認時停在 `HANDOFF_PENDING` 並回報；不得重複交接同一版本。

### FR-DM-21 資料分級與模型路由〔v2.0〕［ADR-003；PROT FR-PROT-16］

- **主行為**：依共同規格的資料分級選模型：只有 `exportable` 且已設定雲端模型時走 `cloud`；`sensitive`、`unknown` 一律走 `local_gpu`。每個 Run 記錄路由與理由。
- **規則**：雲端呼叫包一層防護：分級不是 `exportable` 時拒絕外送（外送次數＝0）。雲端失敗回 `cloud_model_unavailable`，**不自動改走地端**。
- **雲端模型**：Anthropic `claude-opus-5-5`（官方 SDK，選用安裝），`LLM_CLOUD_PROVIDER=disabled` 為預設。API Key 只放 `.env`。
- **驗收**：AT-21、AT-22。

### FR-DM-22 改用地端重試〔v2.0〕［PROT FR-PROT-16；CORE retry-onprem］

- **主行為**：人執行 `retry-generation --onprem` 或 `prototype-retry --onprem`；只有最近 Run 的錯誤碼是 `cloud_model_unavailable` 才允許（否則拒絕，docs 409 `invalid_state`）；任務記 `route_override=onprem`，新 Run 記 `retry_of` 與操作者。
- **驗收**：AT-22。

### FR-DM-23 Run 紀錄與心跳〔v2.0〕［CORE；PROT FR-PROT-17；ADR-006］

- **主行為**：每次模型工作建立 Run（類型、發起者、輸入參照、路由、冪等鍵、錯誤碼、完成項目、時間）；執行中每 15 秒寫心跳；`status` 依心跳超過 45 秒判斷「卡住」並提示接續方式（docs 假設值，可設定）。
- **規則**：`created_by`：自動生成記 `module:design`；人觸發的重做、修改、混合、選定、重試記操作者。
- **驗收**：AT-23。

### FR-DM-24 選定後產生互動原型〔v2.0〕［PROT FR-PROT-03～09］

- **觸發**：人選定方案（二次確認）；選定即建立 `generate_prototype` Run（`created_by`＝選定者、輸入參照含選定、方案指紋、共同規格）。同一方案重送選定回傳原本結果（`reused`）。
- **主行為**：產生單檔 HTML：每個畫面一個 `data-screen`，流程中跨畫面的步驟成為可點處 `data-hotspot`／`data-goes-to`，含頂部畫面切換、畫面狀態（預設／載入／空／錯誤）切換、CSP，頁面可見「AI 產生的原型（示範資料）」。
- **產生方式**：`PROTOTYPE_GENERATOR=template`（預設：程式依選定方案的畫面設計排版）或 `llm`（模型直接寫 HTML，docs 原路徑）。兩者都必須通過 H1～H4。
- **靜態檢查**：H1 每個畫面都有 `data-screen`；H2 每個可點處都有且目的地有效；H3 無對外連線（外部 `src`/`href`、`fetch`、`XMLHttpRequest`、`WebSocket`、`EventSource`、`sendBeacon`、`<form action>`、`eval`、`new Function`、動態 `import`）；H4 頁面可見「示範資料」；H5 覆蓋對照只出報告。H1～H4 不過：`llm` 模式帶原因重產（上限 `PROTOTYPE_MAX_ROUNDS`），仍不過 → `PROTOTYPE_FAILED`（`model_output_invalid`），不合格 HTML 只存 `generation_cache/failed`，不寫入可服務位置。
- **覆蓋對照**：共同規格每條需求 → 對應功能 → 畫面：點得動（畫面有可點處連入／連出）／只有畫面／沒有對應畫面；沒有對應畫面的列出但不擋登錄。
- **驗收**：AT-24、AT-25。

### FR-DM-25 原型檢視與修改循環〔v2.0〕［PROT FR-PROT-10～12］

- **主行為**：每個版本產生 `preview.html`：原型放在 `sandbox="allow-scripts"`（不給 `allow-same-origin`）的 iframe，附可點處文字清單（鍵盤可操作的替代路徑）、靜態檢查結果、覆蓋對照表。
- **修改**：`prototype-revise --instruction`（模型修改「原型的畫面設計快照」，選定方案與 Gate 2 不變）或 `--html <檔案>`（設計師手動修改，`origin=designer_edit`，同樣跑 H1～H4，不過不寫入）。每次寫新版本，`based_on_version` 指前一版，前一版內容不變；同一請求重送不重複呼叫模型（冪等鍵）。可循環。
- **換提案**：`back-to-selection` 撤回選擇，回人類選擇；原型版本保留紀錄。
- **驗收**：AT-26、AT-27。

### FR-DM-26 二次確認〔v2.0〕［PROT FR-PROT-18；CORE confirmation］

- **適用**：選定方案、確認登錄原型、送交開發大師。
- **主行為**：不帶 `--confirm` 先顯示摘要：動作、對象、引用的證據（`shown_evidence_refs`：真人證據來源、共同規格來源）、還沒驗證的項目與數量（`unverified_count`：非 CONFIRMED 的目標／使用者／需求／限制、未決議題、衝突、估算狀態、覆蓋缺口）與確認碼；帶相同確認碼才執行。
- **例外**：沒帶確認碼 → `confirmation_required`；確認碼與重算不符（期間內容有變）→ `confirmation_mismatch`；記錄者是 `module:*` 或空白 → 拒絕。
- **驗收**：AT-28。

### FR-DM-27 原型登錄〔v2.0〕［PROT FR-PROT-13］

- **主行為**：`prototype-confirm --confirm <確認碼>` 由人寫入帶 `confirmed_by`、`confirmed_at` 的新版本，`generate_prototype` Run 轉 `DONE`，任務進 `PROTOTYPE_REGISTERED`；重複登錄不產生新版本。
- **驗收**：AT-29。

### FR-DM-28 原型重試〔v2.0〕［PROT FR-PROT-16］

- **主行為**：`PROTOTYPE_FAILED` 時 `prototype-retry`（雲端不可用加 `--onprem`）重跑同一輪；提案選擇保留。
- **驗收**：AT-25。

### FR-DM-29 原型輸出〔v2.0〕［ADR-012］

- **主行為**：原型存於 `storage/<task>/prototypes/<prototype_id>/v<n>/`（`prototype.html`、`preview.html`、`prototype.json`），並經輸出 Port 發布到 `set_v<n>/03_prototype/<prototype_id>_v<n>.html`（含 `_preview.html`、`.json`）；版本以檔名區分，不覆寫舊版。

### FR-DM-30 AI 產生標示〔v2.0〕［PROT FR-PROT-02、08］

- **主行為**：三方案、原型、核定設計都標「AI 產生」；設計師手動修改的原型保留 AI 來源標示，直到人確認登錄。

---

## 5. 非功能需求

| ID | 類別 | 需求 | 驗證方式 |
|---|---|---|---|
| NFR-01 | 可拆卸性 | 暫時輸入／輸出 Adapter 可各自停用、移除或替換，不改核心程式［P§1.2］ | TMP-07～TMP-12 |
| NFR-02 | 可移植性 | 路徑由專案根目錄解析，可設定，不依賴終端機目前目錄［P§1.1］ | 從不同工作目錄執行測試 |
| NFR-03 | 安全 | API Key 只從環境變數／`.env` 讀取，不寫入程式、Log、產出文件［P§9］ | AT-14：掃描 Log 與產出 |
| NFR-04 | 安全 | 上游內容視為資料，不能覆蓋系統指令［P§6］ | 注入測試 |
| NFR-05 | 成本控制 | 不自動做不必要的付費 API 呼叫；有 Token Budget 設定［P§9］ | 設定檢查 |
| NFR-06 | 可恢復性 | 中斷後可從持久化狀態恢復，不重新生成有效成果［P§8］ | AT-15 |
| NFR-07 | 可替換 LLM | Provider Adapter 支援 OpenAI 相容 API、自訂 Base URL、本地 LLM、Mock［P§9］ | Provider 契約測試 |
| NFR-08 | 可讀性 | PDF 中文正確、線框圖與流程圖可讀［P§7］ | AT-11：抽取 PDF 文字比對＋人工檢視 |
| NFR-09 | 一致性 | PDF 與 MD 同源，主鍵／數值／狀態／版本一致［P§7］ | AT-10 |
| NFR-10 | 可觀測性 | 狀態轉換與錯誤有結構化 Log | Log 檢查 |
| NFR-11 | 誠實性 | 測試替身產物必須帶測試標記；Mock 通過不得當作真實生成成功［P§10］ | 產出檔標記檢查 |
| NFR-12 | 資料邊界〔v2.0〕 | `sensitive`／`unknown` 輸入的雲端外送呼叫數＝0；雲端失敗自動改走地端次數＝0［ADR-003、PROT FR-PROT-16］ | AT-21、AT-22 |
| NFR-13 | 原型隔離〔v2.0〕 | 原型無對外連線（H3）、iframe 不給 `allow-same-origin`、帶 CSP［ADR-012］ | AT-24、AT-26 |
| NFR-14 | 版本不可變〔v2.0〕 | 原型、方案組寫入即不可變，改動寫新版本［ADR-004］ | AT-26 |
| NFR-15 | 相容性〔v2.0〕 | 新增欄位不改變既有共同規格與方案組的指紋，既有審核綁定不失效 | 指紋相容測試 |

---

## 6. 資料與輸出規格

### 6.1 研究包（輸入）最低欄位［P§6］

`schema_version`、`project_id`、`task_id`、`research_version`、`sensitivity`（v2.0，選填：`exportable`／`sensitive`／`unknown`，缺漏＝`unknown`）、`product_goals`、`target_users`、`business_requirements`、`features.required / optional / forbidden`、`constraints.technical / budget / deadline / platform`、`research_findings`、`sources[]`（`source_id`、標題、類型、位置）、`open_issues`。

非結構化文件（BRD／PRD／Markdown）可由輸入 Adapter 映射；無法映射的欄位標 `UNKNOWN`，不得由設計大師自行補造研究內容。

### 6.2 識別碼［P§6］

| 前綴 | 物件 | 範圍 |
|---|---|---|
| `REQ-` | 共同需求 | 三方案共用 |
| `SRC-` | 來源 | 共用 |
| `DEC-` | 設計決策 | 方案專屬 |
| `FR-` `UI-` `CMP-` `DATA-` `FLOW-` `RISK-` `AC-` | 功能／介面／元件／資料／流程／風險／驗收 | 方案專屬，帶方案前綴，例如 `B-FR-003` |

### 6.3 每方案必備章節［P§5］

產品概述、開發目標、目標使用者、開發限制、術語、需求、功能、非功能需求、模組結構、介面清單、UI/UX、外觀、使用者流程、系統與資料流、資料規格、初步技術、驗收標準、風險與可行性、開發範圍及順序、追溯與設計依據。

### 6.4 對外產出［P§7；T§2］

| 檔案（暫時模式位置） | 產生時機 |
|---|---|
| `temporary_output_place/<task>/<version>/Product_Design_Proposals.pdf` | 三方案驗證通過後；Gate 2 前標示內部草案 |
| `temporary_output_place/<task>/<version>/Product_Design_Proposals.md` | 同上 |
| `temporary_output_place/<task>/set_v<n>/03_prototype/PROTO-…_v<n>.html`（＋`_preview.html`、`.json`） | 選定方案後每產生一個原型版本〔v2.0〕 |
| `temporary_output_place/<task>/approved/<selection>/Approved_Design.md`（＋`.pdf`、`prototype.html`、`prototype_preview.html`、`handoff.json`） | 原型登錄＋送交（二次確認）後〔v2.0〕 |

〔補寫：子資料夾層級。提示詞允許「任務／版本子資料夾」，此處採用之；若要求根目錄直接有檔案，另行設定〕

---

## 7. 介面契約（Ports）

| Port | 方向 | 主要操作 | 暫時 Adapter |
|---|---|---|---|
| `ResearchInputPort` | 研究大師 → 設計大師 | 列出／載入研究包、送出補件請求、查詢補件狀態 | `FolderInputAdapter`（讀 `fake_researcher_agent/`；補件請求只記錄在 `design_agent/storage/`） |
| `ReviewPort` | 設計大師 ↔ 管理大師 | 送 Gate 1／Gate 2、取回審核結果 | 無暫時資料夾；隔離測試用替身，正式未就緒時回報未就緒 |
| `HumanDecisionPort` | 人類 ↔ 設計大師 | 呈現可選方案、接收選擇／混合／重做／拒絕；原型修改／登錄／換提案／送交（v2.0） | CLI 指令 |
| `DesignOutputPort` | 設計大師 → 外部 | 發布草案、發布可選方案、交接選定方案、查詢接收確認 | `FolderOutputAdapter`（寫 `temporary_output_place/`；交接只到「待接收」） |
| `LLMProviderPort` | 設計大師 → LLM | 結構化生成 | 地端：Ollama／OpenAI 相容／Mock；雲端（v2.0）：Anthropic，經分級防護 |

〔補寫：管理大師審核的暫時方式——HONG 已於 2026-12-20 決定〕管理大師正式介面完成前，`ReviewPort` 使用 **`HumanProxyReviewAdapter`（人工暫代審核）**：

- 由使用者在 CLI 輸入 Gate 1／Gate 2 的結果（通過／退回、分數、重大缺失、修正要求、補件要求），格式與正式管理大師的審核結果契約完全相同。
- 每筆審核紀錄帶 `reviewer_kind = "human_proxy"`；PDF、Markdown、`Approved_Design.md` 的審核狀態一律標示「**人工暫代管理大師審核**」，不得寫成「管理大師已審核」。
- 它是與暫時輸入／輸出 Adapter 同等級的可拆卸 Adapter：模式 `human_proxy`／`formal`／`test_double`／`disabled` 由設定選擇；日後換成正式管理大師 Agent 時，只提供實作同一 `ReviewPort` 契約的 `formal` Adapter 並改設定，核心工作流、狀態機與審核規則（85 分門檻、重大缺失一律不通過、版本綁定）不改。
- 人工暫代的審核結果仍須通過與正式審核相同的程式檢查（例如 Gate 2 有重大缺失時，即使輸入「通過」也會被拒絕）。
- 隔離測試仍使用帶測試標記的替身（`test_double`），不與人工暫代混用。

---

## 8. 驗收矩陣

### 8.1 功能驗收（AT）［P§10.1］

| ID | 情境 | 預期 | 對應 FR |
|---|---|---|---|
| AT-01 | 輸入缺關鍵欄位／欄位矛盾／格式錯誤 | 分別進 `AWAITING_RESEARCH`／標 `CONFLICT`／`INPUT_INVALID`，產生補件請求 | 01、02 |
| AT-02 | 補件：收到新研究版本 | 共同規格更新、版本遞增，重新送 Gate 1 | 01、05、15 |
| AT-03 | Gate 1 未通過 | 禁止呼叫生成 | 10 |
| AT-04 | Gate 2 未通過 | 禁止開放人類選擇 | 13、15 |
| AT-05 | 兩階段退稿循環多輪 | 每輪皆正確回到對應階段，無輪數上限 | 15、16 |
| AT-06 | Gate 2 階段補件改變共同規格 | Gate 1 失效，回 Gate 1 | 17 |
| AT-07 | 方案缺必要需求或含禁止功能 | 驗證失敗，不送審 | 12 |
| AT-08 | 三方案差異不足 | 驗證失敗並重試 | 10、12 |
| AT-09 | LLM 回傳無效 JSON／不完整 | 重試；超上限進 `GENERATION_FAILED`，不使用固定範本 | 10 |
| AT-10 | PDF 與 MD 一致性 | 主鍵、數值、狀態、版本一致 | 13、14 |
| AT-11 | PDF 中文渲染、線框圖、流程圖 | 文字可抽取且無亂碼，圖可讀 | 07、09、13 |
| AT-12 | ID 唯一性與追溯鏈 | `REQ → FR → UI/CMP → AC` 完整，無懸空參照 | 12 |
| AT-13 | 技術重試上限 | 超上限暫停並回報，不自動通過 | 10 |
| AT-14 | 敏感資訊 | Log 與產出中找不到 API Key | — |
| AT-15 | 中斷恢復 | 從持久化狀態恢復，不重生有效成果 | 17 |
| AT-16 | 非法狀態轉換 | 被拒並記錄 | 17 |
| AT-17 | 人類混合方案 | 產生新版本並重送 Gate 2 | 18 |
| AT-18 | 版本失效 | 方案變動使 Gate 2 與舊選擇失效 | 17 |
| AT-19 | 選定方案暫存與交接 | 只含選定方案；暫時模式停在 `HANDOFF_PENDING` | 20 |
| AT-20 | 接收確認 | 只有正式接收確認才進 `HANDED_OFF`；不重複交接 | 20 |
| AT-21〔v2.0〕 | 研究包分級 `unknown`／`sensitive`，已設定雲端模型 | 雲端外送次數 0，Run 路由 `local_gpu`；`exportable` 走 `cloud` | 21 |
| AT-22〔v2.0〕 | 雲端模型失敗 | Run `ERROR`＋`cloud_model_unavailable`，地端呼叫 0 次；`--onprem` 重試後走地端並記 `retry_of`；非雲端失敗不允許 `--onprem` | 21、22 |
| AT-23〔v2.0〕 | 只完成部分方案；Run 心跳停止 | Run `PARTIAL`、保留已完成方案，重試只重跑其餘；心跳逾時顯示「卡住」 | 10、23 |
| AT-24〔v2.0〕 | 選定後產生原型 | `PROTOTYPE_REVIEW`；H1～H4 通過、覆蓋對照涵蓋每條需求、示範資料標示、CSP、沙箱只給 `allow-scripts`、輸出到 `03_prototype` | 24、25、29 |
| AT-25〔v2.0〕 | 模型寫的 HTML 一直不合格 | 重產到上限後 `PROTOTYPE_FAILED`／`model_output_invalid`，不寫入可服務位置、選擇保留；重試後可回 `PROTOTYPE_REVIEW` | 24、28 |
| AT-26〔v2.0〕 | 修改原型（指示／手動 HTML） | 新版本、前一版不變、方案與 Gate 2 不變；手動 HTML 含對外連線被拒 | 25 |
| AT-27〔v2.0〕 | 換提案 | 選擇撤回、回人類選擇，可改選他案並走完 | 25 |
| AT-28〔v2.0〕 | 二次確認 | 未帶碼 `confirmation_required`、錯碼 `confirmation_mismatch`、`module:*` 被拒；同選定重送 `reused` | 26 |
| AT-29〔v2.0〕 | 登錄與送交 | 未登錄不能送交；登錄寫 `confirmed_by/at` 新版本、Run `DONE`；送交後 `HANDOFF_PENDING`，核定設計含原型資訊且不混入未選方案 | 20、27 |

### 8.2 暫時整合驗收（TMP-01～TMP-12）

完全沿用 `Temporary_Integration.md` §6，不重述。

---

## 9. 待確認事項

| # | 問題 | 本文件暫定 |
|---|---|---|
| Q1 | 原始 `Design_Master_SRS.md` v1.1 是否存在？ | 不存在，以本文件替代 |
| Q2 | 管理大師正式介面完成前，是否允許人類在 CLI 暫代審核？ | **已決定（HONG）**：允許，用可替換的 `HumanProxyReviewAdapter`，產物標示人工暫代（§7） |
| Q7 | 設計大師預設 LLM | **已決定（HONG）**：Ollama 本地 `qwen3.5:9b`（OpenAI 相容端點 `http://localhost:11434/v1`），可由 `.env` 改換 |
| Q3 | 暫時輸出要用「任務／版本」子資料夾，還是直接放在根目錄？ | 子資料夾 |
| Q4 | 關鍵缺失欄位清單 | 產品目標、目標使用者、必要功能、研究版本、至少一個來源 |
| Q5 | Gate 2 門檻 | 85/100，可設定 |
| Q6 | 三方案差異度的計算方式與門檻 | 實作時定義並寫入設定，可調整 |
| Q8〔v2.0〕 | 原型預設由程式排版（`template`）還是模型寫 HTML（`llm`）？ | 暫定 `template`（docs PROT §1.2：地端 8B 模型寫 HTML 品質未驗證）；`llm` 可由設定開啟 |
| Q9〔v2.0〕 | 雲端模型是否啟用、用哪個模型 | 預設停用；啟用時 `claude-opus-5-5`；**未以真實金鑰測試**（不做付費呼叫） |
| Q10〔v2.0〕 | 心跳間隔與卡住容忍時間 | 15 秒／45 秒（docs 假設值），可設定 |

---

## 10. 與 docs 的偏離（提議／待確認）〔v2.0〕

| # | docs 規定 | 本工具做法 | 理由 |
|---|---|---|---|
| D1 | 產原型前提為「概念書」（FR-PROT-01） | 以 Gate 1 通過的共同規格對應概念書 | 設計大師沒有概念書物件；共同規格扮演同一角色（名稱沿用） |
| D2 | 3 個視覺提案先選，再產互動原型（FR-PROT-02） | 3 個完整設計預案（含視覺提案摘要）經 Gate 2 後選定 | 保留原流程與第二道審核 |
| D3 | 原型由模型寫 HTML（Run 2 `gen_html`） | 預設程式排版，`llm` 模式可選 | 見 Q8 |
| D4 | 原型由獨立來源提供（FR-PROT-10、ADR-012） | 單機檔案＋`srcdoc` 沙箱 iframe＋CSP | 本工具不架伺服器 |
| D5 | 免註冊分享連結（FR-PROT-15） | 不做 | 範圍外 |
| D6 | 送去測試＝開 1→100 新專案，必要時同時記「推進」（FR-PROT-14、19） | 送交開發大師；不寫方向決策 | 方向決策屬 DIRC，不在設計大師 |
| D7 | 心跳逾時轉 `ERROR` 並通知發起人（FR-PROT-17） | 讀取時推算「卡住」，在 `status` 顯示，不改狀態、不發通知 | 單機 CLI 無背景監控程序與通知通道 |
| D8 | Run／checkpoint 由 LangGraph＋PostgreSQL（ADR-002） | JSON 持久化＋階段快取接續 | HONG 指示維持 CLI 與 JSON |
| D9 | 二次確認由 API 帶 `confirmation` 物件 | CLI 確認碼（內容雜湊），不符即拒 | 同一檢查邏輯的 CLI 形式 |

---

## 版本記錄

| 版本 | 日期時間 | 作者 | 說明 |
|---|---|---|---|
| v1.1-TEMP | 2026-12-20 14:17 | HONG | 原始 SRS 缺失，依建置提示詞 v1.3 與暫時整合規格 v1.2 補寫的暫時替代版，待確認 |
| v1.1-TEMP-r1 | 2026-12-20 | HONG | 加入人工暫代管理審核（可替換 Adapter）與預設 LLM（Ollama qwen3.5:9b） |
| v1.1-TEMP-r2 | 2026-12-21 | HONG | FR-DM-12 禁止功能比對修正（排除否定語境、只看功能本身）；違規時三案全部重建；驗證警告寫入內部草案 |
| v2.0-TEMP | 2026-12-22 | HONG | 依 `ai-product-design/docs` 重新對齊：資料分級與模型路由、改用地端重試、Run 紀錄與心跳、PARTIAL、選定後產生互動原型（H1～H5、覆蓋對照、沙箱預覽、修改循環、登錄）、三個人工把關點二次確認、送交需已登錄原型、色票規則；新增 FR-DM-21～30、AT-21～29、§10 偏離表。名稱沿用設計大師原名 |
