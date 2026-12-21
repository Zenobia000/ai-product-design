# SRS：PAIN 社群痛點收集與分群

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿
>
> **模組邊界：提議**（T102；代碼與邊界由架構師 T101 收斂，收斂後本檔改名或合併）。
>
> **T102b 對齊（依 T99c 定案，ADR-004 A.12 第 19 點、ADR-006 §6）**：①佇列改 `local_gpu`／`cloud`，依路由決定；②`PainSelection` 列入 A.12 第 19.4 點，**取代** `PainPointCluster.selected_cluster_ids`（該欄刪除）；`PainPointCluster` 只收貼文與評價，開放題分群用 `OpenAnswerCluster`（開放題來源值已刪除）；③二次確認改為 CORE 共用檢查（422 `confirmation_required`／409 `confirmation_mismatch`）；④`pain_cluster` 照 19.8 列入 TaskType；⑤資料負責人＝任一專案成員（19.2）；⑥改用地端重試用 CORE `POST /api/v1/runs/{run_id}/retry-onprem`。
>
> **T107 對齊（依 A.12 第 20 點）**：①`PainPointCluster` 欄位照本檔（`unclustered_refs` 改名 `unclustered_post_refs`）、`Evidence.author_type`（匯入時由種子標註或人填，不由模型猜，只用於 `public_post`）與 `Evidence.import_batch_id`（系統欄位，同批次，供整批改標分級）由提議改為已決（20.6）；②拿掉 `record_human_action` 佔位，`PainSelection` 維持人工紀錄物件（19.4），是否列入決策紀錄清單待 T103／T101；③`retry-onprem` 冪等鍵加 `route_override`、`retry_of`（20.6）；④`AccessLink` 歸 core（20.3），本模組不使用連結。
>
> **用途**：一個功能模組一份。目的是讓模組的**切片**可以被追蹤和推進：每條需求都屬於一個切片，每個切片都有排程、完成條件與狀態。細節放在連結的完整規格或 ADR，本檔只留推進時要看的東西。
>
> **語域**：L2／L3 橋接。業務詞與工程詞並列；欄位名稱以 [ADR-004 附錄 A（含 A.12 提議）](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) 為準。
>
> **範圍變更**：本模組由使用者 2026-12-21 的 D-005（範圍擴大，F03；原 PRD §4.4 後續項）與 D-006（demo 非機敏走雲端 Claude）納入首版。第二輪決定一併適用：a（公開社群貼文 `public_post` **不算**可用真人證據，只支持「補證」與假設驗證）、Q-007（AI 面板可放決策按鈕、二次確認）、D2 系列（Celery＋Redis、心跳、失敗通知）、d（改用地端重試）、f（Q-009 社群爬取條款與個資維持待確認）。PRD 版本 v0.8（[§3.2 US-015](../02_project_brief_and_prd.md)）。

---

## 0. 文件資訊

| 欄位 | 內容 |
| --- | --- |
| 模組 | PAIN 社群痛點收集與分群（Community Pain Points）；涵蓋 F03；內含「來源匯入器」（供 SURV 匯入商店評價共用） |
| 里程碑／週次 | 本輪 demo（範圍擴大）；週次待排（Q-006） |
| 負責人 | 功能：待 PM 指派（Q-006）／模型：AI科學家（T95 規格 F03） |
| 關聯 | 上游 [CORE](./00-CORE-core-shared-capabilities.md)（Run、模型閘道、Evidence 血緣）、[KICK](./01-KICK-zero-to-one-kickoff.md)（0→1 專案與研究設定）、[INTK](./07-INTK-conversational-intake.md)（專案建立）；下游：人設與辯論 PERS、問卷 SURV、概念書 CNPT（皆以選定痛點為輸入）；讀取：[GUIDE](./06-GUIDE-ai-guide-stage-rail.md)（階段完成判準）；完整規格：端點草案 [06_api/PAIN-api-draft](../06_api/PAIN-api-draft.md) |
| 來源 | PRD US-015、§3.3 F03、§4.2；BDD [`15-community-pain-points.feature`](../03_bdd/features/15-community-pain-points.feature)；[ADR-011](../04_adr/ADR-011-external-community-data-acquisition.md)、[ADR-003](../04_adr/ADR-003-model-routing-and-data-boundary.md)、[ADR-004 附錄 A.12](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)、[ADR-015](../04_adr/ADR-015-synthetic-persona-and-debate-contract.md)、[ADR-006](../04_adr/ADR-006-async-task-queue.md)；AI 規格 [scope-expansion-ai-specs](../ai/scope-expansion-ai-specs.md) F03；畫面 [zero-to-one-expansion-screens-spec](../design/zero-to-one-expansion-screens-spec.md) N2 |
| **切片進度** | 0／4（PAIN-1：未開始） |

