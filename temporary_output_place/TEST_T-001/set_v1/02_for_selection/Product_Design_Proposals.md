# 產品設計預案｜P-TEST / T-001

> **文件狀態：測試產物（隔離測試，非正式結果）：已通過兩道管理審核，可供使用者審核與挑選**

> ⚠️ 本文件為隔離測試產物，內容、審核與選擇都不是正式結果。

## 文件資訊

| 項目 | 值 |
|---|---|
| 專案 | P-TEST |
| 任務 | T-001 |
| 研究版本 | R1 |
| 共同規格版本 | v1（6af990ce936dba36） |
| 方案組版本 | v1（5d8b92614732dae0） |
| LLM 模型 | qwen3.5:9b |
| 產生時間 | 2026-12-20T15:22:57+08:00 |

## 審核狀態

| 審核 | 狀態 | 審核者 | 分數 | 請求 ID | 時間 | 意見 |
|---|---|---|---|---|---|---|
| 第一道 | 通過 | 測試替身（非正式審核） | — | REV-555fbfad1b14 | 2026-12-20T15:12:52+08:00 | — |
| 第二道 | 通過 | 測試替身（非正式審核） | 92.0 | REV-0648d6446932 | 2026-12-20T15:22:57+08:00 | — |

## 共同規格摘要

**產品目標**

- GOAL-001 縮短研究到交付時間 ［CONFIRMED；SRC-001］

**目標使用者**

- USR-001 UX 研究員 ［CONFIRMED；SRC-001］

**需求**

| ID | 優先級 | 內容 | 狀態 | 來源 |
|---|---|---|---|---|
| REQ-001 | must | 研究員可匯入訪談逐字稿並標記片段 | CONFIRMED | SRC-001 |
| REQ-002 | must | PM 可核可改版方向與驗收條件 | CONFIRMED | SRC-001 |
| REQ-003 | should | 可匯出研究摘要 | INFERRED | SRC-001 |

**禁止功能**

- FBD-001 自動招募受訪者

**限制**

| ID | 類別 | 硬限制 | 內容 | 狀態 |
|---|---|---|---|---|
| CON-001 | legal | 是 | 只能處理已授權的錄音與逐字稿 | CONFIRMED |
| CON-002 | platform | 是 | 以網頁版為主 | CONFIRMED |

## 方案比較

| 面向 | 方案 A | 方案 B | 方案 C |
|---|---|---|---|
| 方案名稱 | 片段式協作編輯器 | 結構化檢索導向系統 | 靜態快照協作平台 |
| 核心策略 | 將核心流程聚焦於「逐字稿內嵌標記」，提供類似文檔編輯器的即時介面，讓研究員在閱讀原文時直接圈選並註解。PM 透過同一個視窗的「版本比較模式」進行核對與改版方向確認。 rationale：此設計嚴格對應 REQ-001 (must) 的標記需求與 CON-002 (platform) 的網頁限制，同時利用 SRC-001 中縮短時間的目標，將資料處理方式從「預先整理」改為「流式互動」。 tradeoffs：開發需投入前端即時渲染效能（CONFIRMED），且無法像後端批處理般支援超長檔案的自動摘要生成（UNKNOWN）。 differentiators：【介面】採用單頁應用 (SPA) 結構，文字與標記層疊顯示；【流程】研究員標記即為資料產出，無需額外匯出步驟；【架構】資料庫設計以「片段 (Segment)」為核心單元而非整篇文件。 best_for：適合訪談逐字稿較短（<10 頁）、需要即時團隊腦力激盪與快速定稿的情境。 | 將核心流程建立在「檢索與驗證」，要求研究員先匯入檔案並進行初步標記，系統提供關鍵字搜尋功能協助快速定位重點片段供 PM 核可。PM 的操作介面設計為「待辦事項清單」形式，逐一勾選通過條件。 rationale：此方案滿足 REQ-001 (must) 與 REQ-002 (must)，並回應 SRC-001 中縮短時間的目標，透過檢索效能提升審核速度。同時遵守 CON-001 (legal) 僅處理已授權檔案。 tradeoffs：犧牲了即時編輯的流暢感（INFERRED），需增加後端索引服務以支援搜尋（PROPOSED）；若使用者習慣快速瀏覽而非精確搜尋，可能降低效率（UNKNOWN）。 differentiators：【資料處理】引入倒排索引機制支援關鍵字檢索（PROPOSED）；【流程】採用「匯入 - 標記 - 檢索確認」的三階段流程（DIFFERENT FROM A）；【介面】採用列表式佈局，側重於待審核項目的管理。 best_for：適合訪談量較大、需要從大量資料中快速找出特定主題或矛盾點進行驗證的情境。 | 將核心流程設計為「版本控制導向」，研究員標記後系統自動生成時間戳記的「狀態快照」。PM 透過瀏覽不同時間點的快照來核可改版方向與驗收條件，而非即時同步編輯。 rationale：此方案滿足 REQ-001 (must) 與 REQ-002 (must)，並符合 SRC-001 縮短時間的目標（透過減少即時衝突解決成本）。嚴格遵守 CON-001 (legal) 與 FBD-001 (禁止自動招募)。 tradeoffs：犧牲了多人同時編輯的即時性（INFERRED），PM 核可時需比較歷史版本而非當前狀態（PROPOSED）；可能導致研究員需頻繁手動保存或重新整理頁面（UNKNOWN）。 differentiators：【架構】採用 Git-like 的版本控制機制管理標記狀態（DIFFERENT FROM A/B）；【流程】採用「標記 - 快照生成 - 版本比較」的非即時協作模式；【介面】提供時間軸視圖，讓使用者可回溯查看標記演變過程。 best_for：適合需要保留所有決策痕跡、團隊成員不在同一時段工作、或研究專案涉及複雜法規審計的情境。 |
| 最適合情境 | 適合訪談逐字稿較短（<10 頁）、需要即時團隊腦力激盪與快速定稿的情境。 | 適合訪談量較大、需要從大量資料中快速找出特定主題或矛盾點進行驗證的情境。 | 適合需要保留所有決策痕跡、團隊成員不在同一時段工作、或研究專案涉及複雜法規審計的情境。 |
| 主要取捨 | 開發需投入前端即時渲染效能（CONFIRMED）；無法像後端批處理般支援超長檔案的自動摘要生成（UNKNOWN） | 犧牲了即時編輯的流暢感（INFERRED）；需增加後端索引服務以支援搜尋（PROPOSED） | 犧牲了多人同時編輯的即時性（INFERRED）；PM 核可時需比較歷史版本而非當前狀態（PROPOSED） |
| 功能數（must） | 5（5） | 6（4） | 6（4） |
| 畫面數 | 1 | 4 | 4 |
| 使用者流程數 | 2 | 3 | 2 |
| 系統元件 | Frontend Rendering Engine、Segment Service API、Real-time Sync Gateway、Auth & Access Control Layer、Storage Backend | Web Client (Browser)、API Gateway、Search Index Service、Document Processing Service、Task Management Service、Reporting Engine | Web Client (React/Vue)、API Gateway、Text Processing Service、Version Control Service、Document Storage、Audit Log Service |
| 資料實體數 | 3 | 4 | 5 |
| 高風險數 | 1 | 2 | 1 |
| 成本估算 | UNKNOWN［UNKNOWN］ | UNKNOWN - 需視伺服器資源與開發人力而定，初期預估需建置 Search Cluster 與檔案儲存空間。［INFERRED］ | $80,000 - $150,000 USD (Initial Development)［INFERRED］ |
| 工期估算 | 8-12 weeks (INFERRED)［UNKNOWN］ | UNKNOWN - 預計 4-8 週（含搜尋引擎設定、索引邏輯開發與 API 整合）。［INFERRED］ | 4 - 6 Months［INFERRED］ |
| 獨有功能 | 即時標記與註解工具、標記狀態即時同步、片段 (Segment) 資料庫結構、版本比較視窗模式、逐字稿匯入與渲染 | 倒排索引關鍵字搜尋引擎、審核狀態追蹤與匯出報告、待辦事項清單式 PM 審核介面、檔案匯入與授權驗證管理、片段內容預覽視窗、片段標記與註解功能 | 時間軸快照視圖（Timeline View）、標記編輯器（靜態模式）、版本比較與差異視圖（Diff Viewer）、研究摘要匯出、逐字稿匯入與授權驗證、驗收條件設定與核可流程 |

差異度（0＝相同，1＝完全不同）：A-B：0.855、A-C：0.826、B-C：0.827

## 方案 A：片段式協作編輯器

- 方案版本：v1（generated）
- 核心策略：將核心流程聚焦於「逐字稿內嵌標記」，提供類似文檔編輯器的即時介面，讓研究員在閱讀原文時直接圈選並註解。PM 透過同一個視窗的「版本比較模式」進行核對與改版方向確認。
rationale：此設計嚴格對應 REQ-001 (must) 的標記需求與 CON-002 (platform) 的網頁限制，同時利用 SRC-001 中縮短時間的目標，將資料處理方式從「預先整理」改為「流式互動」。
tradeoffs：開發需投入前端即時渲染效能（CONFIRMED），且無法像後端批處理般支援超長檔案的自動摘要生成（UNKNOWN）。
differentiators：【介面】採用單頁應用 (SPA) 結構，文字與標記層疊顯示；【流程】研究員標記即為資料產出，無需額外匯出步驟；【架構】資料庫設計以「片段 (Segment)」為核心單元而非整篇文件。
best_for：適合訪談逐字稿較短（<10 頁）、需要即時團隊腦力激盪與快速定稿的情境。
- 設計理由：直接對應 REQ-001 (must) 的標記需求與 CON-002 (platform) 的網頁限制，同時利用 SRC-001 中縮短時間的目標，將資料處理方式從「預先整理」改為「流式互動」。
- 取捨：開發需投入前端即時渲染效能（CONFIRMED）；無法像後端批處理般支援超長檔案的自動摘要生成（UNKNOWN）
- 與其他方案的差異：介面：單頁應用 (SPA) 結構，文字與標記層疊顯示；流程：研究員標記即為資料產出，無需額外匯出步驟；架構：資料庫設計以「片段 (Segment)」為核心單元而非整篇文件
- 最適合：適合訪談逐字稿較短（<10 頁）、需要即時團隊腦力激盪與快速定稿的情境。

### A.1 產品概述

本方案「片段式協作編輯器」採用單頁應用 (SPA) 架構，將研究員的標記動作直接內嵌於逐字稿閱讀介面中，實現流式互動式資料產出。此設計讓研究員在閱讀原文時即可即時圈選並註解，同時提供版本比較模式供產品經理 (PM) 核對改版方向，確保符合縮短研究時程的目標。相較於其他方案，本方案捨棄了後端索引搜尋與靜態快照機制，專注於「文字與標記層疊顯示」的即時編輯體驗。

### A.2 開發目標

- 實現研究員在逐字稿內直接進行標記與註解的流式互動流程。
- 提供 PM 透過同一視窗即可進行的版本比較與改版方向確認功能。
- 確保系統僅處理已授權檔案並在純網頁環境下運作。

### A.3 目標使用者

- UX 研究員（負責訪談逐字稿的標記與註解）
- 產品經理 (PM)（負責核可改版方向與驗收條件）

### A.4 開發限制與遵守方式

| 限制 | 內容 | 類別 | 硬限制 | 本方案遵守方式 |
|---|---|---|---|---|
| CON-001 | 只能處理已授權的錄音與逐字稿 | legal | 是 | 系統設計僅允許上傳或連結「已授權」的錄音轉譯文件。在前端匯入與後端儲存時，強制要求檔案必須包含授權證明元資料（如簽署記錄或授權檔），否則拒絕處理。此設計嚴格遵守法律限制，不處理未經授權內容。 |
| CON-002 | 以網頁版為主 | platform | 是 | 本方案完全採用單頁應用 (SPA) 架構，所有介面與邏輯均透過網頁瀏覽器存取（HTTP/HTTPS），無需安裝原生應用程式或桌面軟體。系統依賴瀏覽器 API 進行渲染與互動，完全符合以網頁版為主之限制。 |

### A.5 術語

| 術語 | 英文 | 定義 |
|---|---|---|
| 逐字稿 | Transcript | 訪談文字紀錄 |

### A.6 需求對應

| 需求 | 優先級 | 內容 | 對應功能 |
|---|---|---|---|
| REQ-001 | must | 研究員可匯入訪談逐字稿並標記片段 | A-FR-001、A-FR-002、A-FR-004、A-FR-005 |
| REQ-002 | must | PM 可核可改版方向與驗收條件 | A-FR-003 |
| REQ-003 | should | 可匯出研究摘要 | — |

### A.7 功能

| ID | 功能 | 說明 | 需求 | 優先級 | 類型 | 狀態 |
|---|---|---|---|---|---|---|
| A-FR-001 | 逐字稿匯入與渲染 | 支援上傳或連結已授權的訪談逐字稿檔案，並以單頁應用方式即時渲染文字內容。 | REQ-001 | must | ui | CONFIRMED |
| A-FR-002 | 即時標記與註解工具 | 在渲染的逐字稿上提供高亮、圈選功能，允許研究員直接在文字層疊顯示標記並輸入註解內容。 | REQ-001 | must | ui | CONFIRMED |
| A-FR-003 | 版本比較視窗模式 | 提供專用的「版本比較模式」，讓 PM 在同一介面查看不同版本的標記狀態差異並確認改版方向。 | REQ-002 | must | ui | CONFIRMED |
| A-FR-004 | 片段 (Segment) 資料庫結構 | 後端以「片段」為核心儲存單元，而非整篇文件，以支援流式互動編輯與即時同步。 | REQ-001 | must | background | CONFIRMED |
| A-FR-005 | 標記狀態即時同步 | 研究員的標記動作即時更新至伺服器，確保團隊成員可看到最新進度（在網頁瀏覽器限制下）。 | REQ-001 | must | background | PROPOSED |

### A.8 非功能需求

| ID | 類別 | 場景 | 指標 | 目標 | 驗證方式 | 狀態 |
|---|---|---|---|---|---|---|
| A-NFR-001 | 效能 | 在逐字稿文字上覆蓋大量標記層時，介面渲染不卡頓。 | 頁面滾動延遲 (Scroll Latency) | < 16ms (60fps) 或 UNKNOWN (視瀏覽器效能而定) | 在標準 Chrome/Firefox/Safari 瀏覽器上進行壓力測試，觀察 FPS 是否穩定。 | PROPOSED |
| A-NFR-002 | 相容性 | 系統在主流網頁瀏覽器上運作。 | 瀏覽器支援度 | 支援最新兩個版本的 Chrome, Firefox, Safari, Edge | 在測試環境中於上述瀏覽器開啟應用程式，無功能異常。 | CONFIRMED |
| A-NFR-003 | 安全性 | 處理敏感的研究數據。 | 資料存取控制 | 僅允許透過身分驗證的授權用戶存取已上傳檔案 | 嘗試以未授權帳號存取檔案，系統應拒絕並顯示錯誤。 | CONFIRMED |
| A-NFR-004 | 效能限制 | 處理超長逐字稿（例如超過 10 頁）時的系統穩定性。 | 記憶體使用率與渲染速度 | 效能可能下降，需設定最大單頁渲染長度或採用無限滾動加載策略 (UNKNOWN) | 在極大檔案下測試系統是否當機或過度耗用資源。 | INFERRED |

### A.9 模組結構

| ID | 模組 | 職責 | 功能 |
|---|---|---|---|
| A-MOD-001 | 前端渲染引擎 (Frontend Renderer) | 負責逐字稿文字的即時渲染、標記層疊顯示與 UI 互動。 | A-FR-001、A-FR-002 |
| A-MOD-002 | 版本管理模組 (Version Manager) | 負責處理版本比較邏輯、改版方向確認與狀態同步。 | A-FR-003、A-FR-005 |
| A-MOD-003 | 資料儲存模組 (Segment Storage) | 負責以片段為單位的資料庫設計與存取。 | A-FR-004 |

### A.10 介面清單

| ID | 介面 | 用途 | 功能 | 元件 | 視窗 |
|---|---|---|---|---|---|
| A-UI-001 | 逐字稿載入與標記工作區 (Main Workspace) | 顯示逐字稿內容並允許研究員即時圈選與添加註解，支援版本比較視窗。 | A-FR-001、A-FR-002、A-FR-003 | A-CMP-001、A-CMP-002、A-CMP-003、A-CMP-004、A-CMP-005 | desktop 1440x900 |

### A.11 UI/UX 與線框圖

#### A-UI-001 逐字稿載入與標記工作區 (Main Workspace)

顯示逐字稿內容並允許研究員即時圈選與添加註解，支援版本比較視窗。

```text
+-----------------------------------------------------------------------+
|頂部導航列 [CMP-001]                                                   |
|                                                                       |
+-----------+-----------------------------------------------+-----------+
|左側工具列 |中央文本區 [CMP-003]                           |            
|           |                                               |            
|           |                                               +-----------+
|           |                                               |版本比較浮 |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               |           |
|           |                                               +-----------+
|           |                                               |            
|           |                                               |            
+-----------+-----------------------------------------------+-----------+
|底部狀態列 [CMP-005]                                                   |
|                                                                       |
+-----------------------------------------------------------------------+
```

操作狀態：

- **default**：逐字稿已載入，文字清晰可讀，標記工具列展開，版本比較視窗預設隱藏或顯示上一個版本差異。
- **loading**：頂部導航列與底部狀態列顯示旋轉 Loader，中央文本區顯示佔位符骨架屏（Skeleton），標記無法點擊。
- **empty**：若未匯入檔案，中央文本區顯示「請上傳逐字稿」提示圖示及說明文字，工具列置灰但可點擊選單。
- **error**：若發生渲染錯誤，底部狀態列出現紅色警示訊息，中央文本區顯示錯誤代碼與重新載入按鈕，標記狀態重置為未處理。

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
   "name": "頂部導航列",
   "x": 0,
   "y": 0,
   "w": 12,
   "h": 1,
   "component_ids": [
    "A-CMP-001"
   ],
   "note": "包含檔案匯入按鈕、使用者頭像、設定圖示。"
  },
  {
   "name": "左側工具列",
   "x": 0,
   "y": 1,
   "w": 2,
   "h": 11,
   "component_ids": [
    "A-CMP-002"
   ],
   "note": "包含標記類型選擇器（高亮、註解、待辦）、版本切換按鈕。"
  },
  {
   "name": "中央文本區",
   "x": 2,
   "y": 1,
   "w": 8,
   "h": 11,
   "component_ids": [
    "A-CMP-003"
   ],
   "note": "顯示逐字稿內文，文字上層疊標記層。"
  },
  {
   "name": "版本比較浮動視窗",
   "x": 10,
   "y": 2,
   "w": 3,
   "h": 9,
   "component_ids": [
    "A-CMP-004"
   ],
   "note": "PM 使用的版本比較模式，可選取不同版本的標記進行比對。"
  },
  {
   "name": "底部狀態列",
   "x": 0,
   "y": 12,
   "w": 12,
   "h": 1,
   "component_ids": [
    "A-CMP-005"
   ],
   "note": "顯示同步狀態、儲存指示器、片段數量統計。"
  }
 ]
}
```
</details>

#### 元件

| ID | 元件 | 類型 | 說明 | 狀態 | 互動 | Token |
|---|---|---|---|---|---|---|
| A-CMP-001 | 頂部導航列 (Top Navigation Bar) | ui | 包含檔案匯入按鈕、專案名稱、使用者頭像及系統設定入口。 | default、hover、disabled | 點擊匯入按鈕觸發檔案選擇器、點擊設定圖示展開設定選單、點擊使用者頭像切換帳號 | color_primary、color_text_secondary、font_body |
| A-CMP-002 | 標記工具列 (Annotation Toolbar) | ui | 提供選擇不同標記類型（高亮、註解框、待辦事項）的按鈕，以及版本切換控制。 | default、active、disabled | 點擊按鈕切換當前選中的標記模式、按住滑鼠在文本區拖曳以圈選並應用當前標記 | color_primary、color_accent、font_small |
| A-CMP-003 | 可編輯文本層 (Editable Text Layer) | ui | 核心顯示區域，以內嵌方式渲染逐字稿，支援滑鼠事件捕捉以進行標記繪製。 | default、editing、selected | 滑鼠移入文本區啟用標記工具、拖曳滑鼠圈選文字觸發標記預覽、點擊註解氣泡展開編輯器 | font_body、color_text_main、shadow_soft |
| A-CMP-004 | 版本比較浮動視窗 (Version Diff Overlay) | ui | PM 使用的特殊視窗，顯示不同時間點的標記差異，支援選擇性接受或拒絕變更。 | default、diff_view、conflict | 點擊「接受變更」將新標記合併至主文本層、點擊「拒絕變更」保留舊版本並關閉視窗、拖曳視窗調整位置或大小 | color_diff_added、color_diff_removed、font_small、radius_medium |
| A-CMP-005 | 狀態指示器列 (Status Indicator Bar) | ui | 顯示即時同步狀態、儲存成功/失敗訊息及當前片段統計。 | default、syncing、error、success | 點擊重試按鈕處理同步錯誤、點擊清除訊息關閉提示 | color_status_sync、color_status_error、font_small |

### A.12 外觀（Design Tokens）

採用極簡主義風格，強調文本的可讀性與標記的視覺層次。使用低飽和度的背景色減少閱讀疲勞，標記顏色（如高亮、註解）採用柔和但可辨別的色系，避免干擾原文。版本比較視窗採用半透明毛玻璃效果以區分主次資訊。

**色彩**

| Token | 值 |
|---|---|
| bg_primary | #FFFFFF |
| bg_surface_secondary | #F5F7FA |
| text_main | #1A202C |
| text_secondary | #718096 |
| primary_action | #3182CE |
| accent_highlight | #ED8936 |
| diff_added | #48BB78 |
| diff_removed | #F56565 |
| border_light | #E2E8F0 |

**字體**

| Token | 值 |
|---|---|
| font_body | Inter, -apple-system, BlinkMacSystemFont, sans-serif |
| font_heading | Inter Bold, sans-serif |
| size_base | 16px |
| size_small | 14px |

**間距**

| Token | 值 |
|---|---|
| unit | 8px |
| gap_small | 4px |
| gap_medium | 8px |
| gap_large | 16px |

**圓角**

| Token | 值 |
|---|---|
| small | 4px |
| medium | 8px |
| large | 12px |

**陰影**

| Token | 值 |
|---|---|
| soft | 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06) |

### A.13 使用者流程

#### A-FLOW-001 逐字稿標記與定稿流程 (Researcher Workflow)（功能：A-FR-001、A-FR-002）

```mermaid
flowchart TD
  A_FLOW_001_S1["研究員：點擊「匯入逐字稿」按鈕並上傳檔案<br/>A-UI-001"]
  A_FLOW_001_S2["系統：渲染逐字稿內容至中央文本區，顯示片段結構<br/>A-UI-001"]
  A_FLOW_001_S3["研究員：使用滑鼠拖曳圈選特定段落文字<br/>A-UI-001"]
  A_FLOW_001_S4["系統：彈出標記預覽浮層，研究員選擇標記類型（高亮/註解）並輸入內容<br/>A-UI-001"]
  A_FLOW_001_S5["系統：即時將標記繪製於文本區，並將資料寫入片段資料庫 (Segment DB)<br/>A-UI-001"]
  A_FLOW_001_S6["系統：觸發即時同步機制，更新底部狀態列為「已儲存」<br/>A-UI-001"]
  A_FLOW_001_S7["研究員：重複標記流程直至完成，或點擊匯出按鈕（若需）<br/>A-UI-001"]
  A_FLOW_001_S1 --> A_FLOW_001_S2
  A_FLOW_001_S2 --> A_FLOW_001_S3
  A_FLOW_001_S3 --> A_FLOW_001_S4
  A_FLOW_001_S4 --> A_FLOW_001_S5
  A_FLOW_001_S5 --> A_FLOW_001_S6
  A_FLOW_001_S6 --> A_FLOW_001_S7
```

1. 研究員：點擊「匯入逐字稿」按鈕並上傳檔案（A-UI-001）
2. 系統：渲染逐字稿內容至中央文本區，顯示片段結構（A-UI-001）
3. 研究員：使用滑鼠拖曳圈選特定段落文字（A-UI-001）
4. 系統：彈出標記預覽浮層，研究員選擇標記類型（高亮/註解）並輸入內容（A-UI-001）
5. 系統：即時將標記繪製於文本區，並將資料寫入片段資料庫 (Segment DB)（A-UI-001）
6. 系統：觸發即時同步機制，更新底部狀態列為「已儲存」（A-UI-001）
7. 研究員：重複標記流程直至完成，或點擊匯出按鈕（若需）（A-UI-001）

#### A-FLOW-002 版本比較與核對流程 (PM Review Workflow)（功能：A-FR-003）

```mermaid
flowchart TD
  A_FLOW_002_S1["專案經理 (PM)：點擊主視窗右上角的「版本比較」按鈕<br/>A-UI-001"]
  A_FLOW_002_S2["系統：調出 CMP-4 版本比較浮動視窗，載入不同時間點的標記數據並顯示差異<br/>A-UI-001"]
  A_FLOW_002_S3["PM：檢視差異列表，決定接受或拒絕特定標記變更<br/>A-UI-001"]
  A_FLOW_002_S4["PM：點擊「接受」將新標記合併至主文本層，或「拒絕」並關閉視窗<br/>A-UI-001"]
  A_FLOW_002_S5["系統：更新資料庫中的標記狀態，觸發同步機制<br/>A-UI-001"]
  A_FLOW_002_S1 --> A_FLOW_002_S2
  A_FLOW_002_S2 --> A_FLOW_002_S3
  A_FLOW_002_S3 --> A_FLOW_002_S4
  A_FLOW_002_S4 --> A_FLOW_002_S5
