# ADR-006: 非同步任務佇列採用 Redis + Celery

> **狀態:** 已接受（Accepted） | **日期:** 2026-12-17（接受 2026-12-21） | **決策者:** 使用者（2026-12-21，D2、D2-1～D2-3）；架構師提案
>
> **Demo（[ADR-009 §7](./ADR-009-demo-tech-stack.md)）:** 2026-12-21 起 demo 也用 Redis＋Celery，不再簡化；下列 300 秒「demo 恢復規則」**已由 §6.2 心跳取代**，留作歷史。~~原文：本 ADR 的 Redis＋Celery 在 demo 以資料庫任務表＋單一 Worker 代替；冪等鍵規則不變。**demo 恢復規則**（T51）：任務表取出即刪，Worker 當機或「寫 run 與排入任務」之間中斷時，run 會停在 RUNNING 而無任務。Worker 啟動時（之後每次輪詢空閒時亦可）找出 `status`=RUNNING、`updated_at` 超過逾時門檻、且任務表中沒有該 `run_id` 的 run，重新排入；重投安全，因為執行前以 run 狀態去重（節點層冪等）。逾時門檻暫定 5 分鐘。~~

> **（歷史）原本的狀態說明:** `docs/prodcut_thinking.md` §6.1 把「Redis + Celery」列為「新增」、§6.2 拓撲圖含 Redis Job Queue 與 Celery Worker，但來源**沒有**與 LangGraph 內建背景執行、Postgres 佇列、FastAPI BackgroundTasks 的比較，也沒有規模與容量數據。因此本 ADR 的推薦屬於「來源方向＋本文取捨推論」，需技術負責人確認後才升為「已接受」。

相關決策：[ADR-001](./ADR-001-modular-monolith-vs-microservices.md)（模組化單體＋獨立 Worker）、[ADR-002](./ADR-002-langgraph-workflow-orchestration.md)（LangGraph 工作流與人工審核）、[ADR-004](./ADR-004-data-contract-and-evidence-lineage.md)（資料契約與證據血緣）、[ADR-005](./ADR-005-database-and-storage.md)（資料庫與物件儲存）、[ADR-007](./ADR-007-prototype-sandbox-and-ai-operation.md)（原型沙箱）、[ADR-008](./ADR-008-privacy-pipeline-and-media-processing.md)（影音與去識別化）。

---

## 1. 背景與問題

- **上下文**: 研究員送出 AI 預檢（M05）、訪談轉錄與說話者分離（M06）、影音精華剪輯等工作，都要跑很久，不能卡在一次 API 請求內。來源架構是「FastAPI 接收請求、Worker 處理長時間任務、LangGraph 管工作流狀態」（`prodcut_thinking.md` §5.6），並要求新增「工作佇列」（§5.1）。`remand.md` §4.4 也指出執行器需額外提供「任務排程、重試及資料聚合」能力。
- **問題**: 長時間任務（預檢、轉錄、剪輯）如何排程、重試，並保證**重複送出只產生一份結果**？
- **驅動因素/約束**:
  - US-002：「重複送出只建立一份結果」；研究員可查看進度與失敗原因，並重試或繼續人工測試（PRD US-002）。
  - NFR-01：地端失敗與重試情境下，機敏內容送至外部模型次數須為 0，處理紀錄不得含受限制內容——重試機制不得因此改走外部（見 [ADR-003](./ADR-003-model-routing-and-data-boundary.md)）。
  - LangGraph 恢復執行時可能重跑節點，寫入資料庫、建立原型、呼叫外部 API 須具冪等性（`prodcut_thinking.md` §5.6）。
  - 轉錄與影音處理須在受控的地端環境執行（§5.4、§6.2），佇列 Worker 要能部署在該環境。
  - 雛形期偏好簡單、先能動（專案範圍決定）；初期以 Docker Compose 部署（§6.1）。
  - 假設／待確認：預期同時任務量、單一任務最長時間、Worker 數量——來源未提供。

## 2. 考量的選項

### 選項 A: Redis + Celery
- **描述**: FastAPI 把任務丟進 Redis，獨立 Celery Worker 取用；以任務內容（`project_id`＋任務種類＋輸入版本，見 ADR-004 規則 6）組成冪等鍵，Worker 執行前先檢查結果是否已存在；失敗依策略自動重試。
- **優點**: 來源技術清單與部署拓撲已採此組合；Worker 與 API 行程分離，可把轉錄／剪輯 Worker 部署到地端；內建重試、退避、逾時、路由到不同佇列；生態成熟。
- **缺點**: 多一個 Redis 要維運；Redis 預設的投遞語意是「至少一次」，重複送出的去重必須自己做冪等；任務狀態與 LangGraph checkpoint 是兩套，需對齊。
- **成本/複雜度**: 中

