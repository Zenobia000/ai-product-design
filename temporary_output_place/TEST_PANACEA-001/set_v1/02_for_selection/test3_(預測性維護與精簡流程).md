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
| 產生時間 | 2026-12-20T16:05:48+08:00 |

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

## 方案 C：預測性維護與精簡流程

- 方案版本：v1（generated）
- 核心策略：利用有限的研發預算，將資源集中於核心加熱與攪拌模組的精準控制，並透過內部演算法預測設備故障與原料需求。

策略是極大化單機產能：透過優化熟成階段的溫度曲線演算，減少人為監控頻率；同時在離線模式下預先計算補貨量，並在介面中以簡潔的庫存圖示呈現，而非即時數據串流。
- 設計理由：此方向回應 CON-001 (預算限制) 與 GOAL-002 (降低報廢率)。它將原本用於手機 App 開發的成本轉化為更強大的本地預測演算法，直接解決 FND-001 (顧火是最大痛點)。

需求對應：REQ-008, REQ-009, GOAL-002, CON-001, GOAL-001
- 取捨：功能取捨：不內建複雜的多台集中管理系統 (OPT-001)，專注於單機效能最大化。；資料延遲：庫存與產量統計需透過物理介面的觸控查詢或定期批次讀取，非即時流式更新。
- 與其他方案的差異：系統架構：採用極簡化嵌入式系統 (RTOS)，移除所有雲端通訊模組以節省硬體成本並提升穩定性。；使用者流程：將「監控」轉變為「預測」，系統會主動建議最佳介入時機而非等待異常發生。；介面結構：高度精簡的儀表板，僅顯示當前步驟、剩餘時間與關鍵閾值，移除所有非必要的圖表裝飾
- 最適合：適用於預算緊迫、需要快速量產且工坊環境較為單純的中小型煉金工作室。適合追求「高性價比」與「極致穩定」的老闆。

### C.1 產品概述

本方案「方案 C」採用極簡化嵌入式 RTOS 架構，移除所有雲端模組以符合預算限制並確保離線穩定性。系統核心轉向本地預測演算法，透過優化熟成階段的溫度曲線計算與庫存預先推導，大幅降低人工監控頻率。此設計將原本用於手機 App 的開發資源轉化為更強大的本地邏輯，直接解決「顧火」為最大痛點的問題，同時滿足單機產能極大化的目標。

### C.2 開發目標

- 在有限預算與無雲端連接下，實現單鍋人工看顧時間降至 30 分鐘以內。
- 利用本地演算法將報廢率從 18% 壓制至 5% 以下。
- 透過簡潔的儀表板介面，讓經驗淺的學徒也能掌握熟成階段的微小溫差變化。
- 完全移除雲端依賴，確保在《艾爾瓦煉金器具安全規範》要求下嚴格遵守離線運作與資料隱私。

### C.3 目標使用者

- 工坊煉金師：主要操作者，需減少顧火時間並管理產量統計。
- 煉金學徒：經驗淺，需要直覺式的視覺提示、步驟引導與明確的錯誤說明。
- 工坊老闆：關心離線狀態下的產量、報廢率與原料庫存狀況。

### C.4 開發限制與遵守方式

| 限制 | 內容 | 類別 | 硬限制 | 本方案遵守方式 |
|---|---|---|---|---|
| CON-001 | 研發總預算 1,200 萬艾爾瓦幣，含硬體打樣 | budget | 是 | 透過移除雲端模組、簡化 UI 裝飾與採用輕量級 RTOS，大幅降低硬體 BOM 成本與軟體開發工时，確保總研發預算控制在 1,200 萬艾爾瓦幣以內。 |
| CON-002 | 14 個月內完成可量產機型 | deadline | 是 | 採用成熟且廣泛使用的嵌入式 RTOS (如 FreeRTOS) 與標準感測器介面，避免開源新晶片或複雜客製化作業系統，確保在 14 個月內完成可量產機型。 |
| CON-003 | MVP 操作介面為機台 10 吋觸控面板，不開發手機 App | platform | 是 | 完全放棄手機 App 開發計畫，將所有資源集中於機台 10 吋觸控面板的介面優化與本地演算法強化，嚴格遵守 MVP 平台限制。 |
| CON-004 | 符合《艾爾瓦煉金器具安全規範》：過熱自動斷電、魔力外洩偵測、緊急停止鍵 | legal | 是 | 在 RTOS 核心層面實作硬體看門狗機制，一旦偵測過熱、魔力外洩或緊急按鈕觸發，立即切斷電源並啟動警示，符合《艾爾瓦煉金器具安全規範》。 |
| CON-005 | 必須可完全離線運作，資料可之後再同步 | technical | 是 | 系統設計為完全離線運作，所有資料寫入本地加密儲存區，僅在必要時（如維護週期）提供手動同步機制，不依賴即時網路連線。 |
| CON-006 | 批次紀錄至少保存 3 年 | legal | 是 | 本地資料庫設計包含自動輪替與長期存儲邏輯，確保批次紀錄至少保存 3 年，並透過硬體加密模組防止資料竄改。 |

### C.5 術語

| 術語 | 英文 | 定義 |
|---|---|---|
| 原料包 | Ingredient Pack | 預先配好、帶批號與效期的原料包裝 |
| 批次紀錄 | Batch Record | 每一鍋的配方、原料、溫度曲線、檢測結果與操作者紀錄 |
| 熟成 | Maturation | 釀造最後的恆溫靜置階段，對溫度最敏感 |
| 萬靈藥 | Panacea | 虛構的通用恢復藥水 |
| 魔力濃度 | Mana Concentration | 藥液中魔力的含量指標 |

### C.6 需求對應

| 需求 | 優先級 | 內容 | 對應功能 |
|---|---|---|---|
| REQ-001 | must | 使用者選擇配方後，機器自動完成加熱、投料、攪拌、熟成 | C-FR-001、C-FR-002 |
| REQ-002 | must | 辨識原料包種類與效期，不符或過期時拒絕啟動 | C-FR-001 |
| REQ-003 | must | 即時監測溫度、魔力濃度與液面，異常時自動降溫停機並警示 | C-FR-001、C-FR-002 |
| REQ-004 | must | 每批完成後自動品質檢測，合格才裝瓶，不合格隔離並記錄原因 | C-FR-001 |
| REQ-005 | must | 每批產生不可竄改的完整批次紀錄，可一鍵匯出給公會品管員 | C-FR-001、C-FR-005 |
| REQ-006 | must | 顯示目前步驟、剩餘時間與即時數值，並可暫停、手動介入與緊急停止 | C-FR-001、C-FR-004 |
| REQ-007 | should | 煉金師可建立與調整自訂配方，並先小量試釀 | — |
| REQ-008 | should | 工坊老闆可查看產量、報廢率與原料用量統計 | C-FR-006 |
| REQ-009 | should | 原料包庫存不足時提醒補貨 | C-FR-003 |
| REQ-010 | should | 可用手機遠端查看釀造狀態 | — |

### C.7 功能

| ID | 功能 | 說明 | 需求 | 優先級 | 類型 | 狀態 |
|---|---|---|---|---|---|---|
| C-FR-001 | 極簡化 RTOS 嵌入式系統架構 | 採用輕量化即時作業系統 (RTOS)，移除所有 Wi-Fi/藍牙模組與雲端通訊介面，確保系統在斷網環境下仍能穩定執行核心加熱與攪拌控制邏輯。 | REQ-001、REQ-002、REQ-003、REQ-004、REQ-005、REQ-006 | must | background | PROPOSED |
| C-FR-002 | 預測性熟成溫度曲線演算引擎 | 內建本地運算模組，根據原料特性自動生成最佳化熟成溫度曲線。系統會主動計算並建議最佳介入時機與攪拌頻率，而非等待異常發生。 | REQ-001、REQ-003 | must | background | PROPOSED |
| C-FR-003 | 離線庫存預先計算與圖示化提示 | 系統在離線模式下，根據歷史數據與當前進度預先計算補貨量。介面僅以簡潔的庫存圖示（如填充條或簡單圖標）呈現原料狀態，移除即時數據串流裝飾。 | REQ-009 | should | ui | PROPOSED |
| C-FR-004 | 高度精簡儀表板 (Dashboard) | 介面僅顯示當前步驟、剩餘時間與關鍵閾值（溫度、魔力濃度）。移除所有非必要圖表，使用大字體與高對比色塊呈現學徒可快速理解的狀態。 | REQ-006 | must | ui | PROPOSED |
| C-FR-005 | 本地加密批次紀錄管理 | 所有批次資料（配方、原料、溫度曲線、檢測結果）均儲存於機台本地加密磁碟，符合不可竄改需求，並支援隨時匯出給品管員。 | REQ-005 | must | background | PROPOSED |
| C-FR-006 | 本地產量與報廢率統計模組 | 在離線環境下，系統自動彙整當期生產數據，提供老闆可檢視的產量、報廢率與原料用量統計圖表（僅限於機台介面）。 | REQ-008 | should | ui | PROPOSED |