```

1. 專案經理 (PM)：點擊主視窗右上角的「版本比較」按鈕（A-UI-001）
2. 系統：調出 CMP-4 版本比較浮動視窗，載入不同時間點的標記數據並顯示差異（A-UI-001）
3. PM：檢視差異列表，決定接受或拒絕特定標記變更（A-UI-001）
4. PM：點擊「接受」將新標記合併至主文本層，或「拒絕」並關閉視窗（A-UI-001）
5. 系統：更新資料庫中的標記狀態，觸發同步機制（A-UI-001）

### A.14 系統與資料流

本架構採用單頁應用 (SPA) 結構，前端負責即時渲染逐字稿與標記層疊，後端提供片段化資料存取與版本比較服務。系統核心將整篇逐字稿拆解為「片段 (Segment)」單元儲存，以支援低延遲的即時編輯體驗，並透過 WebSocket 實現多人協作同步。

| 系統元件 | 職責 | 技術 | 狀態 |
|---|---|---|---|
| Frontend Rendering Engine | 負責逐字稿文字渲染、標記層疊顯示 (Layering)、以及版本比較視窗的 UI 切換邏輯。 | React + Monaco Editor / ContentEditable | PROPOSED |
| Segment Service API | 提供片段 (Segment) 的 CRUD 介面、版本差異比對 (Diff) 計算及標記狀態同步。 | RESTful API / GraphQL | PROPOSED |
| Real-time Sync Gateway | 處理多用戶間的標記即時同步與衝突解決 (CRDT 或 OT 邏輯)。 | WebSocket / Server-Sent Events | PROPOSED |
| Auth & Access Control Layer | 驗證使用者身分，嚴格過濾僅允許存取已授權的錄音與逐字稿資料。 | OAuth2 / JWT | CONFIRMED |
| Storage Backend | 儲存片段化資料、註解內容及版本歷史，支援高併發讀取。 | NoSQL (Document Store) | PROPOSED |

- 瀏覽器：上傳逐字稿檔案 → API Gateway：驗證權限 (CON-001) → 研究服務：解析並拆分為片段 (Segments)

### A.15 資料規格

**A-DATA-001 TranscriptSegment**：逐字稿的核心分割單元，包含原始文字、時間戳及相關標記。（功能：A-FR-001、A-FR-002、A-FR-004）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| segment_id | UUID | 是 | 片段唯一識別碼 |
| content | TEXT | 是 | 該片段的原始文字內容 |
| timestamp_start | DATETIME | 否 | 起始時間戳 |
| timestamp_end | DATETIME | 否 | 結束時間戳 |
| annotations | JSON_ARRAY | 否 | 附屬的註解與標記列表 (對應功能 A-FR-002) |
| version_hash | STRING | 是 | 版本控制哈希值，用於版本比較 (A-FR-003) |

**A-DATA-002 AnnotationRecord**：記錄在片段上的註解行為，包含標記者、內容及時間。（功能：A-FR-002、A-FR-005）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| annotation_id | UUID | 是 | 註解唯一識別碼 |
| segment_id | UUID | 是 | 關聯的片段 ID (DATA-1.segment_id) |
| author_id | STRING | 是 | 標記者使用者 ID |
| content | TEXT | 是 | 註解文字內容 |
| created_at | DATETIME | 是 | 建立時間 |

**A-DATA-003 VersionComparisonSnapshot**：用於 PM 核對改版方向的版本快照。（功能：A-FR-003）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| snapshot_id | UUID | 是 | 快照識別碼 |
| parent_segment_id | UUID | 是 | 原始片段 ID |
| diff_status | ENUM | 是 | 差異狀態 (Added/Modified/Deleted) |
| reviewer_notes | TEXT | 否 | PM 的核對註記 |

### A.16 初步技術

| 領域 | 選擇 | 理由 | 狀態 |
|---|---|---|---|
| Frontend Framework | React + TypeScript | 生態系成熟，適合構建複雜的 SPA 即時渲染與狀態管理 (A-UI-001)。 | PROPOSED |
| Database | MongoDB 或 CouchDB | 適合儲存非結構化的片段資料 (Segment) 與 JSON 格式的註解，且支援高併發讀取。 | PROPOSED |
| Real-time Communication | WebSocket (Socket.io or raw WS) | 滿足 A-FR-005 即時同步需求，降低延遲感。 | PROPOSED |
| Hosting/Platform | Web Browser (Client-side rendering) + Cloud Backend | 嚴格遵守 CON-002 網頁版限制，無需安裝桌面軟體。 | CONFIRMED |

### A.17 驗收標準

| ID | 功能 | Given | When | Then |
|---|---|---|---|---|
| A-AC-001 | A-FR-001 | 使用者上傳一個已授權的訪談逐字稿檔案。 | 系統完成檔案解析與渲染。 | 逐字稿文字正確顯示在單頁應用介面中，且無錯誤訊息。 |
| A-AC-002 | A-FR-002 | 使用者在已渲染的逐字稿上選取一段文字並執行標記動作。 | 系統處理該輸入。 | 該段文字被高亮顯示，且註解框即時出現在文字層之上，內容可編輯。 |
| A-AC-003 | A-FR-003 | PM 開啟版本比較模式並選擇兩個不同版本的標記片段。 | 系統執行比較演算法。 | 介面以視覺化方式（如側邊欄或高亮差異）顯示兩版本間的標記新增、刪除或修改內容，且 PM 可勾選確認改版方向。 |
| A-AC-004 | A-FR-004 | 系統儲存一個新的標記片段。 | 資料庫查詢該片段資料。 | 資料以「片段 (Segment)」為單位儲存，而非依附於整篇文件記錄。 |
| A-AC-005 | A-FR-005 | 使用者 A 完成標記動作。 | 系統透過 WebSocket 或 HTTP Long Polling 更新使用者 B 的畫面（在瀏覽器限制允許範圍內）。 | 使用者 B 的介面即時反映該標記變更，無需手動重新整理頁面。 |

### A.18 風險與可行性

| ID | 風險 | 可能性 | 影響 | 緩解 | 狀態 |
|---|---|---|---|---|---|
| A-RISK-001 | 超長逐字稿導致前端渲染效能下降或記憶體溢出 (UNKNOWN)。 | medium | high | 實施分頁載入、虛擬化列表 (Virtualization) 或限制單次加載片段數量。 | INFERRED |
| A-RISK-002 | 多人同時編輯同一片段產生衝突，無法即時解決 (UNKNOWN)。 | medium | medium | 採用 CRDT 算法或引入「最後寫者贏」(LWW) 策略，並提供手動合併介面。 | INFERRED |
| A-RISK-003 | 違反 CON-001 處理未授權錄音的風險 (CONFIRMED)。 | low | critical | 在 API Gateway 層強制驗證每個請求附帶的權限 Token，伺服器端拒絕所有未授權檔案。 | CONFIRMED |

- 成本估算：UNKNOWN［UNKNOWN］
- 工期估算：8-12 weeks (INFERRED)［UNKNOWN］
- 團隊：2 Frontend Engineers, 1 Backend Engineer, 1 QA (INFERRED)
- 估算依據：基於 SPA 架構與即時同步功能的複雜度估算，未包含具體人力成本數字。

### A.19 開發範圍及順序

| 順序 | 階段 | 目標 | 功能 |
|---|---|---|---|
| 1 | 核心編輯功能開發 | 建立基礎的逐字稿渲染與標記介面。 | A-FR-001、A-FR-002 |
| 2 | 版本比較與同步機制開發 | 實現 PM 核可流程與即時狀態更新。 | A-FR-003、A-FR-005 |
| 3 | 後端片段資料庫架構建置 | 確保資料結構符合片段化設計原則。 | A-FR-004 |

**範圍外**：自動生成文件摘要（因受平台限制與流式互動策略，無法進行後端批處理）；自動招募受訪者功能；關鍵字搜尋與倒排索引檢索功能；Git-like 靜態快照歷史回溯視圖

### A.20 追溯與設計依據

| REQ | FR | UI | CMP | AC |
|---|---|---|---|---|
| REQ-001 | A-FR-001 | A-UI-001 | A-CMP-001、A-CMP-002、A-CMP-003、A-CMP-004、A-CMP-005 | A-AC-001 |
| REQ-001 | A-FR-002 | A-UI-001 | A-CMP-001、A-CMP-002、A-CMP-003、A-CMP-004、A-CMP-005 | A-AC-002 |
| REQ-001 | A-FR-004 |  |  | A-AC-004 |
| REQ-001 | A-FR-005 |  |  | A-AC-005 |
| REQ-002 | A-FR-003 | A-UI-001 | A-CMP-001、A-CMP-002、A-CMP-003、A-CMP-004、A-CMP-005 | A-AC-003 |
| REQ-003 | （未涵蓋） |  |  |  |

| 決策 | 內容 | 理由 | 替代方案 | 需求 |
|---|---|---|---|---|
| A-DEC-001 | 採用「片段 (Segment)」而非整篇文件作為資料庫核心單元。 | 符合 REQ-001 的標記需求，並降低前端渲染負擔與版本比對複雜度；支援流式互動處理。 | 儲存完整逐字稿於單一大文檔；使用外部連結指向原始文件 | REQ-001、A-FR-004 |
| A-DEC-002 | 放棄後端自動生成摘要功能，改為由研究員在標記時手動產出。 | 受限于 CON-002 網頁版效能與 UNKNOWN 的超長檔案處理能力；符合方案策略中「資料處理方式從預先整理改為流式互動」的 rationale。 | 引入後端 AI 摘要服務 (可能違反權限或成本限制)；僅在匯出時生成簡易統計 | REQ-003 |
| A-DEC-003 | 版本比較模式 (A-FR-003) 採用視覺化 Diff 視窗，不改變原始片段儲存結構。 | 滿足 PM 核對需求 (REQ-002)，同時避免引入額外的版本分叉資料庫增加複雜度。 | 使用 Git-like 分支管理系統；在 UI 上直接覆蓋修改 | REQ-002 |

## 方案 B：結構化檢索導向系統

- 方案版本：v1（generated）
- 核心策略：將核心流程建立在「檢索與驗證」，要求研究員先匯入檔案並進行初步標記，系統提供關鍵字搜尋功能協助快速定位重點片段供 PM 核可。PM 的操作介面設計為「待辦事項清單」形式，逐一勾選通過條件。
rationale：此方案滿足 REQ-001 (must) 與 REQ-002 (must)，並回應 SRC-001 中縮短時間的目標，透過檢索效能提升審核速度。同時遵守 CON-001 (legal) 僅處理已授權檔案。
tradeoffs：犧牲了即時編輯的流暢感（INFERRED），需增加後端索引服務以支援搜尋（PROPOSED）；若使用者習慣快速瀏覽而非精確搜尋，可能降低效率（UNKNOWN）。
differentiators：【資料處理】引入倒排索引機制支援關鍵字檢索（PROPOSED）；【流程】採用「匯入 - 標記 - 檢索確認」的三階段流程（DIFFERENT FROM A）；【介面】採用列表式佈局，側重於待審核項目的管理。
best_for：適合訪談量較大、需要從大量資料中快速找出特定主題或矛盾點進行驗證的情境。
- 設計理由：滿足 REQ-001 (must) 與 REQ-002 (must)，並回應 SRC-001 中縮短時間的目標，透過檢索效能提升審核速度。同時遵守 CON-001 (legal) 僅處理已授權檔案。
- 取捨：犧牲了即時編輯的流暢感（INFERRED）；需增加後端索引服務以支援搜尋（PROPOSED）
- 與其他方案的差異：資料處理：引入倒排索引機制支援關鍵字檢索（PROPOSED）；流程：採用「匯入 - 標記 - 檢索確認」的三階段流程；介面：採用列表式佈局，側重於待審核項目的管理
- 最適合：適合訪談量較大、需要從大量資料中快速找出特定主題或矛盾點進行驗證的情境。

### B.1 產品概述

本方案「結構化檢索導向系統」旨在通過引入倒排索引機制，協助研究員從大量已授權的訪談逐字稿中快速定位關鍵片段。產品採用「匯入 - 標記 - 檢索確認」的三階段流程，將核心工作轉化為待辦事項清單式的審核管理，以滿足縮短交付時間的目標。此設計嚴格遵守僅處理已授權檔案的法律限制與網頁平台架構，並透過關鍵字搜尋提升 PM 核可改版方向的效率。

### B.2 開發目標

- 建立倒排索引系統以支援高效能的全文關鍵字檢索（PROPOSED）。
- 實現「匯入 - 標記 - 檢索確認」的三階段工作流程，取代即時編輯模式（DIFFERENT FROM A）。（PROPOSED）
- 開發列表式 PM 操作介面，提供待辦事項清單與勾選機制以管理審核進度（PROPOSED）。
- 確保系統僅能存取與處理已上傳且授權的檔案，不支援自動招募功能（CONFIRMED / INFEASIBLE）。

### B.3 目標使用者

- UX 研究員：負責匯入資料、進行初步標記與關鍵字搜尋。（CONFIRMED: USR-001）
- 專案經理 (PM)：負責瀏覽待辦清單、核可特定片段並確認改版方向（CONFIRMED: REQ-002）。

### B.4 開發限制與遵守方式

| 限制 | 內容 | 類別 | 硬限制 | 本方案遵守方式 |
|---|---|---|---|---|
| CON-001 | 只能處理已授權的錄音與逐字稿 | legal | 是 | 系統在檔案上傳階段即執行權限驗證，資料庫設計中新增 'is_authorized' 欄位。所有檢索與顯示邏輯均包含 'WHERE is_authorized = true' 條件，確保僅處理已授權檔案。此設計符合法律限制。（CONFIRMED） |
| CON-002 | 以網頁版為主 | platform | 是 | 系統採用標準瀏覽器技術棧（HTML5/JS），透過 CDN 或伺服器端靜態資源提供服務，完全依賴網頁架構運作，不開發獨立桌面或行動原生應用程式。（CONFIRMED） |
| FBD-001 | （未知限制） |  | 否 | 系統功能範圍明確排除任何「自動招募」模組。使用者介面中不提供邀請碼生成、聯絡人上傳至外部名單等與招募相關的入口，確保不違反禁止自動招募的規定。（CONFIRMED） |

### B.5 術語

| 術語 | 英文 | 定義 |
|---|---|---|
| 逐字稿 | Transcript | 訪談文字紀錄 |

### B.6 需求對應

| 需求 | 優先級 | 內容 | 對應功能 |
|---|---|---|---|
| REQ-001 | must | 研究員可匯入訪談逐字稿並標記片段 | B-FR-001、B-FR-002 |
| REQ-002 | must | PM 可核可改版方向與驗收條件 | B-FR-004、B-FR-005、B-FR-006 |
| REQ-003 | should | 可匯出研究摘要 | B-FR-006 |

### B.7 功能

| ID | 功能 | 說明 | 需求 | 優先級 | 類型 | 狀態 |
|---|---|---|---|---|---|---|
| B-FR-001 | 檔案匯入與授權驗證管理 | 提供上傳介面，允許研究員匯入訪談逐字稿（Transcript），系統在存儲時自動標記並驗證檔案的授權狀態。 | REQ-001 | must | ui | CONFIRMED |
| B-FR-002 | 片段標記與註解功能 | 在列表視圖中提供工具，讓研究員對特定檔案內的文字片段進行標記（Highlight）並附加註解，形成待審核項目。 | REQ-001 | must | ui | CONFIRMED |
| B-FR-003 | 倒排索引關鍵字搜尋引擎 | 後端建立倒排索引服務，支援使用者輸入關鍵字快速檢索包含該詞彙的檔案與片段列表。 |  | should | background | PROPOSED |
| B-FR-004 | 待辦事項清單式 PM 審核介面 | 為 PM 設計列表佈局，顯示所有已標記的片段，提供「核可」、「退回」及「勾選通過條件」的操作按鈕。 | REQ-002 | must | ui | CONFIRMED |
| B-FR-005 | 片段內容預覽視窗 | 點擊待辦清單項目時，彈出側邊欄或新視窗顯示該片段的原始文字與標記狀態，供 PM 閱讀判斷。 | REQ-002 | must | ui | CONFIRMED |
| B-FR-006 | 審核狀態追蹤與匯出報告 | 系統記錄每個片段的審核歷史，並提供匯出功能，生成包含通過條件與改版方向的摘要報告。 | REQ-002、REQ-003 | should | ui | INFERRED |

### B.8 非功能需求

| ID | 類別 | 場景 | 指標 | 目標 | 驗證方式 | 狀態 |
|---|---|---|---|---|---|---|
| B-NFR-001 | 效能 | 系統需支援大量資料的檢索操作。 | 關鍵字搜尋回應時間。 | < 500ms (假設倒排索引已建立)  | 在標準瀏覽器環境下，輸入關鍵字後 500ms 內顯示結果列表。 | PROPOSED |
| B-NFR-002 | 相容性 | 系統需在主流網頁瀏覽器上運作。 | 支援的瀏覽器版本。 | Chrome 90+, Safari 14+, Edge 90+ | 功能測試報告顯示在各指定瀏覽器版本中無重大 UI/UX 錯誤。 | CONFIRMED |
| B-NFR-003 | 安全性 | 系統處理敏感的研究資料。 | 資料存取控制。 | 僅允許已授權用戶存取其上傳的檔案，且伺服器端需驗證所有請求來源。 | 滲透測試確認未授權用戶無法存取任何資料庫記錄。 | CONFIRMED |
| B-NFR-004 | 效能 | 系統處理超長逐字稿檔案。 | 前端渲染效能與記憶體使用量。 | UNKNOWN (需視檔案大小與瀏覽器效能而定) | 在 10MB 以上檔案時，頁面不會卡頓或當機。 | INFERRED |

### B.9 模組結構

| ID | 模組 | 職責 | 功能 |
|---|---|---|---|
| B-MOD-001 | 資料管理模組 | 負責檔案上傳、授權驗證、倒排索引建立與儲存。 | B-FR-001、B-FR-003 |
| B-MOD-002 | 標記與編輯模組 | 負責片段的高亮顯示、註解儲存及狀態管理。 | B-FR-002 |
| B-MOD-003 | 檢索引擎模組 | 提供關鍵字搜尋 API 與倒排索引查詢邏輯。 | B-FR-003 |
| B-MOD-004 | 審核管理模組 | 管理待辦清單、PM 核可流程、狀態變更與報告生成。 | B-FR-004、B-FR-005、B-FR-006 |

### B.10 介面清單

| ID | 介面 | 用途 | 功能 | 元件 | 視窗 |
|---|---|---|---|---|---|
| B-UI-001 | 檔案匯入與授權管理 | 允許使用者上傳研究資料並進行初始授權驗證 | B-FR-001 | B-CMP-001、B-CMP-002、B-CMP-003 | desktop 1440x900 |
| B-UI-002 | 片段標記與註解工作區 | 讓研究員在預覽視圖中對特定片段進行標記（如：重要、矛盾）及附加註解 | B-FR-001、B-FR-002、B-FR-005 | B-CMP-004、B-CMP-005、B-CMP-006、B-CMP-007、B-CMP-008 | desktop 1440x900 |
| B-UI-003 | 倒排索引搜尋結果列表 | 利用關鍵字檢索引擎列出相關片段，並引導至預覽與標記流程 | B-FR-001、B-FR-002、B-FR-003、B-FR-005 | B-CMP-004、B-CMP-009、B-CMP-010 | desktop 1440x900 |
| B-UI-004 | 待辦事項清單式 PM 審核介面 | 以列表形式展示所有待審核片段，PM 可逐一勾選確認通過條件 | B-FR-001、B-FR-002、B-FR-004、B-FR-006 | B-CMP-007、B-CMP-011、B-CMP-012、B-CMP-013 | desktop 1440x900 |

### B.11 UI/UX 與線框圖

#### B-UI-001 檔案匯入與授權管理

允許使用者上傳研究資料並進行初始授權驗證

```text
+-----------------------------------------------------------------------+
|Header                                                                 |
|                                                                       |
+-----------------------------------------------------------------------+
```

操作狀態：

- **default**：顯示上傳區域與授權條款複選框。
- **loading**：上傳進度條動畫，並顯示預估處理時間範圍（UNKNOWN）。
- **empty**：無檔案時顯示引導文字。
- **error**：權限不足或格式錯誤時顯示錯誤訊息。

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
   "name": "Header",
   "x": 0,
   "y": 0,
   "w": 12,
   "h": 1,
   "component_ids": [],
   "note": "Top navigation bar."
  }
 ]
}
```
</details>

#### B-UI-002 片段標記與註解工作區

讓研究員在預覽視圖中對特定片段進行標記（如：重要、矛盾）及附加註解

```text
                                                                         
                                                                         
                                                                         
+-----------------+-----------------------------------------------------+
|Sidebar Controls |Content Preview Area [CMP-005]                       |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 +-----------------------------------------------------+
|                 |Annotation Overlay [CMP-006]                         |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
|                 |                                                     |
+-----------------+-----------------------------------------------------+
|Main Document List [CMP-007]                                           |
|                 |                                                     |
|-----------------+                                                     |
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
|Status Bar [CMP-008]                                                   |
|                                                                       |
+-----------------------------------------------------------------------+
```

操作狀態：

- **default**：左側為標記工具列，中間為可滾動的片段預覽（支援長文檔），下方為檔案列表。
- **loading**：預覽區域顯示骨架畫面（Skeleton）。
- **empty**：無選取片段時，預覽區顯示「請從下方選擇檔案或等待檢索結果」。
- **error**：註解輸入超出長度限制時顯示錯誤提示。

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
   "name": "Sidebar Controls",
   "x": 0,
   "y": 1,
   "w": 3,
   "h": 12,
   "component_ids": [
    "B-CMP-004"
   ],
   "note": "包含標記按鈕與註解輸入框。"
  },
  {
   "name": "Content Preview Area",
   "x": 3,
   "y": 1,
   "w": 9,
   "h": 7,
   "component_ids": [
    "B-CMP-005"
   ],
   "note": "顯示當前選取片段的文字內容。"
  },
  {
   "name": "Annotation Overlay",
   "x": 3,
   "y": 8,
   "w": 9,
   "h": 4,
   "component_ids": [
    "B-CMP-006"
   ],
   "note": "可編輯的註解區域或標籤選擇器。"
  },
  {
   "name": "Main Document List",
   "x": 0,
   "y": 12,
   "w": 12,
   "h": 5,
   "component_ids": [
    "B-CMP-007"
   ],
   "note": "顯示已匯入的檔案列表。"
  },
  {
   "name": "Status Bar",
   "x": 0,
   "y": 17,
   "w": 12,
   "h": 1,
   "component_ids": [
    "B-CMP-008"
   ],
   "note": "顯示當前處理狀態或警告。"
  }
 ]
}
```
</details>

#### B-UI-003 倒排索引搜尋結果列表

利用關鍵字檢索引擎列出相關片段，並引導至預覽與標記流程

```text
+-----------------------------------------------------------------------+
|Search Input Bar [CMP-009]                                             |
|                                                                       |
+-----------------------------------------------------------------------+
|Search Results List [CMP-010]                                          |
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
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
+-----------------------------------------------------------------------+
|Filter Controls [CMP-004]                                              |
|                                                                       |
+-----------------------------------------------------------------------+
```

操作狀態：

- **default**：顯示搜尋結果列表，每個項目包含摘錄與相關性分數。
- **loading**：旋轉動畫或骨架畫面。
- **empty**：無搜尋結果時顯示建議關鍵字（UNKNOWN）。
- **error**：索引服務錯誤時顯示重新整理提示。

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
   "name": "Search Input Bar",
   "x": 0,
   "y": 0,
   "w": 12,
   "h": 1,
   "component_ids": [
    "B-CMP-009"
   ],
   "note": "關鍵字輸入框與搜尋按鈕。"
  },
  {
   "name": "Search Results List",
   "x": 0,
   "y": 1,
   "w": 12,
   "h": 10,
   "component_ids": [
    "B-CMP-010"
   ],
   "note": "顯示搜尋結果卡片，點擊可跳轉至預覽。"
  },
  {
   "name": "Filter Controls",
   "x": 0,
   "y": 11,
   "w": 12,
   "h": 1,
   "component_ids": [
    "B-CMP-004"
   ],
   "note": "篩選器（如：日期、來源）與標記狀態過濾。"
  }
 ]
}
```
</details>

#### B-UI-004 待辦事項清單式 PM 審核介面

以列表形式展示所有待審核片段，PM 可逐一勾選確認通過條件

```text
+-----------------------------------------------------------------------+
|Task Header [CMP-013]                                                  |
|                                                                       |
+-----------------------------------------------------------------------+
|Task List Container [CMP-007]                                          |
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
|                                                                       |
|                                                                       |
|                                                                       |
+-----------------------------------------------------------------------+
|Batch Action Bar [CMP-011]                                             |
|                                                                       |
+-----------------------------------------------------------------------+
|Export Report Area [CMP-012]                                           |
|                                                                       |
+-----------------------------------------------------------------------+
```

操作狀態：

- **default**：列表顯示所有待辦項目，部分勾選後進度條更新。
- **loading**：批量操作時顯示處理中狀態。
- **empty**：無待辦事項時顯示「審核完成」提示與匯出選項。
- **error**：批量操作失敗時顯示錯誤細節（如：某項未達標）。

<details><summary>版面結構資料（可供 Figma 重建）</summary>

```json
{
 "screen_id": "B-UI-004",
 "viewport": "desktop 1440x900",
 "grid": {
  "columns": 12
 },
 "regions": [
  {
   "name": "Task Header",
   "x": 0,
   "y": 0,
   "w": 12,
   "h": 1,
   "component_ids": [
    "B-CMP-013"
   ],
   "note": "顯示總待辦數、已完成數與進度條。"
  },
  {
   "name": "Task List Container",
   "x": 0,
   "y": 1,
   "w": 12,
   "h": 9,
   "component_ids": [
    "B-CMP-007"
   ],
   "note": "滾動列表，每個項目包含摘要、狀態徽章與勾選框。"
  },
  {
   "name": "Batch Action Bar",
   "x": 0,
   "y": 10,
   "w": 12,
   "h": 1,
   "component_ids": [
    "B-CMP-011"
   ],
   "note": "勾選所有、批量通過/退回按鈕。"
  },
  {
   "name": "Export Report Area",
   "x": 0,
   "y": 11,
   "w": 12,
   "h": 1,
   "component_ids": [
    "B-CMP-012"
   ],
   "note": "匯出報告按鈕與檔案格式選擇。"
  }
 ]
}
```
</details>

#### 元件

| ID | 元件 | 類型 | 說明 | 狀態 | 互動 | Token |
|---|---|---|---|---|---|---|
| B-CMP-001 | Upload Drop Zone | interactive_area | 拖放上傳區域，支援檔案選擇器。 | default、drag_over、error | on_drop: validate_auth(B-FR-001)、on_click: open_file_dialog | color_primary、border_radius_l |
| B-CMP-002 | Auth Checkbox & Terms | form_control | 授權條款複選框與同意按鈕。 | default、checked、disabled | on_change: enable_upload_btn | text_small、spacing_xs |
| B-CMP-003 | Upload Progress Indicator | feedback | 顯示上傳進度與估算時間（UNKNOWN）。 | progressing、completed |  | color_success |
| B-CMP-004 | Marking Toolbar | toolbar | 提供標記（重要、矛盾）、註解輸入框與清除按鈕。 | default、focused | on_click_tag: apply_tag_to_preview、on_input_comment: save_annotation | color_accent、icon_size_m |
| B-CMP-005 | Content Preview Viewer | display_window | 顯示當前選取片段的文字內容，支援長文檔滾動。 | default、loading | on_click: select_paragraph | font_body、spacing_m |
| B-CMP-006 | Annotation Overlay Editor | editor | 覆蓋在預覽下方的註解編輯區，包含標籤選擇器。 | edit_mode、readonly | on_save: commit_annotation_to_index | font_small、border_radius_s |
| B-CMP-007 | File/Task List Item | list_item | 複合元件，顯示檔案名、狀態徽章、勾選框與簡短摘要。 | default、selected、completed、rejected | on_click: open_preview_ui-2_or_ui-3 | font_medium、badge_size_s |
| B-CMP-008 | Status Bar Message | notification | 顯示系統狀態、錯誤或成功訊息。 | info、error、success |  | spacing_xs |
| B-CMP-009 | Search Input Field | input | 關鍵字搜尋輸入框，支援自動補全（PROPOSED）。 | default、focused、suggested | on_enter: trigger_search(B-FR-003) | font_body |
| B-CMP-010 | Search Result Card | card | 搜尋結果卡片，包含摘錄、來源檔案與相關性分數。 | default | on_click: navigate_to_preview_ui-2 | shadow_sm、border_radius_m |
| B-CMP-011 | Batch Action Buttons | button_group | 批量操作按鈕（全部勾選、批量通過）。 | default、disabled | on_click: apply_to_selected_tasks | color_primary |
| B-CMP-012 | Export Report Button | button | 匯出審核報告按鈕。 | default | on_click: generate_report(B-FR-006) | icon_only |
| B-CMP-013 | Progress Header | header | 顯示審核進度統計與總覽圖示。 | default |  | font_bold |

### B.12 外觀（Design Tokens）

採用低飽和度背景搭配高對比文字，強調「審核」與「標記」的嚴謹性。使用卡片式佈局區隔不同狀態（預覽、列表），避免視覺雜亂。配色不套用通用模板，而是基於 SRC-001 中對效率與準確性的要求，減少干擾元素。

**色彩**

| Token | 值 |
|---|---|
| bg_primary | #F5F5F7 |
| surface_card | #FFFFFF |
| text_primary | #1D1D1F |
| text_secondary | #86868B |
| accent_blue | #007AFF |
| status_success | #34C759 |
| status_warning | #FF9500 |
| status_error | #FF3B30 |

**字體**

| Token | 值 |
|---|---|
| heading_1 | San Francisco/Inter, 24px, Bold |
| body_large | San Francisco/Inter, 16px, Regular |
| body_small | San Francisco/Inter, 13px, Medium |
| caption | San Francisco/Inter, 11px, Regular |

**間距**

| Token | 值 |
|---|---|
| xs | 8px |
| s | 16px |
| m | 24px |
| l | 32px |

**圓角**

| Token | 值 |
|---|---|
| sm | 8px |
| md | 12px |
| lg | 16px |

**陰影**

| Token | 值 |
|---|---|
| sm | 0 1px 3px rgba(0,0,0,0.1) |
| md | 0 4px 6px rgba(0,0,0,0.1) |

### B.13 使用者流程

#### B-FLOW-001 檔案匯入與初步標記流程（功能：B-FR-001、B-FR-002）

```mermaid
flowchart TD
  B_FLOW_001_S1["Researcher：上傳檔案並同意授權<br/>B-UI-001"]
  B_FLOW_001_S2["System：驗證授權並建立倒排索引（PROPOSED）"]
  B_FLOW_001_S3["Researcher：選擇特定片段進行標記與註解<br/>B-UI-002"]
  B_FLOW_001_S4["System：儲存標記結果至索引"]
  B_FLOW_001_S5["Researcher：完成標記，返回列表或繼續下一段<br/>B-UI-002"]
  B_FLOW_001_S1 --> B_FLOW_001_S2
  B_FLOW_001_S2 --> B_FLOW_001_S3
  B_FLOW_001_S3 --> B_FLOW_001_S4
  B_FLOW_001_S3 --> B_FLOW_001_S5
  B_FLOW_001_S4 --> B_FLOW_001_S3
  B_FLOW_001_S5 --> B_FLOW_001_S3
```

1. Researcher：上傳檔案並同意授權（B-UI-001）
2. System：驗證授權並建立倒排索引（PROPOSED）
3. Researcher：選擇特定片段進行標記與註解（B-UI-002）
4. System：儲存標記結果至索引
5. Researcher：完成標記，返回列表或繼續下一段（B-UI-002）

#### B-FLOW-002 關鍵字檢索與驗證流程（功能：B-FR-001、B-FR-002、B-FR-003、B-FR-005）

```mermaid
flowchart TD
  B_FLOW_002_S1["Researcher：在搜尋框輸入關鍵字<br/>B-UI-003"]
  B_FLOW_002_S2["System：執行倒排索引檢索並回傳結果"]
  B_FLOW_002_S3["Researcher：點開搜尋結果卡片，進入預覽視窗<br/>B-UI-002"]
  B_FLOW_002_S4["Researcher：在預覽區確認內容並標記（B-FR-002）<br/>B-UI-002"]
  B_FLOW_002_S5["System：更新待辦清單狀態"]
  B_FLOW_002_S1 --> B_FLOW_002_S2
  B_FLOW_002_S2 --> B_FLOW_002_S3
  B_FLOW_002_S3 --> B_FLOW_002_S4
  B_FLOW_002_S4 --> B_FLOW_002_S5
```

1. Researcher：在搜尋框輸入關鍵字（B-UI-003）
2. System：執行倒排索引檢索並回傳結果
3. Researcher：點開搜尋結果卡片，進入預覽視窗（B-UI-002）
4. Researcher：在預覽區確認內容並標記（B-FR-002）（B-UI-002）
5. System：更新待辦清單狀態

#### B-FLOW-003 PM 審核與匯出流程（功能：B-FR-001、B-FR-004、B-FR-006）

```mermaid
flowchart TD
  B_FLOW_003_S1["PM：查看待辦事項清單總覽<br/>B-UI-004"]
  B_FLOW_003_S2["PM：逐一勾選或批量處理通過條件<br/>B-UI-004"]
  B_FLOW_003_S3["System：更新審核狀態並記錄時間戳記"]
  B_FLOW_003_S4["PM：點擊匯出報告按鈕生成最終文件<br/>B-UI-004"]
  B_FLOW_003_S1 --> B_FLOW_003_S2
  B_FLOW_003_S2 --> B_FLOW_003_S3
  B_FLOW_003_S3 --> B_FLOW_003_S4
```

1. PM：查看待辦事項清單總覽（B-UI-004）
2. PM：逐一勾選或批量處理通過條件（B-UI-004）
3. System：更新審核狀態並記錄時間戳記
4. PM：點擊匯出報告按鈕生成最終文件（B-UI-004）

### B.14 系統與資料流

方案 B 架構採用 Web 應用程式模式，核心在於「倒排索引搜尋引擎」與「待辦事項清單管理」。系統接收研究員上傳的已授權逐字稿，透過後端建立全文檢索索引。使用者在標記片段後，可進行關鍵字搜尋以快速定位矛盾點或主題。PM 透過側邊欄式的待辦清單逐一勾選審核條件，系統自動追蹤狀態並生成匯出報告。