---

## 1. 範疇

### 1.1 目的

0→1 研究員手上沒有真人訪談之前，網路上的公開抱怨是最快的線索，但幾百則貼文讀不完，也不能把「網友說的」直接當成需求證據。本模組讓研究員把 PTT、Dcard、Mobile01 等社群貼文經「來源匯入器」存進專案，由 AI 整理成數個痛點群（每群附原文引述、來源與抱怨者類型，標「AI 整理」），每則引述都能回查原貼文；**要解決哪幾個痛點由人選定並寫下理由，AI 只排序與建議**。demo 以去識別化的種子資料示範，正式取得方式、服務條款與個資處理待確認（Q-009）。

### 1.2 適用範圍（ODD）

| 維度 | 保證範圍 | 已知失效／未驗證 |
| --- | --- | --- |
| 資料來源 | 經「來源匯入器」進來的貼文；demo 只接預先整理並去識別化的種子檔（ADR-011 §3 選項 D） | 即時爬取、官方介面、人工匯入的正式實作待確認（Q-009；服務條款與個資依據未查核，不得寫成可行）；種子貼文來源、筆數、整理者待確認 |
| 證據身分 | 每則貼文存為 `Evidence`（`kind=public_post`）；**不計入可用真人證據**（使用者第二輪決定 a），型別上不得出現在 DIRC／TRIA 的 `evidence_ids`；只能被痛點群、`Hypothesis`、概念書引用為來源 | A.12 第 19.1 點已定案：可用證據＝`human_observation`＋`survey_response`，`public_post` 不算 |
| 資料分級 | `public_post` 預設 `unknown`（只走地端）；demo 由資料負責人（任一專案成員，A.12 第 19.2 點）在匯入時**一次標 `exportable`**（人工紀錄：AuditRecord，記操作者、時間、物件、前後分級）後才可走雲端 Claude（`claude-sonnet-5-5`）；含個人自述疑慮的批次維持 `unknown` | 設計稿 N2 寫「公開貼文，雲端處理（非機敏）」，與 ADR-011 §3.4 預設 `unknown` 的銜接：匯入時人工改標（PM 已採用，§6.2 #3） |
| 規模 | 單案、一個 0→1 專案；群數上限 8、每群引述上限 3（AI 規格，程式截斷）；貼文筆數上限待確認 | 地端 8B 對分群品質**未實測** |

### 1.3 不做

* **AI 代替人選定要解決的痛點**：AI 只排序與建議；選定與理由是人工紀錄（`created_by` 必須是人）。
* **把痛點群或貼文當證據**：群標題、摘要與分群是 AI 推測；貼文是「真人寫的」但不是研究團隊觀察到的，不計可用真人證據。
* **即時爬取與反爬處理**：demo 不做；只換「來源匯入器」背後實作時再議（ADR-011 §4）。
* **儲存原始帳號或個人頁網址**：只存平台代號的雜湊與抱怨者類型輪廓。
* **依聲量排序或做輿情統計**：畫面說明「不排聲量，只整理大家在抱怨什麼」。
* **商店評價與競品缺口分析**：屬 SURV（共用本模組的匯入器介面）。

### 1.4 名詞

* **來源匯入器（`source_importer`）**：取得外部公開資料的模組內介面，只收「來源平台、原文、原文網址、發文時間、發文者代號」；換取得方式只換實作，不動下游（ADR-011 §3.1）。
* **公開貼文（`Evidence.kind=public_post`）**：新增欄位 `source_platform`（ptt／dcard／mobile01／other）、`source_url`、`posted_at`、`author_hash`（系統欄位，由匯入器計算，不存原帳號）。
* **痛點群（`PainPointCluster`，A.12 第 12、17 點）**：一次分群 Run 的整組結果（`clusters[]`、`unclustered_post_refs`）；只收貼文與評價（無開放題來源值，開放題分群屬 SURV 的 `OpenAnswerCluster`）；**沒有 `selected_cluster_ids`**（選擇由 `PainSelection` 另存）；版本化；`origin=ai_draft`；人調整（合併、改名）寫新版本。
* **選定痛點（`PainSelection`，A.12 第 19.4 點）**：人選出要解決的痛點與理由的人工紀錄（版本化，只由人寫入）；不是證據；取代 `PainPointCluster.selected_cluster_ids`。
* **抱怨者類型（`who`／`author_type`）**：來自種子標註（例：家長、上班族），不由模型猜測個人身分。
* **未分群**：沒被歸到任何一群的貼文，由程式列出，不丟掉。

