# CNPT 產品概念書端點草案（CNPT-1～6）

> **模組邊界：提議**（T102；代碼與邊界由架構師 T101 收斂）。
>
> **版本:** v0.1 草稿 | **任務:** T102（工程開發1）| **語域:** L3（工程）
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) A.1 共同信封、A.12（含第 12、13 點 `ConceptBook` 與第 19 點）；`ConceptBook` 名稱以 A.12 為準，本檔欄位細節為提議，差異於 §6 列出。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)。權限（§2.1）、版本寫入（§3.3）、冪等（§3.0）、`create_run`（§3.1）、`resume_run`（§3.7）、`choose_fallback`（§3.8）、錯誤（§4）引用它，本檔不重寫。
> * 需求：[07-CNPT SRS](../18_srs/07-CNPT-concept-brief.md)、[feature 19](../03_bdd/features/19-product-concept-brief.feature)、[畫面規格 N6](../design/zero-to-one-expansion-screens-spec.md)、[AI 規格 F07](../ai/scope-expansion-ai-specs.md)。格式比照 [KICK-api-draft](./KICK-api-draft.md)。
>
> **T107 對齊（依 A.12 第 20 點）**：採納研究結論＝`Decision`（`research_adoption`，20.2），`input_refs` 可帶它但只作依據連結、不擋產生；AI 人設「已校準」＝`grounding_refs` 含 ≥1 筆可用證據（20.4），與 `PersonaSpotCheck` 無關，`similarity_report` 只由 `PersonaSpotCheck` 彙整；retry-onprem 冪等鍵加 `route_override`、`retry_of`（20.6），§3 與 §6 #6 已更新。
>
> **T102b 對齊（依 T99c 定案，ADR-004 A.12 第 19.1～19.8）**：`concept_generate` 照 19.8；二次確認引用 CORE 共用檢查（19.6）；改用地端重試引用 CORE 通用 `retry-onprem`（19.7）；`resume_run` 帶 `resume_payload`，再產某段屬 `awaiting_kind=human_input`；佇列依路由（`local_gpu`／`cloud`，ADR-006 §6.1）；可用真人證據＝`human_observation`＋`survey_response`（19.1）。
>
> **狀態**：只有草案，無程式。路徑與狀態碼是 CNPT 的提議。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| C1 | 專案隔離：非成員一律 404 `not_found`（與不存在相同）；demo 不分角色 | 已決（沿用 CORE） |
| C2 | `ConceptBook` 版本化、不可變；改動寫 `version+1`；寫入用 `expected_prev_version`，前版不是最新回 `stale_version` | 已決（A.1） |
| C3 | 產生概念書是 Run（`task_type=concept_generate`，A.12 19.8；佇列依路由：機敏或未知→`local_gpu`，可外送→`cloud`，ADR-006 §6.1）；任務層冪等鍵＝`project_id`＋`task_type`＋排序後 `input_refs` 雜湊，重複送出回傳原 run（`reused=true`）；不需 `Idempotency-Key`。節點層鍵＝`run_id`＋節點＋輪次 | 已決（A.12、ADR-004、19.8） |
| C4 | `ConceptBook` v1 由 `module:cnpt` 寫入、`origin=ai_draft`；人編輯或確認寫入新版本、`created_by` 為人 | 提議 |
| C5 | `confirmed_by`、`confirmed_at` 是**系統欄位**（`computed=`），不接受請求自帶；`module:*` 不能確認 | 已決（A.1、本模組規則） |
| C6 | `similarity_report` 是**計算結果**（讀時由 `PersonaSpotCheck` 彙整），不存；`ai_inferred` 由程式依 `cited_refs` 是否為空計算 | 已決（A.12、T95） |
| C7 | `cited_refs` 只收 `ref<Evidence>` 且經「可用證據」共用函式（`human_observation`、`survey_response`，0→1 與 1→100 皆適用，A.12 19.1；**不含** `public_post`；AI 人設不計入人數）；`SyntheticPersona`、`DebateSession`、`SyntheticTestRun` 等 Ref 放進去回 422 `reference_type_invalid`（沿用 CORE 的引用類型錯誤；碼名待 T101 對照 CORE §4.2，該表目前列 `reference_not_found`） | 已決（A.12 19.1）；錯誤碼名待確認 |
| C8 | 二次確認（Q-007）：**引用 CORE 共用檢查**（A.12 19.6）。確認端點請求必帶 `confirmation:{acknowledged:true, shown_evidence_refs:[Ref], unverified_count:int}`；缺或 `acknowledged`≠true → 422 `confirmation_required`；與伺服端依目前資料重算的結果不符 → 409 `confirmation_mismatch`。本模組只提供「依據與未驗證數」的規則函式（`GET` 回 `confirm_summary`）給 CORE 檢查呼叫；`confirmation` 不存成獨立欄位 | 已決（A.12 19.6） |
| C9 | 路由：`sensitivity` 取輸入最嚴；`exportable` 才可走雲端；失敗不自動改走。人按「改用地端重試」＝呼叫 CORE 通用 `POST /api/v1/runs/{run_id}/retry-onprem`（A.12 19.7；僅 `error_code=cloud_model_unavailable` 的 ERROR run，否則 409 `invalid_state`），建立新 run（`route_override=onprem`、`created_by`＝操作者、進 `local_gpu`）；本模組不另設重試路徑 | 已決（使用者 d、ADR-003） |
| C10 | `module:cnpt` 沒有建立 Decision、Judgment 的路徑；概念書回應只附導向 DIRC 的 `next.route` | 已決（US-019） |
| C11 | 暫存的段落（`concept_graph` 節點產物，run 範圍，非版本化、不可被任何欄位引用）：A.12 未定存放，提議以 run 產物參照存放 | 提議（SRS §6.2 #4） |