| 系統元件 | 職責 | 技術 | 狀態 |
|---|---|---|---|
| Web Client (Browser) | 提供檔案匯入、片段標記、搜尋介面及 PM 審核操作入口。 | HTML5, CSS3, JavaScript (React/Vue proposed) | CONFIRMED |
| API Gateway | 處理所有前後端請求，管理權限驗證與流量控制。 | Nginx / Envoy | CONFIRMED |
| Search Index Service | 建立並維護倒排索引（Inverted Index），支援關鍵字快速檢索與高亮顯示。 | Elasticsearch / OpenSearch (PROPOSED) | PROPOSED |
| Document Processing Service | 解析上傳的逐字稿檔案（PDF, TXT），提取文本並標記片段。 | Python (PyPDF2, pdfplumber) or Node.js libraries | PROPOSED |
| Task Management Service | 管理待辦事項清單、審核狀態及勾選邏輯。 | Backend Logic (Java/Go/Node) | CONFIRMED |
| Reporting Engine | 聚合審核數據，生成摘要報告並支援匯出（PDF/CSV）。 | ReportLib / PDF generation service | PROPOSED |

- 瀏覽器 → API Gateway：上傳已授權的逐字稿檔案 (REQ-001)。
- API Gateway → Document Processing Service：接收並解析檔案內容。
- Document Processing Service → Search Index Service：推送文本片段建立倒排索引 (B-FR-003)。
- 瀏覽器 → API Gateway：使用者輸入關鍵字搜尋請求。
- Search Index Service → 瀏覽器：回傳高亮搜尋結果列表 (B-UI-003)。
- 瀏覽器 → Task Management Service：PM 勾選待辦事項並更新審核狀態 (B-FR-004, B-FR-006)。
- Reporting Engine → 瀏覽器：生成研究摘要報告供下載 (REQ-003)。

### B.15 資料規格

**B-DATA-001 InterviewTranscript**：訪談逐字稿實體，包含原始檔案、解析後的文本及授權狀態。（功能：B-FR-001）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| id | UUID | 是 | 逐字稿唯一識別碼 |
| filename | String | 是 | 原始檔案名稱 |
| content | Text (Long) | 是 | 解析後的純文本內容（用於索引） |
| is_authorized | Boolean | 是 | 授權驗證狀態 (CON-001) |

**B-DATA-002 MarkedSegment**：被標記的文本片段，連結至特定逐字稿與註解。（功能：B-FR-002、B-FR-004）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| id | UUID | 是 | 片段唯一識別碼 |
| transcript_id | UUID | 是 | 所屬逐字稿 ID (DATA-1) |
| start_offset | Integer | 是 | 片段起始位置（字符索引） |
| end_offset | Integer | 是 | 片段結束位置（字符索引） |
| annotation | Text | 否 | 研究員註解內容 (B-FR-002) |
| is_reviewed | Boolean | 是 | 是否已完成審核 |

**B-DATA-003 SearchIndex**：倒排索引資料結構，用於加速關鍵字檢索。（功能：B-FR-003）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| term | String | 是 | 搜尋關鍵詞 |
| document_ids | List(UUID) | 是 | 包含該關鍵詞的逐字稿 ID 列表 |
| segment_ids | List(UUID) | 是 | 包含該關鍵詞的片段 ID 列表 |

**B-DATA-004 ReviewTask**：PM 審核任務記錄，對應待辦清單項目。（功能：B-FR-004、B-FR-006）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| id | UUID | 是 | 任務唯一識別碼 |
| segment_id | UUID | 是 | 對應片段 ID (DATA-2) |
| status | Enum(Pending, Approved, Rejected) | 是 | 審核狀態 |
| reviewer_notes | Text | 否 | PM 審核備註 |

### B.16 初步技術

| 領域 | 選擇 | 理由 | 狀態 |
|---|---|---|---|
| Frontend Framework | React.js or Vue.js | 適合處理複雜的互動式列表與視窗管理，且生態系支援豐富。 | PROPOSED |
| Search Engine | Elasticsearch or OpenSearch | 提供成熟的倒排索引、模糊搜尋與高亮功能，符合 B-FR-003 需求。 | PROPOSED |
| Backend Language | Python or Node.js | Python 擅長檔案處理與數據分析；Node.js 適合 I/O 密集型的 Web 服務。視團隊熟悉度決定。 | PROPOSED |
| Database | PostgreSQL | 支援複雜關聯查詢（如任務與片段關聯），且具備 JSON 欄位以儲存彈性註解。 | PROPOSED |
| File Storage | Object Storage (e.g., S3, MinIO) | 適合存儲大量原始逐字稿檔案，並支援預設的權限控制以符合 CON-001。 | PROPOSED |

### B.17 驗收標準

| ID | 功能 | Given | When | Then |
|---|---|---|---|---|
| B-AC-001 | B-FR-001 | 使用者上傳一個已授權的訪談逐字稿檔案。 | 系統執行後端驗證與索引建立流程。 | 檔案出現在「待處理」列表中，且元數據包含授權狀態標記為『已授權』。 |
| B-AC-002 | B-FR-002 | 研究員在列表中的某筆資料上點擊標記按鈕並輸入註解。 | 系統處理該操作請求。 | 該片段狀態變更為『已標記』，且註解內容正確儲存於資料庫中。 |
| B-AC-003 | B-FR-003 | 使用者在搜尋框輸入關鍵字（例如：'痛點'）。 | 系統查詢倒排索引資料庫。 | 介面顯示包含該關鍵字的檔案與片段列表，且結果不包含未授權的資料。 |
| B-AC-004 | B-FR-004 | PM 在待辦事項清單中勾選某項目的「通過條件」。 | 系統驗證該項目已滿足所有必要條件。 | 該項目狀態變更為『已核可』，並從 PM 的待審核視圖中移除或移至已完成區。 |
| B-AC-005 | B-FR-005 | 使用者點擊列表中的任何待辦項目。 | 系統載入預覽內容。 | 視窗正確顯示該片段的原文字、標記範圍及相關註解，且無編輯功能出現（僅讀取）。 |
| B-AC-006 | B-FR-006 | 專案經理點擊「匯出報告」按鈕。 | 系統生成摘要文件。 | 下載的文件包含所有已核可項目的改版方向說明與驗收條件清單。 |

### B.18 風險與可行性

| ID | 風險 | 可能性 | 影響 | 緩解 | 狀態 |
|---|---|---|---|---|---|
| B-RISK-001 | 倒排索引建立過程消耗大量 CPU/Memory，導致系統暫緩。 | medium | high | 實施異步處理（Async Processing），在背景_worker 中分批建立索引，避免阻塞主請求。 | PROPOSED |
| B-RISK-002 | 使用者上傳未經授權的檔案，違反 CON-001 法律限制。 | low | critical | 在 API Gateway 層增加強制性的元數據驗證或數位簽章檢查；若無有效授權標記，直接拒絕上傳並記錄日誌。 | CONFIRMED |
| B-RISK-003 | 關鍵字搜尋結果因同義詞問題漏掉相關片段。 | medium | medium | 初期僅支援字串匹配；後續可考慮引入簡單的停用詞過濾或 Synonym Map（若需求允許）。 | PROPOSED |
| B-RISK-004 | 大量檔案匯入導致瀏覽器記憶體不足。 | medium | high | 前端實施分頁讀取與虛擬化渲染（Virtualization），避免一次性加載所有片段至 DOM。 | PROPOSED |

- 成本估算：UNKNOWN - 需視伺服器資源與開發人力而定，初期預估需建置 Search Cluster 與檔案儲存空間。［INFERRED］
- 工期估算：UNKNOWN - 預計 4-8 週（含搜尋引擎設定、索引邏輯開發與 API 整合）。［INFERRED］
- 團隊：2 Frontend, 1 Backend, 0.5 DevOps (for search indexing setup)
- 估算依據：INFERRED - 基於標準 Web 應用架構與倒排索引服務建置經驗估算。

### B.19 開發範圍及順序

| 順序 | 階段 | 目標 | 功能 |
|---|---|---|---|
| 1 | 基礎架構與資料匯入 | 建立檔案上傳機制、授權檢查邏輯及倒排索引資料庫結構。 | B-FR-001、MOD-1 |
| 2 | 標記功能開發 | 實現前端片段選取、註解輸入與後端狀態同步功能。 | B-FR-002 |
| 3 | 檢索引擎整合 | 部署搜尋服務，確保關鍵字查詢的高效準確性。 | B-FR-003、MOD-3 |
| 4 | PM 審核介面開發 | 完成待辦清單 UI、預覽視窗及核可邏輯的實作。 | B-FR-004、B-FR-005、MOD-4 |
| 5 | 報告與驗收功能 | 實現匯出功能與審核歷史記錄的查詢介面。 | B-FR-006 |

**範圍外**：即時多人協同編輯（Real-time Collaborative Editing）：本方案不支援類似 Google Docs 的即時游標同步編輯，僅提供非即時的状态快照管理。（DIFFERENT FROM A, C）；自動生成摘要或 AI 分析建議：初期版本不包含系統自動生成內容摘要的功能，僅依賴研究員手動標記。（UNKNOWN）；行動版原生應用程式：本方案專注於網頁版（Web-based），不開發 native mobile app。（CONFIRMED: CON-002）

### B.20 追溯與設計依據

| REQ | FR | UI | CMP | AC |
|---|---|---|---|---|
| REQ-001 | B-FR-001 | B-UI-001、B-UI-002、B-UI-003、B-UI-004 | B-CMP-001、B-CMP-002、B-CMP-003、B-CMP-004、B-CMP-005、B-CMP-006、B-CMP-007、B-CMP-008、B-CMP-009、B-CMP-010、B-CMP-011、B-CMP-012、B-CMP-013 | B-AC-001 |
| REQ-001 | B-FR-002 | B-UI-002、B-UI-003、B-UI-004 | B-CMP-004、B-CMP-005、B-CMP-006、B-CMP-007、B-CMP-008、B-CMP-009、B-CMP-010、B-CMP-011、B-CMP-012、B-CMP-013 | B-AC-002 |
| REQ-002 | B-FR-004 | B-UI-004 | B-CMP-007、B-CMP-011、B-CMP-012、B-CMP-013 | B-AC-004 |
| REQ-002 | B-FR-005 | B-UI-002、B-UI-003 | B-CMP-004、B-CMP-005、B-CMP-006、B-CMP-007、B-CMP-008、B-CMP-009、B-CMP-010 | B-AC-005 |
| REQ-002 | B-FR-006 | B-UI-004 | B-CMP-007、B-CMP-011、B-CMP-012、B-CMP-013 | B-AC-006 |
| REQ-003 | B-FR-006 | B-UI-004 | B-CMP-007、B-CMP-011、B-CMP-012、B-CMP-013 | B-AC-006 |

| 決策 | 內容 | 理由 | 替代方案 | 需求 |
|---|---|---|---|---|
| B-DEC-001 | 採用「匯入 - 標記 - 檢索確認」的三階段流程，而非即時編輯流暢模式。 | 符合方案 B 策略，優先滿足 REQ-001 與 REQ-002，並透過倒排索引 (B-FR-003) 提升大量資料下的定位效率。 | 採用即時編輯模式（犧牲搜尋效能）；採用單純檔案預覽無標記功能 | REQ-001、REQ-002 |
| B-DEC-002 | 搜尋引擎必須建立在後端倒排索引之上，而非前端模糊搜尋。 | 為了支援「快速定位重點片段供 PM 核可」的需求，且需處理大量文本資料，前端模糊搜尋效能不足。 | 前端 Client-side search (如 Fuse.js) - 不適合大數據量 | REQ-001 |
| B-DEC-003 | 介面採用列表式佈局（待辦事項清單），側重於審核狀態管理。 | 回應方案策略中的 UI 設計要求，並直接支援 B-FR-004 與 PM 的操作習慣（逐一勾選）。 | 儀表板總覽式佈局 - 不適合細粒度審核 | REQ-002 |
| B-DEC-004 | 系統僅支援已授權檔案，拒絕處理未授權內容。 | 嚴格遵守 CON-001 (legal) 硬限制，避免法律風險。 | 預設允許並事後覆核 - 增加法律風險 |  |

## 方案 C：靜態快照協作平台

- 方案版本：v1（generated）
- 核心策略：將核心流程設計為「版本控制導向」，研究員標記後系統自動生成時間戳記的「狀態快照」。PM 透過瀏覽不同時間點的快照來核可改版方向與驗收條件，而非即時同步編輯。
rationale：此方案滿足 REQ-001 (must) 與 REQ-002 (must)，並符合 SRC-001 縮短時間的目標（透過減少即時衝突解決成本）。嚴格遵守 CON-001 (legal) 與 FBD-001 (禁止自動招募)。
tradeoffs：犧牲了多人同時編輯的即時性（INFERRED），PM 核可時需比較歷史版本而非當前狀態（PROPOSED）；可能導致研究員需頻繁手動保存或重新整理頁面（UNKNOWN）。
differentiators：【架構】採用 Git-like 的版本控制機制管理標記狀態（DIFFERENT FROM A/B）；【流程】採用「標記 - 快照生成 - 版本比較」的非即時協作模式；【介面】提供時間軸視圖，讓使用者可回溯查看標記演變過程。
best_for：適合需要保留所有決策痕跡、團隊成員不在同一時段工作、或研究專案涉及複雜法規審計的情境。
- 設計理由：滿足 REQ-001 (must) 與 REQ-002 (must)，並符合 SRC-001 縮短時間的目標（透過減少即時衝突解決成本）。嚴格遵守 CON-001 (legal) 與 FBD-001 (禁止自動招募)。
- 取捨：犧牲了多人同時編輯的即時性（INFERRED）；PM 核可時需比較歷史版本而非當前狀態（PROPOSED）
- 與其他方案的差異：架構：採用 Git-like 的版本控制機制管理標記狀態；流程：採用「標記 - 快照生成 - 版本比較」的非即時協作模式；介面：提供時間軸視圖，讓使用者可回溯查看標記演變過程
- 最適合：適合需要保留所有決策痕跡、團隊成員不在同一時段工作、或研究專案涉及複雜法規審計的情境。

### C.1 產品概述

方案 C「靜態快照協作平台」採用 Git-like 的版本控制架構，將研究員的標記動作轉化為帶有時間戳記的狀態快照。此設計允許專案經理（PM）透過瀏覽不同時間點的快照來核可改版方向與驗收條件，而非依賴即時同步編輯，從而有效減少多人同時操作產生的衝突解決成本。該方案嚴格遵守僅處理已授權檔案的法律限制，並禁止任何自動招募受訪者的功能，適合需要保留完整決策痕跡或團隊成員非同步工作的研究情境。

### C.2 開發目標

- 縮短研究到交付時間（SRC-001），透過減少即時衝突解決成本達成。
- 滿足 REQ-001：提供介面讓研究員匯入逐字稿並標記片段。
- 滿足 REQ-002：提供視圖與工具讓 PM 核可改版方向與驗收條件。
- 嚴格遵守 CON-001：系統僅處理已上傳且授權的檔案，不具備自動招募或外部抓取功能。

### C.3 目標使用者

- UX 研究員（負責匯入、標記、生成快照）
- 專案經理（負責瀏覽快照、核可版本、設定驗收條件）

### C.4 開發限制與遵守方式

| 限制 | 內容 | 類別 | 硬限制 | 本方案遵守方式 |
|---|---|---|---|---|
| CON-001 | 只能處理已授權的錄音與逐字稿 | legal | 是 | 系統在檔案上傳模組（FR-1）中強制執行來源驗證邏輯，僅允許處理已上傳且標記為「已授權」的錄音與逐字稿。系統架構不包含任何自動抓取、外部連結爬蟲或未經用戶明確同意即導入資料的功能，完全符合法律限制。 |
| CON-002 | 以網頁版為主 | platform | 是 | 整個產品架構設計為單頁應用（SPA）結構的網頁版本，所有功能（FR-1 至 FR-6）均透過瀏覽器渲染與互動完成，不依賴原生桌面環境或離線伺服器軟體安裝。 |

### C.5 術語

| 術語 | 英文 | 定義 |
|---|---|---|
| 逐字稿 | Transcript | 訪談文字紀錄 |

### C.6 需求對應

| 需求 | 優先級 | 內容 | 對應功能 |
|---|---|---|---|
| REQ-001 | must | 研究員可匯入訪談逐字稿並標記片段 | C-FR-001、C-FR-002 |
| REQ-002 | must | PM 可核可改版方向與驗收條件 | C-FR-004、C-FR-005 |
| REQ-003 | should | 可匯出研究摘要 | C-FR-006 |

### C.7 功能

| ID | 功能 | 說明 | 需求 | 優先級 | 類型 | 狀態 |
|---|---|---|---|---|---|---|
| C-FR-001 | 逐字稿匯入與授權驗證 | 提供檔案上傳介面，系統在接收前驗證來源是否為已授權錄音或逐字稿，並記錄元資料（時間戳記、操作者）。 | REQ-001 | must | background | CONFIRMED |
| C-FR-002 | 標記編輯器（靜態模式） | 研究員在逐字稿上進行片段標記，系統即時將該狀態寫入資料庫並生成新版本快照，而非即時同步給其他用戶。 | REQ-001 | must | ui | CONFIRMED |
| C-FR-003 | 時間軸快照視圖（Timeline View） | 提供可滾動的時間軸介面，展示所有標記事件的歷史演變，使用者可點擊特定時間點查看該版本的完整狀態。 |  | should | ui | PROPOSED |
| C-FR-004 | 版本比較與差異視圖（Diff Viewer） | 允許 PM 選擇兩個時間點快照進行並排比較，高亮顯示標記的增減變化，協助核可改版方向。 | REQ-002 | must | ui | CONFIRMED |
| C-FR-005 | 驗收條件設定與核可流程 | PM 可在特定快照上設定驗收條件（如：標記完整度、主題覆蓋率），並執行核可動作，將該決策記錄為新的版本狀態。 | REQ-002 | must | ui | CONFIRMED |
| C-FR-006 | 研究摘要匯出 | 支援將特定時間點的快照內容（包含標記與驗收狀態）匯出為標準格式檔案。 | REQ-003 | should | background | PROPOSED |

### C.8 非功能需求

| ID | 類別 | 場景 | 指標 | 目標 | 驗證方式 | 狀態 |
|---|---|---|---|---|---|---|
| C-NFR-001 | 效能 | 系統需處理大量歷史快照的讀取請求。 | 時間軸視圖載入特定時間點快照的回應時間。 | < 2 秒（假設資料量在合理範圍內） | 壓力測試報告確認不同資料量下的回應時間落在設定範圍內。 | PROPOSED |
| C-NFR-002 | 相容性 | 系統需在主流瀏覽器上運作。 | 支援的瀏覽器類型與版本比例。 | 支援最近兩個主要版本的 Chrome、Firefox、Safari 及 Edge（網頁版限制）。 | 自動化測試套件在這些瀏覽器上執行無重大顯示錯誤或功能失效。 | CONFIRMED |
| C-NFR-003 | 儲存 | 系統需長期保存所有版本快照以符合法規審計。 | 資料保留週期與存儲容量規劃。 | 保留所有歷史快照直至專案結案後至少 5 年（範圍估算） | 資料庫管理策略文件確認保留期間設定正確。 | PROPOSED |
| C-NFR-004 | 安全性 | 系統需防止未授權存取。 | 未經認證用戶的訪問成功率。 | 0%（所有請求均被拒絕或重定向至登入頁） | 滲透測試確認無越權存取漏洞。 | CONFIRMED |

### C.9 模組結構

| ID | 模組 | 職責 | 功能 |
|---|---|---|---|
| C-MOD-001 | 檔案管理模組 | 處理檔案上傳、授權驗證、元資料儲存及初版快照生成。 | C-FR-001 |
| C-MOD-002 | 標記與版本控制模組 | 處理研究員的標記動作、生成新版本快照、維護 Git-like 的歷史紀錄。 | C-FR-002 |
| C-MOD-003 | 協作視圖模組 | 提供時間軸視圖、版本比較介面及狀態展示。 | C-FR-003、C-FR-004 |
| C-MOD-004 | 核可與驗收模組 | 提供驗收條件設定介面、核可邏輯判斷及最終狀態更新。 | C-FR-005 |
| C-MOD-005 | 匯出與報告模組 | 生成研究摘要檔案，包含特定時間點的快照內容。 | C-FR-006 |

### C.10 介面清單

| ID | 介面 | 用途 | 功能 | 元件 | 視窗 |
|---|---|---|---|---|---|
| C-UI-001 | 標記編輯器 (Marking Editor) | 研究員進行逐字稿標記與靜態狀態設定 | C-FR-001、C-FR-002 | C-CMP-001、C-CMP-002、C-CMP-003、C-CMP-004、C-CMP-005 | desktop 1440x900 |
| C-UI-002 | 時間軸快照視圖 (Timeline View) | PM 或研究員瀏覽不同時間點的狀態快照與演變 | C-FR-003 | C-CMP-006、C-CMP-007、C-CMP-008、C-CMP-009 | desktop 1440x900 |
| C-UI-003 | 版本比較與差異視圖 (Diff Viewer) | PM 或研究員比較兩個特定時間點的快照差異 | C-FR-004 | C-CMP-010、C-CMP-011、C-CMP-012 | desktop 1440x900 |
| C-UI-004 | 驗收條件設定與核可流程 (Approval Workflow) | PM 瀏覽快照並設定核可條件以完成改版驗收 | C-FR-005 | C-CMP-013、C-CMP-014、C-CMP-015、C-CMP-016 | desktop 1440x900 |

### C.11 UI/UX 與線框圖

#### C-UI-001 標記編輯器 (Marking Editor)

研究員進行逐字稿標記與靜態狀態設定

```text
+-----------------------------------------------------------------------+
|Header [CMP-001]                                                       |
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
|Toolbar [CMP-003]                                                      |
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
|Editor Canvas [CMP-002]                                                |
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
                                                                         
                                                                         
+-----------------------------------------------------------------------+
|Status Panel [CMP-004]                                                 |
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
|Action Footer [CMP-005]                                                |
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

- **default**：顯示逐字稿內容，標記工具可用，狀態面板顯示當前未產生新快照。
- **loading**：編輯區或狀態面板出現加載轉圈圈，提示「正在驗證授權或讀取歷史版本」(UNKNOWN)。
- **empty**：若無逐字稿資料，顯示空白佔位符與匯入指引 (C-FR-001 background)。
- **error**：授權驗證失敗時，Header 區域顯示錯誤訊息並提供重試按鈕。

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
   "h": 6,
   "component_ids": [
    "C-CMP-001"
   ],
   "note": "包含專案標題、當前版本資訊、最後更新時間戳記"
  },
  {
   "name": "Toolbar",
   "x": 0,
   "y": 6,
   "w": 12,
   "h": 4,
   "component_ids": [
    "C-CMP-003"
   ],
   "note": "包含標記工具選單、授權狀態指示器"
  },
  {
   "name": "Editor Canvas",
   "x": 0,
   "y": 10,
   "w": 12,
   "h": 14,
   "component_ids": [
    "C-CMP-002"
   ],
   "note": "主編輯區域，顯示逐字稿與標記層"
  },
  {
   "name": "Status Panel",
   "x": 0,
   "y": 25,
   "w": 12,
   "h": 4,
   "component_ids": [
    "C-CMP-004"
   ],
   "note": "顯示當前狀態快照摘要、待處理標記數"
  },
  {
   "name": "Action Footer",
   "x": 0,
   "y": 29,
   "w": 12,
   "h": 4,
   "component_ids": [
    "C-CMP-005"
   ],
   "note": "包含「生成快照」、「保存草稿」按鈕"
  }
 ]
}
```
</details>

#### C-UI-002 時間軸快照視圖 (Timeline View)

PM 或研究員瀏覽不同時間點的狀態快照與演變

```text
+-----------------------------------------------------------------+-----+
|Timeline Header [CMP-006]                                              |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
+-----------------------------------------------------------------|-----|
|Timeline Track [CMP-007]                                               |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
|                                                                 |     |
+-----------------------------------------------------------------+-----+
|Context Info [CMP-009]                                                 |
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

- **default**：時間軸顯示所有已生成的快照點，最近版本在最上方。
- **loading**：時間軸區域顯示骨架畫面 (Skeleton)，提示「正在載入版本歷史」(UNKNOWN)。
- **empty**：若未產生任何快照，顯示引導訊息：「尚未生成任何狀態快照，請先進行標記編輯並保存」(INFERRED)。
- **error**：讀取版本歷史失敗時，Timeline Header 顯示錯誤提示。

<details><summary>版面結構資料（可供 Figma 重建）</summary>

```json
{
 "screen_id": "C-UI-002",
 "viewport": "desktop 1440x900",
 "grid": {
  "columns": 12
 },
 "regions": [
  {
   "name": "Timeline Header",
   "x": 0,
   "y": 0,
   "w": 12,
   "h": 5,
   "component_ids": [
    "C-CMP-006"
   ],
   "note": "包含時間軸控制條、版本過濾選項"
  },
  {
   "name": "Timeline Track",
   "x": 0,
   "y": 5,
   "w": 12,
   "h": 30,
   "component_ids": [
    "C-CMP-007"
   ],
   "note": "垂直時間軸，顯示各版本快照的縮略圖與標記變更摘要"
  },
  {
   "name": "Snapshot Detail Pane",
   "x": 12,
   "y": 0,
   "w": 12,
   "h": 35,
   "component_ids": [
    "C-CMP-008"
   ],
   "note": "預設隱藏，點擊時間軸項目後顯示該快照的詳細內容與核可按鈕"
  },
  {
   "name": "Context Info",
   "x": 0,
   "y": 35,
   "w": 12,
   "h": 15,
   "component_ids": [
    "C-CMP-009"
   ],
   "note": "顯示當前選中版本的元資料（如：最後編輯者、標記類型分佈）"
  }
 ]
}
```
</details>

#### C-UI-003 版本比較與差異視圖 (Diff Viewer)

PM 或研究員比較兩個特定時間點的快照差異

```text
+-----------------------------------------------------------------------+
|Diff Controls [CMP-010]                                                |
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
|Diff Content [CMP-011]                                                 |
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
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
|                                                                       |
+-----------------------------------------------------------------------+
|Diff Actions [CMP-012]                                                 |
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

- **default**：顯示 A/B 兩版本的標記差異，相同內容以灰色顯示，新增/刪除標記以綠色/紅色高亮。
- **loading**：Diff Content 區域顯示加載指示器。
- **empty**：若兩版本完全無差異，顯示提示「此期間內無標記狀態變更」。
- **error**：無法讀取某時間點快照時，對應欄位顯示錯誤訊息。

<details><summary>版面結構資料（可供 Figma 重建）</summary>

```json
{
 "screen_id": "C-UI-003",
 "viewport": "desktop 1440x900",
 "grid": {
  "columns": 12
 },
 "regions": [
  {
   "name": "Diff Controls",
   "x": 0,
   "y": 0,
   "w": 12,
   "h": 4,
   "component_ids": [
    "C-CMP-010"
   ],
   "note": "下拉選單選擇要比較的兩個時間點（Snapshot A vs Snapshot B）"
  },
  {
   "name": "Diff Content",
   "x": 0,
   "y": 4,
   "w": 12,
   "h": 18,
   "component_ids": [
    "C-CMP-011"
   ],
   "note": "左右分欄顯示 A/B 兩版本的差異，標記狀態用顏色區分"
  },
  {
   "name": "Diff Actions",
   "x": 0,
   "y": 22,
   "w": 12,
   "h": 4,
   "component_ids": [
    "C-CMP-012"
   ],
   "note": "包含「接受差異」、「拒絕差異」或「合併至新版本」按鈕"
  }
 ]
}
```
</details>

#### C-UI-004 驗收條件設定與核可流程 (Approval Workflow)

PM 瀏覽快照並設定核可條件以完成改版驗收

