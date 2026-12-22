# 設計大師｜暫時資料接收與輸出介面說明

版本：1.2（2026-12-20；新增可獨立拆卸、改造、替換及驗收的強制契約）  
用途：獨立開發設計大師期間的暫時資料交換規格。與 `Design_Master_Implementation_Prompt.md` 及 `Design_Master_SRS.md` 配套使用。

## 1. 使用者已確認的額外要求

> 先暫時設計接收端會從 fake_researcher_agent 資料夾接收研究大師的資料，並將輸出的 3 版本結果放在 temporary_output_place 資料夾。使用者挑中的設計產物才是給開發大師。

使用者已確認原句中的「開發大師的資料」是筆誤，真正的輸入資料來源為研究大師。**暫時接收端只讀取使用者實際放置的研究大師已處理之資料、規格與來源標記，不偽造研究成果。** 正式流程固定為研究大師提供研究資料與共同規格，開發大師接收經管理大師兩階段審核且由使用者選中的設計成果。臨時目錄名稱不代表已有任何另一個自主 Agent。

## 2. 專案目錄與暫時交換目錄

唯一開發目標為 `design_agent/`；本次採三個目錄同層的配置，便於日後移除臨時銜接層。路徑由專案或工作區根目錄解析，而非依賴終端機啟動位置。

```text
<workspace>/
├── design_agent/
│   ├── Design_Master_Implementation_Prompt.md
│   ├── Design_Master_SRS.md
│   ├── Temporary_Integration.md
│   ├── Agent 原始碼、設定、依賴、執行入口及測試
│   └── storage/                        # 任務、版本及選中方案暫存（示意）
├── fake_researcher_agent/              # 由使用者放入研究大師已處理的真實資料與規格
│   └── <實際輸入文件>
└── temporary_output_place/             # 暫時三方案輸出位置
    ├── Product_Design_Proposals.pdf     # 三種方案的人類閱讀文件
    ├── Product_Design_Proposals.md     # 三種方案的 AI 可解析規格
    ├── 03_prototype/PROTO-…_v<n>.html   # v2.0：選定方案後的互動原型（每版一檔）
    └── Approved_Design.md              # 通過兩階段審核、選擇、原型登錄並送交後才生成
```

以上 `storage/` 為推薦位置；可在 `design_agent/` 內依實際架構調整。三個預案收錄於同一 PDF 及同一 Markdown，保留方案 A/B/C 識別碼與自主設計結果。多任務或多版本可在暫時輸出根目錄下增加可追蹤子資料夾，不能將不同版本混用或將未審方案偽裝成已通過。

## 3. 暫時接收端

| 項目 | 暫時要求 |
|---|---|
| 目錄 | `fake_researcher_agent/` |
| 輸入 | 使用者實際提供的研究大師已處理之資料、規格、既有研究文件及來源標記。具體檔名及文件格式可配合研究大師最終介面，結構化資料應符合 SRS 的 Schema 或經 Adapter 手動映射。 |
| 功能 | 以可替換的資料接收 Adapter 枚舉、讀取、驗證並載入資料；確認專案／任務及研究版本、來源，不改寫上游原檔。 |
| 無輸入／缺失 | 明確進入等待研究、回報缺失；不得自動生成假研究資料或冒充另一個 Agent 提供資料。 |
| 補件 | 管理大師退回要求補資料時，正式流程向研究大師 Agent 發出請求；暫時獨立模式記錄補件請求，等待使用者把補充真實資料放入指定目錄。 |

本次僅實作設計大師。`fake_researcher_agent/` 並非需要開發的假研究大師，也不是測試資料生成器。可建立空目錄及說明放入方式，但不得憑空新增研究結果。

## 4. 暫時輸出端

暫時輸出 Adapter 必須將三種不同版本的設計預案輸出至 `temporary_output_place/`。至少產出 `Product_Design_Proposals.pdf` 與 `Product_Design_Proposals.md`；兩者須源自同一份 Canonical Specification，三方案及其設計策略不得被寫死。

