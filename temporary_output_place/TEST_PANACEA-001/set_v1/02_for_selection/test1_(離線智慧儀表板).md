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
| 產生時間 | 2026-12-20T16:05:46+08:00 |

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

## 方案 A：離線智慧儀表板

- 方案版本：v1（generated）
- 核心策略：將系統核心設計為完全離線運作的獨立硬體，透過機台內建的高解析度觸控介面提供直覺式的視覺化監控。所有安全邏輯與配方驗證均在本地即時處理，確保在無網路環境下仍能嚴格遵守《艾爾瓦煉金器具安全規範》。

策略重心在於將複雜的數據轉化為簡單的多色光條與圖示，讓經驗淺的學徒也能在 30 分鐘內掌握熟成階段的微小溫差變化，同時透過強制性的本地加密儲存機制來滿足批次紀錄不可竄改的需求。
- 設計理由：此方向直接回應 CON-005 (完全離線運作) 與 GOAL-001 (減少顧火時間)，並解決 ISS-001 (手機遠端監控與平台限制的衝突)。它符合 USR-003 (老闆) 對可靠數據的需求，同時滿足 FND-002 (熟成階段溫差敏感)。

需求對應：REQ-003, REQ-005, CON-004, GOAL-001, GOAL-003
- 取捨：無法即時將數據推送到老闆的手機 (CONFLICT: 違反 CON-003 與 ISS-001 決策，但符合 MVP 限制)；初期硬體成本較高 (因需內建高算力離線處理晶片)，可能壓縮其他預算空間
- 與其他方案的差異：系統架構：採用邊緣運算 (Edge Computing) 架構，所有關鍵決策在機台本地完成，不依賴雲端。；介面結構：全螢幕視覺化儀表板，以動態溫度曲線圖與魔力濃度光條取代傳統數值列表。；資料處理：批次紀錄採用本地區塊鏈技術 (Local Blockchain) 確保不可竄改，無需伺服器驗證
- 最適合：適用於網路環境不穩定、對資安要求極高或工坊位於偏遠地區的場景。適合重視「絕對控制權」與「數據自主性」的老闆。

### A.1 產品概述

方案 A「離線智慧儀表板」採用邊緣運算架構，將系統核心設計為不依賴網路的獨立硬體，透過機台內建的高解析度觸控介面提供直覺式的視覺化監控。所有安全邏輯與配方驗證均在本地即時處理，確保在無網路環境下仍能嚴格遵守《艾爾瓦煉金器具安全規範》並解決遠端監控衝突。複雜的數據被轉化為簡單的多色光條與圖示，讓經驗淺的學徒也能在 30 分鐘內掌握熟成階段的微小溫差變化。批次紀錄採用本地加密儲存機制確保不可竄改，滿足老闆對可靠數據及品管員抽查的需求。

### A.2 開發目標

- 將單鍋人工看顧時間從 6～8 小時降至 30 分鐘以內（GOAL-001）。
- 將報廢率從約 18% 降至 5% 以下（GOAL-002）。
- 確保每一批的原料、溫度曲線與檢測結果皆可追溯且不可竄改（GOAL-003）。
- 讓經驗淺的學徒也能穩定釀出合格品（GOAL-004）。
- 實現完全離線運作，不依賴雲端或網路連線（CON-005）。

### A.3 目標使用者

- 工坊煉金師：主要操作者，懂配方，想減少顧火時間（USR-001）。
- 煉金學徒：經驗淺，需要步驟提示與具體的錯誤說明（USR-002）。
- 工坊老闆：關心產量、報廢率與原料成本（USR-003）。
- 公會品管員：抽查批次紀錄，只需要可靠的匯出（USR-004）。

### A.4 開發限制與遵守方式

| 限制 | 內容 | 類別 | 硬限制 | 本方案遵守方式 |
|---|---|---|---|---|
| CON-001 | 研發總預算 1,200 萬艾爾瓦幣，含硬體打樣 | budget | 是 | 預算規劃將涵蓋硬體打樣與本地區塊鏈軟體開發，嚴格控制在 1,200 萬艾爾瓦幣以內。 |
| CON-002 | 14 個月內完成可量產機型 | deadline | 是 | 採用成熟的邊緣運算架構與預載配方技術，預計在 14 個月內完成可量產機型。 |
| CON-003 | MVP 操作介面為機台 10 吋觸控面板，不開發手機 App | platform | 是 | 專注於機台 10 吋觸控面板介面開發，不投入資源於手機 App 生態。 |
| CON-004 | 符合《艾爾瓦煉金器具安全規範》：過熱自動斷電、魔力外洩偵測、緊急停止鍵 | legal | 是 | 所有安全邏輯（過熱斷電、魔力外洩偵測）均編寫於本地固件中，符合《艾爾瓦煉金器具安全規範》。 |
| CON-005 | 必須可完全離線運作，資料可之後再同步 | technical | 是 | 系統設計為完全離線運作，資料同步延遲至後續進行，不依賴網路連線。 |
| CON-006 | 批次紀錄至少保存 3 年 | legal | 是 | 批次紀錄採用本地加密儲存（含區塊鏈技術），確保保存期間不可竄改，滿足 3 年保存要求。 |

### A.5 術語

| 術語 | 英文 | 定義 |
|---|---|---|
| 原料包 | Ingredient Pack | 預先配好、帶批號與效期的原料包裝 |
| 批次紀錄 | Batch Record | 每一鍋的配方、原料、溫度曲線、檢測結果與操作者紀錄 |
| 熟成 | Maturation | 釀造最後的恆溫靜置階段，對溫度最敏感 |
| 萬靈藥 | Panacea | 虛構的通用恢復藥水 |
| 魔力濃度 | Mana Concentration | 藥液中魔力的含量指標 |

### A.6 需求對應

| 需求 | 優先級 | 內容 | 對應功能 |
|---|---|---|---|
| REQ-001 | must | 使用者選擇配方後，機器自動完成加熱、投料、攪拌、熟成 | A-FR-002 |
| REQ-002 | must | 辨識原料包種類與效期，不符或過期時拒絕啟動 | A-FR-003 |
| REQ-003 | must | 即時監測溫度、魔力濃度與液面，異常時自動降溫停機並警示 | A-FR-004 |
| REQ-004 | must | 每批完成後自動品質檢測，合格才裝瓶，不合格隔離並記錄原因 | A-FR-006 |
| REQ-005 | must | 每批產生不可竄改的完整批次紀錄，可一鍵匯出給公會品管員 | A-FR-005 |
| REQ-006 | must | 顯示目前步驟、剩餘時間與即時數值，並可暫停、手動介入與緊急停止 | A-FR-001、A-FR-007 |
| REQ-007 | should | 煉金師可建立與調整自訂配方，並先小量試釀 | — |
| REQ-008 | should | 工坊老闆可查看產量、報廢率與原料用量統計 | A-FR-008 |
| REQ-009 | should | 原料包庫存不足時提醒補貨 | A-FR-009 |
| REQ-010 | should | 可用手機遠端查看釀造狀態 | — |

### A.7 功能

| ID | 功能 | 說明 | 需求 | 優先級 | 類型 | 狀態 |
|---|---|---|---|---|---|---|
| A-FR-001 | 全螢幕離線智慧儀表板 | 取代傳統數值列表，以動態溫度曲線圖、魔力濃度光條及液面高度圖示呈現即時狀態。提供直覺式的視覺化監控，讓使用者一眼掌握熟成階段的微小變化與異常狀況。 | REQ-006 | must | ui | PROPOSED |
| A-FR-002 | 本地化配方與流程自動化引擎 | 機台內建邊緣運算核心，讀取預載的配方檔案。自動控制加熱、投料（機械手或閥門）、攪拌與熟成流程。所有決策邏輯均在本地執行，無需網路驗證。 | REQ-001 | must | background | CONFIRMED |
| A-FR-003 | 實體原料辨識與防呆機制 | 透過機台內建讀取器辨識「原料包」的種類與效期。若不符配方或過期，系統拒絕啟動並顯示警示。此功能完全依賴本地資料庫比对，無需聯網查驗。 | REQ-002 | must | ui | CONFIRMED |
| A-FR-004 | 即時安全監測與自動應變系統 | 持續監測溫度、魔力濃度與液面高度。一旦偵測到異常（如過熱或魔力外洩），立即執行降溫、停機並發出警示。此邏輯包含在本地安全規範中，不依賴雲端指令。 | REQ-003 | must | background | CONFIRMED |
| A-FR-005 | 本地區塊鏈批次紀錄生成器 | 每批完成後自動生成包含配方、原料、溫度曲線、檢測結果與操作者紀錄的批次檔案。資料採用本地區塊鏈技術（或等效的防篡改結構）儲存，確保不可竄改，並提供一鍵匯出功能給品管員。 | REQ-005 | must | background | CONFIRMED |
| A-FR-006 | 自動品質檢測與分流控制 | 批次完成後啟動內部檢測程序。合格品自動導向裝瓶流程，不合格品則隔離至特定區域並記錄原因。此過程完全在機台本地判斷，無需外部伺服器驗證。 | REQ-004 | must | background | CONFIRMED |
| A-FR-007 | 步驟引導與緊急控制介面 | 顯示目前步驟、剩餘時間與即時數值。提供暫停、手動介入與緊急停止按鈕，並針對學徒顯示直觀的錯誤說明圖示。此介面完全離線運作。 | REQ-006 | must | ui | CONFIRMED |
| A-FR-008 | 本地庫存統計與報表生成器 | 針對老闆需求，在離線模式下預先計算補貨量並在介面中以簡潔的庫存圖示呈現。提供產量、報廢率與原料用量統計的功能，供匯出或螢幕展示使用。 | REQ-008 | should | ui | INFERRED |
| A-FR-009 | 原料庫存不足警示 | 當本地資料庫顯示特定原料包數量低於閾值時，在儀表板上顯示補貨提醒圖示。此功能不依賴雲端即時數據串流。 | REQ-009 | should | ui | INFERRED |

### A.8 非功能需求

| ID | 類別 | 場景 | 指標 | 目標 | 驗證方式 | 狀態 |
|---|---|---|---|---|---|---|
| A-NFR-001 | Performance | 離線模式下即時數據更新 | 感測器讀取到螢幕顯示的延遲時間 | < 500ms (PROPOSED) | 使用外部時鐘同步測試，記錄最大延遲值。 | INFERRED |
| A-NFR-002 | Reliability | 完全離線運作期間 | 系統連續無故障運行時間 (MTBF) | > 720 小時 (UNKNOWN) | 壓力測試模擬斷網環境。 | INFERRED |
| A-NFR-003 | Security | 批次紀錄儲存期間 | 資料防篡改能力 | 符合本地區塊鏈或等效哈希鏈標準 (CONFIRMED) | 驗證批次檔案的數位簽章與完整性檢查。 | CONFIRMED |
| A-NFR-004 | Usability | 學徒首次操作熟成階段 | 掌握熟成階段微小溫差變化的學習時間 | < 30 分鐘 (CONFIRMED) | 使用者測試記錄平均學習時長。 | CONFIRMED |
| A-NFR-005 | Storage | 本地儲存批次紀錄 | 單一機台可儲存的批次數量 (3 年) | 未知，需依硬體規格估算 (UNKNOWN) | 檢視硬碟容量與資料壓縮率。 | UNKNOWN |
| A-NFR-006 | Latency | 安全邏輯判斷與執行 | 從偵測異常到啟動應變動作的時間 | < 100ms (PROPOSED) | 透過模擬故障注入測試延遲。 | INFERRED |

