# SRS：SURV 競品缺口、專家問卷與結果統計

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿
>
> **模組邊界：提議**（T102；代碼與邊界由架構師 T101 收斂，收斂後本檔改名或合併）。
>
> **T107 對齊（依 A.12 第 20 點，T101 第一段）**：①`ResearchAdoption` 併入 `Decision`（`decision_type=research_adoption`、`outcome=adopted`），SURV-8 與 FR-SURV-24 改為建立 Decision，刪除「ResearchAdoption 物件」，不再寫 `record_human_action` 佔位；②問卷連結用 core 的 `AccessLink`（`core/links`，20.3），本模組只呼叫 core 的建立、撤銷、驗證；③「排進訪談大綱」引用 `InterviewGuide`（INTV 模組，0→1 與 1→100 共用，見 A.12 第 20.1 點）；④`Decision.options_considered` 由本模組經 `computed` 帶入選項快照（20.2）；⑤`Evidence.author_type`／`import_batch_id` 已決（20.6，PAIN 使用，本檔商店評價匯入沿用）；⑥retry-onprem 冪等鍵加 `route_override`、`retry_of`（20.6）。
>
> **T102b 對齊（依 T99c 定案，A.12 第 19 點、ADR-006 §6）**：佇列改為依路由的 `cloud`／`local_gpu`；`survey_draft_graph` 人審點標為 `awaiting_kind=human_input`（`resume_payload`，不產生 Decision）；二次確認、「改用地端重試」改引用 CORE 共用檢查與通用端點；`GapAnalysis`、`OpenAnswerCluster`、`ResearchAdoption`、TaskType 對齊 A.12 第 19.4、19.8 點；可用真人證據＝`human_observation`＋`survey_response`（第 19.1 點）；資料負責人＝任一專案成員（第 19.2 點）。
>
> **用途**：一個功能模組一份。每條需求屬於一個切片，每個切片是「一張卡＝一個可獨立合併、可示範的單位」。細節放在連結的規格與 ADR，本檔只留推進時要看的東西。
>
> **語域**：L2/L3 橋接。欄位名以 [ADR-004 附錄 A.12](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)（提議中）為準。
>
> **範圍變更**：本模組來自使用者 2026-12-21 的 D-005（範圍擴大）、D-006；第二輪決定：專家問卷回覆算可用真人證據（a）、AI 可提議修改問卷題目（b）、平台不代寄 Email（c）、雲端失敗可人按「改用地端重試」（d）、AI 面板可放「寄出問卷」等按鈕但須二次確認（Q-007）、流程編排換 LangGraph、佇列換 Celery。PRD v0.8 US-017、US-018 是新增。

---

## 0. 文件資訊

| 欄位 | 內容 |
| --- | --- |
| 模組 | SURV 競品缺口、專家問卷與結果統計（Gap Analysis, Expert Survey, Results）；程式位置待 T101 定 |
| 里程碑／週次 | 本輪 demo；週次待排（Q-006） |
| 負責人 | 功能：待 PM 指派（Q-006）／模型：AI科學家（T95 規格） |
| 關聯 | 上游：CORE（Run、`AccessLink` 機制、模型閘道、冪等）；KICK-2（競品與市場資料）；PAIN（`source_importer` 匯入商店評價）；PERS-5（`Hypothesis`）。下游：CNPT（讀 `ResearchAdoption` 與統計）、DIRC（`survey_response` 計入可用真人證據，見 §6.2 #2）、TRIA（證據判定）。GUIDE（EditProposal 可改問卷草稿；階段完成判準） |
| 來源 | PRD v0.8 §3.2 US-017、US-018、§3.3 F05、F06、§4.2；BDD [`17-competitor-gap-expert-survey.feature`](../03_bdd/features/17-competitor-gap-expert-survey.feature)、[`18-expert-survey-results.feature`](../03_bdd/features/18-expert-survey-results.feature)；[ADR-014](../04_adr/ADR-014-external-participants-and-tokenized-links.md)、[ADR-011](../04_adr/ADR-011-external-community-data-acquisition.md)、[ADR-003](../04_adr/ADR-003-model-routing-and-data-boundary.md)、[ADR-002](../04_adr/ADR-002-langgraph-workflow-orchestration.md)、[ADR-006](../04_adr/ADR-006-async-task-queue.md)；AI 規格 [F05、F06](../ai/scope-expansion-ai-specs.md)；畫面 [N4、N5](../design/zero-to-one-expansion-screens-spec.md) |
| **切片進度** | 0／8（SURV-1 未開始；比建議的 7 片多切一片，見 §1.5） |

---

## 1. 範疇

### 1.1 目的

PM 已有待驗證假設與競品資料，但不知道哪些地方證據仍不足，也沒有管道向專家求證。本模組整理競品功能矩陣、商店評價抱怨與機會點（各附來源），讓 AI 草擬專家問卷（證據已充足的不問，每題標出要驗證的假設），由人修改確認後產生免註冊的填答連結（平台不代寄信）。專家填完後，答案存成證據，系統統計每題的分數分布、排序與開放題分群，每個結論都能回查到填答原文；最後由人決定要不要「採納研究結論」。AI 只草擬、整理；寄出、採納都由人按下並二次確認。

### 1.2 適用範圍（ODD）