- 第一階段管理大師審核研究資料／共同規格未通過前，不生成三方案。
- 生成後的 PDF／Markdown 在第二階段審核通過前只能供內部審核；不可因存在檔案就視為可供人類決策。
- 第二階段整組三方案通過，且第一階段審核版本仍有效後，方可提供人類審核與挑選。
- 使用者確認選中方案後，設計大師將選中方案完整規格與兩階段審核紀錄、版本、使用者選擇暫存在 `design_agent/` 內，隨即產生互動原型；設計師確認登錄原型並送交（皆二次確認）後，再生成 `temporary_output_place/Approved_Design.md`（附原型檔）供後續交接。
- 正式流程由設計大師移交開發大師 Agent；暫時交換目錄提供檔案不等於開發大師已確認收取，不得標記假交接成功。
- 隔離測試產物及審核結果必須有明確測試標記；不能冒充正式完成、正式管理批准或人類選擇。

## 5. 可移除的暫時整合層

**兩個暫時端點必須可分別拆卸、替換與改造，而不是只將兩個目錄位置做成參數。** 核心工作流只使用版本化資料模型、穩定交換契約及抽象介面，不直接依賴上述目錄名稱、硬編碼路徑、目錄讀寫程式或臨時專屬套件。

### 5.1 架構責任分離

```text
研究大師（暫時或正式）
          ↓
可替換的研究輸入介面 ← FolderInputAdapter（臨時）
          ↓
設計大師核心：規格化、雙階段審核、三方案、驗證、版控、暫存
          ↓
可替換的設計輸出／交接介面 ← FolderOutputAdapter（臨時）
          ↓
暫時輸出目錄／正式開發大師接收端
```

| 層級 | 強制責任 |
|---|---|
| 核心工作流 | 只處理經驗證的版本化資料、設計、審核閘門、狀態及選定方案；不直接讀寫兩個暫時交換目錄。 |
| 輸入契約／Port | 接收研究大師提供的資料、來源與版本、回報輸入錯誤、發出或記錄補件請求。 |
| 輸出契約／Port | 提交三方案草案及狀態，提供使用者已選定方案的交接及可辨識接收結果；可按需要再拆為草案輸出和正式交接。 |
| 暫時輸入 Adapter | 僅處理 `fake_researcher_agent/` 的掃描、讀取、格式映射與錯誤；不實作核心業務規則，不依賴暫時輸出 Adapter。 |
| 暫時輸出 Adapter | 僅處理 `temporary_output_place/` 的文件寫入及暫時交接結果；不能自行批准，不依賴暫時輸入 Adapter。 |
| 組裝入口與設定 | 注入兩個可替換 Adapter、解析目錄與選擇模式；核心模組不直接 import 臨時 Adapter。 |
| 持久化層 | 在 `design_agent/` 內保存任務、版本、審核、選定方案及交接狀態，與臨時交換目錄獨立。 |

建議的程式位置（名稱與內部目錄可依現有架構調整）：

```text
design_agent/
├── core/                        # 核心工作流與資料模型
├── ports/                       # 可替換介面契約
├── adapters/
│   └── temporary/
│       ├── folder_input.py      # 可獨立移除
│       └── folder_output.py     # 可獨立移除
├── config/                      # 各 Adapter 獨立模式與路徑設定
├── storage/                     # 核心持久化及選定方案暫存
└── tests/
```

`FolderInputAdapter`、`FolderOutputAdapter` 與上方檔名是推薦名稱，而非固定實作；實質上的獨立邊界與可替換契約是必須達成的要求。

### 5.2 獨立切換與拆卸規則