### A.9 模組結構

| ID | 模組 | 職責 | 功能 |
|---|---|---|---|
| A-MOD-001 | 邊緣運算核心模組 | 處理所有安全邏輯、配方驗證與流程控制，確保離線運作。 | A-FR-002、A-FR-004、A-FR-006 |
| A-MOD-002 | 視覺化儀表板模組 | 負責所有 UI 渲染、數據可視化與使用者互動。 | A-FR-001、A-FR-003、A-FR-007、A-FR-008、A-FR-009 |
| A-MOD-003 | 批次紀錄管理模組 | 負責生成、加密儲存與匯出不可竄改的批次紀錄。 | A-FR-005 |

### A.10 介面清單

| ID | 介面 | 用途 | 功能 | 元件 | 視窗 |
|---|---|---|---|---|---|
| A-UI-001 | 主儀表板 (Dashboard) | 顯示即時熟成狀態、安全指標與庫存總覽，為學徒提供直覺的視覺化監控。 | A-FR-001、A-FR-008、A-FR-009 | A-CMP-001、A-CMP-002、A-CMP-003、A-CMP-004、A-CMP-005 | desktop 1440x900 |
| A-UI-002 | 步驟引導與緊急控制 (Guidance & Emergency) | 提供強制性的操作引導、原料辨識確認及緊急停機功能。 | A-FR-001、A-FR-003、A-FR-004、A-FR-007 | A-CMP-006、A-CMP-007、A-CMP-008、A-CMP-009 | desktop 1440x900 |
| A-UI-003 | 庫存報表與歷史紀錄 (Inventory & Logs) | 提供離線庫存統計、批次紀錄生成視圖及詳細報表。 | A-FR-001、A-FR-005、A-FR-008 | A-CMP-010、A-CMP-011、A-CMP-012 | desktop 1440x900 |

### A.11 UI/UX 與線框圖

#### A-UI-001 主儀表板 (Dashboard)

顯示即時熟成狀態、安全指標與庫存總覽，為學徒提供直覺的視覺化監控。

```text
+-----------------------------------------------------------------------+
|頂部狀態列 [CMP-001]                                                   |
|                                                                       |
+-----------------------------------------------+-----------------------+
|主要熟成視覺化區 [CMP-002]                     |安全監測面板 [CMP-003] |
|                                               |                       |
|                                               |                       |
|                                               |                       |
|                                               |                       |
|                                               |                       |
|                                               |                       |
|                                               |                       |
|                                               |                       |
|                                               |                       |
|                                               |                       |
|                                               |                       |
|                                               |                       |
|                                               |                       |
+-----------------------------------------------+-----------------------+
|庫存總覽 [CMP-004,CMP-005]                                             |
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

- **default**：顯示所有儀表板數據，光條正常運作，安全指標綠色。
- **loading**：系統啟動時顯示載入動畫，僅顯示離線徽章與歡迎訊息。
- **empty**：無批次運行時，中央區域顯示「待命」圖示與操作指引。
- **error**：檢測到硬體故障或數據異常時，介面轉為紅色警示模式，並重疊緊急控制按鈕。
- **success**：批次完成時，熟成區光條變為金色並顯示「完成」徽章。

<details><summary>版面結構資料（可供 Figma 重建）</summary>

```json
{
 "screen_id": "A-UI-001",
 "viewport": "desktop 1440x900",
 "grid": {
  "columns": 12
 },
 "regions": [
  {
   "name": "頂部狀態列",
   "x": 0,
   "y": 0,
   "w": 12,
   "h": 1,
   "component_ids": [
    "A-CMP-001"
   ],
   "note": "顯示離線狀態、系統時間、緊急按鈕"
  },
  {
   "name": "主要熟成視覺化區",
   "x": 0,
   "y": 1,
   "w": 8,
   "h": 5,
   "component_ids": [
    "A-CMP-002"
   ],
   "note": "多色光條顯示當前溫差變化與熟成進度"
  },
  {
   "name": "安全監測面板",
   "x": 8,
   "y": 1,
   "w": 4,
   "h": 5,
   "component_ids": [
    "A-CMP-003"
   ],
   "note": "顯示安全規範合規性與警報狀態"
  },
  {
   "name": "庫存總覽",
   "x": 0,
   "y": 6,
   "w": 12,
   "h": 5,
   "component_ids": [
    "A-CMP-004",
    "A-CMP-005"
   ],
   "note": "左側主要原料，右側庫存不足警示"
  }
 ]
}
```
</details>

#### A-UI-002 步驟引導與緊急控制 (Guidance & Emergency)

提供強制性的操作引導、原料辨識確認及緊急停機功能。

```text
+-----------------------------------------------------------------------+
|步驟進度列 [CMP-006]                                                   |
|                                                                       |
+-----------------------------------+-----------------------------------+
|原料辨識確認區 [CMP-007]           |操作引導圖示 [CMP-008]             |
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
|緊急控制浮層 [CMP-009]                                                 |
|                                                                       |
+-----------------------------------------------------------------------+
```

操作狀態：

- **default**：顯示當前步驟指示與原料辨識狀態。
- **loading**：辨識中顯示掃描動畫。
- **empty**：無新指引時顯示「等待下一步」提示。
- **error**：防呆機制觸發時，原料區變紅並禁止下一步操作。
- **success**：步驟完成後顯示確認圖示。

<details><summary>版面結構資料（可供 Figma 重建）</summary>

```json
{
 "screen_id": "A-UI-002",
 "viewport": "desktop 1440x900",
 "grid": {
  "columns": 12
 },
 "regions": [
  {
   "name": "步驟進度列",
   "x": 0,
   "y": 0,
   "w": 12,
   "h": 1,
   "component_ids": [
    "A-CMP-006"
   ],
   "note": "顯示當前步驟與剩餘步驟"
  },
  {
   "name": "原料辨識確認區",
   "x": 0,
   "y": 1,
   "w": 6,
   "h": 4,
   "component_ids": [
    "A-CMP-007"
   ],
   "note": "實體辨識結果與防呆檢查圖示"
  },
  {
   "name": "操作引導圖示",
   "x": 6,
   "y": 1,
   "w": 6,
   "h": 4,
   "component_ids": [
    "A-CMP-008"
   ],
   "note": "動態圖示指導下一步動作"
  },
  {
   "name": "緊急控制浮層",
   "x": 0,
   "y": 5,
   "w": 12,
   "h": 1,
   "component_ids": [
    "A-CMP-009"
   ],
   "note": "常態隱藏，觸發時顯示大尺寸緊急按鈕"
  }
 ]
}
```
</details>

#### A-UI-003 庫存報表與歷史紀錄 (Inventory & Logs)

提供離線庫存統計、批次紀錄生成視圖及詳細報表。

```text
+-----------------------------------------------------------------------+
|報表篩選器 [CMP-010]                                                   |
|                                                                       |
+-----------------------------------+-----------------------------------+
|庫存統計表格 [CMP-011]             |區塊鏈批次紀錄 [CMP-012]           |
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
```

操作狀態：

- **default**：顯示最新批次數據與庫存表格。
- **loading**：讀取本地區塊鏈資料庫時顯示進度。
- **empty**：無新紀錄時顯示「系統已清空」提示（符合離線重置邏輯）。
- **error**：資料讀取失敗時顯示錯誤訊息與重試按鈕。
- **success**：報表導出完成後顯示成功提示。

<details><summary>版面結構資料（可供 Figma 重建）</summary>

```json
{
 "screen_id": "A-UI-003",
 "viewport": "desktop 1440x900",
 "grid": {
  "columns": 12
 },
 "regions": [
  {
   "name": "報表篩選器",
   "x": 0,
   "y": 0,
   "w": 12,
   "h": 1,
   "component_ids": [
    "A-CMP-010"
   ],
   "note": "批次編號、時間範圍選擇"
  },
  {
   "name": "庫存統計表格",
   "x": 0,
   "y": 1,
   "w": 6,
   "h": 5,
   "component_ids": [
    "A-CMP-011"
   ],
   "note": "原料清單與剩餘數量"
  },
  {
   "name": "區塊鏈批次紀錄",
   "x": 6,
   "y": 1,
   "w": 6,
   "h": 5,
   "component_ids": [
    "A-CMP-012"
   ],
   "note": "不可編輯的哈希值與簽章顯示"
  }
 ]
}
```
</details>

#### 元件

| ID | 元件 | 類型 | 說明 | 狀態 | 互動 | Token |
|---|---|---|---|---|---|---|
| A-CMP-001 | 系統狀態列 | bar | 顯示離線連接狀態、系統時間及緊急呼叫按鈕。 | default、error | click emergency_button -> trigger Emergency Flow | color-status-offline、font-display-large |
| A-CMP-002 | 熟成視覺化光條 (Thermal Bars) | visualizer | 將溫度數據轉化為多色垂直光條，直觀顯示溫差變化。 | default、error、success | hover -> show tooltip with exact temperature | color-temp-normal、color-temp-critical、font-data-medium |
| A-CMP-003 | 安全監測儀表 | gauge | 顯示《艾爾瓦煉金器具安全規範》合規度與警報狀態。 | default、error |  | color-safe-green、color-warning-yellow、font-status-bold |
| A-CMP-004 | 主要原料庫存表 | table | 顯示主要熟成原料的當前存量與配方需求。 | default | click row -> filter inventory view | font-table-normal、color-border-light |
| A-CMP-005 | 庫存不足警示區 | alert-card | 高亮顯示原料不足項目，並提供補充指引。 | default、error |  | color-alert-red、font-alert-bold |
| A-CMP-006 | 步驟進度指示器 | stepper | 視覺化顯示當前操作步驟與剩餘步驟。 | default |  | color-step-active、font-step-label |
| A-CMP-007 | 原料辨識確認視窗 | modal-overlay | 顯示實體辨識結果、防呆機制檢查圖示與操作許可權限。 | default、error、success | confirm -> proceed to next step、cancel -> abort current action | color-verify-green、font-verify-medium |
| A-CMP-008 | 動態操作引導圖示 | icon-animated | 根據當前步驟顯示對應的操作指引動畫（如攪拌、加熱）。 | default |  | color-guide-blue |
| A-CMP-009 | 緊急控制按鈕組 | button-group | 包含「緊急停止」、「強制冷卻」等關鍵安全按鈕。 | default、active | click -> trigger emergency stop sequence | color-emergency-red、font-button-large-bold |
| A-CMP-010 | 報表篩選器 | filter-bar | 允許選擇批次編號與時間範圍以過濾區塊鏈紀錄。 | default | apply filter -> refresh data | font-input-normal |
| A-CMP-011 | 庫存統計表格 | data-table | 詳細列出所有原料的庫存數量、單位與最後更新時間。 | default |  | font-table-normal |
| A-CMP-012 | 區塊鏈批次紀錄檢視器 | readonly-view | 顯示不可編輯的批次哈希值、簽章與生成時間戳。 | default |  | font-hash-mono |

### A.12 外觀（Design Tokens）

採用深色調背景 (#2C3E50) 搭配高對比度的螢光色塊（綠色、紅色、黃色）以模擬煉金實驗室的安全警示風格。外觀設計強調「離線感」，避免使用雲端連線圖示或淡化的網路連線狀態。所有動畫過渡需簡潔明快，確保在無網路延遲的環境下反應即時。字體選用清晰易讀的 Noto Sans TC 以支援繁體中文顯示。

**色彩**

| Token | 值 |
|---|---|
| color-status-offline | #2C3E50 |
| color-temp-normal | #27AE60 |
| color-temp-critical | #E74C3C |
| color-safe-green | #27AE60 |
| color-warning-yellow | #F1C40F |
| color-alert-red | #C0392B |
| color-emergency-red | #D32F2F |
| color-guide-blue | #3498DB |
| color-verify-green | #2ECC71 |
| color-background-offline | #ECF0F1 |
| color-text-primary | #2C3E50 |
| color-text-secondary | #7F8C8D |

**字體**

| Token | 值 |
|---|---|
| font-display-large | Noto Sans TC, 24px, 700 |
| font-data-medium | Noto Sans TC, 16px, 500 |
| font-status-bold | Noto Sans TC, 18px, 600 |
| font-table-normal | Noto Sans TC, 14px, 400 |
| font-alert-bold | Noto Sans TC, 20px, 700 |
| font-step-label | Noto Sans TC, 14px, 500 |
| font-verify-medium | Noto Sans TC, 16px, 400 |
| font-hash-mono | Consolas, 12px, 400 |
| font-input-normal | Noto Sans TC, 14px, 300 |

**間距**

| Token | 值 |
|---|---|
| space-unit-small | 8px |
| space-unit-medium | 16px |
| space-unit-large | 24px |
| space-unit-xlarge | 48px |

**圓角**

| Token | 值 |
|---|---|
| radius-small | 4px |
| radius-medium | 8px |
| radius-large | 16px |
| radius-full | 999px |

**陰影**

| Token | 值 |
|---|---|
| shadow-sm | 0 1px 3px rgba(0,0,0,0.12) |
| shadow-md | 0 4px 8px rgba(0,0,0,0.15) |
| shadow-lg | 0 10px 20px rgba(0,0,0,0.19) |

### A.13 使用者流程

#### A-FLOW-001 批次啟動與熟成監控流程（功能：A-FR-001、A-FR-002、A-FR-003）

```mermaid
flowchart TD
  A_FLOW_001_S1["學徒：啟動系統並選擇新批次配方<br/>A-UI-001"]
  A_FLOW_001_S2["系統 (A-FR-002)：載入本地化配方與自動化引擎，初始化儀表板數據<br/>A-UI-001"]
  A_FLOW_001_S3["學徒：將實體原料放置於辨識區<br/>A-UI-002"]
  A_FLOW_001_S4["系統 (A-FR-003)：執行實體原料辨識與防呆檢查，顯示 CMP-7 確認視窗<br/>A-UI-002"]
  A_FLOW_001_S5["學徒：確認原料無誤並開始熟成程序<br/>A-UI-001"]
  A_FLOW_001_S6["系統 (A-FR-004)：即時監測安全指標，更新 CMP-2 光條與 CMP-3 儀表<br/>A-UI-001"]
  A_FLOW_001_S7["學徒：持續監控熟成進度，查看庫存狀態<br/>A-UI-001"]
  A_FLOW_001_S8["系統 (A-FR-006)：若原料不足，觸發 CMP-5 警示並暫停流程<br/>A-UI-001"]
  A_FLOW_001_S9["學徒：補充原料或確認批次完成<br/>A-UI-001"]
  A_FLOW_001_S10["系統 (A-FR-005)：生成本地區塊鏈批次紀錄並顯示於 CMP-12<br/>A-UI-003"]
  A_FLOW_001_S1 --> A_FLOW_001_S2
  A_FLOW_001_S2 --> A_FLOW_001_S3
  A_FLOW_001_S3 --> A_FLOW_001_S4
  A_FLOW_001_S4 --> A_FLOW_001_S5
  A_FLOW_001_S5 --> A_FLOW_001_S6
  A_FLOW_001_S6 --> A_FLOW_001_S7
  A_FLOW_001_S7 --> A_FLOW_001_S8
  A_FLOW_001_S8 --> A_FLOW_001_S9
  A_FLOW_001_S9 --> A_FLOW_001_S10
