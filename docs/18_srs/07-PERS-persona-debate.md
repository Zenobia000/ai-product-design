# SRS：PERS AI 人設與正反辯論

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿
>
> **模組邊界：提議**（T102；代碼與邊界由架構師 T101 收斂，收斂後本檔改名或合併）。
>
> **T102b 對齊（依 T99c 定案，A.12 第 19 點、ADR-006 §6）**：佇列改為依路由的 `cloud`／`local_gpu`；人審點標為 `awaiting_kind=human_input`（`resume_payload`，不產生 Decision）；「改用地端重試」改引用 CORE 通用 `retry-onprem`；`PersonaSpotCheck` 與 TaskType 對齊 A.12 第 19.4、19.8 點；可用真人證據＝`human_observation`＋`survey_response`（第 19.1 點）。
> **T107 對齊（依 A.12 第 20 點，T101 第一段）**：①「已校準」改為 `grounding_refs` 至少 1 筆通過可用證據函式（含 `survey_response`），程式推算不存；`PersonaSpotCheck` 不屬校準，只供概念書相似度報告；`grounding_refs` 必填但可為空（20.4）；②排進訪談大綱改引用 `InterviewGuide`（INTV 模組，0→1 與 1→100 共用，見 A.12 第 20.1 點）；③`persona_generate` 0→1 與 1→100 共用，以 `SyntheticPersona.purpose` 區分（20.3）；④`AccessLink` 歸 core（20.3）；⑤`retry-onprem` 冪等鍵加 `route_override`、`retry_of`（20.6）；⑥拿掉 `record_human_action` 佔位：假設勾選、抽查是各自的人工紀錄物件，是否列入決策紀錄清單交 T103／T101。
>
> **用途**：一個功能模組一份。每條需求屬於一個切片，每個切片是「一張卡＝一個可獨立合併、可示範的單位」。細節放在連結的規格與 ADR，本檔只留推進時要看的東西。
>
> **語域**：L2/L3 橋接。欄位名以 [ADR-004 附錄 A.12](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)（提議中）為準。
>
> **範圍變更**：本模組來自使用者 2026-12-21 的 D-005（範圍擴大）與 D-006（demo 雲端路由）；第二輪決定（LangGraph、Celery、循環修改、失敗通知）見簡報。PRD v0.8 US-016 是新增，不是既有需求的澄清。

---

## 0. 文件資訊

| 欄位 | 內容 |
| --- | --- |
| 模組 | PERS AI 人設與正反辯論（Persona Debate）；程式位置待 T101 定 |
| 里程碑／週次 | 本輪 demo；週次待排（Q-006） |
| 負責人 | 功能：待 PM 指派（Q-006）／模型：AI科學家（T95 規格；評估集與門檻待確認） |
| 關聯 | 上游：CORE（Run、模型閘道、冪等、`resume_run`）；PAIN（選定痛點 `PainSelection`、`PainPointCluster`）。下游：SURV（待驗證假設排進問卷）、`InterviewGuide`（INTV 模組，0→1 與 1→100 共用；A.12 第 20.1 點；待驗證假設由人排進某版訪綱）、CNPT（相似度報告讀 `PersonaSpotCheck`）。階段完成判準給 GUIDE 引用（§3.2） |
| 來源 | PRD v0.8 §3.2 US-016、§3.3 F04、§4.2；BDD [`16-persona-debate.feature`](../03_bdd/features/16-persona-debate.feature)；[ADR-015](../04_adr/ADR-015-synthetic-persona-and-debate-contract.md)、[ADR-003](../04_adr/ADR-003-model-routing-and-data-boundary.md)、[ADR-002](../04_adr/ADR-002-langgraph-workflow-orchestration.md)、[ADR-006](../04_adr/ADR-006-async-task-queue.md)；AI 規格 [scope-expansion-ai-specs F04](../ai/scope-expansion-ai-specs.md)；畫面 [N3](../design/zero-to-one-expansion-screens-spec.md) |
| **切片進度** | 0／5（PERS-1 未開始） |

---

## 1. 範疇

### 1.1 目的

