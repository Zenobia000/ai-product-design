# 產品設計預案｜PANACEA / PANACEA-001

> **文件狀態：測試產物（隔離測試，非正式結果）：已通過兩道管理審核，可供使用者審核與挑選**

> ⚠️ 本文件為隔離測試產物，內容、審核與選擇都不是正式結果。

## 文件資訊

| 項目 | 值 |
|---|---|
| 專案 | PANACEA |
| 任務 | PANACEA-001 |
| 研究版本 | R1 |
| 共同規格版本 | v1（412f12ddc5b28ef7） |
| 方案組版本 | v1（febcfb708a3a5580） |
| LLM 模型 | qwen3.5:9b |
| 產生時間 | 2026-12-20T16:05:47+08:00 |

## 審核狀態

| 審核 | 狀態 | 審核者 | 分數 | 請求 ID | 時間 | 意見 |
|---|---|---|---|---|---|---|
| 第一道 | 通過 | 人工暫代管理大師審核 | — | REV-3e896aee32a4 | 2026-12-20T15:55:11+08:00 | 使用者 HONG 指示：暫時人工判讀預設全通過 |
| 第二道 | 通過 | 人工暫代管理大師審核 | 90.0 | REV-d61c3a71df2a | 2026-12-20T16:05:45+08:00 | 使用者 HONG 指示：暫時人工判讀預設全通過（分數為預設值，非實際評分） |

## 共同規格摘要

**產品目標**

- GOAL-001 單鍋人工看顧時間從 6～8 小時降到 30 分鐘以內 ［CONFIRMED；SRC-001］
- GOAL-002 報廢率從約 18% 降到 5% 以下 ［CONFIRMED；SRC-001］
- GOAL-003 每一批的原料、溫度曲線與檢測結果都可追溯 ［CONFIRMED；SRC-001］
- GOAL-004 經驗淺的學徒也能穩定釀出合格品 ［CONFIRMED；SRC-001, SRC-002］

**目標使用者**

- USR-001 工坊煉金師：主要操作者，懂配方，想減少顧火時間 ［CONFIRMED；SRC-001, SRC-002］
- USR-002 煉金學徒：經驗淺，需要步驟提示與具體的錯誤說明 ［CONFIRMED；SRC-001, SRC-002］
- USR-003 工坊老闆：關心產量、報廢率與原料成本 ［CONFIRMED；SRC-001, SRC-002］
- USR-004 公會品管員：抽查批次紀錄，只需要可靠的匯出 ［CONFIRMED；SRC-001, SRC-002］

**需求**

| ID | 優先級 | 內容 | 狀態 | 來源 |
|---|---|---|---|---|
| REQ-001 | must | 使用者選擇配方後，機器自動完成加熱、投料、攪拌、熟成 | CONFIRMED | SRC-001 |
| REQ-002 | must | 辨識原料包種類與效期，不符或過期時拒絕啟動 | CONFIRMED | SRC-001 |
| REQ-003 | must | 即時監測溫度、魔力濃度與液面，異常時自動降溫停機並警示 | CONFIRMED | SRC-001, SRC-002 |
| REQ-004 | must | 每批完成後自動品質檢測，合格才裝瓶，不合格隔離並記錄原因 | CONFIRMED | SRC-001 |
| REQ-005 | must | 每批產生不可竄改的完整批次紀錄，可一鍵匯出給公會品管員 | CONFIRMED | SRC-001, SRC-002 |
| REQ-006 | must | 顯示目前步驟、剩餘時間與即時數值，並可暫停、手動介入與緊急停止 | CONFIRMED | SRC-002 |
| REQ-007 | should | 煉金師可建立與調整自訂配方，並先小量試釀 | CONFIRMED | SRC-001 |
| REQ-008 | should | 工坊老闆可查看產量、報廢率與原料用量統計 | CONFIRMED | SRC-001, SRC-002 |
| REQ-009 | should | 原料包庫存不足時提醒補貨 | CONFIRMED | SRC-001 |
| REQ-010 | should | 可用手機遠端查看釀造狀態 | CONFLICT | SRC-002 |

**禁止功能**

- FBD-001 自動診斷疾病或推薦用藥
- FBD-002 成品對外販售或線上商店
- FBD-003 原料種植或採集管理

**限制**

| ID | 類別 | 硬限制 | 內容 | 狀態 |
|---|---|---|---|---|
| CON-001 | budget | 是 | 研發總預算 1,200 萬艾爾瓦幣，含硬體打樣 | CONFIRMED |
| CON-002 | deadline | 是 | 14 個月內完成可量產機型 | CONFIRMED |
| CON-003 | platform | 是 | MVP 操作介面為機台 10 吋觸控面板，不開發手機 App | CONFIRMED |
| CON-004 | legal | 是 | 符合《艾爾瓦煉金器具安全規範》：過熱自動斷電、魔力外洩偵測、緊急停止鍵 | CONFIRMED |
| CON-005 | technical | 是 | 必須可完全離線運作，資料可之後再同步 | CONFIRMED |
| CON-006 | legal | 是 | 批次紀錄至少保存 3 年 | CONFIRMED |

## 方案 B：模組化物理引導系統

- 方案版本：v1（generated）
- 核心策略：將抽象的數位指令轉化為實體的物理引導機制。機台周邊配備可移動的實體擋板、感測燈號與機械式計時器，輔助學徒進行操作。

核心策略是透過「物理阻斷」來防止人為錯誤：若原料包效期不符或溫度異常，系統會自動啟動機械鎖扣拒絕加熱；熟成階段則透過實體光環指引調整位置以維持恆溫。
- 設計理由：此方向針對 USR-002 (學徒) 與 GOAL-004 (經驗淺者穩定操作)，並解決 FND-002 (熟成失敗多因溫差)。它將複雜的軟體邏輯轉化為直觀的物理互動，降低對螢幕的依賴。

需求對應：REQ-001, REQ-002, REQ-003, GOAL-004, USR-002
- 取捨：機台體積較大且重量增加 (需包含機械鎖扣與實體導引裝置)，可能影響搬運便利性。；維護成本較高，機械部件需要定期潤滑與更換，增加營運支出。
- 與其他方案的差異：介面結構：混合式介面，結合 10 吋觸控螢幕與機台周邊的物理感測燈號、實體擋板與機械開關。；使用者流程：強調「觸覺回饋」，操作錯誤時會有物理阻擋而非僅是螢幕警示。；資料處理：溫度曲線以實體旋轉齒輪或磁鐵吸附環顯示當前狀態，降低對即時圖表的依賴
- 最適合：適用於噪音大、網路斷訊頻繁或使用者較不習慣看複雜圖表（如年長學徒）的傳統工坊環境。適合重視「操作容錯率」與「實體安全感」的場景。

### B.1 產品概述

本方案「模組化物理引導系統」透過混合式介面（10 吋觸控螢幕結合實體擋板、感測燈號與機械計時器），將數位指令轉化為直觀的物理互動，大幅降低對螢幕的依賴。核心策略在於利用「物理阻斷」機制，當原料效期不符或溫度異常時，系統直接啟動機械鎖扣拒絕加熱，並透過實體光環指引熟成階段的調整位置。此設計專為經驗淺的學徒打造，將複雜的軟體邏輯轉化為觸覺與視覺的物理回饋，確保在無網路環境下仍能嚴格遵守安全規範。

### B.2 開發目標

- FR-01: 建立實體物理阻斷機制，防止因原料錯誤或溫度異常導致的人為操作失誤。
- FR-02: 開發混合式介面系統，讓使用者透過觸覺回饋（實體擋板、機械開關）與視覺指引（感測燈號）直觀掌握狀態。
- FR-03: 實現熟成階段的恆溫維持機制，利用實體旋轉齒輪或磁鐵吸附環顯示溫度曲線狀態。

### B.3 目標使用者

- USR-002 (煉金學徒)
- USR-001 (工坊煉金師)

### B.4 開發限制與遵守方式

| 限制 | 內容 | 類別 | 硬限制 | 本方案遵守方式 |
|---|---|---|---|---|
| CON-001 | 研發總預算 1,200 萬艾爾瓦幣，含硬體打樣 | budget | 是 | 嚴格控制硬體成本：採用標準化工業級馬達與感測器模組，避免客製化昂貴零件；軟體團隊使用開源框架以降低授權費用。 |
| CON-002 | 14 個月內完成可量產機型 | deadline | 是 | 採用並行開發模式，先完成核心控制模組 (MOD-4, MOD-5) 的原型，再進行介面整合；設定每週里程碑以追蹤進度。 |
| CON-003 | MVP 操作介面為機台 10 吋觸控面板，不開發手機 App | platform | 是 | 完全放棄手機 App 開發資源，將預算與人力集中於優化 10 吋觸控面板的實體互動邏輯（實體擋板、機械計時器）。 |
| CON-004 | 符合《艾爾瓦煉金器具安全規範》：過熱自動斷電、魔力外洩偵測、緊急停止鍵 | legal | 是 | 硬體設計內建過熱斷電保護電路與緊急停止開關；軟體層增加魔力外洩偵測邏輯，確保符合安全規範。 |
| CON-005 | 必須可完全離線運作，資料可之後再同步 | technical | 是 | 系統架構設計為純離線運作（Local-first），所有資料庫儲存在機台本地 SSD，網路連線僅用於後續選選性同步，不依賴雲端服務。 |
| CON-006 | 批次紀錄至少保存 3 年 | legal | 是 | 批次紀錄寫入時即採用硬體加密模組（如 TPM 或類似原理），確保資料在機台內保存至少 3 年且不可篡改。 |

### B.5 術語

| 術語 | 英文 | 定義 |
|---|---|---|
| 原料包 | Ingredient Pack | 預先配好、帶批號與效期的原料包裝 |
| 批次紀錄 | Batch Record | 每一鍋的配方、原料、溫度曲線、檢測結果與操作者紀錄 |
| 熟成 | Maturation | 釀造最後的恆溫靜置階段，對溫度最敏感 |
| 萬靈藥 | Panacea | 虛構的通用恢復藥水 |
| 魔力濃度 | Mana Concentration | 藥液中魔力的含量指標 |

### B.6 需求對應

| 需求 | 優先級 | 內容 | 對應功能 |
|---|---|---|---|
| REQ-001 | must | 使用者選擇配方後，機器自動完成加熱、投料、攪拌、熟成 | B-FR-007 |
| REQ-002 | must | 辨識原料包種類與效期，不符或過期時拒絕啟動 | B-FR-001 |
| REQ-003 | must | 即時監測溫度、魔力濃度與液面，異常時自動降溫停機並警示 | B-FR-003、B-FR-008 |
| REQ-004 | must | 每批完成後自動品質檢測，合格才裝瓶，不合格隔離並記錄原因 | B-FR-004 |
| REQ-005 | must | 每批產生不可竄改的完整批次紀錄，可一鍵匯出給公會品管員 | B-FR-005、B-FR-009 |
| REQ-006 | must | 顯示目前步驟、剩餘時間與即時數值，並可暫停、手動介入與緊急停止 | B-FR-002、B-FR-006 |
| REQ-007 | should | 煉金師可建立與調整自訂配方，並先小量試釀 | — |
| REQ-008 | should | 工坊老闆可查看產量、報廢率與原料用量統計 | — |
| REQ-009 | should | 原料包庫存不足時提醒補貨 | B-FR-010 |
| REQ-010 | should | 可用手機遠端查看釀造狀態 | — |

### B.7 功能

| ID | 功能 | 說明 | 需求 | 優先級 | 類型 | 狀態 |
|---|---|---|---|---|---|---|
| B-FR-001 | 實體原料效期與種類驗證鎖扣 | 機台側邊配備實體擋板與磁吸式感測器，讀取原料包上的物理標籤或 QR Code。若效期不符、種類錯誤或過期，機械結構將自動鎖定投料口並亮紅燈警示，拒絕啟動加熱程序。 | REQ-002 | must | background | CONFIRMED |
| B-FR-002 | 混合式操作介面與觸覺回饋系統 | 整合 10 吋觸控螢幕與周邊實體控制元件。螢幕顯示簡化步驟，而錯誤狀態透過實體擋板無法插入、機械開關無法旋轉等物理阻斷來傳達，而非僅靠彈出視窗。 | REQ-006 | must | ui | CONFIRMED |
| B-FR-003 | 實體化溫度曲線與熟成指引環 | 在機台頂部或側邊設置實體旋轉齒輪組或磁鐵吸附環，其旋轉角度或吸附位置對應當前熟成階段的目標溫度。若溫度偏離，物理結構會產生摩擦阻擋或燈號改變，引導學徒調整位置以維持恆溫。 | REQ-003 | must | ui | CONFIRMED |
| B-FR-004 | 自動品質檢測與物理隔離裝置 | 批次完成後，系統觸發內部感測器進行檢測。不合格品會由機械臂或滑蓋自動移入隔離區（次級藥水區或銷毀區），並鎖死出料口，防止誤取不合格成品。 | REQ-004 | must | background | CONFIRMED |
| B-FR-005 | 不可竄改的批次紀錄生成模組 | 系統於離線模式下即時寫入批次紀錄（配方、原料批號、溫度曲線數據點、檢測結果），並透過硬體加密封裝，確保資料可追溯且無法被惡意修改。 | REQ-005 | must | background | CONFIRMED |
| B-FR-006 | 即時狀態顯示與緊急停止物理鍵 | 螢幕持續顯示目前步驟、剩餘時間（機械計時器同步）與即時數值。機台配備大型實體緊急停止按鈕，按下後立即斷電並解除加熱鎖扣。 | REQ-006 | must | ui | CONFIRMED |
| B-FR-007 | 自動加熱、投料與攪拌控制序列 | 驗證原料無誤後，系統依序啟動加熱、投料口開啟、攪拌馬達運轉，全程無人工介入需求，直到熟成階段。 | REQ-001 | must | background | CONFIRMED |
| B-FR-008 | 異常降溫與停機保護機制 | 當魔力濃度或液面偵測到異常時，系統自動啟動冷卻循環並停止加熱，同時透過實體警示燈號（如旋轉紅燈）發出警報。 | REQ-003 | must | background | CONFIRMED |
| B-FR-009 | 離線批次紀錄匯出介面 | 提供 USB 或專用卡槽，讓公會品管員可將加密的批次紀錄實體讀取並匯出，無需網路連線。 | REQ-005 | must | ui | CONFIRMED |
| B-FR-010 | 原料庫存低水位實體警示燈 | 當特定原料包存量低於閾值時，機台側邊對應位置的 LED 燈號改為閃爍黃色，提醒補充貨品。 | REQ-009 | should | ui | CONFIRMED |

