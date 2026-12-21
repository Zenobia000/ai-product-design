# CORE-3／6／7 編排、佇列、心跳與失敗通知介面草案（D1／D2）

> **版本:** v0.1 草稿 | **任務:** T103 | **語域:** L3（工程）
>
> **依據與權威**：
> * 需求：[00-CORE SRS v0.2](../18_srs/00-CORE-core-shared-capabilities.md) 的 FR-CORE-17～22、§2.2 推算欄位、§3.2 規則、§3.5 變動對照。使用者決定 D1-1、D1-2、D2、D2-1、D2-2、D2-3 與「d 改用地端重試」（2026-12-21，PM 轉述）。
> * 既有介面：[CORE-interface-draft](./CORE-interface-draft.md)（`create_run`、`get_run`、`resume_run`、`choose_fallback`、錯誤格式 §4）。**本檔只列相對於它的變動與新增，不重寫**。
> * 物件欄位名：[ADR-004 附錄 A.7、A.11、A.12](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)。
>
> **狀態**：**只有草案**，程式未動（docs-only 階段）。ADR-002、006、009 的對應修訂屬架構師（T99／T101），本檔先照使用者決定寫；數值（心跳間隔、容忍時間、重排次數、同時數量）**一律不編**，標「待確認」。
>
> **範圍**：不改任何既有端點的路徑與成功情境的回應形狀；新增欄位都是**加欄位**（既有用戶端忽略即可）。

---

## 1. 前提

| # | 規則 | 狀態 |
| --- | --- | --- |
| C1 | 流程編排用 LangGraph：節點完成寫檢查點；中斷後從檢查點續跑；人工把關點用 `interrupt()` | 使用者決定 D1-1、D1-2 |
| C2 | 任務佇列用 Celery＋Redis；**流程狀態以 LangGraph 為準**，Celery 只管單一任務的執行與重試（ADR-006 建議，假設） | 使用者決定 D2；歸屬為假設 |
| C3 | 兩條佇列：**`local_gpu`**（路由為地端的模型任務與影音任務，`media_transcribe` 固定在此；一張卡一次一件）與 **`cloud`**（路由為雲端的模型任務，可多件並行）；**依路由而非任務種類固定對照**，路由在受理時決定（ADR-003 R2）；同時數量由設定檔決定 | 使用者決定 D2-3；ADR-006（T99c 已收斂）；PM 2026-12-21 |
| C4 | 卡住由心跳判斷；**不再有固定 300 秒**；心跳只證明程序活著，進展另用 `progress_at` | 使用者決定 D2-1 |
| C5 | 任務失敗要主動通知人；通知是營運紀錄，內容只含代碼與 ID | 使用者決定 D2-2 |
| C6 | 雲端失敗後不自動改走地端；由人按「改用地端重試」；地端失敗不提供改走雲端 | 使用者 2026-12-21 d；ADR-003 雙向不自動改走 |
| C7 | run 對外狀態列舉**不變**；新增的 `phase`、`stalled`、`no_progress` 是讀取時推算，不存 | ADR-004 D6；SRS §2.2 |
| C8 | 續跑使用受理時固定的 `input_refs` 版本；中途有新版本不改用 | FR-CORE-17(d) |
| C9 | 他案成員一律 404；通知只給本專案成員 | FR-CORE-01 |

---

## 2. Run 的變動（`GET /api/v1/runs/{run_id}`，CORE §3.2）

### 2.1 新增的回應欄位

| 欄位 | 型別 | 說明 | 來源 |
| --- | --- | --- | --- |
| `queue` | `"local_gpu"`／`"cloud"` | 任務走的佇列（由受理時算出的路由決定；人按「改用地端重試」產生的新 run 因路由改為地端而進 `local_gpu`） | FR-CORE-20 |
| `phase` | `"queued"`／`"executing"` | 推算：`RUNNING` 且 `started_at` 為空＝`queued`。其他狀態時為 `null` | SRS §2.2 |
| `stalled` | bool | 推算：`RUNNING` 且 `now − last_heartbeat_at` > 容忍時間（15 秒×3＝45 秒，使用者接受，仍為假設（2026-12-21；ADR-006 §6））。非 `RUNNING` 為 `false` | FR-CORE-18 |
| `no_progress` | bool | 推算：有心跳但 `now − progress_at` > 門檻（待確認）。只供提示，**不觸發任何自動動作** | FR-CORE-18(e) |
| `started_at`、`last_heartbeat_at`、`progress_at` | ts／null | 可更新欄位（同 Run 的可更新規則，帶 `updated_at`） | A.7 補欄位（提議） |
| `attempt` | int | 系統自動重排的次數（0＝沒重排過）；人按重試不計入此值，另記在 `retry_count` | FR-CORE-18(b)、(c) |
| `retry_count` | int | 人按「重試」的次數 | FR-CORE-10 |
| `resumed_from` | text／null | 最近一次續跑從哪個節點開始（節點代號，不含內容） | FR-CORE-17 |
| `error_code` | enum | 既有值（A.11）＋新增 **`stalled`**（自動重排用盡仍無心跳，與 05 §9.6、A.12 第 14 點同名）、**`cloud_model_unavailable`**（A.12 第 10 點）。`ERROR` 時必填 | FR-CORE-18(c)、21 |
| `available_actions` | list | 推算；`cloud_model_unavailable` 的 `ERROR` run 另有 **`retry_onprem`**（見 §4，是**另一支端點**，不是 `fallback` 的值） | FR-CORE-21 |