| 維度 | 保證範圍 | 已知失效／未驗證 |
| --- | --- | --- |
| 資料來源 | 團隊匯入的競品功能與商店評價（demo 用種子資料）；既有證據與待驗證假設；專家經連結填的答案 | 正式取得商店評價的方式與條款待確認（Q-009）；外部填答者身分與資料保存待確認（Q-010） |
| 前置條件 | 0→1 專案；缺口分析至少有一份競品資料；問卷題目至少有一題；寄出至少有一位收件人 | 沒有競品資料可略過缺口分析，直接手動寫題目 |
| 外部人 | 只存建立者填的代號（如「專家 A」）；連結一次一人、可撤銷、有到期（demo 預設 7 天，**假設**） | 防濫用（重複填答、機器人）不示範（ADR-014 §4） |
| 模型 | 缺口分析、草擬題目、開放題分群用 `claude-sonnet-5-5`；分級取輸入最嚴，只有 `exportable` 走雲端；問卷回覆分級預設 `unknown`（地端），由人在發布時可標 `exportable`（§3.2） | 地端 8B 的分群品質未實測；預算待確認 |
| 規模 | 題數上限 15（**假設**）；單案專家數待確認 | 未實測 |

### 1.3 不做

* 平台代寄 Email（使用者決定 c）：只產生連結，人複製貼上。
* 外部人帳號、登入、修改已送出的答案（ADR-014 §4 重評觸發）。
* AI 自動刪題、自動寄出、自動採納結論：題目由人逐題確認；證據充足的略過只是建議。
* 把 `public_post`（社群貼文）算成可用真人證據：不算，只支持補證與假設驗證（使用者決定 a）。
* 防濫用機制（重複填答偵測、機器人阻擋）與外部填答者身分驗證：demo 不做。
* 影音轉錄、訪談逐字稿統計：屬 T103 與 CLIP。

### 1.4 名詞

* **GapAnalysis（缺口分析；A.12 第 19.4 點）**：競品功能矩陣、商店評價抱怨主題、機會點；AI 草稿，不是證據。
* **Survey（專家問卷；名稱照 A.12 第 12 點，欄位差異見 §6.2 #6）**：版本化；題目草稿由 AI 產生，人確認後發布為新版本（`status=published`）。
* **AccessLink**：A.12 §3；歸 **core**（`core/links`，A.12 20.3；問卷填答、原型受測、交付唯讀分享三種用途共用），本模組只呼叫 core 的建立、撤銷、驗證；`purpose=survey_response`，`target_ref` 綁定**問卷的某個已發布版本**。
* **survey_response**：`Evidence.kind`；一份回覆一筆；`created_by=module:survey`。
* **OpenAnswerCluster（開放題分群；A.12 第 19.4 點）**：AI 整理，人可調整；痛點群（`PainPointCluster`）只收貼文與評價，開放題分群不放在那裡。
* **採納研究結論（A.12 第 20.2 點）**：人按下採納＝建立一筆 `Decision`（`decision_type=research_adoption`、`outcome`∈{adopted}）；`evidence_ids` 必填且至少 1 筆通過可用證據函式（含 `survey_response`）；二次確認走 CORE 共用檢查（19.6）。原 `ResearchAdoption` 物件已刪除。0→1 的方向決策詞（推進／轉向／補證／停止）不受影響。
* **InterviewGuide（訪綱）**：歸 INTV 模組，0→1 與 1→100 共用（A.12 20.1）；`Hypothesis.validation_plan=interview_guide` 時由人把假設排進某版訪綱，本模組只讀 `Hypothesis` 與其 `validation_plan`，不建立訪綱。
* **待複核**：證據 `review_flag` 標待複核者（CORE）。

### 1.5 切片追蹤

> 狀態：`未開始`／`進行中`／`已完成`／`延後`／`受阻`。依賴順序：SURV-1 可獨立；SURV-2 可獨立（有 SURV-1 或 PERS-5 時輸入更完整）；SURV-3 → SURV-4 → SURV-5 → SURV-6／SURV-7（後兩者可並行）→ SURV-8。