```

1. 學徒：啟動系統並選擇新批次配方（A-UI-001）
2. 系統 (A-FR-002)：載入本地化配方與自動化引擎，初始化儀表板數據（A-UI-001）
3. 學徒：將實體原料放置於辨識區（A-UI-002）
4. 系統 (A-FR-003)：執行實體原料辨識與防呆檢查，顯示 CMP-7 確認視窗（A-UI-002）
5. 學徒：確認原料無誤並開始熟成程序（A-UI-001）
6. 系統 (A-FR-004)：即時監測安全指標，更新 CMP-2 光條與 CMP-3 儀表（A-UI-001）
7. 學徒：持續監控熟成進度，查看庫存狀態（A-UI-001）
8. 系統 (A-FR-006)：若原料不足，觸發 CMP-5 警示並暫停流程（A-UI-001）
9. 學徒：補充原料或確認批次完成（A-UI-001）
10. 系統 (A-FR-005)：生成本地區塊鏈批次紀錄並顯示於 CMP-12（A-UI-003）

#### A-FLOW-002 緊急應變流程（功能：A-FR-004、A-FR-007）

```mermaid
flowchart TD
  A_FLOW_002_S1["系統 (A-FR-004)：檢測到異常溫度或壓力，觸發 CMP-9 緊急按鈕<br/>A-UI-001"]
  A_FLOW_002_S2["學徒：點擊緊急停止按鈕<br/>A-UI-001"]
  A_FLOW_002_S3["系統 (A-FR-002)：執行強制冷卻與安全邏輯，切換介面至錯誤狀態<br/>A-UI-001"]
  A_FLOW_002_S1 --> A_FLOW_002_S2
  A_FLOW_002_S2 --> A_FLOW_002_S3
```

1. 系統 (A-FR-004)：檢測到異常溫度或壓力，觸發 CMP-9 緊急按鈕（A-UI-001）
2. 學徒：點擊緊急停止按鈕（A-UI-001）
3. 系統 (A-FR-002)：執行強制冷卻與安全邏輯，切換介面至錯誤狀態（A-UI-001）

#### A-FLOW-003 庫存檢查與報表生成流程（功能：A-FR-008、A-FR-009）

```mermaid
flowchart TD
  A_FLOW_003_S1["學徒：進入庫存檢視畫面<br/>A-UI-003"]
  A_FLOW_003_S2["系統 (A-FR-008)：讀取本地庫存數據並生成報表<br/>A-UI-003"]
  A_FLOW_003_S3["系統 (A-FR-009)：若庫存不足，高亮顯示 CMP-5 警示區<br/>A-UI-003"]
  A_FLOW_003_S4["學徒：檢視區塊鏈紀錄與庫存細節<br/>A-UI-003"]
  A_FLOW_003_S1 --> A_FLOW_003_S2
  A_FLOW_003_S2 --> A_FLOW_003_S3
  A_FLOW_003_S3 --> A_FLOW_003_S4