PM 選定要解決的痛點後，還不知道哪些論點站得住腳、哪些只是推測。本模組依選定痛點產生數個 AI 人設，讓它們多輪正反辯論，用立場光譜呈現各自的看法，並把「沒談攏」的點列成候選，由 PM 勾選成待驗證假設，排進專家問卷或訪談大綱。**人設與辯論全部是 AI 推測，不是證據**，型別上就不能被當成證據引用（ADR-015）。研究員可抽查人設「像不像真人」，結果彙整成相似度報告供概念書使用。

### 1.2 適用範圍（ODD）

| 維度 | 保證範圍 | 已知失效／未驗證 |
| --- | --- | --- |
| 資料來源 | 已被人選定的痛點群（含原文引述）；真人原文引述（抽查用） | 沒有選定痛點時不產生人設（可略過本步驟，直接做問卷） |
| 前置條件 | 專案為 0→1、已有 `PainSelection`；操作者為專案成員 | 本輪 demo 不分角色（CORE §2.1） |
| 模型 | 分級取 `grounding_refs` 最嚴；`exportable` 種子痛點可走雲端 Claude（`claude-sonnet-5-5`；收斂 `claude-opus-5-5` 為「待確認」，T95 未指定），含 `unknown`／`sensitive` 走地端 | 地端 8B 辯論品質未實測；預算待確認 |
| 規模 | 輪數上限、人設數、每輪呼叫數：預設值待確認（ADR-015 §5；AI 規格 F04 暫以輪數 3 為**假設**） | 未實測 |

### 1.3 不做

* 把人設發言或辯論內容當證據、當使用者說的話：型別上拒絕（FR-PERS-08）。
* AI 自己決定哪些論點變成待驗證假設、排進問卷或訪綱：由人勾選（FR-PERS-13）。
* AI 人設取代真人驗證、計入真人有效樣本（使用者決定 e）。
* 以模型自評或向量相似度當「像不像真人」的真值：只有人工抽查（AI 規格 F04）。
* 1→100 的 AI 受測人設（`purpose=usability_test`）：屬 T103（F09）；本檔只做 `purpose=debate`。

### 1.4 名詞

* **SyntheticPersona（AI 人設）**：由痛點群產生的模擬角色；`grounding_refs` 指向依據的痛點群或證據；「已校準」＝`grounding_refs` 中至少 1 筆通過可用證據函式（真人證據，含 `survey_response`），否則「未校準」，由程式推算不存（A.12 第 20.4 點）；`spot_checks`（抽查）**不屬校準**；`grounding_refs` 可為空，空時畫面標「未校準（沒有真人資料）」，可引用痛點群等非證據來源但它們不使人設變成已校準。`persona_generate` 0→1 辯論人設（`purpose=debate`）與 1→100 受測人設（`purpose=usability_test`）共用。
* **DebateSession（辯論）**：整場辯論一個版本化物件，每多一輪寫一個新版本；`turns` 只追加。
* **立場光譜（stance_spectrum）**：由程式依每輪 `stance` 統計；模型不寫位置。
* **沒談攏的點（unresolved_points）**：收斂步驟列出的候選，供人勾選。
* **PersonaSpotCheck（抽查；A.12 第 19.4 點，欄位以本檔為準）**：人工紀錄；人設發言與真人引述配對，人標「像／不像」與理由。**只用於概念書的相似度報告（CNPT），不屬人設校準**（A.12 第 20.4 點）。
* **Hypothesis（待驗證假設）**：A.12 §8；只能由人建立。

### 1.5 切片追蹤

> 狀態：`未開始`／`進行中`／`已完成`／`延後`／`受阻`。依賴順序：PERS-1 → PERS-2 → PERS-3／PERS-4／PERS-5（後三者可並行）。