| 切片 | 內容 | 需求 | 依賴 | 佇列 | DoD（可示範的行為） | BDD 情境 | 狀態 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **SURV-1** | 競品缺口分析：功能矩陣、評價抱怨、機會點，每項附來源 | FR-SURV-01、02、03、21 | KICK-2（競品資料）；PAIN-1（匯入商店評價；無則略過） | 依路由：`cloud`（可外送）／`local_gpu`（機敏、未知、改用地端重試） | 種子專案按「整理競品缺口」：矩陣每格有✓／△／✕／待驗證，非「待驗證」格都點得到來源；評價抱怨附逐字引述；機會點連到矩陣列或抱怨 | `17`／整理競品缺口 | 未開始 |
| **SURV-2** | `survey_draft_graph`：AI 草擬題目、證據充足不問、每題標假設、人審循環與續跑 | FR-SURV-04、05、06、22 | CORE；SURV-1／PERS-5（有則帶入）；無任何假設時阻擋 | 依路由：`cloud`（可外送）／`local_gpu`（機敏、未知、改用地端重試） | 一個假設有真人證據、一個沒有：草稿只對後者出題並把前者列為「有證據略過」；人要求再草擬一輪得到新草稿且前輪保留；重啟後續跑 | `17`／AI 草擬問卷時跳過證據已充足的項目 | 未開始 |
| **SURV-3** | 人修改問卷（含 AI 提議修改）與發布成新版本 | FR-SURV-07、08、09 | SURV-2；GUIDE-3（AI 提議修改，選配） | `無（同步 API）` | 研究員改一題、刪一題、新增一題與恢復一個被略過的假設，存成新版本；按發布得到 `published` 版本，之後不可改、要改開新草稿 | `17`／由人確認後寄出免註冊連結並回收答案（前半） | 未開始 |
| **SURV-4** | 產生免註冊連結與寄出（二次確認）、撤銷、不代寄 | FR-SURV-10、11、12、25 | SURV-3 | `無（同步 API）` | 加 2 位專家代號，按「寄出問卷」看到收件人數、題數、到期日的確認對話框；確認後得到 2 條連結（只顯示一次）；撤銷一條後該連結不可用；平台沒有發出任何 Email | `17`／由人確認後寄出免註冊連結並回收答案 | 未開始 |
| **SURV-5** | 外部填答端點群、回收存成 `survey_response` 證據、回收進度 | FR-SURV-13、14、15、16、17 | SURV-4 | `無（同步 API）` | 用連結（無登入）填完並送出，專案內出現一筆證據標示問卷版本；重送不產生第二筆；用該連結讀專案其他內容全部被拒（次數 0）；過期／撤銷／已填各有明確回應；回收進度「2／3」 | `17`／由人確認後寄出免註冊連結並回收答案、填答連結只能填答該份問卷 | 未開始 |
| **SURV-6** | 統計（分數分布、排序、人數，程式算）與結論回查原文 | FR-SURV-18、19 | SURV-5 | `無（同步 API）` | 開啟問卷結果：每題顯示分布表與長條、排序、填答人數；點一個結論列出支撐它的回覆與原文 | `18`／查看問卷統計、從統計結論回查填答原文 | 未開始 |
| **SURV-7** | 開放題分群（AI 整理）與人調整（合併、拆分、改名） | FR-SURV-20、21、23 | SURV-5 | 依路由：`cloud`（可外送）／`local_gpu`（機敏、未知、改用地端重試） | 對一個開放題按「分群」得到標「◇ AI 整理」的群與逐字引述；研究員合併兩群並改名，存成新版本、前版保留 | `18`／開放題分群可由研究員調整 | 未開始 |
| **SURV-8** | 採納研究結論（人按、二次確認、至少 1 則真人證據） | FR-SURV-24 | SURV-6；證據判定（TRIA） | `無（同步 API）` | 有待複核回覆時按「採納研究結論」先跳確認；確認後產生一筆 `Decision`（`research_adoption`），記錄採納者與時間；0 則真人證據時被擋 | 缺口（見 §6.2 #4） | 未開始 |

> 為什麼是 8 片：SURV-3～5 原可併成「發布與回收」一片，但「人修改發布」「連結與寄出」「外部填答」各自可獨立合併與示範（外部端點群授權模型也不同），分開較能排進 DAG。

---

## 2. 系統設計

### 2.1 邏輯元件

| 元件 | 職責 |
| --- | --- |
| 缺口分析任務（Celery，依路由 `cloud`／`local_gpu`） | 讀競品與評價證據，產生 `GapAnalysis`；逐字比對引述；非 `unknown` 格必須有引用 |
| `survey_draft_graph`（LangGraph） | 草擬題目、規則檢查、等人審、再草擬（§2.4） |
| 問卷服務 | 問卷草稿／發布版本、`AccessLink` 建立與撤銷（權杖只存雜湊） |
| 外部填答端點群 | `/api/v1/public/survey/{token}`：只認權杖、與一般端點分開授權；寫 `survey_response` 證據 |
| 統計計算 | 程式算分布、排序、人數；結論附回覆參照；不經模型 |
| 開放題分群任務（Celery，依路由 `cloud`／`local_gpu`） | 單題一次呼叫；引述逐字比對；人調整寫新版本 |
| 採納服務 | 檢查可用真人證據與待複核；呼叫 core 的決策級端點建立 `Decision`（`research_adoption`）並帶入 `options_considered` |

### 2.2 狀態

| 狀態 | 條件 | 讀者看到 |
| --- | --- | --- |
| `[EMPTY]` | 沒有競品資料／沒有假設 | 「還沒有競品資料，可手動新增或略過」；「先建立假設才能草擬題目」 |
| `[DRAFTING]` | draft run 進行中 | 「整理中…」 |
| `[AWAITING_HUMAN]` | 草稿完成，等人審（CORE `AWAITING_HUMAN`） | 「請檢查題目」＋再草擬／完成 |
| `[DRAFT]` | `Survey.status=draft` | 草稿，可修改 |
| `[PUBLISHED]` | `Survey.status=published` | 已發布，唯讀；可寄出 |
| `[COLLECTING]` | 已寄出、回收中（推算：有有效連結且回覆數<已寄出數） | 「回收 2／3」 |
| `[PARTIAL]` | 缺口分析某競品評價取不到；或回收未完 | 該欄「評價：未取得」；「目前 2 份回覆，結論可能變動」 |
| `[ERROR]` | 模型失敗／逾時／預算已達 | 原因＋重試／改用地端重試 |

`COLLECTING`、`PARTIAL`（回收）為推算值，不存。

### 2.3 輸入／輸出

* **輸入**：`Evidence`（`competitor`、`public_post` 的商店評價以 `competitor` 存，見 ADR-011）、`Hypothesis`、人修改的題目、專家填答。
* **輸出**：`GapAnalysis`、`Survey`、`AccessLink`、`Evidence(survey_response)`、統計結果（計算）、`OpenAnswerCluster`、`Decision`（`research_adoption`）。