```text
+-----------------------------------------------------------------------+
|Approval Header [CMP-013]                                              |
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
|Conditions Form [CMP-014]                                              |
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
|Snapshot Preview [CMP-015]                                             |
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
|Approval Footer [CMP-016]                                              |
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

- **default**：顯示驗收條件編輯器與快照預覽，等待 PM 操作。
- **loading**：提交核可請求時，Footer 區域顯示處理中狀態。
- **empty**：若無待核可項目，Header 提示「目前無待審版本」。
- **success**：核可成功後，顯示 Success Toast 並自動跳轉至時間軸下一版本 (INFERRED)。
- **error**：驗證條件不合法時，Conditions Form 區域顯示具體錯誤訊息。

<details><summary>版面結構資料（可供 Figma 重建）</summary>

```json
{
 "screen_id": "C-UI-004",
 "viewport": "desktop 1440x900",
 "grid": {
  "columns": 12
 },
 "regions": [
  {
   "name": "Approval Header",
   "x": 0,
   "y": 0,
   "w": 12,
   "h": 5,
   "component_ids": [
    "C-CMP-013"
   ],
   "note": "顯示當前待核可版本編號、提案者資訊"
  },
  {
   "name": "Conditions Form",
   "x": 0,
   "y": 5,
   "w": 12,
   "h": 30,
   "component_ids": [
    "C-CMP-014"
   ],
   "note": "可編輯的驗收條件清單（如：必須包含特定標記、禁止某類標籤）"
  },
  {
   "name": "Snapshot Preview",
   "x": 0,
   "y": 35,
   "w": 12,
   "h": 20,
   "component_ids": [
    "C-CMP-015"
   ],
   "note": "預覽即將被核可的快照內容"
  },
  {
   "name": "Approval Footer",
   "x": 0,
   "y": 55,
   "w": 12,
   "h": 4,
   "component_ids": [
    "C-CMP-016"
   ],
   "note": "包含「核可此版本」、「退回修改」按鈕"
  }
 ]
}
```
</details>

#### 元件

| ID | 元件 | 類型 | 說明 | 狀態 | 互動 | Token |
|---|---|---|---|---|---|---|
| C-CMP-001 | Project Header Bar | header | 頂部導航與專案識別區域，顯示專案名稱、當前版本時間戳記。 | default、loading、error | 點擊可切換專案 (若多專案支援) | color-primary-text、color-bg-header、font-heading |
| C-CMP-002 | Static Editor Canvas | editor | 主內容編輯區，以靜態模式顯示逐字稿與標記層，禁止即時協作衝突。 | default、empty、error | 點擊文本選擇、拖拽標記工具至文本上 | color-bg-editor、color-highlight-mark、font-body |
| C-CMP-003 | Marking Toolbar | toolbar | 包含標記類型選單（如：關鍵發現、排除、待確認）、授權驗證狀態指示器。 | default、disabled | 點擊工具選擇模式，懸停顯示說明 | icon-set-marking、color-status-authorized |
| C-CMP-004 | Status Summary Panel | panel | 顯示當前編輯檔的狀態快照摘要、待處理標記數量統計。 | default、loading、empty | 點擊可快速跳轉至時間軸 | color-info-bg、font-caption |
| C-CMP-005 | Action Footer | footer | 底部操作列，包含「生成快照」、「保存草稿」等按鈕。 | default、disabled | 點擊觸發版本快照生成流程 (C-FR-002) | btn-primary、btn-secondary |
| C-CMP-006 | Timeline Controls | control-group | 時間軸頂部控制組，包含日期範圍過濾、版本排序選項。 | default | 下拉選單選擇時間範圍 | input-select |
| C-CMP-007 | Timeline Track | scrollable-list | 垂直捲動的時間軸軌道，顯示各快照點的時間戳記與縮略圖。 | default、loading、empty | 點擊列表項開啟詳細預覽 (UI-2 的 Snapshot Detail Pane) | component-timeline-item |
| C-CMP-008 | Snapshot Detail Viewer | modal-panel | 時間軸項目點擊後彈出的詳細預覽區，顯示該快照完整內容。 | default、loading | 關閉按鈕、導航至上一/下一版本 | font-detail |
| C-CMP-009 | Context Info Bar | info-bar | 顯示當前選中版本的元資料（編輯者、時間、標記分佈）。 | default | 無 | font-caption |
| C-CMP-010 | Diff Selector | control-group | 用於選擇兩個時間點進行比較的控件組。 | default | 雙下拉選單同步更新 | input-select |
| C-CMP-011 | Diff Content View | view-container | 顯示 A/B 版本差異的容器，使用顏色區分新增/刪除。 | default、empty | 點擊差異區塊可選取並操作 | color-diff-add、color-diff-del |
| C-CMP-012 | Diff Actions Bar | action-bar | 版本比較結果下方的操作按鈕列。 | default | 點擊接受/拒絕差異 | btn-danger、btn-success |
| C-CMP-013 | Approval Header | header | 驗收流程的頂部標題與版本資訊。 | default | 無 | font-heading |
| C-CMP-014 | Conditions Form | form | 可編輯的驗收條件輸入區（文字、標籤限制等）。 | default、error | 輸入驗證、刪除條件行 | input-text、btn-remove |
| C-CMP-015 | Snapshot Preview Pane | preview-container | 預覽即將核可的快照內容縮圖或簡化版。 | default | 無 | color-bg-preview |
| C-CMP-016 | Approval Footer | footer | 核可流程底部的最終確認與執行按鈕。 | default | 點擊提交核可請求 | btn-primary |

### C.12 外觀（Design Tokens）

採用冷靜、專業的工業藍灰配色，強調「靜態」與「審計」的嚴謹感。時間軸使用明確的時間刻度與色塊區分版本，避免即時協作的動態感（如呼吸燈效），符合方案 C 的策略。高亮標記使用暖色（黃/橙）以在冷色背景中突出研究重點，同時不造成視覺干擾。

**色彩**

| Token | 值 |
|---|---|
| bg-app | #F5F7FA |
| bg-surface | #FFFFFF |
| text-primary | #1A202C |
| text-secondary | #718096 |
| primary-action | #3182CE |
| secondary-action | #4A5568 |
| status-confirmed | #48BB78 |
| status-pending | #ED8936 |
| status-error | #E53E3E |
| diff-add | #C6F6D5 |
| diff-del | #FED7D7 |
| highlight-mark | #FEF3C7 |

**字體**

| Token | 值 |
|---|---|
| font-family | Inter, system-ui, -apple-system, sans-serif |
| font-heading | Inter / 20px / 600 |
| font-body | Inter / 14px / 400 |
| font-caption | Inter / 12px / 400 |

**間距**

| Token | 值 |
|---|---|
| space-xs | 4px |
| space-sm | 8px |
| space-md | 16px |
| space-lg | 24px |
| space-xl | 32px |

**圓角**

| Token | 值 |
|---|---|
| radius-sm | 4px |
| radius-md | 8px |
| radius-lg | 12px |

**陰影**

| Token | 值 |
|---|---|
| shadow-sm | 0 1px 2px rgba(0,0,0,0.05) |
| shadow-md | 0 4px 6px rgba(0,0,0,0.1) |

### C.13 使用者流程

#### C-FLOW-001 研究員標記與生成快照流程（功能：C-FR-001、C-FR-002）

```mermaid
flowchart TD
  C_FLOW_001_S1["Researcher：匯入逐字稿並完成授權驗證<br/>C-UI-001"]
  C_FLOW_001_S2["Researcher：使用標記工具在文本上進行標記（靜態模式）<br/>C-UI-001"]
  C_FLOW_001_S3["Researcher：點擊「生成快照」按鈕，系統自動帶入當前時間戳記並保存狀態<br/>C-UI-001"]
  C_FLOW_001_S4["System：生成新版本快照並更新時間軸"]
  C_FLOW_001_S1 --> C_FLOW_001_S2
  C_FLOW_001_S2 --> C_FLOW_001_S3
  C_FLOW_001_S3 --> C_FLOW_001_S4
```

1. Researcher：匯入逐字稿並完成授權驗證（C-UI-001）
2. Researcher：使用標記工具在文本上進行標記（靜態模式）（C-UI-001）
3. Researcher：點擊「生成快照」按鈕，系統自動帶入當前時間戳記並保存狀態（C-UI-001）
4. System：生成新版本快照並更新時間軸

#### C-FLOW-002 PM 瀏覽與核可版本流程（功能：C-FR-003、C-FR-004、C-FR-005）

```mermaid
flowchart TD
  C_FLOW_002_S1["PM：進入時間軸視圖，瀏覽不同時間點的快照演變<br/>C-UI-002"]
  C_FLOW_002_S2["PM：點擊特定時間點進入詳細預覽，或選擇兩個版本進行比較<br/>C-UI-003"]
  C_FLOW_002_S3["PM：查看差異（如有）並進入驗收條件設定頁面<br/>C-UI-004"]
  C_FLOW_002_S4["PM：設定或修改驗收條件（如：必須包含標記 A，禁止標記 B）<br/>C-UI-004"]
  C_FLOW_002_S5["PM：點擊「核可」按鈕，系統記錄核可決策並生成新的正式版本快照<br/>C-UI-004"]
  C_FLOW_002_S6["System：更新時間軸，顯示最新核可狀態"]
  C_FLOW_002_S1 --> C_FLOW_002_S2
  C_FLOW_002_S2 --> C_FLOW_002_S3
  C_FLOW_002_S3 --> C_FLOW_002_S4
  C_FLOW_002_S4 --> C_FLOW_002_S5
  C_FLOW_002_S5 --> C_FLOW_002_S6