| 切片 | 內容 | 需求 | 依賴 | 佇列 | DoD（可示範的行為） | BDD 情境 | 狀態 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **PERS-1** | 依選定痛點產生 AI 人設，標「AI 推測」，名稱不像真名 | FR-PERS-01、02、03、09 | CORE；PAIN-3（有選定痛點時；無則阻擋並導向痛點頁） | 依路由：`cloud`（可外送）／`local_gpu`（機敏、未知、改用地端重試） | 在種子專案按「產生人設」得到至少 2 個人設，每個列出依據痛點群與「◇ AI 推測」，人設名不與種子真人姓名相同；重複按只有一份 | `16`／依痛點產生人設並進行多輪辯論（前半） | 未開始 |
| **PERS-2** | `debate_graph`：多輪辯論、立場光譜、人審循環、中斷續跑、PARTIAL | FR-PERS-04、05、06、07、10、11、12 | PERS-1 | 依路由：`cloud`（可外送）／`local_gpu`（機敏、未知、改用地端重試） | 開始辯論跑到第 2 輪後重啟 Worker，按繼續從第 3 輪接續、前兩輪不重跑；跑完人選「再多辯一輪」多出一輪；光譜表與圖同資料 | `16`／依痛點產生人設並進行多輪辯論 | 未開始 |
| **PERS-3** | 「AI 推測」標示與不可當證據的型別擋 | FR-PERS-08、09 | PERS-2（可先以 PERS-1 的人設驗） | 無（同步 API） | 嘗試把一段發言放進任一 `evidence_ids`／`cited_evidence_ids` 得到 422 與「這是 AI 推測，需以真人資料驗證」 | `16`／辯論內容不能當作證據 | 未開始 |
| **PERS-4** | 「像不像真人」抽查：抽樣配對、人標記、保存 | FR-PERS-14、15 | PERS-1；PAIN-2（真人引述；無則「真人不足」） | `無（同步 API）` | 研究員對一個人設抽 5 則（假設）發言，與真人引述打亂顯示，標像／不像並寫理由；保存抽查者與時間，人設顯示已抽查 n 次 | `16`／抽查人設像不像真人 | 未開始 |
| **PERS-5** | 沒談攏的點由人勾選成待驗證假設，排進問卷或訪綱 | FR-PERS-13 | PERS-2；SURV-2（排進問卷時） | `無（同步 API）` | PM 勾選 1 個沒談攏的點，建立 Hypothesis（`created_by`=PM），`validation_plan=survey`，問卷草擬時看得到它 | `16`／沒有共識的論點轉成待驗證假設 | 未開始 |

---

## 2. 系統設計

### 2.1 邏輯元件

| 元件 | 職責 |
| --- | --- |
| 人設產生任務（Celery，依路由 `cloud`／`local_gpu`） | 一次呼叫產生全部人設，檢查名稱、`cluster_ids` 合法；寫 `SyntheticPersona` v1 |
| `debate_graph`（LangGraph） | 編排多輪辯論與人審循環（§2.4） |
| 立場統計 | 程式依 `turns[].stance` 算 `stance_spectrum`（計算結果，不由模型寫） |
| 抽查服務 | 抽樣、配對、打亂、保存 `PersonaSpotCheck`；相似度彙整（供 CNPT 讀） |
| 假設建立入口 | 人勾選 → `Hypothesis`（`create_v1_by_module` 拒絕） |

### 2.2 狀態

| 狀態 | 條件 | 讀者看到 |
| --- | --- | --- |
| `[BLOCKED]` | 沒有 `PainSelection` | 「先採納至少 1 個痛點」＋前往痛點頁 |
| `[RUNNING]` | debate run 進行中（Run `Running`） | 「模擬中：第 n 輪／共 m 輪」 |
| `[AWAITING_HUMAN]` | 一輪結束或收斂完成，等 PM 決定（CORE `AwaitingHuman`） | 「再多辯一輪／改題目重辯／結束」 |
| `[PARTIAL]` | 某輪失敗或部分發言未通過檢查；已完成輪次保留 | 「模擬中斷，已完成的輪次保留」＋重試 |
| `[DONE]` | 人按「結束」（寫 DebateSession 終版標記 `closed`） | 結果與沒談攏的點 |
| `[ERROR]` | 雲端／地端不可用、`model_output_invalid`、逾時、預算已達 | 原因＋重試／（雲端失敗時）改用地端重試 |

對外 run 狀態沿用 CORE；上表是畫面狀態對照。

### 2.3 輸入／輸出

* **輸入**：`PainSelection` 與其痛點群（含引述）、辯論題目（人訂或 AI 建議後人確認）、`max_rounds`。
* **輸出**：`SyntheticPersona`（≥2）、`DebateSession`（每輪一版）、`PersonaSpotCheck`、`Hypothesis`。

### 2.4 辯論流程（LangGraph `debate_graph`）