### 2.4 問卷草擬流程（LangGraph `survey_draft_graph`）

Graph State 只放 ID／版本與計數：`survey_ref`、`hypothesis_refs`、`gap_ref`、`round`、`instruction_ref`。`thread_id` = `run_id`。

```mermaid
flowchart TD
  A[load_inputs 載入假設、缺口分析、證據] --> B[screen 規則預篩：哪些假設已有可用真人證據]
  B --> C[draft 草擬題目與有證據的略過]
  C --> D{check 規則檢查}
  D -->|不過 且 重試未滿| C
  D -->|過| E[write_draft 寫 Survey 草稿新版本]
  D -->|不過 且 重試用盡| X[Failed model_output_invalid]
  E --> F{{review 等人 interrupt}}
  F -->|再草擬 附指示| C2[round+1] --> C
  F -->|完成| G[done 結束圖；發布另由人按]
```

| 節點 | 做什麼 | 輸入→輸出 | 模型／佇列 | 節點層冪等鍵 | 失敗行為 |
| --- | --- | --- | --- | --- | --- |
| load_inputs | 讀假設、`GapAnalysis`、證據清單（過濾撤回） | refs → state | 無 | `run_id`＋load_inputs＋0 | 無假設→不啟動（`409 invalid_state`） |
| screen | 規則找出已有可用真人證據的假設（`human_observation`、`survey_response`；`public_post`、AI 產物不算），**結果只當建議** | → 候選略過名單 | 無 | `run_id`＋screen＋`round` | — |
| draft | 產生題目與 `skipped`（每條引用證據） | → 題目草稿（暫存） | `claude-sonnet-5-5`／依路由 `cloud`／`local_gpu` | `run_id`＋draft＋`round` | `model_output_invalid` 重試上限待確認；雲端不可用→`cloud_model_unavailable` |
| check | 每個假設要嘛出現在題目、要嘛在 `skipped` 且 `skipped` 引用證據；題數≤上限（假設 15）；題型合法；每格引用存在 | → 通過／不過 | 無 | 同 draft | 不過回 draft（重試） |
| write_draft | 寫 `Survey` 草稿版本（`expected_prev_version`） | → `Survey`@v+1 | 無 | `run_id`＋write_draft＋`round` | `stale_version`→重載 |
| review（`interrupt`，`awaiting_kind=human_input`） | 等人：再草擬（附指示）或完成；走 CORE `resume_run`，帶 `resume_payload`＋`expected_prev_version`，不需 `decision_ref`、不產生 Decision（A.12 第 19.7 點） | — | — | — | — |

* **等人的點**：`review`。人在此期間也可直接改題目（改題目是一般的新版本寫入，不經 graph）。「再草擬」用 `round+1` 接續，前一輪的 `Survey` 版本保留；「完成」結束圖。
* **中斷後從哪接著跑**：從 checkpoint 最後完成的節點接續。`draft` 之前被打斷→重跑 `draft`（同冪等鍵不重複寫）；`write_draft` 已寫入→不重寫、直接到 `review`；停在 `review` 的 run 不佔 Worker。
* **缺口分析、開放題分群、統計**不用 graph：單一 Celery 任務（依路由 `cloud`／`local_gpu`），結果寫版本化物件。
* **心跳／通知**：draft 與分群任務定時回報心跳（D2-1），Run 轉 `Failed` 發通知（D2-2）；CORE 尚無對應欄位與能力 → §6.2 #7。

### 2.5 外部填答的授權邊界

外部端點群（`/api/v1/public/survey/{token}…`）：只認權杖（雜湊比對）；**不使用** `X-Demo-User`；不產生使用者帳號；回應只含該問卷版本的題目與填答狀態，**不含**專案名、成員、假設、證據；對無效、不屬於該問卷、他案的權杖一律同一個 404；過期 410 `link_expired`、撤銷 410 `link_revoked`。分開授權的驗證：契約測試以問卷連結呼叫所有一般端點，全部拒絕（FR-SURV-14）。

---

## 3. 功能需求

### 3.1 流程

1. PM 查看競品缺口（可略過），AI 草擬問卷，研究員修改並確認。
2. 研究員發布問卷、加入專家代號、按「寄出問卷」（二次確認）取得連結，**自行複製寄給專家**。
3. 專家用連結填答；答案存成證據，研究員看回收進度。
4. 研究員看統計與開放題分群，從結論回查原文；PM 決定是否採納研究結論，才進入概念書（CNPT）。
5. **人工把關點**：確認題目、發布、寄出、調整分群、採納研究結論。

### 3.2 規則與參數