路徑前綴：`/api/v1`。型別化請求／回應模型（`extra=forbid`）：`ConceptRunRequest`、`ConceptBookOut`、`ConceptEditRequest`、`ConceptConfirmRequest`；多給系統欄位回 422。

---

## 2. 物件形狀

### 2.1 ConceptBook（提議；A.1 共同信封＋下列欄位）

| 欄位 | 型別 | 必填 | 寫入 |
| --- | --- | --- | --- |
| 共同信封 | `id`、`version`、`project_id`、`created_by`、`created_at`、`sensitivity`（計算）、`review_flag` | 是 | 系統 |
| `origin` | enum{`ai_draft`,`human`} | 是 | v1＝`ai_draft`；人寫的新版本＝`human`（**提議**，各段另有 `edited_by_human`） |
| `run_id` | id | v1 必填 | 系統 |
| `source_refs` | list<ref>（產生時的輸入，構成任務層 `input_refs`） | 是 | 一般欄位 |
| `sections` | list<Section>（7 個，順序固定） | 是 | 一般欄位（人可改 `body`、`unverified`） |
| `confirmed_by`、`confirmed_at` | id、ts | 否 | **系統欄位** |
| `based_on_version` | int（人編輯時指向被編輯的版本） | 條件 | 系統 |
| `source_proposal_ref` | ref<EditProposal> | 條件：由 AI 建議套用 | 系統（GUIDE 套用路徑） |

**Section**：`key`∈{`w5h1`,`persona_card`,`value_prop`,`feasibility`,`tradeoffs`,`mvp_scope`,`human_ai`}；`body`（Markdown，含 `[ev:<ID>@<版本>]`）；`unverified`（list<text>）；`cited_refs`（list<ref<Evidence>>）；`ai_inferred`（bool，**計算**）；`edited_by_human`（bool，系統：人改過 `body` 即真）；僅 `feasibility`：`feasibility{market,tech,strategy}`＝`{level:confident|risky|unknown, basis:text, cited_refs}`；僅 `mvp_scope`：`features[{feature_id,name}]`（供 PROT 覆蓋對照，`feature_id` 穩定不變）、`metrics[{name, target:text}]`（`target` 未經人訂＝`"待確認"`）。

### 2.2 讀取時計算（不存）

* `similarity_report`：`{items:[{question, ai:{n,m}, human:{n,m}|null, result:"相近"|"不像・AI高估"|"不像・AI低估"|"無法比對"}], summary:{like:x, n:n}|null}`；沒有抽查或真人不足＝`summary:null`、該列 `無法比對`。來源 `PersonaSpotCheck`（[PERS](../18_srs/07-PERS-persona-debate.md)）；**與人設已校準無關**（已校準＝`grounding_refs` 含 ≥1 筆可用證據，程式推算，A.12 20.4）。概念書文字提到 AI 人設時標已校準／未校準（沒有真人資料）。
* `confirm_summary`：`{shown_evidence_refs:[Ref], unverified_count:int}`，規則算。
* `unverified_total`：各段 `unverified` 條數加總。