### 選項 B: LangGraph 內建背景執行
- **描述**: 直接由 LangGraph 執行時在背景跑節點，不另設佇列。
- **優點**: 元件最少；狀態與工作流同一處。
- **缺點**: 來源明確把「Worker 負責長時間任務、LangGraph 負責狀態與流程轉移」分開（§5.6）；工作流引擎與資源密集的轉錄／剪輯綁在同一行程，難以獨立擴充或部署到地端；重試與排程能力是否足夠，來源未驗證（待確認）。
- **成本/複雜度**: 低

### 選項 C: Postgres 為底的佇列
- **描述**: 以資料庫資料表當佇列（如 `SKIP LOCKED` 輪詢），沿用既有資料庫。
- **優點**: 不增加 Redis；任務與業務資料可在同一交易內寫入，天然利於「只產生一份結果」；元件少。
- **缺點**: 偏離來源技術清單；排程、退避、延遲任務多半要自建或另找函式庫；資料庫選型（Supabase 有條件採用，見 ADR-005）尚未定案，會把佇列綁在未定案的決策上。
- **成本/複雜度**: 中（自建部分多）

### 選項 D: FastAPI BackgroundTasks
- **描述**: 在 API 行程內用 BackgroundTasks 執行。
- **優點**: 零額外元件，雛形最快。
- **缺點**: 行程重啟任務即遺失；無持久化、無自動重試、無法獨立擴充；與「API 與 Worker 分離」的來源架構相違；不適合分鐘到小時級的影音任務。
- **成本/複雜度**: 低（但不滿足需求）

### 比較摘要

| 條件 | A Redis+Celery | B LangGraph 背景 | C Postgres 佇列 | D BackgroundTasks |
| :--- | :--- | :--- | :--- | :--- |
| 與來源架構一致 | 是 | 部分 | 否 | 否 |
| 任務持久、可重試 | 是 | 待確認 | 是（部分自建） | 否 |
| Worker 可部署地端 | 是 | 難 | 是 | 否 |
| 重複送出只一份結果 | 需自做冪等 | 需自做冪等 | 較易（同交易） | 需自做冪等 |
| 新增維運元件 | Redis | 無 | 無 | 無 |

## 3. 決策

**選擇（提議）**: 選項 A——Redis + Celery 作為非同步任務佇列。

**理由**:
1. 與來源一致：技術清單與部署拓撲已含 Redis Job Queue 與 Celery Worker（`prodcut_thinking.md` §6.1、§6.2），本 ADR 補上「為何選它」的取捨。
2. 符合「API 與 Worker 分離」：長任務不卡請求，轉錄／剪輯 Worker 可放進地端受控環境（呼應 ADR-001、ADR-008）。
3. 重試與逾時是現成能力，滿足 `remand.md` §4.4 對重試與排程的要求。
4. 「重複送出只產生一份結果」不靠佇列本身保證，而靠**冪等設計**，這與 §5.6 對冪等性的要求同源：
   - 任務層以 `project_id` ＋ 任務種類 ＋ 排序後的輸入版本取雜湊作冪等鍵，受理前即可算出、不含 `run_id`（2026-12-21 PM 核定；各層分工見 [ADR-004](./ADR-004-data-contract-and-evidence-lineage.md) 規則 6）；重複請求回傳既有 run，不新建。
   - Worker 寫結果採「先檢查再寫入」或唯一鍵約束，重跑不產生第二份。
   - 結果以 ID 與版本落地，不覆寫（呼應 ADR-004）。
5. 重試不得改變資料邊界：地端任務失敗只在地端重試或轉人工，不自動改走外部模型（NFR-01、ADR-003）。「可外送」資料在地端不可用時是否可改走外部，ADR-003 尚待資料負責人確認，確認前一律不自動改走外部，由研究員重試或人工處理（對齊 PRD §4.2）。demo 範圍已答：一律不自動改走外部（見 ADR-003「Demo 範圍決定」），正式確認仍待資料負責人。

**待確認（升級為「已接受」前）**:
- 預期任務量與最長執行時間（影響 Worker 數、逾時與 visibility timeout 設定）。
- Celery 任務狀態與 LangGraph checkpoint 以誰為準（建議：LangGraph 管流程狀態，Celery 只管單一任務的執行與重試——假設）。
- 若 ADR-005 最終不採 Supabase，選項 C 的吸引力是否上升。

