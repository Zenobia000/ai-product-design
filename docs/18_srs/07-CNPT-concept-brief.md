# SRS：CNPT 產品概念書

> **模組邊界：提議**（T102；代碼與邊界由架構師 T101 收斂，收斂後本檔改名或合併）。
>
> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿
>
> **用途**：一個功能模組一份。目的是讓模組的**切片**可以被追蹤和推進：每條需求都屬於一個切片，每個切片都有排程、完成條件與狀態。細節放在連結的完整規格或 ADR，本檔只留推進時要看的東西。
>
> **語域**：L2／L3 橋接。業務詞與工程詞並列；欄位名以 [ADR-004 附錄 A.12](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)（提議中）為準，A.12 未列的物件標「提議」。
>
> **T107 對齊（依 A.12 第 20 點）**：①「採納研究結論」是 `Decision`（`decision_type=research_adoption`，A.12 20.2），本檔的「建議先採納」前置改為引用該 Decision（仍是建議、不擋）；②AI 人設「已校準」＝`grounding_refs` 至少 1 筆通過可用證據函式（20.4），與 `PersonaSpotCheck` 無關——相似度報告只用 `PersonaSpotCheck` 彙整，不用來判斷校準；概念書提到 AI 人設時須標已校準／未校準；③`persona_generate` 0→1 與 1→100 共用、以 `purpose` 區分（20.3）；④retry-onprem 冪等鍵加 `route_override`、`retry_of`（20.6）。
>
> **T102b 對齊（依 T99c 定案，ADR-004 A.12 第 19.1～19.8、ADR-006 §6）**：佇列改為 `local_gpu`／`cloud` 兩條（依路由，不依 task_type）；任務種類 `concept_generate`（原 `concept_book`）；二次確認改引用 CORE 共用檢查（422 `confirmation_required`／409 `confirmation_mismatch`）；「改用地端重試」引用 CORE 通用端點 `POST /api/v1/runs/{run_id}/retry-onprem`；`human_review` 屬 `awaiting_kind=human_input`（不產生 Decision）；可用真人證據＝`human_observation`＋`survey_response`（19.1）。
>
> **範圍變更**：範圍擴大 D-005（F07，PRD v0.8 US-019）、D-006（雲端路由）與使用者第二輪決定（2026-12-21：LangGraph、Celery＋Redis、概念書草稿可由 AI 提議修改、雲端失敗改用地端重試）。本檔所有切片都是**新增**，沒有既有 SRS 可沿用。

---

## 0. 文件資訊

| 欄位 | 內容 |
| --- | --- |
| 模組 | CNPT 產品概念書（Product Concept Brief）；程式位置待 T101 收斂（暫定 `modules/cnpt`） |
| 里程碑／週次 | 本輪 demo；週次待排（Q-006） |
| 負責人 | 功能：待 PM 指派（Q-006）／模型：AI科學家（T95 規格、評估） |
| 關聯 | 上游 [CORE](./00-CORE-core-shared-capabilities.md)（Run、模型閘道、版本寫入）；0→1 資料來源（皆可略過）：[KICK](./01-KICK-zero-to-one-kickoff.md)（研究設定）、[PAIN](./07-PAIN-community-pain-points.md)（選定痛點）、[PERS](./07-PERS-persona-debate.md)（待驗證假設、相似度抽查）、[SURV](./07-SURV-gap-survey-results.md)（問卷統計；採納研究結論＝`Decision`（`research_adoption`））、TRIA（真人證據）；下游：[DIRC](./03-DIRC-direction-approval-first-prototype.md)（方向決策，概念書只導向它）、[PROT](./07-PROT-auto-prototype.md)（概念書 MVP 功能清單是原型覆蓋對照的基準）、[GUIDE](./06-GUIDE-ai-guide-stage-rail.md)（階段軌；概念書草稿為可提議修改對象）。完整規格：[API 草案](../06_api/CNPT-api-draft.md)、[AI 規格 F07](../ai/scope-expansion-ai-specs.md)、[畫面規格 N6](../design/zero-to-one-expansion-screens-spec.md) |
| 來源 | PRD v0.8 [§3.2 US-019](../02_project_brief_and_prd.md)、§3.3（F07）、§4.2；BDD [`19-product-concept-brief.feature`](../03_bdd/features/19-product-concept-brief.feature)；[ADR-002](../04_adr/ADR-002-langgraph-workflow-orchestration.md)、[ADR-003](../04_adr/ADR-003-model-routing-and-data-boundary.md)、[ADR-006](../04_adr/ADR-006-async-task-queue.md)、[ADR-015](../04_adr/ADR-015-synthetic-persona-and-debate-contract.md) |
| **切片進度** | 0／6（CNPT-1：未開始） |

---

## 1. 範疇

### 1.1 目的

PM 要做方向決策時，手上有痛點、假設、問卷結果、競品資料，卻沒有一份把它們整成「這個產品是什麼、為誰、憑什麼、哪裡還沒驗證」的文件，也分不清哪些是真人說的、哪些是 AI 猜的。本模組依專案資料產出 **7 段概念書骨架**，每段標出證據來源與尚未驗證的地方，AI 推測的內容明確標示，並附 AI 人設與真人回饋的相似度報告。PM 可以編輯、確認，確認後存成新版本。**概念書是方向決策的依據，不取代方向決策**；方向仍由 PM 到 DIRC 以推進／轉向／補證／停止記錄。