### 1.5 切片追蹤

> 狀態：`未開始`／`進行中`／`已完成`／`延後`／`受阻`。完成＝DoD 示範通過，且列出的 BDD 情境都跑過。週次待排（Q-006）。
>
> **依賴順序**：PAIN-1 → PAIN-2 → PAIN-3 → PAIN-4。PAIN-3 可略過（沒有社群資料時整步可略過，設計稿 N2「空」狀態）。

| 切片 | 內容 | 需求 | 依賴 | 佇列 | DoD（可示範的行為） | BDD 情境 | 狀態 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **PAIN-1** | 來源匯入器＋種子貼文存為 `Evidence(public_post)`；分級預設未知、資料負責人匯入時改標可外送；型別上擋掉「當證據」 | FR-PAIN-01、02、03、04 | CORE-1～4（Evidence 寫入、人工紀錄）、KICK-1（0→1 專案） | 無（同步 API；種子檔量小） | 對一個 0→1 專案匯入種子檔，列出全部貼文（含 `source_platform`、`source_url`、`author_hash`，無原帳號）；分級預設「未知・只在地端處理」；資料負責人改標整批可外送後清單顯示「雲端處理（非機敏）」；嘗試把貼文放進方向決策證據欄被拒絕 | `15-community-pain-points.feature`／Background「一個 0→1 專案已匯入社群貼文」；其餘無專屬 Scenario（§6.2 #1） | 未開始 |
| **PAIN-2** | AI 分群（單一 Celery 任務，佇列依路由）＋引述回查原貼文：痛點群附引述、來源、抱怨者類型，標「AI 整理」；引述逐字比對；未分群列出；心跳與失敗通知；雲端失敗改用地端重試 | FR-PAIN-05、06、07、08、09、14 | PAIN-1；INTK-1 非必要 | 依路由：`cloud`（批次標 `exportable`）／`local_gpu`（`unknown`、`sensitive`、改用地端重試） | 對種子貼文按「整理」，列出數個痛點群（每群附引述與抱怨者類型、標 AI 整理）；點一則引述顯示原貼文與來源；引述逐字比對 100% 通過；每則貼文最多一群、未分群數如實顯示；停掉模型顯示失敗與重試，原始貼文不遺失 | 「AI 把貼文整理成痛點群」「引述可回查原貼文」 | 未開始 |
| **PAIN-3** | 人選痛點＋理由（`PainSelection`）：AI 不代選；人按「採納」前二次確認，列出依據與還沒驗證的事；寫入決策紀錄 | FR-PAIN-10、11、15 | PAIN-2、GUIDE-5～7（AI 面板按鈕與二次確認，可略過：僅主內容按鈕也可示範） | 無（同步 API） | PM 勾選 2 個痛點、寫理由，按「採納」，二次確認對話框列出引述來源數與「全部是 AI 整理、還沒驗證」；確認後記錄選定的痛點、理由、選定者、時間；要求 AI 直接選定時只得到建議、沒有任何紀錄；未選任何痛點按採納被擋 | 「由人選定要解決的痛點並記錄理由」「AI 不代替人選定痛點」 | 未開始 |
| **PAIN-4** | 調整分群（合併、改名寫新版本）與失敗／部分來源失敗處理 | FR-PAIN-12、13 | PAIN-2 | 依路由：`cloud`／`local_gpu`（重新分群時） | 把兩群合併並改名，產生痛點群新版本、前版保留，引述全數仍可回查；某來源這次沒有資料時畫面標「{來源} 這次沒有取得資料」，其他來源照常；分群中途失敗保留原始貼文並可重試 | 缺口（§6.2 #2） | 未開始 |

---

## 2. 系統設計

### 2.1 邏輯元件

| 元件 | 職責 |
| --- | --- |
| 痛點分群頁（N2）（Web UI） | 來源摘要與各來源則數、痛點群清單、詳情（引述 3 則、看原文、誰在抱怨）、核取方塊選痛點、「採納 n 個痛點」 |
| 來源匯入器（`source_importer`，PAIN 模組內介面） | 只收 `{source_platform, text, source_url, posted_at, author_code}`；計算 `author_hash`；寫 `Evidence(public_post)`；demo 實作＝讀種子檔 |
| 分群任務（Celery，依路由進 `cloud` 或 `local_gpu`，ADR-006 §6.1） | `pain_cluster`：呼叫模型分群、檢查器逐字比對引述、計數由程式算；寫 `PainPointCluster` |
| 選定服務 | 寫 `PainSelection`（人工紀錄）；二次確認走 CORE 共用檢查；不列入決策紀錄清單（A.12 20.8：清單只列 `Decision`，已決）（§6.2 #5；不再用 `record_human_action` 佔位） |
| 模型閘道（CORE） | 依貼文批次的最嚴 `sensitivity` 路由；`exportable` 才可走 `claude-sonnet-5-5`；失敗不自動改走 |