> `progress`（文字）與 `error_reason` 的衛生規則不變：固定樣板加代碼，不放例外訊息或模型回覆（ADR-008「受限制內容」）。

### 2.2 不變的部分

`status` 列舉、`DONE`／`PARTIAL` 語意、冪等四層鍵、`BLOCKED_BUDGET` 的表示法（以狀態而非錯誤碼）都**不變**。換軌後須重跑既有契約測試（FR-CORE-22）。

---

## 3. 續跑與重試語意（FR-CORE-17、10）

### 3.1 三種中斷，三種處理

| 中斷原因 | 誰發起續跑 | 從哪裡接著跑 | 是否通知 |
| --- | --- | --- | --- |
| Worker 行程被終止、機器重開、服務重啟（偵測靠心跳／啟動檢查） | 系統自動（重排上限 3 次，使用者接受，仍為假設（2026-12-21；ADR-006 §6）） | 最後一個完成節點之後的節點（該節點若有部分副作用，靠節點層冪等鍵不重複） | 自動重排用盡轉 `ERROR`（`stalled`）才通知 |
| 節點執行失敗（模型錯誤、逾時、地端不可用） | 人按重試（`POST /runs/{id}/fallback` `retry`） | **失敗的那個節點**，不從第 1 節點 | 轉 `ERROR` 時通知 |
| 人工把關點（`AWAITING_HUMAN`） | 人核可（`resume_run`） | 把關點之後 | 不通知（不是失敗） |

### 3.2 `retry` 行為變動（`choose_fallback`，CORE §3.8）

- 路徑與 body 不變：`POST /api/v1/runs/{run_id}/fallback`，`{"fallback":"retry"}`。
- **變動**：原寫「重新排入佇列、重新執行」改為「**從失敗的節點續跑**」；`progress` 樣板由「重新執行中」改為「從『{節點代號}』續跑中」（只放代號）。
- 前面已完成節點產生的結果物件不重做、不重複（節點層冪等鍵 `run_id`＋節點＋輪次）。
- 其餘規則不變：只有 `ERROR` 可重試；`BLOCKED_BUDGET` 只能 `manual`；`manual` 是終局。

### 3.3 單一子任務失敗（`PARTIAL`）

多節點流程（例：SYNT 每個人設一個節點、CLIP 每場一個轉錄節點）中，部分節點失敗而其餘完成：run 為 `PARTIAL`，`result_refs` 只含完成者，`failures[]`（`{node, error_code}`，節點代號與代碼）逐項列原因。`retry` 只重跑失敗的節點。

---

## 4. 改用地端重試（FR-CORE-21）

端點（ADR-004 A.12 第 19.7 點，CORE 通用，各模組不另設路徑）：`POST /api/v1/runs/{run_id}/retry-onprem`。