---

## 3. 端點

### 3.1 受理產生（建立 run）

`POST /api/v1/projects/{pid}/concept/runs` → `202`（新）或 `200`（`reused=true`）

請求 `ConceptRunRequest`：`input_refs`（選填；省略由伺服端蒐集本專案可用輸入並過濾已撤回證據）。**不接受** `route_override`（改用地端重試走 CORE `POST /runs/{run_id}/retry-onprem`）。

回應：`{run_id, task_type:"concept_generate", status, progress, sensitivity, route, reused}`。錯誤：404 `not_found`；422 `validation_failed`；`input_refs` 含他案物件 → 404；預算用完 → run 為 `BLOCKED_BUDGET`（同 CORE）。

冪等：任務層（C3）。`retry-onprem` 建的新 run 與原 run 的鍵由 `route_override` 與 `retry_of` 區分（A.12 20.6：`hash(project_id, task_type, sorted input_refs, route_override, retry_of)`）；連按同一個重試回傳同一個新 run。

### 3.2 查 run 與進度

沿用 CORE：`GET /api/v1/runs/{run_id}`（`status`、`progress`＝「第 n 段／共 7 段」、`available_actions`、`error_code`）。失敗重試／改走人工用 `POST /api/v1/runs/{run_id}/fallback`（CORE §3.8）；雲端失敗改用地端用 CORE `POST /api/v1/runs/{run_id}/retry-onprem`。

### 3.3 讀取概念書

* `GET /api/v1/projects/{pid}/concept-books` → 最新版清單（通常一份）；`?latest=true`。
* `GET /api/v1/projects/{pid}/concept-books/{id}[?version=n]` → `ConceptBookOut`：物件＋`similarity_report`＋`confirm_summary`＋`unverified_total`＋`next:{route:"/projects/{pid}/decision#decide-area", label:"前往方向決策"}`；`confirmed`（推算：此版有 `confirmed_at`）。
* `GET /api/v1/projects/{pid}/concept-books/{id}/versions` → 新到舊（CORE `list_versions`）：`version`、`created_by`、`created_at`、`origin`、`confirmed_at`。
* 暫存進度（產生中、尚未成版）：`GET /api/v1/runs/{run_id}/artifacts` → `{sections_done:[key], sections_total:7}`，只回 key 與完成狀態，不回正文（半成品不顯示，SRS FR-CNPT-11）。

### 3.4 編輯（寫新版本）

`POST /api/v1/projects/{pid}/concept-books/{id}/versions`，標頭 `Idempotency-Key`（寫入層另帶預期前版）

請求 `ConceptEditRequest`：`expected_prev_version`、`sections:[{key, body?, unverified?, feasibility?, features?, metrics?}]`（只列要改的段）。**不接受** `cited_refs` 以外的系統欄位、`confirmed_*`、`ai_inferred`。

規則：改 `body` 時 `cited_refs` 由伺服端依 `[ev:…]` 重新解析並檢查（C7）；改動後新版**沒有確認標記**（要重新確認）。回應 `201` `ConceptBookOut`。錯誤：`stale_version`（409）、`validation_failed`、422 `reference_type_invalid`、404。

### 3.5 確認（人工把關，二次確認）

`POST /api/v1/projects/{pid}/concept-books/{id}/confirm`，標頭 `Idempotency-Key`

請求 `ConceptConfirmRequest`：`expected_prev_version`、`confirmation`（C8）。

規則：寫入 `version+1` 的新版本，內容同前版，只多 `confirmed_by`（＝呼叫者）、`confirmed_at`。`module:*` → 403 `permission_denied`（模組帳號）。若有 `AWAITING_HUMAN`（`human_input`）的 run，順帶呼叫 `resume_run`（`resume_payload={action:"confirm"}`）讓它轉 `DONE`；確認本身是人工紀錄，不是 `decision_gate`。回應 `201` `ConceptBookOut`（附 `next`）。錯誤：422 `confirmation_required`；409 `confirmation_mismatch`、`stale_version`；404。**不會**建立 Decision（C10）。