## 4. 後果

- **正面**:
  - 長任務不阻塞 API，使用者可查進度（`GET /api/v1/runs/{id}`、`WS /api/v1/runs/{id}/events`）。
  - 失敗可自動重試或轉人工，支援 US-002 的「重試或繼續人工測試」。
  - 不同任務可分佇列、分機器（例如影音任務只跑地端 Worker）。
- **負面**:
  - 新增 Redis 維運面；Redis 資料遺失可能使排隊中任務消失，需有「由 run 狀態重新入列」的補救（假設，待設計）。
  - 至少一次投遞，必須對每個任務補冪等；漏補會造成重複結果，直接違反 US-002。
  - 兩套狀態（Celery 與 LangGraph）有不一致風險。
- **影響範圍**: M05、M06、M09 的長任務；FastAPI `POST /api/v1/runs`；Docker Compose 新增 Redis 與 Worker 服務；ADR-002（人工審核恢復執行時的重跑）、ADR-003（重試不得外送）、ADR-007／008（Worker 的隔離與部署位置）。
- **重新評估觸發**:
  - 實測發現重複送出仍產生多份結果，且冪等難以補齊。
  - Redis 維運成本或資料遺失事件超過團隊可承受（可改評選項 C）。
  - ADR-005 對資料庫的選型改變，使 Postgres 佇列明顯更簡單。
  - 單一任務長度或量級超出 Celery 預設模型舒適範圍（如需數小時的長流程與人工等待）。
  - 決策者確認後，將本 ADR 狀態改為「已接受」並記錄於下表。

## 5. 執行計畫 (選填)

1. 定義冪等鍵規則與「重複送出回傳既有 run」的 API 行為。
2. Docker Compose 加入 Redis 與一般 Worker；影音 Worker 另列，部署位置隨 ADR-008。
3. 寫測試：同一請求連送兩次只產生一份結果；Worker 中途終止後重跑不產生第二份；地端失敗重試時外部呼叫次數為 0。
4. 補上進度事件與失敗原因回報，對應 US-002。

## 6. 使用者決定（2026-12-21，D2、D2-1～D2-3）：已接受，demo 這一輪就用

> 來源：使用者 2026-12-21 決定 D2（Celery＋Redis，這一輪 demo 一起換；PM 轉述，使用者未否認前照此）、D2-1（卡住判斷改成任務定時回報，取代固定 300 秒）、D2-2（任務失敗要主動通知人）、D2-3（重任務與一般任務分開排隊，可限同時數量）。本節是已接受的決定；上文 §3 選項 A 成立，「待確認」中已由本節回答者以本節為準。和 LangGraph 的分工見 [ADR-002 §6](./ADR-002-langgraph-workflow-orchestration.md)：Celery 不持有流程狀態。

### 6.1 分開排隊並限同時數量（D2-3）

| 佇列 | 放什麼（`Run.task_type`） | 同時數量 | 理由 |
| :--- | :--- | :--- | :--- |
| `default` | 文字類模型任務：`onprem_analysis`、`direction_classify`、`generate_deliverables`、`debate_round`、`survey_draft`、`concept_book`、`pain_cluster`、`report_narrative`、`redaction_suggest`、`generate_prototype` | 4（**假設**） | 多為等模型回應（雲端或地端），佔 CPU 少 |
| `heavy` | 長時間或吃 GPU／瀏覽器的任務：`media_transcribe`（轉錄、人臉模糊）、`synthetic_test`、`precheck`（Playwright） | 1（**假設**） | 影音與瀏覽器任務吃記憶體與 GPU；和地端模型搶同一張 GPU |

- 路由依 `task_type` 決定，寫在設定中，不由呼叫端指定。
- 兩個佇列各由一組 Worker 消費（compose 中分成兩個服務），同時數量由 Worker 的並行數控制。
- demo 的 F11／F12 用錄製回放（使用者決定），`media_transcribe` 在 demo 讀取預錄結果，不真的跑轉錄；佇列與流程照正式形態走一遍。
- 地端模型呼叫（`default` 佇列中 sensitivity 非 exportable 的任務）與 `heavy` 共用 GPU 的上限：**待確認**（展示機未定）。

### 6.2 心跳判斷卡住，取代 300 秒（D2-1）