| 規則／參數 | 值 | 來源或理由 |
| --- | --- | --- |
| 題型 | `scale_5`、`single`、`multi`、`open`；**提議加 `rank`**（排序題，畫面 N5 有平均排名） | AI 規格 F05；設計稿 N5；§6.2 #8 |
| 題數上限 | 15（**假設**，程式截斷） | AI 規格 F05 |
| 「證據充足」判準 | 該假設已有 ≥1 筆可用真人證據（`human_observation`、`survey_response`）；幾筆才算充足：**待確認**；只是建議，人可恢復成題目 | ADR-014 §3.5；使用者決定 a |
| 連結有效期 | 預設 7 天（**假設**，待確認，Q-010） | ADR-014 |
| 權杖 | 隨機、只存雜湊、原權杖只在建立回應出現一次 | A.12 §3 |
| 回覆分級 | `Survey.response_sensitivity`：預設 `unknown`（走地端）；人於發布時可標 `exportable`（人工紀錄）；`survey_response` 的 `sensitivity` 取它。AI 規格 F06 寫「預設 exportable」，與 ADR-014 §3.7「預設未知」不同，本檔取後者並以發布時人工改標銜接 | §6.2 #5 |
| 外部人資料 | 只存代號；不收 Email（寄送在系統外）；保存期限待確認 | ADR-014、Q-010 |
| 引述 | 逐字比對（原文連續子字串） | AI 規格 F05、F06 |
| 統計 | 程式算（分布、百分比、平均排名、人數）；模型不寫數字 | AI 規格 F06 |
| 可用真人證據 | `human_observation`、`survey_response`；不含 `public_post` | 使用者決定 a；A.12 第 19.1 點已定案（0→1 與 1→100 皆適用，§6.2 #2） |
| 階段完成判準（供 GUIDE） | 存在 `Decision`（`decision_type=research_adoption`）；或人明確略過 | 提議 |
| 二次確認 | 寄出問卷、採納研究結論引用 CORE 共用檢查（A.12 第 19.6 點）：請求帶 `confirmation`，缺→422 `confirmation_required`，與重算不符→409 `confirmation_mismatch` | Q-007；A.12 第 19.6 點 |

### 3.3 異常行為

| 情境 | 系統行為 | 狀態 |
| --- | --- | --- |
| 沒有競品資料按缺口分析 | 回 `409 invalid_state` 或空結果＋「可手動新增競品或略過」 | `[EMPTY]` |
| 某競品評價取不到 | 該欄「評價：未取得」，其他照常 | `[PARTIAL]` |
| 沒有任何假設 | 不草擬，導向辯論或手動建立假設 | `[EMPTY]` |
| 題目 0 題或收件人 0 | 寄出被擋：「目前沒有要問的題目」「請至少加入 1 位專家」 | 不變 |
| 連結過期／撤銷 | 外部回 410，頁面顯示「這份問卷已經結束」 | 不變 |
| 同一連結再送 | 同內容重送回原結果（冪等）；不同內容回 `409 already_submitted`；頁面「你已經填過了」 | 不變 |
| 外部送出失敗 | 不寫入；前端保留答案可重送（同 `client_request_id`） | 不變 |
| 雲端不可用 | `cloud_model_unavailable`；人可按「改用地端重試」；不自動改走 | `[ERROR]` |
| 回收未完就看統計 | 顯示「目前 n 份回覆，結論可能變動」 | `[PARTIAL]` |
| 有待複核證言時採納 | 先確認對話框列出待複核數；人確認才寫入 | 不變 |

### 3.4 需求與驗收

> BDD 欄：`17`＝`17-competitor-gap-expert-survey.feature`；`18`＝`18-expert-survey-results.feature`。「缺口」＝沒有對應 Scenario，已登記 §6.2。

