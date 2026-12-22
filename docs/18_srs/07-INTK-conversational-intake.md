# SRS：INTK 對話式建立專案與反問補齊

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿
>
> **模組邊界：提議**（T102；代碼與邊界由架構師 T101 收斂，收斂後本檔改名或合併）。
>
> **T107 對齊（依 A.12 第 20 點）**：①INTK 的 confirm、finish **不是**決策級端點，不要求 `confirmation`（20.6）；②`GET /projects` 預設排除 `drafting`，`?include=drafting` 只回本人建立的草稿（20.6，首頁最近專案用預設清單）；③`retry-onprem` 冪等鍵加 `route_override`、`retry_of`（20.6）。
> **T102b 對齊（依 T99c 定案，ADR-004 A.12 第 19 點、ADR-006 §6）**：①佇列改 `local_gpu`／`cloud`，依路由決定；②第一則訊息即建立 `Project` v1（`status=drafting`），`ProjectDraft` 帶正常 `project_id`，只有建立者看得到，放棄軟刪；③`ProjectDraft`、`SourceMaterial` 已列 A.12 第 19.4 點；`KickoffSetup.ai_inferred_fields` 為系統欄位；④「改用地端重試」改用 CORE 通用 `POST /api/v1/runs/{run_id}/retry-onprem`；⑤人審點是 `human_input`（`resume_payload`），不產生 Decision；⑥TaskType 照 19.8；⑦資料負責人＝任一專案成員（19.2）。
>
> **用途**：一個功能模組一份。目的是讓模組的**切片**可以被追蹤和推進：每條需求都屬於一個切片，每個切片都有排程、完成條件與狀態。細節放在連結的完整規格或 ADR，本檔只留推進時要看的東西。
>
> **語域**：L2／L3 橋接。業務詞與工程詞並列；欄位名稱以 [ADR-004 附錄 A（含 A.12 提議）](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) 為準。
>
> **範圍變更**：本模組由使用者 2026-12-21 的 D-005（範圍擴大，F01、F02）與 D-006（demo 非機敏走雲端 Claude、機敏只走地端）納入首版，不是既有需求的澄清；第二輪決定（Q-007 AI 面板可放決策按鈕並二次確認、D1／D2 改用 LangGraph 與 Celery＋Redis、D2-1 心跳、D2-2 失敗通知、D2-3 重任務分佇列、d「改用地端重試」）一併適用。PRD 版本 v0.8（[§3.2 US-013、US-014](../02_project_brief_and_prd.md)）。

---

## 0. 文件資訊

| 欄位 | 內容 |
| --- | --- |
| 模組 | INTK 對話式建立專案與反問補齊（Conversational Intake）；涵蓋 F01（對話式建立專案）與 F02（AI 一次一題反問補齊需求草稿） |
| 里程碑／週次 | 本輪 demo（範圍擴大）；週次待排（Q-006） |
| 負責人 | 功能：待 PM 指派（Q-006）／模型：AI科學家（T95 規格 F02；門檻見 [scope-expansion-ai-specs](../ai/scope-expansion-ai-specs.md)） |
| 關聯 | 上游 [CORE](./00-CORE-core-shared-capabilities.md)（Run、模型閘道、版本寫入）、[KICK](./01-KICK-zero-to-one-kickoff.md)（0→1 專案與研究設定，INTK 以模組呼叫寫入）、[PLAN](./01-PLAN-project-and-test-plan.md)（1→100 專案入口）；讀取 [GUIDE](./06-GUIDE-ai-guide-stage-rail.md) 的階段推算（首頁最近專案）；下游：痛點分群 [PAIN](./07-PAIN-community-pain-points.md)；完整規格：端點草案 [06_api/INTK-api-draft](../06_api/INTK-api-draft.md) |
| 來源 | PRD US-013、US-014、§3.3 F01／F02、§4.2；BDD [`13-conversational-project-setup.feature`](../03_bdd/features/13-conversational-project-setup.feature)、[`14-ai-guided-requirement-draft.feature`](../03_bdd/features/14-ai-guided-requirement-draft.feature)；[ADR-002](../04_adr/ADR-002-langgraph-workflow-orchestration.md)（LangGraph）、[ADR-003](../04_adr/ADR-003-model-routing-and-data-boundary.md)、[ADR-004 附錄 A.12](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)、[ADR-006](../04_adr/ADR-006-async-task-queue.md)（Celery）；AI 規格 [scope-expansion-ai-specs](../ai/scope-expansion-ai-specs.md) F02；畫面 [zero-to-one-expansion-screens-spec](../design/zero-to-one-expansion-screens-spec.md) N0、N1 |
| **切片進度** | 0／5（INTK-1：未開始） |

---

## 1. 範疇

### 1.1 目的

團隊成員常有的是一個還很亂的想法，而不是填得完的表單；另一頭，0→1 研究設定七項又要有人把缺口一題一題補齊。本模組讓成員用文字（或預錄的語音示範）說出想法、選 0→1 或 1→100、附上文件／錄音／圖片／網址，系統整理成「專案草稿」，**成員確認後才建立專案**；0→1 專案建立後，AI 依草稿缺口**一次只問一題**，成員逐題回答，直到成員覺得滿意為止，再把草稿存成研究設定的新版本。AI 自己補的假設一律標「AI 推測」，成員可改可刪。**AI 不替人建立專案、不替人確認、不代擬判定條件**；判定條件仍由研究員在 KICK 的畫面確認（KICK FR-KICK-05）。

### 1.2 適用範圍（ODD）