### C.8 非功能需求

| ID | 類別 | 場景 | 指標 | 目標 | 驗證方式 | 狀態 |
|---|---|---|---|---|---|---|
| C-NFR-001 | Performance | 系統在無網路環境下執行熟成階段的溫度曲線演算與攪拌控制。 | 中央處理單元 (CPU) 負載與記憶體佔用率。 | < 80% CPU, < 60% RAM during heavy computation | 透過 RTOS 監控介面驗證資源使用率，確保不會因本地運算導致系統癱瘓。 | INFERRED |
| C-NFR-002 | Reliability | 機台發生過熱或魔力濃度異常時。 | 從偵測到執行緊急停機 (Emergency Stop) 的時間延遲。 | < 100ms | 透過硬體看門狗與軟體日誌驗證反應時間是否符合安全規範。 | PROPOSED |
| C-NFR-003 | Security | 批次紀錄資料的儲存與讀取。 | 資料加密強度與防篡改機制效能。 | AES-256 加密，且任何寫入操作需經過數位簽章驗證。 | 符合《艾爾瓦煉金器具安全規範》中的資料完整性要求。 | CONFIRMED |
| C-NFR-004 | Usability | 經驗淺的學徒在 30 分鐘內理解熟成階段的溫度變化提示。 | 使用者任務完成時間 (Task Completion Time) 與錯誤操作次數。 | < 30 mins for learning curve, Error rate < 5% | 透過內部測試團隊進行模擬操作評估介面直覺性。 | PROPOSED |
| C-NFR-005 | Maintainability | 系統軟體韌體更新或故障排除。 | 現場重啟時間與除錯資訊可讀性。 | < 5 mins for reboot, Clear logs on RTOS console | 模擬斷電重啟與日誌檢查流程。 | INFERRED |

### C.9 模組結構

| ID | 模組 | 職責 | 功能 |
|---|---|---|---|
| C-MOD-001 | 核心控制模組 (Core Control Module) | 負責加熱、攪拌、熟成的即時控制與安全斷電邏輯。 | C-FR-001、C-FR-002 |
| C-MOD-002 | 本地預測與演算模組 (Local Prediction Engine) | 內建演算法，進行溫度曲線優化、故障預測與離線庫存計算。 | C-FR-002、C-FR-003 |
| C-MOD-003 | 簡潔 UI 呈現模組 (Minimalist UI Module) | 渲染高度精簡的儀表板，處理圖示化庫存顯示與步驟提示。 | C-FR-004、C-FR-006 |
| C-MOD-004 | 資料儲存與合規模組 (Compliance & Storage Module) | 管理本地加密資料庫、批次紀錄生成與匯出功能。 | C-FR-005 |

### C.10 介面清單

| ID | 介面 | 用途 | 功能 | 元件 | 視窗 |
|---|---|---|---|---|---|
| C-UI-001 | 極簡儀表板 (Dashboard) | 顯示離線庫存預先計算結果與核心模組狀態，避免即時數據串流干擾。 | C-FR-003、C-FR-004、C-FR-006 | C-CMP-001、C-CMP-002、C-CMP-003、C-CMP-004、C-CMP-005、C-CMP-006 | desktop 1440x900 |

### C.11 UI/UX 與線框圖

#### C-UI-001 極簡儀表板 (Dashboard)

顯示離線庫存預先計算結果與核心模組狀態，避免即時數據串流干擾。

```text
+-----------------------------------------------------------------------+
|Header [CMP-001]                                                       |
|                                                                       |
+-----------------------------------+-----------------------------------+
|Inventory Overview [CMP-002,CMP-003|Production Stats [CMP-004]         |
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
|Prediction Alert [CMP-005]                                             |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
+-----------------------------------------------------------------------+
|Footer [CMP-006]                                                       |
|                                                                       |
+-----------------------------------------------------------------------+
```

操作狀態：

- **default**：顯示預先計算好的庫存圖示（如：原料剩餘量條）、模組健康度概覽、產量統計圖表。無即時數據閃爍。
- **loading**：僅在初始化離線計算時出現全螢幕或區塊加載進度，隨後快速切換至 default 狀態。
- **empty**：當無批次資料時，核心區域顯示「等待新批次」靜態提示圖示。
- **error**：若本地加密驗證失敗或資料庫讀取錯誤，Header 與 Footer 顯示紅色警示，主內容區顯示局部替換訊息。

<details><summary>版面結構資料（可供 Figma 重建）</summary>

```json
{
 "screen_id": "C-UI-001",
 "viewport": "desktop 1440x900",
 "grid": {
  "columns": 12
 },
 "regions": [
  {
   "name": "Header",
   "x": 0,
   "y": 0,
   "w": 12,
   "h": 1,
   "component_ids": [
    "C-CMP-001"
   ],
   "note": "顯示系統名稱與當前運行模式（離線/本地加密）"
  },
  {
   "name": "Inventory Overview",
   "x": 0,
   "y": 1,
   "w": 6,
   "h": 5,
   "component_ids": [
    "C-CMP-002",
    "C-CMP-003"
   ],
   "note": "左側：離線庫存圖示化提示；右側：核心加熱/攪拌模組狀態"
  },
  {
   "name": "Production Stats",
   "x": 6,
   "y": 1,
   "w": 6,
   "h": 5,
   "component_ids": [
    "C-CMP-004"
   ],
   "note": "右側：本地產量與報廢率統計（靜態圖表）"
  },
  {
   "name": "Prediction Alert",
   "x": 0,
   "y": 6,
   "w": 12,
   "h": 2,
   "component_ids": [
    "C-CMP-005"
   ],
   "note": "底部：預測性維護警告或補貨建議"
  },
  {
   "name": "Footer",
   "x": 0,
   "y": 8,
   "w": 12,
   "h": 1,
   "component_ids": [
    "C-CMP-006"
   ],
   "note": "系統狀態與版本資訊"
  }
 ]
}
```
</details>

#### 元件

| ID | 元件 | 類型 | 說明 | 狀態 | 互動 | Token |
|---|---|---|---|---|---|---|
| C-CMP-001 | System Header | header-bar | 顯示方案名稱「預測性維護系統」與當前模式指示燈（本地/離線） | default、hover | 無點擊操作，僅視覺反饋 | color-primary、text-white |
| C-CMP-002 | Inventory Icon Card | card | 以圖示化方式顯示原料庫存（如：油桶、粉袋圖示），非數值表格。 | default、empty、low-stock | 點擊可查看離線計算的詳細補貨建議 | icon-material、color-ingredient |
| C-CMP-003 | Module Status Indicator | status-badge | 顯示加熱與攪拌模組的預測健康度（基於演算法推論） | healthy、warning、critical | 無 | color-success、color-warning、color-danger |
| C-CMP-004 | Production Stat Chart | static-chart | 顯示本地計算的產量與報廢率趨勢，採用簡潔線條圖。 | default、empty | 無即時互動 | color-line-primary |
| C-CMP-005 | Prediction Alert Banner | alert-banner | 顯示預測性維護建議（如：「建議更換攪拌葉片」或「需補貨 A 原料」） | info、warning、success | 點擊可前往詳細記錄 | color-alert |
| C-CMP-006 | System Footer | footer-bar | 顯示本地加密批次紀錄狀態與系統版本，強調數據安全性。 | default | 無 | text-muted |

### C.12 外觀（Design Tokens）

採用工業風與極簡主義結合。色調以大地色系（米白、深綠）為主，反映熟成過程的自然感與穩重感。無過多動畫，強調「離線」與「靜態分析」的穩定性。圖示化庫存設計旨在降低操作員認知負荷，符合預算限制下的效率最大化策略。

**色彩**

| Token | 值 |
|---|---|
| color-primary | #2E7D32 |
| color-background | #F5F5F0 |
| color-surface | #FFFFFF |
| color-text-main | #1B1B1B |
| color-text-muted | #6D6D6D |
| color-warning | #FBC02D |
| color-danger | #C62828 |
| color-success | #43A047 |

**字體**

| Token | 值 |
|---|---|
| font-family-main | Noto Sans TC, Roboto, sans-serif |
| font-size-title | 24px / 600 |
| font-size-body | 14px / 400 |
| font-size-small | 12px / 400 |

**間距**

| Token | 值 |
|---|---|
| unit | 8px |
| margin-standard | 1.5rem |
| padding-card | 1rem |

**圓角**

| Token | 值 |
|---|---|
| border-radius-sm | 4px |
| border-radius-md | 8px |
| border-radius-lg | 12px |

**陰影**