### 1.2 適用範圍（ODD）

| 維度 | 保證範圍 | 已知失效／未驗證 |
| --- | --- | --- |
| 資料來源 | 同一專案內的 KickoffSetup、選定痛點（`PainSelection`）、`Hypothesis`、問卷統計（程式算好的數字）、`Evidence`（已過濾撤回）、`PersonaSpotCheck` | 資料全缺時仍可產出，但每段以 `unverified` 為主（標示，不阻擋）；缺少哪些輸入列在「輸入摘要」 |
| 前置條件 | 專案為 0→1；操作者為專案成員。**建議**先「採納研究結論」（SURV-8，`Decision` `decision_type=research_adoption`，已決 A.12 20.2），但可略過（設計稿：每步可略過） | 設計稿 N6 的空狀態寫「尚未採納研究結論要先採納」，本檔改為建議而非阻擋；使用者 2026-12-21（T107）確認「採納研究結論是建議但不擋」 |
| 模型 | 7 段正文用 `claude-opus-5-5`（雲端，僅輸入分級皆為 `exportable` 時）；含 `sensitive`／`unknown` 輸入時只走地端；**預算待確認** | 地端 8B 寫 7 段概念書**未實測**；demo 機敏分支以錄製回放示範（T95） |
| 規模 | 單案單一專案；一份概念書一次產出 7 段 | 長度與輸入物件數上限待實測（待確認） |
| 數字與日期 | 概念書中的數字只能照抄輸入；MVP 指標的目標值一律「待確認」，除非人已訂 | 設計稿示例的 `{n}%` 都是假設，不入規格 |

### 1.3 不做

* **方向決策**（推進／轉向／補證／停止）：屬 DIRC（US-009）；概念書只提供導向連結。
* **AI 自己把概念書標成已確認**：確認是人的動作（FR-CNPT-09、15）。
* **把 AI 人設或辯論當證據引用**：人物卡等段落引用真人證據；提到 AI 人設時須寫明「AI 人設」（ADR-015）。
* **相似度的模型自評**：相似度報告只彙整人工抽查結果（ADR-015 §3.4），不是模型打分。
* **原型產生**：屬 PROT；本模組只提供 MVP 功能清單（`feature_id`）。
* **簡報或 PRD 匯出格式**：改版 PRD 屬 DLVR；概念書的匯出本輪不立 FR（待確認，§6.2 #8）。

### 1.4 名詞

* **概念書（ConceptBook，提議）**：版本化物件，含 7 個段落、每段的證據參照與未驗證清單；對應業務詞「產品概念書」。
* **段（section）**：`key`∈{`w5h1`、`persona_card`、`value_prop`、`feasibility`、`tradeoffs`、`mvp_scope`、`human_ai`}，順序固定，各恰好一次。
* **未驗證（`unverified`）**：該段內沒有證據支持的主張，每條一句；畫面以「未驗證」標示。
* **AI 推測**：沒有任何 `cited_refs` 支撐的內容；由程式依引用是否為空標記（`ai_inferred`），不採模型自報（T95 §3）。
* **可行性三向**：市場、技術、策略／商業（使用者決定 e），各標 `confident`（有把握）、`risky`（有風險）、`unknown`（還不知道）。
* **相似度報告（`similarity_report`）**：由 `PersonaSpotCheck` 人工抽查結果彙整出的「像：x／n」，**計算結果，不存**。它**不等於**人設「已校準」：已校準＝`SyntheticPersona.grounding_refs` 至少 1 筆通過可用證據函式（A.12 20.4，程式推算不存），`PersonaSpotCheck` 只用於本報告。概念書提到 AI 人設時須標「已校準」或「未校準（沒有真人資料）」。
* **確認**：PM 看過後的人工動作，寫入確認人與時間；確認的版本才可當方向決策的依據連結。
* **node 層冪等鍵**：`run_id`＋節點＋輪次（ADR-004 第 4 層）。

### 1.5 切片追蹤

> 狀態：`未開始`／`進行中`／`已完成`／`延後`／`受阻`。完成＝DoD 示範通過，且列出的 BDD 情境都跑過。
>
> **依賴順序**：CNPT-1 → CNPT-2 → CNPT-3／CNPT-4 可並行 → CNPT-5（失敗處理，可與 CNPT-2 並行）→ CNPT-6（依 GUIDE-3）。每張卡可獨立合併、可示範。