### B.8 非功能需求

| ID | 類別 | 場景 | 指標 | 目標 | 驗證方式 | 狀態 |
|---|---|---|---|---|---|---|
| B-NFR-001 | performance | 系統在無網路環境下進行連續批次製作與資料記錄。 | 資料同步延遲（離線寫入至讀取） | < 50ms (本地硬體存取) | 透過離線測試確認 USB 匯出速度符合標準，且無網路連線時不中斷運作。 | CONFIRMED |
| B-NFR-002 | reliability | 機台發生過熱或魔力外洩緊急狀況。 | 斷電與停機反應時間 | < 100ms | 模擬故障注入測試，確認實體斷電開關與軟體保護機制能在規定時間內啟動。 | CONFIRMED |
| B-NFR-003 | security | 防止未經授權修改批次紀錄。 | 資料完整性保護等級 | 符合《艾爾瓦煉金器具安全規範》加密標準，且無法透過軟體介面修改歷史數據。 | 嘗試修改紀錄檔並檢查數位簽章是否失效，確保修改失敗或觸發警示。 | CONFIRMED |
| B-NFR-004 | maintainability | 實體機械部件維護與更換。 | 平均故障間隔 (MTBF) 預估 | UNKNOWN (待硬體打樣後評估) | 根據供應商提供的機械組件規格書進行推論。 | INFERRED |
| B-NFR-005 | usability | 學徒首次操作並完成熟成階段調整。 | 學習曲線所需時間 | < 30 分鐘 (包含實體指引熟悉) | 使用者測試：新進學徒在無指導下，透過實體光環與擋板指引，能在 30 分鐘內正確完成熟成階段操作。 | CONFIRMED |
| B-NFR-006 | budget | 整體專案開發成本控制。 | 研發總預算消耗 | <= 1,200 萬艾爾瓦幣 | 財務部門審核硬體打樣與軟體開發開支，確保不超過上限。 | CONFIRMED |

### B.9 模組結構

| ID | 模組 | 職責 | 功能 |
|---|---|---|---|
| B-MOD-001 | 物理驗證與阻斷模組 | 處理原料辨識、效期檢查及投料口的機械鎖定邏輯。 | B-FR-001 |
| B-MOD-002 | 混合式互動介面模組 | 整合 10 吋觸控螢幕與周邊實體開關、擋板、燈號的驅動與狀態同步。 | B-FR-002、B-FR-006、B-FR-009、B-FR-010 |
| B-MOD-003 | 實體化監控與熟成指引模組 | 控制旋轉齒輪、磁鐵吸附環的馬達與感應器，將溫度數值轉化為物理位置。 | B-FR-003 |
| B-MOD-004 | 自動化流程執行模組 | 管理加熱、投料、攪拌的順序控制與狀態機。 | B-FR-007 |
| B-MOD-005 | 安全保護與異常處理模組 | 監控溫度、魔力濃度與液面，執行降溫、停機及緊急斷電邏輯。 | B-FR-008 |
| B-MOD-006 | 品質檢測與隔離模組 | 執行自動檢測演算法，並控制機械臂或滑蓋進行成品隔離。 | B-FR-004 |
| B-MOD-007 | 資料記錄與匯出模組 | 處理批次紀錄的加密寫入、離線儲存與 USB 匯出邏輯。 | B-FR-005、B-FR-009 |

### B.10 介面清單

| ID | 介面 | 用途 | 功能 | 元件 | 視窗 |
|---|---|---|---|---|---|
| B-UI-001 | 主操作面板 (Main Control Panel) | 整合投料、加熱控制與熟成指引的核心畫面。 | B-FR-002、B-FR-003、B-FR-006 | B-CMP-001、B-CMP-002、B-CMP-003、B-CMP-004 | desktop 1440x900 |
| B-UI-002 | 庫存低水位警示畫面 (Inventory Alert) | 顯示原料庫存狀態並提供物理警示燈號資訊。 | B-FR-010 | B-CMP-005、B-CMP-006 | desktop 1440x900 |
| B-UI-003 | 批次紀錄與匯出介面 (Batch Record & Export) | 不可竄改的批次紀錄生成與離線匯出。 | B-FR-005、B-FR-009 | B-CMP-007、B-CMP-008 | desktop 1440x900 |

### B.11 UI/UX 與線框圖

#### B-UI-001 主操作面板 (Main Control Panel)

整合投料、加熱控制與熟成指引的核心畫面。

```text
+-----------------------------------+-----------------------------------+
|左側投料區 [CMP-001]               |中央狀態與控制區 [CMP-002,CMP-003] |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
|                                   |                                   |
+-----------------------------------+-----------------------------------+
|右側熟成指引區 [CMP-004]                                               |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
+-----------------------------------------------------------------------+
```

操作狀態：

- **default**：原料驗證通過 (鎖扣開啟)，顯示正常加熱序列，熟成指引環位於目標位置。
- **loading**：系統啟動中，機械式計時器倒數，實體擋板未鎖定。
- **empty**：無原料投入，投料區顯示警告，禁止啟動加熱序列。
- **error**：效期不符或溫度異常，鎖扣機械結構視覺化鎖定，緊急停止鍵變為高亮紅色。

<details><summary>版面結構資料（可供 Figma 重建）</summary>

```json
{
 "screen_id": "B-UI-001",
 "viewport": "desktop 1440x900",
 "grid": {
  "columns": 12
 },
 "regions": [
  {
   "name": "左側投料區",
   "x": 0,
   "y": 0,
   "w": 6,
   "h": 12,
   "component_ids": [
    "B-CMP-001"
   ],
   "note": "實體原料效期與種類驗證鎖扣顯示"
  },
  {
   "name": "中央狀態與控制區",
   "x": 6,
   "y": 0,
   "w": 6,
   "h": 12,
   "component_ids": [
    "B-CMP-002",
    "B-CMP-003"
   ],
   "note": "即時狀態、緊急停止鍵"
  },
  {
   "name": "右側熟成指引區",
   "x": 0,
   "y": 12,
   "w": 12,
   "h": 5,
   "component_ids": [
    "B-CMP-004"
   ],
   "note": "實體化溫度曲線與熟成指引環"
  }
 ]
}
```
</details>

#### B-UI-002 庫存低水位警示畫面 (Inventory Alert)

顯示原料庫存狀態並提供物理警示燈號資訊。

```text
+-----------------------------------------------------------------------+
|庫存列表區 [CMP-005]                                                   |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
+-----------------------------------------------------------------------+
|警示燈號模擬區 [CMP-006]                                               |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
+-----------------------------------------------------------------------+
```

操作狀態：

- **default**：庫存正常，警示燈號顯示綠色或灰色。
- **loading**：感測器訊號更新中。
- **empty**：無原料數據可讀取。
- **error**：感測器通訊失敗，警示燈號閃爍紅色預警。

<details><summary>版面結構資料（可供 Figma 重建）</summary>

```json
{
 "screen_id": "B-UI-002",
 "viewport": "desktop 1440x900",
 "grid": {
  "columns": 12
 },
 "regions": [
  {
   "name": "庫存列表區",
   "x": 0,
   "y": 0,
   "w": 12,
   "h": 4,
   "component_ids": [
    "B-CMP-005"
   ],
   "note": "列出各原料剩餘量"
  },
  {
   "name": "警示燈號模擬區",
   "x": 0,
   "y": 4,
   "w": 12,
   "h": 8,
   "component_ids": [
    "B-CMP-006"
   ],
   "note": "實體警示燈 (LED) 的數位映射"
  }
 ]
}
```
</details>

#### B-UI-003 批次紀錄與匯出介面 (Batch Record & Export)

不可竄改的批次紀錄生成與離線匯出。

```text
+-----------------------------------------------------------------------+
|紀錄檢視區 [CMP-007]                                                   |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
+-----------------------------------------------------------------------+
|匯出控制區 [CMP-008]                                                   |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
+-----------------------------------------------------------------------+
```

操作狀態：

- **default**：顯示最新完成批次，匯出按鈕可用。
- **loading**：正在生成加密紀錄檔。
- **empty**：無已完成批次。
- **error**：寫入記錄失敗或匯出路徑錯誤。

<details><summary>版面結構資料（可供 Figma 重建）</summary>

```json
{
 "screen_id": "B-UI-003",
 "viewport": "desktop 1440x900",
 "grid": {
  "columns": 12
 },
 "regions": [
  {
   "name": "紀錄檢視區",
   "x": 0,
   "y": 0,
   "w": 12,
   "h": 6,
   "component_ids": [
    "B-CMP-007"
   ],
   "note": "只讀的批次時間軸"
  },
  {
   "name": "匯出控制區",
   "x": 0,
   "y": 6,
   "w": 12,
   "h": 6,
   "component_ids": [
    "B-CMP-008"
   ],
   "note": "離線匯出按鈕"
  }
 ]
}
```
</details>

#### 元件

| ID | 元件 | 類型 | 說明 | 狀態 | 互動 | Token |
|---|---|---|---|---|---|---|
| B-CMP-001 | 實體原料驗證鎖扣顯示器 | display-widget | 顯示原料效期與種類，並視覺化機械鎖扣狀態。若效期不符，UI 呈現鎖定影像且禁用操作。 | default (開鎖/綠色)、hover (懸停檢視詳細資訊)、disabled (鎖死/紅色)、error (效期過期) | 點擊檢視批次細節、系統自動觸發鎖定時無操作權限 | status-lock-open、status-lock-closed、color-success、color-danger、font-monospaced |
| B-CMP-002 | 即時狀態與緊急停止物理鍵 | control-button | 包含系統運行狀態指示燈與實體緊急停止按鈕的數位映射。緊急停止鍵為機械式設計，需物理力氣按下 (UI 模擬阻力)。 | default (綠色/運行中)、hover (懸停準備)、disabled (緊急狀態下鎖定)、error (異常降溫啟動) | 點擊緊急停止觸發 FLOW-03 中的停機保護、長按顯示延遲關閉提示 | btn-emergency-stop、indicator-led-green、indicator-led-red |
| B-CMP-003 | 混合式操作介面觸覺回饋區 | interactive-area | 模擬觸覺回饋的按鈕區域，用於啟動加熱、投料與攪拌控制序列。 | default (可點擊)、hover (高亮)、disabled (序列執行中或鎖扣未開啟)、error (溫度異常) | 點擊觸發自動控制序列、誤操作時系統拒絕並提示 | btn-control-primary、feedback-haptic-visual |
| B-CMP-004 | 實體化溫度曲線與熟成指引環 | visualization-ring | 以實體光環形式顯示目標溫度曲線，並提供位置調整指引。 | default (環位於正確角度)、hover (可拖拽調整模擬)、disabled (熟成階段結束)、error (溫度超出範圍) | 系統自動調整光環位置以指引熟成、用戶無法手動移動 | ring-temperature-target、ring-position-guide |
| B-CMP-005 | 庫存列表卡片 | data-list | 顯示各原料剩餘量及效期。 | default (正常數值)、hover (放大數值) | 點擊跳轉至原料詳細視圖 | card-inventory |
| B-CMP-006 | 實體警示燈號模擬器 | indicator-light | 模擬機台周邊的實體 LED 警示燈，對應原料庫存低水位。 | default (關/灰)、hover (微亮預警)、disabled (不可重置) | 系統自動觸發時強制亮起紅色 | led-low-stock |
| B-CMP-007 | 批次時間軸記錄器 | timeline-view | 顯示不可竄改的批次紀錄時間軸。 | default (完整時間軸)、hover (放大特定事件) | 只讀，無編輯功能 | timeline-read-only |
| B-CMP-008 | 離線匯出控制組 | action-group | 提供離線批次紀錄匯出的按鈕與狀態顯示。 | default (可用)、loading (生成中) | 點擊開始匯出 | btn-export-offline |

### B.12 外觀（Design Tokens）

採用工業風設計，大量使用深灰色與金屬質感色調。所有 UI 元件邊角採直角 (corner-industrial) 以模擬實體擋板與機械結構。顏色上嚴格區分「安全綠」(效期通過)、「警示橙」(溫度臨界) 與「危險紅」(鎖死/異常)，避免使用柔和的漸層色，強調物理阻斷的嚴肅性。

**色彩**

| Token | 值 |
|---|---|
| primary-action | #2E7D32 |
| danger-lock | #D32F2F |
| warning-alert | #F57C00 |
| success-status | #4CAF50 |
| background-dark | #1A1A1A |
| surface-metal | #262626 |
| text-light | #ECEFF1 |