| ID | 需求 | 通過條件 | 驗收方式／BDD | 切片 | 狀態 |
| --- | --- | --- | --- | --- | --- |
| **FR-SURV-01** | 整理競品功能矩陣，每格附來源 | 矩陣每個非「待驗證」格 `cited_refs` ≥1；沒有來源者必須為 `unknown`；來源可點回原證據 | 17／整理競品缺口（And 每一項都附來源） | SURV-1 | 未開始 |
| **FR-SURV-02** | 整理商店評價抱怨主題與機會點，各附來源 | 抱怨引述為評價原文連續子字串（逐字比對 100%）；機會點至少引用 1 列矩陣或 1 個抱怨；標「AI 草稿」 | 17／整理競品缺口（Then 列出…抱怨與機會點） | SURV-1 | 未開始 |
| **FR-SURV-03** | 缺口分析資料不足或部分失敗時照常顯示可得部分 | 某競品評價取不到時該欄標「評價：未取得」、狀態 PARTIAL；沒有競品資料時回空結果與導向，不報錯 | 缺口（畫面規格 N4 狀態） | SURV-1 | 未開始 |
| **FR-SURV-04** | AI 草擬問卷：證據充足的假設不出題，每題標出要驗證的假設 | 每個假設要嘛出現在 `questions[].hypothesis_ref`、要嘛在 `skipped` 且 `skipped` 引用可用真人證據（檢查器）；每題 `hypothesis_ref` 非空（手動新增題目除外，可空）；`public_post` 與 AI 產物不算充足證據 | 17／AI 草擬問卷時跳過證據已充足的項目 | SURV-2 | 未開始 |
| **FR-SURV-05** | 研究員可修改、刪除、新增題目，並可把被略過的假設恢復成題目 | 每次儲存寫 `Survey` 新版本；刪題不改前版；恢復略過後該假設出現在 `questions`；題數超過上限被拒 | 缺口（US-017「研究員可修改」無獨立 Scenario） | SURV-3 | 未開始 |
| **FR-SURV-06** | 草擬可循環：人可要求再草擬（附指示）直到滿意，前一輪保留 | 「再草擬」使 `round+1`，前輪 `Survey` 版本仍可查；三輪內每輪都能再要求；結束後不再追加 | 缺口（使用者第二輪「循環修改」；無 Scenario） | SURV-2 | 未開始 |
| **FR-SURV-07** | AI 可提議修改問卷草稿的題目（AI 提議、人確認、存新版本） | `Survey` 為 EditProposal 的合法目標，欄位白名單＝題目文字、選項、題型、必答；`status=published` 的版本不提供提議；套用後版本＋1 且標「AI 建議、{確認人} 確認」 | 缺口（GUIDE feature 12 只涵蓋三種草稿，使用者 b 新增；由 GUIDE 擴充 FR 驗） | SURV-3 | 未開始 |
| **FR-SURV-08** | 由人確認後發布問卷；已發布版本不可改 | 發布寫 `status=published` 新版本，`created_by`＝人（不是 `module:*`）；對已發布版本再改回 `409 invalid_state`，要改須從新草稿；`stale_version` 有擋 | 17／由人確認後寄出免註冊連結並回收答案（Given 研究員已修改並確認問卷） | SURV-3 | 未開始 |
| **FR-SURV-09** | 發布時人可標回覆分級與連結用途說明 | `response_sensitivity`∈{unknown, exportable}（預設 unknown）；改標記人工紀錄；之後回覆的 `sensitivity` 依此 | 缺口（ADR-011／014 銜接，§6.2 #5） | SURV-3 | 未開始 |
| **FR-SURV-10** | 人按「寄出問卷」並二次確認，產生免註冊填答連結；**平台不寄信** | 請求帶 `confirmation`（收件人數、題數、到期日、未驗證數）；缺回 `422 confirmation_required`、與規則重算不符回 `409 confirmation_mismatch`（CORE 共用檢查）；回應每條連結的原權杖只出現一次；系統內無任何寄信呼叫；記錄建立者（人）與時間 | 17／由人確認後寄出免註冊連結並回收答案（When 把免註冊填答連結寄給專家） | SURV-4 | 未開始 |
| **FR-SURV-11** | 連結綁定一份已發布的問卷版本，可到期、可撤銷 | `AccessLink.target_ref` 為 `published` 版本，建立後不可改；`expires_at` 預設 7 天（假設）；撤銷寫 `revoked_at`／`revoked_by`；撤銷後外部回 410 | 缺口（過期、撤銷無 Scenario） | SURV-4 | 未開始 |
| **FR-SURV-12** | 寄出前檢查：0 題、0 收件人、未發布一律擋 | 各回 `422`／`409` 與中文原因；不產生任何連結 | 缺口（畫面 N4 阻擋狀態） | SURV-4 | 未開始 |
| **FR-SURV-13** | 專家用連結填答，答案存入專案並標示對應的問卷版本 | 送出後專案內出現一筆 `Evidence(kind=survey_response)`，`access_link_ref`、`respondent_label`、`answers`、問卷版本（`target_ref`）齊全；`created_by=module:survey` | 17／由人確認後寄出免註冊連結並回收答案（Then 答案存入專案，並標示對應的問卷版本） | SURV-5 | 未開始 |
| **FR-SURV-14** | 填答連結只能填答該份問卷；讀到問卷以外內容次數為 0 | 契約測試：持問卷權杖呼叫每個一般端點與其他問卷的外部端點，全數被拒；外部回應不含專案資料；無效與他案權杖回應相同 | 17／填答連結只能填答該份問卷 | SURV-5 | 未開始 |
| **FR-SURV-15** | 填答防重複送出，同一連結只收一份 | 同 `client_request_id` 重送回原結果；同連結不同內容再送回 `409 already_submitted`；證據只一筆 | 缺口（NFR-02 重複送出；無 Scenario） | SURV-5 | 未開始 |
| **FR-SURV-16** | 填答驗證：必答、選項合法、分數 1–5 | 不合法回 `422 validation_failed`＋`param`；不寫入 | 缺口 | SURV-5 | 未開始 |
| **FR-SURV-17** | 外部人只存代號；回收進度可查；`survey_response` 算可用真人證據，`public_post` 不算 | 不存 Email 與其他個資欄；進度回「已寄出 n、已回 m」；「可用證據」共用函式接受 `survey_response`、拒絕 `public_post`（契約測試）；`sensitivity` 依 FR-SURV-09 | 缺口（Q-010、使用者決定 a） | SURV-5 | 未開始 |
| **FR-SURV-18** | 顯示每題分數分布、排序結果與填答人數，由程式計算 | 量表題各分數人數與百分比、單／複選各選項人數、排序題平均排名；`respondent_count`；與回覆原始資料重算一致；模型輸出不參與 | 18／查看問卷統計 | SURV-6 | 未開始 |
| **FR-SURV-19** | 每個統計結論可回查支撐它的填答與原文 | 每個結論有 `conclusion_id` 與 `response_refs`；回查列出填答（代號、原文）；回查結果的回覆數＝統計所用數 | 18／從統計結論回查填答原文 | SURV-6 | 未開始 |
| **FR-SURV-20** | AI 把開放題答案分群，標「AI 整理」，引述逐字比對 | 單題一次呼叫；`quotes` 為回覆原文連續子字串（100%）；每則回覆最多一群、未分群者列出；人數由程式算 | 18／開放題分群可由研究員調整（When AI 把開放題答案分群、Then 標示為 AI 整理） | SURV-7 | 未開始 |
| **FR-SURV-21** | 模型路由、失敗、人按「改用地端重試」（CORE 通用 `POST /api/v1/runs/{run_id}/retry-onprem`）、心跳與失敗通知；佇列依路由決定（`cloud`／`local_gpu`，ADR-006 §6.1） | 輸入含 `unknown`／`sensitive` 的任務外部呼叫＝0；雲端失敗不自動改走；人按才建新 Run（記錄觸發者）；Run 轉 Failed 發通知事件（引用 CORE 缺口）；長任務有心跳 | 缺口（NFR-01；契約測試） | SURV-1、7 | 未開始 |
| **FR-SURV-22** | 草擬流程中斷後從中斷處接著跑，不重複寫入 | 在 `draft` 後、`review` 前終止 Worker 再恢復：不重複產生 `Survey` 版本；停在 `review` 的 run 重啟後仍可決定 | 缺口（D1-1；整合測試驗） | SURV-2 | 未開始 |
| **FR-SURV-23** | 研究員可合併、拆分、改名開放題分群，存成新版本 | 每次調整寫 `OpenAnswerCluster` 新版本、前版保留；合併後人數＝兩群去重和；`created_by` 為人 | 18／開放題分群可由研究員調整（And 研究員可以合併、拆分或改名分群） | SURV-7 | 未開始 |
| **FR-SURV-24** | 人按「採納研究結論」記錄決定，待複核先確認，至少 1 則真人證據 | 建立 `Decision`（`decision_type=research_adoption`、`outcome=adopted`；決策者、時間、`evidence_ids`、`options_considered` 快照＝{採納，不採納}由本模組經 `computed` 帶入，對齊 FR-CORE-24）；0 則可用真人證據回 `409 no_human_evidence`；`confirmation` 由 CORE 共用檢查（缺→`422 confirmation_required`、不符→`409 confirmation_mismatch`）；`module:*` 不可建立 | 缺口（簡報 N5；§6.2 #4） | SURV-8 | 未開始 |
| **FR-SURV-25** | 引用 CORE：任務層冪等、長任務心跳、失敗通知 | 缺口分析、草擬、分群重送只一份；其餘同 FR-SURV-21 | 缺口（NFR-02） | SURV-1、2、7 | 未開始 |