### 2.2 狀態

> 「流程跑完」與「目標達成」分開；痛點群的狀態由內容推算、**不儲存**。

| 狀態 | 條件 | 讀者看到 |
| --- | --- | --- |
| `[EMPTY]` | 專案沒有 `public_post` | 「還沒有社群資料。可以略過這一步」＋略過 |
| `[IMPORTED]` | 有貼文、尚無分群 | 貼文清單與來源摘要；「整理」 |
| `[CLUSTERING]` | `pain_cluster` Run 為 `RUNNING` | 「整理中…（n 則）」 |
| `[CLUSTERED]` | 有最新 `PainPointCluster`、尚無選定 | 痛點群清單、「◇ AI 分群・還沒驗證」 |
| `[PARTIAL]` | 某來源沒有取得資料或有貼文未分群（流程跑完、目標未全達） | 逐項說明來源與未分群數 |
| `[SELECTED]` | 有 `PainSelection`（最新分群版本被選定） | 「已採納 n 個痛點（記錄人、時間）」，清單唯讀 |
| `[ERROR]` | `pain_cluster` Run 為 `ERROR` | 失敗原因與重試；雲端不可用時另有「改用地端重試」 |

### 2.3 輸入／輸出

* **輸入**：種子貼文檔（經匯入器）、資料負責人的分級標註、研究員的選定與理由、合併／改名操作。
* **輸出**：`Evidence(public_post)`、`PainPointCluster`、`PainSelection`、`Run` 與模型呼叫紀錄；選定痛點供 PERS、SURV、CNPT 讀取。

### 2.4 流程與佇列

本模組沒有等人的循環，不需要 LangGraph；`pain_cluster` 是單一 Celery 任務（佇列依路由：批次最嚴分級為 `exportable`→`cloud`，`unknown`／`sensitive`→`local_gpu`；改用地端重試→`local_gpu`），為 CORE `Run`（`task_type=pain_cluster`，A.12 第 19.8 點）：

1. 受理：任務層冪等鍵＝`project_id`＋`pain_cluster`＋排序後 `input_refs`（貼文 ref）雜湊；重複請求回既有 Run。
2. 執行：依批次最嚴分級路由 → 模型輸出 `clusters`（schema 見 AI 規格 F03）→ 檢查器（引述為原文連續子字串、`post_ids` 屬輸入、每貼文至多一群、群數與引述數上限由程式截斷並記 `review_flag`）→ 程式計算每群貼文數與來源數 → 寫 `PainPointCluster` v1。
3. 心跳（D2-1）：任務執行中定時回報，取代固定 300 秒判卡住；失敗（D2-2）由 CORE 通知能力通知發起人（CORE 缺口，§6.2 #4）。
4. 失敗：`cloud_model_unavailable`、`local_model_unavailable`、`model_output_invalid`、`timeout`、`budget_exceeded`；皆不顯示半成品、不自動改走；雲端失敗時由人按「改用地端重試」。

---

## 3. 功能需求

### 3.1 流程

1. 資料負責人（或研究員）把種子貼文匯入專案，並對整批標分級（預設未知；標可外送是人工紀錄）。
2. 研究員按「整理」，系統建立分群任務，完成後列出痛點群（標「AI 整理」）。
3. 研究員逐群查看引述與抱怨者類型，點引述回查原貼文；可合併、改名（新版本）。
4. **人工把關點**：研究員／PM 勾選要解決的痛點、寫理由、按「採納」並二次確認；系統記錄選定者與時間。AI 不代選。
5. 選定結果成為 PERS（辯論）、SURV（缺口與問卷）與 CNPT（概念書）的輸入。

### 3.2 規則與參數