| 切片 | 內容 | 需求 | 依賴 | 佇列 | DoD（可示範的行為） | BDD 情境 | 狀態 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **CNPT-1** | 最薄 happy path：`concept_graph` 逐段產出 7 段，整份檢查通過後寫成 ConceptBook v1 | FR-CNPT-01、17 | CORE（Run、閘道）；輸入皆可略過（用 KICK-1 種子即可） | 依路由：`cloud`（可外送）／`local_gpu`（機敏、未知、改用地端重試）；`task_type=concept_generate` | 用種子專案按「產生概念書」，進度顯示「第 n 段／共 7 段」，完成後讀到 7 段依固定順序的概念書 v1；`origin=ai_draft`；重複按只得到同一個 run | 「產出 7 段概念書骨架」（前半） | 未開始 |
| **CNPT-2** | 證據與未驗證標示；數字與可行性檢查 | FR-CNPT-02、03、04、05、06 | CNPT-1 | 同 CNPT-1（同一個 run 的檢查節點） | 概念書每段有引用或未驗證標示；可行性三面向各有三值之一；無引用的內容標「AI 推測」；人物卡引用 AI 人設時被檢查器擋下；數字不在輸入時整份不合格 | 「產出 7 段概念書骨架」（後半）、「可行性分三個面向標示把握程度」（三列）、「AI 推測的內容與相似度報告」（前半） | 未開始 |
| **CNPT-3** | 相似度報告（人工抽查彙整，真人不足標「無法比對」） | FR-CNPT-07、08 | CNPT-1；PERS-4（抽查紀錄；沒有時顯示無法比對，仍可示範） | 無（同步 API，讀時計算） | 有 5 筆抽查時概念書文末顯示「像 x／n」；沒有抽查時該區顯示「真人不足，無法比對」，不顯示數字 | 「AI 推測的內容與相似度報告」（後半） | 未開始 |
| **CNPT-4** | PM 編輯與確認；人要求某段再產一輪；概念書不自動產生方向決策 | FR-CNPT-09、10、15、16 | CNPT-1 | 再產一輪：同 CNPT-1 的依路由佇列；編輯確認為同步 API（無佇列） | PM 改一段文字並確認：存成 v2、v1 不變、顯示確認人；按「重新產生第 4 段」：新一輪只重跑該段，舊版保留；確認前後方向決策紀錄數不變，畫面有「前往方向決策」導向 | 「概念書經確認存成新版本，方向仍由 PM 另外記錄」 | 未開始 |
| **CNPT-5** | 失敗處理：某段失敗從該段續跑；雲端失敗改用地端重試；心跳與失敗通知 | FR-CNPT-11、12、13 | CNPT-1；CORE 心跳與通知（缺口，§6.2 #3）、CORE 通用 `retry-onprem` | 同 CNPT-1（改用地端重試的新 run 進 `local_gpu`） | 模擬第 4 段失敗：run 為 `ERROR`，已完成 1～3 段不重跑，按重試只從第 4 段接續；模擬雲端不可用：顯示「改用地端重試」，按下才建立新的地端 run，不自動改走 | 缺口（§6.2 #1） | 未開始 |
| **CNPT-6** | AI 可提議修改概念書草稿，人確認後存新版本 | FR-CNPT-14 | GUIDE-3（EditProposal 機制）、CNPT-4 | 無（走 GUIDE 對話，不走本模組佇列） | 在 AI 面板對概念書下指示「把價值主張改成…」，看到差異預覽，概念書仍是原版本；按套用後存成新版本，標「AI 建議、{確認人} 確認」 | 缺口（feature 12／19 皆無，§6.2 #2） | 未開始 |

---

## 2. 系統設計

### 2.1 邏輯元件

| 元件 | 職責 |
| --- | --- |
| 概念書畫面（Web UI，N6 兩層） | 入口卡與對話框內的 7 段；每段來源 chip、未驗證標示、三向可行性、相似度報告；編輯與確認；「前往方向決策」導向（畫面規格 N6） |
| 概念書服務（API，模組化單體內） | 發起 run、讀寫 ConceptBook、算相似度報告、確認；人工動作的伺服端檢查 |
| `concept_graph`（LangGraph，Worker 內） | 逐段產生、整份檢查、寫入、等人審；見 §2.4 |
| 模型閘道（CORE） | 依輸入分級路由；記 `ModelCallRecord`（含完整模型 ID） |
| 檢查器（純函式） | 7 段齊全、引用只出自輸入、數字只出自輸入、人物卡不引用 AI 人設、每段有引用或未驗證 |

### 2.2 狀態

> Run 狀態沿用 CORE（`RUNNING`／`AWAITING_HUMAN`／`DONE`／`PARTIAL`／`ERROR`／`BLOCKED_BUDGET`）。概念書本身的「是否已確認」是推算（有 `confirmed_at` 的最新版），不存。

| 狀態 | 條件 | 讀者看到 |
| --- | --- | --- |
| Run `RUNNING` | 節點進行中，附進度「第 n 段／共 7 段」 | 產生中 |
| Run `AWAITING_HUMAN` | v1 已寫入，等 PM 審（確認、編輯或要求再產某段） | 「概念書 v1 已產生，{n} 處還沒驗證」 |
| Run `ERROR` | 某段失敗或檢查不合格（重試上限後）；已完成段的暫存保留 | 「產生中斷，已完成的段落保留」＋重試／改用人工 |
| Run `PARTIAL` | **不使用**：整份不合格不寫入 ConceptBook（見 FR-CNPT-11）；與設計稿「部分段落移除」不同，§6.2 #4 |
| 概念書已確認（推算） | 最新版有 `confirmed_by`／`confirmed_at` | 「已確認 v{n}（{確認人}，{時間}）」；之後再改產生新版本並失去確認標記 |

### 2.3 輸入／輸出