| Token | 值 |
|---|---|
| elevation-1 | 0 1px 3px rgba(0,0,0,0.12) |
| elevation-2 | 0 4px 6px rgba(0,0,0,0.15) |

### C.13 使用者流程

#### C-FLOW-001 每日開機檢查與狀態確認流程（功能：C-FR-003、C-FR-004、C-FR-006）

```mermaid
flowchart TD
  C_FLOW_001_S1["操作員：登入系統，進入極簡儀表板 (UI-1)<br/>C-UI-001"]
  C_FLOW_001_S2["系統：載入離線計算好的庫存圖示與模組預測狀態，不請求即時數據串流<br/>C-UI-001"]
  C_FLOW_001_S3["操作員：檢視庫存圖示（CMP-2）與模組健康度（CMP-3），確認無需立即補貨或維修<br/>C-UI-001"]
  C_FLOW_001_S4["操作員：若發現預測性維護警告（CMP-5），點擊查看建議措施<br/>C-UI-001"]
  C_FLOW_001_S5["操作員：確認本班次產量目標（檢視 CMP-4），開始生產作業<br/>C-UI-001"]
  C_FLOW_001_S1 --> C_FLOW_001_S2
  C_FLOW_001_S2 --> C_FLOW_001_S3
  C_FLOW_001_S3 --> C_FLOW_001_S4
  C_FLOW_001_S4 --> C_FLOW_001_S5
```

1. 操作員：登入系統，進入極簡儀表板 (UI-1)（C-UI-001）
2. 系統：載入離線計算好的庫存圖示與模組預測狀態，不請求即時數據串流（C-UI-001）
3. 操作員：檢視庫存圖示（CMP-2）與模組健康度（CMP-3），確認無需立即補貨或維修（C-UI-001）
4. 操作員：若發現預測性維護警告（CMP-5），點擊查看建議措施（C-UI-001）
5. 操作員：確認本班次產量目標（檢視 CMP-4），開始生產作業（C-UI-001）

#### C-FLOW-002 離線模式下的補貨決策流程（功能：C-FR-003）

```mermaid
flowchart TD
  C_FLOW_002_S1["系統背景進程：執行離線庫存預先計算引擎"]
  C_FLOW_002_S2["操作員：在儀表板 (UI-1) 上看到更新後的庫存圖示（如：油桶變小或出現警示色）<br/>C-UI-001"]
  C_FLOW_002_S3["操作員：根據圖示提示進行人工補貨決策，無需等待即時數據更新<br/>C-UI-001"]
  C_FLOW_002_S1 --> C_FLOW_002_S2
  C_FLOW_002_S2 --> C_FLOW_002_S3
```

1. 系統背景進程：執行離線庫存預先計算引擎
2. 操作員：在儀表板 (UI-1) 上看到更新後的庫存圖示（如：油桶變小或出現警示色）（C-UI-001）
3. 操作員：根據圖示提示進行人工補貨決策，無需等待即時數據更新（C-UI-001）

### C.14 系統與資料流

系統採用離線優先的嵌入式架構，核心為 RTOS 實作加熱與攪拌控制，搭配本地資料庫儲存批次紀錄。前端透過 10 吋觸控面板運行極簡儀表板，利用內部演算法在離線狀態下預測熟成溫度曲線與原料需求，僅在網路可用時將加密批次紀錄同步至雲端備份。

| 系統元件 | 職責 | 技術 | 狀態 |
|---|---|---|---|
| Edge Control Unit (ECU) | 執行 RTOS 任務、控制加熱/攪拌馬達、監測溫控與魔力濃度感測器，處理緊急停止邏輯。 | RTOS (Real-Time Operating System), Embedded C/C++ | CONFIRMED |
| Prediction Engine | 離線演算熟成階段溫度曲線、預測原料消耗量與設備故障風險。 | On-device ML Model / Rule-based Algorithm | PROPOSED |
| Local Database | 儲存批次紀錄、配方參數、感測器歷史數據，支援離線查詢與匯出。 | SQLite / File System Journaling | CONFIRMED |
| HMI Interface | 渲染 10 吋觸控面板上的極簡儀表板、庫存圖示與步驟提示。 | Embedded Touchscreen GUI Framework | CONFIRMED |
| Sync Module | 在網路連接時將批次紀錄加密上傳，處理離線模式下的數據緩衝。 | Encrypted TCP/IP Stack (Optional) | PROPOSED |

- 感測器 (溫度/魔力) → ECU 即時監控模組 → RTOS 任務：異常自動降溫停機
- 配方 ID → Prediction Engine → 離線計算熟成曲線與補貨量 → HMI 圖示呈現
- 操作者輸入/系統狀態 → Local Database → 批次紀錄寫入 (不可竄改)
- 批次完成 → Sync Module (若連線) → 加密上傳批次紀錄至遠端備份

### C.15 資料規格

**C-DATA-001 BatchRecord**：不可竄改的批次紀錄主體，包含配方、原料、過程數據與檢測結果。（功能：C-FR-005、REQ-005）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| batch_id | UUID | 是 | 批次唯一識別碼 |
| recipe_ref | String | 是 | 配方參照 ID |
| operator_id | String | 否 | 操作者 ID (可為匿名) |
| start_time | Timestamp | 是 | 啟動時間 |
| end_time | Timestamp | 否 | 完成時間 |
| temperature_curve | Array[Float] | 是 | 熟成階段溫度記錄點 |
| mana_concentration | Float | 否 | 最終檢測魔力濃度 |
| quality_result | Enum[Passed/Failed] | 是 | 品質判定結果 |
| failure_reason | String | 否 | 失敗原因描述 (若不合格) |

**C-DATA-002 IngredientInventory**：離線計算與圖示化的庫存狀態，包含原料包種類與效期。（功能：C-FR-003、REQ-002）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| ingredient_type | String | 是 | 原料種類 |
| batch_number | String | 是 | 原料包批號 |
| expiry_date | Date | 是 | 效期日期 |
| current_stock | Integer | 是 | 目前庫存數量 |
| predicted_need | Float | 否 | 預測下一批需求 (離線計算) |

**C-DATA-003 ProductionStats**：離線統計的產量與報廢率數據，供老闆檢視。（功能：C-FR-006、REQ-008）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| total_batches | Integer | 是 | 總批次數 |
| failed_batches | Integer | 是 | 報廢批次數 |
| waste_rate | Float | 是 | 報廢率百分比 |

### C.16 初步技術

| 領域 | 選擇 | 理由 | 狀態 |
|---|---|---|---|
| Embedded OS | RTOS (e.g., FreeRTOS or Zephyr) | 滿足硬即時性需求以控制加熱與攪拌，符合 GOAL-001 自動化要求。 | PROPOSED |
| Database | SQLite (with write-once journaling) | 輕量、適合嵌入式環境，支援離線數據完整性與長期保存需求 (CON-006)。 | PROPOSED |
| Frontend UI | Native Embedded GUI (e.g., Qt for MCU or custom framebuffer) | 針對 10 吋觸控面板優化，不依賴外部 App Store，符合 CON-003。 | PROPOSED |
| Encryption | AES-256 for Batch Records | 確保批次紀錄不可竄改且安全，符合 GOAL-003 與 CON-006。 | PROPOSED |
| Safety Sensors | Hardware Interlock + Software Monitoring | 硬體層斷電與軟體魔力外洩偵測雙重保護，符合 CON-004。 | CONFIRMED |

### C.17 驗收標準

| ID | 功能 | Given | When | Then |
|---|---|---|---|---|
| C-AC-001 | C-FR-001 | 系統安裝於無網路環境的工坊機台。 | 啟動 RTOS 並執行核心控制任務時。 | 系統應能獨立完成加熱、投料、攪拌、熟成流程，且不會嘗試連接任何外部伺服器。 |
| C-AC-002 | C-FR-004 | 用戶進入主介面。 | 系統偵測到當前步驟與數值變化時。 | 畫面僅顯示當前步驟名稱、剩餘時間倒數，以及溫度/魔力濃度的單一閾值指示燈（綠/黃/紅），不出現複雜曲線圖表。 |
| C-AC-003 | C-FR-003 | 原料包庫存低於設定閾值。 | 系統執行離線運算週期時。 | 介面應顯示該原料包的庫存圖示（如填充條變紅），並標註預先計算的建議補貨量，而非即時下載的遠端數據。 |
| C-AC-004 | C-FR-005 | 批次完成且檢測合格。 | 用戶按下匯出按鈕時。 | 系統應生成包含所有原始數據的加密檔案供下載，且本地資料庫中該筆紀錄未被修改或刪除。 |
| C-AC-005 | C-FR-002 | 用戶選擇配方並開始熟成階段。 | 系統執行溫度控制邏輯時。 | 演算引擎應主動調整加熱功率以維持預設曲線，並在預測到溫差即將超出安全範圍前發出警示建議介入。 |

