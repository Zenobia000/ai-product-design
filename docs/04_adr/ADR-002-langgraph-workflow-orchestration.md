# ADR-002: 以 LangGraph 做工作流與人工審核狀態

> **狀態:** 已接受（Accepted） | **日期:** 2026-12-17（接受 2026-12-21） | **決策者:** 使用者（2026-12-21，D1-1／D1-2）；架構師提案
>
> **Demo（[ADR-009 §7](./ADR-009-demo-tech-stack.md)）:** ~~demo 以應用層狀態機代替~~ 2026-12-21 起 demo 也用 LangGraph，不再簡化。使用者決定與 checkpoint 規則見本檔 §6。

> **（歷史）原本為何是「提議中」：** 來源已明確把 LangGraph 列為「保留」與「推薦」，但**沒有**與「自寫狀態機」「純 Celery chain」做過正式比較，也沒有 PoC 實測紀錄。選項 B、C 的缺點屬本文依來源描述所做的推論，已標「假設」，待團隊確認後才改為「已接受」。

相關決策（僅連結，不在本檔展開）：[ADR-001 模組化單體 + 獨立 Worker](./ADR-001-modular-monolith-vs-microservices.md)、[ADR-004 Pydantic 資料契約與證據血緣](./ADR-004-data-contract-and-evidence-lineage.md)、[ADR-006 非同步任務佇列：Redis + Celery](./ADR-006-async-task-queue.md)。


---

## 閘門檢查（三條件）

1. **難以逆轉**：流程狀態、暫停點與恢復語意會滲進每個節點與資料表，後換成本高。
2. **沒有背景會困惑**：未來讀者會問「為什麼不自寫狀態機，或只用 Celery？」
3. **真實取捨**：來源列出 Sequential Pipeline、LangGraph、Fully Autonomous 三種編排（[remand.md §4.2](../remand.md)），本文再補上實作層的兩個替代方案。

---

## 1. 背景與問題

- **上下文**:
  - 產品要支援兩條流程：0→1（從構想或問題啟動研究，US-008、US-009）與 1→100（把核可方向接到後續迭代，US-011）。0→1 Phase A 規劃為 34 個節點與 G1–G4 四道閘門（[remand.md §4.4](../remand.md)）。
  - 閘門依判定結果走不同分支（例如 G2「需補充研究」回 `A2_ENTRY`、G3「核心假設被推翻」回 `N18` 或 Stop），整體是「允許有限次數循環的有向圖」，不是 DAG（[remand.md §4.4](../remand.md)）。
  - 真人訪談、專家問卷等任務耗時長，來源主張以持久化 Checkpoint 搭配 `interrupt()` 暫停，而不是讓 Worker 一直等（[remand.md §4.5](../remand.md)）。
  - API 層已規劃 `POST /api/v1/runs/{id}/approve` 作為「人工審核及恢復執行」，執行狀態含 Created／Queued／Running／WaitingApproval／Rejected／Completed／Failed／Cancelled（[prodcut_thinking.md §5.6](../prodcut_thinking.md)）。
- **問題**: 兩條流程的分支、人工審核暫停與恢復，**由誰持有流程狀態**？（FastAPI 請求處理、Celery Worker、還是專門的編排層？）
- **驅動因素/約束**:
  - 業務：核可推進與判定假設成立須分開記錄（US-009）；決策、匯出須可查到操作者、時間、版本與結果（NFR-02，BR-03）。
  - 業務：重複送出只建立一份結果（US-002）；服務重啟後已確認的研究紀錄可查回，舊版核可須被阻擋（NFR-02）。
  - 工程：恢復執行時節點可能重跑，故寫資料庫、建立原型、呼叫外部 API 必須冪等（[prodcut_thinking.md §5.6](../prodcut_thinking.md)）。
  - 工程：大型原始資料、錄音、Embedding 不放進 Graph State，只存 ID、版本、狀態（[remand.md §4.3](../remand.md)）。
  - 範圍：雛形期走 happy path，不窮舉邊界案。
  - 來源明確指出：Sprint 1 要「建立 LangGraph 與 Worker 執行環境」（[prodcut_thinking.md §6.3](../prodcut_thinking.md)）。

## 2. 考量的選項