* **輸入**：`input_refs`（KickoffSetup、PainSelection、Hypothesis、Survey 統計的版本、Evidence、PersonaSpotCheck 的 Ref；若有，`Decision`（`research_adoption`）的 Ref——只當依據連結，不影響是否可產生）；產生時由伺服端依專案蒐集並過濾已撤回證據（ai-03），也可由請求指定。
* **輸出**：`ConceptBook`（版本化）；`sensitivity` 為計算結果（取輸入最嚴，A.12 §10）；7 段各含 `body`（Markdown、`[ev:<ID>@<版本>]` 引用）、`unverified[]`、`cited_refs[]`、`ai_inferred`（計算）；`feasibility{market,tech,strategy}`。

### 2.4 長流程：`concept_graph`（LangGraph）

> 規則：Graph State 只放 ID／版本／計數；`thread_id`＝`run_id`；checkpointer 後端假設 PostgreSQL（ADR-002 待確認）；`interrupt()` 前的程式可能重跑，寫入放 `interrupt()` 之後或有冪等鍵保護（ADR-002）。節點層冪等鍵＝`run_id`＋節點＋輪次。

| 節點 | 做什麼 | 輸入→輸出（只放 ID／版本） | 模型／佇列 | 節點層冪等鍵 | 失敗行為 |
| --- | --- | --- | --- | --- | --- |
| `collect_inputs` | 蒐集輸入、過濾撤回證據、算 `sensitivity`、定路由 | 專案→`input_refs`、`route` | 無（不呼叫模型） | `run:collect_inputs:r` | 無輸入不是錯，標「資料缺」續行 |
| `gen_w5h1`…`gen_human_ai`（7 個節點，固定順序） | 各產一段：`body`、`unverified`、`cited_refs`（enum 限輸入 ID） | `input_refs`＋已完成段的暫存 ID→該段暫存 ID | 依路由：雲端 opus（`cloud`）或地端（`local_gpu`） | `run:gen_<key>:r` | 該段 `model_output_invalid`／`timeout`／雲端不可用→run `ERROR`，**停在該節點** |
| `check_all` | 7 段齊全、引用⊆輸入、數字⊆輸入、人物卡不引用 AI 人設、每段有引用或未驗證 | 7 段暫存 ID→通過／不合格清單 | 純函式（與 run 同佇列） | `run:check_all:r` | 不合格：自動重產不合格的段至上限（**待確認**），仍不合格→`ERROR`，不寫入 |
| `persist` | 寫 `ConceptBook` v(n)，`origin=ai_draft` | 暫存→`ConceptBook` Ref | 無 | `run:persist:r`（寫入層另帶預期前版） | 寫入失敗可重試，不產生第二版 |
| `human_review`（`interrupt()`，`awaiting_kind=human_input`） | 等 PM：確認／手動編輯／要求再產某幾段 | — | — | — | — |
| `regen_sections` | 對指定段進入下一輪（`round+1`），只重跑那幾段 | `keys[]`、舊版 Ref→新暫存 | 同上 | `run:regen_<key>:r+1` | 同 `gen_*` |

**等人的點**：`human_review`，屬 `awaiting_kind=human_input`（A.12 19.7）：「再產第 N 段」以 `resume_run` 帶 `resume_payload`（`{keys[]}`）＋`expected_prev_version` 恢復，不需 `decision_ref`、**不產生 Decision**；「確認概念書」是同步 API 的人工紀錄（二次確認），不是把關決策。**中斷後從哪接著跑**：(a) 重啟或延遲後從最後完成的節點接續，已完成的 `gen_*` 因節點層冪等鍵命中而不重複呼叫模型、不重複計費；(b) `ERROR` 後人按重試，從停住的節點接續（CORE `choose_fallback`＝`retry`；雲端失敗時另有 CORE `retry-onprem`，建新 run）；(c) `human_review` 選「再產第 N 段」→ 走 `regen_sections` → `check_all` → `persist`（新版本）→ 回到 `human_review`，**可循環到滿意**；(d) 選確認或手動編輯屬同步 API，run 轉 `DONE`。人按「確認」前的編輯一律寫新版本，不覆寫。

```mermaid
flowchart TD
  A[collect_inputs] --> G1[gen_w5h1] --> G2[gen_persona_card] --> G3[gen_value_prop] --> G4[gen_feasibility] --> G5[gen_tradeoffs] --> G6[gen_mvp_scope] --> G7[gen_human_ai]
  G7 --> C{check_all}
  C -- 不合格且未達上限 --> R[重產不合格的段 round+1] --> C
  C -- 不合格達上限 --> E([run ERROR：不寫入，可重試／改用人工])
  C -- 通過 --> P[persist：ConceptBook v n]
  P --> H{{human_review interrupt}}
  H -- 要求再產某段 --> RG[regen_sections round+1] --> C
  H -- 確認／手動編輯 --> D([DONE：新版本由人寫入])
  G1 -. 任一 gen 失敗 .-> E
```

### 2.5 佇列、心跳與通知