### C.18 風險與可行性

| ID | 風險 | 可能性 | 影響 | 緩解 | 狀態 |
|---|---|---|---|---|---|
| C-RISK-001 | 離線模式導致演算法預測偏差超過安全閾值，引發設備損壞或產品不合格。 | medium | high | 引入保守的安全係數 (Safety Margin) 至溫度曲線演算；保留手動覆寫權限給資深煉金師。 | INFERRED |
| C-RISK-002 | 本地儲存介質損壞導致批次紀錄遺失，違反 CON-006 保存 3 年規定。 | low | high | 採用 ECC 記憶體與非揮發性儲存；設計定期自動備份至外部 USB/SD 槽機制（需物理連接）。 | PROPOSED |
| C-RISK-003 | 開發團隊在限定的 14 個月內 (CON-002) 無法完成所有安全規範驗證。 | medium | high | 優先投入硬體打樣與安規測試，採用模組化設計以縮短整合時間。 | INFERRED |
| C-RISK-004 | 研發成本超支超過 1,200 萬艾爾瓦幣 (CON-001)。 | medium | high | 嚴控硬體採購清單，優先使用現有感測器模組，軟體採用開源 RTOS。 | INFERRED |
| C-RISK-005 | 無法處理「魔力外洩」這類非傳統物理量之異常，導致偵測失敗。 | unknown | high | 需求 CON-004 已確認存在此規範，系統需預留硬體介面給外部魔力感測器，軟體僅做邏輯閾值判斷。 | CONFIRMED |

- 成本估算：8,500,000 - 1,200,000 Ealva Coins［INFERRED］
- 工期估算：12 - 14 months［INFERRED］
- 團隊：3-4 人 (1 RTOS 工程師，1 嵌入式 UI 設計師，1 資料科學家/演算法工程師，1 硬體整合工程師)
- 估算依據：估算基於 10 吋觸控面板開發、離線架構與安規驗證的複雜度。成本上限設為 CON-001 預算，工期設為 CON-002 期限。因缺少詳細硬體 BOM 與人力時薪資料，僅給範圍且標註 INFERRED。

### C.19 開發範圍及順序

| 順序 | 階段 | 目標 | 功能 |
|---|---|---|---|
| 1 | 硬體選型與 RTOS 移植 | 確認嵌入式硬體規格，完成 RTOS 移植並移除雲端模組。 | C-FR-001 |
| 2 | 核心控制邏輯開發 | 實作加熱與攪拌的基礎控制迴路，並整合預測性溫度曲線演算。 | C-FR-002 |
| 3 | 資料儲存與合規機制實作 | 建立本地加密資料庫結構，實現批次紀錄的不可竄改寫入與匯出。 | C-FR-005 |
| 4 | 離線庫存預測演算 | 開發離線模式下的庫存預先計算邏輯，並設計圖示化介面。 | C-FR-003 |
| 5 | 簡潔 UI 介面實作 | 完成儀表板設計，包含步驟顯示、剩餘時間倒數與產量統計圖表。 | C-FR-004、C-FR-006 |
| 6 | 系統整合與安全測試 | 進行整體系統整合，驗證緊急停機響應時間與離線運作穩定性。 | C-FR-001、C-FR-002、C-FR-005 |

**範圍外**：開發手機 App 或任何行動端遠端監控應用程式 (回應 CON-003, ISS-001)。；提供即時雲端數據串流或線上商店功能 (回應 FBD-002, CON-005)。；原料種植、採集管理或第三方供應商整合 (回應 FBD-003, ISS-003)。；自動診斷人體疾病或推薦用藥功能 (回應 FBD-001)。

### C.20 追溯與設計依據

| REQ | FR | UI | CMP | AC |
|---|---|---|---|---|
| REQ-001 | C-FR-001 |  |  | C-AC-001 |
| REQ-001 | C-FR-002 |  |  | C-AC-005 |
| REQ-002 | C-FR-001 |  |  | C-AC-001 |
| REQ-003 | C-FR-001 |  |  | C-AC-001 |
| REQ-003 | C-FR-002 |  |  | C-AC-005 |
| REQ-004 | C-FR-001 |  |  | C-AC-001 |
| REQ-005 | C-FR-001 |  |  | C-AC-001 |
| REQ-005 | C-FR-005 |  |  | C-AC-004 |
| REQ-006 | C-FR-001 |  |  | C-AC-001 |
| REQ-006 | C-FR-004 | C-UI-001 | C-CMP-001、C-CMP-002、C-CMP-003、C-CMP-004、C-CMP-005、C-CMP-006 | C-AC-002 |
| REQ-007 | （未涵蓋） |  |  |  |
| REQ-008 | C-FR-006 | C-UI-001 | C-CMP-001、C-CMP-002、C-CMP-003、C-CMP-004、C-CMP-005、C-CMP-006 |  |
| REQ-009 | C-FR-003 | C-UI-001 | C-CMP-001、C-CMP-002、C-CMP-003、C-CMP-004、C-CMP-005、C-CMP-006 | C-AC-003 |
| REQ-010 | （未涵蓋） |  |  |  |

| 決策 | 內容 | 理由 | 替代方案 | 需求 |
|---|---|---|---|---|
| C-DEC-001 | 放棄手機 App 開發，僅支援機台 10 吋觸控面板介面。 | 遵守 CON-003 (MVP 平台限制) 與 ISS-001 (CONFLICT) 中的規格優先原則；節省開發資源集中於核心控制。 | 開發簡易手機 App 作為備用監控 (違反 CON-003)；僅使用 QR Code 連結遠端網頁 (需伺服器，增加複雜度) | CON-003、ISS-001 |
| C-DEC-002 | 採用離線優先架構，批次紀錄本地寫入並加密，網路僅用於可選備份。 | 滿足 CON-005 (完全離線運作) 與 GOAL-003 (追溯性)，避免依賴不穩定的雲端服務導致生產中斷。 | 強制線上運作，斷網時停機 (風險高)；混合模式，部分數據預先上傳 (增加延遲) | CON-005 |
| C-DEC-003 | 熟成階段溫度曲線由內部演算法離線計算，不依賴即時雲端模型。 | 符合方案 C 策略 (極大化單機產能) 與 C-FR-002 功能需求，降低對網路延遲的依賴。 | 使用簡化固定曲線 (靈活性不足)；依賴即時雲端 API (違反 CON-005) | C-FR-002 |
| C-DEC-004 | 庫存管理以圖示化提示為主，不顯示即時數據串流。 | 符合方案 C 策略 (簡潔庫存圖示) 與 C-FR-003 功能需求，降低 UI 複雜度與使用者認知負荷。 | 顯示即時數字 (增加干擾)；僅在報表顯示總量 | C-FR-003 |

## 待確認與決策項目