```

1. PM：進入時間軸視圖，瀏覽不同時間點的快照演變（C-UI-002）
2. PM：點擊特定時間點進入詳細預覽，或選擇兩個版本進行比較（C-UI-003）
3. PM：查看差異（如有）並進入驗收條件設定頁面（C-UI-004）
4. PM：設定或修改驗收條件（如：必須包含標記 A，禁止標記 B）（C-UI-004）
5. PM：點擊「核可」按鈕，系統記錄核可決策並生成新的正式版本快照（C-UI-004）
6. System：更新時間軸，顯示最新核可狀態

### C.14 系統與資料流

本系統採用 Git-like 版本控制架構，核心為「標記 - 快照生成 - 比較」的離線協作模式。前端為單頁應用程式 (SPA)，透過 API Gateway 與後端服務溝通；資料庫設計為圖形化或關聯式結構以儲存版本鏈；無即時 WebSocket 連線機制，改為批次處理與時間軸查詢。

| 系統元件 | 職責 | 技術 | 狀態 |
|---|---|---|---|
| Web Client (React/Vue) | 提供 C-UI-001 標記編輯器、C-UI-002 時間軸視圖等介面，處理使用者輸入與本地暫存。 | React/TypeScript + Tailwind CSS | PROPOSED |
| API Gateway | 統一入口，處理身份驗證、權限檢查 (CON-001) 與請求路由。 | Kong / Nginx + OAuth2/JWT | PROPOSED |
| Text Processing Service | 處理逐字稿匯入 (C-FR-001)、文本分割、標記解析與快照生成。 | Python/Go + NLP Library (spaCy) | PROPOSED |
| Version Control Service | 管理版本樹狀結構、時間戳記索引與差異計算 (Diff)。 | Internal Git-like Engine or PostgreSQL with JSONB/Tree structure | PROPOSED |
| Document Storage | 儲存逐字稿、快照文件與授權憑證。 | S3 / MinIO | PROPOSED |
| Audit Log Service | 記錄所有操作以符合法規審計需求 (CON-001)。 | Elasticsearch / PostgreSQL logs table | PROPOSED |

- 瀏覽器 → API Gateway：POST /auth/login 驗證研究者身份。
- 瀏覽器 → Text Processing Service：上傳已授權的逐字稿檔案 (C-FR-001)。
- Text Processing Service → Document Storage：儲存原始逐字稿與授權憑證 (CON-001)。
- 瀏覽器 → Version Control Service：提交標記變更，觸發時間戳記快照生成。
- Version Control Service → API Gateway：返回新版本的狀態 ID 與預覽連結。
- 瀏覽器 → Version Control Service：查詢特定時間點的快照內容 (C-UI-002)。
- API Gateway → Text Processing Service：請求計算兩版本間的差異 (C-FR-004)。
- Text Processing Service → 瀏覽器：返回 Diff Viewer 渲染資料 (C-UI-003)。
- 瀏覽器 → API Gateway：提交 PM 核可動作與驗收條件設定 (C-FR-005)。
- API Gateway → Audit Log Service：記錄核可決策與操作人資訊。

### C.15 資料規格

**C-DATA-001 UserSession**：記錄當前使用者登入狀態與權限範圍，確保只處理已授權資料。（功能：C-FR-001）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| userId | UUID | 是 | 使用者唯一識別碼 |
| role | Enum[Researcher, PM] | 是 | 角色：研究員或專案經理 |
| projectId | UUID | 是 | 關聯的研究專案 ID |

**C-DATA-002 TranscriptRecord**：儲存已授權的逐字稿內容及其元資料，包含授權狀態標記。（功能：C-FR-001）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| recordId | UUID | 是 | 逐字稿記錄 ID |
| content | Text | 是 | 逐字稿文字內容 |
| sourceFileUrl | String | 是 | 原始檔案儲存位置 (S3 Key) |
| authorizationStatus | Enum[Authorized, Pending, Rejected] | 是 | 授權狀態，嚴格遵守 CON-001 |
| createdAt | Timestamp | 是 | 匯入時間 |

**C-DATA-003 MarkingSnapshot**：版本控制核心實體，儲存特定時間點的標記狀態快照。（功能：C-FR-003）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| snapshotId | UUID | 是 | 快照唯一識別碼 |
| versionHash | String | 是 | 版本樹狀結構的 Hash 值 |
| timestamp | Timestamp | 是 | 系統自動生成的時間戳記 |
| contentPointer | UUID | 是 | 指向 DATA-2 的逐字稿記錄 ID |
| markingsData | JSON | 是 | 該快照下的所有標記段落資訊 |

**C-DATA-004 ApprovalWorkflow**：管理 PM 核可流程、驗收條件與最終決策狀態。（功能：C-FR-005）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| workflowId | UUID | 是 | 工作流 ID |
| currentSnapshotId | UUID | 是 | 當前待核可的快照 ID |
| acceptanceCriteria | JSON | 否 | PM 設定的驗收條件 |
| status | Enum[Draft, PendingApproval, Approved, Rejected] | 是 | 工作流狀態 |
| approvedBy | UUID | 否 | 核可者 ID (DATA-1.userId) |
| approvedAt | Timestamp | 否 | 核可時間 |

**C-DATA-005 DiffReport**：儲存版本比較結果，供 C-UI-003 渲染使用。（功能：C-FR-004）

| 欄位 | 型別 | 必填 | 說明 |
|---|---|---|---|
| diffId | UUID | 是 | 差異報告 ID |
| fromSnapshotId | UUID | 是 | 起始快照 |
| toSnapshotId | UUID | 是 | 結束快照 |
| diffData | JSON | 是 | 差異片段列表 (Added/Removed/Modified) |

### C.16 初步技術

| 領域 | 選擇 | 理由 | 狀態 |
|---|---|---|---|
| Frontend Framework | React 18 + TypeScript | 生態系成熟，適合處理複雜的 UI 狀態管理與時間軸視圖 (C-UI-002)，且能輕鬆實現 SPA。 | PROPOSED |
| Backend Language | Go | 適合處理高併發的檔案上傳與文本處理任務，記憶體效率高。 | PROPOSED |
| Database | PostgreSQL 16 with JSONB extension | 支援複雜關聯查詢 (版本樹)、時間範圍查詢 (TIME INDEX) 及儲存非結構化的標記數據。 | PROPOSED |
| Object Storage | MinIO (Self-hosted S3 compatible) | 自託管解決方案，符合內部部署或隱私法規要求，可安全儲存逐字稿與快照。 | PROPOSED |
| NLP Processing | spaCy (Python) | 輕量且高效的名詞實體識別與段落分塊，適合處理逐字稿標記。 | PROPOSED |
| Version Control Engine | Custom Git-like Logic (Go) | 需自定義版本合併邏輯以符合「靜態快照」需求，而非直接使用 Git 客戶端。 | PROPOSED |

### C.17 驗收標準

| ID | 功能 | Given | When | Then |
|---|---|---|---|---|
| C-AC-001 | C-FR-001 | 使用者上傳一個新的訪談逐字稿檔案。 | 系統執行驗證邏輯時， | 若檔案來源未獲授權，系統應拒絕匯入並顯示錯誤訊息；若已授權，則成功建立初版快照並記錄時間戳記。 |
| C-AC-002 | C-FR-002 | 研究員在逐字稿上選取一段文字並點擊「標記」按鈕。 | 系統處理該操作時， | 標記動作完成後，系統立即生成包含該標記狀態的新版本快照，且介面不顯示即時同步給他人的提示（符合靜態協作模式）。 |
| C-AC-003 | C-FR-004 | PM 選擇兩個不同時間點的快照並進入比較模式。 | 系統渲染差異視圖時， | 介面應清晰顯示兩版本間標記的增減差異，且 PM 可基於此視覺化資訊做出核可決定。 |
| C-AC-004 | C-FR-005 | PM 在特定快照上設定驗收條件並點擊「核可」按鈕。 | 系統處理核可請求時， | 若所有驗收條件滿足，系統應更新狀態為「已核可」並生成最終版本快照；若未滿足，則顯示未通過原因。 |
| C-AC-005 | C-FR-003 | 使用者開啟時間軸視圖並拖曳滑塊至特定時間點。 | 系統切換視圖時， | 主顯示區應即時更新為該時間點的快照內容，包含當時所有的標記狀態與驗收紀錄。 |

### C.18 風險與可行性

| ID | 風險 | 可能性 | 影響 | 緩解 | 狀態 |
|---|---|---|---|---|---|
| C-RISK-001 | 使用者忘記手動保存或重新整理導致標記遺失，因為系統無即時同步機制。 | medium | high | 在 C-UI-001 增加自動離線存檔提示與本地 IndexedDB 暫存功能；定期觸發快照生成任務。 | PROPOSED |
| C-RISK-002 | 大量歷史快照導致資料庫膨脹，影響查詢效能 (C-UI-002 時間軸)。 | medium | medium | 採用分頁加載時間軸；設定策略性自動清理過舊且無變更的快照版本。 | PROPOSED |
| C-RISK-003 | 未嚴格執行 CON-001 導致未經授權錄音被處理，違反法律限制。 | low | critical | 在 API Gateway 層面強制驗證 Authorization Header；資料庫設計加入 `authorizationStatus` 欄位，未通過者禁止進入後續流程。 | CONFIRMED |
| C-RISK-004 | PM 核可流程過於繁瑣，延誤專案交付時間 (GOAL-001)。 | medium | medium | 優化 C-FR-005 介面，提供預設驗收條件模板；允許 PM 一鍵核可符合特定快照的改版。 | PROPOSED |

- 成本估算：$80,000 - $150,000 USD (Initial Development)［INFERRED］
- 工期估算：4 - 6 Months［INFERRED］
- 團隊：2 Backend Engineers, 1 Frontend Engineer, 1 DevOps/Security Specialist
- 估算依據：估算基於中小型專案團隊，不含第三方 API 費用。工期包含需求分析、原型設計、開發、測試與部署。成本範圍考慮了自託管基礎設施的初期建置成本，未計入長期雲端運算費。

### C.19 開發範圍及順序

| 順序 | 階段 | 目標 | 功能 |
|---|---|---|---|
| 1 | 基礎建設與匯入 | 建立檔案上傳與授權驗證機制，確保符合 CON-001。 | C-FR-001 |
| 2 | 核心標記功能 | 實作靜態標記編輯器與快照生成邏輯，滿足 REQ-001。 | C-FR-002、MOD-2 |
| 3 | PM 核可視圖 | 提供時間軸與版本比較功能，支援 PM 進行非即時協作審核。 | C-FR-003、C-FR-004、MOD-3 |
| 4 | 驗收流程整合 | 實作驗收條件設定與核可邏輯，滿足 REQ-002。 | C-FR-005、MOD-4 |
| 5 | 匯出功能 | 提供研究摘要匯出能力，滿足 REQ-003。 | C-FR-006、MOD-5 |

**範圍外**：多人同時在線即時編輯（Real-time Collaborative Editing）；自動生成文字摘要（AI Summarization）；自動招募受訪者功能；非網頁版的桌面應用程式（如 Native Desktop App）

### C.20 追溯與設計依據

| REQ | FR | UI | CMP | AC |
|---|---|---|---|---|
| REQ-001 | C-FR-001 | C-UI-001 | C-CMP-001、C-CMP-002、C-CMP-003、C-CMP-004、C-CMP-005 | C-AC-001 |
| REQ-001 | C-FR-002 | C-UI-001 | C-CMP-001、C-CMP-002、C-CMP-003、C-CMP-004、C-CMP-005 | C-AC-002 |
| REQ-002 | C-FR-004 | C-UI-003 | C-CMP-010、C-CMP-011、C-CMP-012 | C-AC-003 |
| REQ-002 | C-FR-005 | C-UI-004 | C-CMP-013、C-CMP-014、C-CMP-015、C-CMP-016 | C-AC-004 |
| REQ-003 | C-FR-006 |  |  |  |

| 決策 | 內容 | 理由 | 替代方案 | 需求 |
|---|---|---|---|---|
| C-DEC-001 | 採用「標記 - 快照」模式而非即時協作 (WebSocket) 以符合靜態策略。 | 滿足 SRC-001 縮短衝突解決成本的需求，且符合方案 C 的核心定義。 | 即時雙向綁定編輯器 (增加衝突處理複雜度)；完全離線檔案系統 (無法跨裝置同步) | REQ-001 |
| C-DEC-002 | 前端以網頁版為主，不開發原生 App。 | 符合 CON-002 平台限制，降低開發與維護成本。 | 開發 iOS/Android App (增加 FBD-001 風險或需額外授權)；Hybrid App |  |
| C-DEC-003 | 資料庫設計需包含完整的時間軸索引以支援 C-UI-002。 | 必須快速檢索特定時間點的快照狀態，這是版本控制導向的核心功能。 | 僅儲存當前狀態 (無法回溯)；使用外部文件系統存檔 (查詢效能差) |  |
| C-DEC-004 | 嚴格實施上傳前的授權驗證，未通過者直接拒絕並記錄審計日誌。 | 符合 CON-001 法律硬限制，避免後端處理非法數據的風險。 | 先存檔再審查 (增加儲存成本與管理負擔)；信任使用者輸入 |  |

## 待確認與決策項目

- 缺失（normal）constraints.budget：未提供預算限制
- 缺失（normal）constraints.deadline：未提供期限限制
- 方案 A 的成本／工期為 UNKNOWN，需補資料確認
- 方案 B 的成本／工期為 INFERRED，需補資料確認
- 方案 C 的成本／工期為 INFERRED，需補資料確認

## 程式驗證結果

結果：通過

| 嚴重度 | 方案 | 代碼 | 說明 |
|---|---|---|---|
| warning | A | BAD_LAYOUT | A-UI-001 區塊「版本比較浮動視窗」超出 12 欄網格（x=10, w=3） |
| warning | A | UNKNOWN_REQ_REF | A-DEC-001 引用不存在的需求 ['A-FR-004'] |
| warning | B | DANGLING_REF | 開發階段「基礎架構與資料匯入」引用不存在的功能 ['MOD-1'] |
| warning | B | DANGLING_REF | 開發階段「檢索引擎整合」引用不存在的功能 ['MOD-3'] |
| warning | B | DANGLING_REF | 開發階段「PM 審核介面開發」引用不存在的功能 ['MOD-4'] |
| warning | C | DANGLING_REF | 開發階段「核心標記功能」引用不存在的功能 ['MOD-2'] |
| warning | C | DANGLING_REF | 開發階段「PM 核可視圖」引用不存在的功能 ['MOD-3'] |
| warning | C | DANGLING_REF | 開發階段「驗收流程整合」引用不存在的功能 ['MOD-4'] |
| warning | C | DANGLING_REF | 開發階段「匯出功能」引用不存在的功能 ['MOD-5'] |
| warning | C | BAD_LAYOUT | C-UI-002 區塊「Snapshot Detail Pane」超出 12 欄網格（x=12, w=12） |

## 機器可讀規格

以下 JSON 與本文件及同批 PDF 同源，可直接解析。

<!-- canonical-spec:begin -->
```json
{
 "document_title": "產品設計預案",
 "stage": "for_selection",
 "stage_label": "測試產物（隔離測試，非正式結果）：已通過兩道管理審核，可供使用者審核與挑選",
 "is_test": true,
 "generated_at": "2026-12-20T15:22:57+08:00",
 "project_id": "P-TEST",
 "task_id": "T-001",
 "research_version": "R1",
 "spec_version": 1,
 "spec_fingerprint": "6af990ce936dba36",
 "set_version": 1,
 "set_fingerprint": "5d8b92614732dae0",
 "llm_model": "qwen3.5:9b",
 "gates": [
  {
   "gate": 1,
   "status": "通過",
   "reviewer_kind": "test_double",
   "reviewer_label": "測試替身（非正式審核）",
   "score": null,
   "request_id": "REV-555fbfad1b14",
   "decided_at": "2026-12-20T15:12:52+08:00",
   "comments": ""
  },
  {
   "gate": 2,
   "status": "通過",
   "reviewer_kind": "test_double",
   "reviewer_label": "測試替身（非正式審核）",
   "score": 92.0,
   "request_id": "REV-0648d6446932",
   "decided_at": "2026-12-20T15:22:57+08:00",
   "comments": ""
  }
 ],
 "common_spec": {
  "schema_version": "1.0",
  "project_id": "P-TEST",
  "task_id": "T-001",
  "research_version": "R1",
  "spec_version": 1,
  "product_goals": [
   {
    "id": "GOAL-001",
    "text": "縮短研究到交付時間",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ]
   }
  ],
  "target_users": [
   {
    "id": "USR-001",
    "text": "UX 研究員",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ]
   }
  ],
  "requirements": [
   {
    "id": "REQ-001",
    "text": "研究員可匯入訪談逐字稿並標記片段",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "priority": "must"
   },
   {
    "id": "REQ-002",
    "text": "PM 可核可改版方向與驗收條件",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "priority": "must"
   },
   {
    "id": "REQ-003",
    "text": "可匯出研究摘要",
    "status": "INFERRED",
    "source_ids": [
     "SRC-001"
    ],
    "priority": "should"
   }
  ],
  "optional_features": [],
  "forbidden_features": [
   {
    "id": "FBD-001",
    "text": "自動招募受訪者",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "keywords": [
     "招募"
    ]
   }
  ],
  "constraints": [
   {
    "id": "CON-001",
    "text": "只能處理已授權的錄音與逐字稿",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "category": "legal",
    "hard": true
   },
   {
    "id": "CON-002",
    "text": "以網頁版為主",
    "status": "CONFIRMED",
    "source_ids": [
     "SRC-001"
    ],
    "category": "platform",
    "hard": true
   }
  ],
  "glossary": [
   {
    "term": "逐字稿",
    "english": "Transcript",
    "definition": "訪談文字紀錄",
    "aliases": [],
    "source_ids": [
     "SRC-001"
    ]
   }
  ],
  "research_findings": [],
  "open_issues": [],
  "missing": [
   {
    "field": "constraints.budget",
    "severity": "normal",
    "message": "未提供預算限制"
   },
   {
    "field": "constraints.deadline",
    "severity": "normal",
    "message": "未提供期限限制"
   }
  ],
  "conflicts": [],
  "source_ids": [
   "SRC-001"
  ],
  "created_at": "2026-12-20T15:12:52+08:00"
 },
 "proposals": [
  {
   "proposal_id": "A",
   "version": 1,
   "strategy": {
    "key": "A",
    "name": "片段式協作編輯器",
    "strategy": "將核心流程聚焦於「逐字稿內嵌標記」，提供類似文檔編輯器的即時介面，讓研究員在閱讀原文時直接圈選並註解。PM 透過同一個視窗的「版本比較模式」進行核對與改版方向確認。\nrationale：此設計嚴格對應 REQ-001 (must) 的標記需求與 CON-002 (platform) 的網頁限制，同時利用 SRC-001 中縮短時間的目標，將資料處理方式從「預先整理」改為「流式互動」。\ntradeoffs：開發需投入前端即時渲染效能（CONFIRMED），且無法像後端批處理般支援超長檔案的自動摘要生成（UNKNOWN）。\ndifferentiators：【介面】採用單頁應用 (SPA) 結構，文字與標記層疊顯示；【流程】研究員標記即為資料產出，無需額外匯出步驟；【架構】資料庫設計以「片段 (Segment)」為核心單元而非整篇文件。\nbest_for：適合訪談逐字稿較短（<10 頁）、需要即時團隊腦力激盪與快速定稿的情境。",
    "rationale": "直接對應 REQ-001 (must) 的標記需求與 CON-002 (platform) 的網頁限制，同時利用 SRC-001 中縮短時間的目標，將資料處理方式從「預先整理」改為「流式互動」。",
    "tradeoffs": [
     "開發需投入前端即時渲染效能（CONFIRMED）",
     "無法像後端批處理般支援超長檔案的自動摘要生成（UNKNOWN）"
    ],
    "differentiators": [
     "介面：單頁應用 (SPA) 結構，文字與標記層疊顯示",
     "流程：研究員標記即為資料產出，無需額外匯出步驟",
     "架構：資料庫設計以「片段 (Segment)」為核心單元而非整篇文件"
    ],
    "best_for": "適合訪談逐字稿較短（<10 頁）、需要即時團隊腦力激盪與快速定稿的情境。"
   },
   "core": {
    "overview": "本方案「片段式協作編輯器」採用單頁應用 (SPA) 架構，將研究員的標記動作直接內嵌於逐字稿閱讀介面中，實現流式互動式資料產出。此設計讓研究員在閱讀原文時即可即時圈選並註解，同時提供版本比較模式供產品經理 (PM) 核對改版方向，確保符合縮短研究時程的目標。相較於其他方案，本方案捨棄了後端索引搜尋與靜態快照機制，專注於「文字與標記層疊顯示」的即時編輯體驗。",
    "goals": [
     "實現研究員在逐字稿內直接進行標記與註解的流式互動流程。",
     "提供 PM 透過同一視窗即可進行的版本比較與改版方向確認功能。",
     "確保系統僅處理已授權檔案並在純網頁環境下運作。"
    ],
    "target_users": [
     "UX 研究員（負責訪談逐字稿的標記與註解）",
     "產品經理 (PM)（負責核可改版方向與驗收條件）"
    ],
    "features": [
     {
      "id": "A-FR-001",
      "title": "逐字稿匯入與渲染",
      "description": "支援上傳或連結已授權的訪談逐字稿檔案，並以單頁應用方式即時渲染文字內容。",
      "req_ids": [
       "REQ-001"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "A-FR-002",
      "title": "即時標記與註解工具",
      "description": "在渲染的逐字稿上提供高亮、圈選功能，允許研究員直接在文字層疊顯示標記並輸入註解內容。",
      "req_ids": [
       "REQ-001"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "A-FR-003",
      "title": "版本比較視窗模式",
      "description": "提供專用的「版本比較模式」，讓 PM 在同一介面查看不同版本的標記狀態差異並確認改版方向。",
      "req_ids": [
       "REQ-002"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "A-FR-004",
      "title": "片段 (Segment) 資料庫結構",
      "description": "後端以「片段」為核心儲存單元，而非整篇文件，以支援流式互動編輯與即時同步。",
      "req_ids": [
       "REQ-001"
      ],
      "priority": "must",
      "kind": "background",
      "status": "CONFIRMED"
     },
     {
      "id": "A-FR-005",
      "title": "標記狀態即時同步",
      "description": "研究員的標記動作即時更新至伺服器，確保團隊成員可看到最新進度（在網頁瀏覽器限制下）。",
      "req_ids": [
       "REQ-001"
      ],
      "priority": "must",
      "kind": "background",
      "status": "PROPOSED"
     }
    ],
    "acceptance": [
     {
      "id": "A-AC-001",
      "feature_id": "A-FR-001",
      "given": "使用者上傳一個已授權的訪談逐字稿檔案。",
      "when": "系統完成檔案解析與渲染。",
      "then": "逐字稿文字正確顯示在單頁應用介面中，且無錯誤訊息。"
     },
     {
      "id": "A-AC-002",
      "feature_id": "A-FR-002",
      "given": "使用者在已渲染的逐字稿上選取一段文字並執行標記動作。",
      "when": "系統處理該輸入。",
      "then": "該段文字被高亮顯示，且註解框即時出現在文字層之上，內容可編輯。"
     },
     {
      "id": "A-AC-003",
      "feature_id": "A-FR-003",
      "given": "PM 開啟版本比較模式並選擇兩個不同版本的標記片段。",
      "when": "系統執行比較演算法。",
      "then": "介面以視覺化方式（如側邊欄或高亮差異）顯示兩版本間的標記新增、刪除或修改內容，且 PM 可勾選確認改版方向。"
     },
     {
      "id": "A-AC-004",
      "feature_id": "A-FR-004",
      "given": "系統儲存一個新的標記片段。",
      "when": "資料庫查詢該片段資料。",
      "then": "資料以「片段 (Segment)」為單位儲存，而非依附於整篇文件記錄。"
     },
     {
      "id": "A-AC-005",
      "feature_id": "A-FR-005",
      "given": "使用者 A 完成標記動作。",
      "when": "系統透過 WebSocket 或 HTTP Long Polling 更新使用者 B 的畫面（在瀏覽器限制允許範圍內）。",
      "then": "使用者 B 的介面即時反映該標記變更，無需手動重新整理頁面。"
     }
    ],
    "nfrs": [
     {
      "id": "A-NFR-001",
      "category": "效能",
      "scenario": "在逐字稿文字上覆蓋大量標記層時，介面渲染不卡頓。",
      "metric": "頁面滾動延遲 (Scroll Latency)",
      "target": "< 16ms (60fps) 或 UNKNOWN (視瀏覽器效能而定)",
      "verification": "在標準 Chrome/Firefox/Safari 瀏覽器上進行壓力測試，觀察 FPS 是否穩定。",
      "status": "PROPOSED"
     },
     {
      "id": "A-NFR-002",
      "category": "相容性",
      "scenario": "系統在主流網頁瀏覽器上運作。",
      "metric": "瀏覽器支援度",
      "target": "支援最新兩個版本的 Chrome, Firefox, Safari, Edge",
      "verification": "在測試環境中於上述瀏覽器開啟應用程式，無功能異常。",
      "status": "CONFIRMED"
     },
     {
      "id": "A-NFR-003",
      "category": "安全性",
      "scenario": "處理敏感的研究數據。",
      "metric": "資料存取控制",
      "target": "僅允許透過身分驗證的授權用戶存取已上傳檔案",
      "verification": "嘗試以未授權帳號存取檔案，系統應拒絕並顯示錯誤。",
      "status": "CONFIRMED"
     },
     {
      "id": "A-NFR-004",
      "category": "效能限制",
      "scenario": "處理超長逐字稿（例如超過 10 頁）時的系統穩定性。",
      "metric": "記憶體使用率與渲染速度",
      "target": "效能可能下降，需設定最大單頁渲染長度或採用無限滾動加載策略 (UNKNOWN)",
      "verification": "在極大檔案下測試系統是否當機或過度耗用資源。",
      "status": "INFERRED"
     }
    ],
    "modules": [
     {
      "id": "A-MOD-001",
      "name": "前端渲染引擎 (Frontend Renderer)",
      "responsibility": "負責逐字稿文字的即時渲染、標記層疊顯示與 UI 互動。",
      "feature_ids": [
       "A-FR-001",
       "A-FR-002"
      ]
     },
     {
      "id": "A-MOD-002",
      "name": "版本管理模組 (Version Manager)",
      "responsibility": "負責處理版本比較邏輯、改版方向確認與狀態同步。",
      "feature_ids": [
       "A-FR-003",
       "A-FR-005"
      ]
     },
     {
      "id": "A-MOD-003",
      "name": "資料儲存模組 (Segment Storage)",
      "responsibility": "負責以片段為單位的資料庫設計與存取。",
      "feature_ids": [
       "A-FR-004"
      ]
     }
    ],
    "roadmap": [
     {
      "order": 1,
      "name": "核心編輯功能開發",
      "feature_ids": [
       "A-FR-001",
       "A-FR-002"
      ],
      "goal": "建立基礎的逐字稿渲染與標記介面。"
     },
     {
      "order": 2,
      "name": "版本比較與同步機制開發",
      "feature_ids": [
       "A-FR-003",
       "A-FR-005"
      ],
      "goal": "實現 PM 核可流程與即時狀態更新。"
     },
     {
      "order": 3,
      "name": "後端片段資料庫架構建置",
      "feature_ids": [
       "A-FR-004"
      ],
      "goal": "確保資料結構符合片段化設計原則。"
     }
    ],
    "out_of_scope": [
     "自動生成文件摘要（因受平台限制與流式互動策略，無法進行後端批處理）",
     "自動招募受訪者功能",
     "關鍵字搜尋與倒排索引檢索功能",
     "Git-like 靜態快照歷史回溯視圖"
    ],
    "constraint_compliance": [
     {
      "constraint_id": "CON-001",
      "approach": "系統設計僅允許上傳或連結「已授權」的錄音轉譯文件。在前端匯入與後端儲存時，強制要求檔案必須包含授權證明元資料（如簽署記錄或授權檔），否則拒絕處理。此設計嚴格遵守法律限制，不處理未經授權內容。"
     },
     {
      "constraint_id": "CON-002",
      "approach": "本方案完全採用單頁應用 (SPA) 架構，所有介面與邏輯均透過網頁瀏覽器存取（HTTP/HTTPS），無需安裝原生應用程式或桌面軟體。系統依賴瀏覽器 API 進行渲染與互動，完全符合以網頁版為主之限制。"
     }
    ]
   },
   "ux": {
    "screens": [
     {
      "id": "A-UI-001",
      "name": "逐字稿載入與標記工作區 (Main Workspace)",
      "purpose": "顯示逐字稿內容並允許研究員即時圈選與添加註解，支援版本比較視窗。",
      "feature_ids": [
       "A-FR-001",
       "A-FR-002",
       "A-FR-003"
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
        "name": "頂部導航列",
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 1,
        "component_ids": [
         "A-CMP-001"
        ],
        "note": "包含檔案匯入按鈕、使用者頭像、設定圖示。"
       },
       {
        "name": "左側工具列",
        "x": 0,
        "y": 1,
        "w": 2,
        "h": 11,
        "component_ids": [
         "A-CMP-002"
        ],
        "note": "包含標記類型選擇器（高亮、註解、待辦）、版本切換按鈕。"
       },
       {
        "name": "中央文本區",
        "x": 2,
        "y": 1,
        "w": 8,
        "h": 11,
        "component_ids": [
         "A-CMP-003"
        ],
        "note": "顯示逐字稿內文，文字上層疊標記層。"
       },
       {
        "name": "版本比較浮動視窗",
        "x": 10,
        "y": 2,
        "w": 3,
        "h": 9,
        "component_ids": [
         "A-CMP-004"
        ],
        "note": "PM 使用的版本比較模式，可選取不同版本的標記進行比對。"
       },
       {
        "name": "底部狀態列",
        "x": 0,
        "y": 12,
        "w": 12,
        "h": 1,
        "component_ids": [
         "A-CMP-005"
        ],
        "note": "顯示同步狀態、儲存指示器、片段數量統計。"
       }
      ],
      "states": {
       "default": "逐字稿已載入，文字清晰可讀，標記工具列展開，版本比較視窗預設隱藏或顯示上一個版本差異。",
       "loading": "頂部導航列與底部狀態列顯示旋轉 Loader，中央文本區顯示佔位符骨架屏（Skeleton），標記無法點擊。",
       "empty": "若未匯入檔案，中央文本區顯示「請上傳逐字稿」提示圖示及說明文字，工具列置灰但可點擊選單。",
       "error": "若發生渲染錯誤，底部狀態列出現紅色警示訊息，中央文本區顯示錯誤代碼與重新載入按鈕，標記狀態重置為未處理。"
      },
      "viewport": "desktop 1440x900"
     }
    ],
    "components": [
     {
      "id": "A-CMP-001",
      "name": "頂部導航列 (Top Navigation Bar)",
      "type": "ui",
      "description": "包含檔案匯入按鈕、專案名稱、使用者頭像及系統設定入口。",
      "states": [
       "default",
       "hover",
       "disabled"
      ],
      "interactions": [
       "點擊匯入按鈕觸發檔案選擇器",
       "點擊設定圖示展開設定選單",
       "點擊使用者頭像切換帳號"
      ],
      "tokens": [
       "color_primary",
       "color_text_secondary",
       "font_body"
      ]
     },
     {
      "id": "A-CMP-002",
      "name": "標記工具列 (Annotation Toolbar)",
      "type": "ui",
      "description": "提供選擇不同標記類型（高亮、註解框、待辦事項）的按鈕，以及版本切換控制。",
      "states": [
       "default",
       "active",
       "disabled"
      ],
      "interactions": [
       "點擊按鈕切換當前選中的標記模式",
       "按住滑鼠在文本區拖曳以圈選並應用當前標記"
      ],
      "tokens": [
       "color_primary",
       "color_accent",
       "font_small"
      ]
     },
     {
      "id": "A-CMP-003",
      "name": "可編輯文本層 (Editable Text Layer)",
      "type": "ui",
      "description": "核心顯示區域，以內嵌方式渲染逐字稿，支援滑鼠事件捕捉以進行標記繪製。",
      "states": [
       "default",
       "editing",
       "selected"
      ],
      "interactions": [
       "滑鼠移入文本區啟用標記工具",
       "拖曳滑鼠圈選文字觸發標記預覽",
       "點擊註解氣泡展開編輯器"
      ],
      "tokens": [
       "font_body",
       "color_text_main",
       "shadow_soft"
      ]
     },
     {
      "id": "A-CMP-004",
      "name": "版本比較浮動視窗 (Version Diff Overlay)",
      "type": "ui",
      "description": "PM 使用的特殊視窗，顯示不同時間點的標記差異，支援選擇性接受或拒絕變更。",
      "states": [
       "default",
       "diff_view",
       "conflict"
      ],
      "interactions": [
       "點擊「接受變更」將新標記合併至主文本層",
       "點擊「拒絕變更」保留舊版本並關閉視窗",
       "拖曳視窗調整位置或大小"
      ],
      "tokens": [
       "color_diff_added",
       "color_diff_removed",
       "font_small",
       "radius_medium"
      ]
     },
     {
      "id": "A-CMP-005",
      "name": "狀態指示器列 (Status Indicator Bar)",
      "type": "ui",
      "description": "顯示即時同步狀態、儲存成功/失敗訊息及當前片段統計。",
      "states": [
       "default",
       "syncing",
       "error",
       "success"
      ],
      "interactions": [
       "點擊重試按鈕處理同步錯誤",
       "點擊清除訊息關閉提示"
      ],
      "tokens": [
       "color_status_sync",
       "color_status_error",
       "font_small"
      ]
     }
    ],
    "design_tokens": {
     "colors": {
      "bg_primary": "#FFFFFF",
      "bg_surface_secondary": "#F5F7FA",
      "text_main": "#1A202C",
      "text_secondary": "#718096",
      "primary_action": "#3182CE",
      "accent_highlight": "#ED8936",
      "diff_added": "#48BB78",
      "diff_removed": "#F56565",
      "border_light": "#E2E8F0"
     },
     "typography": {
      "font_body": "Inter, -apple-system, BlinkMacSystemFont, sans-serif",
      "font_heading": "Inter Bold, sans-serif",
      "size_base": "16px",
      "size_small": "14px"
     },
     "spacing": {
      "unit": "8px",
      "gap_small": "4px",
      "gap_medium": "8px",
      "gap_large": "16px"
     },
     "radius": {
      "small": "4px",
      "medium": "8px",
      "large": "12px"
     },
     "shadow": {
      "soft": "0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)"
     },
     "style_notes": "採用極簡主義風格，強調文本的可讀性與標記的視覺層次。使用低飽和度的背景色減少閱讀疲勞，標記顏色（如高亮、註解）採用柔和但可辨別的色系，避免干擾原文。版本比較視窗採用半透明毛玻璃效果以區分主次資訊。"
    },
    "flows": [
     {
      "id": "A-FLOW-001",
      "name": "逐字稿標記與定稿流程 (Researcher Workflow)",
      "feature_ids": [
       "A-FR-001",
       "A-FR-002"
      ],
      "steps": [
       {
        "id": "A-FLOW-001-S1",
        "actor": "研究員",
        "action": "點擊「匯入逐字稿」按鈕並上傳檔案",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-001-S2"
        ]
       },
       {
        "id": "A-FLOW-001-S2",
        "actor": "系統",
        "action": "渲染逐字稿內容至中央文本區，顯示片段結構",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-001-S3"
        ]
       },
       {
        "id": "A-FLOW-001-S3",
        "actor": "研究員",
        "action": "使用滑鼠拖曳圈選特定段落文字",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-001-S4"
        ]
       },
       {
        "id": "A-FLOW-001-S4",
        "actor": "系統",
        "action": "彈出標記預覽浮層，研究員選擇標記類型（高亮/註解）並輸入內容",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-001-S5"
        ]
       },
       {
        "id": "A-FLOW-001-S5",
        "actor": "系統",
        "action": "即時將標記繪製於文本區，並將資料寫入片段資料庫 (Segment DB)",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-001-S6"
        ]
       },
       {
        "id": "A-FLOW-001-S6",
        "actor": "系統",
        "action": "觸發即時同步機制，更新底部狀態列為「已儲存」",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-001-S7"
        ]
       },
       {
        "id": "A-FLOW-001-S7",
        "actor": "研究員",
        "action": "重複標記流程直至完成，或點擊匯出按鈕（若需）",
        "screen_id": "A-UI-001",
        "next": []
       }
      ]
     },
     {
      "id": "A-FLOW-002",
      "name": "版本比較與核對流程 (PM Review Workflow)",
      "feature_ids": [
       "A-FR-003"
      ],
      "steps": [
       {
        "id": "A-FLOW-002-S1",
        "actor": "專案經理 (PM)",
        "action": "點擊主視窗右上角的「版本比較」按鈕",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-002-S2"
        ]
       },
       {
        "id": "A-FLOW-002-S2",
        "actor": "系統",
        "action": "調出 CMP-4 版本比較浮動視窗，載入不同時間點的標記數據並顯示差異",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-002-S3"
        ]
       },
       {
        "id": "A-FLOW-002-S3",
        "actor": "PM",
        "action": "檢視差異列表，決定接受或拒絕特定標記變更",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-002-S4"
        ]
       },
       {
        "id": "A-FLOW-002-S4",
        "actor": "PM",
        "action": "點擊「接受」將新標記合併至主文本層，或「拒絕」並關閉視窗",
        "screen_id": "A-UI-001",
        "next": [
         "A-FLOW-002-S5"
        ]
       },
       {
        "id": "A-FLOW-002-S5",
        "actor": "系統",
        "action": "更新資料庫中的標記狀態，觸發同步機制",
        "screen_id": "A-UI-001",
        "next": []
       }
      ]
     }
    ]
   },
   "system": {
    "architecture": {
     "summary": "本架構採用單頁應用 (SPA) 結構，前端負責即時渲染逐字稿與標記層疊，後端提供片段化資料存取與版本比較服務。系統核心將整篇逐字稿拆解為「片段 (Segment)」單元儲存，以支援低延遲的即時編輯體驗，並透過 WebSocket 實現多人協作同步。",
     "components": [
      {
       "name": "Frontend Rendering Engine",
       "responsibility": "負責逐字稿文字渲染、標記層疊顯示 (Layering)、以及版本比較視窗的 UI 切換邏輯。",
       "technology": "React + Monaco Editor / ContentEditable",
       "status": "PROPOSED"
      },
      {
       "name": "Segment Service API",
       "responsibility": "提供片段 (Segment) 的 CRUD 介面、版本差異比對 (Diff) 計算及標記狀態同步。",
       "technology": "RESTful API / GraphQL",
       "status": "PROPOSED"
      },
      {
       "name": "Real-time Sync Gateway",
       "responsibility": "處理多用戶間的標記即時同步與衝突解決 (CRDT 或 OT 邏輯)。",
       "technology": "WebSocket / Server-Sent Events",
       "status": "PROPOSED"
      },
      {
       "name": "Auth & Access Control Layer",
       "responsibility": "驗證使用者身分，嚴格過濾僅允許存取已授權的錄音與逐字稿資料。",
       "technology": "OAuth2 / JWT",
       "status": "CONFIRMED"
      },
      {
       "name": "Storage Backend",
       "responsibility": "儲存片段化資料、註解內容及版本歷史，支援高併發讀取。",
       "technology": "NoSQL (Document Store)",
       "status": "PROPOSED"
      }
     ],
     "data_flows": [
      "瀏覽器：上傳逐字稿檔案 → API Gateway：驗證權限 (CON-001) → 研究服務：解析並拆分為片段 (Segments)"
     ]
    },
    "data_entities": [
     {
      "id": "A-DATA-001",
      "name": "TranscriptSegment",
      "description": "逐字稿的核心分割單元，包含原始文字、時間戳及相關標記。",
      "fields": [
       {
        "name": "segment_id",
        "type": "UUID",
        "required": true,
        "description": "片段唯一識別碼"
       },
       {
        "name": "content",
        "type": "TEXT",
        "required": true,
        "description": "該片段的原始文字內容"
       },
       {
        "name": "timestamp_start",
        "type": "DATETIME",
        "required": false,
        "description": "起始時間戳"
       },
       {
        "name": "timestamp_end",
        "type": "DATETIME",
        "required": false,
        "description": "結束時間戳"
       },
       {
        "name": "annotations",
        "type": "JSON_ARRAY",
        "required": false,
        "description": "附屬的註解與標記列表 (對應功能 A-FR-002)"
       },
       {
        "name": "version_hash",
        "type": "STRING",
        "required": true,
        "description": "版本控制哈希值，用於版本比較 (A-FR-003)"
       }
      ],
      "feature_ids": [
       "A-FR-001",
       "A-FR-002",
       "A-FR-004"
      ]
     },
     {
      "id": "A-DATA-002",
      "name": "AnnotationRecord",
      "description": "記錄在片段上的註解行為，包含標記者、內容及時間。",
      "fields": [
       {
        "name": "annotation_id",
        "type": "UUID",
        "required": true,
        "description": "註解唯一識別碼"
       },
       {
        "name": "segment_id",
        "type": "UUID",
        "required": true,
        "description": "關聯的片段 ID (DATA-1.segment_id)"
       },
       {
        "name": "author_id",
        "type": "STRING",
        "required": true,
        "description": "標記者使用者 ID"
       },
       {
        "name": "content",
        "type": "TEXT",
        "required": true,
        "description": "註解文字內容"
       },
       {
        "name": "created_at",
        "type": "DATETIME",
        "required": true,
        "description": "建立時間"
       }
      ],
      "feature_ids": [
       "A-FR-002",
       "A-FR-005"
      ]
     },
     {
      "id": "A-DATA-003",
      "name": "VersionComparisonSnapshot",
      "description": "用於 PM 核對改版方向的版本快照。",
      "fields": [
       {
        "name": "snapshot_id",
        "type": "UUID",
        "required": true,
        "description": "快照識別碼"
       },
       {
        "name": "parent_segment_id",
        "type": "UUID",
        "required": true,
        "description": "原始片段 ID"
       },
       {
        "name": "diff_status",
        "type": "ENUM",
        "required": true,
        "description": "差異狀態 (Added/Modified/Deleted)"
       },
       {
        "name": "reviewer_notes",
        "type": "TEXT",
        "required": false,
        "description": "PM 的核對註記"
       }
      ],
      "feature_ids": [
       "A-FR-003"
      ]
     }
    ],
    "tech_stack": [
     {
      "area": "Frontend Framework",
      "choice": "React + TypeScript",
      "reason": "生態系成熟，適合構建複雜的 SPA 即時渲染與狀態管理 (A-UI-001)。",
      "status": "PROPOSED"
     },
     {
      "area": "Database",
      "choice": "MongoDB 或 CouchDB",
      "reason": "適合儲存非結構化的片段資料 (Segment) 與 JSON 格式的註解，且支援高併發讀取。",
      "status": "PROPOSED"
     },
     {
      "area": "Real-time Communication",
      "choice": "WebSocket (Socket.io or raw WS)",
      "reason": "滿足 A-FR-005 即時同步需求，降低延遲感。",
      "status": "PROPOSED"
     },
     {
      "area": "Hosting/Platform",
      "choice": "Web Browser (Client-side rendering) + Cloud Backend",
      "reason": "嚴格遵守 CON-002 網頁版限制，無需安裝桌面軟體。",
      "status": "CONFIRMED"
     }
    ],
    "risks": [
     {
      "id": "A-RISK-001",
      "description": "超長逐字稿導致前端渲染效能下降或記憶體溢出 (UNKNOWN)。",
      "likelihood": "medium",
      "impact": "high",
      "mitigation": "實施分頁載入、虛擬化列表 (Virtualization) 或限制單次加載片段數量。",
      "status": "INFERRED"
     },
     {
      "id": "A-RISK-002",
      "description": "多人同時編輯同一片段產生衝突，無法即時解決 (UNKNOWN)。",
      "likelihood": "medium",
      "impact": "medium",
      "mitigation": "採用 CRDT 算法或引入「最後寫者贏」(LWW) 策略，並提供手動合併介面。",
      "status": "INFERRED"
     },
     {
      "id": "A-RISK-003",
      "description": "違反 CON-001 處理未授權錄音的風險 (CONFIRMED)。",
      "likelihood": "low",
      "impact": "critical",
      "mitigation": "在 API Gateway 層強制驗證每個請求附帶的權限 Token，伺服器端拒絕所有未授權檔案。",
      "status": "CONFIRMED"
     }
    ],
    "estimates": {
     "cost_range": "UNKNOWN",
     "duration_range": "8-12 weeks (INFERRED)",
     "team": "2 Frontend Engineers, 1 Backend Engineer, 1 QA (INFERRED)",
     "basis": "基於 SPA 架構與即時同步功能的複雜度估算，未包含具體人力成本數字。",
     "status": "UNKNOWN"
    },
    "decisions": [
     {
      "id": "A-DEC-001",
      "decision": "採用「片段 (Segment)」而非整篇文件作為資料庫核心單元。",
      "reason": "符合 REQ-001 的標記需求，並降低前端渲染負擔與版本比對複雜度；支援流式互動處理。",
      "alternatives": [
       "儲存完整逐字稿於單一大文檔",
       "使用外部連結指向原始文件"
      ],
      "req_ids": [
       "REQ-001",
       "A-FR-004"
      ]
     },
     {
      "id": "A-DEC-002",
      "decision": "放棄後端自動生成摘要功能，改為由研究員在標記時手動產出。",
      "reason": "受限于 CON-002 網頁版效能與 UNKNOWN 的超長檔案處理能力；符合方案策略中「資料處理方式從預先整理改為流式互動」的 rationale。",
      "alternatives": [
       "引入後端 AI 摘要服務 (可能違反權限或成本限制)",
       "僅在匯出時生成簡易統計"
      ],
      "req_ids": [
       "REQ-003"
      ]
     },
     {
      "id": "A-DEC-003",
      "decision": "版本比較模式 (A-FR-003) 採用視覺化 Diff 視窗，不改變原始片段儲存結構。",
      "reason": "滿足 PM 核對需求 (REQ-002)，同時避免引入額外的版本分叉資料庫增加複雜度。",
      "alternatives": [
       "使用 Git-like 分支管理系統",
       "在 UI 上直接覆蓋修改"
      ],
      "req_ids": [
       "REQ-002"
      ]
     }
    ]
   },
   "origin": "generated",
   "derived_from": []
  },
  {
   "proposal_id": "B",
   "version": 1,
   "strategy": {
    "key": "B",
    "name": "結構化檢索導向系統",
    "strategy": "將核心流程建立在「檢索與驗證」，要求研究員先匯入檔案並進行初步標記，系統提供關鍵字搜尋功能協助快速定位重點片段供 PM 核可。PM 的操作介面設計為「待辦事項清單」形式，逐一勾選通過條件。\nrationale：此方案滿足 REQ-001 (must) 與 REQ-002 (must)，並回應 SRC-001 中縮短時間的目標，透過檢索效能提升審核速度。同時遵守 CON-001 (legal) 僅處理已授權檔案。\ntradeoffs：犧牲了即時編輯的流暢感（INFERRED），需增加後端索引服務以支援搜尋（PROPOSED）；若使用者習慣快速瀏覽而非精確搜尋，可能降低效率（UNKNOWN）。\ndifferentiators：【資料處理】引入倒排索引機制支援關鍵字檢索（PROPOSED）；【流程】採用「匯入 - 標記 - 檢索確認」的三階段流程（DIFFERENT FROM A）；【介面】採用列表式佈局，側重於待審核項目的管理。\nbest_for：適合訪談量較大、需要從大量資料中快速找出特定主題或矛盾點進行驗證的情境。",
    "rationale": "滿足 REQ-001 (must) 與 REQ-002 (must)，並回應 SRC-001 中縮短時間的目標，透過檢索效能提升審核速度。同時遵守 CON-001 (legal) 僅處理已授權檔案。",
    "tradeoffs": [
     "犧牲了即時編輯的流暢感（INFERRED）",
     "需增加後端索引服務以支援搜尋（PROPOSED）"
    ],
    "differentiators": [
     "資料處理：引入倒排索引機制支援關鍵字檢索（PROPOSED）",
     "流程：採用「匯入 - 標記 - 檢索確認」的三階段流程",
     "介面：採用列表式佈局，側重於待審核項目的管理"
    ],
    "best_for": "適合訪談量較大、需要從大量資料中快速找出特定主題或矛盾點進行驗證的情境。"
   },
   "core": {
    "overview": "本方案「結構化檢索導向系統」旨在通過引入倒排索引機制，協助研究員從大量已授權的訪談逐字稿中快速定位關鍵片段。產品採用「匯入 - 標記 - 檢索確認」的三階段流程，將核心工作轉化為待辦事項清單式的審核管理，以滿足縮短交付時間的目標。此設計嚴格遵守僅處理已授權檔案的法律限制與網頁平台架構，並透過關鍵字搜尋提升 PM 核可改版方向的效率。",
    "goals": [
     "建立倒排索引系統以支援高效能的全文關鍵字檢索（PROPOSED）。",
     "實現「匯入 - 標記 - 檢索確認」的三階段工作流程，取代即時編輯模式（DIFFERENT FROM A）。（PROPOSED）",
     "開發列表式 PM 操作介面，提供待辦事項清單與勾選機制以管理審核進度（PROPOSED）。",
     "確保系統僅能存取與處理已上傳且授權的檔案，不支援自動招募功能（CONFIRMED / INFEASIBLE）。"
    ],
    "target_users": [
     "UX 研究員：負責匯入資料、進行初步標記與關鍵字搜尋。（CONFIRMED: USR-001）",
     "專案經理 (PM)：負責瀏覽待辦清單、核可特定片段並確認改版方向（CONFIRMED: REQ-002）。"
    ],
    "features": [
     {
      "id": "B-FR-001",
      "title": "檔案匯入與授權驗證管理",
      "description": "提供上傳介面，允許研究員匯入訪談逐字稿（Transcript），系統在存儲時自動標記並驗證檔案的授權狀態。",
      "req_ids": [
       "REQ-001"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "B-FR-002",
      "title": "片段標記與註解功能",
      "description": "在列表視圖中提供工具，讓研究員對特定檔案內的文字片段進行標記（Highlight）並附加註解，形成待審核項目。",
      "req_ids": [
       "REQ-001"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "B-FR-003",
      "title": "倒排索引關鍵字搜尋引擎",
      "description": "後端建立倒排索引服務，支援使用者輸入關鍵字快速檢索包含該詞彙的檔案與片段列表。",
      "req_ids": [],
      "priority": "should",
      "kind": "background",
      "status": "PROPOSED"
     },
     {
      "id": "B-FR-004",
      "title": "待辦事項清單式 PM 審核介面",
      "description": "為 PM 設計列表佈局，顯示所有已標記的片段，提供「核可」、「退回」及「勾選通過條件」的操作按鈕。",
      "req_ids": [
       "REQ-002"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "B-FR-005",
      "title": "片段內容預覽視窗",
      "description": "點擊待辦清單項目時，彈出側邊欄或新視窗顯示該片段的原始文字與標記狀態，供 PM 閱讀判斷。",
      "req_ids": [
       "REQ-002"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "B-FR-006",
      "title": "審核狀態追蹤與匯出報告",
      "description": "系統記錄每個片段的審核歷史，並提供匯出功能，生成包含通過條件與改版方向的摘要報告。",
      "req_ids": [
       "REQ-002",
       "REQ-003"
      ],
      "priority": "should",
      "kind": "ui",
      "status": "INFERRED"
     }
    ],
    "acceptance": [
     {
      "id": "B-AC-001",
      "feature_id": "B-FR-001",
      "given": "使用者上傳一個已授權的訪談逐字稿檔案。",
      "when": "系統執行後端驗證與索引建立流程。",
      "then": "檔案出現在「待處理」列表中，且元數據包含授權狀態標記為『已授權』。"
     },
     {
      "id": "B-AC-002",
      "feature_id": "B-FR-002",
      "given": "研究員在列表中的某筆資料上點擊標記按鈕並輸入註解。",
      "when": "系統處理該操作請求。",
      "then": "該片段狀態變更為『已標記』，且註解內容正確儲存於資料庫中。"
     },
     {
      "id": "B-AC-003",
      "feature_id": "B-FR-003",
      "given": "使用者在搜尋框輸入關鍵字（例如：'痛點'）。",
      "when": "系統查詢倒排索引資料庫。",
      "then": "介面顯示包含該關鍵字的檔案與片段列表，且結果不包含未授權的資料。"
     },
     {
      "id": "B-AC-004",
      "feature_id": "B-FR-004",
      "given": "PM 在待辦事項清單中勾選某項目的「通過條件」。",
      "when": "系統驗證該項目已滿足所有必要條件。",
      "then": "該項目狀態變更為『已核可』，並從 PM 的待審核視圖中移除或移至已完成區。"
     },
     {
      "id": "B-AC-005",
      "feature_id": "B-FR-005",
      "given": "使用者點擊列表中的任何待辦項目。",
      "when": "系統載入預覽內容。",
      "then": "視窗正確顯示該片段的原文字、標記範圍及相關註解，且無編輯功能出現（僅讀取）。"
     },
     {
      "id": "B-AC-006",
      "feature_id": "B-FR-006",
      "given": "專案經理點擊「匯出報告」按鈕。",
      "when": "系統生成摘要文件。",
      "then": "下載的文件包含所有已核可項目的改版方向說明與驗收條件清單。"
     }
    ],
    "nfrs": [
     {
      "id": "B-NFR-001",
      "category": "效能",
      "scenario": "系統需支援大量資料的檢索操作。",
      "metric": "關鍵字搜尋回應時間。",
      "target": "< 500ms (假設倒排索引已建立) ",
      "verification": "在標準瀏覽器環境下，輸入關鍵字後 500ms 內顯示結果列表。",
      "status": "PROPOSED"
     },
     {
      "id": "B-NFR-002",
      "category": "相容性",
      "scenario": "系統需在主流網頁瀏覽器上運作。",
      "metric": "支援的瀏覽器版本。",
      "target": "Chrome 90+, Safari 14+, Edge 90+",
      "verification": "功能測試報告顯示在各指定瀏覽器版本中無重大 UI/UX 錯誤。",
      "status": "CONFIRMED"
     },
     {
      "id": "B-NFR-003",
      "category": "安全性",
      "scenario": "系統處理敏感的研究資料。",
      "metric": "資料存取控制。",
      "target": "僅允許已授權用戶存取其上傳的檔案，且伺服器端需驗證所有請求來源。",
      "verification": "滲透測試確認未授權用戶無法存取任何資料庫記錄。",
      "status": "CONFIRMED"
     },
     {
      "id": "B-NFR-004",
      "category": "效能",
      "scenario": "系統處理超長逐字稿檔案。",
      "metric": "前端渲染效能與記憶體使用量。",
      "target": "UNKNOWN (需視檔案大小與瀏覽器效能而定)",
      "verification": "在 10MB 以上檔案時，頁面不會卡頓或當機。",
      "status": "INFERRED"
     }
    ],
    "modules": [
     {
      "id": "B-MOD-001",
      "name": "資料管理模組",
      "responsibility": "負責檔案上傳、授權驗證、倒排索引建立與儲存。",
      "feature_ids": [
       "B-FR-001",
       "B-FR-003"
      ]
     },
     {
      "id": "B-MOD-002",
      "name": "標記與編輯模組",
      "responsibility": "負責片段的高亮顯示、註解儲存及狀態管理。",
      "feature_ids": [
       "B-FR-002"
      ]
     },
     {
      "id": "B-MOD-003",
      "name": "檢索引擎模組",
      "responsibility": "提供關鍵字搜尋 API 與倒排索引查詢邏輯。",
      "feature_ids": [
       "B-FR-003"
      ]
     },
     {
      "id": "B-MOD-004",
      "name": "審核管理模組",
      "responsibility": "管理待辦清單、PM 核可流程、狀態變更與報告生成。",
      "feature_ids": [
       "B-FR-004",
       "B-FR-005",
       "B-FR-006"
      ]
     }
    ],
    "roadmap": [
     {
      "order": 1,
      "name": "基礎架構與資料匯入",
      "feature_ids": [
       "B-FR-001",
       "MOD-1"
      ],
      "goal": "建立檔案上傳機制、授權檢查邏輯及倒排索引資料庫結構。"
     },
     {
      "order": 2,
      "name": "標記功能開發",
      "feature_ids": [
       "B-FR-002"
      ],
      "goal": "實現前端片段選取、註解輸入與後端狀態同步功能。"
     },
     {
      "order": 3,
      "name": "檢索引擎整合",
      "feature_ids": [
       "B-FR-003",
       "MOD-3"
      ],
      "goal": "部署搜尋服務，確保關鍵字查詢的高效準確性。"
     },
     {
      "order": 4,
      "name": "PM 審核介面開發",
      "feature_ids": [
       "B-FR-004",
       "B-FR-005",
       "MOD-4"
      ],
      "goal": "完成待辦清單 UI、預覽視窗及核可邏輯的實作。"
     },
     {
      "order": 5,
      "name": "報告與驗收功能",
      "feature_ids": [
       "B-FR-006"
      ],
      "goal": "實現匯出功能與審核歷史記錄的查詢介面。"
     }
    ],
    "out_of_scope": [
     "即時多人協同編輯（Real-time Collaborative Editing）：本方案不支援類似 Google Docs 的即時游標同步編輯，僅提供非即時的状态快照管理。（DIFFERENT FROM A, C）",
     "自動生成摘要或 AI 分析建議：初期版本不包含系統自動生成內容摘要的功能，僅依賴研究員手動標記。（UNKNOWN）",
     "行動版原生應用程式：本方案專注於網頁版（Web-based），不開發 native mobile app。（CONFIRMED: CON-002）"
    ],
    "constraint_compliance": [
     {
      "constraint_id": "CON-001",
      "approach": "系統在檔案上傳階段即執行權限驗證，資料庫設計中新增 'is_authorized' 欄位。所有檢索與顯示邏輯均包含 'WHERE is_authorized = true' 條件，確保僅處理已授權檔案。此設計符合法律限制。（CONFIRMED）"
     },
     {
      "constraint_id": "CON-002",
      "approach": "系統採用標準瀏覽器技術棧（HTML5/JS），透過 CDN 或伺服器端靜態資源提供服務，完全依賴網頁架構運作，不開發獨立桌面或行動原生應用程式。（CONFIRMED）"
     },
     {
      "constraint_id": "FBD-001",
      "approach": "系統功能範圍明確排除任何「自動招募」模組。使用者介面中不提供邀請碼生成、聯絡人上傳至外部名單等與招募相關的入口，確保不違反禁止自動招募的規定。（CONFIRMED）"
     }
    ]
   },
   "ux": {
    "screens": [
     {
      "id": "B-UI-001",
      "name": "檔案匯入與授權管理",
      "purpose": "允許使用者上傳研究資料並進行初始授權驗證",
      "feature_ids": [
       "B-FR-001"
      ],
      "component_ids": [
       "B-CMP-001",
       "B-CMP-002",
       "B-CMP-003"
      ],
      "layout": [
       {
        "name": "Header",
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 1,
        "component_ids": [],
        "note": "Top navigation bar."
       }
      ],
      "states": {
       "default": "顯示上傳區域與授權條款複選框。",
       "loading": "上傳進度條動畫，並顯示預估處理時間範圍（UNKNOWN）。",
       "empty": "無檔案時顯示引導文字。",
       "error": "權限不足或格式錯誤時顯示錯誤訊息。"
      },
      "viewport": "desktop 1440x900"
     },
     {
      "id": "B-UI-002",
      "name": "片段標記與註解工作區",
      "purpose": "讓研究員在預覽視圖中對特定片段進行標記（如：重要、矛盾）及附加註解",
      "feature_ids": [
       "B-FR-001",
       "B-FR-002",
       "B-FR-005"
      ],
      "component_ids": [
       "B-CMP-004",
       "B-CMP-005",
       "B-CMP-006",
       "B-CMP-007",
       "B-CMP-008"
      ],
      "layout": [
       {
        "name": "Sidebar Controls",
        "x": 0,
        "y": 1,
        "w": 3,
        "h": 12,
        "component_ids": [
         "B-CMP-004"
        ],
        "note": "包含標記按鈕與註解輸入框。"
       },
       {
        "name": "Content Preview Area",
        "x": 3,
        "y": 1,
        "w": 9,
        "h": 7,
        "component_ids": [
         "B-CMP-005"
        ],
        "note": "顯示當前選取片段的文字內容。"
       },
       {
        "name": "Annotation Overlay",
        "x": 3,
        "y": 8,
        "w": 9,
        "h": 4,
        "component_ids": [
         "B-CMP-006"
        ],
        "note": "可編輯的註解區域或標籤選擇器。"
       },
       {
        "name": "Main Document List",
        "x": 0,
        "y": 12,
        "w": 12,
        "h": 5,
        "component_ids": [
         "B-CMP-007"
        ],
        "note": "顯示已匯入的檔案列表。"
       },
       {
        "name": "Status Bar",
        "x": 0,
        "y": 17,
        "w": 12,
        "h": 1,
        "component_ids": [
         "B-CMP-008"
        ],
        "note": "顯示當前處理狀態或警告。"
       }
      ],
      "states": {
       "default": "左側為標記工具列，中間為可滾動的片段預覽（支援長文檔），下方為檔案列表。",
       "loading": "預覽區域顯示骨架畫面（Skeleton）。",
       "empty": "無選取片段時，預覽區顯示「請從下方選擇檔案或等待檢索結果」。",
       "error": "註解輸入超出長度限制時顯示錯誤提示。"
      },
      "viewport": "desktop 1440x900"
     },
     {
      "id": "B-UI-003",
      "name": "倒排索引搜尋結果列表",
      "purpose": "利用關鍵字檢索引擎列出相關片段，並引導至預覽與標記流程",
      "feature_ids": [
       "B-FR-001",
       "B-FR-002",
       "B-FR-003",
       "B-FR-005"
      ],
      "component_ids": [
       "B-CMP-004",
       "B-CMP-009",
       "B-CMP-010"
      ],
      "layout": [
       {
        "name": "Search Input Bar",
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 1,
        "component_ids": [
         "B-CMP-009"
        ],
        "note": "關鍵字輸入框與搜尋按鈕。"
       },
       {
        "name": "Search Results List",
        "x": 0,
        "y": 1,
        "w": 12,
        "h": 10,
        "component_ids": [
         "B-CMP-010"
        ],
        "note": "顯示搜尋結果卡片，點擊可跳轉至預覽。"
       },
       {
        "name": "Filter Controls",
        "x": 0,
        "y": 11,
        "w": 12,
        "h": 1,
        "component_ids": [
         "B-CMP-004"
        ],
        "note": "篩選器（如：日期、來源）與標記狀態過濾。"
       }
      ],
      "states": {
       "default": "顯示搜尋結果列表，每個項目包含摘錄與相關性分數。",
       "loading": "旋轉動畫或骨架畫面。",
       "empty": "無搜尋結果時顯示建議關鍵字（UNKNOWN）。",
       "error": "索引服務錯誤時顯示重新整理提示。"
      },
      "viewport": "desktop 1440x900"
     },
     {
      "id": "B-UI-004",
      "name": "待辦事項清單式 PM 審核介面",
      "purpose": "以列表形式展示所有待審核片段，PM 可逐一勾選確認通過條件",
      "feature_ids": [
       "B-FR-001",
       "B-FR-002",
       "B-FR-004",
       "B-FR-006"
      ],
      "component_ids": [
       "B-CMP-007",
       "B-CMP-011",
       "B-CMP-012",
       "B-CMP-013"
      ],
      "layout": [
       {
        "name": "Task Header",
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 1,
        "component_ids": [
         "B-CMP-013"
        ],
        "note": "顯示總待辦數、已完成數與進度條。"
       },
       {
        "name": "Task List Container",
        "x": 0,
        "y": 1,
        "w": 12,
        "h": 9,
        "component_ids": [
         "B-CMP-007"
        ],
        "note": "滾動列表，每個項目包含摘要、狀態徽章與勾選框。"
       },
       {
        "name": "Batch Action Bar",
        "x": 0,
        "y": 10,
        "w": 12,
        "h": 1,
        "component_ids": [
         "B-CMP-011"
        ],
        "note": "勾選所有、批量通過/退回按鈕。"
       },
       {
        "name": "Export Report Area",
        "x": 0,
        "y": 11,
        "w": 12,
        "h": 1,
        "component_ids": [
         "B-CMP-012"
        ],
        "note": "匯出報告按鈕與檔案格式選擇。"
       }
      ],
      "states": {
       "default": "列表顯示所有待辦項目，部分勾選後進度條更新。",
       "loading": "批量操作時顯示處理中狀態。",
       "empty": "無待辦事項時顯示「審核完成」提示與匯出選項。",
       "error": "批量操作失敗時顯示錯誤細節（如：某項未達標）。"
      },
      "viewport": "desktop 1440x900"
     }
    ],
    "components": [
     {
      "id": "B-CMP-001",
      "name": "Upload Drop Zone",
      "type": "interactive_area",
      "description": "拖放上傳區域，支援檔案選擇器。",
      "states": [
       "default",
       "drag_over",
       "error"
      ],
      "interactions": [
       "on_drop: validate_auth(B-FR-001)",
       "on_click: open_file_dialog"
      ],
      "tokens": [
       "color_primary",
       "border_radius_l"
      ]
     },
     {
      "id": "B-CMP-002",
      "name": "Auth Checkbox & Terms",
      "type": "form_control",
      "description": "授權條款複選框與同意按鈕。",
      "states": [
       "default",
       "checked",
       "disabled"
      ],
      "interactions": [
       "on_change: enable_upload_btn"
      ],
      "tokens": [
       "text_small",
       "spacing_xs"
      ]
     },
     {
      "id": "B-CMP-003",
      "name": "Upload Progress Indicator",
      "type": "feedback",
      "description": "顯示上傳進度與估算時間（UNKNOWN）。",
      "states": [
       "progressing",
       "completed"
      ],
      "interactions": [],
      "tokens": [
       "color_success"
      ]
     },
     {
      "id": "B-CMP-004",
      "name": "Marking Toolbar",
      "type": "toolbar",
      "description": "提供標記（重要、矛盾）、註解輸入框與清除按鈕。",
      "states": [
       "default",
       "focused"
      ],
      "interactions": [
       "on_click_tag: apply_tag_to_preview",
       "on_input_comment: save_annotation"
      ],
      "tokens": [
       "color_accent",
       "icon_size_m"
      ]
     },
     {
      "id": "B-CMP-005",
      "name": "Content Preview Viewer",
      "type": "display_window",
      "description": "顯示當前選取片段的文字內容，支援長文檔滾動。",
      "states": [
       "default",
       "loading"
      ],
      "interactions": [
       "on_click: select_paragraph"
      ],
      "tokens": [
       "font_body",
       "spacing_m"
      ]
     },
     {
      "id": "B-CMP-006",
      "name": "Annotation Overlay Editor",
      "type": "editor",
      "description": "覆蓋在預覽下方的註解編輯區，包含標籤選擇器。",
      "states": [
       "edit_mode",
       "readonly"
      ],
      "interactions": [
       "on_save: commit_annotation_to_index"
      ],
      "tokens": [
       "font_small",
       "border_radius_s"
      ]
     },
     {
      "id": "B-CMP-007",
      "name": "File/Task List Item",
      "type": "list_item",
      "description": "複合元件，顯示檔案名、狀態徽章、勾選框與簡短摘要。",
      "states": [
       "default",
       "selected",
       "completed",
       "rejected"
      ],
      "interactions": [
       "on_click: open_preview_ui-2_or_ui-3"
      ],
      "tokens": [
       "font_medium",
       "badge_size_s"
      ]
     },
     {
      "id": "B-CMP-008",
      "name": "Status Bar Message",
      "type": "notification",
      "description": "顯示系統狀態、錯誤或成功訊息。",
      "states": [
       "info",
       "error",
       "success"
      ],
      "interactions": [],
      "tokens": [
       "spacing_xs"
      ]
     },
     {
      "id": "B-CMP-009",
      "name": "Search Input Field",
      "type": "input",
      "description": "關鍵字搜尋輸入框，支援自動補全（PROPOSED）。",
      "states": [
       "default",
       "focused",
       "suggested"
      ],
      "interactions": [
       "on_enter: trigger_search(B-FR-003)"
      ],
      "tokens": [
       "font_body"
      ]
     },
     {
      "id": "B-CMP-010",
      "name": "Search Result Card",
      "type": "card",
      "description": "搜尋結果卡片，包含摘錄、來源檔案與相關性分數。",
      "states": [
       "default"
      ],
      "interactions": [
       "on_click: navigate_to_preview_ui-2"
      ],
      "tokens": [
       "shadow_sm",
       "border_radius_m"
      ]
     },
     {
      "id": "B-CMP-011",
      "name": "Batch Action Buttons",
      "type": "button_group",
      "description": "批量操作按鈕（全部勾選、批量通過）。",
      "states": [
       "default",
       "disabled"
      ],
      "interactions": [
       "on_click: apply_to_selected_tasks"
      ],
      "tokens": [
       "color_primary"
      ]
     },
     {
      "id": "B-CMP-012",
      "name": "Export Report Button",
      "type": "button",
      "description": "匯出審核報告按鈕。",
      "states": [
       "default"
      ],
      "interactions": [
       "on_click: generate_report(B-FR-006)"
      ],
      "tokens": [
       "icon_only"
      ]
     },
     {
      "id": "B-CMP-013",
      "name": "Progress Header",
      "type": "header",
      "description": "顯示審核進度統計與總覽圖示。",
      "states": [
       "default"
      ],
      "interactions": [],
      "tokens": [
       "font_bold"
      ]
     }
    ],
    "design_tokens": {
     "colors": {
      "bg_primary": "#F5F5F7",
      "surface_card": "#FFFFFF",
      "text_primary": "#1D1D1F",
      "text_secondary": "#86868B",
      "accent_blue": "#007AFF",
      "status_success": "#34C759",
      "status_warning": "#FF9500",
      "status_error": "#FF3B30"
     },
     "typography": {
      "heading_1": "San Francisco/Inter, 24px, Bold",
      "body_large": "San Francisco/Inter, 16px, Regular",
      "body_small": "San Francisco/Inter, 13px, Medium",
      "caption": "San Francisco/Inter, 11px, Regular"
     },
     "spacing": {
      "xs": "8px",
      "s": "16px",
      "m": "24px",
      "l": "32px"
     },
     "radius": {
      "sm": "8px",
      "md": "12px",
      "lg": "16px"
     },
     "shadow": {
      "sm": "0 1px 3px rgba(0,0,0,0.1)",
      "md": "0 4px 6px rgba(0,0,0,0.1)"
     },
     "style_notes": "採用低飽和度背景搭配高對比文字，強調「審核」與「標記」的嚴謹性。使用卡片式佈局區隔不同狀態（預覽、列表），避免視覺雜亂。配色不套用通用模板，而是基於 SRC-001 中對效率與準確性的要求，減少干擾元素。"
    },
    "flows": [
     {
      "id": "B-FLOW-001",
      "name": "檔案匯入與初步標記流程",
      "feature_ids": [
       "B-FR-001",
       "B-FR-002"
      ],
      "steps": [
       {
        "id": "B-FLOW-001-S1",
        "actor": "Researcher",
        "action": "上傳檔案並同意授權",
        "screen_id": "B-UI-001",
        "next": [
         "B-FLOW-001-S2"
        ]
       },
       {
        "id": "B-FLOW-001-S2",
        "actor": "System",
        "action": "驗證授權並建立倒排索引（PROPOSED）",
        "screen_id": "",
        "next": [
         "B-FLOW-001-S3"
        ]
       },
       {
        "id": "B-FLOW-001-S3",
        "actor": "Researcher",
        "action": "選擇特定片段進行標記與註解",
        "screen_id": "B-UI-002",
        "next": [
         "B-FLOW-001-S4",
         "B-FLOW-001-S5"
        ]
       },
       {
        "id": "B-FLOW-001-S4",
        "actor": "System",
        "action": "儲存標記結果至索引",
        "screen_id": "",
        "next": [
         "B-FLOW-001-S3",
         "S6"
        ]
       },
       {
        "id": "B-FLOW-001-S5",
        "actor": "Researcher",
        "action": "完成標記，返回列表或繼續下一段",
        "screen_id": "B-UI-002",
        "next": [
         "B-FLOW-001-S3"
        ]
       }
      ]
     },
     {
      "id": "B-FLOW-002",
      "name": "關鍵字檢索與驗證流程",
      "feature_ids": [
       "B-FR-001",
       "B-FR-002",
       "B-FR-003",
       "B-FR-005"
      ],
      "steps": [
       {
        "id": "B-FLOW-002-S1",
        "actor": "Researcher",
        "action": "在搜尋框輸入關鍵字",
        "screen_id": "B-UI-003",
        "next": [
         "B-FLOW-002-S2"
        ]
       },
       {
        "id": "B-FLOW-002-S2",
        "actor": "System",
        "action": "執行倒排索引檢索並回傳結果",
        "screen_id": "",
        "next": [
         "B-FLOW-002-S3"
        ]
       },
       {
        "id": "B-FLOW-002-S3",
        "actor": "Researcher",
        "action": "點開搜尋結果卡片，進入預覽視窗",
        "screen_id": "B-UI-002",
        "next": [
         "B-FLOW-002-S4"
        ]
       },
       {
        "id": "B-FLOW-002-S4",
        "actor": "Researcher",
        "action": "在預覽區確認內容並標記（B-FR-002）",
        "screen_id": "B-UI-002",
        "next": [
         "B-FLOW-002-S5"
        ]
       },
       {
        "id": "B-FLOW-002-S5",
        "actor": "System",
        "action": "更新待辦清單狀態",
        "screen_id": "",
        "next": []
       }
      ]
     },
     {
      "id": "B-FLOW-003",
      "name": "PM 審核與匯出流程",
      "feature_ids": [
       "B-FR-001",
       "B-FR-004",
       "B-FR-006"
      ],
      "steps": [
       {
        "id": "B-FLOW-003-S1",
        "actor": "PM",
        "action": "查看待辦事項清單總覽",
        "screen_id": "B-UI-004",
        "next": [
         "B-FLOW-003-S2"
        ]
       },
       {
        "id": "B-FLOW-003-S2",
        "actor": "PM",
        "action": "逐一勾選或批量處理通過條件",
        "screen_id": "B-UI-004",
        "next": [
         "B-FLOW-003-S3"
        ]
       },
       {
        "id": "B-FLOW-003-S3",
        "actor": "System",
        "action": "更新審核狀態並記錄時間戳記",
        "screen_id": "",
        "next": [
         "B-FLOW-003-S4"
        ]
       },
       {
        "id": "B-FLOW-003-S4",
        "actor": "PM",
        "action": "點擊匯出報告按鈕生成最終文件",
        "screen_id": "B-UI-004",
        "next": []
       }
      ]
     }
    ]
   },
   "system": {
    "architecture": {
     "summary": "方案 B 架構採用 Web 應用程式模式，核心在於「倒排索引搜尋引擎」與「待辦事項清單管理」。系統接收研究員上傳的已授權逐字稿，透過後端建立全文檢索索引。使用者在標記片段後，可進行關鍵字搜尋以快速定位矛盾點或主題。PM 透過側邊欄式的待辦清單逐一勾選審核條件，系統自動追蹤狀態並生成匯出報告。",
     "components": [
      {
       "name": "Web Client (Browser)",
       "responsibility": "提供檔案匯入、片段標記、搜尋介面及 PM 審核操作入口。",
       "technology": "HTML5, CSS3, JavaScript (React/Vue proposed)",
       "status": "CONFIRMED"
      },
      {
       "name": "API Gateway",
       "responsibility": "處理所有前後端請求，管理權限驗證與流量控制。",
       "technology": "Nginx / Envoy",
       "status": "CONFIRMED"
      },
      {
       "name": "Search Index Service",
       "responsibility": "建立並維護倒排索引（Inverted Index），支援關鍵字快速檢索與高亮顯示。",
       "technology": "Elasticsearch / OpenSearch (PROPOSED)",
       "status": "PROPOSED"
      },
      {
       "name": "Document Processing Service",
       "responsibility": "解析上傳的逐字稿檔案（PDF, TXT），提取文本並標記片段。",
       "technology": "Python (PyPDF2, pdfplumber) or Node.js libraries",
       "status": "PROPOSED"
      },
      {
       "name": "Task Management Service",
       "responsibility": "管理待辦事項清單、審核狀態及勾選邏輯。",
       "technology": "Backend Logic (Java/Go/Node)",
       "status": "CONFIRMED"
      },
      {
       "name": "Reporting Engine",
       "responsibility": "聚合審核數據，生成摘要報告並支援匯出（PDF/CSV）。",
       "technology": "ReportLib / PDF generation service",
       "status": "PROPOSED"
      }
     ],
     "data_flows": [
      "瀏覽器 → API Gateway：上傳已授權的逐字稿檔案 (REQ-001)。",
      "API Gateway → Document Processing Service：接收並解析檔案內容。",
      "Document Processing Service → Search Index Service：推送文本片段建立倒排索引 (B-FR-003)。",
      "瀏覽器 → API Gateway：使用者輸入關鍵字搜尋請求。",
      "Search Index Service → 瀏覽器：回傳高亮搜尋結果列表 (B-UI-003)。",
      "瀏覽器 → Task Management Service：PM 勾選待辦事項並更新審核狀態 (B-FR-004, B-FR-006)。",
      "Reporting Engine → 瀏覽器：生成研究摘要報告供下載 (REQ-003)。"
     ]
    },
    "data_entities": [
     {
      "id": "B-DATA-001",
      "name": "InterviewTranscript",
      "description": "訪談逐字稿實體，包含原始檔案、解析後的文本及授權狀態。",
      "fields": [
       {
        "name": "id",
        "type": "UUID",
        "required": true,
        "description": "逐字稿唯一識別碼"
       },
       {
        "name": "filename",
        "type": "String",
        "required": true,
        "description": "原始檔案名稱"
       },
       {
        "name": "content",
        "type": "Text (Long)",
        "required": true,
        "description": "解析後的純文本內容（用於索引）"
       },
       {
        "name": "is_authorized",
        "type": "Boolean",
        "required": true,
        "description": "授權驗證狀態 (CON-001)"
       }
      ],
      "feature_ids": [
       "B-FR-001"
      ]
     },
     {
      "id": "B-DATA-002",
      "name": "MarkedSegment",
      "description": "被標記的文本片段，連結至特定逐字稿與註解。",
      "fields": [
       {
        "name": "id",
        "type": "UUID",
        "required": true,
        "description": "片段唯一識別碼"
       },
       {
        "name": "transcript_id",
        "type": "UUID",
        "required": true,
        "description": "所屬逐字稿 ID (DATA-1)"
       },
       {
        "name": "start_offset",
        "type": "Integer",
        "required": true,
        "description": "片段起始位置（字符索引）"
       },
       {
        "name": "end_offset",
        "type": "Integer",
        "required": true,
        "description": "片段結束位置（字符索引）"
       },
       {
        "name": "annotation",
        "type": "Text",
        "required": false,
        "description": "研究員註解內容 (B-FR-002)"
       },
       {
        "name": "is_reviewed",
        "type": "Boolean",
        "required": true,
        "description": "是否已完成審核"
       }
      ],
      "feature_ids": [
       "B-FR-002",
       "B-FR-004"
      ]
     },
     {
      "id": "B-DATA-003",
      "name": "SearchIndex",
      "description": "倒排索引資料結構，用於加速關鍵字檢索。",
      "fields": [
       {
        "name": "term",
        "type": "String",
        "required": true,
        "description": "搜尋關鍵詞"
       },
       {
        "name": "document_ids",
        "type": "List(UUID)",
        "required": true,
        "description": "包含該關鍵詞的逐字稿 ID 列表"
       },
       {
        "name": "segment_ids",
        "type": "List(UUID)",
        "required": true,
        "description": "包含該關鍵詞的片段 ID 列表"
       }
      ],
      "feature_ids": [
       "B-FR-003"
      ]
     },
     {
      "id": "B-DATA-004",
      "name": "ReviewTask",
      "description": "PM 審核任務記錄，對應待辦清單項目。",
      "fields": [
       {
        "name": "id",
        "type": "UUID",
        "required": true,
        "description": "任務唯一識別碼"
       },
       {
        "name": "segment_id",
        "type": "UUID",
        "required": true,
        "description": "對應片段 ID (DATA-2)"
       },
       {
        "name": "status",
        "type": "Enum(Pending, Approved, Rejected)",
        "required": true,
        "description": "審核狀態"
       },
       {
        "name": "reviewer_notes",
        "type": "Text",
        "required": false,
        "description": "PM 審核備註"
       }
      ],
      "feature_ids": [
       "B-FR-004",
       "B-FR-006"
      ]
     }
    ],
    "tech_stack": [
     {
      "area": "Frontend Framework",
      "choice": "React.js or Vue.js",
      "reason": "適合處理複雜的互動式列表與視窗管理，且生態系支援豐富。",
      "status": "PROPOSED"
     },
     {
      "area": "Search Engine",
      "choice": "Elasticsearch or OpenSearch",
      "reason": "提供成熟的倒排索引、模糊搜尋與高亮功能，符合 B-FR-003 需求。",
      "status": "PROPOSED"
     },
     {
      "area": "Backend Language",
      "choice": "Python or Node.js",
      "reason": "Python 擅長檔案處理與數據分析；Node.js 適合 I/O 密集型的 Web 服務。視團隊熟悉度決定。",
      "status": "PROPOSED"
     },
     {
      "area": "Database",
      "choice": "PostgreSQL",
      "reason": "支援複雜關聯查詢（如任務與片段關聯），且具備 JSON 欄位以儲存彈性註解。",
      "status": "PROPOSED"
     },
     {
      "area": "File Storage",
      "choice": "Object Storage (e.g., S3, MinIO)",
      "reason": "適合存儲大量原始逐字稿檔案，並支援預設的權限控制以符合 CON-001。",
      "status": "PROPOSED"
     }
    ],
    "risks": [
     {
      "id": "B-RISK-001",
      "description": "倒排索引建立過程消耗大量 CPU/Memory，導致系統暫緩。",
      "likelihood": "medium",
      "impact": "high",
      "mitigation": "實施異步處理（Async Processing），在背景_worker 中分批建立索引，避免阻塞主請求。",
      "status": "PROPOSED"
     },
     {
      "id": "B-RISK-002",
      "description": "使用者上傳未經授權的檔案，違反 CON-001 法律限制。",
      "likelihood": "low",
      "impact": "critical",
      "mitigation": "在 API Gateway 層增加強制性的元數據驗證或數位簽章檢查；若無有效授權標記，直接拒絕上傳並記錄日誌。",
      "status": "CONFIRMED"
     },
     {
      "id": "B-RISK-003",
      "description": "關鍵字搜尋結果因同義詞問題漏掉相關片段。",
      "likelihood": "medium",
      "impact": "medium",
      "mitigation": "初期僅支援字串匹配；後續可考慮引入簡單的停用詞過濾或 Synonym Map（若需求允許）。",
      "status": "PROPOSED"
     },
     {
      "id": "B-RISK-004",
      "description": "大量檔案匯入導致瀏覽器記憶體不足。",
      "likelihood": "medium",
      "impact": "high",
      "mitigation": "前端實施分頁讀取與虛擬化渲染（Virtualization），避免一次性加載所有片段至 DOM。",
      "status": "PROPOSED"
     }
    ],
    "estimates": {
     "cost_range": "UNKNOWN - 需視伺服器資源與開發人力而定，初期預估需建置 Search Cluster 與檔案儲存空間。",
     "duration_range": "UNKNOWN - 預計 4-8 週（含搜尋引擎設定、索引邏輯開發與 API 整合）。",
     "team": "2 Frontend, 1 Backend, 0.5 DevOps (for search indexing setup)",
     "basis": "INFERRED - 基於標準 Web 應用架構與倒排索引服務建置經驗估算。",
     "status": "INFERRED"
    },
    "decisions": [
     {
      "id": "B-DEC-001",
      "decision": "採用「匯入 - 標記 - 檢索確認」的三階段流程，而非即時編輯流暢模式。",
      "reason": "符合方案 B 策略，優先滿足 REQ-001 與 REQ-002，並透過倒排索引 (B-FR-003) 提升大量資料下的定位效率。",
      "alternatives": [
       "採用即時編輯模式（犧牲搜尋效能）",
       "採用單純檔案預覽無標記功能"
      ],
      "req_ids": [
       "REQ-001",
       "REQ-002"
      ]
     },
     {
      "id": "B-DEC-002",
      "decision": "搜尋引擎必須建立在後端倒排索引之上，而非前端模糊搜尋。",
      "reason": "為了支援「快速定位重點片段供 PM 核可」的需求，且需處理大量文本資料，前端模糊搜尋效能不足。",
      "alternatives": [
       "前端 Client-side search (如 Fuse.js) - 不適合大數據量"
      ],
      "req_ids": [
       "REQ-001"
      ]
     },
     {
      "id": "B-DEC-003",
      "decision": "介面採用列表式佈局（待辦事項清單），側重於審核狀態管理。",
      "reason": "回應方案策略中的 UI 設計要求，並直接支援 B-FR-004 與 PM 的操作習慣（逐一勾選）。",
      "alternatives": [
       "儀表板總覽式佈局 - 不適合細粒度審核"
      ],
      "req_ids": [
       "REQ-002"
      ]
     },
     {
      "id": "B-DEC-004",
      "decision": "系統僅支援已授權檔案，拒絕處理未授權內容。",
      "reason": "嚴格遵守 CON-001 (legal) 硬限制，避免法律風險。",
      "alternatives": [
       "預設允許並事後覆核 - 增加法律風險"
      ],
      "req_ids": []
     }
    ]
   },
   "origin": "generated",
   "derived_from": []
  },
  {
   "proposal_id": "C",
   "version": 1,
   "strategy": {
    "key": "C",
    "name": "靜態快照協作平台",
    "strategy": "將核心流程設計為「版本控制導向」，研究員標記後系統自動生成時間戳記的「狀態快照」。PM 透過瀏覽不同時間點的快照來核可改版方向與驗收條件，而非即時同步編輯。\nrationale：此方案滿足 REQ-001 (must) 與 REQ-002 (must)，並符合 SRC-001 縮短時間的目標（透過減少即時衝突解決成本）。嚴格遵守 CON-001 (legal) 與 FBD-001 (禁止自動招募)。\ntradeoffs：犧牲了多人同時編輯的即時性（INFERRED），PM 核可時需比較歷史版本而非當前狀態（PROPOSED）；可能導致研究員需頻繁手動保存或重新整理頁面（UNKNOWN）。\ndifferentiators：【架構】採用 Git-like 的版本控制機制管理標記狀態（DIFFERENT FROM A/B）；【流程】採用「標記 - 快照生成 - 版本比較」的非即時協作模式；【介面】提供時間軸視圖，讓使用者可回溯查看標記演變過程。\nbest_for：適合需要保留所有決策痕跡、團隊成員不在同一時段工作、或研究專案涉及複雜法規審計的情境。",
    "rationale": "滿足 REQ-001 (must) 與 REQ-002 (must)，並符合 SRC-001 縮短時間的目標（透過減少即時衝突解決成本）。嚴格遵守 CON-001 (legal) 與 FBD-001 (禁止自動招募)。",
    "tradeoffs": [
     "犧牲了多人同時編輯的即時性（INFERRED）",
     "PM 核可時需比較歷史版本而非當前狀態（PROPOSED）"
    ],
    "differentiators": [
     "架構：採用 Git-like 的版本控制機制管理標記狀態",
     "流程：採用「標記 - 快照生成 - 版本比較」的非即時協作模式",
     "介面：提供時間軸視圖，讓使用者可回溯查看標記演變過程"
    ],
    "best_for": "適合需要保留所有決策痕跡、團隊成員不在同一時段工作、或研究專案涉及複雜法規審計的情境。"
   },
   "core": {
    "overview": "方案 C「靜態快照協作平台」採用 Git-like 的版本控制架構，將研究員的標記動作轉化為帶有時間戳記的狀態快照。此設計允許專案經理（PM）透過瀏覽不同時間點的快照來核可改版方向與驗收條件，而非依賴即時同步編輯，從而有效減少多人同時操作產生的衝突解決成本。該方案嚴格遵守僅處理已授權檔案的法律限制，並禁止任何自動招募受訪者的功能，適合需要保留完整決策痕跡或團隊成員非同步工作的研究情境。",
    "goals": [
     "縮短研究到交付時間（SRC-001），透過減少即時衝突解決成本達成。",
     "滿足 REQ-001：提供介面讓研究員匯入逐字稿並標記片段。",
     "滿足 REQ-002：提供視圖與工具讓 PM 核可改版方向與驗收條件。",
     "嚴格遵守 CON-001：系統僅處理已上傳且授權的檔案，不具備自動招募或外部抓取功能。"
    ],
    "target_users": [
     "UX 研究員（負責匯入、標記、生成快照）",
     "專案經理（負責瀏覽快照、核可版本、設定驗收條件）"
    ],
    "features": [
     {
      "id": "C-FR-001",
      "title": "逐字稿匯入與授權驗證",
      "description": "提供檔案上傳介面，系統在接收前驗證來源是否為已授權錄音或逐字稿，並記錄元資料（時間戳記、操作者）。",
      "req_ids": [
       "REQ-001"
      ],
      "priority": "must",
      "kind": "background",
      "status": "CONFIRMED"
     },
     {
      "id": "C-FR-002",
      "title": "標記編輯器（靜態模式）",
      "description": "研究員在逐字稿上進行片段標記，系統即時將該狀態寫入資料庫並生成新版本快照，而非即時同步給其他用戶。",
      "req_ids": [
       "REQ-001"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "C-FR-003",
      "title": "時間軸快照視圖（Timeline View）",
      "description": "提供可滾動的時間軸介面，展示所有標記事件的歷史演變，使用者可點擊特定時間點查看該版本的完整狀態。",
      "req_ids": [],
      "priority": "should",
      "kind": "ui",
      "status": "PROPOSED"
     },
     {
      "id": "C-FR-004",
      "title": "版本比較與差異視圖（Diff Viewer）",
      "description": "允許 PM 選擇兩個時間點快照進行並排比較，高亮顯示標記的增減變化，協助核可改版方向。",
      "req_ids": [
       "REQ-002"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "C-FR-005",
      "title": "驗收條件設定與核可流程",
      "description": "PM 可在特定快照上設定驗收條件（如：標記完整度、主題覆蓋率），並執行核可動作，將該決策記錄為新的版本狀態。",
      "req_ids": [
       "REQ-002"
      ],
      "priority": "must",
      "kind": "ui",
      "status": "CONFIRMED"
     },
     {
      "id": "C-FR-006",
      "title": "研究摘要匯出",
      "description": "支援將特定時間點的快照內容（包含標記與驗收狀態）匯出為標準格式檔案。",
      "req_ids": [
       "REQ-003"
      ],
      "priority": "should",
      "kind": "background",
      "status": "PROPOSED"
     }
    ],
    "acceptance": [
     {
      "id": "C-AC-001",
      "feature_id": "C-FR-001",
      "given": "使用者上傳一個新的訪談逐字稿檔案。",
      "when": "系統執行驗證邏輯時，",
      "then": "若檔案來源未獲授權，系統應拒絕匯入並顯示錯誤訊息；若已授權，則成功建立初版快照並記錄時間戳記。"
     },
     {
      "id": "C-AC-002",
      "feature_id": "C-FR-002",
      "given": "研究員在逐字稿上選取一段文字並點擊「標記」按鈕。",
      "when": "系統處理該操作時，",
      "then": "標記動作完成後，系統立即生成包含該標記狀態的新版本快照，且介面不顯示即時同步給他人的提示（符合靜態協作模式）。"
     },
     {
      "id": "C-AC-003",
      "feature_id": "C-FR-004",
      "given": "PM 選擇兩個不同時間點的快照並進入比較模式。",
      "when": "系統渲染差異視圖時，",
      "then": "介面應清晰顯示兩版本間標記的增減差異，且 PM 可基於此視覺化資訊做出核可決定。"
     },
     {
      "id": "C-AC-004",
      "feature_id": "C-FR-005",
      "given": "PM 在特定快照上設定驗收條件並點擊「核可」按鈕。",
      "when": "系統處理核可請求時，",
      "then": "若所有驗收條件滿足，系統應更新狀態為「已核可」並生成最終版本快照；若未滿足，則顯示未通過原因。"
     },
     {
      "id": "C-AC-005",
      "feature_id": "C-FR-003",
      "given": "使用者開啟時間軸視圖並拖曳滑塊至特定時間點。",
      "when": "系統切換視圖時，",
      "then": "主顯示區應即時更新為該時間點的快照內容，包含當時所有的標記狀態與驗收紀錄。"
     }
    ],
    "nfrs": [
     {
      "id": "C-NFR-001",
      "category": "效能",
      "scenario": "系統需處理大量歷史快照的讀取請求。",
      "metric": "時間軸視圖載入特定時間點快照的回應時間。",
      "target": "< 2 秒（假設資料量在合理範圍內）",
      "verification": "壓力測試報告確認不同資料量下的回應時間落在設定範圍內。",
      "status": "PROPOSED"
     },
     {
      "id": "C-NFR-002",
      "category": "相容性",
      "scenario": "系統需在主流瀏覽器上運作。",
      "metric": "支援的瀏覽器類型與版本比例。",
      "target": "支援最近兩個主要版本的 Chrome、Firefox、Safari 及 Edge（網頁版限制）。",
      "verification": "自動化測試套件在這些瀏覽器上執行無重大顯示錯誤或功能失效。",
      "status": "CONFIRMED"
     },
     {
      "id": "C-NFR-003",
      "category": "儲存",
      "scenario": "系統需長期保存所有版本快照以符合法規審計。",
      "metric": "資料保留週期與存儲容量規劃。",
      "target": "保留所有歷史快照直至專案結案後至少 5 年（範圍估算）",
      "verification": "資料庫管理策略文件確認保留期間設定正確。",
      "status": "PROPOSED"
     },
     {
      "id": "C-NFR-004",
      "category": "安全性",
      "scenario": "系統需防止未授權存取。",
      "metric": "未經認證用戶的訪問成功率。",
      "target": "0%（所有請求均被拒絕或重定向至登入頁）",
      "verification": "滲透測試確認無越權存取漏洞。",
      "status": "CONFIRMED"
     }
    ],
    "modules": [
     {
      "id": "C-MOD-001",
      "name": "檔案管理模組",
      "responsibility": "處理檔案上傳、授權驗證、元資料儲存及初版快照生成。",
      "feature_ids": [
       "C-FR-001"
      ]
     },
     {
      "id": "C-MOD-002",
      "name": "標記與版本控制模組",
      "responsibility": "處理研究員的標記動作、生成新版本快照、維護 Git-like 的歷史紀錄。",
      "feature_ids": [
       "C-FR-002"
      ]
     },
     {
      "id": "C-MOD-003",
      "name": "協作視圖模組",
      "responsibility": "提供時間軸視圖、版本比較介面及狀態展示。",
      "feature_ids": [
       "C-FR-003",
       "C-FR-004"
      ]
     },
     {
      "id": "C-MOD-004",
      "name": "核可與驗收模組",
      "responsibility": "提供驗收條件設定介面、核可邏輯判斷及最終狀態更新。",
      "feature_ids": [
       "C-FR-005"
      ]
     },
     {
      "id": "C-MOD-005",
      "name": "匯出與報告模組",
      "responsibility": "生成研究摘要檔案，包含特定時間點的快照內容。",
      "feature_ids": [
       "C-FR-006"
      ]
     }
    ],
    "roadmap": [
     {
      "order": 1,
      "name": "基礎建設與匯入",
      "feature_ids": [
       "C-FR-001"
      ],
      "goal": "建立檔案上傳與授權驗證機制，確保符合 CON-001。"
     },
     {
      "order": 2,
      "name": "核心標記功能",
      "feature_ids": [
       "C-FR-002",
       "MOD-2"
      ],
      "goal": "實作靜態標記編輯器與快照生成邏輯，滿足 REQ-001。"
     },
     {
      "order": 3,
      "name": "PM 核可視圖",
      "feature_ids": [
       "C-FR-003",
       "C-FR-004",
       "MOD-3"
      ],
      "goal": "提供時間軸與版本比較功能，支援 PM 進行非即時協作審核。"
     },
     {
      "order": 4,
      "name": "驗收流程整合",
      "feature_ids": [
       "C-FR-005",
       "MOD-4"
      ],
      "goal": "實作驗收條件設定與核可邏輯，滿足 REQ-002。"
     },
     {
      "order": 5,
      "name": "匯出功能",
      "feature_ids": [
       "C-FR-006",
       "MOD-5"
      ],
      "goal": "提供研究摘要匯出能力，滿足 REQ-003。"
     }
    ],
    "out_of_scope": [
     "多人同時在線即時編輯（Real-time Collaborative Editing）",
     "自動生成文字摘要（AI Summarization）",
     "自動招募受訪者功能",
     "非網頁版的桌面應用程式（如 Native Desktop App）"
    ],
    "constraint_compliance": [
     {
      "constraint_id": "CON-001",
      "approach": "系統在檔案上傳模組（FR-1）中強制執行來源驗證邏輯，僅允許處理已上傳且標記為「已授權」的錄音與逐字稿。系統架構不包含任何自動抓取、外部連結爬蟲或未經用戶明確同意即導入資料的功能，完全符合法律限制。"
     },
     {
      "constraint_id": "CON-002",
      "approach": "整個產品架構設計為單頁應用（SPA）結構的網頁版本，所有功能（FR-1 至 FR-6）均透過瀏覽器渲染與互動完成，不依賴原生桌面環境或離線伺服器軟體安裝。"
     }
    ]
   },
   "ux": {
    "screens": [
     {
      "id": "C-UI-001",
      "name": "標記編輯器 (Marking Editor)",
      "purpose": "研究員進行逐字稿標記與靜態狀態設定",
      "feature_ids": [
       "C-FR-001",
       "C-FR-002"
      ],
      "component_ids": [
       "C-CMP-001",
       "C-CMP-002",
       "C-CMP-003",
       "C-CMP-004",
       "C-CMP-005"
      ],
      "layout": [
       {
        "name": "Header",
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 6,
        "component_ids": [
         "C-CMP-001"
        ],
        "note": "包含專案標題、當前版本資訊、最後更新時間戳記"
       },
       {
        "name": "Toolbar",
        "x": 0,
        "y": 6,
        "w": 12,
        "h": 4,
        "component_ids": [
         "C-CMP-003"
        ],
        "note": "包含標記工具選單、授權狀態指示器"
       },
       {
        "name": "Editor Canvas",
        "x": 0,
        "y": 10,
        "w": 12,
        "h": 14,
        "component_ids": [
         "C-CMP-002"
        ],
        "note": "主編輯區域，顯示逐字稿與標記層"
       },
       {
        "name": "Status Panel",
        "x": 0,
        "y": 25,
        "w": 12,
        "h": 4,
        "component_ids": [
         "C-CMP-004"
        ],
        "note": "顯示當前狀態快照摘要、待處理標記數"
       },
       {
        "name": "Action Footer",
        "x": 0,
        "y": 29,
        "w": 12,
        "h": 4,
        "component_ids": [
         "C-CMP-005"
        ],
        "note": "包含「生成快照」、「保存草稿」按鈕"
       }
      ],
      "states": {
       "default": "顯示逐字稿內容，標記工具可用，狀態面板顯示當前未產生新快照。",
       "loading": "編輯區或狀態面板出現加載轉圈圈，提示「正在驗證授權或讀取歷史版本」(UNKNOWN)。",
       "empty": "若無逐字稿資料，顯示空白佔位符與匯入指引 (C-FR-001 background)。",
       "error": "授權驗證失敗時，Header 區域顯示錯誤訊息並提供重試按鈕。"
      },
      "viewport": "desktop 1440x900"
     },
     {
      "id": "C-UI-002",
      "name": "時間軸快照視圖 (Timeline View)",
      "purpose": "PM 或研究員瀏覽不同時間點的狀態快照與演變",
      "feature_ids": [
       "C-FR-003"
      ],
      "component_ids": [
       "C-CMP-006",
       "C-CMP-007",
       "C-CMP-008",
       "C-CMP-009"
      ],
      "layout": [
       {
        "name": "Timeline Header",
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 5,
        "component_ids": [
         "C-CMP-006"
        ],
        "note": "包含時間軸控制條、版本過濾選項"
       },
       {
        "name": "Timeline Track",
        "x": 0,
        "y": 5,
        "w": 12,
        "h": 30,
        "component_ids": [
         "C-CMP-007"
        ],
        "note": "垂直時間軸，顯示各版本快照的縮略圖與標記變更摘要"
       },
       {
        "name": "Snapshot Detail Pane",
        "x": 12,
        "y": 0,
        "w": 12,
        "h": 35,
        "component_ids": [
         "C-CMP-008"
        ],
        "note": "預設隱藏，點擊時間軸項目後顯示該快照的詳細內容與核可按鈕"
       },
       {
        "name": "Context Info",
        "x": 0,
        "y": 35,
        "w": 12,
        "h": 15,
        "component_ids": [
         "C-CMP-009"
        ],
        "note": "顯示當前選中版本的元資料（如：最後編輯者、標記類型分佈）"
       }
      ],
      "states": {
       "default": "時間軸顯示所有已生成的快照點，最近版本在最上方。",
       "loading": "時間軸區域顯示骨架畫面 (Skeleton)，提示「正在載入版本歷史」(UNKNOWN)。",
       "empty": "若未產生任何快照，顯示引導訊息：「尚未生成任何狀態快照，請先進行標記編輯並保存」(INFERRED)。",
       "error": "讀取版本歷史失敗時，Timeline Header 顯示錯誤提示。"
      },
      "viewport": "desktop 1440x900"
     },
     {
      "id": "C-UI-003",
      "name": "版本比較與差異視圖 (Diff Viewer)",
      "purpose": "PM 或研究員比較兩個特定時間點的快照差異",
      "feature_ids": [
       "C-FR-004"
      ],
      "component_ids": [
       "C-CMP-010",
       "C-CMP-011",
       "C-CMP-012"
      ],
      "layout": [
       {
        "name": "Diff Controls",
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 4,
        "component_ids": [
         "C-CMP-010"
        ],
        "note": "下拉選單選擇要比較的兩個時間點（Snapshot A vs Snapshot B）"
       },
       {
        "name": "Diff Content",
        "x": 0,
        "y": 4,
        "w": 12,
        "h": 18,
        "component_ids": [
         "C-CMP-011"
        ],
        "note": "左右分欄顯示 A/B 兩版本的差異，標記狀態用顏色區分"
       },
       {
        "name": "Diff Actions",
        "x": 0,
        "y": 22,
        "w": 12,
        "h": 4,
        "component_ids": [
         "C-CMP-012"
        ],
        "note": "包含「接受差異」、「拒絕差異」或「合併至新版本」按鈕"
       }
      ],
      "states": {
       "default": "顯示 A/B 兩版本的標記差異，相同內容以灰色顯示，新增/刪除標記以綠色/紅色高亮。",
       "loading": "Diff Content 區域顯示加載指示器。",
       "empty": "若兩版本完全無差異，顯示提示「此期間內無標記狀態變更」。",
       "error": "無法讀取某時間點快照時，對應欄位顯示錯誤訊息。"
      },
      "viewport": "desktop 1440x900"
     },
     {
      "id": "C-UI-004",
      "name": "驗收條件設定與核可流程 (Approval Workflow)",
      "purpose": "PM 瀏覽快照並設定核可條件以完成改版驗收",
      "feature_ids": [
       "C-FR-005"
      ],
      "component_ids": [
       "C-CMP-013",
       "C-CMP-014",
       "C-CMP-015",
       "C-CMP-016"
      ],
      "layout": [
       {
        "name": "Approval Header",
        "x": 0,
        "y": 0,
        "w": 12,
        "h": 5,
        "component_ids": [
         "C-CMP-013"
        ],
        "note": "顯示當前待核可版本編號、提案者資訊"
       },
       {
        "name": "Conditions Form",
        "x": 0,
        "y": 5,
        "w": 12,
        "h": 30,
        "component_ids": [
         "C-CMP-014"
        ],
        "note": "可編輯的驗收條件清單（如：必須包含特定標記、禁止某類標籤）"
       },
       {
        "name": "Snapshot Preview",
        "x": 0,
        "y": 35,
        "w": 12,
        "h": 20,
        "component_ids": [
         "C-CMP-015"
        ],
        "note": "預覽即將被核可的快照內容"
       },
       {
        "name": "Approval Footer",
        "x": 0,
        "y": 55,
        "w": 12,
        "h": 4,
        "component_ids": [
         "C-CMP-016"
        ],
        "note": "包含「核可此版本」、「退回修改」按鈕"
       }
      ],
      "states": {
       "default": "顯示驗收條件編輯器與快照預覽，等待 PM 操作。",
       "loading": "提交核可請求時，Footer 區域顯示處理中狀態。",
       "empty": "若無待核可項目，Header 提示「目前無待審版本」。",
       "success": "核可成功後，顯示 Success Toast 並自動跳轉至時間軸下一版本 (INFERRED)。",
       "error": "驗證條件不合法時，Conditions Form 區域顯示具體錯誤訊息。"
      },
      "viewport": "desktop 1440x900"
     }
    ],
    "components": [
     {
      "id": "C-CMP-001",
      "name": "Project Header Bar",
      "type": "header",
      "description": "頂部導航與專案識別區域，顯示專案名稱、當前版本時間戳記。",
      "states": [
       "default",
       "loading",
       "error"
      ],
      "interactions": [
       "點擊可切換專案 (若多專案支援)"
      ],
      "tokens": [
       "color-primary-text",
       "color-bg-header",
       "font-heading"
      ]
     },
     {
      "id": "C-CMP-002",
      "name": "Static Editor Canvas",
      "type": "editor",
      "description": "主內容編輯區，以靜態模式顯示逐字稿與標記層，禁止即時協作衝突。",
      "states": [
       "default",
       "empty",
       "error"
      ],
      "interactions": [
       "點擊文本選擇、拖拽標記工具至文本上"
      ],
      "tokens": [
       "color-bg-editor",
       "color-highlight-mark",
       "font-body"
      ]
     },
     {
      "id": "C-CMP-003",
      "name": "Marking Toolbar",
      "type": "toolbar",
      "description": "包含標記類型選單（如：關鍵發現、排除、待確認）、授權驗證狀態指示器。",
      "states": [
       "default",
       "disabled"
      ],
      "interactions": [
       "點擊工具選擇模式，懸停顯示說明"
      ],
      "tokens": [
       "icon-set-marking",
       "color-status-authorized"
      ]
     },
     {
      "id": "C-CMP-004",
      "name": "Status Summary Panel",
      "type": "panel",
      "description": "顯示當前編輯檔的狀態快照摘要、待處理標記數量統計。",
      "states": [
       "default",
       "loading",
       "empty"
      ],
      "interactions": [
       "點擊可快速跳轉至時間軸"
      ],
      "tokens": [
       "color-info-bg",
       "font-caption"
      ]
     },
     {
      "id": "C-CMP-005",
      "name": "Action Footer",
      "type": "footer",
      "description": "底部操作列，包含「生成快照」、「保存草稿」等按鈕。",
      "states": [
       "default",
       "disabled"
      ],
      "interactions": [
       "點擊觸發版本快照生成流程 (C-FR-002)"
      ],
      "tokens": [
       "btn-primary",
       "btn-secondary"
      ]
     },
     {
      "id": "C-CMP-006",
      "name": "Timeline Controls",
      "type": "control-group",
      "description": "時間軸頂部控制組，包含日期範圍過濾、版本排序選項。",
      "states": [
       "default"
      ],
      "interactions": [
       "下拉選單選擇時間範圍"
      ],
      "tokens": [
       "input-select"
      ]
     },
     {
      "id": "C-CMP-007",
      "name": "Timeline Track",
      "type": "scrollable-list",
      "description": "垂直捲動的時間軸軌道，顯示各快照點的時間戳記與縮略圖。",
      "states": [
       "default",
       "loading",
       "empty"
      ],
      "interactions": [
       "點擊列表項開啟詳細預覽 (UI-2 的 Snapshot Detail Pane)"
      ],
      "tokens": [
       "component-timeline-item"
      ]
     },
     {
      "id": "C-CMP-008",
      "name": "Snapshot Detail Viewer",
      "type": "modal-panel",
      "description": "時間軸項目點擊後彈出的詳細預覽區，顯示該快照完整內容。",
      "states": [
       "default",
       "loading"
      ],
      "interactions": [
       "關閉按鈕、導航至上一/下一版本"
      ],
      "tokens": [
       "font-detail"
      ]
     },
     {
      "id": "C-CMP-009",
      "name": "Context Info Bar",
      "type": "info-bar",
      "description": "顯示當前選中版本的元資料（編輯者、時間、標記分佈）。",
      "states": [
       "default"
      ],
      "interactions": [
       "無"
      ],
      "tokens": [
       "font-caption"
      ]
     },
     {
      "id": "C-CMP-010",
      "name": "Diff Selector",
      "type": "control-group",
      "description": "用於選擇兩個時間點進行比較的控件組。",
      "states": [
       "default"
      ],
      "interactions": [
       "雙下拉選單同步更新"
      ],
      "tokens": [
       "input-select"
      ]
     },
     {
      "id": "C-CMP-011",
      "name": "Diff Content View",
      "type": "view-container",
      "description": "顯示 A/B 版本差異的容器，使用顏色區分新增/刪除。",
      "states": [
       "default",
       "empty"
      ],
      "interactions": [
       "點擊差異區塊可選取並操作"
      ],
      "tokens": [
       "color-diff-add",
       "color-diff-del"
      ]
     },
     {
      "id": "C-CMP-012",
      "name": "Diff Actions Bar",
      "type": "action-bar",
      "description": "版本比較結果下方的操作按鈕列。",
      "states": [
       "default"
      ],
      "interactions": [
       "點擊接受/拒絕差異"
      ],
      "tokens": [
       "btn-danger",
       "btn-success"
      ]
     },
     {
      "id": "C-CMP-013",
      "name": "Approval Header",
      "type": "header",
      "description": "驗收流程的頂部標題與版本資訊。",
      "states": [
       "default"
      ],
      "interactions": [
       "無"
      ],
      "tokens": [
       "font-heading"
      ]
     },
     {
      "id": "C-CMP-014",
      "name": "Conditions Form",
      "type": "form",
      "description": "可編輯的驗收條件輸入區（文字、標籤限制等）。",
      "states": [
       "default",
       "error"
      ],
      "interactions": [
       "輸入驗證、刪除條件行"
      ],
      "tokens": [
       "input-text",
       "btn-remove"
      ]
     },
     {
      "id": "C-CMP-015",
      "name": "Snapshot Preview Pane",
      "type": "preview-container",
      "description": "預覽即將核可的快照內容縮圖或簡化版。",
      "states": [
       "default"
      ],
      "interactions": [
       "無"
      ],
      "tokens": [
       "color-bg-preview"
      ]
     },
     {
      "id": "C-CMP-016",
      "name": "Approval Footer",
      "type": "footer",
      "description": "核可流程底部的最終確認與執行按鈕。",
      "states": [
       "default"
      ],
      "interactions": [
       "點擊提交核可請求"
      ],
      "tokens": [
       "btn-primary"
      ]
     }
    ],
    "design_tokens": {
     "colors": {
      "bg-app": "#F5F7FA",
      "bg-surface": "#FFFFFF",
      "text-primary": "#1A202C",
      "text-secondary": "#718096",
      "primary-action": "#3182CE",
      "secondary-action": "#4A5568",
      "status-confirmed": "#48BB78",
      "status-pending": "#ED8936",
      "status-error": "#E53E3E",
      "diff-add": "#C6F6D5",
      "diff-del": "#FED7D7",
      "highlight-mark": "#FEF3C7"
     },
     "typography": {
      "font-family": "Inter, system-ui, -apple-system, sans-serif",
      "font-heading": "Inter / 20px / 600",
      "font-body": "Inter / 14px / 400",
      "font-caption": "Inter / 12px / 400"
     },
     "spacing": {
      "space-xs": "4px",
      "space-sm": "8px",
      "space-md": "16px",
      "space-lg": "24px",
      "space-xl": "32px"
     },
     "radius": {
      "radius-sm": "4px",
      "radius-md": "8px",
      "radius-lg": "12px"
     },
     "shadow": {
      "shadow-sm": "0 1px 2px rgba(0,0,0,0.05)",
      "shadow-md": "0 4px 6px rgba(0,0,0,0.1)"
     },
     "style_notes": "採用冷靜、專業的工業藍灰配色，強調「靜態」與「審計」的嚴謹感。時間軸使用明確的時間刻度與色塊區分版本，避免即時協作的動態感（如呼吸燈效），符合方案 C 的策略。高亮標記使用暖色（黃/橙）以在冷色背景中突出研究重點，同時不造成視覺干擾。"
    },
    "flows": [
     {
      "id": "C-FLOW-001",
      "name": "研究員標記與生成快照流程",
      "feature_ids": [
       "C-FR-001",
       "C-FR-002"
      ],
      "steps": [
       {
        "id": "C-FLOW-001-S1",
        "actor": "Researcher",
        "action": "匯入逐字稿並完成授權驗證",
        "screen_id": "C-UI-001",
        "next": [
         "C-FLOW-001-S2"
        ]
       },
       {
        "id": "C-FLOW-001-S2",
        "actor": "Researcher",
        "action": "使用標記工具在文本上進行標記（靜態模式）",
        "screen_id": "C-UI-001",
        "next": [
         "C-FLOW-001-S3"
        ]
       },
       {
        "id": "C-FLOW-001-S3",
        "actor": "Researcher",
        "action": "點擊「生成快照」按鈕，系統自動帶入當前時間戳記並保存狀態",
        "screen_id": "C-UI-001",
        "next": [
         "C-FLOW-001-S4"
        ]
       },
       {
        "id": "C-FLOW-001-S4",
        "actor": "System",
        "action": "生成新版本快照並更新時間軸",
        "screen_id": "",
        "next": []
       }
      ]
     },
     {
      "id": "C-FLOW-002",
      "name": "PM 瀏覽與核可版本流程",
      "feature_ids": [
       "C-FR-003",
       "C-FR-004",
       "C-FR-005"
      ],
      "steps": [
       {
        "id": "C-FLOW-002-S1",
        "actor": "PM",
        "action": "進入時間軸視圖，瀏覽不同時間點的快照演變",
        "screen_id": "C-UI-002",
        "next": [
         "C-FLOW-002-S2"
        ]
       },
       {
        "id": "C-FLOW-002-S2",
        "actor": "PM",
        "action": "點擊特定時間點進入詳細預覽，或選擇兩個版本進行比較",
        "screen_id": "C-UI-003",
        "next": [
         "C-FLOW-002-S3"
        ]
       },
       {
        "id": "C-FLOW-002-S3",
        "actor": "PM",
        "action": "查看差異（如有）並進入驗收條件設定頁面",
        "screen_id": "C-UI-004",
        "next": [
         "C-FLOW-002-S4"
        ]
       },
       {
        "id": "C-FLOW-002-S4",
        "actor": "PM",
        "action": "設定或修改驗收條件（如：必須包含標記 A，禁止標記 B）",
        "screen_id": "C-UI-004",
        "next": [
         "C-FLOW-002-S5"
        ]
       },
       {
        "id": "C-FLOW-002-S5",
        "actor": "PM",
        "action": "點擊「核可」按鈕，系統記錄核可決策並生成新的正式版本快照",
        "screen_id": "C-UI-004",
        "next": [
         "C-FLOW-002-S6"
        ]
       },
       {
        "id": "C-FLOW-002-S6",
        "actor": "System",
        "action": "更新時間軸，顯示最新核可狀態",
        "screen_id": "",
        "next": []
       }
      ]
     }
    ]
   },
   "system": {
    "architecture": {
     "summary": "本系統採用 Git-like 版本控制架構，核心為「標記 - 快照生成 - 比較」的離線協作模式。前端為單頁應用程式 (SPA)，透過 API Gateway 與後端服務溝通；資料庫設計為圖形化或關聯式結構以儲存版本鏈；無即時 WebSocket 連線機制，改為批次處理與時間軸查詢。",
     "components": [
      {
       "name": "Web Client (React/Vue)",
       "responsibility": "提供 C-UI-001 標記編輯器、C-UI-002 時間軸視圖等介面，處理使用者輸入與本地暫存。",
       "technology": "React/TypeScript + Tailwind CSS",
       "status": "PROPOSED"
      },
      {
       "name": "API Gateway",
       "responsibility": "統一入口，處理身份驗證、權限檢查 (CON-001) 與請求路由。",
       "technology": "Kong / Nginx + OAuth2/JWT",
       "status": "PROPOSED"
      },
      {
       "name": "Text Processing Service",
       "responsibility": "處理逐字稿匯入 (C-FR-001)、文本分割、標記解析與快照生成。",
       "technology": "Python/Go + NLP Library (spaCy)",
       "status": "PROPOSED"
      },
      {
       "name": "Version Control Service",
       "responsibility": "管理版本樹狀結構、時間戳記索引與差異計算 (Diff)。",
       "technology": "Internal Git-like Engine or PostgreSQL with JSONB/Tree structure",
       "status": "PROPOSED"
      },
      {
       "name": "Document Storage",
       "responsibility": "儲存逐字稿、快照文件與授權憑證。",
       "technology": "S3 / MinIO",
       "status": "PROPOSED"
      },
      {
       "name": "Audit Log Service",
       "responsibility": "記錄所有操作以符合法規審計需求 (CON-001)。",
       "technology": "Elasticsearch / PostgreSQL logs table",
       "status": "PROPOSED"
      }
     ],
     "data_flows": [
      "瀏覽器 → API Gateway：POST /auth/login 驗證研究者身份。",
      "瀏覽器 → Text Processing Service：上傳已授權的逐字稿檔案 (C-FR-001)。",
      "Text Processing Service → Document Storage：儲存原始逐字稿與授權憑證 (CON-001)。",
      "瀏覽器 → Version Control Service：提交標記變更，觸發時間戳記快照生成。",
      "Version Control Service → API Gateway：返回新版本的狀態 ID 與預覽連結。",
      "瀏覽器 → Version Control Service：查詢特定時間點的快照內容 (C-UI-002)。",
      "API Gateway → Text Processing Service：請求計算兩版本間的差異 (C-FR-004)。",
      "Text Processing Service → 瀏覽器：返回 Diff Viewer 渲染資料 (C-UI-003)。",
      "瀏覽器 → API Gateway：提交 PM 核可動作與驗收條件設定 (C-FR-005)。",
      "API Gateway → Audit Log Service：記錄核可決策與操作人資訊。"
     ]
    },
    "data_entities": [
     {
      "id": "C-DATA-001",
      "name": "UserSession",
      "description": "記錄當前使用者登入狀態與權限範圍，確保只處理已授權資料。",
      "fields": [
       {
        "name": "userId",
        "type": "UUID",
        "required": true,
        "description": "使用者唯一識別碼"
       },
       {
        "name": "role",
        "type": "Enum[Researcher, PM]",
        "required": true,
        "description": "角色：研究員或專案經理"
       },
       {
        "name": "projectId",
        "type": "UUID",
        "required": true,
        "description": "關聯的研究專案 ID"
       }
      ],
      "feature_ids": [
       "C-FR-001"
      ]
     },
     {
      "id": "C-DATA-002",
      "name": "TranscriptRecord",
      "description": "儲存已授權的逐字稿內容及其元資料，包含授權狀態標記。",
      "fields": [
       {
        "name": "recordId",
        "type": "UUID",
        "required": true,
        "description": "逐字稿記錄 ID"
       },
       {
        "name": "content",
        "type": "Text",
        "required": true,
        "description": "逐字稿文字內容"
       },
       {
        "name": "sourceFileUrl",
        "type": "String",
        "required": true,
        "description": "原始檔案儲存位置 (S3 Key)"
       },
       {
        "name": "authorizationStatus",
        "type": "Enum[Authorized, Pending, Rejected]",
        "required": true,
        "description": "授權狀態，嚴格遵守 CON-001"
       },
       {
        "name": "createdAt",
        "type": "Timestamp",
        "required": true,
        "description": "匯入時間"
       }
      ],
      "feature_ids": [
       "C-FR-001"
      ]
     },
     {
      "id": "C-DATA-003",
      "name": "MarkingSnapshot",
      "description": "版本控制核心實體，儲存特定時間點的標記狀態快照。",
      "fields": [
       {
        "name": "snapshotId",
        "type": "UUID",
        "required": true,
        "description": "快照唯一識別碼"
       },
       {
        "name": "versionHash",
        "type": "String",
        "required": true,
        "description": "版本樹狀結構的 Hash 值"
       },
       {
        "name": "timestamp",
        "type": "Timestamp",
        "required": true,
        "description": "系統自動生成的時間戳記"
       },
       {
        "name": "contentPointer",
        "type": "UUID",
        "required": true,
        "description": "指向 DATA-2 的逐字稿記錄 ID"
       },
       {
        "name": "markingsData",
        "type": "JSON",
        "required": true,
        "description": "該快照下的所有標記段落資訊"
       }
      ],
      "feature_ids": [
       "C-FR-003"
      ]
     },
     {
      "id": "C-DATA-004",
      "name": "ApprovalWorkflow",
      "description": "管理 PM 核可流程、驗收條件與最終決策狀態。",
      "fields": [
       {
        "name": "workflowId",
        "type": "UUID",
        "required": true,
        "description": "工作流 ID"
       },
       {
        "name": "currentSnapshotId",
        "type": "UUID",
        "required": true,
        "description": "當前待核可的快照 ID"
       },
       {
        "name": "acceptanceCriteria",
        "type": "JSON",
        "required": false,
        "description": "PM 設定的驗收條件"
       },
       {
        "name": "status",
        "type": "Enum[Draft, PendingApproval, Approved, Rejected]",
        "required": true,
        "description": "工作流狀態"
       },
       {
        "name": "approvedBy",
        "type": "UUID",
        "required": false,
        "description": "核可者 ID (DATA-1.userId)"
       },
       {
        "name": "approvedAt",
        "type": "Timestamp",
        "required": false,
        "description": "核可時間"
       }
      ],
      "feature_ids": [
       "C-FR-005"
      ]
     },
     {
      "id": "C-DATA-005",
      "name": "DiffReport",
      "description": "儲存版本比較結果，供 C-UI-003 渲染使用。",
      "fields": [
       {
        "name": "diffId",
        "type": "UUID",
        "required": true,
        "description": "差異報告 ID"
       },
       {
        "name": "fromSnapshotId",
        "type": "UUID",
        "required": true,
        "description": "起始快照"
       },
       {
        "name": "toSnapshotId",
        "type": "UUID",
        "required": true,
        "description": "結束快照"
       },
       {
        "name": "diffData",
        "type": "JSON",
        "required": true,
        "description": "差異片段列表 (Added/Removed/Modified)"
       }
      ],
      "feature_ids": [
       "C-FR-004"
      ]
     }
    ],
    "tech_stack": [
     {
      "area": "Frontend Framework",
      "choice": "React 18 + TypeScript",
      "reason": "生態系成熟，適合處理複雜的 UI 狀態管理與時間軸視圖 (C-UI-002)，且能輕鬆實現 SPA。",
      "status": "PROPOSED"
     },
     {
      "area": "Backend Language",
      "choice": "Go",
      "reason": "適合處理高併發的檔案上傳與文本處理任務，記憶體效率高。",
      "status": "PROPOSED"
     },
     {
      "area": "Database",
      "choice": "PostgreSQL 16 with JSONB extension",
      "reason": "支援複雜關聯查詢 (版本樹)、時間範圍查詢 (TIME INDEX) 及儲存非結構化的標記數據。",
      "status": "PROPOSED"
     },
     {
      "area": "Object Storage",
      "choice": "MinIO (Self-hosted S3 compatible)",
      "reason": "自託管解決方案，符合內部部署或隱私法規要求，可安全儲存逐字稿與快照。",
      "status": "PROPOSED"
     },
     {
      "area": "NLP Processing",
      "choice": "spaCy (Python)",
      "reason": "輕量且高效的名詞實體識別與段落分塊，適合處理逐字稿標記。",
      "status": "PROPOSED"
     },
     {
      "area": "Version Control Engine",
      "choice": "Custom Git-like Logic (Go)",
      "reason": "需自定義版本合併邏輯以符合「靜態快照」需求，而非直接使用 Git 客戶端。",
      "status": "PROPOSED"
     }
    ],
    "risks": [
     {
      "id": "C-RISK-001",
      "description": "使用者忘記手動保存或重新整理導致標記遺失，因為系統無即時同步機制。",
      "likelihood": "medium",
      "impact": "high",
      "mitigation": "在 C-UI-001 增加自動離線存檔提示與本地 IndexedDB 暫存功能；定期觸發快照生成任務。",
      "status": "PROPOSED"
     },
     {
      "id": "C-RISK-002",
      "description": "大量歷史快照導致資料庫膨脹，影響查詢效能 (C-UI-002 時間軸)。",
      "likelihood": "medium",
      "impact": "medium",
      "mitigation": "採用分頁加載時間軸；設定策略性自動清理過舊且無變更的快照版本。",
      "status": "PROPOSED"
     },
     {
      "id": "C-RISK-003",
      "description": "未嚴格執行 CON-001 導致未經授權錄音被處理，違反法律限制。",
      "likelihood": "low",
      "impact": "critical",
      "mitigation": "在 API Gateway 層面強制驗證 Authorization Header；資料庫設計加入 `authorizationStatus` 欄位，未通過者禁止進入後續流程。",
      "status": "CONFIRMED"
     },
     {
      "id": "C-RISK-004",
      "description": "PM 核可流程過於繁瑣，延誤專案交付時間 (GOAL-001)。",
      "likelihood": "medium",
      "impact": "medium",
      "mitigation": "優化 C-FR-005 介面，提供預設驗收條件模板；允許 PM 一鍵核可符合特定快照的改版。",
      "status": "PROPOSED"
     }
    ],
    "estimates": {
     "cost_range": "$80,000 - $150,000 USD (Initial Development)",
     "duration_range": "4 - 6 Months",
     "team": "2 Backend Engineers, 1 Frontend Engineer, 1 DevOps/Security Specialist",
     "basis": "估算基於中小型專案團隊，不含第三方 API 費用。工期包含需求分析、原型設計、開發、測試與部署。成本範圍考慮了自託管基礎設施的初期建置成本，未計入長期雲端運算費。",
     "status": "INFERRED"
    },
    "decisions": [
     {
      "id": "C-DEC-001",
      "decision": "採用「標記 - 快照」模式而非即時協作 (WebSocket) 以符合靜態策略。",
      "reason": "滿足 SRC-001 縮短衝突解決成本的需求，且符合方案 C 的核心定義。",
      "alternatives": [
       "即時雙向綁定編輯器 (增加衝突處理複雜度)",
       "完全離線檔案系統 (無法跨裝置同步)"
      ],
      "req_ids": [
       "REQ-001"
      ]
     },
     {
      "id": "C-DEC-002",
      "decision": "前端以網頁版為主，不開發原生 App。",
      "reason": "符合 CON-002 平台限制，降低開發與維護成本。",
      "alternatives": [
       "開發 iOS/Android App (增加 FBD-001 風險或需額外授權)",
       "Hybrid App"
      ],
      "req_ids": []
     },
     {
      "id": "C-DEC-003",
      "decision": "資料庫設計需包含完整的時間軸索引以支援 C-UI-002。",
      "reason": "必須快速檢索特定時間點的快照狀態，這是版本控制導向的核心功能。",
      "alternatives": [
       "僅儲存當前狀態 (無法回溯)",
       "使用外部文件系統存檔 (查詢效能差)"
      ],
      "req_ids": []
     },
     {
      "id": "C-DEC-004",
      "decision": "嚴格實施上傳前的授權驗證，未通過者直接拒絕並記錄審計日誌。",
      "reason": "符合 CON-001 法律硬限制，避免後端處理非法數據的風險。",
      "alternatives": [
       "先存檔再審查 (增加儲存成本與管理負擔)",
       "信任使用者輸入"
      ],
      "req_ids": []
     }
    ]
   },
   "origin": "generated",
   "derived_from": []
  }
 ],
 "comparison": [
  {
   "aspect": "方案名稱",
   "values": {
    "A": "片段式協作編輯器",
    "B": "結構化檢索導向系統",
    "C": "靜態快照協作平台"
   }
  },
  {
   "aspect": "核心策略",
   "values": {
    "A": "將核心流程聚焦於「逐字稿內嵌標記」，提供類似文檔編輯器的即時介面，讓研究員在閱讀原文時直接圈選並註解。PM 透過同一個視窗的「版本比較模式」進行核對與改版方向確認。\nrationale：此設計嚴格對應 REQ-001 (must) 的標記需求與 CON-002 (platform) 的網頁限制，同時利用 SRC-001 中縮短時間的目標，將資料處理方式從「預先整理」改為「流式互動」。\ntradeoffs：開發需投入前端即時渲染效能（CONFIRMED），且無法像後端批處理般支援超長檔案的自動摘要生成（UNKNOWN）。\ndifferentiators：【介面】採用單頁應用 (SPA) 結構，文字與標記層疊顯示；【流程】研究員標記即為資料產出，無需額外匯出步驟；【架構】資料庫設計以「片段 (Segment)」為核心單元而非整篇文件。\nbest_for：適合訪談逐字稿較短（<10 頁）、需要即時團隊腦力激盪與快速定稿的情境。",
    "B": "將核心流程建立在「檢索與驗證」，要求研究員先匯入檔案並進行初步標記，系統提供關鍵字搜尋功能協助快速定位重點片段供 PM 核可。PM 的操作介面設計為「待辦事項清單」形式，逐一勾選通過條件。\nrationale：此方案滿足 REQ-001 (must) 與 REQ-002 (must)，並回應 SRC-001 中縮短時間的目標，透過檢索效能提升審核速度。同時遵守 CON-001 (legal) 僅處理已授權檔案。\ntradeoffs：犧牲了即時編輯的流暢感（INFERRED），需增加後端索引服務以支援搜尋（PROPOSED）；若使用者習慣快速瀏覽而非精確搜尋，可能降低效率（UNKNOWN）。\ndifferentiators：【資料處理】引入倒排索引機制支援關鍵字檢索（PROPOSED）；【流程】採用「匯入 - 標記 - 檢索確認」的三階段流程（DIFFERENT FROM A）；【介面】採用列表式佈局，側重於待審核項目的管理。\nbest_for：適合訪談量較大、需要從大量資料中快速找出特定主題或矛盾點進行驗證的情境。",
    "C": "將核心流程設計為「版本控制導向」，研究員標記後系統自動生成時間戳記的「狀態快照」。PM 透過瀏覽不同時間點的快照來核可改版方向與驗收條件，而非即時同步編輯。\nrationale：此方案滿足 REQ-001 (must) 與 REQ-002 (must)，並符合 SRC-001 縮短時間的目標（透過減少即時衝突解決成本）。嚴格遵守 CON-001 (legal) 與 FBD-001 (禁止自動招募)。\ntradeoffs：犧牲了多人同時編輯的即時性（INFERRED），PM 核可時需比較歷史版本而非當前狀態（PROPOSED）；可能導致研究員需頻繁手動保存或重新整理頁面（UNKNOWN）。\ndifferentiators：【架構】採用 Git-like 的版本控制機制管理標記狀態（DIFFERENT FROM A/B）；【流程】採用「標記 - 快照生成 - 版本比較」的非即時協作模式；【介面】提供時間軸視圖，讓使用者可回溯查看標記演變過程。\nbest_for：適合需要保留所有決策痕跡、團隊成員不在同一時段工作、或研究專案涉及複雜法規審計的情境。"
   }
  },
  {
   "aspect": "最適合情境",
   "values": {
    "A": "適合訪談逐字稿較短（<10 頁）、需要即時團隊腦力激盪與快速定稿的情境。",
    "B": "適合訪談量較大、需要從大量資料中快速找出特定主題或矛盾點進行驗證的情境。",
    "C": "適合需要保留所有決策痕跡、團隊成員不在同一時段工作、或研究專案涉及複雜法規審計的情境。"
   }
  },
  {
   "aspect": "主要取捨",
   "values": {
    "A": "開發需投入前端即時渲染效能（CONFIRMED）；無法像後端批處理般支援超長檔案的自動摘要生成（UNKNOWN）",
    "B": "犧牲了即時編輯的流暢感（INFERRED）；需增加後端索引服務以支援搜尋（PROPOSED）",
    "C": "犧牲了多人同時編輯的即時性（INFERRED）；PM 核可時需比較歷史版本而非當前狀態（PROPOSED）"
   }
  },
  {
   "aspect": "功能數（must）",
   "values": {
    "A": "5（5）",
    "B": "6（4）",
    "C": "6（4）"
   }
  },
  {
   "aspect": "畫面數",
   "values": {
    "A": "1",
    "B": "4",
    "C": "4"
   }
  },
  {
   "aspect": "使用者流程數",
   "values": {
    "A": "2",
    "B": "3",
    "C": "2"
   }
  },
  {
   "aspect": "系統元件",
   "values": {
    "A": "Frontend Rendering Engine、Segment Service API、Real-time Sync Gateway、Auth & Access Control Layer、Storage Backend",
    "B": "Web Client (Browser)、API Gateway、Search Index Service、Document Processing Service、Task Management Service、Reporting Engine",
    "C": "Web Client (React/Vue)、API Gateway、Text Processing Service、Version Control Service、Document Storage、Audit Log Service"
   }
  },
  {
   "aspect": "資料實體數",
   "values": {
    "A": "3",
    "B": "4",
    "C": "5"
   }
  },
  {
   "aspect": "高風險數",
   "values": {
    "A": "1",
    "B": "2",
    "C": "1"
   }
  },
  {
   "aspect": "成本估算",
   "values": {
    "A": "UNKNOWN［UNKNOWN］",
    "B": "UNKNOWN - 需視伺服器資源與開發人力而定，初期預估需建置 Search Cluster 與檔案儲存空間。［INFERRED］",
    "C": "$80,000 - $150,000 USD (Initial Development)［INFERRED］"
   }
  },
  {
   "aspect": "工期估算",
   "values": {
    "A": "8-12 weeks (INFERRED)［UNKNOWN］",
    "B": "UNKNOWN - 預計 4-8 週（含搜尋引擎設定、索引邏輯開發與 API 整合）。［INFERRED］",
    "C": "4 - 6 Months［INFERRED］"
   }
  },
  {
   "aspect": "獨有功能",
   "values": {
    "A": "即時標記與註解工具、標記狀態即時同步、片段 (Segment) 資料庫結構、版本比較視窗模式、逐字稿匯入與渲染",
    "B": "倒排索引關鍵字搜尋引擎、審核狀態追蹤與匯出報告、待辦事項清單式 PM 審核介面、檔案匯入與授權驗證管理、片段內容預覽視窗、片段標記與註解功能",
    "C": "時間軸快照視圖（Timeline View）、標記編輯器（靜態模式）、版本比較與差異視圖（Diff Viewer）、研究摘要匯出、逐字稿匯入與授權驗證、驗收條件設定與核可流程"
   }
  }
 ],
 "traceability": {
  "A": [
   {
    "req": "REQ-001",
    "fr": "A-FR-001",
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
     "A-AC-001"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-001",
    "fr": "A-FR-002",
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
     "A-AC-002"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-001",
    "fr": "A-FR-004",
    "ui": [],
    "cmp": [],
    "ac": [
     "A-AC-004"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-001",
    "fr": "A-FR-005",
    "ui": [],
    "cmp": [],
    "ac": [
     "A-AC-005"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-002",
    "fr": "A-FR-003",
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
     "A-AC-003"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-003",
    "fr": "",
    "ui": [],
    "cmp": [],
    "ac": []
   }
  ],
  "B": [
   {
    "req": "REQ-001",
    "fr": "B-FR-001",
    "ui": [
     "B-UI-001",
     "B-UI-002",
     "B-UI-003",
     "B-UI-004"
    ],
    "cmp": [
     "B-CMP-001",
     "B-CMP-002",
     "B-CMP-003",
     "B-CMP-004",
     "B-CMP-005",
     "B-CMP-006",
     "B-CMP-007",
     "B-CMP-008",
     "B-CMP-009",
     "B-CMP-010",
     "B-CMP-011",
     "B-CMP-012",
     "B-CMP-013"
    ],
    "ac": [
     "B-AC-001"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-001",
    "fr": "B-FR-002",
    "ui": [
     "B-UI-002",
     "B-UI-003",
     "B-UI-004"
    ],
    "cmp": [
     "B-CMP-004",
     "B-CMP-005",
     "B-CMP-006",
     "B-CMP-007",
     "B-CMP-008",
     "B-CMP-009",
     "B-CMP-010",
     "B-CMP-011",
     "B-CMP-012",
     "B-CMP-013"
    ],
    "ac": [
     "B-AC-002"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-002",
    "fr": "B-FR-004",
    "ui": [
     "B-UI-004"
    ],
    "cmp": [
     "B-CMP-007",
     "B-CMP-011",
     "B-CMP-012",
     "B-CMP-013"
    ],
    "ac": [
     "B-AC-004"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-002",
    "fr": "B-FR-005",
    "ui": [
     "B-UI-002",
     "B-UI-003"
    ],
    "cmp": [
     "B-CMP-004",
     "B-CMP-005",
     "B-CMP-006",
     "B-CMP-007",
     "B-CMP-008",
     "B-CMP-009",
     "B-CMP-010"
    ],
    "ac": [
     "B-AC-005"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-002",
    "fr": "B-FR-006",
    "ui": [
     "B-UI-004"
    ],
    "cmp": [
     "B-CMP-007",
     "B-CMP-011",
     "B-CMP-012",
     "B-CMP-013"
    ],
    "ac": [
     "B-AC-006"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-003",
    "fr": "B-FR-006",
    "ui": [
     "B-UI-004"
    ],
    "cmp": [
     "B-CMP-007",
     "B-CMP-011",
     "B-CMP-012",
     "B-CMP-013"
    ],
    "ac": [
     "B-AC-006"
    ],
    "kind": "ui"
   }
  ],
  "C": [
   {
    "req": "REQ-001",
    "fr": "C-FR-001",
    "ui": [
     "C-UI-001"
    ],
    "cmp": [
     "C-CMP-001",
     "C-CMP-002",
     "C-CMP-003",
     "C-CMP-004",
     "C-CMP-005"
    ],
    "ac": [
     "C-AC-001"
    ],
    "kind": "background"
   },
   {
    "req": "REQ-001",
    "fr": "C-FR-002",
    "ui": [
     "C-UI-001"
    ],
    "cmp": [
     "C-CMP-001",
     "C-CMP-002",
     "C-CMP-003",
     "C-CMP-004",
     "C-CMP-005"
    ],
    "ac": [
     "C-AC-002"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-002",
    "fr": "C-FR-004",
    "ui": [
     "C-UI-003"
    ],
    "cmp": [
     "C-CMP-010",
     "C-CMP-011",
     "C-CMP-012"
    ],
    "ac": [
     "C-AC-003"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-002",
    "fr": "C-FR-005",
    "ui": [
     "C-UI-004"
    ],
    "cmp": [
     "C-CMP-013",
     "C-CMP-014",
     "C-CMP-015",
     "C-CMP-016"
    ],
    "ac": [
     "C-AC-004"
    ],
    "kind": "ui"
   },
   {
    "req": "REQ-003",
    "fr": "C-FR-006",
    "ui": [],
    "cmp": [],
    "ac": [],
    "kind": "background"
   }
  ]
 },
 "validation": {
  "passed": true,
  "issues": [
   {
    "code": "BAD_LAYOUT",
    "severity": "warning",
    "message": "A-UI-001 區塊「版本比較浮動視窗」超出 12 欄網格（x=10, w=3）",
    "proposal_id": "A",
    "refs": [
     "A-UI-001"
    ]
   },
   {
    "code": "UNKNOWN_REQ_REF",
    "severity": "warning",
    "message": "A-DEC-001 引用不存在的需求 ['A-FR-004']",
    "proposal_id": "A",
    "refs": [
     "A-DEC-001"
    ]
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "開發階段「基礎架構與資料匯入」引用不存在的功能 ['MOD-1']",
    "proposal_id": "B",
    "refs": []
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "開發階段「檢索引擎整合」引用不存在的功能 ['MOD-3']",
    "proposal_id": "B",
    "refs": []
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "開發階段「PM 審核介面開發」引用不存在的功能 ['MOD-4']",
    "proposal_id": "B",
    "refs": []
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "開發階段「核心標記功能」引用不存在的功能 ['MOD-2']",
    "proposal_id": "C",
    "refs": []
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "開發階段「PM 核可視圖」引用不存在的功能 ['MOD-3']",
    "proposal_id": "C",
    "refs": []
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "開發階段「驗收流程整合」引用不存在的功能 ['MOD-4']",
    "proposal_id": "C",
    "refs": []
   },
   {
    "code": "DANGLING_REF",
    "severity": "warning",
    "message": "開發階段「匯出功能」引用不存在的功能 ['MOD-5']",
    "proposal_id": "C",
    "refs": []
   },
   {
    "code": "BAD_LAYOUT",
    "severity": "warning",
    "message": "C-UI-002 區塊「Snapshot Detail Pane」超出 12 欄網格（x=12, w=12）",
    "proposal_id": "C",
    "refs": [
     "C-UI-002"
    ]
   }
  ],
  "diversity": {
   "A-B": 0.855,
   "A-C": 0.826,
   "B-C": 0.827
  }
 },
 "decision_items": [
  "缺失（normal）constraints.budget：未提供預算限制",
  "缺失（normal）constraints.deadline：未提供期限限制",
  "方案 A 的成本／工期為 UNKNOWN，需補資料確認",
  "方案 B 的成本／工期為 INFERRED，需補資料確認",
  "方案 C 的成本／工期為 INFERRED，需補資料確認"
 ],
 "selection": null
}
```
<!-- canonical-spec:end -->