* `concept_graph` 的佇列**依路由於受理時決定**（ADR-006 §6.1，不依 `task_type`）：輸入全為可外送→`cloud`（同時 4，**假設**）；任一輸入機敏或未知→`local_gpu`（同時 1，**假設**）；人按「改用地端重試」（`route_override=onprem`）→`local_gpu`。任務種類 `concept_generate`（A.12 19.8）。
* 節點執行中定時回報心跳（D2-1，取代固定 300 秒；ADR-006 §6.2 的心跳 15 秒×3、重排上限 3 次為使用者已接受的**假設**）；超過容忍時間判卡住，沿用既有 `recover_stalled` 的後繼規則轉 `ERROR`。
* run 轉 `ERROR` 時由 CORE 通知能力發事件給發起人（D2-2，通道待確認）。CORE 目前沒有心跳欄位與通知能力，登記為缺口（§6.2 #3）。

### 2.6 階段完成判準（供 GUIDE 引用，建議）

「概念書」階段完成＝專案存在 `confirmed_at` 非空的最新版 ConceptBook。「還沒驗證 n 處」不影響完成。

---

## 3. 功能需求

### 3.1 流程

1. PM 在「概念書」頁按「產生概念書」→ 系統受理並回傳 run（同輸入重複按回傳同一個 run）。
2. `concept_graph` 逐段產生 → 整份檢查 → 寫成 ConceptBook v1（`origin=ai_draft`）→ run `AWAITING_HUMAN`。
3. **人工把關點**：PM 看每段證據與未驗證處；可改文字、要求某段重產、或確認。確認時二次確認（列出依據與還沒驗證的事），記錄者是按的人。
4. 確認後存成新版本；PM 要記錄方向時由導向連結到 DIRC。

### 3.2 規則與參數

| 規則／參數 | 值 | 來源或理由 |
| --- | --- | --- |
| 段落與順序 | w5h1、persona_card、value_prop、feasibility、tradeoffs、mvp_scope、human_ai；各恰好一次 | PRD US-019；T95 F07 |
| 每段必備 | 至少一個引用或至少一條 `unverified`，兩者皆無視為不合格 | T95 F07 |
| 可行性面向與值 | 市場／技術／策略與商業 × `confident`／`risky`／`unknown` | PRD US-019；使用者決定 e |
| 引用格式 | `[ev:<ID>@<版本>]`；只接受輸入中出現過的 ID | T95 §3 |
| 數字 | 只能來自輸入；MVP 指標名稱可由模型提出，目標值一律「待確認」除非輸入有人訂的值 | T95 F07 |
| 相似度報告 | 彙整 `PersonaSpotCheck`（像 x／n，n 一起顯示）；無抽查＝無法比對；不設通過值 | T95 F04；ADR-015 §3.4 |
| 路由與佇列 | 取輸入最嚴分級；`exportable` 才可走雲端（`cloud` 佇列）；機敏／未知走地端（`local_gpu`）；失敗不自動改走；分級改標由任一專案成員（demo 資料負責人）執行並寫人工紀錄（A.12 19.2） | ADR-003；D-006；ADR-006 §6.1 |
| 模型 | `claude-opus-5-5`；預算待確認 | 使用者第二輪決定 |
| 自動重產上限、檢查未過的重試次數 | 待確認 | T95 未定 |

### 3.3 異常行為

| 情境 | 系統行為 | 狀態 |
| --- | --- | --- |
| 某段 `model_output_invalid`／逾時 | run 停在該節點；已完成段的暫存保留；可重試或改走人工 | `ERROR` |
| `check_all` 重產仍不合格 | 不寫 ConceptBook；列出不合格的規則與段；可重試、改走人工 | `ERROR` |
| 雲端不可用（`cloud_model_unavailable`） | 顯示「AI 暫時無法使用」＋「改用地端重試」（人按，呼叫 CORE `POST /runs/{run_id}/retry-onprem`）；不自動改走地端 | `ERROR` |
| 地端不可用 | `local_model_unavailable`；重試或人工；不改走雲端 | `ERROR` |
| 預算用完 | `budget_exceeded`；人工編輯與確認照常（可手動寫一份概念書） | `BLOCKED_BUDGET` |
| 對舊版確認 | `stale_version`；不寫入 | — |
| 確認缺二次確認欄位 | CORE 共用檢查：422 `confirmation_required`；與伺服端重算不符 409 `confirmation_mismatch`；不寫入 | — |
| 他案成員 | 404 `not_found` | — |

### 3.4 需求與驗收

> BDD 欄以 `.feature` 檔名＋Scenario 標題引用。「19 feature」＝[`19-product-concept-brief.feature`](../03_bdd/features/19-product-concept-brief.feature)（四個 Scenario，含一個 Outline）。