| 項目 | 規則 |
| --- | --- |
| 前提 | run 為 `ERROR`，且 `error_code=cloud_model_unavailable`；否則 `409 invalid_state` |
| `available_actions` | 前提成立時含 `"retry_onprem"`（另有 `retry`、`manual`）；機敏與未知分級的 run 本來就只走地端，**不出現** |
| 動作 | **建立新 Run**：`route_override=onprem`、`created_by`＝操作者；從對應節點起以地端路由執行；原 run 保持 `ERROR` 可查；回應 `202 {run_id（新）, original_run_id}` |
| 冪等 | 任務層鍵＝`hash(project_id, task_type, sorted input_refs, route_override, retry_of)`，`retry_of`＝被重試的原 run（`Run` 新欄位，ADR-004 A.12 第 20 點.6）；原 run 兩者皆空所以不同；連按兩次同一個重試回傳同一個新 run；對**失敗的重試 run** 再按一次，`retry_of` 不同，可再開一個 |
| 保證 | 沒有這個動作，不會有任何呼叫自動改走地端（FR-CORE-21(b)）；地端失敗也不提供改走雲端（本輪不做，待確認） |
| 結果標示 | 分析方式標「地端」；若地端能力不足導致品質差，畫面提示（內容由 AI科學家） |
| 失敗 | 地端也不可用：新 run `ERROR`，`local_model_unavailable`；仍只剩 `retry`／`manual` |
| 與 `fallback` 的關係 | `POST /runs/{id}/fallback` 的值維持 {`retry`, `manual`}，**不加** `retry_onprem`（取代本檔 v0.1 的寫法） |
| 二次確認 | 這是人按下的動作；若屬決策級端點，依 A.12 第 19.6 點帶 `confirmation`（是否算決策級待架構師；改地端重試不產生決策紀錄） |


---

## 5. 心跳（Worker 內部介面，非 HTTP）

> 心跳是 Worker 與 Repository 之間的內部操作，不是對外端點。列在這裡是為了讓 Celery 任務與測試有共同契約。

| 操作 | 輸入 | 效果 | 備註 |
| --- | --- | --- | --- |
| `heartbeat(run_id)` | run ID | 更新 `last_heartbeat_at`＝現在 | **由獨立計時器發出**（不依賴步驟完成），所以單一長步驟（例：影音轉錄）也持續回報；間隔 15 秒（使用者接受，仍為假設，ADR-006 §6） |
| `report_progress(run_id, text)` | run ID、固定樣板的進度文字 | 更新 `progress`、`progress_at` | 這才代表有進展 |
| `reap_stalled()` | — | 找出 `RUNNING`、`stalled`、且未達重排上限的 run：`attempt += 1`，依檢查點重新排入原佇列；達上限者轉 `ERROR`（`stalled`）並寫通知 | 定期執行；執行本身冪等（以 `run_id`＋`attempt` 為鍵，不重複重排） |

- **限制（寫清楚，不假裝解決）**：行程活著但卡死（死鎖、無限迴圈）仍會持續心跳。這種情況只出現 `no_progress` 提示，不自動終止；是否需要「人工取消」動作待確認（SRS §6.2 #12）。
- 測試：用可控時鐘模擬「終止 Worker→容忍時間後被判 `stalled`→自動重排→續跑完成，節點不重複」與「持續心跳的長任務不被誤判」（FR-CORE-18(d)）。

---

## 6. 佇列（FR-CORE-20）

| 項目 | 規則 |
| --- | --- |
| 路由 | `create_run` 依 ADR-003 R2 算出路由（任一輸入機敏或未知即地端）後決定 `queue`；呼叫者不能指定。`media_transcribe` 固定 `local_gpu`；`redaction_suggest`、`onprem_analysis` 與因分級走地端的任務進 `local_gpu`；瀏覽器任務（`precheck`、`synthetic_test`）跟著它的模型路由進佇列 |
| 同時數量 | `local_gpu` 暫定 1、`cloud` 暫定 4（ADR-006，**假設**；展示機 RTX 5060 Ti 16GB 同時跑 8B 模型與語音辨識**未量測**）；多的排隊，`phase=queued` |
| 隔離 | `local_gpu` 佔滿不影響 `cloud`；一邊失敗不影響另一邊 |
| 部署 | 兩佇列各一組 Worker（compose 的 `worker-gpu`、`worker-cloud`）；影音在展示機本機，不離開受控環境 |
| 冪等 | 不變：任務層鍵不含 `queue` |
| 觀測 | `GET /api/v1/projects/{project_id}/runs?queue=local_gpu&status=RUNNING` 可看佇列中的任務（本專案內）；跨專案全域排隊數只給管理用途，不對一般成員開放（待確認） |


---

## 7. 失敗通知（FR-CORE-19）

### 7.1 Notification 物件（營運紀錄，非版本化，只新增與標已讀）

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| `notification_id`、`project_id` | id | — |
| `recipient_id` | id | 收件人：run 的發起人（`created_by`）**與專案其他成員**，每人一筆（使用者 2026-12-21；ADR-006 §6.3） |
| `kind` | enum{`run_failed`, `run_stalled_unrecovered`, `run_blocked_budget`, `run_partial`} | 失敗；自動重排用盡仍無心跳；預算已達；部分完成（ADR-006 §6.3：ERROR、BLOCKED_BUDGET、PARTIAL 都通知；與 ADR-004 A.12 第 15 點 `Notification` 對齊由架構師確認） |
| `run_id`、`error_code` | id、enum | 只放代碼與 ID |
| `dedupe_key` | text | `run_id`＋`kind`＋`attempt`；同一次失敗只一筆（重複轉換不重複通知） |
| `created_at`、`read_at` | ts、ts／null | `read_at` 是可更新欄位 |