Graph State 只放 ID／版本與計數：`debate_ref`、`persona_refs`、`round`、`max_rounds`、`failed_personas`。`thread_id` = `run_id`。

```mermaid
flowchart TD
  A[load_topic 載入題目與痛點] --> B[make_personas 產生或載入人設]
  B --> C[speak 本輪每人設發言]
  C --> D{check 檢查發言}
  D -->|有不合規| C2[drop_invalid 移除並記錄]
  C2 --> E
  D -->|全過| E[append_turns 追加並寫新版本]
  E --> F{round < max_rounds?}
  F -->|是| C
  F -->|否| G[converge 收斂：agreed 與 unresolved]
  G --> H{{review 等人 interrupt}}
  H -->|再多辯一輪| C
  H -->|改題目重辯| A2[revise_topic 新題目 round 重新編號] --> C
  H -->|結束| I[close 標 closed]
```

| 節點 | 做什麼 | 輸入→輸出（ID／版本） | 模型／佇列 | 節點層冪等鍵 | 失敗行為 |
| --- | --- | --- | --- | --- | --- |
| load_topic | 讀選定痛點與題目 | `PainSelection`@v → state | 無 | `run_id`＋load_topic＋0 | 讀不到→Failed |
| make_personas | 產生或沿用 `SyntheticPersona` | 痛點群 → persona_refs | `claude-sonnet-5-5`（依分級）／依路由 `cloud`／`local_gpu` | `run_id`＋make_personas＋0 | `model_output_invalid`→Failed，可重試 |
| speak | 每人設一次呼叫，只看到前幾輪公開發言 | `DebateSession`@v → 暫存發言 | 同上／依路由 `cloud`／`local_gpu` | `run_id`＋speak:`persona`＋`round` | 單人設失敗→記入 `failed_personas`，本輪標 PARTIAL，其他人設照跑 |
| check | 檢查 `stance` 合法、`responds_to` 只指向先前發言、每則至少引用痛點群或引述；無引用者標「AI 推測」且不進 agreed | 暫存發言 → 通過發言 | 無 | 同 speak | 不合規則發言移除並計數（`PARTIAL`） |
| append_turns | 把本輪通過的發言寫成 `DebateSession` 新版本（`expected_prev_version`） | → `DebateSession`@v+1 | 無 | `run_id`＋append_turns＋`round` | 版本衝突→回 `stale_version`，重載後重試 |
| converge | 產生 `agreed`／`unresolved`（每條連到 ≥1 則發言，`route_to` 為 survey 或 interview_guide） | `DebateSession`@v → 新版本（`unresolved_points`） | `claude-opus-5-5`（**待確認**，T95 只寫「一次呼叫」）／依路由 `cloud`／`local_gpu` | `run_id`＋converge＋`round` | 失敗→已完成輪次保留，重試只重跑 converge |
| review（`interrupt`） | 等 PM：再多辯一輪／改題目重辯／結束 | — | — | — | 見下 |
| close | 標 `closed` | → 新版本 | 無 | `run_id`＋close＋0 | — |

* **等人的點**：`review`。按鈕走 CORE `resume_run`，此點的 `awaiting_kind=human_input`（A.12 第 19.7 點）：帶 `resume_payload`＝決定（`another_round`｜`revise_topic`｜`close`，`revise_topic` 另帶新題目）與 `expected_prev_version`，**不需 `decision_ref`、不產生 Decision**；決定本身記錄操作者與時間（人工紀錄）。`interrupt()` 之前只有計算，無副作用；寫入都在 `interrupt()` 之後或有冪等鍵。
* **中斷後從哪接著跑**：從 checkpoint 的最後完成節點接續。辯論到第 n 輪被打斷：已寫入的 `DebateSession` 版本與其 `turns` 保留，續跑從第 n+1 輪的 `speak` 開始，不重跑 1～n 輪（節點冪等鍵擋重複）。「再多辯一輪」→ `round+1` 接續；「改題目重辯」→ 新題目、輪次從 1 重新編號但保留舊版本供回查。
* **服務重啟**：Worker 重啟後由 checkpointer（假設 PostgreSQL，ADR-002 待確認）恢復；`AwaitingHuman` 的 run 不佔 Worker。
* **心跳／通知**：`speak` 與 `converge` 節點定時回報心跳，取代固定 300 秒（D2-1）；run 轉 `Failed` 時發失敗通知（D2-2）。CORE 目前無心跳欄位與通知能力 → §6.2 #6。