### 選項 A: LangGraph + Checkpointer／`interrupt()`
- **描述**: 用 LangGraph 的 State／Node／Edge 表達節點與閘門的條件路由；Checkpointer 持久化狀態；人工審核點以 `interrupt()` 暫停，`/approve` 呼叫後恢復。Celery Worker 負責執行長任務，LangGraph 負責狀態與流程轉移（[prodcut_thinking.md §5.6](../prodcut_thinking.md)）。
- **優點**:
  - 原生支援共享狀態、平行、條件分支、迴圈與人工介入（[remand.md §4.2](../remand.md)）。
  - 與已規劃的 34 節點、G1–G4 條件路由、`Send` 動態分派（N06 可動態分派搜尋任務）直接對應。
  - 暫停／恢復由持久化 Checkpoint 承擔，不佔用 Worker。
- **缺點**:
  - 需設計資料契約與狀態管理（[remand.md §4.2](../remand.md)）。
  - 恢復時節點可能重跑，所有有副作用的節點必須自行做到冪等。
  - 平行節點寫同一欄位需設 Reducer，否則發生 State Update Conflict（[remand.md §4.3](../remand.md)）。
  - 來源的編排骨架「尚未實作 Handler、Gate 規則、子圖及持久化配置，也未實際執行測試」（[remand.md §4.5](../remand.md)）。
  - 多一個框架依賴與版本升級成本（假設，來源未量化）。
- **成本/複雜度**: 中

### 選項 B: 自寫狀態機 + 資料表
- **描述**: 在 PostgreSQL 建 run／node／gate 狀態表，自己寫轉移規則、暫停旗標與恢復邏輯。
- **優點**（假設，來源未評估）:
  - 無外部編排框架依賴，轉移規則完全自控。
  - 狀態表可直接對應 NFR-02 的稽核需求。
- **缺點**（假設）:
  - 要自行實作條件分支、有限循環、平行聚合、Checkpoint 與恢復——正是 LangGraph 已提供的部分。
  - 34 節點加 4 閘門的拓撲變更都要改程式與資料表，雛形期迭代慢。
- **成本/複雜度**: 高

### 選項 C: 純 Celery chain
- **描述**: 用 Celery 的 chain／group／chord 串接節點，人工審核以「任務結束、等回呼再啟新任務」模擬。
- **優點**（假設）:
  - 已因 ADR-006 採用 Redis + Celery，不新增元件。
  - 線性流程最簡單。
- **缺點**（假設）:
  - 閘門回跳（如 G3→N23、G4 Pivot→N18）與有限次數循環不是 chain 的自然形狀。
  - 沒有內建的暫停點與狀態持久化；長時間等待真人回覆時，狀態只能另存，變相退化成選項 B。
  - 來源把 Sequential Pipeline 定位為「適合早期 POC」、無法靈活回查與補充研究（[remand.md §4.2](../remand.md)），與本產品需要的補證迴圈不符。
- **成本/複雜度**: 低（起步）／高（補齊暫停恢復後）

## 3. 決策

**選擇**: 選項 A —— 以 LangGraph 持有工作流與人工審核狀態；Celery 只負責執行耗時任務，不持有流程狀態。（狀態：**提議中**，待確認）

**理由**:
- 來源兩處一致判定：LangGraph「保留」（[prodcut_thinking.md §6.1](../prodcut_thinking.md)）、「推薦」且不建議以 Fully Autonomous 為第一版核心（[remand.md §4.2](../remand.md)）。
- 需求端有大量「暫停等人」與「補證回圈」：US-009（PM 記錄推進／轉向／補證／停止）、US-006（逐項人工審核）、US-011（開啟下一輪），以選項 A 實作成本最低。
- 與 B、C 的取捨：A 的代價是框架學習與冪等紀律；B、C 的代價是自行補齊暫停、恢復、分支與循環。此比較為本文推論，來源無實測。

**狀態歸屬規則**（決策的一部分）:
- 流程位置、閘門結果、輪次、預算餘額等「流程狀態」放 Graph State；大型資料只放 ID／版本／狀態（[remand.md §4.3](../remand.md)）。
- 對外可見的 run 狀態（Created…Cancelled）由 API 層依 Graph 狀態對應呈現（對應細節待確認）。