**US-017 允收條件 → FR**

| 允收條件 | FR |
| --- | --- |
| 整理競品功能矩陣、商店評價抱怨與機會點，各附來源 | FR-SURV-01、02、03 |
| AI 草擬問卷題目，證據充足的不出題，每題標出要驗證的假設 | FR-SURV-04、06、22 |
| 研究員可修改 | FR-SURV-05、07 |
| 由人確認後寄出免註冊填答連結給專家 | FR-SURV-08、09、10、11、12 |
| 回收的答案存入專案；填答連結只能填答該份問卷 | FR-SURV-13、14、15、16 |
| 外部填答者的身分與資料保存待確認（Q-010） | FR-SURV-17；§6.2 #3 |

**US-018 允收條件 → FR**

| 允收條件 | FR |
| --- | --- |
| 每題分數分布、排序結果、開放題分群，並列出填答人數 | FR-SURV-18、20 |
| 開放題分群標示為 AI 整理，研究員可調整 | FR-SURV-20、23 |
| 每個統計結論可回查到對應的填答與原文 | FR-SURV-19 |
| （補）採納研究結論供概念書使用 | FR-SURV-24 |

---

## 4. AI／演算法驗收

> 門檻引用 [AI 規格](../ai/scope-expansion-ai-specs.md) F05、F06 的 demo 門檻；未列者「只記錄，待確認」。

| ID | 指標 | 門檻 | 計算方式 | 切片 |
| --- | --- | --- | --- | --- |
| **AI-SURV-01** | 矩陣非 `unknown` 格有引用比例 | demo：100%（F05） | 有 `cited_refs` 的非 unknown 格數 ÷ 全部非 unknown 格數 | SURV-1 |
| **AI-SURV-02** | 評價引述逐字比對通過率 | demo：100%（F05） | 為原文連續子字串的引述數 ÷ 全部引述數 | SURV-1 |
| **AI-SURV-03** | 假設全數被「問」或「有證據地略過」 | demo：100%（F05） | 滿足的假設數 ÷ 輸入假設數 | SURV-2 |
| **AI-SURV-04** | `skipped` 引用越界（引用非可用真人證據）數 | 只記錄，待確認 | 模型輸出 `skipped` 中引用 `public_post` 或 AI 產物的條數 | SURV-2 |
| **AI-SURV-05** | 開放題引述逐字比對通過率 | demo：100%（F06 同 F03） | 同 AI-SURV-02，分母為開放題引述 | SURV-7 |
| **AI-SURV-06** | 開放題每則回覆最多一群、未分群數如實顯示 | demo：100%（F06 同 F03） | 違反「最多一群」的回覆數＝0；未分群數＝輸入數−已分群數 | SURV-7 |
| **AI-SURV-07** | 分群人數與回覆原始計數一致 | 只記錄，待確認 | 程式重算人數與畫面顯示相符的群數 ÷ 群數 | SURV-7 |

> 統計（FR-SURV-18）由程式計算，不列 AI 指標，以單元測試重算驗證。評估不拿另一個模型輸出當真值；分群品質由人工核對。

---

## 5. 非功能需求

| ID | 維度 | 通過條件 | 切片 |
| --- | --- | --- | --- |
| **NFR-SURV-01** | 外部連結隔離（展開 NFR-01） | 持問卷權杖讀到問卷以外內容的次數＝0；外部端點不接受登入身分；權杖只存雜湊 | SURV-4、5 |
| **NFR-SURV-02** | 資料邊界 | 含 `unknown`／`sensitive` 的輸入（含預設分級的問卷回覆）外送雲端次數＝0 | SURV-1、2、7 |
| **NFR-SURV-03** | 重複送出與續跑（展開 NFR-02） | 填答與草擬重送只一份；重啟後續跑不重複寫入 | SURV-2、5 |
| **NFR-SURV-04** | 長任務可觀測 | 心跳、失敗通知（待 CORE） | SURV-1、2、7 |
| 引用 | NFR-01／02／03 | 見 [CORE](./00-CORE-core-shared-capabilities.md) | — |