**不含**：失敗原文、模型回覆、任何受限制內容（NFR-CORE-03 全量檢查）。

### 7.2 端點

| 方法與路徑 | 說明 | 回應 |
| --- | --- | --- |
| `GET /api/v1/projects/{project_id}/notifications?unread=true` | 本人的通知列表，新到舊；附未讀數 | 200 `{items[], unread_count}` |
| `POST /api/v1/projects/{project_id}/notifications/{id}/read` | 標已讀（只能標自己的） | 200；他人的通知 404 |

- 通知由系統在 run 轉 `ERROR` 或自動重排用盡時寫入，**沒有建立端點**（不接受呼叫者建立）。
- 發起人不在線也留存，下次登入可見（FR-CORE-19(d)）。
- 對外管道：**不做 Email、Slack、Teams**（使用者 2026-12-21），只有平台內通知（頁首鈴鐺與數字、清單，點了到該 run 的重試或改走人工畫面）。

---

## 8. 新增或變動的錯誤碼

| `code` | 情境 | HTTP | 對應 |
| --- | --- | --- | --- |
| `stalled` | `Run.error_code`，非 HTTP 錯誤：自動重排用盡仍無心跳 | — | FR-CORE-18(c) |
| `cloud_model_unavailable` | `Run.error_code`：雲端模型連不上或供應商回錯 | — | A.12 第 10 點；FR-CORE-21 |
| `invalid_state` | 對非 `cloud_model_unavailable` 的 run 呼叫 `retry-onprem`；對 `manual` 終局的 run 重試 | 409 | CORE §4.2 |
| `local_model_unavailable` | 沿用；`retry-onprem` 時地端也失敗 | — | FR-CORE-12 |

---

## 9. 與 SRS 的對照（驗收追溯）

| FR | 介面 |
| --- | --- |
| FR-CORE-17 續跑 | §3；檢查點由 LangGraph 持有，對外只見 `resumed_from`、`attempt` |
| FR-CORE-18 心跳 | §2.1、§5 |
| FR-CORE-19 通知 | §7 |
| FR-CORE-20 兩條佇列 | §2.1 `queue`／`phase`、§6 |
| FR-CORE-21 改用地端重試 | §4 |
| FR-CORE-22 換軌後契約不變 | §2.2；重跑 CORE-1、2、4 契約測試 |
| FR-CORE-10、12、14 變動 | §3.2；§3.1 把關點列 |

---

## 10. 待確認與差異（回報用）

| # | 項目 | 狀態 |
| --- | --- | --- |
| D1 | 心跳間隔 15 秒、連續 3 次無心跳（45 秒）、自動重排 3 次、`local_gpu` 1／`cloud` 4：使用者接受，仍為假設（2026-12-21；ADR-006 §6）；`no_progress` 門檻仍無來源，不編 | 已接受（假設值） |
| D2 | A.7 要補：`Run.started_at`、`last_heartbeat_at`、`progress_at`、`attempt`、`retry_count`、`resumed_from`、`queue`；`Run.route_override`（enum{onprem}，A.12 第 19.7 點已定）、`awaiting_kind`；`error_code` 加 `stalled`、`cloud_model_unavailable`；`TaskType` 以 A.12 第 19.8 點為準（`persona_generate`、`synthetic_test`、`media_transcribe`、`redaction_suggest`、`report_narrative` 等已列）；未列：`suggest_clip`、`clip_render`、`media_face_blur`（待架構師） | 提議，待架構師 T101 |
| D3 | 檢查點儲存位置與保留期（ADR-002）；LangGraph 與 Celery 狀態歸屬（本檔採 LangGraph 為準，假設） | 待架構師 |
| D4 | 通知：已決（使用者 2026-12-21）全專案成員、平台內、`BLOCKED_BUDGET` 與 `PARTIAL` 也通知，不做 Email、Slack | 已決 |
| D5 | 「人工取消卡死任務」動作是否需要（心跳活著但無進展） | 待確認 |
| D6 | BDD 缺口：續跑、心跳、通知、佇列、改用地端重試都沒有 Scenario；PRD、BDD 只有 T100 可改 | 缺口（回報 PM／T100） |
| D7 | 已完成的 CORE-1、2、4 在應用層狀態機上完成；換軌是**重工風險**，工作量未估 | 風險（回報 PM） |