| 維度 | 保證範圍 | 已知失效／未驗證 |
| --- | --- | --- |
| 輸入 | 文字想法；預錄語音（demo 以錄製回放，轉文字結果由預錄逐字稿代替，不安裝地端語音辨識，使用者決定 2026-12-21）；文件、錄音、圖片、網址附件 | 即時語音辨識不在本輪；附件類型與大小上限待確認；網址內容擷取方式待確認（與 Q-009 同類的服務條款問題未查核） |
| 資料分級 | 使用者輸入與上傳檔預設 `unknown`（視同機敏，只走地端）；由資料負責人（demo：任一專案成員，改標寫人工紀錄，A.12 19.2）逐份改標「非機敏」後才可走雲端 Claude（D-006、設計稿 Z5） | 地端模型能力（8B）對反問品質**未實測**，demo 門檻見 §4；雲端模型預算待確認 |
| 路徑 | 0→1：建立後可進反問補齊；1→100：只建立草稿與專案，不做反問（US-014 只限 0→1 需求草稿） | 1→100 的測試計畫補齊由 PLAN 負責 |
| 規模 | 單人單草稿；桌面 Chrome／Edge、繁體中文（NFR-03） | 多人同時編輯同一草稿以寫入層前版檢查擋下（`stale_version`） |

### 1.3 不做

* **AI 代替人建立專案、確認草稿、確認判定條件**：結構上不存在這條路徑；`module:*` 身分不能建立專案。
* **AI 確認判定條件**：AI 可**預擬**判定條件（標「◇ AI 推測」，`field_sources=ai_inferred`，使用者 2026-12-21 T107 決定，取代原「不預填」的保守做法），但**不能確認**：`criteria_confirmed_*` 只能由成員在 S3 勾選寫入；未經人確認前專案不得為 `ready`、研究不能開始（KICK K6、FR-KICK-05 的確認閘不變）。
* **即時語音辨識與音檔轉錄**：demo 用錄製回放；真正轉錄屬 US-024／F12（另一批）。
* **社群貼文、競品、問卷**：屬 [PAIN](./07-PAIN-community-pain-points.md)、SURV。
* **對 1→100 專案做反問補齊**：本輪不做（見 §1.2）。
* **自動把「AI 推測」升格為事實**：升格只有人改寫或確認一途。

### 1.4 名詞

* **專案草稿（ProjectDraft，A.12 第 19.4 點）**：成員送出第一則訊息時，系統先建立 `Project` v1（`status=drafting`，只有建立者是成員、只有本人看得到，他人 404，首頁不列），`ProjectDraft` 帶這個 `project_id`；確認後 `status` 轉入既有流程（0→1 轉 KICK、1→100 轉 PLAN）；放棄的草稿專案由建立者軟刪。版本化；欄位對應 KICK 研究設定七項，每項帶來源標記 `field_sources[field]`∈{`user`（成員說的或改寫的）、`ai_inferred`（AI 推測）、`empty`（還沒說）}。
* **附件（SourceMaterial，A.12 第 19.4 點）**：成員附上的文件／錄音／圖片／網址；帶 `sensitivity`（預設 `unknown`，人可改，改標寫人工紀錄）、`analysis_status`、`summary`（AI 產出，標「AI 推測」）、`analyzed_where`（推算：地端／雲端）。
* **反問補齊（clarify）**：AI 找出最重要的一個缺口、一次問一題；成員回答後更新草稿，再問下一題，直到沒有缺口或成員按「就照這樣開始」。
* **AI 推測（`ai_inferred`）**：沒有成員回答或檔案內容支撐、由 AI 自行補上的內容；程式依是否有 `cited_ids` 填寫，不採模型自報（AI 規格共通規則）。
* **最近專案的階段**：首頁每個專案的目前階段與「等誰做什麼」由**前端直接呼叫 GUIDE 的批次端點**（`GET /api/v1/guide/stages?project_ids=…`，一次最多 50 個，見 [GUIDE-shell-api-draft](../06_api/GUIDE-shell-api-draft.md) §2.3b）取得；INTK 不讀 GUIDE、不自己算（05 §9.1 邊界規則 1：GUIDE 是最下游，其他模組不得依賴它；T107b）。

### 1.5 切片追蹤

> 狀態：`未開始`／`進行中`／`已完成`／`延後`／`受阻`。完成＝DoD 示範通過，且列出的 BDD 情境都跑過。週次待排（Q-006）。
>
> **依賴順序**：INTK-1 → INTK-2、INTK-3、INTK-4（三者互不依賴，可並行）→ INTK-5（依賴 INTK-4）。每張卡可獨立合併、獨立示範。