### 3.6 再產某幾段（循環到滿意）

`POST /api/v1/projects/{pid}/concept/runs/{run_id}/regenerate`，標頭 `Idempotency-Key`

請求：`sections:[key,…]`（至少 1）、`instruction`（選填，人的補充指示；視為使用者輸入，分級取已有輸入中最嚴，未標則 `unknown`）。前提：run 為 `AWAITING_HUMAN` 且 `awaiting_kind=human_input`（A.12 19.7）。內部＝CORE `resume_run`，帶 `resume_payload={keys[], instruction?}` 與 `expected_prev_version`，**不需 `decision_ref`、不產生 Decision**；輪次 `round+1`；節點層冪等鍵 `run_id`＋節點＋輪次，重送同一 payload 不重複寫。回應 `202`：`{run_id, round, status}`。錯誤：`invalid_state`（run 不在等人）、404、422（`key` 不合法）。

### 3.7 模組呼叫入口（非 HTTP）

* `apply_edit_proposal(project_id, id, expected_prev_version, edits[], source_proposal_ref, actor)`：GUIDE 套用 `EditProposal`（目標種類 `concept_book`）時呼叫，由 CNPT 寫新版本，`created_by`＝按套用的人；可改欄位只有 `sections[].body`、`sections[].unverified`；其餘一律拒絕（SRS FR-CNPT-14）。
* `concept_ref_for(project_id)`：給 PROT 讀取確認過的最新版與 `mvp_scope.features[]`。

---

## 4. 與 SRS 的對照（驗收追溯）

| FR | 端點／規則 |
| --- | --- |
| FR-CNPT-01、02、03、04、05、06 | §3.1 產生、§2.1 欄位與檢查（C6、C7）；檢查器在 `concept_graph.check_all` |
| FR-CNPT-07、08 | §3.3 `similarity_report` |
| FR-CNPT-09、10、15 | §3.4、§3.5（C5、C8、C10） |
| FR-CNPT-11、13 | §3.2、§3.3 artifacts、CORE `choose_fallback`；心跳與通知屬 CORE 缺口 |
| FR-CNPT-12 | C9（CORE `retry-onprem`） |
| FR-CNPT-14 | §3.7 `apply_edit_proposal` |
| FR-CNPT-16 | §3.6 |

---

## 5. 之後（只列名稱）

概念書匯出（Markdown／簡報）、與 DLVR 的需求草稿對接、版本比較（兩版 diff）。

---

## 6. 待確認與差異

| # | 項目 | 狀態 |
| --- | --- | --- |
| 1 | `ConceptBook` 名稱與欄位以 A.12 第 13 點為準；本檔 `sections`、`feasibility`、`confirmed_*`、`similarity_report` 的細節若與第 13 點不同，T101 收斂時對齊。`concept_generate` 已在 A.12 19.8 | 待 T101 對齊 |
| 2 | `confirmation_required`、`confirmation_mismatch` 需寫入 CORE §4.2（程式期列入 T101 清單；A.12 19.6 已定共用檢查） | 已決（機制）；錯誤表待 T101 |
| 3 | `reference_type_invalid` 碼名（CORE §4.2 目前只有 `reference_not_found`）；A.12 說「沿用 CORE 的引用類型錯誤」但表中無此碼 | 待確認 |
| 4 | `survey_response` 計入可用證據：已由 A.12 19.1 定案，C7 照此寫 | 已決（A.12 19.1） |
| 5 | 暫存段落的存放（run 產物 `artifacts`）A.12／CORE 未定義；`GET /runs/{id}/artifacts` 為提議 | 待決 |
| 6 | `retry-onprem` 建的新 run 與原 run 的任務層冪等鍵：加 `route_override`、`retry_of` | 已決（A.12 20.6） |
| 7 | AI 提議修改概念書（決定 b）：ADR-010 §6.3 已把可修改對象擴為五種（含未審核的 `ConceptBook`）；細節見 [GUIDE-shell-api-draft](./GUIDE-shell-api-draft.md) | 已決 |
| 8 | 決策紀錄物件（US-027，T103 定義）：確認概念書是否另寫一筆決策紀錄；本檔只寫版本與 `confirmed_*` | 待決（與 T103 對名） |
| 9 | 心跳、通知、逾時秒數、預算、自動重產上限 | 待確認 |