| 規則／參數 | 值 | 來源或理由 |
| --- | --- | --- |
| 匯入器輸入欄位 | 來源平台、原文、原文網址、發文時間、發文者代號 | ADR-011 §3.1 |
| `author_hash` | 系統欄位；不存原帳號、不存個人頁網址 | ADR-011 §3.3；A.12 §1 |
| 預設分級 | `unknown`；資料負責人逐批改標 `exportable` | ADR-011 §3.4 |
| 可用真人證據 | `public_post` 不計；`Evidence.usable` 判定不受影響，但「可用證據」共用函式不收 | 使用者第二輪決定 a |
| 群數上限、每群引述上限 | 8、3（程式截斷）；貼文筆數上限待確認 | AI 規格 F03 |
| 每則貼文歸屬 | 至多一群；未分群由程式列出 | AI 規格 F03 |
| 數字 | 「N 則貼文／M 個來源」由程式依 `post_ids` 計數，模型不寫數字 | AI 規格 F03 |
| 引述 | 必須是原貼文的連續子字串（逐字比對） | AI 規格 F03 |
| 抱怨者類型 | 只來自種子標註（`author_type`） | AI 規格 F03 |
| 選定 | 至少選 1 個痛點；理由必填；`created_by` 必須是人；採納需二次確認（Q-007） | PRD US-015；設計稿 N2；使用者第二輪決定 |
| 模型 | `claude-sonnet-5-5`（可外送批次）或地端；預算待確認 | 使用者第二輪決定；D-006 |
| 冪等 | 匯入批次、選定為建立層（`Idempotency-Key` 必帶）；分群走任務層 | CORE §3.0 |

### 3.3 異常行為

| 情境 | 系統行為 | 狀態 |
| --- | --- | --- |
| 專案沒有社群資料 | 顯示空狀態並可略過本步驟 | `[EMPTY]` |
| 某來源這次沒有取得資料 | 該來源標「這次沒有取得資料」，以下只含其他來源 | `[PARTIAL]` |
| 有貼文沒歸到任何群 | 列為「未分群」並顯示數量，不丟掉 | `[PARTIAL]` |
| 模型輸出的引述不是原文子字串 | 該引述丟棄並記 `review_flag`；整群沒有任何合規引述時該群不顯示 | `[PARTIAL]` |
| 模型輸出不合 schema、逾時、被截斷 | 不顯示半成品；原始貼文不遺失；可重試 | `[ERROR]` |
| 批次分級 `unknown` 且地端不可用 | 不提供改走雲端；可稍後重試 | `[ERROR]` |
| 雲端失敗 | 提供人按下的「改用地端重試」（新 Run，記錄觸發者）；不自動改走 | `[ERROR]` |
| 未選任何痛點就按採納 | 擋下並提示「請至少選 1 個痛點」 | `[CLUSTERED]` |
| 要求 AI 直接選定痛點 | AI 只給建議，不寫任何 `PainSelection` | `[CLUSTERED]` |
| 重複送出採納 | 只記錄一筆，回傳既有紀錄 | `[SELECTED]` |
| 嘗試把貼文或痛點群放進方向決策／判定的證據欄 | 型別拒絕，提示「公開貼文不是可用真人證據，只能支持補證與假設驗證」 | — |

### 3.4 需求與驗收

> BDD 欄以 `.feature` 檔名＋Scenario 標題引用；「缺口」表示現有 feature 沒有對應 Scenario（本批不改 `.feature`，登記於 §6.2）。feature 15 以下簡稱「15 feature」。