| 切片 | 內容 | 需求 | 依賴 | 佇列 | DoD（可示範的行為） | BDD 情境 | 狀態 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **INTK-1** | 最薄 happy path：文字說出想法 → 選路徑 → 第一則訊息即建立 `status=drafting` 的專案（只有本人看得到）→ 系統整理成專案草稿 → 成員確認後才轉入正式流程（0→1 轉 KICK、1→100 轉 PLAN）；放棄的草稿專案軟刪；0→1 轉到反問頁、1→100 轉到 S5；整理任務有心跳與失敗通知 | FR-INTK-01、03、05、06、16、18 | CORE-1～4（Run、`create_project`、版本寫入）、KICK-1（模組呼叫建立 0→1 專案）、PLAN-1（1→100 建立） | 依路由：`cloud`（可外送）／`local_gpu`（機敏、未知，預設）（整理草稿一次呼叫） | 輸入一段想法、選 0→1，看到草稿（專案為 drafting，換另一位成員看不到、首頁清單不列）；改一欄後按確認，專案轉入 KICK 流程並記錄確認者與時間；同一確認重送只轉換一次；放棄的草稿軟刪；停掉模型時顯示失敗原因與重試，草稿內容不遺失 | `13-conversational-project-setup.feature`／「用對話說出想法並選擇路徑」（文字列）、「成員確認草稿後才建立專案」 | 未開始 |
| **INTK-2** | 附件與分級、語音（錄製回放）：附上四種材料並列在草稿、標分級；機敏與未知只在地端分析；已分析檔案清單 | FR-INTK-02、04、07、11 | INTK-1 | 依路由：`cloud`／`local_gpu`（每份附件一個分析任務，隨該附件分級） | 附上文件、錄音、圖片、網址各一份，草稿列出四份並各標分級；其中一份標機敏、一份未知，驗收期間送往外部模型的次數為 0；按麥克風播放預錄語音，轉文字結果放進文字框供檢查，不自動送出 | 「附上多種材料作為專案的起始資料」「機敏與未知分級的材料只在地端分析」「用對話說出想法並選擇路徑」（語音列）；`14-ai-guided-requirement-draft.feature`／「已分析的檔案清單標示分級，機敏檔只在地端」 | 未開始 |
| **INTK-3** | 首頁最近專案顯示目前階段（INTK 提供專案清單；階段由前端呼叫 GUIDE 端點） | FR-INTK-08 | INTK-1；前端另呼叫 GUIDE-11 批次階段端點（INTK 不依賴 GUIDE，只是畫面組合） | 無（同步 API） | 成員有數個進行中專案（0→1 與 1→100 各至少一個）時，首頁清單每列顯示專案名、路徑、目前階段與「等誰做什麼」；地端關掉時照常顯示 | 「首頁的最近專案顯示目前階段」 | 未開始 |
| **INTK-4** | `clarify_graph` 一次一題反問：AI 一次問一題、成員逐題回答、AI 推測標示可改可刪、可略過、循環至滿意、中斷後從中斷處接著跑 | FR-INTK-09、10、15、17 | INTK-1（需有 0→1 專案與草稿）、KICK-1（草稿欄位對應）；INTK-2 可略過（無附件時只用文字） | 依路由：`cloud`／`local_gpu`（每題一次呼叫） | 種子草稿缺客群與替代方案：AI 問一題、答完才問下一題；略過一題後該欄由 AI 補上並標「AI 推測」、可改可刪；關掉服務重啟後回到同一題；連問 3 輪每輪問的欄位不同 | 「AI 一次只問一題補齊缺口」「AI 補上的假設標示為 AI 推測」 | 未開始 |
| **INTK-5** | 確認與失敗處理：「就照這樣開始」把草稿存成研究設定新版本（前版保留）；AI 可預擬判定條件但標「AI 推測」且不能確認；AI 不可用或雲端失敗時草稿照常可編，並提供人按的「改用地端重試」 | FR-INTK-12、13、14 | INTK-4、KICK-1（`register_setup`／編輯寫新版本） | `local_gpu`（改用地端重試為新 Run，`route_override=onprem`） | 按「就照這樣開始」後 KickoffSetup 版本數＋1、前版不變，並轉到判定條件確認畫面；判定條件若為 AI 預擬則標「AI 推測」，研究員要自己確認才算；模擬雲端失敗：顯示原因、「改用地端重試」按鈕，沒按之前外部與地端呼叫都沒有自動發生 | 「草稿經確認才存成新版本」；不可用與判定條件無專屬 Scenario（§6.2 #2、#3） | 未開始 |

---

## 2. 系統設計

### 2.1 邏輯元件

| 元件 | 職責 |
| --- | --- |
| 對話式建立頁（N0）與反問頁（N1）（Web UI） | 文字框、麥克風（錄製回放）、路徑單選（不預選）、附件清單與分級；N1 左草稿七項＋來源標記、中間一次一題 |
| 草稿服務（INTK 模組，API 應用內） | 第一則訊息時經 CORE `create_project` 建 `Project` v1（`drafting`）；建立與編輯 `ProjectDraft`、`SourceMaterial`；確認時呼叫 KICK／PLAN 把專案轉入正式流程；不直接寫 `Project` |
| 整理與分析任務（Celery，依路由進 `local_gpu` 或 `cloud`，ADR-006 §6.1） | `intake_organize`（把想法與附件摘要整理成草稿欄位）、`material_analyze`（單份附件分析）；皆是 Run（CORE），有心跳 |
| `clarify_graph`（LangGraph，§2.4） | 反問補齊的流程狀態與等人的點；`thread_id`＝`run_id`；Graph State 只放 ID、版本與計數 |
| 模型閘道（CORE） | 依 `sensitivity` 路由：只有 `exportable` 可走雲端 Claude（`claude-sonnet-5-5`）；`unknown`／`sensitive` 只走地端；失敗不自動改走 |
| 階段讀取（前端→GUIDE） | 首頁清單的階段由前端呼叫 GUIDE 端點取得；INTK 後端不呼叫 GUIDE |

### 2.2 狀態

> 「流程跑完」與「目標達成」分開：草稿整理完成不代表研究設定齊備。草稿狀態由內容推算，**不儲存**（衍生狀態不存，ADR-004 D6）。

| 狀態 | 條件 | 讀者看到 |
| --- | --- | --- |
| `[ORGANIZING]` | 整理 Run 為 `RUNNING` | 「整理中…」；已輸入內容保留 |
| `[DRAFT_READY]` | 草稿已整理、專案仍是 `drafting`（只有本人看得到） | 草稿供檢視；「確認並建立」 |
| `[CREATED]` | 已確認、專案 `status` 已轉出 `drafting` 進入 KICK／PLAN 流程 | 轉到 N1（0→1）或 S5（1→100） |
| `[CLARIFYING]` | 0→1 專案有反問 Run 為 `RUNNING` 或 `AWAITING_HUMAN` | 目前題目與「第 n 題」 |
| `[PARTIAL]` | 草稿仍有 `empty` 欄位（流程跑完、目標未全達） | 「還缺 n 項」；開始按鈕可按，確認對話框列出缺的欄位 |
| `[ERROR]` | 整理或反問 Run 為 `ERROR` | 失敗原因、重試；若原因為雲端不可用，另有「改用地端重試」；已輸入與已回答內容保留 |