- 執行中的任務每 15 秒（**假設**）更新 `Run.heartbeat_at`；長時間的子程序（轉錄、瀏覽器）由獨立執行緒定時回報，不等步驟結束。
- 排程任務（Celery beat）每 30 秒掃一次：`status`=RUNNING 且 `heartbeat_at` 超過 4 個週期（60 秒，**假設**）沒更新，判為停住。AWAITING_HUMAN 的 run 不跑任務、不檢查心跳。
- 停住即重新排入「恢復」任務（`attempt`+1），從 checkpoint 接著跑（ADR-002 §6）。同一 run 停住超過 3 次（**假設**）改標 ERROR（`error_code`=stalled）並通知（6.3）。
- 判斷依據從「多久沒完成」改成「多久沒回報」，所以正常的長任務不會被誤判。ADR-009 demo 的 300 秒規則（`INSIGHTDOCK_STALL_SECONDS`）由此取代。

### 6.3 失敗主動通知（D2-2）——通知管道為**提議，待確認**

- 下列情況產生一筆 `Notification`（ADR-004 A.12 第 15 點）：run 進入 ERROR（含 `stalled`、`cloud_model_unavailable`、`local_model_unavailable`、`model_output_invalid`）、BLOCKED_BUDGET、PARTIAL。
- 收件人：發起該 run 的人（`Run.created_by`）；**是否也通知專案其他成員：待確認**。
- **提議管道**：平台內通知（頁首鈴鐺與數字、通知清單，點了直接到該 run 的重試或改走人工畫面）。不需外部服務，demo 可示範。
- **待確認**：是否加外部管道（Email、Slack、Teams）。平台目前不寄信（使用者決定 c 是問卷不代寄），外部管道要另外決定。
- 通知內容只放 run 種類、錯誤碼與連結，不放研究內容（ADR-008 受限制內容）。

### 6.4 不讓任務遺失：Redis 持久化＋資料庫為準

| 層 | 設定 | 擋住什麼 |
| :--- | :--- | :--- |
| Redis | 開 AOF（`appendonly yes`、`appendfsync everysec`），資料目錄掛 volume | Redis 重啟最多遺失約 1 秒內排入的任務 |
| Celery | `acks_late`＝true、`task_reject_on_worker_lost`＝true、`worker_prefetch_multiplier`＝1；`visibility_timeout` 大於最長任務（2 小時，**假設**） | Worker 在執行中死掉，任務回到佇列而非消失 |
| 結果 | 不用 Celery 的結果儲存；結果一律寫 PostgreSQL（研究物件＋`Run`） | Redis 只放「要做什麼」，不放結果 |
| 資料庫掃描 | 6.2 的心跳掃描以 `Run` 表為準：只要 run 在資料庫是 RUNNING 而沒有心跳，不論 Redis 是否還有這個任務都會被重新排入 | Redis 資料全掉也能補回（「最怕任務丟了沒人發現」的最後一道） |

### 6.5 和 ADR-004 四層冪等鍵的配合

Celery 是「至少投遞一次」，同一任務可能跑兩次；四層各擋一種重複：

| 層 | 鍵 | 在佇列情境擋什麼 |
| :--- | :--- | :--- |
| 建立層 | 用戶端 `Idempotency-Key` | 使用者連按兩次「開始」 |
| 任務層 | `project_id`＋`task_type`＋排序後 `input_refs` 的雜湊 | 同一輸入重複受理：回傳既有 run，不排第二個任務 |
| 節點層 | `run_id`＋節點＋輪次 | 任務被重投或從 checkpoint 恢復時，已完成的節點不再產出第二份 |
| 寫入層 | (`id`,`version`) 唯一＋預期前版檢查 | 兩個 Worker 同時寫同一物件時只有一個成功 |

重新排入（6.2）與 Redis 重啟後的補排（6.4）都只是「再投一次」，安全性來自這四層，不來自佇列。

### 6.6 重新評估觸發（提議，待使用者確認）

- 有任務遺失或停住超過一個心跳週期才被發現的實例。理由依據：使用者「任務丟了沒人發現」。
- `heavy` 佇列在 demo 規模下仍排隊過長，或影音任務拖慢一般任務。理由依據：使用者「影音處理需要進入首版」。
- Redis 的維運（持久化、備份）成本超過團隊能承受，且資料庫為底的佇列能滿足以上兩點。

---

| 日期 | 審核人 | 備註 |
| :--- | :--- | :--- |
| 2026-12-17 | 待確認 | 初稿，狀態 Proposed；待技術負責人確認任務量與狀態歸屬 |