**字體**

| Token | 值 |
|---|---|
| heading-primary | Helvetica Neue, sans-serif / 24px / Bold |
| body-default | Helvetica Neue, sans-serif / 14px / Regular |
| monospace-data | Roboto Mono, monospace / 12px / Medium |

**間距**

| Token | 值 |
|---|---|
| unit-small | 8px |
| unit-medium | 16px |
| unit-large | 32px |

**圓角**

| Token | 值 |
|---|---|
| corner-round | 4px |
| corner-industrial | 0px (直角) |

**陰影**

| Token | 值 |
|---|---|
| depth-metal | 0px 4px 6px rgba(0,0,0,0.5) |

### B.13 使用者流程

#### B-FLOW-001 正常投料與加熱流程（功能：B-FR-001、B-FR-002、B-FR-003、B-FR-007）

```mermaid
flowchart TD
  B_FLOW_001_S1["操作人員：將符合效期與種類規範的原料投入機台，並確認實體擋板位置。<br/>B-UI-001"]
  B_FLOW_001_S2["系統：執行 B-FR-001 驗證，確認鎖扣開啟 (B-FR-001)，並啟動混合式操作介面觸覺回饋 (B-FR-002)。<br/>B-UI-001"]
  B_FLOW_001_S3["系統：啟動自動加熱、投料與攪拌控制序列 (B-FR-007)，並在熟成階段透過實體光環指引位置 (B-FR-003)。<br/>B-UI-001"]
  B_FLOW_001_S4["系統：熟成完成，進入品質檢測與紀錄生成階段。<br/>B-UI-001"]
  B_FLOW_001_S1 --> B_FLOW_001_S2
  B_FLOW_001_S2 --> B_FLOW_001_S3
  B_FLOW_001_S3 --> B_FLOW_001_S4
```

1. 操作人員：將符合效期與種類規範的原料投入機台，並確認實體擋板位置。（B-UI-001）
2. 系統：執行 B-FR-001 驗證，確認鎖扣開啟 (B-FR-001)，並啟動混合式操作介面觸覺回饋 (B-FR-002)。（B-UI-001）
3. 系統：啟動自動加熱、投料與攪拌控制序列 (B-FR-007)，並在熟成階段透過實體光環指引位置 (B-FR-003)。（B-UI-001）
4. 系統：熟成完成，進入品質檢測與紀錄生成階段。（B-UI-001）

#### B-FLOW-002 異常原料攔截流程（功能：B-FR-001、B-FR-006、B-FR-008）

```mermaid
flowchart TD
  B_FLOW_002_S1["操作人員：嘗試投入效期不符或溫度異常的原料。<br/>B-UI-001"]
  B_FLOW_002_S2["系統：觸發 B-FR-001 鎖扣機制，拒絕加熱並啟動異常降溫與停機保護 (B-FR-008)，同時在 UI-01 顯示錯誤狀態與緊急停止物理鍵高亮。<br/>B-UI-001"]
  B_FLOW_002_S1 --> B_FLOW_002_S2
```

1. 操作人員：嘗試投入效期不符或溫度異常的原料。（B-UI-001）
2. 系統：觸發 B-FR-001 鎖扣機制，拒絕加熱並啟動異常降溫與停機保護 (B-FR-008)，同時在 UI-01 顯示錯誤狀態與緊急停止物理鍵高亮。（B-UI-001）

#### B-FLOW-003 庫存低水位警示流程（功能：B-FR-010）

```mermaid
flowchart TD
  B_FLOW_003_S1["系統：偵測到原料庫存低於安全水位。<br/>B-UI-002"]
  B_FLOW_003_S2["系統：啟動 B-FR-010 實體警示燈號，在 UI-02 上強制亮起紅色警示燈，並顯示庫存列表。<br/>B-UI-002"]
  B_FLOW_003_S1 --> B_FLOW_003_S2
```

1. 系統：偵測到原料庫存低於安全水位。（B-UI-002）
2. 系統：啟動 B-FR-010 實體警示燈號，在 UI-02 上強制亮起紅色警示燈，並顯示庫存列表。（B-UI-002）

#### B-FLOW-004 批次紀錄匯出流程（功能：B-FR-005、B-FR-009）

```mermaid
flowchart TD
  B_FLOW_004_S1["操作人員：點擊離線批次紀錄匯出介面 (UI-03) 的匯出按鈕。<br/>B-UI-003"]
  B_FLOW_004_S2["系統：生成不可竄改的批次紀錄 (B-FR-005) 並準備匯出。<br/>B-UI-003"]
  B_FLOW_004_S1 --> B_FLOW_004_S2
```

1. 操作人員：點擊離線批次紀錄匯出介面 (UI-03) 的匯出按鈕。（B-UI-003）
2. 系統：生成不可竄改的批次紀錄 (B-FR-005) 並準備匯出。（B-UI-003）

### B.14 系統與資料流

方案 B 採用「模組化物理引導系統」，核心設計為離線運作的嵌入式控制單元搭配實體機械機構。系統透過讀取原料包 RFID/條碼驗證效期與種類（B-FR-001），利用機械鎖扣物理阻斷加熱流程；混合式介面結合觸控螢幕與實體按鈕提供觸覺回饋（B-FR-002）；熟成階段運用實體光環與機械計時器進行位置指引（B-FR-003）。所有控制序列、檢測邏輯與批次紀錄均存儲於機台本地，符合離線運作要求，異常時啟動物理隔離與自動斷電機制。

| 系統元件 | 職責 | 技術 | 狀態 |
|---|---|---|---|
| Physical Lockout Mechanism Module (PLMM) | 執行 B-FR-001（效期驗證鎖扣）與 B-FR-008（異常降溫停機），控制加熱元件通斷及攪拌馬達物理鎖定。 | Electromechanical solenoids + Limit switches + RFID Reader | CONFIRMED |
| Hybrid HMI Controller | 處理 B-FR-002（觸覺回饋）與 B-FR-006（狀態顯示/緊急停止），整合 10 吋觸控面板與實體急停鍵。 | Embedded Linux (ARM) + Industrial HMI Touchscreen + Physical Keypad | CONFIRMED |
| Local Data Vault | 管理 B-FR-005（不可竄改紀錄）與 B-FR-009（離線匯出），儲存批次數據並提供 USB 匯出接口。 | Encrypted Flash Storage (AES-256) + Encrypted SD Card Slot | CONFIRMED |
| Sensor Fusion Unit | 監測溫度、魔力濃度與液面，驅動 B-FR-003（實體光環指引）與 B-FR-004（品質檢測）。 | Thermocouples + Mana Sensor (Proprietary) + Capacitive Level Sensors | CONFIRMED |
| Inventory Alert System | 執行 B-FR-010（低水位實體警示燈）與庫存管理邏輯。 | LED Matrix + Optical Encoders | CONFIRMED |

- 原料包 RFID → PLMM 讀取模組 → 效期/種類驗證邏輯 → (若不符) 觸發機械鎖扣閉鎖
- 感測器數據流 → Sensor Fusion Unit → 即時狀態計算 → 驅動實體光環位置與螢幕顯示
- 操作者輸入 (配方選擇/暫停) → Hybrid HMI Controller → PLC 控制序列 → 加熱/攪拌馬達
- 批次完成訊號 → Local Data Vault → 生成加密批次紀錄 (Batch Record) → USB 匯出接口
- 庫存條碼掃描 → Inventory Alert System → LED 警示燈狀態更新

### B.15 資料規格

**B-DATA-001 IngredientPack**：原料包實體資訊與驗證結果，用於 B-FR-001。（功能：B-FR-001）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| pack_id | string | 是 | 原料包唯一識別碼 (RFID/條碼) |
| ingredient_type | string | 是 | 原料種類 |
| expiry_date | timestamp | 是 | 效期時間點 |
| batch_number | string | 是 | 生產批號 |

**B-DATA-002 ProcessStep**：當前釀造步驟狀態，用於 B-FR-003 與 B-FR-007。（功能：B-FR-003、B-FR-007）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| step_id | string | 是 | 步驟編號 |
| target_temp | float | 是 | 目標溫度 |
| current_temp | float | 是 | 當前溫度 |
| duration_remaining | integer | 是 | 剩餘時長 (分鐘) |
| is_active | boolean | 是 | 步驟是否執行中 |

**B-DATA-003 BatchRecord**：不可竄改的批次完整紀錄，用於 B-FR-005、REQ-003 與 GOAL-003。（功能：B-FR-005）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| record_hash | string | 是 | 加密雜湊值 (防篡改) |
| ingredients_used | array | 是 | 使用的原料包清單 |
| temperature_curve | array | 是 | 溫度隨時間變化點 |
| quality_result | string | 是 | 檢測結果 (合格/不合格) |
| operator_id | string | 是 | 操作者 ID |
| export_timestamp | timestamp | 是 | 匯出時間 |

**B-DATA-004 InventoryLevel**：原料庫存狀態，用於 B-FR-010 與 REQ-009。（功能：B-FR-010）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| ingredient_type | string | 是 | 原料種類 |
| current_count | integer | 是 | 現存量 |
| threshold_low | boolean | 是 | 是否低於低水位 |

### B.16 初步技術

| 領域 | 選擇 | 理由 | 狀態 |
|---|---|---|---|
| Core Controller | Industrial Embedded Linux (e.g., Yocto-based) on ARM Cortex-A series | 支援離線運作、即時系統 (RTOS) 整合及高可靠性，符合 CON-005。 | PROPOSED |
| Physical Actuation | Solenoid valves + Servo motors for lockout mechanisms | 提供可靠的物理阻斷，確保 B-FR-001 與安全規範 CON-004。 | PROPOSED |
| Storage | Encrypted NAND Flash + Write-once SD Cards for backups | 確保批次紀錄不可竄改並支援離線匯出 (B-FR-005, B-FR-009)。 | PROPOSED |
| HMI Interface | 10-inch Industrial Touchscreen + Physical Keypad Module | 符合 CON-003 MVP 平台限制，無手機 App 開發需求。 | CONFIRMED |
| Safety Sensors | High-temp Thermocouples + Custom Mana Flux Sensor | 滿足 CON-004 過熱斷電與魔力外洩偵測需求。 | PROPOSED |

### B.17 驗收標準

| ID | 功能 | Given | When | Then |
|---|---|---|---|---|
| B-AC-001 | B-FR-001 | 使用者放入有效但過期的原料包。 | 系統嘗試啟動加熱程序時。 | 機械鎖扣應自動鎖定投料口，且紅燈亮起，禁止任何動作發生。 |
| B-AC-002 | B-FR-001 | 使用者放入正確的原料包但種類錯誤。 | 系統進行類型辨識時。 | 實體擋板應無法插入投料口，並發出警示音與紅燈指示。 |
| B-AC-003 | B-FR-002 | 使用者在螢幕上嘗試執行禁止的操作。 | 系統偵測到違規指令時。 | 對應的實體開關應無法旋轉或按鈕應無反應，提供物理阻擋回饋。 |
| B-AC-004 | B-FR-003 | 熟成階段溫度低於目標值 5 度。 | 系統監測到溫度異常時。 | 實體旋轉齒輪應停止轉動並顯示錯誤標記，或磁鐵吸附環應移至警示位置。 |
| B-AC-005 | B-FR-004 | 批次檢測結果不合格。 | 系統完成自動檢測後。 | 機械裝置應將容器移入隔離區，並鎖死出料口，禁止取出。 |
| B-AC-006 | B-FR-005 | 批次製作完成且檢測合格。 | 系統寫入紀錄後。 | 應能透過 USB 或卡槽成功讀取並匯出包含完整溫度曲線與原料批號的紀錄檔。 |
| B-AC-007 | B-FR-006 | 使用者按下大型緊急停止按鈕。 | 系統處於任何運作狀態時。 | 馬達應立即停轉，加熱元件斷電，且螢幕顯示緊急停止狀態。 |
| B-AC-008 | B-FR-007 | 原料驗證通過後啟動程序。 | 系統進入自動化序列時。 | 加熱、投料、攪拌應依序自動執行，無需額外輸入。 |
| B-AC-009 | B-FR-008 | 魔力濃度偵測器讀數超出安全範圍。 | 系統持續監測時。 | 冷卻循環應自動啟動並停止加熱，同時實體警示燈號開始閃爍。 |
| B-AC-010 | B-FR-009 | 品管員插入讀取介質。 | 系統處於離線模式時。 | 應能順利讀取並匯出最後一批次的完整紀錄，且無網路連線提示錯誤。 |
| B-AC-011 | B-FR-010 | 特定原料包存量低於設定閾值。 | 系統進行庫存掃描時。 | 機台對應位置的 LED 應改為黃色閃爍模式。 |

### B.18 風險與可行性

| ID | 風險 | 可能性 | 影響 | 緩解 | 狀態 |
|---|---|---|---|---|---|
| B-RISK-001 | 離線運作導致無法即時接收遠端安全更新或配方修補。 | medium | high | 建立本地版本管理機制，透過 USB 定期手動更新韌體；設計時考慮韌體簽名驗證 (CON-005)。 | PROPOSED |
| B-RISK-002 | 實體機械鎖扣故障導致無法關閉加熱，違反安全規範。 | low | critical | 採用雙重機械鎖定設計 (Redundant Solenoids) 並配備硬線式緊急斷電迴路 (Hardwired E-Stop)，獨立於軟體控制。 | CONFIRMED |
| B-RISK-003 | 研發成本超支超過 1,200 萬艾爾瓦幣預算 (CON-001)。 | medium | high | 採用模組化設計以重用通用元件；優先開發核心安全功能，非關鍵美學功能延後。 | INFERRED |
| B-RISK-004 | 魔力感測器技術成熟度不足或成本過高。 | unknown | high | 進行供應商驗證與原型測試；若無法在預算內解決，評估替代感測邏輯 (如間接推導)。 | PROPOSED |