| ID | 需求 | 通過條件 | 驗收方式／BDD | 切片 | 狀態 |
| --- | --- | --- | --- | --- | --- |
| **FR-PAIN-01** | 提供「來源匯入器」介面，只收來源平台、原文、原文網址、發文時間、發文者代號；demo 只接種子檔 | 以種子檔匯入後，專案內出現對應筆數的貼文；匯入器介面沒有任何接收原帳號或個人頁網址的欄位；換實作不改下游端點 | 15 feature／Background（已匯入社群貼文）；匯入器本身缺口（§6.2 #1） | PAIN-1 | 未開始 |
| **FR-PAIN-02** | 每則貼文存為 `Evidence(kind=public_post)`，含 `source_platform`、`source_url`、`posted_at`、`author_hash`（系統欄位） | 每筆有上述欄位；請求自帶 `author_hash` 被拒（422）；資料庫查不到原帳號；每筆可被引用與撤回 | 缺口（§6.2 #1） | PAIN-1 | 未開始 |
| **FR-PAIN-03** | 貼文預設分級 `unknown`（只走地端）；資料負責人可逐批改標「可外送」，改標是人工紀錄 | 匯入後 `sensitivity=unknown`；改標後有操作者、時間、前後值的紀錄；`module:*` 不得改標；標為 `unknown` 的批次驗收期間外部模型呼叫＝0 | 缺口（§6.2 #1、#3） | PAIN-1 | 未開始 |
| **FR-PAIN-04** | `public_post` 不計入可用真人證據；任何 `evidence_ids` 欄位拒收 | 把 `public_post` 或痛點群放進 DIRC／TRIA／Judgment 的 `evidence_ids` 一律被拒（沿用 CORE 引用類型錯誤）；可被 `Hypothesis`、痛點群、概念書引用為來源 | 缺口（§6.2 #1）；同型情境見 `16-persona-debate.feature`／辯論內容不能當作證據 | PAIN-1 | 未開始 |
| **FR-PAIN-05** | AI 把貼文整理成數個痛點群，標「AI 整理」；數字由程式算 | 完成後 `PainPointCluster` 含 ≤8 群；每群貼文數與來源數等於 `post_refs` 計數；每則貼文至多屬於一群；未分群貼文列出且總數吻合（分群＋未分群＝輸入） | 15 feature／AI 把貼文整理成痛點群 | PAIN-2 | 未開始 |
| **FR-PAIN-06** | 每個痛點群附原文引述、來源與抱怨者的類型 | 每群有 1～3 則引述、各帶來源平台與 `author_type`；`who` 僅來自輸入中出現過的 `author_type` | 15 feature／AI 把貼文整理成痛點群（And 句） | PAIN-2 | 未開始 |
| **FR-PAIN-07** | 引述必須是原貼文的連續子字串 | 檢查器逐字比對，通過率 100%；不合規的引述被丟棄並計入 `review_flag` | 缺口（§6.2 #2；AI 門檻見 §4） | PAIN-2 | 未開始 |
| **FR-PAIN-08** | 每則引述可回查原貼文與來源 | 點引述得到所在 `Evidence` 與 `source_url`、`source_platform`；原貼文已撤回時標「已撤回」 | 15 feature／引述可回查原貼文 | PAIN-2 | 未開始 |
| **FR-PAIN-09** | 模型路由依批次最嚴分級；`unknown`／`sensitive` 只走地端；失敗不自動改走 | `unknown` 批次整理期間外部呼叫數＝0；`exportable` 批次可走雲端並寫 `ModelCallRecord.model` | 缺口（§6.2 #2、#3） | PAIN-2 | 未開始 |
| **FR-PAIN-10** | 由人選定要解決的痛點並寫理由，系統記錄選定的痛點、理由、選定者與時間 | 至少選 1 個、理由非空；`PainSelection.created_by` 為人；回查得到 `cluster_refs`、理由、時間；採納前顯示二次確認；請求帶 CORE 共用檢查的 `confirmation`（A.12 第 19.6 點）：缺→422 `confirmation_required`，與伺服端以規則重算的依據與未驗證數不符→409 `confirmation_mismatch`；重送只一筆 | 15 feature／由人選定要解決的痛點並記錄理由 | PAIN-3 | 未開始 |
| **FR-PAIN-11** | AI 不代替人選定痛點 | 要求 AI 選定時，AI 只提出建議；`PainSelection` 數不變；`module:*` 呼叫選定端點被拒（403） | 15 feature／AI 不代替人選定痛點 | PAIN-3 | 未開始 |
| **FR-PAIN-12** | 研究員可調整分群（合併、改名），寫成新版本 | 調整後 `PainPointCluster` 版本＋1、前版不變；引述仍可回查；已被 `PainSelection` 引用的舊版標示不受影響 | 缺口（§6.2 #2） | PAIN-4 | 未開始 |
| **FR-PAIN-13** | 失敗與部分來源失敗時原始貼文不遺失、其他來源照常，並逐項說明 | 模擬某來源無資料、分群失敗：貼文數不變；畫面分別標示；可重試 | 缺口（§6.2 #2） | PAIN-4 | 未開始 |
| **FR-PAIN-14** | 分群任務有心跳；失敗時主動通知；雲端失敗提供「改用地端重試」（任務層冪等鍵含 `route_override`、`retry_of`，連按同一重試只開一個新 Run，A.12 第 20.6 點）且不自動改走 | 以測試短間隔：停止心跳判卡住並可重試；`ERROR` 時發出通知事件；改用地端重試產生新 Run、記錄觸發者與 `route_override=onprem`，未按前沒有任何自動呼叫 | 缺口（§6.2 #4） | PAIN-2 | 未開始 |
| **FR-PAIN-15** | 選定後本專案的痛點狀態可被下游讀取（作為辯論、問卷、概念書輸入） | `GET` 選定紀錄回最新 `PainSelection`；下游以 `Ref{id,version}` 引用，不複製內容 | 缺口（§6.2 #5） | PAIN-3 | 未開始 |