| ID | 需求 | 通過條件 | 驗收方式／BDD | 切片 | 狀態 |
| --- | --- | --- | --- | --- | --- |
| **FR-CNPT-01** | 依專案資料產出 7 段概念書，順序固定 | 受理後 run 完成，ConceptBook v1 恰有 7 個 `key`、各一次、順序為 w5h1→persona_card→value_prop→feasibility→tradeoffs→mvp_scope→human_ai；`origin=ai_draft` | 19 feature／產出 7 段概念書骨架（Then「依序包含…」） | CNPT-1 | 未開始 |
| **FR-CNPT-02** | 每段標出證據來源與尚未驗證的地方 | 每段 `cited_refs` 非空或 `unverified` 非空（至少其一）；兩者皆空的概念書整份不合格、不寫入 | 19 feature／產出 7 段概念書骨架（And「每段標出證據來源…」） | CNPT-2 | 未開始 |
| **FR-CNPT-03** | 可行性分市場、技術、策略／商業三面向，各標有把握、有風險、還不知道其中之一 | `feasibility.market`、`.tech`、`.strategy` 各為 `confident`／`risky`／`unknown`，缺一或其他值整份不合格；每面向附判斷與依據 | 19 feature／可行性分三個面向標示把握程度（三列 Examples） | CNPT-2 | 未開始 |
| **FR-CNPT-04** | AI 推測的內容標「AI 推測」 | 沒有任何 `cited_refs` 的段落或欄位 `ai_inferred=true`（程式依引用是否為空填，非模型自報）；畫面以標籤顯示；整份概念書標 AI 草稿直到人確認 | 19 feature／AI 推測的內容與相似度報告（Then「AI 推測的內容標示為『AI 推測』」） | CNPT-2 | 未開始 |
| **FR-CNPT-05** | 概念書中的數字只來自輸入；MVP 指標目標值未經人訂寫「待確認」 | 檢查器逐一比對正文數字，不在輸入者整份不合格；`mvp_scope` 的指標目標值在輸入無人訂值時為「待確認」 | 缺口（BDD 無此情境，§6.2 #1；以單元測試驗） | CNPT-2 | 未開始 |
| **FR-CNPT-06** | 人物卡引用真人證據，不得引用 AI 人設或辯論當證據；提到 AI 人設須明寫「AI 人設」 | `cited_refs` 只接受 `ref<Evidence>`（經 core「可用證據」共用函式：`human_observation`＋`survey_response`，0→1 與 1→100 皆適用，A.12 19.1；不含 `public_post`；AI 人設不計入人數）；`SyntheticPersona`／`DebateSession` 的 Ref 放進 `cited_refs` 被拒；`public_post` 只能出現在 `unverified` 的支持說明或「社群」來源 chip，不當真人證據 | 缺口（§6.2 #1；契約測試） | CNPT-2 | 未開始 |
| **FR-CNPT-07** | 概念書附 AI 人設與真人回饋的相似度報告 | 概念書讀取時附 `similarity_report`：依 `PersonaSpotCheck` 列出「題目｜AI 人設 n／m｜真人 n／m｜結果」；摘要「像 x／n」並顯示 n；不由模型自評 | 19 feature／AI 推測的內容與相似度報告（And「概念書附…相似度報告」） | CNPT-3 | 未開始 |
| **FR-CNPT-08** | 相似度為計算結果；真人不足時標「無法比對」 | 沒有 `PersonaSpotCheck` 或真人資料不足的列顯示「真人不足，無法比對」，不顯示數字；`similarity_report` 不被儲存（刪掉抽查紀錄後重新讀取結果隨之改變） | 缺口（§6.2 #1） | CNPT-3 | 未開始 |
| **FR-CNPT-09**（人工把關） | PM 可編輯概念書，確認後存成新版本，前版保留 | 編輯寫新版本（`expected_prev_version`）；確認版本帶 `confirmed_by`、`confirmed_at`（系統欄位，不收請求自帶值）；前一版內容不變；`list_versions` 可查各版修改者與時間 | 19 feature／概念書經確認存成新版本，方向仍由 PM 另外記錄（Then「概念書存成新版本」） | CNPT-4 | 未開始 |
| **FR-CNPT-10** | 概念書不自動產生方向決策；只導向 DIRC | 確認概念書前後專案的 Decision 紀錄數相同；`module:cnpt` 沒有建立 Decision 的路徑；回應附導向 DIRC 方向決策頁的連結 | 19 feature／概念書經確認存成新版本，方向仍由 PM 另外記錄（And「專案的方向決策不會因此自動產生」） | CNPT-4 | 未開始 |
| **FR-CNPT-11** | 長流程失敗時從失敗處續跑；整份不合格不顯示半成品 | 某段失敗：run `ERROR`，重試只重跑該段與其後，已完成段不再呼叫模型（`ModelCallRecord` 數不增）；`check_all` 不過：沒有 ConceptBook 版本被寫入；服務重啟後可由 checkpoint 續跑 | 缺口（§6.2 #1；整合測試） | CNPT-5 | 未開始 |
| **FR-CNPT-12** | 資料分級與路由；雲端失敗時由人按「改用地端重試」 | 輸入含 `sensitive`／`unknown` 時外送呼叫數為 0（run 進 `local_gpu`）；`cloud_model_unavailable` 不自動改走地端；人按「改用地端重試」才呼叫 CORE `POST /runs/{run_id}/retry-onprem` 建立新 run（`route_override=onprem`，`created_by`＝操作者，進 `local_gpu`），其餘端點不另設重試路徑；地端能力不足時顯示原因 | 缺口（§6.2 #1；沿用 NFR-01 契約測試） | CNPT-5 | 未開始 |
| **FR-CNPT-13** | 長任務回報心跳，失敗時主動通知發起人 | 任務執行中 `last_heartbeat_at` 持續更新；停止回報超過容忍時間被判卡住並轉 `ERROR`；`ERROR` 時發出一則給發起人的通知事件（引用 CORE 缺口） | 缺口（§6.2 #3；依賴 CORE 通知與心跳） | CNPT-5 | 未開始 |
| **FR-CNPT-14** | AI 可提議修改概念書草稿，人確認後才存成新版本 | `EditProposal` 的目標種類可為 `concept_book`，只限 `sections[].body`、`sections[].unverified`；產生建議時概念書版本數不變；套用後新版本記 `source_proposal_ref`、`created_by` 為按套用的人；`cited_refs`、`feasibility` 判斷值、系統欄位不提供修改建議（人手動改） | 缺口（feature 12／19 皆無；§6.2 #2） | CNPT-6 | 未開始 |
| **FR-CNPT-15**（人工把關） | 確認概念書要二次確認，記錄者是按的人 | 確認請求引用 CORE 共用二次確認檢查（A.12 19.6）：缺 `confirmation`（`acknowledged`、`shown_evidence_refs`、`unverified_count`）回 422 `confirmation_required`，與伺服端以規則重算的依據／未驗證數不符回 409 `confirmation_mismatch`；從 AI 面板按鈕觸發與從畫面觸發走同一個端點；`module:*` 不能確認 | 缺口（Q-007 的 BDD 尚未補，§6.2 #5） | CNPT-4 | 未開始 |
| **FR-CNPT-16** | PM 可要求某幾段重新產生，循環到滿意 | `human_review`（`awaiting_kind=human_input`）選「再產第 N 段」→ `resume_run` 帶 `resume_payload`＋`expected_prev_version`（不需 `decision_ref`、不產生 Decision）→ 只重跑指定段（`round+1`），結果寫新版本；舊版保留；重送同一 payload 不重複呼叫模型（節點層冪等鍵） | 缺口（§6.2 #1） | CNPT-4 | 未開始 |