- 成本估算：8,500,000 - 1,150,000 艾爾瓦幣 (含硬體打樣與風險緩衝)［INFERRED］
- 工期估算：13 - 14 個月［INFERRED］
- 團隊：Embedded SW Engineer x2, Mechanical Designer x1, Safety Compliance Specialist x1, Embedded HW Engineer x1
- 估算依據：基於 CON-001 預算上限與 CON-002 期限，排除手機 App 開發成本 (CON-003)，假設使用現有工業級感測器模組。工期估算包含硬體打樣、安規驗證與量產準備。

### B.19 開發範圍及順序

| 順序 | 階段 | 目標 | 功能 |
|---|---|---|---|
| 1 | 硬體打樣與機械結構設計 | 完成實體擋板、鎖扣、旋轉齒輪組的原型製作與測試。 | B-FR-001、B-FR-003、B-FR-004 |
| 2 | 嵌入式系統開發與離線邏輯實現 | 完成自動控制序列、異常保護及資料加密寫入的軟體核心。 | B-FR-007、B-FR-008、B-FR-005 |
| 3 | 混合介面整合與 UI/UX 設計 | 完成 10 吋螢幕介面與實體元件的驅動整合，並優化觸覺回饋邏輯。 | B-FR-002、B-FR-006、B-FR-009、B-FR-010 |
| 4 | 系統整合測試與安全規範驗證 | 進行完整壓力測試、故障注入測試及《艾爾瓦煉金器具安全規範》合規性驗證。 | 所有 |
| 5 | 量產準備與文件交付 | 完成 BOM 表確立、工廠製程標準化作業，並交付給公會品管員的匯出規格文件。 | 所有 |

**範圍外**：CON-003: 不開發手機 App 或任何行動端遠端監控功能（即使 SRC-002 有訪談需求，但 CON-003 為硬限制）。；FBD-001: 不提供疾病診斷或藥物推薦功能。；FBD-002: 不提供成品線上商店或對外販售介面。；FBD-003: 不提供原料種植、採集管理或農場連結功能。；OPT-001: MVP 階段不支援多台機器集中管理，僅支援單機運作（因預算與工期限制）。

### B.20 追溯與設計依據

| REQ | FR | UI | CMP | AC |
|---|---|---|---|---|
| REQ-001 | B-FR-007 |  |  | B-AC-008 |
| REQ-002 | B-FR-001 |  |  | B-AC-001、B-AC-002 |
| REQ-003 | B-FR-003 | B-UI-001 | B-CMP-001、B-CMP-002、B-CMP-003、B-CMP-004 | B-AC-004 |
| REQ-003 | B-FR-008 |  |  | B-AC-009 |
| REQ-004 | B-FR-004 |  |  | B-AC-005 |
| REQ-005 | B-FR-005 | B-UI-003 | B-CMP-007、B-CMP-008 | B-AC-006 |
| REQ-005 | B-FR-009 | B-UI-003 | B-CMP-007、B-CMP-008 | B-AC-010 |
| REQ-006 | B-FR-002 | B-UI-001 | B-CMP-001、B-CMP-002、B-CMP-003、B-CMP-004 | B-AC-003 |
| REQ-006 | B-FR-006 | B-UI-001 | B-CMP-001、B-CMP-002、B-CMP-003、B-CMP-004 | B-AC-007 |
| REQ-007 | （未涵蓋） |  |  |  |
| REQ-008 | （未涵蓋） |  |  |  |
| REQ-009 | B-FR-010 | B-UI-002 | B-CMP-005、B-CMP-006 | B-AC-011 |
| REQ-010 | （未涵蓋） |  |  |  |

| 決策 | 內容 | 理由 | 替代方案 | 需求 |
|---|---|---|---|---|
| B-DEC-001 | 採用完全離線運作架構，拒絕開發手機 App 遠端監控功能。 | 符合硬限制 CON-003 (MVP 為機台面板) 與 CON-005 (離線運作)，避免 ISS-001 的衝突。批次紀錄透過 USB 匯出滿足公會需求。 | 開發簡易 Web Server 供區域網存取 (需額外網路硬體與資安風險)；延後至量產後再評估遠端功能 | REQ-005、CON-003、CON-005 |
| B-DEC-002 | 實體光環與機械計時器作為熟成階段的主要指引方式，螢幕僅作輔助顯示。 | 符合方案 B 核心策略「物理阻斷」與觸覺回饋需求 (B-FR-003)，降低對螢幕解析度依賴，提升學徒操作準確率 (USR-002)。 | 僅靠螢幕顯示數字；聲音提示 | REQ-006、GOAL-004 |
| B-DEC-003 | 批次紀錄採用本地加密寫入，匯出時生成不可竄改的簽名檔案。 | 滿足 GOAL-003 (可追溯) 與 CON-006 (保存 3 年)，確保即使離線也能提供可靠證據給品管員 (USR-004)。 | 依賴雲端同步後再匯出 (違反 CON-005)；僅存儲未加密日誌 | REQ-005、GOAL-003 |

## 待確認與決策項目

- 待決議題 ISS-001：手機遠端監控：訪談需求與 MVP 平台限制衝突，需決策
- 待決議題 ISS-002：保固 1 年或 2 年
- 待決議題 ISS-003：原料包是否開放第三方供應商
- 待決議題 ISS-004：不合格成品要銷毀還是降級為次級藥水
- 矛盾 REQ-010：可用手機遠端查看釀造狀態
- 方案 B 的成本／工期為 INFERRED，需補資料確認

## 程式驗證結果

結果：通過

| 嚴重度 | 方案 | 代碼 | 說明 |
|---|---|---|---|
| warning | A | DANGLING_REF | 開發階段「整合測試與離線壓力測試」引用不存在的功能 ['ALL'] |
| warning | A | DANGLING_REF | A-DATA-001 引用不存在的功能 ['REQ-003', 'REQ-004', 'REQ-005'] |
| warning | A | DANGLING_REF | A-DATA-002 引用不存在的功能 ['REQ-002'] |
| warning | A | DANGLING_REF | A-DATA-003 引用不存在的功能 ['REQ-006'] |
| warning | A | DANGLING_REF | A-DATA-004 引用不存在的功能 ['REQ-009'] |
| warning | A | UNKNOWN_REQ_REF | A-DEC-001 引用不存在的需求 ['CON-005'] |
| warning | A | UNKNOWN_REQ_REF | A-DEC-002 引用不存在的需求 ['CON-006'] |
| warning | A | UNKNOWN_REQ_REF | A-DEC-003 引用不存在的需求 ['CON-003'] |
| warning | A | UNKNOWN_REQ_REF | A-DEC-004 引用不存在的需求 ['GOAL-004'] |
| warning | B | DANGLING_REF | 開發階段「系統整合測試與安全規範驗證」引用不存在的功能 ['所有'] |
| warning | B | DANGLING_REF | 開發階段「量產準備與文件交付」引用不存在的功能 ['所有'] |
| warning | B | UNKNOWN_REQ_REF | B-DEC-001 引用不存在的需求 ['CON-003', 'CON-005'] |
| warning | B | UNKNOWN_REQ_REF | B-DEC-002 引用不存在的需求 ['GOAL-004'] |
| warning | B | UNKNOWN_REQ_REF | B-DEC-003 引用不存在的需求 ['GOAL-003'] |
| warning | C | DANGLING_REF | C-DATA-001 引用不存在的功能 ['REQ-005'] |
| warning | C | DANGLING_REF | C-DATA-002 引用不存在的功能 ['REQ-002'] |
| warning | C | DANGLING_REF | C-DATA-003 引用不存在的功能 ['REQ-008'] |
| warning | C | UNKNOWN_REQ_REF | C-DEC-001 引用不存在的需求 ['CON-003', 'ISS-001'] |
| warning | C | UNKNOWN_REQ_REF | C-DEC-002 引用不存在的需求 ['CON-005'] |
| warning | C | UNKNOWN_REQ_REF | C-DEC-003 引用不存在的需求 ['C-FR-002'] |
| warning | C | UNKNOWN_REQ_REF | C-DEC-004 引用不存在的需求 ['C-FR-003'] |

## 機器可讀規格

以下 JSON 與本文件及同批 PDF 同源，可直接解析。