**US 允收條件 → FR 對照**

| 來源 | 允收條件（拆句） | FR |
| --- | --- | --- |
| US-015 | 可匯入 PTT、Dcard、Mobile01 等社群貼文 | FR-PAIN-01、02、03 |
| US-015 | demo 以種子資料示範，正式取得方式、服務條款與個資處理待確認（Q-009） | FR-PAIN-01（只接種子檔）；§6.2 #7 |
| US-015 | AI 把貼文分成痛點群，標示為 AI 整理 | FR-PAIN-05 |
| US-015 | 每群附原文引述、來源與抱怨者的類型 | FR-PAIN-06、07 |
| US-015 | 每則引述可回查原貼文 | FR-PAIN-08 |
| US-015 | 要解決哪些痛點由研究員或 PM 選定並記錄理由 | FR-PAIN-10、15 |
| US-015 | AI 不代為選擇 | FR-PAIN-11 |
| （ADR-011、第二輪 a、d、D2） | 分級與路由、不當證據、調整、失敗、心跳與通知 | FR-PAIN-03、04、09、12、13、14 |

---

## 4. AI／演算法驗收

> 門檻引用 [scope-expansion-ai-specs](../ai/scope-expansion-ai-specs.md) F03 的 demo 門檻；**本輪沒有任何一項實測過**。分群品質不設數字門檻，由人工核對。production 門檻待確認。

| ID | 指標 | 門檻 | 計算方式 | 切片 |
| --- | --- | --- | --- | --- |
| **AI-PAIN-01** | 引述逐字比對通過率（伺服端丟棄前） | demo：100% 通過（不合規引述必須在顯示前被檢查器擋下） | 模型輸出中為原貼文連續子字串的引述數 ÷ 全部引述數；以引述計 | PAIN-2 |
| **AI-PAIN-02** | 貼文歸屬唯一性 | demo：每則貼文最多一群（100%）；未分群數如實顯示 | 被歸入兩群以上的貼文數 ÷ 全部已分群貼文數；另驗「分群＋未分群＝輸入」 | PAIN-2 |
| **AI-PAIN-03** | 群內引用越界率 | 只記錄，待確認 | 輸出的 `post_ids` 不在輸入貼文的數量 ÷ 全部輸出 `post_ids` 數 | PAIN-2 |
| **AI-PAIN-04** | 人工核對：引述確實在講該痛點 | 抽查，每群至少 1 則由人確認（AI 規格人工核對點）；不設數字門檻 | 人工標註「是／否」；是的引述數 ÷ 抽查引述數（只記錄） | PAIN-2 |
| **AI-PAIN-05** | 回覆時間與逾時率 | 只記錄；逾時秒數待確認 | 同一批種子貼文整理時間分佈與超過逾時的比例；分母為送出的任務數 | PAIN-2 |

> 「不當證據」「AI 不代選」是結構保證（型別與端點檢查），以契約測試驗，不列為 AI 指標。

---

## 5. 非功能需求

| ID | 維度 | 通過條件 | 切片 |
| --- | --- | --- | --- |
| **NFR-PAIN-01** | 地端邊界（展開 NFR-01） | 驗收期間含 `unknown`／`sensitive` 貼文的模型呼叫目的地為外部的次數＝0（含失敗、重試、改用地端重試） | PAIN-1、PAIN-2 |
| **NFR-PAIN-02** | 去識別化 | 資料庫與任何回應中查不到原始帳號與個人頁網址（只有 `author_hash`） | PAIN-1 |
| 引用 | NFR-01 專案隔離與地端資料邊界 | 見 [CORE](./00-CORE-core-shared-capabilities.md)（他案讀不到貼文與痛點群；非成員 404） | PAIN-1～4 |
| 引用 | NFR-02 研究紀錄與決策一致性 | 見 CORE（選定與調整不重複寫、前版不變、可查選定者與時間） | PAIN-3、PAIN-4 |
| 引用 | NFR-03 可用性與成本 | 見 CORE（模型工作顯示狀態與逾時原因；記錄 `model` 與用量；預算待確認） | PAIN-2 |

---

## 6. 發布與待決

### 6.1 Gate