### 3.5 US-019 允收條件 → FR 對照

| US-019 允收條件（逐句） | FR |
| --- | --- |
| 系統依專案資料產出 7 段概念書骨架：5W1H、人物卡、價值主張、可行性、取捨、MVP 範圍與指標、人機協作 | FR-CNPT-01 |
| 可行性（市場、技術、策略／商業三個面向，各標有把握、有風險或還不知道） | FR-CNPT-03 |
| 每段標出證據來源與尚未驗證的地方 | FR-CNPT-02、05、06 |
| AI 推測的內容標「AI 推測」 | FR-CNPT-04 |
| 附 AI 人設與真人回饋的相似度報告 | FR-CNPT-07、08 |
| PM 可編輯，確認後存成新版本 | FR-CNPT-09、15、16（AI 提議修改：FR-CNPT-14，使用者決定 b） |
| 概念書不取代方向決策，方向仍依 US-009 由 PM 記錄 | FR-CNPT-10 |
| （第二輪決定／共通）失敗續跑、路由、心跳通知 | FR-CNPT-11、12、13 |

---

## 4. AI／演算法驗收

> 門檻引用 [AI 規格 F07](../ai/scope-expansion-ai-specs.md) 的 demo 門檻；本輪沒有任何一項實測過，production 門檻待確認。人工核對依 [人工核對流程](../ai/human-review-procedure.md) C1～C8。

| ID | 指標 | 門檻 | 計算方式 | 切片 |
| --- | --- | --- | --- | --- |
| **AI-CNPT-01** | 段落齊全率 | demo：7 段齊全（100%） | 通過檢查的概念書數 ÷ 產出的概念書數；分母為受理的 run 數 | CNPT-1 |
| **AI-CNPT-02** | 引用越界率 | demo：引用全部在輸入中（越界 0） | 模型原始輸出中不在輸入的引用 Ref 數 ÷ 全部引用數（伺服端剔除前） | CNPT-2 |
| **AI-CNPT-03** | 數字出處率 | demo：100% 出現在輸入 | 正文中的數字個數中，出現在輸入的個數 ÷ 全部數字個數 | CNPT-2 |
| **AI-CNPT-04** | 每段有引用或未驗證標示 | demo：每段皆有（100%） | 有引用或未驗證的段數 ÷ 全部段數 | CNPT-2 |
| **AI-CNPT-05** | 數字句與因果句人工核對 | 100% 核對（人工，C1～C8）；通過率門檻 production 待確認 | 人工標註抽查句，錯誤句數 ÷ 抽查句數 | CNPT-2 |
| **AI-CNPT-06** | 雲端與地端生成時間、逾時率 | 只記錄；逾時值待確認 | 同一批種子輸入的每次 run 耗時與逾時比例 | CNPT-1 |

> 相似度報告是人工彙整的計算結果（FR-CNPT-07），不列為 AI 指標。檢查器與路由是結構保證，以單元／契約測試驗。

---

## 5. 非功能需求