---

## 3. 功能需求

### 3.1 流程

1. PM 在痛點頁採納痛點（PAIN）後，開人設與辯論頁，確認辯論題目與輪數上限。
2. 系統產生人設，PM 看到後按「開始模擬辯論」（人按）。
3. 辯論逐輪進行，畫面顯示進度；結束後顯示立場光譜與沒談攏的點。
4. **人工把關點**：PM 決定再辯／改題目／結束；研究員抽查人設；PM 勾選假設並選排進問卷或訪綱。

### 3.2 規則與參數

| 規則／參數 | 值 | 來源或理由 |
| --- | --- | --- |
| 人設數 | ≥2（A.12：`persona_refs` ≥2）；上限待確認 | A.12 §6、ADR-015 §5 |
| 輪數上限 `max_rounds` | 預設 3（**假設**）；待確認 | AI 規格 F04 |
| 人設名稱 | 代稱，不得與種子真人姓名相同（檢查器比對） | AI 規格 F04 demo 門檻 |
| 抽查數 | 5 則（**假設**）；配對 1 則同痛點群真人引述，打亂 | AI 規格 F04 |
| 「已校準」定義 | `grounding_refs` 中至少 1 筆通過可用證據函式（`human_observation`＋`survey_response`）；程式推算不存；抽查不屬校準 | 已決（A.12 第 20.4 點） |
| 立場光譜 | 程式依 `stance` 統計；圖附同資料表格 | AI 規格、設計稿 Z7 |
| 引用 | 每則發言至少引 1 個痛點群或引述；無引用標「AI 推測」且不進 `agreed` | AI 規格 F04 |
| 階段完成判準（供 GUIDE） | 有 ≥1 個 `closed` 的 `DebateSession`；或人明確略過 | 提議 |
| AI 人設計入真人有效樣本 | 否 | 使用者決定 e |

### 3.3 異常行為

| 情境 | 系統行為 | 狀態 |
| --- | --- | --- |
| 沒有選定痛點 | 不產生人設，導向痛點頁 | `[BLOCKED]` |
| 重複按「開始辯論」 | 任務層冪等鍵（`project_id`＋`debate_round`＋`input_refs`）回傳既有 run | 不變 |
| 某輪某人設失敗 | 該輪 PARTIAL，其餘人設照跑；已完成輪次保留 | `[PARTIAL]` |
| 雲端不可用 | `cloud_model_unavailable`；人可按「改用地端重試」（新 Run，記錄觸發者）；不自動改走 | `[ERROR]` |
| 地端不可用 | `local_model_unavailable`；重試或略過本步 | `[ERROR]` |
| 預算已達 | `budget_exceeded`；人工流程照常 | `[ERROR]` |
| 人設或發言被放進證據欄 | 拒絕（CORE 引用類型錯誤） | 不變 |
| 同一抽查重複送出 | 冪等：同一抽樣與同一標記只一份 | 不變 |

### 3.4 需求與驗收

> BDD 欄：`16`＝`16-persona-debate.feature`。「缺口」＝沒有對應 Scenario，已登記 §6.2。