### 2.3 輸入／輸出

* **輸入**：想法文字（或預錄語音的轉文字結果）、路徑（0→1／1→100）、附件、成員對每題的回答（選項、其他答案、略過）。
* **輸出**：`Project`（`drafting`，確認後轉入正式流程）、`ProjectDraft`、`SourceMaterial`、KICK 的 `KickoffSetup` 新版本（含系統欄位 `ai_inferred_fields`）、`Run` 與模型呼叫紀錄。

### 2.4 長流程：`clarify_graph`（LangGraph）

> 依 D1-1（中斷後從中斷處接著跑）與 D1-2（本輪就換 LangGraph，取代 ADR-009 的應用層狀態機）。Checkpointer 後端假設為 PostgreSQL（ADR-002 待確認，未定案）。對外 Run 狀態沿用 CORE（`RUNNING`／`AWAITING_HUMAN`／`ERROR`／…），不另造。

```mermaid
flowchart TD
  S([開始：成員按「開始補齊」]) --> L[load_draft 讀草稿與已分析檔案清單]
  L --> G{gaps 找缺口}
  G -- 無缺口 --> D[mark_done 草稿已齊]
  G -- 有缺口 --> A[ask_question 呼叫模型：問一題]
  A --> V{check_question 檢查器}
  V -- 不合格且未達重試上限 --> A
  V -- 不合格達上限 --> E[(ERROR model_output_invalid)]
  V -- 合格 --> H{{interrupt：等成員回答}}
  H -- 回答／其他答案 --> U[apply_answer 更新草稿 field_sources=user]
  H -- 略過 --> I[infer_default AI 補假設 field_sources=ai_inferred]
  U --> R[round+1]
  I --> R
  R --> G
  H -- 就照這樣開始 --> F[finish 結束，交給 INTK-5 寫新版本]
  D --> F
  F --> Z([結束])
```

| 節點 | 做什麼 | 輸入→輸出（只放 ID／版本） | 模型／佇列 | 節點層冪等鍵（`run_id`＋節點＋輪次） | 失敗行為 |
| --- | --- | --- | --- | --- | --- |
| `load_draft` | 讀最新草稿版本與已分析檔案清單 | `ProjectDraft` ref → state | 無 | `run_id`＋`load_draft`＋輪次（只讀，重跑無副作用） | 草稿不存在：`not_found`，Run 失敗 |
| `gaps` | 規則：找出 `empty` 或模糊的欄位（不用模型）；判定條件欄可列入 AI 補的欄位，但補的內容一律 `field_sources=ai_inferred`，**不列入「已確認」** | state → `target_field` 候選 | 無 | 同上（只讀） | — |
| `ask_question` | 呼叫模型問一題（輸出結構見 AI 規格 F02）；路由依「草稿＋已分析檔案」中最嚴分級 | 草稿版本＋檔案 ref → 題目（寫入 `ProjectDraft.turns`，新版本） | `claude-sonnet-5-5`（`exportable`→`cloud` 佇列）或地端（機敏、未知→`local_gpu` 佇列） | `run_id`＋`ask_question`＋`round`；寫入以前版檢查擋重複 | `model_output_invalid`／`timeout`／`cloud_model_unavailable`／`local_model_unavailable`：Run 轉 `ERROR`，已完成輪次保留 |
| `check_question` | 檢查器：只問空白欄位；同一欄位不得連問兩次（除非成員回答仍為空）；`ai_inferred` 更新不得帶引用、`file` 來源須引用檔案 | 題目 → 通過／不通過 | 無 | 同上（純函式） | 不通過重問，上限次數待確認 |
| **`interrupt`：等成員回答** | **等人的點**。Run 轉 `AWAITING_HUMAN`；畫面顯示題目與選項 | — | — | `interrupt()` 之前的程式可能重跑，副作用都放在其後或有冪等鍵 | 成員離開不逾時失效（逾時規則待確認） |
| `apply_answer` | 把回答寫入草稿欄位（`field_sources=user`），寫 `ProjectDraft` 新版本 | 回答 → 草稿新版本 | 無 | `run_id`＋`apply_answer`＋`round`＋回答雜湊 | `stale_version`：重讀最新版再套用一次，仍衝突則回報 |
| `infer_default` | 成員略過：AI 依現有內容補一個假設，標 `ai_inferred`（程式依 `cited_ids` 為空填寫） | 草稿版本 → 新版本 | 同 `ask_question` | `run_id`＋`infer_default`＋`round` | 同 `ask_question`；失敗時欄位維持 `empty`，不寫半成品 |
| `mark_done`／`finish` | 結束 Run；`done=true` 或成員按「就照這樣開始」 | — | 無 | `run_id`＋`finish`＋`round` | — |

* **等人的點**：只有 `interrupt：等成員回答` 一處（成員回答、略過、或直接「就照這樣開始」三種恢復方式；屬 `awaiting_kind=human_input`：恢復走 CORE `resume_run`，帶 `resume_payload`（回答／其他答案／略過／直接開始）與 `expected_prev_version`（該題 `turn` 的版本；題目已被新版取代則 `stale_version`），**不需 `decision_ref`、不產生 Decision**，A.12 第 19.7 點）。
* **中斷後從哪接著跑**：從 `interrupt` 所在的那一題接續；服務重啟後由 checkpoint 恢復，已寫入的 `turns`（含已答題目）不重問，節點層冪等鍵確保 `apply_answer`、`infer_default` 不重複寫入。成員「想再改」＝在草稿上直接改欄位（新版本）後再按「補齊下一題」，圖以 `round+1` 續跑，不丟掉前面的回答。
* **心跳（D2-1）與失敗通知（D2-2）**：`ask_question`、`infer_default` 等模型節點定時回報心跳，取代固定 300 秒判卡住；失敗時由 CORE 通知能力發事件給發起人。這兩項 CORE 目前沒有欄位與通知通道（缺口，見 §6.2 #4）。