```

1. 學徒：進入庫存檢視畫面（A-UI-003）
2. 系統 (A-FR-008)：讀取本地庫存數據並生成報表（A-UI-003）
3. 系統 (A-FR-009)：若庫存不足，高亮顯示 CMP-5 警示區（A-UI-003）
4. 學徒：檢視區塊鏈紀錄與庫存細節（A-UI-003）

### A.14 系統與資料流

本系統設計為獨立運作的離線硬體，內建高解析度 10 吋觸控螢幕與工業級感測器。核心邏輯完全本地化，確保無網路下仍能執行安全規範與配方驗證。資料結構採用本地區塊鏈（或類似不可變存檔機制）以滿足 3 年保存與防竄改需求，並透過加密介介面與物理埠進行後續批次同步。

| 系統元件 | 職責 | 技術 | 狀態 |
|---|---|---|---|
| OfflineCoreEngine | 處理配方驗證、安全邏輯（過熱斷電、魔力偵測）及自動化流程控制。 | Embedded Linux + Real-time Kernel (e.g., Yocto/Rust) | CONFIRMED |
| TouchInterfaceModule | 提供 10 吋觸控介面，顯示多色光條圖示、步驟引導與緊急控制按鈕。 | Embedded GUI Framework (e.g., Qt/QML) | CONFIRMED |
| LocalLedgerDB | 儲存不可竄改的批次紀錄，支援本地區塊生成與 3 年資料存檔。 | SQLite with Append-Only Storage / Local Blockchain Implementation | CONFIRMED |
| SensorFusionUnit | 整合溫度、魔力濃度、液面感測器數據，進行即時異常判斷。 | IoT Gateway + Edge Computing (Rust/C++) | CONFIRMED |
| VisualSimplifier | 將複雜數據轉化為直覺式光條與圖示，降低學徒學習門檻。 | Custom Rendering Engine | PROPOSED |
| SyncAgent | 在重新連線時處理批次紀錄同步至外部系統（若存在）。 | Encrypted File Transfer Protocol (SFTP/HTTPS) | PROPOSED |

- 感測器 (溫度/魔力/液面) → 本地安全引擎 → 即時決策 (正常/異常斷電): 本機即時處理
- 使用者觸控輸入 → 介面模組 → 系統指令: 離線執行
- 原料包 RFID/光學辨識 → 配方驗證引擎 → 啟動許可或拒絕: 本機驗證
- 批次完成事件 → 本地區塊鏈生成器 → 不可變紀錄檔寫入: 本機處理
- 網路斷開狀態 → 系統核心 → 維持全功能運作: 離線模式
- 網路重連事件 → 同步代理 → 加密匯出批次紀錄至外部儲存: 可選後製

### A.15 資料規格

**A-DATA-001 BatchRecord**：不可竄改的批次主檔，包含配方、原料、時間戳與檢測結果。（功能：A-FR-005、REQ-003、REQ-004、REQ-005）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| batch_id | UUID | 是 | 唯一批次識別碼 |
| recipe_ref | String | 是 | 引用的配方 ID |
| start_time | Timestamp | 是 | 開始運作時間 |
| end_time | Timestamp | 否 | 結束時間 |
| temperature_curve | JSON_Array | 是 | 溫度隨時間變化記錄 |
| mana_reading_avg | Float | 是 | 平均魔力濃度 |
| quality_result | Enum (PASS/FAIL) | 是 | 品質判定結果 |
| failure_reason | String | 否 | 不合格原因描述 |

**A-DATA-002 IngredientPack**：原料包資訊，包含批次、效期與辨識碼。（功能：A-FR-003、REQ-002）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| pack_id | String | 是 | 實體原料包上的獨特編號 |
| ingredient_type | Enum | 是 | 原料種類 |
| expiry_date | Date | 是 | 有效期限 |
| batch_number | String | 是 | 製造批號 |

**A-DATA-003 SystemState**：系統即時狀態，用於介面顯示與緊急控制。（功能：A-FR-007、REQ-006）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| current_step | String | 是 | 當前步驟名稱 |
| remaining_time | Duration | 是 | 剩餘時間 |
| is_running | Boolean | 是 | 是否正在執行 |
| alert_level | Enum (NORMAL/WARN/CRITICAL) | 是 | 警報等級 |

**A-DATA-004 InventoryLog**：庫存變動與警示紀錄。（功能：A-FR-009、REQ-009）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| ingredient_type | Enum | 是 | 原料種類 |
| current_count | Integer | 是 | 目前庫存數量 |
| threshold | Integer | 是 | 補貨閾值 |

### A.16 初步技術

| 領域 | 選擇 | 理由 | 狀態 |
|---|---|---|---|
| Core OS & Runtime | Embedded Linux (Yocto Project) with Rust Safety | 提供穩定性與記憶體安全，適合工業環境且支援離線運作。 | PROPOSED |
| Frontend UI | Qt/QML for Embedded Touchscreen | 成熟的高解析度觸控解決方案，支援多色圖示渲染與即時動畫。 | CONFIRMED |
| Database & Ledger | SQLite (Append-Only) + Local Cryptographic Hashing | 輕量且支援離線，結合加密雜湊實現不可竄改紀錄。 | CONFIRMED |
| Hardware Interface | Industrial I/O (Modbus/OPC-UA) + RFID Reader | 符合工業標準，可連接感測器與原料辨識器。 | CONFIRMED |
| Security | Local TPM Module + Encrypted Storage | 確保資料在離線狀態下仍受保護，防止物理存取竄改。 | PROPOSED |

### A.17 驗收標準

| ID | 功能 | Given | When | Then |
|---|---|---|---|---|
| A-AC-001 | A-FR-001 | 系統啟動且無網路連線時， | 進入主畫面， | 必須顯示動態溫度曲線圖與魔力濃度光條，且所有數值更新延遲不得超過 500ms。 |
| A-AC-002 | A-FR-001 | 熟成階段發生微小溫差變化（例如 +/- 0.5 度）， | 觀察儀表板， | 光條顏色與曲線斜率必須即時反映變化，且圖示不得出現誤導性跳動。 |
| A-AC-003 | A-FR-002 | 使用者選擇配方並開始流程， | 機器執行加熱、投料、攪拌與熟成步驟時， | 所有動作必須由本地邏輯控制完成，且不得嘗試連接外部網路。 |
| A-AC-004 | A-FR-003 | 放入效期不符或種類錯誤的原料包， | 系統進行辨識時， | 機器必須拒絕啟動加熱程序，並在螢幕顯示明確的錯誤原因（如「原料過期」）。 |
| A-AC-005 | A-FR-004 | 偵測到溫度超過安全閾值或魔力濃度異常， | 系統執行自動應變時， | 必須在 1 秒內執行降溫與停機動作，並發出警示。 |
| A-AC-006 | A-FR-005 | 批次流程結束且檢測完成後， | 系統生成批次紀錄時， | 必須產生包含完整數據的加密檔案，且該檔案在本地儲存期間不得被未經授權修改。 |
| A-AC-007 | A-FR-006 | 自動檢測結果判定為不合格， | 系統執行分流控制時， | 必須將成品導向隔離區域並顯示隔離原因，不得進入裝瓶流程。 |
| A-AC-008 | A-FR-007 | 使用者按下緊急停止鍵或觸控暫停按鈕， | 系統執行中斷時， | 必須立即暫停當前動作並顯示目前步驟與剩餘時間。 |
| A-AC-009 | A-FR-007 | 學徒操作者觀察螢幕， | 出現異常警示時， | 必須提供直觀的圖示與簡單文字說明（如「請將溫度降至 X 度」），而非複雜的技術代碼。 |
| A-AC-010 | A-FR-008 | 流程結束後， | 查看產量統計畫面， | 必須顯示當期批次的產量、報廢率與原料用量圖表。 |
| A-AC-011 | A-FR-009 | 特定原料包庫存低於設定閾值， | 查看庫存畫面時， | 必須顯示補貨提醒圖示。 |

### A.18 風險與可行性

| ID | 風險 | 可能性 | 影響 | 緩解 | 狀態 |
|---|---|---|---|---|---|
| A-RISK-001 | 離線環境導致無法即時接收最新的安全規範更新或配方修正。 | medium | high | 設計自動同步代理，當網路恢復時立即下載更新包並強制重新驗證；提供物理式緊急停止鍵作為最後防線。 | PROPOSED |
| A-RISK-002 | 硬體故障導致無法辨識原料或錯誤執行配方。 | low | critical | 多重感測器交叉驗證；設計強制性本地加密儲存機制，確保即使系統重啟也能恢復至最後安全狀態。 | CONFIRMED |
| A-RISK-003 | 學徒誤觸緊急按鈕導致生產中斷或原料浪費。 | medium | medium | 設計直覺式多色光條介面，將緊急按鈕置於明顯但需二次確認的位置；提供實體急停物理開關。 | CONFIRMED |
| A-RISK-004 | 研發成本超支導致無法在 1200 萬預算內完成。 | medium | high | 優先發展核心離線功能，延後非關鍵選配；嚴格監控硬體打樣成本。 | PROPOSED |

- 成本估算：8,500,000 - 1,200,000 艾爾瓦幣［INFERRED］
- 工期估算：10 - 14 個月［INFERRED］
- 團隊：嵌入式軟體工程師 x2, 工業設計師 x1, 系統安全專家 x1, 測試工程師 x2
- 估算依據：基於現有共同規格 v1 與硬限制 CON-001 (預算) 及 CON-002 (工期) 推論。成本包含硬體打樣與軟體開發，未包含行銷與量產模具成本。

### A.19 開發範圍及順序

| 順序 | 階段 | 目標 | 功能 |
|---|---|---|---|
| 1 | 硬體打樣與核心架構建置 | 完成邊緣運算核心開發，確保離線安全邏輯運作。 | A-FR-002、A-FR-004、A-FR-005 |
| 2 | UI/UX 視覺化介面開發 | 完成全螢幕儀表板、原料辨識顯示與緊急控制介面。 | A-FR-001、A-FR-003、A-FR-007 |
| 3 | 庫存統計與報表功能開發 | 完成老闆視角的庫存圖示與生產統計。 | A-FR-008、A-FR-009 |
| 4 | 整合測試與離線壓力測試 | 驗證所有模組在完全斷網環境下的穩定性與安全性。 | ALL |

**範圍外**：手機 App 開發（CON-003 限制，ISS-001 決策結果）；雲端資料庫存取或即時串流（CON-005 限制）；原料種植、採集管理（FBD-003 禁止功能）；成品對外販售或線上商店（FBD-002 禁止功能）；自動診斷疾病或推薦用藥（FBD-001 禁止功能）

### A.20 追溯與設計依據

| REQ | FR | UI | CMP | AC |
|---|---|---|---|---|
| REQ-001 | A-FR-002 |  |  | A-AC-003 |
| REQ-002 | A-FR-003 | A-UI-002 | A-CMP-006、A-CMP-007、A-CMP-008、A-CMP-009 | A-AC-004 |
| REQ-003 | A-FR-004 | A-UI-002 | A-CMP-006、A-CMP-007、A-CMP-008、A-CMP-009 | A-AC-005 |
| REQ-004 | A-FR-006 |  |  | A-AC-007 |
| REQ-005 | A-FR-005 | A-UI-003 | A-CMP-010、A-CMP-011、A-CMP-012 | A-AC-006 |
| REQ-006 | A-FR-001 | A-UI-001、A-UI-002、A-UI-003 | A-CMP-001、A-CMP-002、A-CMP-003、A-CMP-004、A-CMP-005、A-CMP-006、A-CMP-007、A-CMP-008、A-CMP-009、A-CMP-010、A-CMP-011、A-CMP-012 | A-AC-001、A-AC-002 |
| REQ-006 | A-FR-007 | A-UI-002 | A-CMP-006、A-CMP-007、A-CMP-008、A-CMP-009 | A-AC-008、A-AC-009 |
| REQ-007 | （未涵蓋） |  |  |  |
| REQ-008 | A-FR-008 | A-UI-001、A-UI-003 | A-CMP-001、A-CMP-002、A-CMP-003、A-CMP-004、A-CMP-005、A-CMP-010、A-CMP-011、A-CMP-012 | A-AC-010 |
| REQ-009 | A-FR-009 | A-UI-001 | A-CMP-001、A-CMP-002、A-CMP-003、A-CMP-004、A-CMP-005 | A-AC-011 |
| REQ-010 | （未涵蓋） |  |  |  |

| 決策 | 內容 | 理由 | 替代方案 | 需求 |
|---|---|---|---|---|
| A-DEC-001 | 嚴格執行完全離線運作設計，不依賴外部 API 或雲端服務進行核心邏輯處理。 | 符合 CON-005 硬限制，確保在無網路環境下仍能遵守安全規範並提供完整功能。 | 混合模式：核心離線，但嘗試連線同步；完全離線但依賴預載入的大量規則集 | CON-005 |
| A-DEC-002 | 採用本地區塊鏈或類似不可變結構儲存批次紀錄，而非傳統關聯式資料庫。 | 滿足 REQ-005 與 CON-006 對於資料不可竄改及長期保存的需求，確保公會品管員可信任匯出檔案。 | 使用簽署過的 PDF 靜態檔案；依賴外部區塊鏈節點 | REQ-005、CON-006 |
| A-DEC-003 | 放棄手機 App 開發，專注於機台 10 吋觸控面板優化。 | 符合 CON-003 限制，並解決 ISS-001 中關於遠端監控與 MVP 平台衝突的問題（選擇不實現）。 | 僅開發簡易 Web 視圖供遠端查看；同時開發手機 App | CON-003 |
| A-DEC-004 | 視覺化介面採用「多色光條與圖示」系統，避免複雜文字描述。 | 針對 USR-002 (學徒) 的需求，確保經驗淺者能在 30 分鐘內掌握關鍵訊息（GOAL-004）。 | 傳統圖表與數字顯示；語音輔助 | GOAL-004 |

## 待確認與決策項目

- 待決議題 ISS-001：手機遠端監控：訪談需求與 MVP 平台限制衝突，需決策
- 待決議題 ISS-002：保固 1 年或 2 年
- 待決議題 ISS-003：原料包是否開放第三方供應商
- 待決議題 ISS-004：不合格成品要銷毀還是降級為次級藥水
- 矛盾 REQ-010：可用手機遠端查看釀造狀態
- 方案 A 的成本／工期為 INFERRED，需補資料確認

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
 "generated_at": "2026-12-20T16:05:46+08:00",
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
   "proposal_id": "A",
   "version": 1,
   "strategy": {
    "key": "A",
    "name": "離線智慧儀表板",
    "strategy": "將系統核心設計為完全離線運作的獨立硬體，透過機台內建的高解析度觸控介面提供直覺式的視覺化監控。所有安全邏輯與配方驗證均在本地即時處理，確保在無網路環境下仍能嚴格遵守《艾爾瓦煉金器具安全規範》。\n\n策略重心在於將複雜的數據轉化為簡單的多色光條與圖示，讓經驗淺的學徒也能在 30 分鐘內掌握熟成階段的微小溫差變化，同時透過強制性的本地加密儲存機制來滿足批次紀錄不可竄改的需求。",
    "rationale": "此方向直接回應 CON-005 (完全離線運作) 與 GOAL-001 (減少顧火時間)，並解決 ISS-001 (手機遠端監控與平台限制的衝突)。它符合 USR-003 (老闆) 對可靠數據的需求，同時滿足 FND-002 (熟成階段溫差敏感)。\n\n需求對應：REQ-003, REQ-005, CON-004, GOAL-001, GOAL-003",
    "tradeoffs": [
     "無法即時將數據推送到老闆的手機 (CONFLICT: 違反 CON-003 與 ISS-001 決策，但符合 MVP 限制)",
     "初期硬體成本較高 (因需內建高算力離線處理晶片)，可能壓縮其他預算空間"
    ],
    "differentiators": [
     "系統架構：採用邊緣運算 (Edge Computing) 架構，所有關鍵決策在機台本地完成，不依賴雲端。",
     "介面結構：全螢幕視覺化儀表板，以動態溫度曲線圖與魔力濃度光條取代傳統數值列表。",
     "資料處理：批次紀錄採用本地區塊鏈技術 (Local Blockchain) 確保不可竄改，無需伺服器驗證"
    ],
    "best_for": "適用於網路環境不穩定、對資安要求極高或工坊位於偏遠地區的場景。適合重視「絕對控制權」與「數據自主性」的老闆。"
   },
   "core": {
    "overview": "方案 A「離線智慧儀表板」採用邊緣運算架構，將系統核心設計為不依賴網路的獨立硬體，透過機台內建的高解析度觸控介面提供直覺式的視覺化監控。所有安全邏輯與配方驗證均在本地即時處理，確保在無網路環境下仍能嚴格遵守《艾爾瓦煉金器具安全規範》並解決遠端監控衝突。複雜的數據被轉化為簡單的多色光條與圖示，讓經驗淺的學徒也能在 30 分鐘內掌握熟成階段的微小溫差變化。批次紀錄採用本地加密儲存機制確保不可竄改，滿足老闆對可靠數據及品管員抽查的需求。",
    "goals": [
     "將單鍋人工看顧時間從 6～8 小時降至 30 分鐘以內（GOAL-001）。",
     "將報廢率從約 18% 降至 5% 以下（GOAL-002）。",
     "確保每一批的原料、溫度曲線與檢測結果皆可追溯且不可竄改（GOAL-003）。",
     "讓經驗淺的學徒也能穩定釀出合格品（GOAL-004）。",
     "實現完全離線運作，不依賴雲端或網路連線（CON-005）。"
    ],
    "target_users": [
     "工坊煉金師：主要操作者，懂配方，想減少顧火時間（USR-001）。",
     "煉金學徒：經驗淺，需要步驟提示與具體的錯誤說明（USR-002）。",
     "工坊老闆：關心產量、報廢率與原料成本（USR-003）。",
     "公會品管員：抽查批次紀錄，只需要可靠的匯出（USR-004）。"
    ],
    "features": [
     {
      "id": "A-FR-001",
      "title": "全螢幕離線智慧儀表板",
      "description": "取代傳統數值列表，以動態溫度曲線圖、魔力濃度光條及液面高度圖示呈現即時狀態。提供直覺式的視覺化監控，讓使用者一眼掌握熟成階段的微小變化與異常狀況。",
      "req_ids": [
       "REQ-006"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "PROPOSED"
     },
     {
      "id": "A-FR-002",
      "title": "本地化配方與流程自動化引擎",
      "description": "機台內建邊緣運算核心，讀取預載的配方檔案。自動控制加熱、投料（機械手或閥門）、攪拌與熟成流程。所有決策邏輯均在本地執行，無需網路驗證。",
      "req_ids": [
       "REQ-001"
      ],
      "priority": "must",
      "kind": "background",
      "status": "CONFIRMED"
     },
     {
      "id": "A-FR-003",
      "title": "實體原料辨識與防呆機制",
      "description": "透過機台內建讀取器辨識「原料包」的種類與效期。若不符配方或過期，系統拒絕啟動並顯示警示。此功能完全依賴本地資料庫比对，無需聯網查驗。",
      "req_ids": [
       "REQ-002"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "A-FR-004",
      "title": "即時安全監測與自動應變系統",
      "description": "持續監測溫度、魔力濃度與液面高度。一旦偵測到異常（如過熱或魔力外洩），立即執行降溫、停機並發出警示。此邏輯包含在本地安全規範中，不依賴雲端指令。",
      "req_ids": [
       "REQ-003"
      ],
      "priority": "must",
      "kind": "background",
      "status": "CONFIRMED"
     },
     {
      "id": "A-FR-005",
      "title": "本地區塊鏈批次紀錄生成器",
      "description": "每批完成後自動生成包含配方、原料、溫度曲線、檢測結果與操作者紀錄的批次檔案。資料採用本地區塊鏈技術（或等效的防篡改結構）儲存，確保不可竄改，並提供一鍵匯出功能給品管員。",
      "req_ids": [
       "REQ-005"
      ],
      "priority": "must",
      "kind": "background",
      "status": "CONFIRMED"
     },
     {
      "id": "A-FR-006",
      "title": "自動品質檢測與分流控制",
      "description": "批次完成後啟動內部檢測程序。合格品自動導向裝瓶流程，不合格品則隔離至特定區域並記錄原因。此過程完全在機台本地判斷，無需外部伺服器驗證。",
      "req_ids": [
       "REQ-004"
      ],
      "priority": "must",
      "kind": "background",
      "status": "CONFIRMED"
     },
     {
      "id": "A-FR-007",
      "title": "步驟引導與緊急控制介面",
      "description": "顯示目前步驟、剩餘時間與即時數值。提供暫停、手動介入與緊急停止按鈕，並針對學徒顯示直觀的錯誤說明圖示。此介面完全離線運作。",
      "req_ids": [
       "REQ-006"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "A-FR-008",
      "title": "本地庫存統計與報表生成器",
      "description": "針對老闆需求，在離線模式下預先計算補貨量並在介面中以簡潔的庫存圖示呈現。提供產量、報廢率與原料用量統計的功能，供匯出或螢幕展示使用。",
      "req_ids": [
       "REQ-008"
      ],
      "priority": "should",
      "kind": "ui",
      "status": "INFERRED"
     },
     {
      "id": "A-FR-009",
      "title": "原料庫存不足警示",
      "description": "當本地資料庫顯示特定原料包數量低於閾值時，在儀表板上顯示補貨提醒圖示。此功能不依賴雲端即時數據串流。",
      "req_ids": [
       "REQ-009"
      ],
      "priority": "should",
      "kind": "ui",
      "status": "INFERRED"
     }
    ],
    "acceptance": [
     {
      "id": "A-AC-001",
      "feature_id": "A-FR-001",
      "given": "系統啟動且無網路連線時，",
      "when": "進入主畫面，",
      "then": "必須顯示動態溫度曲線圖與魔力濃度光條，且所有數值更新延遲不得超過 500ms。"
     },
     {
      "id": "A-AC-002",
      "feature_id": "A-FR-001",
      "given": "熟成階段發生微小溫差變化（例如 +/- 0.5 度），",
      "when": "觀察儀表板，",
      "then": "光條顏色與曲線斜率必須即時反映變化，且圖示不得出現誤導性跳動。"
     },
     {
      "id": "A-AC-003",
      "feature_id": "A-FR-002",
      "given": "使用者選擇配方並開始流程，",
      "when": "機器執行加熱、投料、攪拌與熟成步驟時，",
      "then": "所有動作必須由本地邏輯控制完成，且不得嘗試連接外部網路。"
     },
     {
      "id": "A-AC-004",
      "feature_id": "A-FR-003",
      "given": "放入效期不符或種類錯誤的原料包，",
      "when": "系統進行辨識時，",
      "then": "機器必須拒絕啟動加熱程序，並在螢幕顯示明確的錯誤原因（如「原料過期」）。"
     },
     {
      "id": "A-AC-005",
      "feature_id": "A-FR-004",
      "given": "偵測到溫度超過安全閾值或魔力濃度異常，",
      "when": "系統執行自動應變時，",
      "then": "必須在 1 秒內執行降溫與停機動作，並發出警示。"
     },
     {
      "id": "A-AC-006",
      "feature_id": "A-FR-005",
      "given": "批次流程結束且檢測完成後，",
      "when": "系統生成批次紀錄時，",
      "then": "必須產生包含完整數據的加密檔案，且該檔案在本地儲存期間不得被未經授權修改。"
     },
     {
      "id": "A-AC-007",
      "feature_id": "A-FR-006",
      "given": "自動檢測結果判定為不合格，",
      "when": "系統執行分流控制時，",
      "then": "必須將成品導向隔離區域並顯示隔離原因，不得進入裝瓶流程。"
     },
     {
      "id": "A-AC-008",
      "feature_id": "A-FR-007",
      "given": "使用者按下緊急停止鍵或觸控暫停按鈕，",
      "when": "系統執行中斷時，",
      "then": "必須立即暫停當前動作並顯示目前步驟與剩餘時間。"
     },
     {
      "id": "A-AC-009",
      "feature_id": "A-FR-007",
      "given": "學徒操作者觀察螢幕，",
      "when": "出現異常警示時，",
      "then": "必須提供直觀的圖示與簡單文字說明（如「請將溫度降至 X 度」），而非複雜的技術代碼。"
     },
     {
      "id": "A-AC-010",
      "feature_id": "A-FR-008",
      "given": "流程結束後，",
      "when": "查看產量統計畫面，",
      "then": "必須顯示當期批次的產量、報廢率與原料用量圖表。"
     },
     {
      "id": "A-AC-011",
      "feature_id": "A-FR-009",
      "given": "特定原料包庫存低於設定閾值，",
      "when": "查看庫存畫面時，",
      "then": "必須顯示補貨提醒圖示。"
     }
    ],
    "nfrs": [
     {
      "id": "A-NFR-001",
      "category": "Performance",
      "scenario": "離線模式下即時數據更新",
      "metric": "感測器讀取到螢幕顯示的延遲時間",
      "target": "< 500ms (PROPOSED)",
      "verification": "使用外部時鐘同步測試，記錄最大延遲值。",
      "status": "INFERRED"
     },
     {
      "id": "A-NFR-002",
      "category": "Reliability",
      "scenario": "完全離線運作期間",
      "metric": "系統連續無故障運行時間 (MTBF)",
      "target": "> 720 小時 (UNKNOWN)",
      "verification": "壓力測試模擬斷網環境。",
      "status": "INFERRED"
     },
     {
      "id": "A-NFR-003",
      "category": "Security",
      "scenario": "批次紀錄儲存期間",
      "metric": "資料防篡改能力",
      "target": "符合本地區塊鏈或等效哈希鏈標準 (CONFIRMED)",
      "verification": "驗證批次檔案的數位簽章與完整性檢查。",
      "status": "CONFIRMED"
     },
     {
      "id": "A-NFR-004",
      "category": "Usability",
      "scenario": "學徒首次操作熟成階段",
      "metric": "掌握熟成階段微小溫差變化的學習時間",
      "target": "< 30 分鐘 (CONFIRMED)",
      "verification": "使用者測試記錄平均學習時長。",
      "status": "CONFIRMED"
     },
     {
      "id": "A-NFR-005",
      "category": "Storage",
      "scenario": "本地儲存批次紀錄",
      "metric": "單一機台可儲存的批次數量 (3 年)",
      "target": "未知，需依硬體規格估算 (UNKNOWN)",
      "verification": "檢視硬碟容量與資料壓縮率。",
      "status": "UNKNOWN"
     },
     {
      "id": "A-NFR-006",
      "category": "Latency",
      "scenario": "安全邏輯判斷與執行",
      "metric": "從偵測異常到啟動應變動作的時間",
      "target": "< 100ms (PROPOSED)",
      "verification": "透過模擬故障注入測試延遲。",
      "status": "INFERRED"
     }
    ],
    "modules": [
     {
      "id": "A-MOD-001",
      "name": "邊緣運算核心模組",
      "responsibility": "處理所有安全邏輯、配方驗證與流程控制，確保離線運作。",
      "feature_ids": [
       "A-FR-002",
       "A-FR-004",
       "A-FR-006"
      ]
     },
     {
      "id": "A-MOD-002",
      "name": "視覺化儀表板模組",
      "responsibility": "負責所有 UI 渲染、數據可視化與使用者互動。",
      "feature_ids": [
       "A-FR-001",
       "A-FR-003",
       "A-FR-007",
       "A-FR-008",
       "A-FR-009"
      ]
     },
     {
      "id": "A-MOD-003",
      "name": "批次紀錄管理模組",
      "responsibility": "負責生成、加密儲存與匯出不可竄改的批次紀錄。",
      "feature_ids": [
       "A-FR-005"
      ]
     }
    ],
    "roadmap": [
     {
      "order": 1,
      "name": "硬體打樣與核心架構建置",
      "feature_ids": [
       "A-FR-002",
       "A-FR-004",
       "A-FR-005"
      ],
      "goal": "完成邊緣運算核心開發，確保離線安全邏輯運作。"
     },
     {
      "order": 2,
      "name": "UI/UX 視覺化介面開發",
      "feature_ids": [
       "A-FR-001",
       "A-FR-003",
       "A-FR-007"
      ],
      "goal": "完成全螢幕儀表板、原料辨識顯示與緊急控制介面。"
     },
     {
      "order": 3,
      "name": "庫存統計與報表功能開發",
      "feature_ids": [
       "A-FR-008",
       "A-FR-009"
      ],
      "goal": "完成老闆視角的庫存圖示與生產統計。"
     },
     {
      "order": 4,
      "name": "整合測試與離線壓力測試",
      "feature_ids": [
       "ALL"
      ],
      "goal": "驗證所有模組在完全斷網環境下的穩定性與安全性。"
     }
    ],
    "out_of_scope": [
     "手機 App 開發（CON-003 限制，ISS-001 決策結果）",
     "雲端資料庫存取或即時串流（CON-005 限制）",
     "原料種植、採集管理（FBD-003 禁止功能）",
     "成品對外販售或線上商店（FBD-002 禁止功能）",
     "自動診斷疾病或推薦用藥（FBD-001 禁止功能）"
    ],
    "constraint_compliance": [
     {
      "constraint_id": "CON-001",
      "approach": "預算規劃將涵蓋硬體打樣與本地區塊鏈軟體開發，嚴格控制在 1,200 萬艾爾瓦幣以內。"
     },
     {
      "constraint_id": "CON-002",
      "approach": "採用成熟的邊緣運算架構與預載配方技術，預計在 14 個月內完成可量產機型。"
     },
     {
      "constraint_id": "CON-003",
      "approach": "專注於機台 10 吋觸控面板介面開發，不投入資源於手機 App 生態。"
     },
     {
      "constraint_id": "CON-004",
      "approach": "所有安全邏輯（過熱斷電、魔力外洩偵測）均編寫於本地固件中，符合《艾爾瓦煉金器具安全規範》。"
     },
     {
      "constraint_id": "CON-005",
      "approach": "系統設計為完全離線運作，資料同步延遲至後續進行，不依賴網路連線。"
     },
     {
      "constraint_id": "CON-006",
      "approach": "批次紀錄採用本地加密儲存（含區塊鏈技術），確保保存期間不可竄改，滿足 3 年保存要求。"
     }
    ]
   },
   "ux": {
    "screens": [
     {
      "id": "A-UI-001",
      "name": "主儀表板 (Dashboard)",
      "purpose": "顯示即時熟成狀態、安全指標與庫存總覽，為學徒提供直覺的視覺化監控。",
      "feature_ids": [
       "A-FR-001",
       "A-FR-008",
       "A-FR-009"
      ],
      "component_ids": [
       "A-CMP-001",
       "A-CMP-002",
       "A-CMP-003",
       "A-CMP-004",
       "A-CMP-005"
      ],
      "layout": [
       {
        "name": "頂部狀態列",
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 1,
        "component_ids": [
         "A-CMP-001"
        ],
        "note": "顯示離線狀態、系統時間、緊急按鈕"
       },
       {
        "name": "主要熟成視覺化區",
        "x": 0,
        "y": 1,
        "w": 8,
        "h": 5,
        "component_ids": [
         "A-CMP-002"
        ],
        "note": "多色光條顯示當前溫差變化與熟成進度"
       },
       {
        "name": "安全監測面板",
        "x": 8,
        "y": 1,
        "w": 4,
        "h": 5,
        "component_ids": [
         "A-CMP-003"
        ],
        "note": "顯示安全規範合規性與警報狀態"
       },
       {
        "name": "庫存總覽",
        "x": 0,
        "y": 6,
        "w": 12,
        "h": 5,
        "component_ids": [
         "A-CMP-004",
         "A-CMP-005"
        ],
        "note": "左側主要原料，右側庫存不足警示"
       }
      ],
      "states": {
       "default": "顯示所有儀表板數據，光條正常運作，安全指標綠色。",
       "loading": "系統啟動時顯示載入動畫，僅顯示離線徽章與歡迎訊息。",
       "empty": "無批次運行時，中央區域顯示「待命」圖示與操作指引。",
       "error": "檢測到硬體故障或數據異常時，介面轉為紅色警示模式，並重疊緊急控制按鈕。",
       "success": "批次完成時，熟成區光條變為金色並顯示「完成」徽章。"
      },
      "viewport": "desktop 1440x900"
     },
     {
      "id": "A-UI-002",
      "name": "步驟引導與緊急控制 (Guidance & Emergency)",
      "purpose": "提供強制性的操作引導、原料辨識確認及緊急停機功能。",
      "feature_ids": [
       "A-FR-001",
       "A-FR-003",
       "A-FR-004",
       "A-FR-007"
      ],
      "component_ids": [
       "A-CMP-006",
       "A-CMP-007",
       "A-CMP-008",
       "A-CMP-009"
      ],
      "layout": [
       {
        "name": "步驟進度列",
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 1,
        "component_ids": [
         "A-CMP-006"
        ],
        "note": "顯示當前步驟與剩餘步驟"
       },
       {
        "name": "原料辨識確認區",
        "x": 0,
        "y": 1,
        "w": 6,
        "h": 4,
        "component_ids": [
         "A-CMP-007"
        ],
        "note": "實體辨識結果與防呆檢查圖示"
       },
       {
        "name": "操作引導圖示",
        "x": 6,
        "y": 1,
        "w": 6,
        "h": 4,
        "component_ids": [
         "A-CMP-008"
        ],
        "note": "動態圖示指導下一步動作"
       },
       {
        "name": "緊急控制浮層",
        "x": 0,
        "y": 5,
        "w": 12,
        "h": 1,
        "component_ids": [
         "A-CMP-009"
        ],
        "note": "常態隱藏，觸發時顯示大尺寸緊急按鈕"
       }
      ],
      "states": {
       "default": "顯示當前步驟指示與原料辨識狀態。",
       "loading": "辨識中顯示掃描動畫。",
       "empty": "無新指引時顯示「等待下一步」提示。",
       "error": "防呆機制觸發時，原料區變紅並禁止下一步操作。",
       "success": "步驟完成後顯示確認圖示。"
      },
      "viewport": "desktop 1440x900"
     },
     {
      "id": "A-UI-003",
      "name": "庫存報表與歷史紀錄 (Inventory & Logs)",
      "purpose": "提供離線庫存統計、批次紀錄生成視圖及詳細報表。",
      "feature_ids": [
       "A-FR-001",
       "A-FR-005",
       "A-FR-008"
      ],
      "component_ids": [
       "A-CMP-010",
       "A-CMP-011",
       "A-CMP-012"
      ],
      "layout": [
       {
        "name": "報表篩選器",
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 1,
        "component_ids": [
         "A-CMP-010"
        ],
        "note": "批次編號、時間範圍選擇"
       },
       {
        "name": "庫存統計表格",
        "x": 0,
        "y": 1,
        "w": 6,
        "h": 5,
        "component_ids": [
         "A-CMP-011"
        ],
        "note": "原料清單與剩餘數量"
       },
       {
        "name": "區塊鏈批次紀錄",
        "x": 6,
        "y": 1,
        "w": 6,
        "h": 5,
        "component_ids": [
         "A-CMP-012"
        ],
        "note": "不可編輯的哈希值與簽章顯示"
       }
      ],
      "states": {
       "default": "顯示最新批次數據與庫存表格。",
       "loading": "讀取本地區塊鏈資料庫時顯示進度。",
       "empty": "無新紀錄時顯示「系統已清空」提示（符合離線重置邏輯）。",
       "error": "資料讀取失敗時顯示錯誤訊息與重試按鈕。",
       "success": "報表導出完成後顯示成功提示。"
      },
      "viewport": "desktop 1440x900"
     }
    ],
    "components": [
     {
      "id": "A-CMP-001",
      "name": "系統狀態列",
      "type": "bar",
      "description": "顯示離線連接狀態、系統時間及緊急呼叫按鈕。",
      "states": [
       "default",
       "error"
      ],
      "interactions": [
       "click emergency_button -> trigger Emergency Flow"
      ],
      "tokens": [
       "color-status-offline",
       "font-display-large"
      ]
     },
     {
      "id": "A-CMP-002",
      "name": "熟成視覺化光條 (Thermal Bars)",
      "type": "visualizer",
      "description": "將溫度數據轉化為多色垂直光條，直觀顯示溫差變化。",
      "states": [
       "default",
       "error",
       "success"
      ],
      "interactions": [
       "hover -> show tooltip with exact temperature"
      ],
      "tokens": [
       "color-temp-normal",
       "color-temp-critical",
       "font-data-medium"
      ]
     },
     {
      "id": "A-CMP-003",
      "name": "安全監測儀表",
      "type": "gauge",
      "description": "顯示《艾爾瓦煉金器具安全規範》合規度與警報狀態。",
      "states": [
       "default",
       "error"
      ],
      "interactions": [],
      "tokens": [
       "color-safe-green",
       "color-warning-yellow",
       "font-status-bold"
      ]
     },
     {
      "id": "A-CMP-004",
      "name": "主要原料庫存表",
      "type": "table",
      "description": "顯示主要熟成原料的當前存量與配方需求。",
      "states": [
       "default"
      ],
      "interactions": [
       "click row -> filter inventory view"
      ],
      "tokens": [
       "font-table-normal",
       "color-border-light"
      ]
     },
     {
      "id": "A-CMP-005",
      "name": "庫存不足警示區",
      "type": "alert-card",
      "description": "高亮顯示原料不足項目，並提供補充指引。",
      "states": [
       "default",
       "error"
      ],
      "interactions": [],
      "tokens": [
       "color-alert-red",
       "font-alert-bold"
      ]
     },
     {
      "id": "A-CMP-006",
      "name": "步驟進度指示器",
      "type": "stepper",
      "description": "視覺化顯示當前操作步驟與剩餘步驟。",
      "states": [
       "default"
      ],
      "interactions": [],
      "tokens": [
       "color-step-active",
       "font-step-label"
      ]
     },
     {
      "id": "A-CMP-007",
      "name": "原料辨識確認視窗",
      "type": "modal-overlay",
      "description": "顯示實體辨識結果、防呆機制檢查圖示與操作許可權限。",
      "states": [
       "default",
       "error",
       "success"
      ],
      "interactions": [
       "confirm -> proceed to next step",
       "cancel -> abort current action"
      ],
      "tokens": [
       "color-verify-green",
       "font-verify-medium"
      ]
     },
     {
      "id": "A-CMP-008",
      "name": "動態操作引導圖示",
      "type": "icon-animated",
      "description": "根據當前步驟顯示對應的操作指引動畫（如攪拌、加熱）。",
      "states": [
       "default"
      ],
      "interactions": [],
      "tokens": [
       "color-guide-blue"
      ]
     },
     {
      "id": "A-CMP-009",
      "name": "緊急控制按鈕組",
      "type": "button-group",
      "description": "包含「緊急停止」、「強制冷卻」等關鍵安全按鈕。",
      "states": [
       "default",
       "active"
      ],
      "interactions": [
       "click -> trigger emergency stop sequence"
      ],
      "tokens": [
       "color-emergency-red",
       "font-button-large-bold"
      ]
     },
     {
      "id": "A-CMP-010",
      "name": "報表篩選器",
      "type": "filter-bar",
      "description": "允許選擇批次編號與時間範圍以過濾區塊鏈紀錄。",
      "states": [
       "default"
      ],
      "interactions": [
       "apply filter -> refresh data"
      ],
      "tokens": [
       "font-input-normal"
      ]
     },
     {
      "id": "A-CMP-011",
      "name": "庫存統計表格",
      "type": "data-table",
      "description": "詳細列出所有原料的庫存數量、單位與最後更新時間。",
      "states": [
       "default"
      ],
      "interactions": [],
      "tokens": [
       "font-table-normal"
      ]
     },
     {
      "id": "A-CMP-012",
      "name": "區塊鏈批次紀錄檢視器",
      "type": "readonly-view",
      "description": "顯示不可編輯的批次哈希值、簽章與生成時間戳。",
      "states": [
       "default"
      ],
      "interactions": [],
      "tokens": [
       "font-hash-mono"
      ]
     }
    ],
    "design_tokens": {
     "colors": {
      "color-status-offline": "#2C3E50",
      "color-temp-normal": "#27AE60",
      "color-temp-critical": "#E74C3C",
      "color-safe-green": "#27AE60",
      "color-warning-yellow": "#F1C40F",
      "color-alert-red": "#C0392B",
      "color-emergency-red": "#D32F2F",
      "color-guide-blue": "#3498DB",
      "color-verify-green": "#2ECC71",
      "color-background-offline": "#ECF0F1",
      "color-text-primary": "#2C3E50",
      "color-text-secondary": "#7F8C8D"
     },
     "typography": {
      "font-display-large": "Noto Sans TC, 24px, 700",
      "font-data-medium": "Noto Sans TC, 16px, 500",
      "font-status-bold": "Noto Sans TC, 18px, 600",
      "font-table-normal": "Noto Sans TC, 14px, 400",
      "font-alert-bold": "Noto Sans TC, 20px, 700",
      "font-step-label": "Noto Sans TC, 14px, 500",
      "font-verify-medium": "Noto Sans TC, 16px, 400",
      "font-hash-mono": "Consolas, 12px, 400",
      "font-input-normal": "Noto Sans TC, 14px, 300"
     },
     "spacing": {
      "space-unit-small": "8px",
      "space-unit-medium": "16px",
      "space-unit-large": "24px",
      "space-unit-xlarge": "48px"
     },
     "radius": {
      "radius-small": "4px",
      "radius-medium": "8px",
      "radius-large": "16px",
      "radius-full": "999px"
     },
     "shadow": {
      "shadow-sm": "0 1px 3px rgba(0,0,0,0.12)",
      "shadow-md": "0 4px 8px rgba(0,0,0,0.15)",
      "shadow-lg": "0 10px 20px rgba(0,0,0,0.19)"
     },
     "style_notes": "採用深色調背景 (#2C3E50) 搭配高對比度的螢光色塊（綠色、紅色、黃色）以模擬煉金實驗室的安全警示風格。外觀設計強調「離線感」，避免使用雲端連線圖示或淡化的網路連線狀態。所有動畫過渡需簡潔明快，確保在無網路延遲的環境下反應即時。字體選用清晰易讀的 Noto Sans TC 以支援繁體中文顯示。"
    },
    "flows": [
     {
      "id": "A-FLOW-001",
      "name": "批次啟動與熟成監控流程",
      "feature_ids": [
       "A-FR-001",
       "A-FR-002",
       "A-FR-003"
      ],
      "steps": [
       {
        "id": "A-FLOW-001-S1",
        "actor": "學徒",
        "action": "啟動系統並選擇新批次配方",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-001-S2"
        ]
       },
       {
        "id": "A-FLOW-001-S2",
        "actor": "系統 (A-FR-002)",
        "action": "載入本地化配方與自動化引擎，初始化儀表板數據",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-001-S3"
        ]
       },
       {
        "id": "A-FLOW-001-S3",
        "actor": "學徒",
        "action": "將實體原料放置於辨識區",
        "screen_id": "A-UI-002",
        "next": [
         "A-FLOW-001-S4"
        ]
       },
       {
        "id": "A-FLOW-001-S4",
        "actor": "系統 (A-FR-003)",
        "action": "執行實體原料辨識與防呆檢查，顯示 CMP-7 確認視窗",
        "screen_id": "A-UI-002",
        "next": [
         "A-FLOW-001-S5"
        ]
       },
       {
        "id": "A-FLOW-001-S5",
        "actor": "學徒",
        "action": "確認原料無誤並開始熟成程序",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-001-S6"
        ]
       },
       {
        "id": "A-FLOW-001-S6",
        "actor": "系統 (A-FR-004)",
        "action": "即時監測安全指標，更新 CMP-2 光條與 CMP-3 儀表",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-001-S7"
        ]
       },
       {
        "id": "A-FLOW-001-S7",
        "actor": "學徒",
        "action": "持續監控熟成進度，查看庫存狀態",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-001-S8"
        ]
       },
       {
        "id": "A-FLOW-001-S8",
        "actor": "系統 (A-FR-006)",
        "action": "若原料不足，觸發 CMP-5 警示並暫停流程",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-001-S9"
        ]
       },
       {
        "id": "A-FLOW-001-S9",
        "actor": "學徒",
        "action": "補充原料或確認批次完成",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-001-S10"
        ]
       },
       {
        "id": "A-FLOW-001-S10",
        "actor": "系統 (A-FR-005)",
        "action": "生成本地區塊鏈批次紀錄並顯示於 CMP-12",
        "screen_id": "A-UI-003",
        "next": []
       }
      ]
     },
     {
      "id": "A-FLOW-002",
      "name": "緊急應變流程",
      "feature_ids": [
       "A-FR-004",
       "A-FR-007"
      ],
      "steps": [
       {
        "id": "A-FLOW-002-S1",
        "actor": "系統 (A-FR-004)",
        "action": "檢測到異常溫度或壓力，觸發 CMP-9 緊急按鈕",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-002-S2"
        ]
       },
       {
        "id": "A-FLOW-002-S2",
        "actor": "學徒",
        "action": "點擊緊急停止按鈕",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-002-S3"
        ]
       },
       {
        "id": "A-FLOW-002-S3",
        "actor": "系統 (A-FR-002)",
        "action": "執行強制冷卻與安全邏輯，切換介面至錯誤狀態",
        "screen_id": "A-UI-001",
        "next": []
       }
      ]
     },
     {
      "id": "A-FLOW-003",
      "name": "庫存檢查與報表生成流程",
      "feature_ids": [
       "A-FR-008",
       "A-FR-009"
      ],
      "steps": [
       {
        "id": "A-FLOW-003-S1",
        "actor": "學徒",
        "action": "進入庫存檢視畫面",
        "screen_id": "A-UI-003",
        "next": [
         "A-FLOW-003-S2"
        ]
       },
       {
        "id": "A-FLOW-003-S2",
        "actor": "系統 (A-FR-008)",
        "action": "讀取本地庫存數據並生成報表",
        "screen_id": "A-UI-003",
        "next": [
         "A-FLOW-003-S3"
        ]
       },
       {
        "id": "A-FLOW-003-S3",
        "actor": "系統 (A-FR-009)",
        "action": "若庫存不足，高亮顯示 CMP-5 警示區",
        "screen_id": "A-UI-003",
        "next": [
         "A-FLOW-003-S4"
        ]
       },
       {
        "id": "A-FLOW-003-S4",
        "actor": "學徒",
        "action": "檢視區塊鏈紀錄與庫存細節",
        "screen_id": "A-UI-003",
        "next": []
       }
      ]
     }
    ]
   },
   "system": {
    "architecture": {
     "summary": "本系統設計為獨立運作的離線硬體，內建高解析度 10 吋觸控螢幕與工業級感測器。核心邏輯完全本地化，確保無網路下仍能執行安全規範與配方驗證。資料結構採用本地區塊鏈（或類似不可變存檔機制）以滿足 3 年保存與防竄改需求，並透過加密介介面與物理埠進行後續批次同步。",
     "components": [
      {
       "name": "OfflineCoreEngine",
       "responsibility": "處理配方驗證、安全邏輯（過熱斷電、魔力偵測）及自動化流程控制。",
       "technology": "Embedded Linux + Real-time Kernel (e.g., Yocto/Rust)",
       "status": "CONFIRMED"
      },
      {
       "name": "TouchInterfaceModule",
       "responsibility": "提供 10 吋觸控介面，顯示多色光條圖示、步驟引導與緊急控制按鈕。",
       "technology": "Embedded GUI Framework (e.g., Qt/QML)",
       "status": "CONFIRMED"
      },
      {
       "name": "LocalLedgerDB",
       "responsibility": "儲存不可竄改的批次紀錄，支援本地區塊生成與 3 年資料存檔。",
       "technology": "SQLite with Append-Only Storage / Local Blockchain Implementation",
       "status": "CONFIRMED"
      },
      {
       "name": "SensorFusionUnit",
       "responsibility": "整合溫度、魔力濃度、液面感測器數據，進行即時異常判斷。",
       "technology": "IoT Gateway + Edge Computing (Rust/C++)",
       "status": "CONFIRMED"
      },
      {
       "name": "VisualSimplifier",
       "responsibility": "將複雜數據轉化為直覺式光條與圖示，降低學徒學習門檻。",
       "technology": "Custom Rendering Engine",
       "status": "PROPOSED"
      },
      {
       "name": "SyncAgent",
       "responsibility": "在重新連線時處理批次紀錄同步至外部系統（若存在）。",
       "technology": "Encrypted File Transfer Protocol (SFTP/HTTPS)",
       "status": "PROPOSED"
      }
     ],
     "data_flows": [
      "感測器 (溫度/魔力/液面) → 本地安全引擎 → 即時決策 (正常/異常斷電): 本機即時處理",
      "使用者觸控輸入 → 介面模組 → 系統指令: 離線執行",
      "原料包 RFID/光學辨識 → 配方驗證引擎 → 啟動許可或拒絕: 本機驗證",
      "批次完成事件 → 本地區塊鏈生成器 → 不可變紀錄檔寫入: 本機處理",
      "網路斷開狀態 → 系統核心 → 維持全功能運作: 離線模式",
      "網路重連事件 → 同步代理 → 加密匯出批次紀錄至外部儲存: 可選後製"
     ]
    },
    "data_entities": [
     {
      "id": "A-DATA-001",
      "name": "BatchRecord",
      "description": "不可竄改的批次主檔，包含配方、原料、時間戳與檢測結果。",
      "fields": [
       {
        "name": "batch_id",
        "type": "UUID",
        "required": true,
        "description": "唯一批次識別碼"
       },
       {
        "name": "recipe_ref",
        "type": "String",
        "required": true,
        "description": "引用的配方 ID"
       },
       {
        "name": "start_time",
        "type": "Timestamp",
        "required": true,
        "description": "開始運作時間"
       },
       {
        "name": "end_time",
        "type": "Timestamp",
        "required": false,
        "description": "結束時間"
       },
       {
        "name": "temperature_curve",
        "type": "JSON_Array",
        "required": true,
        "description": "溫度隨時間變化記錄"
       },
       {
        "name": "mana_reading_avg",
        "type": "Float",
        "required": true,
        "description": "平均魔力濃度"
       },
       {
        "name": "quality_result",
        "type": "Enum (PASS/FAIL)",
        "required": true,
        "description": "品質判定結果"
       },
       {
        "name": "failure_reason",
        "type": "String",
        "required": false,
        "description": "不合格原因描述"
       }
      ],
      "feature_ids": [
       "A-FR-005",
       "REQ-003",
       "REQ-004",
       "REQ-005"
      ]
     },
     {
      "id": "A-DATA-002",
      "name": "IngredientPack",
      "description": "原料包資訊，包含批次、效期與辨識碼。",
      "fields": [
       {
        "name": "pack_id",
        "type": "String",
        "required": true,
        "description": "實體原料包上的獨特編號"
       },
       {
        "name": "ingredient_type",
        "type": "Enum",
        "required": true,
        "description": "原料種類"
       },
       {
        "name": "expiry_date",
        "type": "Date",
        "required": true,
        "description": "有效期限"
       },
       {
        "name": "batch_number",
        "type": "String",
        "required": true,
        "description": "製造批號"
       }
      ],
      "feature_ids": [
       "A-FR-003",
       "REQ-002"
      ]
     },
     {
      "id": "A-DATA-003",
      "name": "SystemState",
      "description": "系統即時狀態，用於介面顯示與緊急控制。",
      "fields": [
       {
        "name": "current_step",
        "type": "String",
        "required": true,
        "description": "當前步驟名稱"
       },
       {
        "name": "remaining_time",
        "type": "Duration",
        "required": true,
        "description": "剩餘時間"
       },
       {
        "name": "is_running",
        "type": "Boolean",
        "required": true,
        "description": "是否正在執行"
       },
       {
        "name": "alert_level",
        "type": "Enum (NORMAL/WARN/CRITICAL)",
        "required": true,
        "description": "警報等級"
       }
      ],
      "feature_ids": [
       "A-FR-007",
       "REQ-006"
      ]
     },
     {
      "id": "A-DATA-004",
      "name": "InventoryLog",
      "description": "庫存變動與警示紀錄。",
      "fields": [
       {
        "name": "ingredient_type",
        "type": "Enum",
        "required": true,
        "description": "原料種類"
       },
       {
        "name": "current_count",
        "type": "Integer",
        "required": true,
        "description": "目前庫存數量"
       },
       {
        "name": "threshold",
        "type": "Integer",
        "required": true,
        "description": "補貨閾值"
       }
      ],
      "feature_ids": [
       "A-FR-009",
       "REQ-009"
      ]
     }
    ],
    "tech_stack": [
     {
      "area": "Core OS & Runtime",
      "choice": "Embedded Linux (Yocto Project) with Rust Safety",
      "reason": "提供穩定性與記憶體安全，適合工業環境且支援離線運作。",
      "status": "PROPOSED"
     },
     {
      "area": "Frontend UI",
      "choice": "Qt/QML for Embedded Touchscreen",
      "reason": "成熟的高解析度觸控解決方案，支援多色圖示渲染與即時動畫。",
      "status": "CONFIRMED"
     },
     {
      "area": "Database & Ledger",
      "choice": "SQLite (Append-Only) + Local Cryptographic Hashing",
      "reason": "輕量且支援離線，結合加密雜湊實現不可竄改紀錄。",
      "status": "CONFIRMED"
     },
     {
      "area": "Hardware Interface",
      "choice": "Industrial I/O (Modbus/OPC-UA) + RFID Reader",
      "reason": "符合工業標準，可連接感測器與原料辨識器。",
      "status": "CONFIRMED"
     },
     {
      "area": "Security",
      "choice": "Local TPM Module + Encrypted Storage",
      "reason": "確保資料在離線狀態下仍受保護，防止物理存取竄改。",
      "status": "PROPOSED"
     }
    ],
    "risks": [
     {
      "id": "A-RISK-001",
      "description": "離線環境導致無法即時接收最新的安全規範更新或配方修正。",
      "likelihood": "medium",
      "impact": "high",
      "mitigation": "設計自動同步代理，當網路恢復時立即下載更新包並強制重新驗證；提供物理式緊急停止鍵作為最後防線。",
      "status": "PROPOSED"
     },
     {
      "id": "A-RISK-002",
      "description": "硬體故障導致無法辨識原料或錯誤執行配方。",
      "likelihood": "low",
      "impact": "critical",
      "mitigation": "多重感測器交叉驗證；設計強制性本地加密儲存機制，確保即使系統重啟也能恢復至最後安全狀態。",
      "status": "CONFIRMED"
     },
     {
      "id": "A-RISK-003",
      "description": "學徒誤觸緊急按鈕導致生產中斷或原料浪費。",
      "likelihood": "medium",
      "impact": "medium",
      "mitigation": "設計直覺式多色光條介面，將緊急按鈕置於明顯但需二次確認的位置；提供實體急停物理開關。",
      "status": "CONFIRMED"
     },
     {
      "id": "A-RISK-004",
      "description": "研發成本超支導致無法在 1200 萬預算內完成。",
      "likelihood": "medium",
      "impact": "high",
      "mitigation": "優先發展核心離線功能，延後非關鍵選配；嚴格監控硬體打樣成本。",
      "status": "PROPOSED"
     }
    ],
    "estimates": {
     "cost_range": "8,500,000 - 1,200,000 艾爾瓦幣",
     "duration_range": "10 - 14 個月",
     "team": "嵌入式軟體工程師 x2, 工業設計師 x1, 系統安全專家 x1, 測試工程師 x2",
     "basis": "基於現有共同規格 v1 與硬限制 CON-001 (預算) 及 CON-002 (工期) 推論。成本包含硬體打樣與軟體開發，未包含行銷與量產模具成本。",
     "status": "INFERRED"
    },
    "decisions": [
     {
      "id": "A-DEC-001",
      "decision": "嚴格執行完全離線運作設計，不依賴外部 API 或雲端服務進行核心邏輯處理。",
      "reason": "符合 CON-005 硬限制，確保在無網路環境下仍能遵守安全規範並提供完整功能。",
      "alternatives": [
       "混合模式：核心離線，但嘗試連線同步",
       "完全離線但依賴預載入的大量規則集"
      ],
      "req_ids": [
       "CON-005"
      ]
     },
     {
      "id": "A-DEC-002",
      "decision": "採用本地區塊鏈或類似不可變結構儲存批次紀錄，而非傳統關聯式資料庫。",
      "reason": "滿足 REQ-005 與 CON-006 對於資料不可竄改及長期保存的需求，確保公會品管員可信任匯出檔案。",
      "alternatives": [
       "使用簽署過的 PDF 靜態檔案",
       "依賴外部區塊鏈節點"
      ],
      "req_ids": [
       "REQ-005",
       "CON-006"
      ]
     },
     {
      "id": "A-DEC-003",
      "decision": "放棄手機 App 開發，專注於機台 10 吋觸控面板優化。",
      "reason": "符合 CON-003 限制，並解決 ISS-001 中關於遠端監控與 MVP 平台衝突的問題（選擇不實現）。",
      "alternatives": [
       "僅開發簡易 Web 視圖供遠端查看",
       "同時開發手機 App"
      ],
      "req_ids": [
       "CON-003"
      ]
     },
     {
      "id": "A-DEC-004",
      "decision": "視覺化介面採用「多色光條與圖示」系統，避免複雜文字描述。",
      "reason": "針對 USR-002 (學徒) 的需求，確保經驗淺者能在 30 分鐘內掌握關鍵訊息（GOAL-004）。",
      "alternatives": [
       "傳統圖表與數字顯示",
       "語音輔助"
      ],
      "req_ids": [
       "GOAL-004"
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
  "A": [
   {
    "req": "REQ-001",
    "fr": "A-FR-002",
    "ui": [],
    "cmp": [],
    "ac": [
     "A-AC-003"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-002",
    "fr": "A-FR-003",
    "ui": [
     "A-UI-002"
    ],
    "cmp": [
     "A-CMP-006",
     "A-CMP-007",
     "A-CMP-008",
     "A-CMP-009"
    ],
    "ac": [
     "A-AC-004"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-003",
    "fr": "A-FR-004",
    "ui": [
     "A-UI-002"
    ],
    "cmp": [
     "A-CMP-006",
     "A-CMP-007",
     "A-CMP-008",
     "A-CMP-009"
    ],
    "ac": [
     "A-AC-005"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-004",
    "fr": "A-FR-006",
    "ui": [],
    "cmp": [],
    "ac": [
     "A-AC-007"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-005",
    "fr": "A-FR-005",
    "ui": [
     "A-UI-003"
    ],
    "cmp": [
     "A-CMP-010",
     "A-CMP-011",
     "A-CMP-012"
    ],
    "ac": [
     "A-AC-006"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-006",
    "fr": "A-FR-001",
    "ui": [
     "A-UI-001",
     "A-UI-002",
     "A-UI-003"
    ],
    "cmp": [
     "A-CMP-001",
     "A-CMP-002",
     "A-CMP-003",
     "A-CMP-004",
     "A-CMP-005",
     "A-CMP-006",
     "A-CMP-007",
     "A-CMP-008",
     "A-CMP-009",
     "A-CMP-010",
     "A-CMP-011",
     "A-CMP-012"
    ],
    "ac": [
     "A-AC-001",
     "A-AC-002"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-006",
    "fr": "A-FR-007",
    "ui": [
     "A-UI-002"
    ],
    "cmp": [
     "A-CMP-006",
     "A-CMP-007",
     "A-CMP-008",
     "A-CMP-009"
    ],
    "ac": [
     "A-AC-008",
     "A-AC-009"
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
    "fr": "A-FR-008",
    "ui": [
     "A-UI-001",
     "A-UI-003"
    ],
    "cmp": [
     "A-CMP-001",
     "A-CMP-002",
     "A-CMP-003",
     "A-CMP-004",
     "A-CMP-005",
     "A-CMP-010",
     "A-CMP-011",
     "A-CMP-012"
    ],
    "ac": [
     "A-AC-010"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-009",
    "fr": "A-FR-009",
    "ui": [
     "A-UI-001"
    ],
    "cmp": [
     "A-CMP-001",
     "A-CMP-002",
     "A-CMP-003",
     "A-CMP-004",
     "A-CMP-005"
    ],
    "ac": [
     "A-AC-011"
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
  "方案 A 的成本／工期為 INFERRED，需補資料確認"
 ],
 "selection": null
}
```
<!-- canonical-spec:end -->