| ID | 需求 | 通過條件 | 驗收方式／BDD | 切片 | 狀態 |
| --- | --- | --- | --- | --- | --- |
| **FR-PERS-01** | 依選定痛點產生 AI 人設（≥2）；沒有選定痛點則阻擋 | 有 `PainSelection` 時產生 ≥2 個 `SyntheticPersona`，每個 `grounding_refs` 必填但可為空（空者標「未校準（沒有真人資料）」，A.12 第 20.4 點）；無選定時回 409 `invalid_state` 並導向痛點頁 | 16／依痛點產生人設並進行多輪辯論（When／Then 前半）；阻擋情境缺口 | PERS-1 | 未開始 |
| **FR-PERS-02** | 人設名稱為代稱，不與真人姓名相同；`purpose=debate` | 檢查器比對種子真人姓名，相同者拒絕並重產；欄位 `purpose` 固定 `debate` | 缺口（AI 規格 demo 門檻，單元測試驗） | PERS-1 | 未開始 |
| **FR-PERS-03** | 人設產生為 Run，重複送出只一份 | 同一 `project_id`＋任務＋輸入版本重送回既有 run（`reused=true`）；人設只一份 | 缺口（NFR-02；無 Scenario） | PERS-1 | 未開始 |
| **FR-PERS-04** | 開始辯論由人按下；進行多輪正反辯論，每輪每個人設一則發言 | 按下後 run 建立；每輪每人設至多一則；`stance`∈{support, oppose, neutral}；`responds_to` 只指向先前發言 | 16／依痛點產生人設並進行多輪辯論（When 開始辯論） | PERS-2 | 未開始 |
| **FR-PERS-05** | 以立場光譜呈現各人設的看法，由程式統計 | `stance_spectrum` 由程式依 `turns` 重算與存值一致；畫面圖與表資料相同；模型輸出中的位置欄被忽略 | 16／依痛點產生人設並進行多輪辯論（And 立場光譜） | PERS-2 | 未開始 |
| **FR-PERS-06** | 辯論可由人決定再多辯一輪、改題目重辯或結束（循環修改） | `AwaitingHuman` 時三種決定都可用；再辯一輪使 `round+1` 且前輪發言不變；改題目保留舊版本供回查；結束後不可再追加 | 缺口（循環修改為使用者第二輪決定；無 Scenario） | PERS-2 | 未開始 |
| **FR-PERS-07** | 中斷後從中斷處接著跑：重啟或失敗後續跑不重跑已完成輪次 | 在第 2 輪後終止 Worker 再恢復：續跑從第 3 輪開始；`turns` 沒有重複發言（節點冪等鍵）；`DebateSession` 版本連續 | 缺口（D1-1；整合測試驗） | PERS-2 | 未開始 |
| **FR-PERS-08** | 人設與辯論內容不能當證據 | 任何 `evidence_ids`／`cited_evidence_ids` 寫入含 `SyntheticPersona`／`DebateSession` 的 ref 都被拒，錯誤碼沿用 CORE 引用類型錯誤；提示「這是 AI 推測，需以真人資料驗證」 | 16／辯論內容不能當作證據 | PERS-3 | 未開始 |
| **FR-PERS-09** | 人設與辯論一律標「AI 推測」 | 回應中每個人設、每則發言帶 `origin=ai_draft` 與 `ai_inferred`（有引用者為 false 的段落除外亦仍標「AI 人設」）；畫面標籤為 UIUX 文案 | 16／依痛點產生人設並進行多輪辯論（And 標示為「AI 推測」） | PERS-1、3 | 未開始 |
| **FR-PERS-10** | 發言引用與檢查：無引用發言標 AI 推測且不進 `agreed`；不合規發言移除並計數 | 不合規發言數與移除數一致並顯示（「n 則發言未通過檢查，已移除」） | 缺口（AI 規格 demo 門檻；單元測試驗） | PERS-2 | 未開始 |
| **FR-PERS-11** | 某輪失敗時保留已完成輪次，狀態 PARTIAL，可重試 | 注入第 2 輪失敗：第 1 輪發言仍可查；畫面顯示中斷與重試；重試從第 2 輪接 | 缺口（AI 規格；§6.2） | PERS-2 | 未開始 |
| **FR-PERS-12** | 模型路由與失敗：依 `grounding_refs` 分級路由；失敗不自動改走；提供人按下的「改用地端重試」（CORE 通用端點 `POST /api/v1/runs/{run_id}/retry-onprem`，A.12 第 19.7 點；任務層冪等鍵＝hash(`project_id`, `task_type`, 排序後 `input_refs`, `route_override`, `retry_of`)，連按同一重試回傳同一個新 Run，A.12 第 20.6 點）；長任務心跳與失敗通知；佇列依路由決定（`cloud`／`local_gpu`，ADR-006 §6.1），不依 task_type | 含 `unknown`／`sensitive` 的辯論外送雲端次數＝0；雲端失敗後無自動地端呼叫；按「改用地端重試」才建新 Run 且記錄觸發者；Run 轉 Failed 發通知事件（引用 CORE 缺口） | 缺口（NFR-01；契約測試驗） | PERS-2 | 未開始 |
| **FR-PERS-13** | 沒談攏的論點由 PM 勾選轉成待驗證假設，可排進專家問卷或訪綱 | 勾選後建立 `Hypothesis`（`created_by`=人、`source_refs` 指回 DebateSession 與 `point_id`、`validation_plan`∈{survey, interview_guide}）；`interview_guide` 時由人把假設排進某版 `InterviewGuide`（INTV，A.12 第 20.1 點），本模組只建立 `Hypothesis`、不寫訪綱；`module:*` 建立被拒；勾選需二次確認（列出依據與未驗證） | 16／沒有共識的論點轉成待驗證假設（排進問卷／訪綱的後半為缺口） | PERS-5 | 未開始 |
| **FR-PERS-14** | 研究員可抽查人設像不像真人並記錄像／不像與理由 | 抽樣 5 則（假設）發言配真人引述、打亂；送出後存 `PersonaSpotCheck`（抽查者、時間、每則標記、理由）；`created_by` 必須是人 | 16／抽查人設像不像真人 | PERS-4 | 未開始 |
| **FR-PERS-15** | 抽查結果彙整為相似度（像 x／n）供概念書使用；真人不足時標示無法比對 | 相似度為計算結果、n 一起顯示；沒有真人引述時該列「真人不足，無法比對」；不由模型自評 | 缺口（相似度報告歸 CNPT，BDD 19／AI 推測的內容與相似度報告） | PERS-4 | 未開始 |