| Gate | 通過條件 | 對應切片 |
| --- | --- | --- |
| G1 單元 | 匯入器欄位與 `author_hash`、分群檢查器（逐字比對、每貼文至多一群、計數）、路由規則、`public_post` 型別拒絕的單元測試通過 | PAIN-1、2 |
| G2 整合 | feature 15 四個 Scenario 全數通過；§6.2 #1、#2 的契約測試（匯入欄位、型別拒絕、調整版本、部分失敗）通過 | PAIN-1～4 |
| G3 AI 驗收 | §4 指標已量測並記錄基線 | PAIN-2 |
| G4 上線準備 | NFR-PAIN-01、02 達標；阻擋缺陷 0；§6.2 #3、#4、#7 已決 | PAIN-4 |

### 6.2 阻擋項與待決

| # | 項目 | 類型 | 卡住哪個切片 | 決策者／最晚 |
| --- | --- | --- | --- | --- |
| 1 | BDD 缺口：匯入（含種子）、`author_hash` 去識別、預設分級與改標、`public_post` 不當證據（feature 15 只有分群、回查、選定、AI 不代選） | 待決（補 Scenario 屬 T100） | PAIN-1 | SA、T100 |
| 2 | BDD 缺口：引述逐字、調整分群（合併、改名）、部分來源失敗、未分群顯示、模型失敗與地端／雲端路由 | 待決 | PAIN-2、PAIN-4 | SA、T100 |
| 3 | 分級銜接：ADR-011 §3.4 預設 `unknown` vs 設計稿 N2「雲端處理（非機敏）」。本檔提議：demo 由資料負責人在匯入時整批改標 `exportable`（人工紀錄），其餘維持 `unknown`；PM 已採用，資料負責人＝任一專案成員（A.12 第 19.2 點），改標寫人工紀錄 | 已決（PM） | PAIN-1、2 | — |
| 4 | CORE 的 Run 心跳欄位與失敗通知通道（D2-1、D2-2）：心跳 15 秒×3、重排上限 3 次為 ADR-006 §6 已接受的假設；欄位與通知通道仍待 CORE 落實 | 待決（依賴 T101 與 CORE） | PAIN-2 | 架構師、PM |
| 5 | `PainSelection` 是 A.12 第 19.4 點的人工紀錄物件（只由人建立）；CORE-8 的決策紀錄清單目前只列 `Decision`（FR-CORE-23），`PainSelection` 不列入（A.12 20.8：決策紀錄清單只列 `Decision`）。本檔已移除 `record_human_action` 佔位（A.12 第 20.2 點只把 `ResearchAdoption` 併入 Decision，不含 `PainSelection`） | 已決（A.12 20.8） | PAIN-3 | 架構師、T103 |
| 6 | `PainSelection` 已列 A.12 第 19.4 點、`pain_cluster` 已列第 19.8 點；`PainPointCluster` 的欄位（`clusters[]`、`unclustered_post_refs`）照本檔與 API 草案，已由 A.12 第 20.6 點確認（`unclustered_refs` 改名 `unclustered_post_refs`）；`Evidence.author_type`、`Evidence.import_batch_id` 也由第 20.6 點定案；可用證據定義見第 19.1 點 | 已決（A.12 第 19、20.6 點） | PAIN-1、2 | 架構師 |
| 7 | Q-009：社群取得方式、服務條款、個資處理依據與保存期限；種子貼文來源、筆數、去識別化方式與整理者 | 待確認（使用者決定 f：維持待確認） | 正式版；demo 不卡 | 法務／資料負責人、PM |
| 8 | 0→1 外部來源 `public_post` 的 `round_ref` 填法（沿用既有輪次或另立收集輪次）；A.12 §9.2 | 待決 | PAIN-1 | 架構師 |
| 9 | 貼文筆數上限、分群逾時秒數、重試上限、預算（`claude-sonnet-5-5`） | 待確認 | PAIN-2 | AI科學家、PM |
| 10 | 具名負責人與週次（Q-006） | 待決 | 全部 | PM |

---

## 附錄：定稿自檢

- [x] 每條 FR 都有切片和狀態；每個切片都有 DoD、依賴、佇列與 BDD 情境
- [x] 第一個切片是端到端可示範的最薄 happy path（PAIN-1 匯入與清單）
- [x] 「流程跑完」和「目標達成」分成不同狀態（`[PARTIAL]` 與 `[CLUSTERED]`／`[SELECTED]`）
- [x] 每則相關 US 的允收條件都對到 FR（§3.4 對照表）
- [x] 沒有來源的數字一律寫「待確認」或「假設」
- [x] 人工把關點有需求、有驗收（FR-PAIN-10、11）
- [ ] 評估時沒有拿另一個模型的輸出當真值（評估集待 AI科學家建立，未量測）