**節點冪等要求**（回答「恢復時節點會重跑」）:
1. 凡有副作用的節點（寫資料庫、建立原型、呼叫外部 API、觸發計費模型呼叫）必須以穩定的冪等鍵（流程節點層：`run_id` + 節點 ID + 輪次，**暫定**；三層冪等鍵的分工見 [ADR-004](./ADR-004-data-contract-and-evidence-lineage.md) 規則 6，待確認）去重；重跑只產生一份結果，對應 US-002、NFR-02。
2. `interrupt()` 之前的程式碼視為可能重跑；副作用放在 `interrupt()` 之後，或放在已有冪等保護的獨立步驟。
3. 平行節點共寫欄位須設 Reducer；衝突寫入直接拒絕（沿用 `artifact_refs` 的作法，[remand.md §4.3](../remand.md)）。
4. 補充研究只重跑受影響的任務，未重跑的分支回傳可追蹤的「跳過」狀態以維持聚合條件（[remand.md §4.5](../remand.md)）。
5. 計費型呼叫須在冪等去重之後才計入預算，避免重跑重複扣款（假設，對應 NFR-03）。

## 4. 後果

- **正面**:
  - 兩條流程共用同一套分支與暫停機制；`/approve` 即恢復點。
  - 補證迴圈與閘門回跳以條件邊表達，拓撲調整不需改資料表結構。
  - 服務重啟後可由 Checkpoint 恢復，支撐 NFR-02 的「服務重啟」情境（是否達標須測試證實）。
- **負面**:
  - 每個有副作用的節點都要處理冪等，漏一個就可能重複寫入或重複計費。
  - Checkpoint 儲存位置、保留期限與清理策略尚未決定（待確認，與 ADR-005 相關）。
  - 暫停中的 run 遇到「舊版核可」時的阻擋規則（NFR-02）需另外設計，LangGraph 本身不提供。
  - 來源編排骨架未經執行驗證，實際可行性尚屬假設。
- **影響範圍**: Worker 執行環境（ADR-006）、資料契約與證據血緣（ADR-004）、`/runs` 與 `/approve` API、前端 run 進度顯示（WebSocket events）、預算控制（NFR-03）。
- **重新評估觸發**:
  - Sprint 1 的 LangGraph + Worker 環境 PoC 無法穩定完成「暫停→服務重啟→恢復」。
  - 冪等測試中，重跑造成重複寫入或重複計費且難以以統一規則消除。
  - Checkpoint 資料量或寫入延遲使 NFR-03 的 P95 2 秒目標無法達成。
  - 節點拓撲穩定後發現實際只是線性流程，不再需要分支與循環（可退回選項 C）。
  - LangGraph 主要版本變更導致 State／Checkpointer 介面不相容。

## 5. 執行計畫（選填）

1. Sprint 1：建立 LangGraph 與 Worker 執行環境（[prodcut_thinking.md §6.3](../prodcut_thinking.md)）。
2. 用 G1 與一個人工審核點做最小 PoC：`interrupt()` → 服務重啟 → `/approve` → 恢復，並驗證節點重跑不重複寫入。
3. 與 ADR-004 對齊冪等鍵與 Graph State 欄位；與 ADR-005 對齊 Checkpoint 儲存位置。
4. PoC 通過後，將本 ADR 狀態改為「已接受」。

## 待確認事項

- 決策者與審核人是誰。
- Checkpointer 的儲存後端（假設為 PostgreSQL，來源未明講）。
- 冪等鍵的最終格式。
- run 對外狀態與 Graph 內部狀態的對應表。

## 6. 使用者決定（2026-12-21，D1-1／D1-2）：已接受，demo 這一輪就用

> 來源：使用者 2026-12-21 決定 D1-1（長流程中斷後**從中斷處接著跑**）、D1-2（流程編排用 LangGraph，**這一輪 demo 就換**，取代 ADR-009 的應用層狀態機）。本節是已接受的決定；上文 §3 的選項 A 成立。上文「為何是提議中」「待確認事項」中已由本節回答者，以本節為準。

**用在哪裡**：有暫停等人、循環或多步驟模型呼叫的長流程，每個 Run 一張圖（graph）：辯論（`debate_round`）、原型產生與反覆修改（`generate_prototype`）、AI 預檢與 AI 內測（`precheck`、`synthetic_test`）、影音處理（`media_transcribe`）、交付草稿、問卷草擬等。單筆建立、查詢、人工紀錄這類同步操作**不走**圖。