**US-016 允收條件 → FR**

| 允收條件 | FR |
| --- | --- |
| 依選定痛點產生數個 AI 人設 | FR-PERS-01、02、03 |
| 進行多輪正反辯論 | FR-PERS-04、06、07、11 |
| 以立場光譜呈現各人設看法 | FR-PERS-05 |
| 人設與辯論內容一律標「AI 推測」，不當證據 | FR-PERS-08、09、10 |
| 研究員可抽查人設像不像真人並記錄結果 | FR-PERS-14、15 |
| 沒有共識的論點轉成待驗證假設，可排進專家問卷或訪綱 | FR-PERS-13 |
| （補）模型路由、失敗與通知 | FR-PERS-12 |

---

## 4. AI／演算法驗收

> 門檻引用 AI 規格 F04 的 demo 門檻；production 與未列者「只記錄，待確認」。

| ID | 指標 | 門檻 | 計算方式 | 切片 |
| --- | --- | --- | --- | --- |
| **AI-PERS-01** | 發言 `stance` 合法率與 `responds_to` 合法率 | demo：100%（AI 規格 F04） | 通過檢查的發言數 ÷ 全部發言數；分母為模型原始發言 | PERS-2 |
| **AI-PERS-02** | `unresolved` 每條連到 ≥1 則發言 | demo：100% | 有連結的條數 ÷ 全部 `unresolved` 條數 | PERS-2 |
| **AI-PERS-03** | 人設名與真人姓名衝突數 | demo：0 | 檢查器比對種子真人姓名 | PERS-1 |
| **AI-PERS-04** | 無引用發言誤入 `agreed` 數 | 只記錄，待確認 | `agreed` 中引用為空的條數 | PERS-2 |
| **AI-PERS-05** | 抽查「像」比例（x／n） | demo 不設通過值（AI 規格）；production 待確認 | 人標「像」數 ÷ 抽查總數；n 一併記錄；不用模型當真值 | PERS-4 |
| **AI-PERS-06** | 單場辯論延遲與呼叫數 | 只記錄，待確認（ADR-015 §5.3） | 每場總時間、總模型呼叫數 | PERS-2 |

---

## 5. 非功能需求

| ID | 維度 | 通過條件 | 切片 |
| --- | --- | --- | --- |
| **NFR-PERS-01** | 資料邊界（展開 NFR-01） | 驗收期間含 `unknown`／`sensitive` 輸入的辯論，外部呼叫數＝0；人設分級取 `grounding_refs` 最嚴 | PERS-1、2 |
| **NFR-PERS-02** | 續跑與冪等（展開 NFR-02） | 重啟後續跑不重複寫入發言；重送只一份結果 | PERS-2 |
| **NFR-PERS-03** | 長任務可觀測 | 心跳定時回報；卡住判定用「未回報容忍時間（待確認）」；失敗通知發出 | PERS-2 |
| 引用 | NFR-01／02／03 | 見 [CORE](./00-CORE-core-shared-capabilities.md) | — |