---

## 3. 功能需求

### 3.1 流程

1. 成員在首頁說出想法（文字，或播放預錄語音取得轉文字結果並檢查）、單選路徑（不預選）、可附檔。
2. 成員送出第一則訊息時，系統建立 `Project` v1（`status=drafting`，只有建立者看得到）；整理成 `ProjectDraft` 供檢視；**此時專案還在草稿狀態，不在首頁清單、他人不可見**。成員也可放棄（草稿專案軟刪）。成員可改欄位、移除附件、改附件分級。
3. 成員確認 → 專案 `status` 轉出 `drafting`（記錄確認者與時間）。0→1 呼叫 KICK 登錄目前已有的欄位（缺的記資料缺口，`ai_inferred_fields` 由 `field_sources` 計算寫入）；1→100 轉 PLAN 流程。
4. 0→1：進 N1，`clarify_graph` 一次一題補齊；每題「回答／其他答案／略過」。AI 補的內容標「AI 推測」。
5. 成員按「就照這樣開始」：草稿存成 KickoffSetup 新版本，轉到判定條件確認（S3）。**判定條件（含 AI 預擬的）仍須研究員自己確認**，確認前標「AI 推測」。

### 3.2 規則與參數

| 規則／參數 | 值 | 來源或理由 |
| --- | --- | --- |
| 路徑 | 單選、不預選；未選不得確認 | 設計稿 N0；feature 13 |
| 專案建立時點 | 第一則訊息即建 `Project` v1（`drafting`）；成員確認草稿後才轉入正式流程 | PRD US-013；feature 13；A.12 第 19.3 點 |
| 附件類型 | 文件、錄音、圖片、網址 | PRD US-013 |
| 附件分級預設 | `unknown`（視同機敏，只走地端）；人可改「非機敏」 | 設計稿 Z5、ADR-003 |
| 語音 | demo 為錄製回放；轉文字結果放進文字框供檢查，不自動送出 | 使用者決定 2026-12-21；設計稿 N0 |
| 反問題數 | 一次一題；總題數上限待確認（AI 規格 F02 的 demo 為 3 輪，**假設**） | AI 規格 F02 |
| 同一欄位連問 | 不得；檢查器擋 | AI 規格 F02 |
| 判定條件 | AI 可預擬（標 `ai_inferred`），不可確認；確認閘照 KICK K6 | KICK K6、FR-KICK-05 |
| `ai_inferred` | 程式依 `cited_ids` 為空填寫；畫面標「◇ AI 推測」 | AI 規格共通規則 |
| 模型 | `claude-sonnet-5-5`（可外送資料）或地端；預算待確認 | 使用者第二輪決定；D-006 |
| 冪等 | 建立草稿與確認建立專案各需 `Idempotency-Key`；整理與反問任務走任務層鍵；節點層 `run_id`＋節點＋輪次 | CORE §3.0 |

### 3.3 異常行為

| 情境 | 系統行為 | 狀態 |
| --- | --- | --- |
| 未選路徑就確認 | 擋下，提示請選 0→1 或 1→100 | `[DRAFT_READY]` |
| 部分附件上傳失敗 | 其他附件照常；可先確認專案，失敗檔稍後補上 | `[PARTIAL]` |
| 地端不可用且有 `unknown`／`sensitive` 附件 | 不提供改送雲端；可先確認專案、附件稍後分析 | `[ERROR]`（該附件） |
| 雲端模型失敗（`cloud_model_unavailable`） | 顯示原因；提供人按下的「改用地端重試」（CORE `POST /api/v1/runs/{run_id}/retry-onprem`，新 Run，記錄觸發者；冪等鍵含 `route_override`、`retry_of`，A.12 20.6）；不自動改走 | `[ERROR]` |
| 模型輸出不合 schema／逾時 | 不顯示半成品；重試或改手動填寫；草稿與已答內容不遺失 | `[ERROR]` |
| 預算用完 | 反問停止；人工填寫草稿照常 | `[ERROR]`（`budget_exceeded`） |
| 同一確認重複送出 | 只轉換一次（回傳既有結果，200） | `[CREATED]` |
| 兩人同時改同一草稿 | 後存者 `stale_version`，重讀後再套用 | — |
| 草稿所有欄位都已齊 | 反問頁顯示「需求草稿已齊，可以直接開始」 | `[DRAFT_READY]`／`[CREATED]` |

### 3.4 需求與驗收

> BDD 欄以 `.feature` 檔名＋Scenario 標題引用；「缺口」表示現有 feature 沒有對應 Scenario（本批不改 `.feature`，登記於 §6.2）。