---

## 6. 發布與待決

### 6.1 Gate

| Gate | 通過條件 | 對應切片 |
| --- | --- | --- |
| G1 單元 | 矩陣引用檢查、逐字比對、略過規則、統計重算、權杖雜湊與到期（core 的 AccessLink 檢查）、`research_adoption` Decision 條件 | SURV-1～8 |
| G2 整合 | feature 17 四個、feature 18 三個 Scenario 全過；外部端點隔離契約測試；續跑與冪等整合測試；BDD 執行器待確認 | SURV-1～8 |
| G3 AI 驗收 | §4 指標量測並記錄 | SURV-1、2、7 |
| G4 上線準備 | NFR-SURV-01、02 達標；阻擋缺陷 0；§6.2 #1～#6 已決 | 全部 |

### 6.2 阻擋項與待決

| # | 項目 | 類型 | 卡住哪個切片 | 決策者／最晚 |
| --- | --- | --- | --- | --- |
| 1 | 「證據充足」要幾筆、哪些種類（本檔暫以 ≥1 筆可用真人證據當建議）；題數上限 15、連結 7 天為假設 | 待決 | SURV-2、4 | PM、AI科學家 |
| 2 | 可用真人證據＝`human_observation`＋`survey_response`，0→1 與 1→100 皆適用（含 TRIA 的 `Judgment.evidence_ids`、`Issue.evidence_ids`）；`public_post` 不算；AI 人設不計入人數 | 已決（A.12 第 19.1 點，使用者 2026-12-21）；DIRC 門檻由 T99c 對齊 | SURV-5、8 | — |
| 3 | 外部填答者身分、同意、資料保存期限、是否收集 Email（Q-010）；平台只產生連結（c）已決 | 待確認 | G4 | PM、使用者 |
| 4 | BDD 缺口：略過後恢復、修改題目、循環再草擬、連結過期／撤銷／已填、冪等、驗證、續跑、路由與失敗、採納研究結論；是否補進 feature 17、18（T100） | 待決 | 各切片 | T100 |
| 5 | **分級銜接**：AI 規格 F06「問卷回答預設 exportable」vs ADR-014 §3.7「預設未知」；本檔取 `unknown`，由人在發布時可標 `exportable`。另 `competitor`／商店評價（ADR-011 預設 `unknown`）demo 由資料負責人匯入時一次標 `exportable`。資料負責人（demo）＝任一專案成員，可改分級，每次改標寫 AuditRecord（操作者、時間、物件、前後分級，不記內容）（A.12 第 19.2 點） | 已決（PM，A.12 第 19.2 點） | SURV-1、7 | — |
| 6 | `GapAnalysis`、`OpenAnswerCluster` 已列入 A.12 第 19.4 點；`ResearchAdoption` 已併入 `Decision`（A.12 20.2，已決）；`Survey` 名稱照 A.12 第 12 點。本檔欄位（題型 `rank`、`response_sensitivity`、`Survey.status`）若與 A.12 第 12 點不同，以 T101 併入時對照為準 | 名稱已決；欄位待 T101 | 全部 | 架構師 |
| 7 | 心跳（15 秒×3，假設）與失敗通知已由 ADR-006 §6.2 決定，CORE 程式尚無欄位與通知；TaskType `survey_draft`、`gap_analyze`、`survey_cluster` 已列入 A.12 第 19.8 點（`survey_draft_graph` 只是圖名，不是任務種類） | 已決；實作待程式期 | 全部 Run 型 | — |
| 8 | 題型 `rank` 不在 AI 規格 F05 的題型列舉；是否加入，或以「排序統計」代替 | 待決 | SURV-6 | AI科學家、UIUX |
| 9 | 「採納研究結論」＝`Decision`（`research_adoption`），自然列入 CORE-8 決策紀錄清單（已決，A.12 20.2）；「寄出問卷」（發布、建立 `AccessLink`）是 `Survey` 版本與 `AccessLink` 的人工紀錄，不是 Decision，是否也列入決策紀錄清單待 T103（FR-CORE-23 目前只列 Decision） | 採納已決；寄出是否列清單待決 | SURV-4、8 | T103 |
| 10 | 雲端失敗「改用地端重試」：地端 8B 草擬題目與分群能力未實測 | 待確認 | SURV-2、7 | AI科學家 |
| 11 | 外部端點的速率限制與防濫用（demo 不做）；連結外流風險已知 | 記錄 | SURV-5 | — |

---

## 附錄：定稿自檢

- [x] 每條 FR 都有切片和狀態；每個切片都有 DoD、依賴、佇列和 BDD 情境
- [x] 第一個切片是端到端可示範的最薄 happy path
- [x] 「流程跑完」與「目標達成」分開（回收 PARTIAL）
- [x] 沒有來源的數字一律標「假設」或「待確認」
- [x] 每則 US 允收條件都對到 FR（§3.4 對照表）
- [ ] 評估時沒有拿另一個模型的輸出當真值（尚未實測；分群品質由人工核對）
- [x] 人工把關點有需求、有驗收（FR-SURV-05、08、10、23、24）