---

## 6. 發布與待決

### 6.1 Gate

| Gate | 通過條件 | 對應切片 |
| --- | --- | --- |
| G1 單元 | 發言檢查、立場統計、名稱比對、Hypothesis 建立者檢查、證據型別擋 | PERS-1～5 |
| G2 整合 | feature 16 四個 Scenario 通過；續跑（重啟）與冪等整合測試；BDD 執行器待確認 | PERS-2～5 |
| G3 AI 驗收 | §4 指標已量測並記錄；未列門檻「只記錄」 | PERS-1、2、4 |
| G4 上線準備 | NFR-PERS-01 外部呼叫 0；阻擋缺陷 0；§6.2 #1～#4 已決 | 全部 |

### 6.2 阻擋項與待決

| # | 項目 | 類型 | 卡住哪個切片 | 決策者／最晚 |
| --- | --- | --- | --- | --- |
| 1 | `max_rounds` 預設、人設數上限、每輪呼叫數（「已校準」已由 A.12 第 20.4 點定案，不再待決） | 待決 | PERS-2、4 | AI科學家、PM |
| 2 | `PersonaSpotCheck` 已列入 A.12 第 19.4 點（版本化人工紀錄，只由人寫，`SyntheticPersona.spot_checks` 指向它）；欄位細節以本檔與 PERS-api-draft §2.3 為準；第 20.4 點明定其只用於相似度報告、不屬校準 | 已決（A.12 第 19.4、20.4 點）；欄位待併入 | PERS-4 | 架構師 |
| 3 | TaskType `persona_generate`、`debate_round`、`debate_converge` 已列入 A.12 第 19.8 點 | 已決（A.12 第 19.8 點） | PERS-1、2 | 架構師 |
| 4 | 收斂用模型：T95 路由未指定，本檔提議 `claude-opus-5-5`；預算待確認 | 待決 | PERS-2 | AI科學家、PM |
| 5 | BDD 缺口：阻擋、循環修改（再辯／改題目）、續跑、PARTIAL、冪等、路由與失敗、Hypothesis 排進問卷／訪綱、相似度報告；是否補進 feature 16（T100） | 待決 | PERS-2～5 | T100 |
| 6 | 心跳（15 秒×3，假設）與失敗通知已由 ADR-006 §6.2 決定；CORE 程式尚無心跳欄位與通知能力，`recover_stalled` 目前仍用固定 300 秒 | 已決（ADR-006 §6.2）；實作待程式期 | PERS-2 | 架構師 |
| 7 | 勾選待驗證假設（`Hypothesis`）、抽查（`PersonaSpotCheck`）是各自的人工紀錄物件；「再辯／結束」是 `human_input`、不產生 Decision；是否也列入決策紀錄清單（CORE-8 FR-CORE-23 目前只列 Decision）待 T103／T101（`record_human_action` 佔位已移除） | 待決（跨模組，範圍縮小） | PERS-2、5 | T103、T101 |
| 8 | 雲端失敗後「改用地端重試」：地端 8B 的辯論能力未實測 | 待確認 | PERS-2 | AI科學家 |
| 9 | 辯論題目由人訂或 AI 建議：A.12 無題目欄位，本檔放在 `DebateSession.topic_refs` 並加提議欄位 `topic_text` | 提議 | PERS-2 | 架構師 |

---

## 附錄：定稿自檢

- [x] 每條 FR 都有切片和狀態；每個切片都有 DoD、依賴、佇列和 BDD 情境
- [x] 第一個切片是端到端可示範的 happy path
- [x] 「流程跑完」與「目標達成」分開（`PARTIAL`）
- [x] 沒有來源的數字一律標「假設」或「待確認」
- [x] 每則 US 允收條件都對到 FR（§3.4 對照表）
- [ ] 評估時沒有拿另一個模型的輸出當真值：抽查由人判斷；其餘指標為規則檢查（尚未實測）
- [x] 人工把關點有需求、有驗收（FR-PERS-06、13、14）