| ID | 需求 | 通過條件 | 驗收方式／BDD | 切片 | 狀態 |
| --- | --- | --- | --- | --- | --- |
| **FR-INTK-01** | 成員可用文字說出產品想法 | 送出第一則文字後建立 `Project` v1（`status=drafting`）並得到一份專案草稿（`ProjectDraft` v1 起，帶該 `project_id`），草稿內容與輸入一致可查回；他人讀該專案回 404 | 13 feature／用對話說出想法並選擇路徑（文字列） | INTK-1 | 未開始 |
| **FR-INTK-02** | 成員可用語音說出想法（demo＝錄製回放）；轉文字結果交成員檢查，不自動送出 | 播放預錄語音後，文字框出現轉文字結果且可修改；成員未按送出前，沒有任何整理 Run 被建立；麥克風不可用時顯示改用打字提示 | 13 feature／用對話說出想法並選擇路徑（語音列） | INTK-2 | 未開始 |
| **FR-INTK-03** | 成員必須選擇路徑（0→1 或 1→100），不預選 | 未選路徑時確認被擋並回 422；選定後草稿 `path` 為所選值 | 13 feature／用對話說出想法並選擇路徑（路徑為 When）；未選路徑為缺口（§6.2 #1） | INTK-1 | 未開始 |
| **FR-INTK-04** | 成員可附上文件、錄音、圖片與網址，每份列在草稿並標示資料分級 | 四種各附一份後草稿列出四份，每份帶 `sensitivity`；預設 `unknown`；改標寫人工紀錄（操作者、時間） | 13 feature／附上多種材料作為專案的起始資料 | INTK-2 | 未開始 |
| **FR-INTK-05** | 系統把想法與附件整理成專案草稿，專案此時仍是 `drafting`（尚未轉入正式流程） | 整理完成後草稿欄位有值；專案仍是 `drafting`，KICK／PLAN 物件數不變；`field_sources` 標示每欄來源（`user`／`ai_inferred`／`empty`） | 13 feature／用對話說出想法並選擇路徑（Then 兩句） | INTK-1 | 未開始 |
| **FR-INTK-06** | 成員確認草稿後專案才轉入正式流程，記錄確認者與時間；重複確認只轉換一次 | 確認後 `Project.status` 由 `drafting` 轉為既有流程狀態（0→1 進 KICK、1→100 進 PLAN），確認者為成員、時間為系統時間，`Project` 數不變；`module:*` 身分被拒；同一 `Idempotency-Key` 重送回既有結果 | 13 feature／成員確認草稿後才建立專案；重複送出無 Scenario（缺口，§6.2 #1） | INTK-1 | 未開始 |
| **FR-INTK-07** | 機敏與未知分級的使用者輸入與附件只在地端分析 | 驗收期間，含 `unknown`／`sensitive` 內容的模型呼叫目的地為外部的次數＝0（含失敗與重試）；標為非機敏的附件才可走雲端 | 13 feature／機敏與未知分級的材料只在地端分析 | INTK-2 | 未開始 |
| **FR-INTK-08** | 首頁最近專案顯示每個專案目前所在階段 | INTK 清單回專案基本資料（不含 `stage`）；畫面每列的階段由前端一次呼叫 GUIDE 批次階段端點取得（≤50 個專案），值與 GUIDE 規則推算一致；GUIDE 呼叫失敗時該列只缺階段、其餘照常（PARTIAL）；沒有專案時顯示空狀態 | 13 feature／首頁的最近專案顯示目前階段 | INTK-3 | 未開始 |
| **FR-INTK-09** | AI 依已提供內容一次只問一題，成員回答後才問下一題 | 任一時刻 `awaiting` 的題目至多一題；回答前 `ask_question` 不再被觸發；連問三輪的 `target_field` 互不相同 | 14 feature／AI 一次只問一題補齊缺口 | INTK-4 | 未開始 |
| **FR-INTK-10** | AI 補上的假設標「AI 推測」，成員可修改或刪除 | `field_sources=ai_inferred` 的欄位畫面標示；成員改寫後來源變 `user`，刪除後變 `empty`；`ai_inferred` 內容不帶 `cited_ids` | 14 feature／AI 補上的假設標示為 AI 推測 | INTK-4 | 未開始 |
| **FR-INTK-11** | 畫面列出已分析的檔案及其資料分級；機敏檔標示只在地端分析 | 清單每份檔含 `sensitivity` 與 `analyzed_where`；機敏或未知的檔標「只在地端處理」 | 14 feature／已分析的檔案清單標示分級，機敏檔只在地端 | INTK-2 | 未開始 |
| **FR-INTK-12** | 草稿經成員確認才存成研究設定新版本，前一版保留不變 | 「就照這樣開始」後 KickoffSetup 版本數＋1、前一版內容不變；新版 `created_by` 為成員，AI 推測的欄位保留標示 | 14 feature／草稿經確認才存成新版本 | INTK-5 | 未開始 |
| **FR-INTK-13** | AI 可預擬判定條件但必須標「AI 推測」，且不能確認；人確認前不算數、研究不能開始 | AI 預擬的 `decision_criteria`：`field_sources=ai_inferred`，畫面標「◇ AI 推測」，KickoffSetup `ai_inferred_fields` 含 `decision_criteria`；`criteria_confirmed_*` 只可由成員操作寫入（`module:*` 不能）；成員確認前專案 `status` 不為 `ready`（沿用 KICK K6）；成員改寫後 `field_sources` 轉 `user`，`ai_inferred_fields` 去掉該項 | 缺口（§6.2 #3） | INTK-5 | 未開始 |
| **FR-INTK-14** | AI 不可用或雲端失敗時，草稿照常可手動填寫；提供人按下的「改用地端重試」，不自動改走 | 模擬雲端失敗：Run `ERROR`、`error_code=cloud_model_unavailable`、`available_actions` 含改用地端重試；未按前外部與地端呼叫都沒有新增；按下 CORE `POST /api/v1/runs/{run_id}/retry-onprem` 後產生一個新 Run、`created_by`＝按的人、`route_override=onprem`；地端能力不足時顯示失敗而非改走雲端 | 缺口（§6.2 #2） | INTK-5 | 未開始 |
| **FR-INTK-15** | 反問流程可循環到成員滿意為止，且中斷後從中斷處接著跑 | 在第 2 題 `AWAITING_HUMAN` 時重啟服務，恢復後仍停在第 2 題、已答內容不重問；成員編輯草稿後再補齊，圖以下一輪續跑，不丟既有回答；`apply_answer` 重送不重複寫版本 | 缺口（§6.2 #5） | INTK-4 | 未開始 |
| **FR-INTK-16** | 整理與反問任務有心跳，失敗時主動通知發起人（D2-1、D2-2） | 以測試用的短間隔：停止心跳超過容忍時間判卡住並轉可重試；Run 轉 `ERROR` 時發出一則通知事件（內容不含受限制文字） | 缺口（§6.2 #4）；依賴 CORE 缺口 | INTK-1 | 未開始 |
| **FR-INTK-17** | 反問題目通過檢查器：只問空白欄位、同一欄位不連問兩次、`ai_inferred` 不帶引用、`file` 來源至少引用一個檔案 | 檢查器對種子草稿的題目全數合規；不合規時重問或轉 `model_output_invalid`，不顯示半成品 | 缺口（§6.2 #5） | INTK-4 | 未開始 |
| **FR-INTK-18** | 草稿專案的可見性與放棄：`drafting` 專案只有建立者看得到，不列在首頁清單；建立者可放棄（軟刪），放棄後不可再讀 | 他人（含同專案以外成員）讀 `drafting` 專案回 404；首頁最近專案不含 `drafting`；放棄後該專案與其草稿讀取回 404，資料以軟刪保留供稽核 | 缺口（§6.2 #1；A.12 第 19.3 點） | INTK-1 | 未開始 |