- 待決議題 ISS-001：手機遠端監控：訪談需求與 MVP 平台限制衝突，需決策
- 待決議題 ISS-002：保固 1 年或 2 年
- 待決議題 ISS-003：原料包是否開放第三方供應商
- 待決議題 ISS-004：不合格成品要銷毀還是降級為次級藥水
- 矛盾 REQ-010：可用手機遠端查看釀造狀態
- 方案 C 的成本／工期為 INFERRED，需補資料確認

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
 "generated_at": "2026-12-20T16:05:48+08:00",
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
   "proposal_id": "C",
   "version": 1,
   "strategy": {
    "key": "C",
    "name": "預測性維護與精簡流程",
    "strategy": "利用有限的研發預算，將資源集中於核心加熱與攪拌模組的精準控制，並透過內部演算法預測設備故障與原料需求。\n\n策略是極大化單機產能：透過優化熟成階段的溫度曲線演算，減少人為監控頻率；同時在離線模式下預先計算補貨量，並在介面中以簡潔的庫存圖示呈現，而非即時數據串流。",
    "rationale": "此方向回應 CON-001 (預算限制) 與 GOAL-002 (降低報廢率)。它將原本用於手機 App 開發的成本轉化為更強大的本地預測演算法，直接解決 FND-001 (顧火是最大痛點)。\n\n需求對應：REQ-008, REQ-009, GOAL-002, CON-001, GOAL-001",
    "tradeoffs": [
     "功能取捨：不內建複雜的多台集中管理系統 (OPT-001)，專注於單機效能最大化。",
     "資料延遲：庫存與產量統計需透過物理介面的觸控查詢或定期批次讀取，非即時流式更新。"
    ],
    "differentiators": [
     "系統架構：採用極簡化嵌入式系統 (RTOS)，移除所有雲端通訊模組以節省硬體成本並提升穩定性。",
     "使用者流程：將「監控」轉變為「預測」，系統會主動建議最佳介入時機而非等待異常發生。",
     "介面結構：高度精簡的儀表板，僅顯示當前步驟、剩餘時間與關鍵閾值，移除所有非必要的圖表裝飾"
    ],
    "best_for": "適用於預算緊迫、需要快速量產且工坊環境較為單純的中小型煉金工作室。適合追求「高性價比」與「極致穩定」的老闆。"
   },
   "core": {
    "overview": "本方案「方案 C」採用極簡化嵌入式 RTOS 架構，移除所有雲端模組以符合預算限制並確保離線穩定性。系統核心轉向本地預測演算法，透過優化熟成階段的溫度曲線計算與庫存預先推導，大幅降低人工監控頻率。此設計將原本用於手機 App 的開發資源轉化為更強大的本地邏輯，直接解決「顧火」為最大痛點的問題，同時滿足單機產能極大化的目標。",
    "goals": [
     "在有限預算與無雲端連接下，實現單鍋人工看顧時間降至 30 分鐘以內。",
     "利用本地演算法將報廢率從 18% 壓制至 5% 以下。",
     "透過簡潔的儀表板介面，讓經驗淺的學徒也能掌握熟成階段的微小溫差變化。",
     "完全移除雲端依賴，確保在《艾爾瓦煉金器具安全規範》要求下嚴格遵守離線運作與資料隱私。"
    ],
    "target_users": [
     "工坊煉金師：主要操作者，需減少顧火時間並管理產量統計。",
     "煉金學徒：經驗淺，需要直覺式的視覺提示、步驟引導與明確的錯誤說明。",
     "工坊老闆：關心離線狀態下的產量、報廢率與原料庫存狀況。"
    ],
    "features": [
     {
      "id": "C-FR-001",
      "title": "極簡化 RTOS 嵌入式系統架構",
      "description": "採用輕量化即時作業系統 (RTOS)，移除所有 Wi-Fi/藍牙模組與雲端通訊介面，確保系統在斷網環境下仍能穩定執行核心加熱與攪拌控制邏輯。",
      "req_ids": [
       "REQ-001",
       "REQ-002",
       "REQ-003",
       "REQ-004",
       "REQ-005",
       "REQ-006"
      ],
      "priority": "must",
      "kind": "background",
      "status": "PROPOSED"
     },
     {
      "id": "C-FR-002",
      "title": "預測性熟成溫度曲線演算引擎",
      "description": "內建本地運算模組，根據原料特性自動生成最佳化熟成溫度曲線。系統會主動計算並建議最佳介入時機與攪拌頻率，而非等待異常發生。",
      "req_ids": [
       "REQ-001",
       "REQ-003"
      ],
      "priority": "must",
      "kind": "background",
      "status": "PROPOSED"
     },
     {
      "id": "C-FR-003",
      "title": "離線庫存預先計算與圖示化提示",
      "description": "系統在離線模式下，根據歷史數據與當前進度預先計算補貨量。介面僅以簡潔的庫存圖示（如填充條或簡單圖標）呈現原料狀態，移除即時數據串流裝飾。",
      "req_ids": [
       "REQ-009"
      ],
      "priority": "should",
      "kind": "ui",
      "status": "PROPOSED"
     },
     {
      "id": "C-FR-004",
      "title": "高度精簡儀表板 (Dashboard)",
      "description": "介面僅顯示當前步驟、剩餘時間與關鍵閾值（溫度、魔力濃度）。移除所有非必要圖表，使用大字體與高對比色塊呈現學徒可快速理解的狀態。",
      "req_ids": [
       "REQ-006"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "PROPOSED"
     },
     {
      "id": "C-FR-005",
      "title": "本地加密批次紀錄管理",
      "description": "所有批次資料（配方、原料、溫度曲線、檢測結果）均儲存於機台本地加密磁碟，符合不可竄改需求，並支援隨時匯出給品管員。",
      "req_ids": [
       "REQ-005"
      ],
      "priority": "must",
      "kind": "background",
      "status": "PROPOSED"
     },
     {
      "id": "C-FR-006",
      "title": "本地產量與報廢率統計模組",
      "description": "在離線環境下，系統自動彙整當期生產數據，提供老闆可檢視的產量、報廢率與原料用量統計圖表（僅限於機台介面）。",
      "req_ids": [
       "REQ-008"
      ],
      "priority": "should",
      "kind": "ui",
      "status": "PROPOSED"
     }
    ],
    "acceptance": [
     {
      "id": "C-AC-001",
      "feature_id": "C-FR-001",
      "given": "系統安裝於無網路環境的工坊機台。",
      "when": "啟動 RTOS 並執行核心控制任務時。",
      "then": "系統應能獨立完成加熱、投料、攪拌、熟成流程，且不會嘗試連接任何外部伺服器。"
     },
     {
      "id": "C-AC-002",
      "feature_id": "C-FR-004",
      "given": "用戶進入主介面。",
      "when": "系統偵測到當前步驟與數值變化時。",
      "then": "畫面僅顯示當前步驟名稱、剩餘時間倒數，以及溫度/魔力濃度的單一閾值指示燈（綠/黃/紅），不出現複雜曲線圖表。"
     },
     {
      "id": "C-AC-003",
      "feature_id": "C-FR-003",
      "given": "原料包庫存低於設定閾值。",
      "when": "系統執行離線運算週期時。",
      "then": "介面應顯示該原料包的庫存圖示（如填充條變紅），並標註預先計算的建議補貨量，而非即時下載的遠端數據。"
     },
     {
      "id": "C-AC-004",
      "feature_id": "C-FR-005",
      "given": "批次完成且檢測合格。",
      "when": "用戶按下匯出按鈕時。",
      "then": "系統應生成包含所有原始數據的加密檔案供下載，且本地資料庫中該筆紀錄未被修改或刪除。"
     },
     {
      "id": "C-AC-005",
      "feature_id": "C-FR-002",
      "given": "用戶選擇配方並開始熟成階段。",
      "when": "系統執行溫度控制邏輯時。",
      "then": "演算引擎應主動調整加熱功率以維持預設曲線，並在預測到溫差即將超出安全範圍前發出警示建議介入。"
     }
    ],
    "nfrs": [
     {
      "id": "C-NFR-001",
      "category": "Performance",
      "scenario": "系統在無網路環境下執行熟成階段的溫度曲線演算與攪拌控制。",
      "metric": "中央處理單元 (CPU) 負載與記憶體佔用率。",
      "target": "< 80% CPU, < 60% RAM during heavy computation",
      "verification": "透過 RTOS 監控介面驗證資源使用率，確保不會因本地運算導致系統癱瘓。",
      "status": "INFERRED"
     },
     {
      "id": "C-NFR-002",
      "category": "Reliability",
      "scenario": "機台發生過熱或魔力濃度異常時。",
      "metric": "從偵測到執行緊急停機 (Emergency Stop) 的時間延遲。",
      "target": "< 100ms",
      "verification": "透過硬體看門狗與軟體日誌驗證反應時間是否符合安全規範。",
      "status": "PROPOSED"
     },
     {
      "id": "C-NFR-003",
      "category": "Security",
      "scenario": "批次紀錄資料的儲存與讀取。",
      "metric": "資料加密強度與防篡改機制效能。",
      "target": "AES-256 加密，且任何寫入操作需經過數位簽章驗證。",
      "verification": "符合《艾爾瓦煉金器具安全規範》中的資料完整性要求。",
      "status": "CONFIRMED"
     },
     {
      "id": "C-NFR-004",
      "category": "Usability",
      "scenario": "經驗淺的學徒在 30 分鐘內理解熟成階段的溫度變化提示。",
      "metric": "使用者任務完成時間 (Task Completion Time) 與錯誤操作次數。",
      "target": "< 30 mins for learning curve, Error rate < 5%",
      "verification": "透過內部測試團隊進行模擬操作評估介面直覺性。",
      "status": "PROPOSED"
     },
     {
      "id": "C-NFR-005",
      "category": "Maintainability",
      "scenario": "系統軟體韌體更新或故障排除。",
      "metric": "現場重啟時間與除錯資訊可讀性。",
      "target": "< 5 mins for reboot, Clear logs on RTOS console",
      "verification": "模擬斷電重啟與日誌檢查流程。",
      "status": "INFERRED"
     }
    ],
    "modules": [
     {
      "id": "C-MOD-001",
      "name": "核心控制模組 (Core Control Module)",
      "responsibility": "負責加熱、攪拌、熟成的即時控制與安全斷電邏輯。",
      "feature_ids": [
       "C-FR-001",
       "C-FR-002"
      ]
     },
     {
      "id": "C-MOD-002",
      "name": "本地預測與演算模組 (Local Prediction Engine)",
      "responsibility": "內建演算法，進行溫度曲線優化、故障預測與離線庫存計算。",
      "feature_ids": [
       "C-FR-002",
       "C-FR-003"
      ]
     },
     {
      "id": "C-MOD-003",
      "name": "簡潔 UI 呈現模組 (Minimalist UI Module)",
      "responsibility": "渲染高度精簡的儀表板，處理圖示化庫存顯示與步驟提示。",
      "feature_ids": [
       "C-FR-004",
       "C-FR-006"
      ]
     },
     {
      "id": "C-MOD-004",
      "name": "資料儲存與合規模組 (Compliance & Storage Module)",
      "responsibility": "管理本地加密資料庫、批次紀錄生成與匯出功能。",
      "feature_ids": [
       "C-FR-005"
      ]
     }
    ],
    "roadmap": [
     {
      "order": 1,
      "name": "硬體選型與 RTOS 移植",
      "feature_ids": [
       "C-FR-001"
      ],
      "goal": "確認嵌入式硬體規格，完成 RTOS 移植並移除雲端模組。"
     },
     {
      "order": 2,
      "name": "核心控制邏輯開發",
      "feature_ids": [
       "C-FR-002"
      ],
      "goal": "實作加熱與攪拌的基礎控制迴路，並整合預測性溫度曲線演算。"
     },
     {
      "order": 3,
      "name": "資料儲存與合規機制實作",
      "feature_ids": [
       "C-FR-005"
      ],
      "goal": "建立本地加密資料庫結構，實現批次紀錄的不可竄改寫入與匯出。"
     },
     {
      "order": 4,
      "name": "離線庫存預測演算",
      "feature_ids": [
       "C-FR-003"
      ],
      "goal": "開發離線模式下的庫存預先計算邏輯，並設計圖示化介面。"
     },
     {
      "order": 5,
      "name": "簡潔 UI 介面實作",
      "feature_ids": [
       "C-FR-004",
       "C-FR-006"
      ],
      "goal": "完成儀表板設計，包含步驟顯示、剩餘時間倒數與產量統計圖表。"
     },
     {
      "order": 6,
      "name": "系統整合與安全測試",
      "feature_ids": [
       "C-FR-001",
       "C-FR-002",
       "C-FR-005"
      ],
      "goal": "進行整體系統整合，驗證緊急停機響應時間與離線運作穩定性。"
     }
    ],
    "out_of_scope": [
     "開發手機 App 或任何行動端遠端監控應用程式 (回應 CON-003, ISS-001)。",
     "提供即時雲端數據串流或線上商店功能 (回應 FBD-002, CON-005)。",
     "原料種植、採集管理或第三方供應商整合 (回應 FBD-003, ISS-003)。",
     "自動診斷人體疾病或推薦用藥功能 (回應 FBD-001)。"
    ],
    "constraint_compliance": [
     {
      "constraint_id": "CON-001",
      "approach": "透過移除雲端模組、簡化 UI 裝飾與採用輕量級 RTOS，大幅降低硬體 BOM 成本與軟體開發工时，確保總研發預算控制在 1,200 萬艾爾瓦幣以內。"
     },
     {
      "constraint_id": "CON-002",
      "approach": "採用成熟且廣泛使用的嵌入式 RTOS (如 FreeRTOS) 與標準感測器介面，避免開源新晶片或複雜客製化作業系統，確保在 14 個月內完成可量產機型。"
     },
     {
      "constraint_id": "CON-003",
      "approach": "完全放棄手機 App 開發計畫，將所有資源集中於機台 10 吋觸控面板的介面優化與本地演算法強化，嚴格遵守 MVP 平台限制。"
     },
     {
      "constraint_id": "CON-004",
      "approach": "在 RTOS 核心層面實作硬體看門狗機制，一旦偵測過熱、魔力外洩或緊急按鈕觸發，立即切斷電源並啟動警示，符合《艾爾瓦煉金器具安全規範》。"
     },
     {
      "constraint_id": "CON-005",
      "approach": "系統設計為完全離線運作，所有資料寫入本地加密儲存區，僅在必要時（如維護週期）提供手動同步機制，不依賴即時網路連線。"
     },
     {
      "constraint_id": "CON-006",
      "approach": "本地資料庫設計包含自動輪替與長期存儲邏輯，確保批次紀錄至少保存 3 年，並透過硬體加密模組防止資料竄改。"
     }
    ]
   },
   "ux": {
    "screens": [
     {
      "id": "C-UI-001",
      "name": "極簡儀表板 (Dashboard)",
      "purpose": "顯示離線庫存預先計算結果與核心模組狀態，避免即時數據串流干擾。",
      "feature_ids": [
       "C-FR-003",
       "C-FR-004",
       "C-FR-006"
      ],
      "component_ids": [
       "C-CMP-001",
       "C-CMP-002",
       "C-CMP-003",
       "C-CMP-004",
       "C-CMP-005",
       "C-CMP-006"
      ],
      "layout": [
       {
        "name": "Header",
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 1,
        "component_ids": [
         "C-CMP-001"
        ],
        "note": "顯示系統名稱與當前運行模式（離線/本地加密）"
       },
       {
        "name": "Inventory Overview",
        "x": 0,
        "y": 1,
        "w": 6,
        "h": 5,
        "component_ids": [
         "C-CMP-002",
         "C-CMP-003"
        ],
        "note": "左側：離線庫存圖示化提示；右側：核心加熱/攪拌模組狀態"
       },
       {
        "name": "Production Stats",
        "x": 6,
        "y": 1,
        "w": 6,
        "h": 5,
        "component_ids": [
         "C-CMP-004"
        ],
        "note": "右側：本地產量與報廢率統計（靜態圖表）"
       },
       {
        "name": "Prediction Alert",
        "x": 0,
        "y": 6,
        "w": 12,
        "h": 2,
        "component_ids": [
         "C-CMP-005"
        ],
        "note": "底部：預測性維護警告或補貨建議"
       },
       {
        "name": "Footer",
        "x": 0,
        "y": 8,
        "w": 12,
        "h": 1,
        "component_ids": [
         "C-CMP-006"
        ],
        "note": "系統狀態與版本資訊"
       }
      ],
      "states": {
       "default": "顯示預先計算好的庫存圖示（如：原料剩餘量條）、模組健康度概覽、產量統計圖表。無即時數據閃爍。",
       "loading": "僅在初始化離線計算時出現全螢幕或區塊加載進度，隨後快速切換至 default 狀態。",
       "empty": "當無批次資料時，核心區域顯示「等待新批次」靜態提示圖示。",
       "error": "若本地加密驗證失敗或資料庫讀取錯誤，Header 與 Footer 顯示紅色警示，主內容區顯示局部替換訊息。"
      },
      "viewport": "desktop 1440x900"
     }
    ],
    "components": [
     {
      "id": "C-CMP-001",
      "name": "System Header",
      "type": "header-bar",
      "description": "顯示方案名稱「預測性維護系統」與當前模式指示燈（本地/離線）",
      "states": [
       "default",
       "hover"
      ],
      "interactions": [
       "無點擊操作，僅視覺反饋"
      ],
      "tokens": [
       "color-primary",
       "text-white"
      ]
     },
     {
      "id": "C-CMP-002",
      "name": "Inventory Icon Card",
      "type": "card",
      "description": "以圖示化方式顯示原料庫存（如：油桶、粉袋圖示），非數值表格。",
      "states": [
       "default",
       "empty",
       "low-stock"
      ],
      "interactions": [
       "點擊可查看離線計算的詳細補貨建議"
      ],
      "tokens": [
       "icon-material",
       "color-ingredient"
      ]
     },
     {
      "id": "C-CMP-003",
      "name": "Module Status Indicator",
      "type": "status-badge",
      "description": "顯示加熱與攪拌模組的預測健康度（基於演算法推論）",
      "states": [
       "healthy",
       "warning",
       "critical"
      ],
      "interactions": [
       "無"
      ],
      "tokens": [
       "color-success",
       "color-warning",
       "color-danger"
      ]
     },
     {
      "id": "C-CMP-004",
      "name": "Production Stat Chart",
      "type": "static-chart",
      "description": "顯示本地計算的產量與報廢率趨勢，採用簡潔線條圖。",
      "states": [
       "default",
       "empty"
      ],
      "interactions": [
       "無即時互動"
      ],
      "tokens": [
       "color-line-primary"
      ]
     },
     {
      "id": "C-CMP-005",
      "name": "Prediction Alert Banner",
      "type": "alert-banner",
      "description": "顯示預測性維護建議（如：「建議更換攪拌葉片」或「需補貨 A 原料」）",
      "states": [
       "info",
       "warning",
       "success"
      ],
      "interactions": [
       "點擊可前往詳細記錄"
      ],
      "tokens": [
       "color-alert"
      ]
     },
     {
      "id": "C-CMP-006",
      "name": "System Footer",
      "type": "footer-bar",
      "description": "顯示本地加密批次紀錄狀態與系統版本，強調數據安全性。",
      "states": [
       "default"
      ],
      "interactions": [
       "無"
      ],
      "tokens": [
       "text-muted"
      ]
     }
    ],
    "design_tokens": {
     "colors": {
      "color-primary": "#2E7D32",
      "color-background": "#F5F5F0",
      "color-surface": "#FFFFFF",
      "color-text-main": "#1B1B1B",
      "color-text-muted": "#6D6D6D",
      "color-warning": "#FBC02D",
      "color-danger": "#C62828",
      "color-success": "#43A047"
     },
     "typography": {
      "font-family-main": "Noto Sans TC, Roboto, sans-serif",
      "font-size-title": "24px / 600",
      "font-size-body": "14px / 400",
      "font-size-small": "12px / 400"
     },
     "spacing": {
      "unit": "8px",
      "margin-standard": "1.5rem",
      "padding-card": "1rem"
     },
     "radius": {
      "border-radius-sm": "4px",
      "border-radius-md": "8px",
      "border-radius-lg": "12px"
     },
     "shadow": {
      "elevation-1": "0 1px 3px rgba(0,0,0,0.12)",
      "elevation-2": "0 4px 6px rgba(0,0,0,0.15)"
     },
     "style_notes": "採用工業風與極簡主義結合。色調以大地色系（米白、深綠）為主，反映熟成過程的自然感與穩重感。無過多動畫，強調「離線」與「靜態分析」的穩定性。圖示化庫存設計旨在降低操作員認知負荷，符合預算限制下的效率最大化策略。"
    },
    "flows": [
     {
      "id": "C-FLOW-001",
      "name": "每日開機檢查與狀態確認流程",
      "feature_ids": [
       "C-FR-003",
       "C-FR-004",
       "C-FR-006"
      ],
      "steps": [
       {
        "id": "C-FLOW-001-S1",
        "actor": "操作員",
        "action": "登入系統，進入極簡儀表板 (UI-1)",
        "screen_id": "C-UI-001",
        "next": [
         "C-FLOW-001-S2"
        ]
       },
       {
        "id": "C-FLOW-001-S2",
        "actor": "系統",
        "action": "載入離線計算好的庫存圖示與模組預測狀態，不請求即時數據串流",
        "screen_id": "C-UI-001",
        "next": [
         "C-FLOW-001-S3"
        ]
       },
       {
        "id": "C-FLOW-001-S3",
        "actor": "操作員",
        "action": "檢視庫存圖示（CMP-2）與模組健康度（CMP-3），確認無需立即補貨或維修",
        "screen_id": "C-UI-001",
        "next": [
         "C-FLOW-001-S4"
        ]
       },
       {
        "id": "C-FLOW-001-S4",
        "actor": "操作員",
        "action": "若發現預測性維護警告（CMP-5），點擊查看建議措施",
        "screen_id": "C-UI-001",
        "next": [
         "C-FLOW-001-S5"
        ]
       },
       {
        "id": "C-FLOW-001-S5",
        "actor": "操作員",
        "action": "確認本班次產量目標（檢視 CMP-4），開始生產作業",
        "screen_id": "C-UI-001",
        "next": []
       }
      ]
     },
     {
      "id": "C-FLOW-002",
      "name": "離線模式下的補貨決策流程",
      "feature_ids": [
       "C-FR-003"
      ],
      "steps": [
       {
        "id": "C-FLOW-002-S1",
        "actor": "系統背景進程",
        "action": "執行離線庫存預先計算引擎",
        "screen_id": "",
        "next": [
         "C-FLOW-002-S2"
        ]
       },
       {
        "id": "C-FLOW-002-S2",
        "actor": "操作員",
        "action": "在儀表板 (UI-1) 上看到更新後的庫存圖示（如：油桶變小或出現警示色）",
        "screen_id": "C-UI-001",
        "next": [
         "C-FLOW-002-S3"
        ]
       },
       {
        "id": "C-FLOW-002-S3",
        "actor": "操作員",
        "action": "根據圖示提示進行人工補貨決策，無需等待即時數據更新",
        "screen_id": "C-UI-001",
        "next": []
       }
      ]
     }
    ]
   },
   "system": {
    "architecture": {
     "summary": "系統採用離線優先的嵌入式架構，核心為 RTOS 實作加熱與攪拌控制，搭配本地資料庫儲存批次紀錄。前端透過 10 吋觸控面板運行極簡儀表板，利用內部演算法在離線狀態下預測熟成溫度曲線與原料需求，僅在網路可用時將加密批次紀錄同步至雲端備份。",
     "components": [
      {
       "name": "Edge Control Unit (ECU)",
       "responsibility": "執行 RTOS 任務、控制加熱/攪拌馬達、監測溫控與魔力濃度感測器，處理緊急停止邏輯。",
       "technology": "RTOS (Real-Time Operating System), Embedded C/C++",
       "status": "CONFIRMED"
      },
      {
       "name": "Prediction Engine",
       "responsibility": "離線演算熟成階段溫度曲線、預測原料消耗量與設備故障風險。",
       "technology": "On-device ML Model / Rule-based Algorithm",
       "status": "PROPOSED"
      },
      {
       "name": "Local Database",
       "responsibility": "儲存批次紀錄、配方參數、感測器歷史數據，支援離線查詢與匯出。",
       "technology": "SQLite / File System Journaling",
       "status": "CONFIRMED"
      },
      {
       "name": "HMI Interface",
       "responsibility": "渲染 10 吋觸控面板上的極簡儀表板、庫存圖示與步驟提示。",
       "technology": "Embedded Touchscreen GUI Framework",
       "status": "CONFIRMED"
      },
      {
       "name": "Sync Module",
       "responsibility": "在網路連接時將批次紀錄加密上傳，處理離線模式下的數據緩衝。",
       "technology": "Encrypted TCP/IP Stack (Optional)",
       "status": "PROPOSED"
      }
     ],
     "data_flows": [
      "感測器 (溫度/魔力) → ECU 即時監控模組 → RTOS 任務：異常自動降溫停機",
      "配方 ID → Prediction Engine → 離線計算熟成曲線與補貨量 → HMI 圖示呈現",
      "操作者輸入/系統狀態 → Local Database → 批次紀錄寫入 (不可竄改)",
      "批次完成 → Sync Module (若連線) → 加密上傳批次紀錄至遠端備份"
     ]
    },
    "data_entities": [
     {
      "id": "C-DATA-001",
      "name": "BatchRecord",
      "description": "不可竄改的批次紀錄主體，包含配方、原料、過程數據與檢測結果。",
      "fields": [
       {
        "name": "batch_id",
        "type": "UUID",
        "required": true,
        "description": "批次唯一識別碼"
       },
       {
        "name": "recipe_ref",
        "type": "String",
        "required": true,
        "description": "配方參照 ID"
       },
       {
        "name": "operator_id",
        "type": "String",
        "required": false,
        "description": "操作者 ID (可為匿名)"
       },
       {
        "name": "start_time",
        "type": "Timestamp",
        "required": true,
        "description": "啟動時間"
       },
       {
        "name": "end_time",
        "type": "Timestamp",
        "required": false,
        "description": "完成時間"
       },
       {
        "name": "temperature_curve",
        "type": "Array[Float]",
        "required": true,
        "description": "熟成階段溫度記錄點"
       },
       {
        "name": "mana_concentration",
        "type": "Float",
        "required": false,
        "description": "最終檢測魔力濃度"
       },
       {
        "name": "quality_result",
        "type": "Enum[Passed/Failed]",
        "required": true,
        "description": "品質判定結果"
       },
       {
        "name": "failure_reason",
        "type": "String",
        "required": false,
        "description": "失敗原因描述 (若不合格)"
       }
      ],
      "feature_ids": [
       "C-FR-005",
       "REQ-005"
      ]
     },
     {
      "id": "C-DATA-002",
      "name": "IngredientInventory",
      "description": "離線計算與圖示化的庫存狀態，包含原料包種類與效期。",
      "fields": [
       {
        "name": "ingredient_type",
        "type": "String",
        "required": true,
        "description": "原料種類"
       },
       {
        "name": "batch_number",
        "type": "String",
        "required": true,
        "description": "原料包批號"
       },
       {
        "name": "expiry_date",
        "type": "Date",
        "required": true,
        "description": "效期日期"
       },
       {
        "name": "current_stock",
        "type": "Integer",
        "required": true,
        "description": "目前庫存數量"
       },
       {
        "name": "predicted_need",
        "type": "Float",
        "required": false,
        "description": "預測下一批需求 (離線計算)"
       }
      ],
      "feature_ids": [
       "C-FR-003",
       "REQ-002"
      ]
     },
     {
      "id": "C-DATA-003",
      "name": "ProductionStats",
      "description": "離線統計的產量與報廢率數據，供老闆檢視。",
      "fields": [
       {
        "name": "total_batches",
        "type": "Integer",
        "required": true,
        "description": "總批次數"
       },
       {
        "name": "failed_batches",
        "type": "Integer",
        "required": true,
        "description": "報廢批次數"
       },
       {
        "name": "waste_rate",
        "type": "Float",
        "required": true,
        "description": "報廢率百分比"
       }
      ],
      "feature_ids": [
       "C-FR-006",
       "REQ-008"
      ]
     }
    ],
    "tech_stack": [
     {
      "area": "Embedded OS",
      "choice": "RTOS (e.g., FreeRTOS or Zephyr)",
      "reason": "滿足硬即時性需求以控制加熱與攪拌，符合 GOAL-001 自動化要求。",
      "status": "PROPOSED"
     },
     {
      "area": "Database",
      "choice": "SQLite (with write-once journaling)",
      "reason": "輕量、適合嵌入式環境，支援離線數據完整性與長期保存需求 (CON-006)。",
      "status": "PROPOSED"
     },
     {
      "area": "Frontend UI",
      "choice": "Native Embedded GUI (e.g., Qt for MCU or custom framebuffer)",
      "reason": "針對 10 吋觸控面板優化，不依賴外部 App Store，符合 CON-003。",
      "status": "PROPOSED"
     },
     {
      "area": "Encryption",
      "choice": "AES-256 for Batch Records",
      "reason": "確保批次紀錄不可竄改且安全，符合 GOAL-003 與 CON-006。",
      "status": "PROPOSED"
     },
     {
      "area": "Safety Sensors",
      "choice": "Hardware Interlock + Software Monitoring",
      "reason": "硬體層斷電與軟體魔力外洩偵測雙重保護，符合 CON-004。",
      "status": "CONFIRMED"
     }
    ],
    "risks": [
     {
      "id": "C-RISK-001",
      "description": "離線模式導致演算法預測偏差超過安全閾值，引發設備損壞或產品不合格。",
      "likelihood": "medium",
      "impact": "high",
      "mitigation": "引入保守的安全係數 (Safety Margin) 至溫度曲線演算；保留手動覆寫權限給資深煉金師。",
      "status": "INFERRED"
     },
     {
      "id": "C-RISK-002",
      "description": "本地儲存介質損壞導致批次紀錄遺失，違反 CON-006 保存 3 年規定。",
      "likelihood": "low",
      "impact": "high",
      "mitigation": "採用 ECC 記憶體與非揮發性儲存；設計定期自動備份至外部 USB/SD 槽機制（需物理連接）。",
      "status": "PROPOSED"
     },
     {
      "id": "C-RISK-003",
      "description": "開發團隊在限定的 14 個月內 (CON-002) 無法完成所有安全規範驗證。",
      "likelihood": "medium",
      "impact": "high",
      "mitigation": "優先投入硬體打樣與安規測試，採用模組化設計以縮短整合時間。",
      "status": "INFERRED"
     },
     {
      "id": "C-RISK-004",
      "description": "研發成本超支超過 1,200 萬艾爾瓦幣 (CON-001)。",
      "likelihood": "medium",
      "impact": "high",
      "mitigation": "嚴控硬體採購清單，優先使用現有感測器模組，軟體採用開源 RTOS。",
      "status": "INFERRED"
     },
     {
      "id": "C-RISK-005",
      "description": "無法處理「魔力外洩」這類非傳統物理量之異常，導致偵測失敗。",
      "likelihood": "unknown",
      "impact": "high",
      "mitigation": "需求 CON-004 已確認存在此規範，系統需預留硬體介面給外部魔力感測器，軟體僅做邏輯閾值判斷。",
      "status": "CONFIRMED"
     }
    ],
    "estimates": {
     "cost_range": "8,500,000 - 1,200,000 Ealva Coins",
     "duration_range": "12 - 14 months",
     "team": "3-4 人 (1 RTOS 工程師，1 嵌入式 UI 設計師，1 資料科學家/演算法工程師，1 硬體整合工程師)",
     "basis": "估算基於 10 吋觸控面板開發、離線架構與安規驗證的複雜度。成本上限設為 CON-001 預算，工期設為 CON-002 期限。因缺少詳細硬體 BOM 與人力時薪資料，僅給範圍且標註 INFERRED。",
     "status": "INFERRED"
    },
    "decisions": [
     {
      "id": "C-DEC-001",
      "decision": "放棄手機 App 開發，僅支援機台 10 吋觸控面板介面。",
      "reason": "遵守 CON-003 (MVP 平台限制) 與 ISS-001 (CONFLICT) 中的規格優先原則；節省開發資源集中於核心控制。",
      "alternatives": [
       "開發簡易手機 App 作為備用監控 (違反 CON-003)",
       "僅使用 QR Code 連結遠端網頁 (需伺服器，增加複雜度)"
      ],
      "req_ids": [
       "CON-003",
       "ISS-001"
      ]
     },
     {
      "id": "C-DEC-002",
      "decision": "採用離線優先架構，批次紀錄本地寫入並加密，網路僅用於可選備份。",
      "reason": "滿足 CON-005 (完全離線運作) 與 GOAL-003 (追溯性)，避免依賴不穩定的雲端服務導致生產中斷。",
      "alternatives": [
       "強制線上運作，斷網時停機 (風險高)",
       "混合模式，部分數據預先上傳 (增加延遲)"
      ],
      "req_ids": [
       "CON-005"
      ]
     },
     {
      "id": "C-DEC-003",
      "decision": "熟成階段溫度曲線由內部演算法離線計算，不依賴即時雲端模型。",
      "reason": "符合方案 C 策略 (極大化單機產能) 與 C-FR-002 功能需求，降低對網路延遲的依賴。",
      "alternatives": [
       "使用簡化固定曲線 (靈活性不足)",
       "依賴即時雲端 API (違反 CON-005)"
      ],
      "req_ids": [
       "C-FR-002"
      ]
     },
     {
      "id": "C-DEC-004",
      "decision": "庫存管理以圖示化提示為主，不顯示即時數據串流。",
      "reason": "符合方案 C 策略 (簡潔庫存圖示) 與 C-FR-003 功能需求，降低 UI 複雜度與使用者認知負荷。",
      "alternatives": [
       "顯示即時數字 (增加干擾)",
       "僅在報表顯示總量"
      ],
      "req_ids": [
       "C-FR-003"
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
  "C": [
   {
    "req": "REQ-001",
    "fr": "C-FR-001",
    "ui": [],
    "cmp": [],
    "ac": [
     "C-AC-001"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-001",
    "fr": "C-FR-002",
    "ui": [],
    "cmp": [],
    "ac": [
     "C-AC-005"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-002",
    "fr": "C-FR-001",
    "ui": [],
    "cmp": [],
    "ac": [
     "C-AC-001"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-003",
    "fr": "C-FR-001",
    "ui": [],
    "cmp": [],
    "ac": [
     "C-AC-001"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-003",
    "fr": "C-FR-002",
    "ui": [],
    "cmp": [],
    "ac": [
     "C-AC-005"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-004",
    "fr": "C-FR-001",
    "ui": [],
    "cmp": [],
    "ac": [
     "C-AC-001"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-005",
    "fr": "C-FR-001",
    "ui": [],
    "cmp": [],
    "ac": [
     "C-AC-001"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-005",
    "fr": "C-FR-005",
    "ui": [],
    "cmp": [],
    "ac": [
     "C-AC-004"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-006",
    "fr": "C-FR-001",
    "ui": [],
    "cmp": [],
    "ac": [
     "C-AC-001"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-006",
    "fr": "C-FR-004",
    "ui": [
     "C-UI-001"
    ],
    "cmp": [
     "C-CMP-001",
     "C-CMP-002",
     "C-CMP-003",
     "C-CMP-004",
     "C-CMP-005",
     "C-CMP-006"
    ],
    "ac": [
     "C-AC-002"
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
    "fr": "C-FR-006",
    "ui": [
     "C-UI-001"
    ],
    "cmp": [
     "C-CMP-001",
     "C-CMP-002",
     "C-CMP-003",
     "C-CMP-004",
     "C-CMP-005",
     "C-CMP-006"
    ],
    "ac": [],
    "kind": "ui"
   },
   {
    "req": "REQ-009",
    "fr": "C-FR-003",
    "ui": [
     "C-UI-001"
    ],
    "cmp": [
     "C-CMP-001",
     "C-CMP-002",
     "C-CMP-003",
     "C-CMP-004",
     "C-CMP-005",
     "C-CMP-006"
    ],
    "ac": [
     "C-AC-003"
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
  "方案 C 的成本／工期為 INFERRED，需補資料確認"
 ],
 "selection": null
}
```
<!-- canonical-spec:end -->