- 輸入端與輸出端應能透過設定各自選擇暫時、正式或停用模式；可一端正式、一端暫時，無須同時替換。
- 切換只需提供實作相同契約的 Adapter，更新組裝入口或設定。不得改寫三方案生成、文件渲染、審核／版本／暫存及主要工作流。
- 移除或停用臨時實作後，核心程式不得再直接 import 其模組、載入其專屬依賴或讀寫已停用的臨時目錄。正式 Adapter 尚未提供時，應明確等待或回報未配置，不得自動回退到未啟用的臨時介面、捏造輸入或表示交接成功。
- 拆卸指程式銜接層的停用、替換或移除，不代表刪除 `fake_researcher_agent/`、`temporary_output_place/` 或裡面的使用者資料。保留研究資料、歷史輸出、版本、審核及選定方案，待明確要求才進行資料遷移或清理。

### 5.3 後續改造步驟

正式整合時：

1. 將暫時讀取資料夾的 Adapter 切換為研究大師 Agent 資料交換介面。
2. 補件請求及研究回覆同樣改由正式研究大師介面。
3. 管理大師的生成前與生成後審核仍使用正式管理介面，測試替身退出正式流程。
4. 選定方案移交切換至開發大師 Agent 的正式接收介面及接收確認。
5. 停用或移除暫時交換層，不重寫設計、驗證、文件生成、版本及狀態機等核心模組。
6. 在 README 記錄兩個 Adapter 的實際檔案位置、介面契約與欄位、設定項、正式替代方式、暫存及歷史狀態的保留和回復步驟；執行拆卸驗收案例後再視為完成。

## 6. 額外驗收條件

| ID | 驗收情境 | 預期結果 |
|---|---|---|
| TMP-01 | 檢查專案目錄 | 設計大師的程式、依賴、設定、測試及文件都在 `design_agent/` 裡，未建立其他自主 Agent。 |
| TMP-02 | 將實際資料放入 `fake_researcher_agent/` | 能讀取、識別來源版本及驗證結構；不改寫原檔。 |
| TMP-03 | 輸入目錄空白或缺少關鍵資料 | 回報等待資料或補件；不得假造研究成果或繼續正式生成。 |
| TMP-04 | 有效輸入、第一階段通過、完成自主生成 | 於 `temporary_output_place/` 生成三方案 PDF/MD；內容同源，審核狀態真實。 |
| TMP-05 | 第二階段未通過 | 暫時目錄的草案不得進入人類選擇流程；記錄管理退回及補件。 |
| TMP-06 | 第二階段通過，人類確認選定 | 暫存選定方案，生成只包含它的交接文件；開發大師接收未確認時仍為待交接。 |
| TMP-07 | 切換至正式 Agent Adapter | 核心 Agent 可保持原有功能，暫時目錄讀寫介面可停用。 |
| TMP-08 | 暫時輸入改用符合相同契約的替代 Adapter，輸出仍維持暫時模式 | 核心業務模組無須修改，輸出 Adapter 仍能運作；不存取已停用的暫時輸入目錄。 |
| TMP-09 | 暫時輸出改用符合相同契約的替代 Adapter，輸入仍維持暫時模式 | 核心業務模組無須修改，輸入 Adapter 仍能運作；不存取已停用的暫時輸出目錄。 |
| TMP-10 | 在隔離測試中移除兩個臨時 Adapter 模組並提供實作相同契約的替代端點 | 核心 Agent 能啟動，依原規則完成隔離工作流；不需將臨時檔案、路徑或套件重新加入。不得將隔離測試標記為正式 Agent 整合。 |
| TMP-11 | 停用一端且尚無可用正式替代端點 | 系統明確等待或回報未配置，不讀寫已停用目錄、不假造資料、不跳過審核、不假裝交接成功。 |
| TMP-12 | 切換端點前有歷史任務、已批准選擇或待交接狀態 | 切換後仍可恢復有效狀態及版本，不重複交接、不刪除使用者輸入及歷史輸出。 |

實作者必須實際執行上述新增拆卸驗收，保存可核對的測試結果；不允許只用架構圖或文字說明代替功能驗證。

本文件只描述暫時接收、輸出與可移除整合需求，不等同於這些功能已實作或已通過測試。

---

## 7. 實作對照（2026-12-20 補充，與程式保持一致）