**US 允收條件 → FR 對照**

| 來源 | 允收條件（拆句） | FR |
| --- | --- | --- |
| US-013 | 可用文字或語音說出產品想法 | FR-INTK-01、02 |
| US-013 | 選擇 0→1 或 1→100 | FR-INTK-03 |
| US-013 | 並附上文件、錄音、圖片或網址 | FR-INTK-04 |
| US-013 | 系統依內容整理出專案草稿 | FR-INTK-05 |
| US-013 | 成員確認後才建立專案 | FR-INTK-06 |
| US-013 | 首頁的最近專案顯示各專案目前所在階段 | FR-INTK-08 |
| US-013 | 語音與附檔依資料分級處理，機敏與未知分級只在地端分析 | FR-INTK-07、04 |
| US-014 | AI 依已提供內容一次只問一題，補齊客群、問題、替代方案與假設等缺口 | FR-INTK-09、15、17 |
| US-014 | AI 自行補上的假設標「AI 推測」，成員可修改或刪除 | FR-INTK-10 |
| US-014 | 畫面列出已分析的檔案及其資料分級，機敏檔只在地端分析 | FR-INTK-11、07 |
| US-014 | 草稿經成員確認才存成新版本 | FR-INTK-12、13 |
| （第二輪決定 d、D2） | 雲端失敗改用地端重試；心跳與失敗通知 | FR-INTK-14、16 |

---

## 4. AI／演算法驗收

> 門檻引用 [scope-expansion-ai-specs](../ai/scope-expansion-ai-specs.md) F02 的 demo 門檻；**本輪沒有任何一項實測過**。production 門檻待確認。評估集由 AI科學家建立，不拿另一個模型的輸出當真值。

| ID | 指標 | 門檻 | 計算方式 | 切片 |
| --- | --- | --- | --- | --- |
| **AI-INTK-01** | 反問欄位不重複率 | demo：種子草稿 3 個空欄位，3 輪內每輪問的都是不同空欄位（100%） | 評估集每場對話中 `target_field` 重複輪數 ÷ 總輪數 | INTK-4 |
| **AI-INTK-02** | `ai_inferred` 更新標示完整率 | demo：100% 有標示（`basis=ai_inferred` 的更新 `cited_ids` 為空且畫面標「AI 推測」） | 標示的 `ai_inferred` 更新數 ÷ 全部 `ai_inferred` 更新數 | INTK-4 |
| **AI-INTK-03** | 檔案來源引用合規率 | 只記錄，待確認（AI 規格規則：`basis=file` 必須至少引用一個檔案） | `basis=file` 更新中引用存在於已分析檔案清單者 ÷ 全部 `basis=file` 更新 | INTK-4 |
| **AI-INTK-04** | 單題回覆時間與逾時率 | 只記錄，待確認（逾時秒數 AI 規格未定） | 評估集單題回應時間分佈與超過逾時秒數的比例；分母為送出的題數 | INTK-4 |
| **AI-INTK-05** | 草稿整理欄位越界率 | 只記錄，待確認 | 模型輸出中不在 KICK 七項欄位 enum、或判定條件欄有內容的項數 ÷ 全部輸出項數 | INTK-1 |

> AI 不能確認判定條件（FR-INTK-13）是結構保證，以契約測試驗，不列為 AI 指標；AI 預擬的判定條件內容品質屬 AI-INTK-05 欄位越界之外的人工核對，待確認。

---

## 5. 非功能需求

| ID | 維度 | 通過條件 | 切片 |
| --- | --- | --- | --- |
| **NFR-INTK-01** | 地端邊界（展開 NFR-01） | 驗收期間含 `unknown`／`sensitive` 內容的模型呼叫目的地為外部的次數＝0（含失敗、重試、改用地端重試）；「改用地端重試」永遠不產生外部呼叫 | INTK-2、INTK-4、INTK-5 |
| 引用 | NFR-01 專案隔離與地端資料邊界 | 見 [CORE](./00-CORE-core-shared-capabilities.md)（本模組：他人的草稿讀不到；非成員一律 404） | INTK-1～5 |
| 引用 | NFR-02 研究紀錄與決策一致性 | 見 CORE（本模組：確認與寫新版本不重複、前版不變、可查建立者與時間） | INTK-1、INTK-5 |
| 引用 | NFR-03 可用性與成本 | 見 CORE（本模組：模型工作顯示狀態與逾時原因；記錄 `model` 與用量；預算待確認，達上限停止 AI、人工填寫照常） | INTK-1～5 |