**和任務佇列的分工（對 ADR-006）**：LangGraph 持有流程位置與等人狀態；Celery 只負責「把某個 run 的圖往前推一段」。一個 Celery 任務執行到圖的 `interrupt()`（等人）或結束就退出，不佔著 Worker 等人。人按下核可後，API 排入「恢復」任務，從 checkpoint 接著跑（D1-1）。

**Checkpoint 存在哪裡、和 PostgreSQL 的關係**：

| 項目 | 規則 |
| :--- | :--- |
| 位置 | 同一個 PostgreSQL 實例，獨立 schema（暫名 `orchestration`），用 LangGraph 官方的 Postgres checkpointer；不另起資料庫 |
| 對應 | `thread_id` ＝ `run_id`；每個 run 一條 checkpoint 鏈 |
| 內容 | 只放流程狀態：節點位置、輪次、等待對象、已產出物件的 **ID 與版本**。模型產出在離開節點前就寫成 ADR-004 的版本化物件，checkpoint 不放全文。因此 checkpoint **不含受限制內容**（ADR-008） |
| 誰是真相 | 研究物件以 ADR-004 的契約表為準；對外的 run 狀態以 `Run` 表為準（由流程在關鍵轉折寫入）；checkpoint 只用來「接著跑」，不被畫面或 API 直接讀 |
| 保留多久 | run 未結束（含 AWAITING_HUMAN）：一直保留。run 結束（DONE／PARTIAL／ERROR／取消）後 30 天清除（使用者 2026-12-21 接受；仍為**假設**值，由排程任務清理）；清除後 run 與研究物件照常可查，只是不能再從中途恢復 |
| 備份 | 隨資料庫一起備份，不另設 |

**中斷後接著跑（D1-1）**：服務或 Worker 重啟後，ADR-006 的心跳檢查找到停住的 run，重新排入「恢復」任務；圖從最後一個 checkpoint 繼續。最後一個 checkpoint 之後、已執行一半的節點會重跑一次，所以上文 §3「節點冪等要求」1～5 全部照做（節點層鍵 `run_id`＋節點＋輪次）。

**節點中間中斷（T99b，確認 AI科學家前提）**：LangGraph 只在節點之間存 checkpoint，**中斷在節點中間時，整個節點重跑**——這是本 ADR 的前提，已確認。節點內有多次模型呼叫時（ONPR 每份資料一次、F10 每一步一次、F04 每則發言一次），每次呼叫算一把呼叫鍵：

`call_key = hash(run_id, node_id, item_id, prompt_template_version, schema_version, model, input_hash)`

成功的呼叫結果以 `call_key` 存在該 run 的結果物件中（ADR-004 版本化物件或節點內的暫存結果，以 ID 指向），重跑時 `call_key` 相同且成功者直接重用、不再呼叫也不再計費；結果為 error／timeout／model_output_invalid、或輸入（`input_hash`）、模型、分級在中斷期間變了，則重跑（分級變嚴時依新分級重新決定路由）。細節與案例見 `docs/ai/ai-calls-resume-and-heartbeat.md` §1。`call_key` 是節點層冪等的細分，不取代 `run_id`＋節點＋輪次。F11 即時副手不續跑。

**等人時的版本檢查**：恢復時先比對 `Run.awaiting_target_ref` 與放行 Decision 的 `target_ref`；不符（核可的是舊版）即擋下，不恢復（NFR-02，ADR-004 A.7 `resume_decision_ref`）。這是應用層規則，不靠 LangGraph。

**重新評估觸發（使用者 2026-12-21 接受）**：

- 「中途接著跑」在 demo 實測中不穩定（重啟後無法恢復，或恢復後重複寫入），且無法以節點冪等消除。理由依據：使用者「希望途中可以循環修改直到滿意為止」——恢復不可靠就做不到反覆修改。
- 流程實際上只剩線性步驟、不再需要循環修改，LangGraph 的成本不再划算（同上一句的反面）。
- checkpoint 寫入讓互動操作明顯變慢（超過 NFR-03 的 P95 目標）。
- LangGraph 主版本更新使 checkpoint 格式不相容。

---

| 日期 | 審核人 | 備註 |
| :--- | :--- | :--- |
| 2026-12-17 | 待確認 | 初稿，狀態提議中 |