> 本節由實作時加入，記錄上述要求在 `design_agent/` 中的實際位置。§1～§6 的原始規格未改動。

### 7.1 檔案位置

| 項目 | 位置 |
|---|---|
| 交換契約 | `design_master/ports/contracts.py`：`ResearchPackage`、`SupplementRequest`／`SupplementAck`、`ReviewRequest`／`ReviewResult`、`PublishRequest`／`PublishResult`、`HandoffPackage`／`HandoffResult`，皆含 `contract_version`、任務 ID、版本與 `is_test` |
| 抽象介面（Port） | `design_master/ports/__init__.py`：`ResearchInputPort`、`ReviewPort`、`DesignOutputPort`、`LLMProviderPort` |
| 暫時輸入 Adapter | `design_master/adapters/temporary/folder_input.py`：`FolderInputAdapter`（只讀） |
| 暫時輸出 Adapter | `design_master/adapters/temporary/folder_output.py`：`FolderOutputAdapter`（只寫，交接停在 `pending_receipt`） |
| 人工暫代管理審核 | `design_master/adapters/review/human_proxy.py`：`HumanProxyReviewAdapter`（`reviewer_kind = human_proxy`） |
| 正式端點佔位 | `design_master/adapters/formal/not_ready.py`（未就緒時回報，不讀暫時目錄） |
| 停用模式 | `design_master/adapters/disabled.py` |
| 組裝入口 | `design_master/bootstrap.py`：依 `config/adapters.json` 以字串路徑動態載入，唯一知道 Adapter 類別的地方 |
| 設定 | `.env`：`RESEARCH_INPUT_MODE`／`DESIGN_OUTPUT_MODE`／`REVIEW_MODE`、`RESEARCH_INPUT_DIR`／`DESIGN_OUTPUT_DIR`（相對 `design_agent/` 解析） |
| 持久化 | `storage/tasks/<task>/`（任務、研究快照、共同規格、方案組、審核、補件、選定方案、生成快取）；`storage/review_proxy/`（人工審核請求與結果） |

### 7.2 資料映射

| 暫時目錄內容 | 對應契約欄位 |
|---|---|
| `research_manifest.json` 的 `project_id`／`task_id`／`research_version`／`produced_by` | `ResearchPackage` 同名欄位 |
| `sources[].file` 指向的文字檔 | `SourceDocument`（含 SHA-256、來源位置） |
| `structured_file`（選填） | `StructuredResearch`；未提供時由核心以 LLM 抽取並標 INFERRED |
| 輸出 `<task>/set_v<n>/01_internal_draft/`、`02_for_selection/`、`03_prototype/` | `PublishRequest.stage` = `internal_draft`／`for_selection`／`prototype`（v2.0） |
| 輸出 `<task>/approved/<selection_id>/Approved_Design.md`（＋`prototype.html`） | `HandoffPackage.documents`；v2.0 另帶 `prototype_id`、`prototype_version`、`prototype_sha256`、`decided_by` |

暫時模式下，補件請求只保存在 `storage/tasks/<task>/supplements/`，不會寫入 `fake_researcher_agent/`。

### 7.3 切換、遷移與回復

1. 實作新 Adapter（同一 Port、同一契約）→ 在 `config/adapters.json` 登記 → 改 `.env` 的模式。核心程式不需修改。
2. 切換前後的任務、版本、審核、選擇、待交接狀態都在 `storage/`，不受影響；交換目錄裡的資料不會被刪除。
3. 回復：把模式改回 `temporary`。待交接的任務執行 `handoff-status` 會以同一選擇重送，不會重複交接。

### 7.4 驗收證據

TMP-01～TMP-12 都有自動化測試：`tests/test_architecture.py`（TMP-01）、`tests/test_temporary_integration.py`（TMP-02～12），以及 `tests/test_workflow.py` 的交接測試（TMP-06）。所有替代端點都是帶測試標記的隔離替身（`tests/doubles.py`），**不代表**已與正式研究大師、管理大師或開發大師整合。