---

## 6. 發布與待決

### 6.1 Gate

| Gate | 通過條件 | 對應切片 |
| --- | --- | --- |
| G1 單元 | 草稿欄位與來源標記規則、缺口判斷（判定條件不入 AI 欄位）、反問檢查器（不重複、引用規則）、路由規則（分級→目的地）的單元測試通過 | INTK-1、2、4 |
| G2 整合 | feature 13 五個 Scenario（含 Outline 兩列）與 feature 14 四個 Scenario 全數通過；§6.2 #1～#5 的契約測試（未選路徑、重複確認、改用地端重試、重啟接續）通過 | INTK-1～5 |
| G3 AI 驗收 | §4 指標已量測並記錄基線；門檻依 AI 規格 | INTK-4 |
| G4 上線準備 | NFR-INTK-01 達標；阻擋缺陷 0；§6.2 #6～#8 已決 | INTK-5 |

### 6.2 阻擋項與待決

| # | 項目 | 類型 | 卡住哪個切片 | 決策者／最晚 |
| --- | --- | --- | --- | --- |
| 1 | BDD 缺口：未選路徑不得確認、確認重複送出只建立一個專案（NFR-02）沒有 Scenario | 待決（補 Scenario 屬 T100） | INTK-1 | SA、T100 |
| 2 | BDD 缺口：AI 不可用／雲端失敗與「改用地端重試」（使用者決定 d）、預算用完沒有 Scenario | 待決 | INTK-5 | SA、T100 |
| 3 | BDD 缺口：AI 預擬判定條件須標「AI 推測」且人確認才算，沒有 Scenario。使用者 2026-12-21（T107）已決定允許預擬，設計稿 N1 的做法成立；KICK K6 原文「系統不產生判定條件」要改（本輪 T107 已同步 KICK SRS／API） | 已決（使用者）；BDD 缺口交 T100 | INTK-5 | T100 |
| 4 | CORE 的心跳欄位與失敗通知通道（D2-1、D2-2）：心跳 15 秒×3、重排上限 3 次已由使用者接受（ADR-006 §6，假設）；通知通道與 CORE 欄位仍待確認 | 待決（依賴 T101 與 CORE） | INTK-1 | 架構師、PM |
| 5 | BDD 缺口：反問不重複欄位、檢查器、中斷後接續（D1-1）沒有 Scenario | 待決 | INTK-4 | SA、AI科學家 |
| 6 | `ProjectDraft`、`SourceMaterial`：已由 A.12 第 19.3、19.4 點定案（第一則訊息即建 `Project` v1＝`drafting`、A.1 信封不放寬、只有建立者看得到、放棄軟刪）；欄位細節以本檔與 API 草案為準，T101 收斂時併入 | 已決（T99c） | INTK-1 | 架構師 |
| 7 | `KickoffSetup.ai_inferred_fields`（系統欄位，由 INTK 依 `field_sources` 經 `computed` 寫入）已由 A.12 第 19.4 點定案；KICK 既有 SRS 與 API 草案需同步（本批不改） | 已決（T99c）；KICK 文件待同步 | INTK-5 | 架構師、KICK 負責人 |
| 8 | 使用者輸入預設 `unknown`＝只走地端，與 D-006「非機敏走雲端」的銜接：想法文字允許資料負責人（demo：任一專案成員，改標寫人工紀錄）在 N0 自標「非機敏」才走雲端（A.12 19.2）；畫面入口待 UIUX；地端 8B 對反問品質未實測（AI 規格） | 待決 | INTK-1、4 | PM、AI科學家 |
| 9 | 附件類型與大小上限、網址擷取方式、預算（`claude-sonnet-5-5` 用量） | 待確認 | INTK-2 | PM |
| 10 | 反問總題數上限（AI 規格 demo 假設 3 輪）與檢查器重問上限 | 待確認（假設） | INTK-4 | AI科學家 |
| 11 | 首頁最近專案與「全部專案」清單：已決（A.12 20.6）——`GET /projects`（含 KICK 專案列表）預設排除 `drafting`；`?include=drafting` 只回本人建立的草稿。首頁最近專案用預設清單 | 已決（A.12 20.6） | INTK-3 | — |
| 12 | **confirm、finish 是否為決策級端點**：已決（A.12 20.6）——不是（建立專案與結束反問不記錄判定、核可或決策），不要求 `confirmation`；FR-INTK-06 與 `finish` 不加二次確認。判定條件的確認（`criteria_confirmed_*`）仍在 KICK S3，由人勾選 | 已決（A.12 20.6） | INTK-1、5 | — |
| 12 | 具名負責人與週次（Q-006） | 待決 | 全部 | PM |

---

## 附錄：定稿自檢

- [x] 每條 FR 都有切片和狀態；每個切片都有 DoD、依賴、佇列與 BDD 情境
- [x] 第一個切片是端到端可示範的 happy path（INTK-1）
- [x] 「流程跑完」和「目標達成」分成不同狀態（`[PARTIAL]` 與 `[DRAFT_READY]`）
- [x] 每則相關 US 的允收條件都對到 FR（§3.4 對照表）
- [x] 沒有來源的數字一律寫「待確認」或「假設」
- [x] 長流程（`clarify_graph`）有節點、等人的點、中斷後接續與 mermaid 圖
- [ ] 評估時沒有拿另一個模型的輸出當真值（評估集待 AI科學家建立，未量測）
- [x] 人工把關點有需求、有驗收（FR-INTK-06、12、13）