<!-- canonical-spec:begin -->
```json
{
 "document_title": "產品設計預案",
 "stage": "for_selection",
 "stage_label": "測試產物（隔離測試，非正式結果）：已通過兩道管理審核，可供使用者審核與挑選",
 "is_test": true,
 "generated_at": "2026-12-20T16:05:47+08:00",
 "project_id": "PANACEA",
 "task_id": "PANACEA-001",
 "research_version": "R1",
 "spec_version": 1,
 "spec_fingerprint": "412f12ddc5b28ef7",
 "set_version": 1,
 "set_fingerprint": "febcfb708a3a5580",
 "llm_model": "qwen3.5:9b",
 "gates": [
  {
   "gate": 1,
   "status": "通過",
   "reviewer_kind": "human_proxy",
   "reviewer_label": "人工暫代管理大師審核",
   "score": null,
   "request_id": "REV-3e896aee32a4",
   "decided_at": "2026-12-20T15:55:11+08:00",
   "comments": "使用者 HONG 指示：暫時人工判讀預設全通過"
  },
  {
   "gate": 2,
   "status": "通過",
   "reviewer_kind": "human_proxy",
   "reviewer_label": "人工暫代管理大師審核",
   "score": 90.0,
   "request_id": "REV-d61c3a71df2a",
   "decided_at": "2026-12-20T16:05:45+08:00",
   "comments": "使用者 HONG 指示：暫時人工判讀預設全通過（分數為預設值，非實際評分）"
  }
 ],
 "common_spec": {
  "schema_version": "1.0",
  "project_id": "PANACEA",
  "task_id": "PANACEA-001",
  "research_version": "R1",
  "spec_version": 1,
  "product_goals": [
   {
    "id": "GOAL-001",
    "text": "單鍋人工看顧時間從 6～8 小時降到 30 分鐘以內",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ]
   },
   {
    "id": "GOAL-002",
    "text": "報廢率從約 18% 降到 5% 以下",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ]
   },
   {
    "id": "GOAL-003",
    "text": "每一批的原料、溫度曲線與檢測結果都可追溯",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ]
   },
   {
    "id": "GOAL-004",
    "text": "經驗淺的學徒也能穩定釀出合格品",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001",
     "SRC-002"
    ]
   }
  ],
  "target_users": [
   {
    "id": "USR-001",
    "text": "工坊煉金師：主要操作者，懂配方，想減少顧火時間",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001",
     "SRC-002"
    ]
   },
   {
    "id": "USR-002",
    "text": "煉金學徒：經驗淺，需要步驟提示與具體的錯誤說明",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001",
     "SRC-002"
    ]
   },
   {
    "id": "USR-003",
    "text": "工坊老闆：關心產量、報廢率與原料成本",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001",
     "SRC-002"
    ]
   },
   {
    "id": "USR-004",
    "text": "公會品管員：抽查批次紀錄，只需要可靠的匯出",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001",
     "SRC-002"
    ]
   }
  ],
  "requirements": [
   {
    "id": "REQ-001",
    "text": "使用者選擇配方後，機器自動完成加熱、投料、攪拌、熟成",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "priority": "must"
   },
   {
    "id": "REQ-002",
    "text": "辨識原料包種類與效期，不符或過期時拒絕啟動",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "priority": "must"
   },
   {
    "id": "REQ-003",
    "text": "即時監測溫度、魔力濃度與液面，異常時自動降溫停機並警示",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001",
     "SRC-002"
    ],
    "priority": "must"
   },
   {
    "id": "REQ-004",
    "text": "每批完成後自動品質檢測，合格才裝瓶，不合格隔離並記錄原因",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "priority": "must"
   },
   {
    "id": "REQ-005",
    "text": "每批產生不可竄改的完整批次紀錄，可一鍵匯出給公會品管員",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001",
     "SRC-002"
    ],
    "priority": "must"
   },
   {
    "id": "REQ-006",
    "text": "顯示目前步驟、剩餘時間與即時數值，並可暫停、手動介入與緊急停止",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-002"
    ],
    "priority": "must"
   },
   {
    "id": "REQ-007",
    "text": "煉金師可建立與調整自訂配方，並先小量試釀",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "priority": "should"
   },
   {
    "id": "REQ-008",
    "text": "工坊老闆可查看產量、報廢率與原料用量統計",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001",
     "SRC-002"
    ],
    "priority": "should"
   },
   {
    "id": "REQ-009",
    "text": "原料包庫存不足時提醒補貨",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "priority": "should"
   },
   {
    "id": "REQ-010",
    "text": "可用手機遠端查看釀造狀態",
    "status": "CONFLICT",
    "source_ids": [
     "SRC-002"
    ],
    "priority": "should"
   }
  ],
  "optional_features": [
   {
    "id": "OPT-001",
    "text": "多台機器集中管理",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ]
   }
  ],
  "forbidden_features": [
   {
    "id": "FBD-001",
    "text": "自動診斷疾病或推薦用藥",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "keywords": [
     "診斷",
     "推薦用藥",
     "疾病"
    ]
   },
   {
    "id": "FBD-002",
    "text": "成品對外販售或線上商店",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "keywords": [
     "販售",
     "商店",
     "購物"
    ]
   },
   {
    "id": "FBD-003",
    "text": "原料種植或採集管理",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "keywords": [
     "種植",
     "採集"
    ]
   }
  ],
  "constraints": [
   {
    "id": "CON-001",
    "text": "研發總預算 1,200 萬艾爾瓦幣，含硬體打樣",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "category": "budget",
    "hard": true
   },
   {
    "id": "CON-002",
    "text": "14 個月內完成可量產機型",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "category": "deadline",
    "hard": true
   },
   {
    "id": "CON-003",
    "text": "MVP 操作介面為機台 10 吋觸控面板，不開發手機 App",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "category": "platform",
    "hard": true
   },
   {
    "id": "CON-004",
    "text": "符合《艾爾瓦煉金器具安全規範》：過熱自動斷電、魔力外洩偵測、緊急停止鍵",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "category": "legal",
    "hard": true
   },
   {
    "id": "CON-005",
    "text": "必須可完全離線運作，資料可之後再同步",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "category": "technical",
    "hard": true
   },
   {
    "id": "CON-006",
    "text": "批次紀錄至少保存 3 年",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "category": "legal",
    "hard": true
   }
  ],
  "glossary": [
   {
    "term": "原料包",
    "english": "Ingredient Pack",
    "definition": "預先配好、帶批號與效期的原料包裝",
    "aliases": [],
    "source_ids": [
     "SRC-001"
    ]
   },
   {
    "term": "批次紀錄",
    "english": "Batch Record",
    "definition": "每一鍋的配方、原料、溫度曲線、檢測結果與操作者紀錄",
    "aliases": [],
    "source_ids": [
     "SRC-001"
    ]
   },
   {
    "term": "熟成",
    "english": "Maturation",
    "definition": "釀造最後的恆溫靜置階段，對溫度最敏感",
    "aliases": [],
    "source_ids": [
     "SRC-001",
     "SRC-002"
    ]
   },
   {
    "term": "萬靈藥",
    "english": "Panacea",
    "definition": "虛構的通用恢復藥水",
    "aliases": [],
    "source_ids": [
     "SRC-001"
    ]
   },
   {
    "term": "魔力濃度",
    "english": "Mana Concentration",
    "definition": "藥液中魔力的含量指標",
    "aliases": [],
    "source_ids": [
     "SRC-001"
    ]
   }
  ],
  "research_findings": [
   {
    "id": "FND-001",
    "text": "9 位受訪者中 8 位認為顧火是最大痛點，平均每批在爐邊 6.5 小時",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-002"
    ]
   },
   {
    "id": "FND-002",
    "text": "報廢多發生在熟成階段，溫差 3 度內就可能失敗",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-002"
    ]
   },
   {
    "id": "FND-003",
    "text": "資深煉金師不信任全黑箱，希望看得到步驟並能手動介入",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-002"
    ]
   },
   {
    "id": "FND-004",
    "text": "現有競品沒有同時做到價格可負擔、單機全自動、紀錄可追溯",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-003"
    ]
   }
  ],
  "open_issues": [
   {
    "id": "ISS-001",
    "text": "手機遠端監控：訪談需求與 MVP 平台限制衝突，需決策",
    "status": "CONFLICT",
    "source_ids": [
     "SRC-001",
     "SRC-002"
    ]
   },
   {
    "id": "ISS-002",
    "text": "保固 1 年或 2 年",
    "status": "UNKNOWN",
    "source_ids": [
     "SRC-001"
    ]
   },
   {
    "id": "ISS-003",
    "text": "原料包是否開放第三方供應商",
    "status": "UNKNOWN",
    "source_ids": [
     "SRC-001"
    ]
   },
   {
    "id": "ISS-004",
    "text": "不合格成品要銷毀還是降級為次級藥水",
    "status": "UNKNOWN",
    "source_ids": [
     "SRC-001"
    ]
   }
  ],
  "missing": [],
  "conflicts": [
   {
    "topic": "REQ-010",
    "detail": "可用手機遠端查看釀造狀態",
    "source_ids": [
     "SRC-002"
    ]
   }
  ],
  "source_ids": [
   "SRC-001",
   "SRC-002",
   "SRC-003"
  ],
  "created_at": "2026-12-20T15:49:02+08:00"
 },
 "proposals": [
  {
   "proposal_id": "B",
   "version": 1,
   "strategy": {
    "key": "B",
    "name": "模組化物理引導系統",
    "strategy": "將抽象的數位指令轉化為實體的物理引導機制。機台周邊配備可移動的實體擋板、感測燈號與機械式計時器，輔助學徒進行操作。\n\n核心策略是透過「物理阻斷」來防止人為錯誤：若原料包效期不符或溫度異常，系統會自動啟動機械鎖扣拒絕加熱；熟成階段則透過實體光環指引調整位置以維持恆溫。",
    "rationale": "此方向針對 USR-002 (學徒) 與 GOAL-004 (經驗淺者穩定操作)，並解決 FND-002 (熟成失敗多因溫差)。它將複雜的軟體邏輯轉化為直觀的物理互動，降低對螢幕的依賴。\n\n需求對應：REQ-001, REQ-002, REQ-003, GOAL-004, USR-002",
    "tradeoffs": [
     "機台體積較大且重量增加 (需包含機械鎖扣與實體導引裝置)，可能影響搬運便利性。",
     "維護成本較高，機械部件需要定期潤滑與更換，增加營運支出。"
    ],
    "differentiators": [
     "介面結構：混合式介面，結合 10 吋觸控螢幕與機台周邊的物理感測燈號、實體擋板與機械開關。",
     "使用者流程：強調「觸覺回饋」，操作錯誤時會有物理阻擋而非僅是螢幕警示。",
     "資料處理：溫度曲線以實體旋轉齒輪或磁鐵吸附環顯示當前狀態，降低對即時圖表的依賴"
    ],
    "best_for": "適用於噪音大、網路斷訊頻繁或使用者較不習慣看複雜圖表（如年長學徒）的傳統工坊環境。適合重視「操作容錯率」與「實體安全感」的場景。"
   },
   "core": {
    "overview": "本方案「模組化物理引導系統」透過混合式介面（10 吋觸控螢幕結合實體擋板、感測燈號與機械計時器），將數位指令轉化為直觀的物理互動，大幅降低對螢幕的依賴。核心策略在於利用「物理阻斷」機制，當原料效期不符或溫度異常時，系統直接啟動機械鎖扣拒絕加熱，並透過實體光環指引熟成階段的調整位置。此設計專為經驗淺的學徒打造，將複雜的軟體邏輯轉化為觸覺與視覺的物理回饋，確保在無網路環境下仍能嚴格遵守安全規範。",
    "goals": [
     "FR-01: 建立實體物理阻斷機制，防止因原料錯誤或溫度異常導致的人為操作失誤。",
     "FR-02: 開發混合式介面系統，讓使用者透過觸覺回饋（實體擋板、機械開關）與視覺指引（感測燈號）直觀掌握狀態。",
     "FR-03: 實現熟成階段的恆溫維持機制，利用實體旋轉齒輪或磁鐵吸附環顯示溫度曲線狀態。"
    ],
    "target_users": [
     "USR-002 (煉金學徒)",
     "USR-001 (工坊煉金師)"
    ],
    "features": [
     {
      "id": "B-FR-001",
      "title": "實體原料效期與種類驗證鎖扣",
      "description": "機台側邊配備實體擋板與磁吸式感測器，讀取原料包上的物理標籤或 QR Code。若效期不符、種類錯誤或過期，機械結構將自動鎖定投料口並亮紅燈警示，拒絕啟動加熱程序。",
      "req_ids": [
       "REQ-002"
      ],
      "priority": "must",
      "kind": "background",
      "status": "CONFIRMED"
     },
     {
      "id": "B-FR-002",
      "title": "混合式操作介面與觸覺回饋系統",
      "description": "整合 10 吋觸控螢幕與周邊實體控制元件。螢幕顯示簡化步驟，而錯誤狀態透過實體擋板無法插入、機械開關無法旋轉等物理阻斷來傳達，而非僅靠彈出視窗。",
      "req_ids": [
       "REQ-006"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "B-FR-003",
      "title": "實體化溫度曲線與熟成指引環",
      "description": "在機台頂部或側邊設置實體旋轉齒輪組或磁鐵吸附環，其旋轉角度或吸附位置對應當前熟成階段的目標溫度。若溫度偏離，物理結構會產生摩擦阻擋或燈號改變，引導學徒調整位置以維持恆溫。",
      "req_ids": [
       "REQ-003"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "B-FR-004",
      "title": "自動品質檢測與物理隔離裝置",
      "description": "批次完成後，系統觸發內部感測器進行檢測。不合格品會由機械臂或滑蓋自動移入隔離區（次級藥水區或銷毀區），並鎖死出料口，防止誤取不合格成品。",
      "req_ids": [
       "REQ-004"
      ],
      "priority": "must",
      "kind": "background",
      "status": "CONFIRMED"
     },
     {
      "id": "B-FR-005",
      "title": "不可竄改的批次紀錄生成模組",
      "description": "系統於離線模式下即時寫入批次紀錄（配方、原料批號、溫度曲線數據點、檢測結果），並透過硬體加密封裝，確保資料可追溯且無法被惡意修改。",
      "req_ids": [
       "REQ-005"
      ],
      "priority": "must",
      "kind": "background",
      "status": "CONFIRMED"
     },
     {
      "id": "B-FR-006",
      "title": "即時狀態顯示與緊急停止物理鍵",
      "description": "螢幕持續顯示目前步驟、剩餘時間（機械計時器同步）與即時數值。機台配備大型實體緊急停止按鈕，按下後立即斷電並解除加熱鎖扣。",
      "req_ids": [
       "REQ-006"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "B-FR-007",
      "title": "自動加熱、投料與攪拌控制序列",
      "description": "驗證原料無誤後，系統依序啟動加熱、投料口開啟、攪拌馬達運轉，全程無人工介入需求，直到熟成階段。",
      "req_ids": [
       "REQ-001"
      ],
      "priority": "must",
      "kind": "background",
      "status": "CONFIRMED"
     },
     {
      "id": "B-FR-008",
      "title": "異常降溫與停機保護機制",
      "description": "當魔力濃度或液面偵測到異常時，系統自動啟動冷卻循環並停止加熱，同時透過實體警示燈號（如旋轉紅燈）發出警報。",
      "req_ids": [
       "REQ-003"
      ],
      "priority": "must",
      "kind": "background",
      "status": "CONFIRMED"
     },
     {
      "id": "B-FR-009",
      "title": "離線批次紀錄匯出介面",
      "description": "提供 USB 或專用卡槽，讓公會品管員可將加密的批次紀錄實體讀取並匯出，無需網路連線。",
      "req_ids": [
       "REQ-005"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "B-FR-010",
      "title": "原料庫存低水位實體警示燈",
      "description": "當特定原料包存量低於閾值時，機台側邊對應位置的 LED 燈號改為閃爍黃色，提醒補充貨品。",
      "req_ids": [
       "REQ-009"
      ],
      "priority": "should",
      "kind": "ui",
      "status": "CONFIRMED"
     }
    ],
    "acceptance": [
     {
      "id": "B-AC-001",
      "feature_id": "B-FR-001",
      "given": "使用者放入有效但過期的原料包。",
      "when": "系統嘗試啟動加熱程序時。",
      "then": "機械鎖扣應自動鎖定投料口，且紅燈亮起，禁止任何動作發生。"
     },
     {
      "id": "B-AC-002",
      "feature_id": "B-FR-001",
      "given": "使用者放入正確的原料包但種類錯誤。",
      "when": "系統進行類型辨識時。",
      "then": "實體擋板應無法插入投料口，並發出警示音與紅燈指示。"
     },
     {
      "id": "B-AC-003",
      "feature_id": "B-FR-002",
      "given": "使用者在螢幕上嘗試執行禁止的操作。",
      "when": "系統偵測到違規指令時。",
      "then": "對應的實體開關應無法旋轉或按鈕應無反應，提供物理阻擋回饋。"
     },
     {
      "id": "B-AC-004",
      "feature_id": "B-FR-003",
      "given": "熟成階段溫度低於目標值 5 度。",
      "when": "系統監測到溫度異常時。",
      "then": "實體旋轉齒輪應停止轉動並顯示錯誤標記，或磁鐵吸附環應移至警示位置。"
     },
     {
      "id": "B-AC-005",
      "feature_id": "B-FR-004",
      "given": "批次檢測結果不合格。",
      "when": "系統完成自動檢測後。",
      "then": "機械裝置應將容器移入隔離區，並鎖死出料口，禁止取出。"
     },
     {
      "id": "B-AC-006",
      "feature_id": "B-FR-005",
      "given": "批次製作完成且檢測合格。",
      "when": "系統寫入紀錄後。",
      "then": "應能透過 USB 或卡槽成功讀取並匯出包含完整溫度曲線與原料批號的紀錄檔。"
     },
     {
      "id": "B-AC-007",
      "feature_id": "B-FR-006",
      "given": "使用者按下大型緊急停止按鈕。",
      "when": "系統處於任何運作狀態時。",
      "then": "馬達應立即停轉，加熱元件斷電，且螢幕顯示緊急停止狀態。"
     },
     {
      "id": "B-AC-008",
      "feature_id": "B-FR-007",
      "given": "原料驗證通過後啟動程序。",
      "when": "系統進入自動化序列時。",
      "then": "加熱、投料、攪拌應依序自動執行，無需額外輸入。"
     },
     {
      "id": "B-AC-009",
      "feature_id": "B-FR-008",
      "given": "魔力濃度偵測器讀數超出安全範圍。",
      "when": "系統持續監測時。",
      "then": "冷卻循環應自動啟動並停止加熱，同時實體警示燈號開始閃爍。"
     },
     {
      "id": "B-AC-010",
      "feature_id": "B-FR-009",
      "given": "品管員插入讀取介質。",
      "when": "系統處於離線模式時。",
      "then": "應能順利讀取並匯出最後一批次的完整紀錄，且無網路連線提示錯誤。"
     },
     {
      "id": "B-AC-011",
      "feature_id": "B-FR-010",
      "given": "特定原料包存量低於設定閾值。",
      "when": "系統進行庫存掃描時。",
      "then": "機台對應位置的 LED 應改為黃色閃爍模式。"
     }
    ],
    "nfrs": [
     {
      "id": "B-NFR-001",
      "category": "performance",
      "scenario": "系統在無網路環境下進行連續批次製作與資料記錄。",
      "metric": "資料同步延遲（離線寫入至讀取）",
      "target": "< 50ms (本地硬體存取)",
      "verification": "透過離線測試確認 USB 匯出速度符合標準，且無網路連線時不中斷運作。",
      "status": "CONFIRMED"
     },
     {
      "id": "B-NFR-002",
      "category": "reliability",
      "scenario": "機台發生過熱或魔力外洩緊急狀況。",
      "metric": "斷電與停機反應時間",
      "target": "< 100ms",
      "verification": "模擬故障注入測試，確認實體斷電開關與軟體保護機制能在規定時間內啟動。",
      "status": "CONFIRMED"
     },
     {
      "id": "B-NFR-003",
      "category": "security",
      "scenario": "防止未經授權修改批次紀錄。",
      "metric": "資料完整性保護等級",
      "target": "符合《艾爾瓦煉金器具安全規範》加密標準，且無法透過軟體介面修改歷史數據。",
      "verification": "嘗試修改紀錄檔並檢查數位簽章是否失效，確保修改失敗或觸發警示。",
      "status": "CONFIRMED"
     },
     {
      "id": "B-NFR-004",
      "category": "maintainability",
      "scenario": "實體機械部件維護與更換。",
      "metric": "平均故障間隔 (MTBF) 預估",
      "target": "UNKNOWN (待硬體打樣後評估)",
      "verification": "根據供應商提供的機械組件規格書進行推論。",
      "status": "INFERRED"
     },
     {
      "id": "B-NFR-005",
      "category": "usability",
      "scenario": "學徒首次操作並完成熟成階段調整。",
      "metric": "學習曲線所需時間",
      "target": "< 30 分鐘 (包含實體指引熟悉)",
      "verification": "使用者測試：新進學徒在無指導下，透過實體光環與擋板指引，能在 30 分鐘內正確完成熟成階段操作。",
      "status": "CONFIRMED"
     },
     {
      "id": "B-NFR-006",
      "category": "budget",
      "scenario": "整體專案開發成本控制。",
      "metric": "研發總預算消耗",
      "target": "<= 1,200 萬艾爾瓦幣",
      "verification": "財務部門審核硬體打樣與軟體開發開支，確保不超過上限。",
      "status": "CONFIRMED"
     }
    ],
    "modules": [
     {
      "id": "B-MOD-001",
      "name": "物理驗證與阻斷模組",
      "responsibility": "處理原料辨識、效期檢查及投料口的機械鎖定邏輯。",
      "feature_ids": [
       "B-FR-001"
      ]
     },
     {
      "id": "B-MOD-002",
      "name": "混合式互動介面模組",
      "responsibility": "整合 10 吋觸控螢幕與周邊實體開關、擋板、燈號的驅動與狀態同步。",
      "feature_ids": [
       "B-FR-002",
       "B-FR-006",
       "B-FR-009",
       "B-FR-010"
      ]
     },
     {
      "id": "B-MOD-003",
      "name": "實體化監控與熟成指引模組",
      "responsibility": "控制旋轉齒輪、磁鐵吸附環的馬達與感應器，將溫度數值轉化為物理位置。",
      "feature_ids": [
       "B-FR-003"
      ]
     },
     {
      "id": "B-MOD-004",
      "name": "自動化流程執行模組",
      "responsibility": "管理加熱、投料、攪拌的順序控制與狀態機。",
      "feature_ids": [
       "B-FR-007"
      ]
     },
     {
      "id": "B-MOD-005",
      "name": "安全保護與異常處理模組",
      "responsibility": "監控溫度、魔力濃度與液面，執行降溫、停機及緊急斷電邏輯。",
      "feature_ids": [
       "B-FR-008"
      ]
     },
     {
      "id": "B-MOD-006",
      "name": "品質檢測與隔離模組",
      "responsibility": "執行自動檢測演算法，並控制機械臂或滑蓋進行成品隔離。",
      "feature_ids": [
       "B-FR-004"
      ]
     },
     {
      "id": "B-MOD-007",
      "name": "資料記錄與匯出模組",
      "responsibility": "處理批次紀錄的加密寫入、離線儲存與 USB 匯出邏輯。",
      "feature_ids": [
       "B-FR-005",
       "B-FR-009"
      ]
     }
    ],
    "roadmap": [
     {
      "order": 1,
      "name": "硬體打樣與機械結構設計",
      "feature_ids": [
       "B-FR-001",
       "B-FR-003",
       "B-FR-004"
      ],
      "goal": "完成實體擋板、鎖扣、旋轉齒輪組的原型製作與測試。"
     },
     {
      "order": 2,
      "name": "嵌入式系統開發與離線邏輯實現",
      "feature_ids": [
       "B-FR-007",
       "B-FR-008",
       "B-FR-005"
      ],
      "goal": "完成自動控制序列、異常保護及資料加密寫入的軟體核心。"
     },
     {
      "order": 3,
      "name": "混合介面整合與 UI/UX 設計",
      "feature_ids": [
       "B-FR-002",
       "B-FR-006",
       "B-FR-009",
       "B-FR-010"
      ],
      "goal": "完成 10 吋螢幕介面與實體元件的驅動整合，並優化觸覺回饋邏輯。"
     },
     {
      "order": 4,
      "name": "系統整合測試與安全規範驗證",
      "feature_ids": [
       "所有"
      ],
      "goal": "進行完整壓力測試、故障注入測試及《艾爾瓦煉金器具安全規範》合規性驗證。"
     },
     {
      "order": 5,
      "name": "量產準備與文件交付",
      "feature_ids": [
       "所有"
      ],
      "goal": "完成 BOM 表確立、工廠製程標準化作業，並交付給公會品管員的匯出規格文件。"
     }
    ],
    "out_of_scope": [
     "CON-003: 不開發手機 App 或任何行動端遠端監控功能（即使 SRC-002 有訪談需求，但 CON-003 為硬限制）。",
     "FBD-001: 不提供疾病診斷或藥物推薦功能。",
     "FBD-002: 不提供成品線上商店或對外販售介面。",
     "FBD-003: 不提供原料種植、採集管理或農場連結功能。",
     "OPT-001: MVP 階段不支援多台機器集中管理，僅支援單機運作（因預算與工期限制）。"
    ],
    "constraint_compliance": [
     {
      "constraint_id": "CON-001",
      "approach": "嚴格控制硬體成本：採用標準化工業級馬達與感測器模組，避免客製化昂貴零件；軟體團隊使用開源框架以降低授權費用。"
     },
     {
      "constraint_id": "CON-002",
      "approach": "採用並行開發模式，先完成核心控制模組 (MOD-4, MOD-5) 的原型，再進行介面整合；設定每週里程碑以追蹤進度。"
     },
     {
      "constraint_id": "CON-003",
      "approach": "完全放棄手機 App 開發資源，將預算與人力集中於優化 10 吋觸控面板的實體互動邏輯（實體擋板、機械計時器）。"
     },
     {
      "constraint_id": "CON-004",
      "approach": "硬體設計內建過熱斷電保護電路與緊急停止開關；軟體層增加魔力外洩偵測邏輯，確保符合安全規範。"
     },
     {
      "constraint_id": "CON-005",
      "approach": "系統架構設計為純離線運作（Local-first），所有資料庫儲存在機台本地 SSD，網路連線僅用於後續選選性同步，不依賴雲端服務。"
     },
     {
      "constraint_id": "CON-006",
      "approach": "批次紀錄寫入時即採用硬體加密模組（如 TPM 或類似原理），確保資料在機台內保存至少 3 年且不可篡改。"
     }
    ]
   },
   "ux": {
    "screens": [
     {
      "id": "B-UI-001",
      "name": "主操作面板 (Main Control Panel)",
      "purpose": "整合投料、加熱控制與熟成指引的核心畫面。",
      "feature_ids": [
       "B-FR-002",
       "B-FR-003",
       "B-FR-006"
      ],
      "component_ids": [
       "B-CMP-001",
       "B-CMP-002",
       "B-CMP-003",
       "B-CMP-004"
      ],
      "layout": [
       {
        "name": "左側投料區",
        "x": 0,
        "y": 0,
        "w": 6,
        "h": 12,
        "component_ids": [
         "B-CMP-001"
        ],
        "note": "實體原料效期與種類驗證鎖扣顯示"
       },
       {
        "name": "中央狀態與控制區",
        "x": 6,
        "y": 0,
        "w": 6,
        "h": 12,
        "component_ids": [
         "B-CMP-002",
         "B-CMP-003"
        ],
        "note": "即時狀態、緊急停止鍵"
       },
       {
        "name": "右側熟成指引區",
        "x": 0,
        "y": 12,
        "w": 12,
        "h": 5,
        "component_ids": [
         "B-CMP-004"
        ],
        "note": "實體化溫度曲線與熟成指引環"
       }
      ],
      "states": {
       "default": "原料驗證通過 (鎖扣開啟)，顯示正常加熱序列，熟成指引環位於目標位置。",
       "loading": "系統啟動中，機械式計時器倒數，實體擋板未鎖定。",
       "empty": "無原料投入，投料區顯示警告，禁止啟動加熱序列。",
       "error": "效期不符或溫度異常，鎖扣機械結構視覺化鎖定，緊急停止鍵變為高亮紅色。"
      },
      "viewport": "desktop 1440x900"
     },
     {
      "id": "B-UI-002",
      "name": "庫存低水位警示畫面 (Inventory Alert)",
      "purpose": "顯示原料庫存狀態並提供物理警示燈號資訊。",
      "feature_ids": [
       "B-FR-010"
      ],
      "component_ids": [
       "B-CMP-005",
       "B-CMP-006"
      ],
      "layout": [
       {
        "name": "庫存列表區",
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 4,
        "component_ids": [
         "B-CMP-005"
        ],
        "note": "列出各原料剩餘量"
       },
       {
        "name": "警示燈號模擬區",
        "x": 0,
        "y": 4,
        "w": 12,
        "h": 8,
        "component_ids": [
         "B-CMP-006"
        ],
        "note": "實體警示燈 (LED) 的數位映射"
       }
      ],
      "states": {
       "default": "庫存正常，警示燈號顯示綠色或灰色。",
       "loading": "感測器訊號更新中。",
       "empty": "無原料數據可讀取。",
       "error": "感測器通訊失敗，警示燈號閃爍紅色預警。"
      },
      "viewport": "desktop 1440x900"
     },
     {
      "id": "B-UI-003",
      "name": "批次紀錄與匯出介面 (Batch Record & Export)",
      "purpose": "不可竄改的批次紀錄生成與離線匯出。",
      "feature_ids": [
       "B-FR-005",
       "B-FR-009"
      ],
      "component_ids": [
       "B-CMP-007",
       "B-CMP-008"
      ],
      "layout": [
       {
        "name": "紀錄檢視區",
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 6,
        "component_ids": [
         "B-CMP-007"
        ],
        "note": "只讀的批次時間軸"
       },
       {
        "name": "匯出控制區",
        "x": 0,
        "y": 6,
        "w": 12,
        "h": 6,
        "component_ids": [
         "B-CMP-008"
        ],
        "note": "離線匯出按鈕"
       }
      ],
      "states": {
       "default": "顯示最新完成批次，匯出按鈕可用。",
       "loading": "正在生成加密紀錄檔。",
       "empty": "無已完成批次。",
       "error": "寫入記錄失敗或匯出路徑錯誤。"
      },
      "viewport": "desktop 1440x900"
     }
    ],
    "components": [
     {
      "id": "B-CMP-001",
      "name": "實體原料驗證鎖扣顯示器",
      "type": "display-widget",
      "description": "顯示原料效期與種類，並視覺化機械鎖扣狀態。若效期不符，UI 呈現鎖定影像且禁用操作。",
      "states": [
       "default (開鎖/綠色)",
       "hover (懸停檢視詳細資訊)",
       "disabled (鎖死/紅色)",
       "error (效期過期)"
      ],
      "interactions": [
       "點擊檢視批次細節",
       "系統自動觸發鎖定時無操作權限"
      ],
      "tokens": [
       "status-lock-open",
       "status-lock-closed",
       "color-success",
       "color-danger",
       "font-monospaced"
      ]
     },
     {
      "id": "B-CMP-002",
      "name": "即時狀態與緊急停止物理鍵",
      "type": "control-button",
      "description": "包含系統運行狀態指示燈與實體緊急停止按鈕的數位映射。緊急停止鍵為機械式設計，需物理力氣按下 (UI 模擬阻力)。",
      "states": [
       "default (綠色/運行中)",
       "hover (懸停準備)",
       "disabled (緊急狀態下鎖定)",
       "error (異常降溫啟動)"
      ],
      "interactions": [
       "點擊緊急停止觸發 FLOW-03 中的停機保護",
       "長按顯示延遲關閉提示"
      ],
      "tokens": [
       "btn-emergency-stop",
       "indicator-led-green",
       "indicator-led-red"
      ]
     },
     {
      "id": "B-CMP-003",
      "name": "混合式操作介面觸覺回饋區",
      "type": "interactive-area",
      "description": "模擬觸覺回饋的按鈕區域，用於啟動加熱、投料與攪拌控制序列。",
      "states": [
       "default (可點擊)",
       "hover (高亮)",
       "disabled (序列執行中或鎖扣未開啟)",
       "error (溫度異常)"
      ],
      "interactions": [
       "點擊觸發自動控制序列",
       "誤操作時系統拒絕並提示"
      ],
      "tokens": [
       "btn-control-primary",
       "feedback-haptic-visual"
      ]
     },
     {
      "id": "B-CMP-004",
      "name": "實體化溫度曲線與熟成指引環",
      "type": "visualization-ring",
      "description": "以實體光環形式顯示目標溫度曲線，並提供位置調整指引。",
      "states": [
       "default (環位於正確角度)",
       "hover (可拖拽調整模擬)",
       "disabled (熟成階段結束)",
       "error (溫度超出範圍)"
      ],
      "interactions": [
       "系統自動調整光環位置以指引熟成",
       "用戶無法手動移動"
      ],
      "tokens": [
       "ring-temperature-target",
       "ring-position-guide"
      ]
     },
     {
      "id": "B-CMP-005",
      "name": "庫存列表卡片",
      "type": "data-list",
      "description": "顯示各原料剩餘量及效期。",
      "states": [
       "default (正常數值)",
       "hover (放大數值)"
      ],
      "interactions": [
       "點擊跳轉至原料詳細視圖"
      ],
      "tokens": [
       "card-inventory"
      ]
     },
     {
      "id": "B-CMP-006",
      "name": "實體警示燈號模擬器",
      "type": "indicator-light",
      "description": "模擬機台周邊的實體 LED 警示燈，對應原料庫存低水位。",
      "states": [
       "default (關/灰)",
       "hover (微亮預警)",
       "disabled (不可重置)"
      ],
      "interactions": [
       "系統自動觸發時強制亮起紅色"
      ],
      "tokens": [
       "led-low-stock"
      ]
     },
     {
      "id": "B-CMP-007",
      "name": "批次時間軸記錄器",
      "type": "timeline-view",
      "description": "顯示不可竄改的批次紀錄時間軸。",
      "states": [
       "default (完整時間軸)",
       "hover (放大特定事件)"
      ],
      "interactions": [
       "只讀，無編輯功能"
      ],
      "tokens": [
       "timeline-read-only"
      ]
     },
     {
      "id": "B-CMP-008",
      "name": "離線匯出控制組",
      "type": "action-group",
      "description": "提供離線批次紀錄匯出的按鈕與狀態顯示。",
      "states": [
       "default (可用)",
       "loading (生成中)"
      ],
      "interactions": [
       "點擊開始匯出"
      ],
      "tokens": [
       "btn-export-offline"
      ]
     }
    ],
    "design_tokens": {
     "colors": {
      "primary-action": "#2E7D32",
      "danger-lock": "#D32F2F",
      "warning-alert": "#F57C00",
      "success-status": "#4CAF50",
      "background-dark": "#1A1A1A",
      "surface-metal": "#262626",
      "text-light": "#ECEFF1"
     },
     "typography": {
      "heading-primary": "Helvetica Neue, sans-serif / 24px / Bold",
      "body-default": "Helvetica Neue, sans-serif / 14px / Regular",
      "monospace-data": "Roboto Mono, monospace / 12px / Medium"
     },
     "spacing": {
      "unit-small": "8px",
      "unit-medium": "16px",
      "unit-large": "32px"
     },
     "radius": {
      "corner-round": "4px",
      "corner-industrial": "0px (直角)"
     },
     "shadow": {
      "depth-metal": "0px 4px 6px rgba(0,0,0,0.5)"
     },
     "style_notes": "採用工業風設計，大量使用深灰色與金屬質感色調。所有 UI 元件邊角採直角 (corner-industrial) 以模擬實體擋板與機械結構。顏色上嚴格區分「安全綠」(效期通過)、「警示橙」(溫度臨界) 與「危險紅」(鎖死/異常)，避免使用柔和的漸層色，強調物理阻斷的嚴肅性。"
    },
    "flows": [
     {
      "id": "B-FLOW-001",
      "name": "正常投料與加熱流程",
      "feature_ids": [
       "B-FR-001",
       "B-FR-002",
       "B-FR-003",
       "B-FR-007"
      ],
      "steps": [
       {
        "id": "B-FLOW-001-S1",
        "actor": "操作人員",
        "action": "將符合效期與種類規範的原料投入機台，並確認實體擋板位置。",
        "screen_id": "B-UI-001",
        "next": [
         "B-FLOW-001-S2"
        ]
       },
       {
        "id": "B-FLOW-001-S2",
        "actor": "系統",
        "action": "執行 B-FR-001 驗證，確認鎖扣開啟 (B-FR-001)，並啟動混合式操作介面觸覺回饋 (B-FR-002)。",
        "screen_id": "B-UI-001",
        "next": [
         "B-FLOW-001-S3"
        ]
       },
       {
        "id": "B-FLOW-001-S3",
        "actor": "系統",
        "action": "啟動自動加熱、投料與攪拌控制序列 (B-FR-007)，並在熟成階段透過實體光環指引位置 (B-FR-003)。",
        "screen_id": "B-UI-001",
        "next": [
         "B-FLOW-001-S4"
        ]
       },
       {
        "id": "B-FLOW-001-S4",
        "actor": "系統",
        "action": "熟成完成，進入品質檢測與紀錄生成階段。",
        "screen_id": "B-UI-001",
        "next": []
       }
      ]
     },
     {
      "id": "B-FLOW-002",
      "name": "異常原料攔截流程",
      "feature_ids": [
       "B-FR-001",
       "B-FR-006",
       "B-FR-008"
      ],
      "steps": [
       {
        "id": "B-FLOW-002-S1",
        "actor": "操作人員",
        "action": "嘗試投入效期不符或溫度異常的原料。",
        "screen_id": "B-UI-001",
        "next": [
         "B-FLOW-002-S2"
        ]
       },
       {
        "id": "B-FLOW-002-S2",
        "actor": "系統",
        "action": "觸發 B-FR-001 鎖扣機制，拒絕加熱並啟動異常降溫與停機保護 (B-FR-008)，同時在 UI-01 顯示錯誤狀態與緊急停止物理鍵高亮。",
        "screen_id": "B-UI-001",
        "next": []
       }
      ]
     },
     {
      "id": "B-FLOW-003",
      "name": "庫存低水位警示流程",
      "feature_ids": [
       "B-FR-010"
      ],
      "steps": [
       {
        "id": "B-FLOW-003-S1",
        "actor": "系統",
        "action": "偵測到原料庫存低於安全水位。",
        "screen_id": "B-UI-002",
        "next": [
         "B-FLOW-003-S2"
        ]
       },
       {
        "id": "B-FLOW-003-S2",
        "actor": "系統",
        "action": "啟動 B-FR-010 實體警示燈號，在 UI-02 上強制亮起紅色警示燈，並顯示庫存列表。",
        "screen_id": "B-UI-002",
        "next": []
       }
      ]
     },
     {
      "id": "B-FLOW-004",
      "name": "批次紀錄匯出流程",
      "feature_ids": [
       "B-FR-005",
       "B-FR-009"
      ],
      "steps": [
       {
        "id": "B-FLOW-004-S1",
        "actor": "操作人員",
        "action": "點擊離線批次紀錄匯出介面 (UI-03) 的匯出按鈕。",
        "screen_id": "B-UI-003",
        "next": [
         "B-FLOW-004-S2"
        ]
       },
       {
        "id": "B-FLOW-004-S2",
        "actor": "系統",
        "action": "生成不可竄改的批次紀錄 (B-FR-005) 並準備匯出。",
        "screen_id": "B-UI-003",
        "next": []
       }
      ]
     }
    ]
   },
   "system": {
    "architecture": {
     "summary": "方案 B 採用「模組化物理引導系統」，核心設計為離線運作的嵌入式控制單元搭配實體機械機構。系統透過讀取原料包 RFID/條碼驗證效期與種類（B-FR-001），利用機械鎖扣物理阻斷加熱流程；混合式介面結合觸控螢幕與實體按鈕提供觸覺回饋（B-FR-002）；熟成階段運用實體光環與機械計時器進行位置指引（B-FR-003）。所有控制序列、檢測邏輯與批次紀錄均存儲於機台本地，符合離線運作要求，異常時啟動物理隔離與自動斷電機制。",
     "components": [
      {
       "name": "Physical Lockout Mechanism Module (PLMM)",
       "responsibility": "執行 B-FR-001（效期驗證鎖扣）與 B-FR-008（異常降溫停機），控制加熱元件通斷及攪拌馬達物理鎖定。",
       "technology": "Electromechanical solenoids + Limit switches + RFID Reader",
       "status": "CONFIRMED"
      },
      {
       "name": "Hybrid HMI Controller",
       "responsibility": "處理 B-FR-002（觸覺回饋）與 B-FR-006（狀態顯示/緊急停止），整合 10 吋觸控面板與實體急停鍵。",
       "technology": "Embedded Linux (ARM) + Industrial HMI Touchscreen + Physical Keypad",
       "status": "CONFIRMED"
      },
      {
       "name": "Local Data Vault",
       "responsibility": "管理 B-FR-005（不可竄改紀錄）與 B-FR-009（離線匯出），儲存批次數據並提供 USB 匯出接口。",
       "technology": "Encrypted Flash Storage (AES-256) + Encrypted SD Card Slot",
       "status": "CONFIRMED"
      },
      {
       "name": "Sensor Fusion Unit",
       "responsibility": "監測溫度、魔力濃度與液面，驅動 B-FR-003（實體光環指引）與 B-FR-004（品質檢測）。",
       "technology": "Thermocouples + Mana Sensor (Proprietary) + Capacitive Level Sensors",
       "status": "CONFIRMED"
      },
      {
       "name": "Inventory Alert System",
       "responsibility": "執行 B-FR-010（低水位實體警示燈）與庫存管理邏輯。",
       "technology": "LED Matrix + Optical Encoders",
       "status": "CONFIRMED"
      }
     ],
     "data_flows": [
      "原料包 RFID → PLMM 讀取模組 → 效期/種類驗證邏輯 → (若不符) 觸發機械鎖扣閉鎖",
      "感測器數據流 → Sensor Fusion Unit → 即時狀態計算 → 驅動實體光環位置與螢幕顯示",
      "操作者輸入 (配方選擇/暫停) → Hybrid HMI Controller → PLC 控制序列 → 加熱/攪拌馬達",
      "批次完成訊號 → Local Data Vault → 生成加密批次紀錄 (Batch Record) → USB 匯出接口",
      "庫存條碼掃描 → Inventory Alert System → LED 警示燈狀態更新"
     ]
    },
    "data_entities": [
     {
      "id": "B-DATA-001",
      "name": "IngredientPack",
      "description": "原料包實體資訊與驗證結果，用於 B-FR-001。",
      "fields": [
       {
        "name": "pack_id",
        "type": "string",
        "required": true,
        "description": "原料包唯一識別碼 (RFID/條碼)"
       },
       {
        "name": "ingredient_type",
        "type": "string",
        "required": true,
        "description": "原料種類"
       },
       {
        "name": "expiry_date",
        "type": "timestamp",
        "required": true,
        "description": "效期時間點"
       },
       {
        "name": "batch_number",
        "type": "string",
        "required": true,
        "description": "生產批號"
       }
      ],
      "feature_ids": [
       "B-FR-001"
      ]
     },
     {
      "id": "B-DATA-002",
      "name": "ProcessStep",
      "description": "當前釀造步驟狀態，用於 B-FR-003 與 B-FR-007。",
      "fields": [
       {
        "name": "step_id",
        "type": "string",
        "required": true,
        "description": "步驟編號"
       },
       {
        "name": "target_temp",
        "type": "float",
        "required": true,
        "description": "目標溫度"
       },
       {
        "name": "current_temp",
        "type": "float",
        "required": true,
        "description": "當前溫度"
       },
       {
        "name": "duration_remaining",
        "type": "integer",
        "required": true,
        "description": "剩餘時長 (分鐘)"
       },
       {
        "name": "is_active",
        "type": "boolean",
        "required": true,
        "description": "步驟是否執行中"
       }
      ],
      "feature_ids": [
       "B-FR-003",
       "B-FR-007"
      ]
     },
     {
      "id": "B-DATA-003",
      "name": "BatchRecord",
      "description": "不可竄改的批次完整紀錄，用於 B-FR-005、REQ-003 與 GOAL-003。",
      "fields": [
       {
        "name": "record_hash",
        "type": "string",
        "required": true,
        "description": "加密雜湊值 (防篡改)"
       },
       {
        "name": "ingredients_used",
        "type": "array",
        "required": true,
        "description": "使用的原料包清單"
       },
       {
        "name": "temperature_curve",
        "type": "array",
        "required": true,
        "description": "溫度隨時間變化點"
       },
       {
        "name": "quality_result",
        "type": "string",
        "required": true,
        "description": "檢測結果 (合格/不合格)"
       },
       {
        "name": "operator_id",
        "type": "string",
        "required": true,
        "description": "操作者 ID"
       },
       {
        "name": "export_timestamp",
        "type": "timestamp",
        "required": true,
        "description": "匯出時間"
       }
      ],
      "feature_ids": [
       "B-FR-005"
      ]
     },
     {
      "id": "B-DATA-004",
      "name": "InventoryLevel",
      "description": "原料庫存狀態，用於 B-FR-010 與 REQ-009。",
      "fields": [
       {
        "name": "ingredient_type",
        "type": "string",
        "required": true,
        "description": "原料種類"
       },
       {
        "name": "current_count",
        "type": "integer",
        "required": true,
        "description": "現存量"
       },
       {
        "name": "threshold_low",
        "type": "boolean",
        "required": true,
        "description": "是否低於低水位"
       }
      ],
      "feature_ids": [
       "B-FR-010"
      ]
     }
    ],
    "tech_stack": [
     {
      "area": "Core Controller",
      "choice": "Industrial Embedded Linux (e.g., Yocto-based) on ARM Cortex-A series",
      "reason": "支援離線運作、即時系統 (RTOS) 整合及高可靠性，符合 CON-005。",
      "status": "PROPOSED"
     },
     {
      "area": "Physical Actuation",
      "choice": "Solenoid valves + Servo motors for lockout mechanisms",
      "reason": "提供可靠的物理阻斷，確保 B-FR-001 與安全規範 CON-004。",
      "status": "PROPOSED"
     },
     {
      "area": "Storage",
      "choice": "Encrypted NAND Flash + Write-once SD Cards for backups",
      "reason": "確保批次紀錄不可竄改並支援離線匯出 (B-FR-005, B-FR-009)。",
      "status": "PROPOSED"
     },
     {
      "area": "HMI Interface",
      "choice": "10-inch Industrial Touchscreen + Physical Keypad Module",
      "reason": "符合 CON-003 MVP 平台限制，無手機 App 開發需求。",
      "status": "CONFIRMED"
     },
     {
      "area": "Safety Sensors",
      "choice": "High-temp Thermocouples + Custom Mana Flux Sensor",
      "reason": "滿足 CON-004 過熱斷電與魔力外洩偵測需求。",
      "status": "PROPOSED"
     }
    ],
    "risks": [
     {
      "id": "B-RISK-001",
      "description": "離線運作導致無法即時接收遠端安全更新或配方修補。",
      "likelihood": "medium",
      "impact": "high",
      "mitigation": "建立本地版本管理機制，透過 USB 定期手動更新韌體；設計時考慮韌體簽名驗證 (CON-005)。",
      "status": "PROPOSED"
     },
     {
      "id": "B-RISK-002",
      "description": "實體機械鎖扣故障導致無法關閉加熱，違反安全規範。",
      "likelihood": "low",
      "impact": "critical",
      "mitigation": "採用雙重機械鎖定設計 (Redundant Solenoids) 並配備硬線式緊急斷電迴路 (Hardwired E-Stop)，獨立於軟體控制。",
      "status": "CONFIRMED"
     },
     {
      "id": "B-RISK-003",
      "description": "研發成本超支超過 1,200 萬艾爾瓦幣預算 (CON-001)。",
      "likelihood": "medium",
      "impact": "high",
      "mitigation": "採用模組化設計以重用通用元件；優先開發核心安全功能，非關鍵美學功能延後。",
      "status": "INFERRED"
     },
     {
      "id": "B-RISK-004",
      "description": "魔力感測器技術成熟度不足或成本過高。",
      "likelihood": "unknown",
      "impact": "high",
      "mitigation": "進行供應商驗證與原型測試；若無法在預算內解決，評估替代感測邏輯 (如間接推導)。",
      "status": "PROPOSED"
     }
    ],
    "estimates": {
     "cost_range": "8,500,000 - 1,150,000 艾爾瓦幣 (含硬體打樣與風險緩衝)",
     "duration_range": "13 - 14 個月",
     "team": "Embedded SW Engineer x2, Mechanical Designer x1, Safety Compliance Specialist x1, Embedded HW Engineer x1",
     "basis": "基於 CON-001 預算上限與 CON-002 期限，排除手機 App 開發成本 (CON-003)，假設使用現有工業級感測器模組。工期估算包含硬體打樣、安規驗證與量產準備。",
     "status": "INFERRED"
    },
    "decisions": [
     {
      "id": "B-DEC-001",
      "decision": "採用完全離線運作架構，拒絕開發手機 App 遠端監控功能。",
      "reason": "符合硬限制 CON-003 (MVP 為機台面板) 與 CON-005 (離線運作)，避免 ISS-001 的衝突。批次紀錄透過 USB 匯出滿足公會需求。",
      "alternatives": [
       "開發簡易 Web Server 供區域網存取 (需額外網路硬體與資安風險)",
       "延後至量產後再評估遠端功能"
      ],
      "req_ids": [
       "REQ-005",
       "CON-003",
       "CON-005"
      ]
     },
     {
      "id": "B-DEC-002",
      "decision": "實體光環與機械計時器作為熟成階段的主要指引方式，螢幕僅作輔助顯示。",
      "reason": "符合方案 B 核心策略「物理阻斷」與觸覺回饋需求 (B-FR-003)，降低對螢幕解析度依賴，提升學徒操作準確率 (USR-002)。",
      "alternatives": [
       "僅靠螢幕顯示數字",
       "聲音提示"
      ],
      "req_ids": [
       "REQ-006",
       "GOAL-004"
      ]
     },
     {
      "id": "B-DEC-003",
      "decision": "批次紀錄採用本地加密寫入，匯出時生成不可竄改的簽名檔案。",
      "reason": "滿足 GOAL-003 (可追溯) 與 CON-006 (保存 3 年)，確保即使離線也能提供可靠證據給品管員 (USR-004)。",
      "alternatives": [
       "依賴雲端同步後再匯出 (違反 CON-005)",
       "僅存儲未加密日誌"
      ],
      "req_ids": [
       "REQ-005",
       "GOAL-003"
      ]
     }
    ]
   },
   "origin": "generated",
   "derived_from": []
  }
 ],
 "comparison": [],
 "traceability": {
  "B": [
   {
    "req": "REQ-001",
    "fr": "B-FR-007",
    "ui": [],
    "cmp": [],
    "ac": [
     "B-AC-008"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-002",
    "fr": "B-FR-001",
    "ui": [],
    "cmp": [],
    "ac": [
     "B-AC-001",
     "B-AC-002"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-003",
    "fr": "B-FR-003",
    "ui": [
     "B-UI-001"
    ],
    "cmp": [
     "B-CMP-001",
     "B-CMP-002",
     "B-CMP-003",
     "B-CMP-004"
    ],
    "ac": [
     "B-AC-004"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-003",
    "fr": "B-FR-008",
    "ui": [],
    "cmp": [],
    "ac": [
     "B-AC-009"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-004",
    "fr": "B-FR-004",
    "ui": [],
    "cmp": [],
    "ac": [
     "B-AC-005"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-005",
    "fr": "B-FR-005",
    "ui": [
     "B-UI-003"
    ],
    "cmp": [
     "B-CMP-007",
     "B-CMP-008"
    ],
    "ac": [
     "B-AC-006"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-005",
    "fr": "B-FR-009",
    "ui": [
     "B-UI-003"
    ],
    "cmp": [
     "B-CMP-007",
     "B-CMP-008"
    ],
    "ac": [
     "B-AC-010"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-006",
    "fr": "B-FR-002",
    "ui": [
     "B-UI-001"
    ],
    "cmp": [
     "B-CMP-001",
     "B-CMP-002",
     "B-CMP-003",
     "B-CMP-004"
    ],
    "ac": [
     "B-AC-003"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-006",
    "fr": "B-FR-006",
    "ui": [
     "B-UI-001"
    ],
    "cmp": [
     "B-CMP-001",
     "B-CMP-002",
     "B-CMP-003",
     "B-CMP-004"
    ],
    "ac": [
     "B-AC-007"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-007",
    "fr": "",
    "ui": [],
    "cmp": [],
    "ac": []
   },
   {
    "req": "REQ-008",
    "fr": "",
    "ui": [],
    "cmp": [],
    "ac": []
   },
   {
    "req": "REQ-009",
    "fr": "B-FR-010",
    "ui": [
     "B-UI-002"
    ],
    "cmp": [
     "B-CMP-005",
     "B-CMP-006"
    ],
    "ac": [
     "B-AC-011"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-010",
    "fr": "",
    "ui": [],
    "cmp": [],
    "ac": []
   }
  ]
 },
 "validation": {
  "passed": true,
  "issues": [
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "開發階段「整合測試與離線壓力測試」引用不存在的功能 ['ALL']",
    "proposal_id": "A",
    "refs": []
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "A-DATA-001 引用不存在的功能 ['REQ-003', 'REQ-004', 'REQ-005']",
    "proposal_id": "A",
    "refs": [
     "A-DATA-001"
    ]
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "A-DATA-002 引用不存在的功能 ['REQ-002']",
    "proposal_id": "A",
    "refs": [
     "A-DATA-002"
    ]
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "A-DATA-003 引用不存在的功能 ['REQ-006']",
    "proposal_id": "A",
    "refs": [
     "A-DATA-003"
    ]
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "A-DATA-004 引用不存在的功能 ['REQ-009']",
    "proposal_id": "A",
    "refs": [
     "A-DATA-004"
    ]
   },
   {
    "code": "UNKNOWN_REQ_REF",
    "severity": "warning",
    "message": "A-DEC-001 引用不存在的需求 ['CON-005']",
    "proposal_id": "A",
    "refs": [
     "A-DEC-001"
    ]
   },
   {
    "code": "UNKNOWN_REQ_REF",
    "severity": "warning",
    "message": "A-DEC-002 引用不存在的需求 ['CON-006']",
    "proposal_id": "A",
    "refs": [
     "A-DEC-002"
    ]
   },
   {
    "code": "UNKNOWN_REQ_REF",
    "severity": "warning",
    "message": "A-DEC-003 引用不存在的需求 ['CON-003']",
    "proposal_id": "A",
    "refs": [
     "A-DEC-003"
    ]
   },
   {
    "code": "UNKNOWN_REQ_REF",
    "severity": "warning",
    "message": "A-DEC-004 引用不存在的需求 ['GOAL-004']",
    "proposal_id": "A",
    "refs": [
     "A-DEC-004"
    ]
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "開發階段「系統整合測試與安全規範驗證」引用不存在的功能 ['所有']",
    "proposal_id": "B",
    "refs": []
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "開發階段「量產準備與文件交付」引用不存在的功能 ['所有']",
    "proposal_id": "B",
    "refs": []
   },
   {
    "code": "UNKNOWN_REQ_REF",
    "severity": "warning",
    "message": "B-DEC-001 引用不存在的需求 ['CON-003', 'CON-005']",
    "proposal_id": "B",
    "refs": [
     "B-DEC-001"
    ]
   },
   {
    "code": "UNKNOWN_REQ_REF",
    "severity": "warning",
    "message": "B-DEC-002 引用不存在的需求 ['GOAL-004']",
    "proposal_id": "B",
    "refs": [
     "B-DEC-002"
    ]
   },
   {
    "code": "UNKNOWN_REQ_REF",
    "severity": "warning",
    "message": "B-DEC-003 引用不存在的需求 ['GOAL-003']",
    "proposal_id": "B",
    "refs": [
     "B-DEC-003"
    ]
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "C-DATA-001 引用不存在的功能 ['REQ-005']",
    "proposal_id": "C",
    "refs": [
     "C-DATA-001"
    ]
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "C-DATA-002 引用不存在的功能 ['REQ-002']",
    "proposal_id": "C",
    "refs": [
     "C-DATA-002"
    ]
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "C-DATA-003 引用不存在的功能 ['REQ-008']",
    "proposal_id": "C",
    "refs": [
     "C-DATA-003"
    ]
   },
   {
    "code": "UNKNOWN_REQ_REF",
    "severity": "warning",
    "message": "C-DEC-001 引用不存在的需求 ['CON-003', 'ISS-001']",
    "proposal_id": "C",
    "refs": [
     "C-DEC-001"
    ]
   },
   {
    "code": "UNKNOWN_REQ_REF",
    "severity": "warning",
    "message": "C-DEC-002 引用不存在的需求 ['CON-005']",
    "proposal_id": "C",
    "refs": [
     "C-DEC-002"
    ]
   },
   {
    "code": "UNKNOWN_REQ_REF",
    "severity": "warning",
    "message": "C-DEC-003 引用不存在的需求 ['C-FR-002']",
    "proposal_id": "C",
    "refs": [
     "C-DEC-003"
    ]
   },
   {
    "code": "UNKNOWN_REQ_REF",
    "severity": "warning",
    "message": "C-DEC-004 引用不存在的需求 ['C-FR-003']",
    "proposal_id": "C",
    "refs": [
     "C-DEC-004"
    ]
   }
  ],
  "diversity": {
   "A-B": 0.841,
   "A-C": 0.83,
   "B-C": 0.899
  }
 },
 "decision_items": [
  "待決議題 ISS-001：手機遠端監控：訪談需求與 MVP 平台限制衝突，需決策",
  "待決議題 ISS-002：保固 1 年或 2 年",
  "待決議題 ISS-003：原料包是否開放第三方供應商",
  "待決議題 ISS-004：不合格成品要銷毀還是降級為次級藥水",
  "矛盾 REQ-010：可用手機遠端查看釀造狀態",
  "方案 B 的成本／工期為 INFERRED，需補資料確認"
 ],
 "selection": null
}
```
<!-- canonical-spec:end -->