| ID | 維度 | 通過條件 | 切片 |
| --- | --- | --- | --- |
| **NFR-CNPT-01** | 地端邊界（展開 NFR-01） | 驗收期間概念書 run 的外送呼叫中，含 `sensitive`／`unknown` 輸入者＝0；雲端失敗後自動改走地端的次數＝0 | CNPT-1、CNPT-5 |
| 引用 | NFR-01 專案隔離 | 見 [CORE](./00-CORE-core-shared-capabilities.md)：他案成員讀不到概念書、不能確認 | — |
| 引用 | NFR-02 研究紀錄一致性 | 見 CORE：重複產生只得同一 run；確認版本可查確認者、時間、版本；舊版不變 | CNPT-1、CNPT-4 |
| 引用 | NFR-03 可用性與成本 | 見 CORE：模型工作顯示進度與逾時原因；記錄用量；預算達上限停止 AI，人工編輯照常。一般讀取 P95 2 秒（待確認）不適用於產生耗時 | — |

---

## 6. 發布與待決

### 6.1 Gate

| Gate | 通過條件 | 對應切片 |
| --- | --- | --- |
| G1 單元 | 檢查器（7 段齊全、引用⊆輸入、數字⊆輸入、人物卡不引用 AI 人設、每段引用或未驗證）、`ai_inferred` 計算、相似度彙整、確認欄位為系統欄位的單元測試通過 | CNPT-1～4 |
| G2 整合 | 19 feature 四個 Scenario 通過；缺口項（FR-CNPT-05、06、08、11～16）的契約／整合測試通過；續跑測試（失敗段續跑、重啟續跑）通過 | CNPT-1～6 |
| G3 AI 驗收 | §4 指標已量測並記錄基線 | CNPT-1、2 |
| G4 上線準備 | NFR-CNPT-01 達標；阻擋缺陷 0；§6.2 #3、#4 已決 | CNPT-5 |

### 6.2 阻擋項與待決

| # | 項目 | 類型 | 卡住哪個切片 | 決策者／最晚 |
| --- | --- | --- | --- | --- |
| 1 | BDD 缺口：數字出處、人物卡不引用 AI 人設、相似度無法比對、失敗續跑、路由與改用地端重試、再產某段，19 feature 皆無 Scenario（本檔未改 .feature） | 待決（T100） | CNPT-2、3、5 | SA、T100 |
| 2 | AI 提議修改概念書（使用者決定 b）：feature 12／19 沒有情境；ADR-010 §6.3 已把可修改對象擴為五種（含未審核的 `ConceptBook`）；仍缺 BDD 情境 | 已決（ADR-010 §6.3）；BDD 待 T100b | CNPT-6 | T100b |
| 3 | CORE 沒有任務心跳欄位與失敗主動通知能力（D2-1、D2-2）；「卡住判斷」由固定 300 秒改為心跳的容忍時間、通知通道皆待確認 | 阻擋（CORE 變更） | CNPT-5 | 架構師、技術負責人 |
| 4 | 「整份不合格不顯示半成品」（T95 F07）與設計稿 N6「某段不合格時標出並移除該段」衝突；本檔採 T95，進度畫面可顯示已完成段為「產生中」暫存；暫存存在哪（run 範圍的節點產物，非版本化物件）A.12 未定 | 待決 | CNPT-1、5 | 架構師、UIUX |
| 5 | 二次確認已定為 CORE 共用檢查（A.12 19.6）；仍缺 BDD 情境（Q-007） | 已決（機制）；BDD 待 T100b | CNPT-4 | T100b |
| 6 | 前置條件：設計稿 N6 寫「先採納研究結論」，本檔改為建議不擋 | 已決（使用者 2026-12-21 T107） | CNPT-1 | — |
| 7 | `ConceptBook` 名稱與欄位以 A.12 第 13 點為準（`concept_generate` 是任務種類，不是物件名，19.4）；本檔的 `feasibility`、`similarity_report`（計算）、`confirmed_by`／`confirmed_at`（`computed`）若與第 13 點有差異，T101 收斂時對齊；`origin` 在人編輯後的語意仍待決 | 待決（T101） | CNPT-1 | 架構師 |
| 8 | 概念書匯出格式（本輪未立 FR） | 待決 | — | PM |
| 9 | 自動重產上限、輸入物件數與長度上限、逾時秒數、預算（opus）、地端 8B 能否產 7 段 | 待確認（T95 未實測） | CNPT-1、5 | AI科學家、PM |
| 10 | `survey_response` 計入可用真人證據：已由 A.12 19.1 定案（0→1、1→100 皆適用），本檔 FR-CNPT-06 照此寫 | 已決（A.12 19.1） | CNPT-2 | — |
| 11 | 具名負責人、週次（Q-006） | 待決 | 全部 | PM |

---

## 附錄：定稿自檢

- [x] 每條 FR 都有切片和狀態；每個切片都有 DoD、依賴、佇列和 BDD 情境（缺口已登記 §6.2 #1、#2）
- [x] 第一個切片是端到端可示範的 happy path（CNPT-1）
- [x] 「流程跑完」和「目標達成」分成不同狀態（run `DONE`／`ERROR` 與概念書「已確認」推算狀態）
- [x] 計數單位用原始識別碼（FR-CNPT-NN、切片 CNPT-N、段以 `key` 計）
- [x] 沒有來源的數字一律寫「待確認」或「假設」
- [ ] 評估時沒有拿另一個模型的輸出當真值（評估集尚未建立，待 AI科學家；人工核對為真值）
- [x] 參數都有值或待決 ID
- [x] 人工把關點有需求、有驗收（FR-CNPT-09、15）
