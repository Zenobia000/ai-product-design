# PROT 自動產生可互動原型端點草案（PROT-1～7）

> **模組邊界：提議**（T102；代碼與邊界由架構師 T101 收斂）。
>
> **版本:** v0.1 草稿 | **任務:** T102（工程開發1）| **語域:** L3（工程）
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) A.1、A.3（PrototypeVersion）、A.12 第 2、3 點與第 19.5 點。
> * 隔離與存放：[ADR-012](../04_adr/ADR-012-generated-prototype-storage-and-isolation.md)、[ADR-007](../04_adr/ADR-007-prototype-sandbox-and-ai-operation.md)；外部連結：[ADR-014](../04_adr/ADR-014-external-participants-and-tokenized-links.md)。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)。權限（§2.1）、冪等（§3.0）、`create_run`（§3.1）、`resume_run`（§3.7）、`choose_fallback`（§3.8）、原型版本（§3.13）、錯誤（§4）引用它，本檔不重寫。
> * 需求：[07-PROT SRS](../18_srs/07-PROT-auto-prototype.md)、[feature 20](../03_bdd/features/20-auto-prototype.feature)、[畫面規格 N7、N8](../design/zero-to-one-expansion-screens-spec.md)、[AI 規格 F08](../ai/scope-expansion-ai-specs.md)。格式比照 [KICK-api-draft](./KICK-api-draft.md)。
> * 相鄰：[HNDF-api-draft](./HNDF-api-draft.md)（開 1→100 新專案）、[CNPT-api-draft](./CNPT-api-draft.md)（概念書）。
>
> **T107 對齊（依 A.12 第 20 點）**：`PrototypeVersion.proposal`、`prototype_not_confirmed`（422）已決；`retry-onprem` 冪等鍵加 `route_override`、`retry_of`；人工原型無畫面／可點處時 AI 內測回 `prototype_not_testable`（20.5，1→100 內測側）。
> **T102b 對齊（依 T99c 定案，ADR-004 A.12 第 19.1～19.8）**：選定＝人發起的 `generate_prototype` Run、確認登錄由人寫新版本且 `confirmed_*` 走 `computed`（19.5）；二次確認引用 CORE 共用檢查（19.6）；改用地端重試引用 CORE `POST /api/v1/runs/{run_id}/retry-onprem`，請求不再帶 `route_override`（19.7）；「再改」屬 `awaiting_kind=human_input`（19.7）；TaskType 照 19.8；佇列依路由（`local_gpu`／`cloud`，ADR-006 §6.1）。
>
> **狀態**：只有草案，無程式。路徑與狀態碼是 PROT 的提議。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| P1 | 專案隔離：非成員一律 404 `not_found`（與不存在相同）；demo 不分角色；**外部連結端點**與一般端點分開授權（只認權杖雜湊，不產生使用者） | 已決（CORE；ADR-014 §4） |
| P2 | 前提：專案有概念書（任一版本）即可；**不要求方向決策為推進**（使用者 2026-12-21 T107）。沒有概念書 422 `concept_book_missing`（A.12 20.8 定案為 422）（提議） | 已決（使用者）；碼名待 T101 |
| P3 | 兩個 run、兩個 `TaskType`：`prototype_proposals`、`generate_prototype`（皆見 A.12 19.8）；佇列依路由（機敏或未知→`local_gpu`，可外送→`cloud`，ADR-006 §6.1）。任務層鍵＝`project_id`＋`task_type`＋排序後 `input_refs`；節點層鍵＝`run_id`＋節點＋輪次 | 已決（A.12、19.8） |
| P4 | **選定提案流程（A.12 19.5 已定案）**：人按「選定」（二次確認）＝**人發起** `generate_prototype` run（`Run.created_by`＝人，`input_refs` 含被選 candidate 與概念書）；產出的 interactive `PrototypeVersion`：`created_by=module:prot`、`based_on_ref`＝被選 candidate、`source_refs`＝[被選 candidate、概念書]、`bundle_ref` 此時才有（系統欄位）；人 `confirm`（二次確認）＝由人寫新版本，`confirmed_by`、`confirmed_at` 由 API 依操作者填入（`computed`，請求不得自帶）；原型階段完成＝存在 `confirmed_at` 非空的 interactive 版本。「被選」＝同一 `candidate_group` 中被 `based_on_ref` 引用者（推算，不存）；選定者讀 `Run.created_by` | 已決（A.12 19.5） |
| P5 | `PrototypeVersion` 不可變；改動寫 `version+1`；`bundle_ref`、`url`、`coverage`、`confirmed_by`、`confirmed_at` 是**系統欄位**（`computed=`），請求多給回 422 | 已決（A.12 §2、19.5） |
| P6 | `confirmed_*`：設計師確認登錄的版本才可被 PLAN 測試計畫選用（AI 草稿版本）；`module:*` 不能確認；建立測試計畫與送去測試時，`origin=ai_draft` 的版本須已登錄（`confirmed_at` 非空），否則 422 `prototype_not_confirmed`；人工提供原型不受此限（A.12 20.6） | 已決（A.12 19.5、20.6） |
| P7 | 二次確認（Q-007）：**引用 CORE 共用檢查**（A.12 19.6）。選定、確認、送去測試的端點請求必帶 `confirmation:{acknowledged:true, shown_evidence_refs:[Ref], unverified_count:int}`；缺或 `acknowledged`≠true → 422 `confirmation_required`；與伺服端依目前資料重算（含覆蓋 `missing` 數）不符 → 409 `confirmation_mismatch`。本模組只提供「依據與未驗證數」規則函式（GET 回 `confirm_summary`）；`confirmation` 不存成獨立欄位 | 已決（A.12 19.6） |
| P8 | 路由：`sensitivity` 取輸入最嚴；`exportable` 才可走雲端；失敗不自動改走；人按「改用地端重試」＝呼叫 CORE 通用 `POST /api/v1/runs/{run_id}/retry-onprem`（A.12 19.7；僅 `error_code=cloud_model_unavailable` 的 ERROR run，否則 409 `invalid_state`），建立新 run（`route_override=onprem`、`created_by`＝操作者、進 `local_gpu`）；本模組不另設重試路徑，各請求也不收 `route_override`；任務層冪等鍵＝hash(project_id, task_type, sorted input_refs, route_override, retry_of)，`retry_of`＝被重試的原 run（Run 新欄位）：連按同一個重試回傳同一個新 run，對失敗的重試 run 再按可再開一個（A.12 20.6） | 已決（使用者 d、A.12 19.7） |
| P9 | 靜態檢查 H1～H4 不過＝run 失敗 `model_output_invalid`，**不寫入可服務路徑**；H5 只出報告 | 已決（ADR-012 §3.3） |
| P10 | 原型一律由獨立來源服務、`iframe sandbox="allow-scripts"`（不給 `allow-same-origin`）；產生的程式碼不在平台後端執行 | 已決（ADR-012） |
| P11 | 原型畫面文字一律是示範資料；真人證據原文不得進入產生請求的輸入（輸入只含概念書功能清單、提案、設計 token） | 已決（T95 F08） |

路徑前綴：`/api/v1`。型別化模型（`extra=forbid`）：`ProposalRunRequest`、`SelectRequest`、`ReviseRequest`、`ConfirmRequest`、`SendToTestRequest`、`PrototypeOut`。

---

## 2. 物件形狀

### 2.1 PrototypeVersion（A.12 §2 擴充，節錄）

| 欄位 | 型別 | 說明 | 寫入 |
| --- | --- | --- | --- |
| 共同信封 | `id`、`version`、`project_id`、`created_by`、`created_at`、`sensitivity`（計算） | — | 系統 |
| `origin` | enum{`human`,`ai_draft`} | 本模組一律 `ai_draft` | 一般 |
| `stage` | enum{`visual_candidate`,`interactive`} | — | 一般 |
| `candidate_group` | id | 視覺提案同組共用 | 一般 |
| `proposal` | `{name, layout, palette[], components[], tradeoff}` | 條件：`visual_candidate`（A.12 20.6 已定；縮圖參照 §6 #4） | 一般 |
| `bundle_ref` | `{path, sha256}` | 靜態檔組位置與雜湊 | **系統欄位** |
| `url` | text | 系統依 `bundle_ref` 組出的**原型來源網址**（獨立來源） | **系統欄位** |
| `screens`、`hotspots` | list<{screen_id,name}>、list<{hotspot_id,screen_id,goes_to}> | 對應 HTML `data-screen`、`data-hotspot` | 一般 |
| `demo_data_marked` | bool | 含示範資料標示 | 一般 |
| `coverage` | list<{feature_id, status, screen_ids}>，`status`∈{`clickable`,`screens_only`,`missing`} | 概念書功能覆蓋 | **系統欄位（計算）** |
| `source_refs` | list<ref> | 依據的概念書、選定提案 | 一般；構成 `input_refs` |
| `based_on_ref`、`based_on_version` | ref、int | 選定的提案；人修改時前一版 | 系統 |
| `confirmed_by`、`confirmed_at` | id、ts | 設計師確認登錄（由人寫新版本） | **系統欄位**（`computed`，A.12 19.5） |

### 2.2 讀取時計算（不存）

* `selected`（視覺提案）：同組中有 interactive 版本以它為 `based_on_ref` 即為真。
* `confirm_summary`：`{shown_evidence_refs, unverified_count}`（規則算；`coverage` 中 `missing` 計入）。
* `coverage_summary`：`{total, clickable, screens_only, missing}`。
* `next`：`{route, label}`（導向概念書頁或 HNDF H1）。

---

## 3. 端點

### 3.1 產生視覺提案（Run 1）

`POST /api/v1/projects/{pid}/prototype/proposals/runs` → `202`（新）或 `200`（`reused=true`）

請求 `ProposalRunRequest`：`input_refs`（選填；省略由伺服端取概念書最新版）、`feature_list`（選填，無概念書時手動功能清單 `[{feature_id,name}]`，**待確認**）。

回應：`{run_id, task_type:"prototype_proposals", status, progress, route, reused}`。

錯誤：404 `not_found`；422 `concept_book_missing`（A.12 20.8 定案為 422）（P2）；409 `invalid_state`（專案不是 0→1）；422 `validation_failed`（無概念書且無 `feature_list`）。`PARTIAL`（只出 2 個）由 `GET /runs/{id}` 回報。冪等：任務層。

### 3.2 讀視覺提案

`GET /api/v1/projects/{pid}/prototype/proposals?candidate_group=` → `PrototypeOut[]`（`stage=visual_candidate`，每筆含 `selected` 推算與 `confirm_summary`）。不指定組則回最新一組。

### 3.3 選定提案並受理產出（Run 2，人工把關）

`POST /api/v1/projects/{pid}/prototype/proposals/{candidate_group}/select` → `202`／`200`（`reused=true`）

請求 `SelectRequest`：`candidate_ref`（必填，該組內的 `{id,version}`）、`confirmation`（P7）、`instruction`（選填，視為使用者輸入，分級未標則 `unknown`）。

規則：操作者必須是人（`module:*` → 403）；`candidate_ref` 須屬該 `candidate_group` 且為本專案，否則 422 `reference_not_found`；建立 `generate_prototype` run，`input_refs`＝[選定提案、概念書最新版]。**同一提案重複選定回傳原 run**（任務層鍵）。回應：`{run_id, task_type:"generate_prototype", status, progress, selected_by, selected_at, reused}`（`selected_*` 讀 `Run`）。

錯誤：422 `concept_book_missing`（A.12 20.8 定案為 422）；422 `confirmation_required`；409 `confirmation_mismatch`；404。

### 3.4 查 run 與進度

沿用 CORE：`GET /api/v1/runs/{run_id}`（`progress`＝「原型產生中…」、`error_code`、`available_actions`）；失敗重試／改走人工用 `POST /api/v1/runs/{run_id}/fallback`。**改用地端重試**＝CORE `POST /api/v1/runs/{run_id}/retry-onprem`（新 run，記觸發者，進 `local_gpu`；冪等鍵含 `route_override`、`retry_of`，A.12 20.6）。

### 3.5 讀原型版本

* `GET /api/v1/projects/{pid}/prototype-versions/{id}[?version=n]` → `PrototypeOut`（含 `coverage`、`coverage_summary`、`screens`、`hotspots`、可點處文字清單 `hotspot_list:[{screen_name, label, goes_to_name}]`、`confirm_summary`、`next`）。他案 → 404。
* 版本列表沿用 CORE：`GET /api/v1/projects/{pid}/prototype-versions/{id}/versions`（附每版推算核可狀態與 `confirmed_at`）。
* 預覽：回應的 `url` 是獨立來源網址（見 §3.9）；前端以 `<iframe sandbox="allow-scripts" title="原型預覽：{畫面名稱}">` 嵌入。
* 下載 HTML：`GET /api/v1/projects/{pid}/prototype-versions/{id}/download` → `Content-Disposition: attachment`；`Content-Type: text/html`；此端點只回檔案，不在平台來源下渲染。

### 3.6 要求修改（人審修改循環）

`POST /api/v1/projects/{pid}/prototype/runs/{run_id}/revise`，標頭 `Idempotency-Key`

請求 `ReviseRequest`：`based_on_version`（必填，要改的版本）、`instruction`（必填，使用者輸入）。前提：run 為 `AWAITING_HUMAN` 且 `awaiting_kind=human_input`（A.12 19.7）。內部＝CORE `resume_run`，帶 `resume_payload={instruction, based_on_version}` 與 `expected_prev_version`，**不需 `decision_ref`、不產生 Decision**；輪次 `round+1`，節點層冪等鍵 `run_id`＋節點＋輪次，重送同一 payload 不重複寫。回應 `202 {run_id, round, status}`；完成後新版本出現（`based_on_version` 指前一版，前一版不變）。

錯誤：409 `invalid_state`（run 不在等人）；409 `stale_version`（`based_on_version` 不是最新）；422 `validation_failed`；404。同一 `Idempotency-Key` 重送不重複呼叫模型。

### 3.7 確認登錄（人工把關）

`POST /api/v1/projects/{pid}/prototype-versions/{id}/confirm`，標頭 `Idempotency-Key`

請求 `ConfirmRequest`：`expected_prev_version`、`confirmation`（P7）。規則：**由人寫入**內容同前版的新版本，`confirmed_by`（＝呼叫者）、`confirmed_at` 由 API 填入（`computed`，請求自帶回 422）；`module:*` → 403；等人的 run（`human_input`）順帶 `resume_run`（`resume_payload={action:"confirm"}`）轉 `DONE`；確認不是 `decision_gate`。回應 `201 PrototypeOut`。

錯誤：409 `stale_version`；422 `confirmation_required`；409 `confirmation_mismatch`；409 `invalid_state`（`stage` 不是 `interactive`）；404。

PLAN 影響（提議）：建立測試計畫時，`origin=ai_draft` 的版本須有 `confirmed_at`，否則 422 `prototype_not_confirmed`（A.12 20.6 已定；PLAN 端實作待 PLAN 切片）。

### 3.8 送去測試（人工把關；端點歸 HNDF）

PROT 頁的「送去測試」呼叫 **HNDF 的合併寫入端點**：`POST /api/v1/projects/{pid}/send-to-test`（定義見 [HNDF-api-draft §3.10](./HNDF-api-draft.md)；依據使用者 2026-12-22 決定與架構師 T101c，[05 §9.7](../05_architecture_and_design_document.md)）。PROT 不另設送測端點，也不自己呼叫 DIRC 與 HNDF。

* 請求：`Idempotency-Key`、`name`、`prototype_version_ref`（本模組已登錄的版本）、`confirmation`（P7，一個確認框涵蓋推進與送測）；**尚未推進時另帶 `direction{kickoff_ref, reason, evidence_ids}`**。
* **已推進**（最新方向決策是 `proceed`）：直接交接，`direction` 忽略。**尚未推進**：沒帶 `direction` → 409 `direction_not_approved`，畫面據此跳「方向決策確認框」（列可用真人證據、理由輸入、未驗證事項）；帶了就在**同一交易**先寫 `Decision(direction, proceed)`（記錄者是按的人）再交接，任一步失敗整筆回滾。
* 本模組在這支端點上的責任：①只能送**已登錄**的版本（`origin=ai_draft` 須 `confirmed_at` 非空，否則 422 `prototype_not_confirmed`；A.12 20.6）；②送測後把版本標示「已送測於專案 {新專案}」（讀取時由血緣推算，不存）；③`prototype_version_ref` 作為帶入項（HNDF 能否指定特定版本待 HNDF，§6 #6）。
* 冪等、重送、兩人同時按：全部依 HNDF §3.10（同鍵回傳第一次結果；換鍵走直接送測不重複推進；同時按第二筆 409 `stale_version`）。

### 3.9 原型靜態服務（獨立來源，非平台 API）

`GET {PROTOTYPE_ORIGIN}/b/{sha256}/index.html`（demo：另一個埠；正式：另一個網域，待確認）

* 只服務 `bundle_ref` 已存在、且通過 H1～H4 的 bundle；其餘 404。
* 回應標頭（提議，單檔 HTML 含內嵌腳本，**待確認**是否改用 nonce）：`Content-Security-Policy: default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; font-src data:; connect-src 'none'; form-action 'none'; base-uri 'none'; frame-ancestors <平台來源>`；`X-Content-Type-Options: nosniff`；不設 cookie。
* 平台頁 iframe：`sandbox="allow-scripts"`（**不給** `allow-same-origin`、`allow-top-navigation`、`allow-forms`）。
* 來源網址自動列入專案白名單（ADR-012 §3.6；AI 內測用，屬 T103）。

### 3.10 真人受測連結（prototype_session）

* 建立：`POST /api/v1/projects/{pid}/prototype-versions/{id}/access-links`，標頭 `Idempotency-Key`（必帶）；請求 `{respondent_label?, expires_in_days?}`（預設 7 天，**假設**）。規則：建立者必須是人；版本必須已登錄；`AccessLink`（`purpose=prototype_session`、`target_ref`＝該版本，之後不可改）。回應 `201`：`{link_id, token, url, expires_at}`；**原權杖只在此回應出現一次**，庫內只存雜湊。
* 撤銷：`POST /api/v1/projects/{pid}/access-links/{link_id}/revoke` → 寫 `revoked_at`、`revoked_by`。
* 外部（不需登入，只認權杖）：`GET /api/v1/public/prototype/{token}` → `200 {src_url, title}`（只回該版本的原型來源網址）；權杖不存在 → 404 `not_found`；已到期或已撤銷 → 410 `link_expired`。此端點**不能**讀專案其他資料、不能列出、不產生使用者帳號。

---

## 4. 與 SRS 的對照（驗收追溯）

| FR | 端點／規則 |
| --- | --- |
| FR-PROT-01 | P2、§3.1 422 `concept_book_missing`（A.12 20.8 定案為 422） |
| FR-PROT-02 | §3.1、§3.2 |
| FR-PROT-03、04 | §3.3、P4 |
| FR-PROT-05、06、07、08 | §3.5、§2.1（`screens`、`hotspots`、`demo_data_marked`、`coverage`、`origin`） |
| FR-PROT-09 | P9；靜態檢查器在 `prototype_graph.check_html` |
| FR-PROT-10、11 | §3.5、§3.9、P10 |
| FR-PROT-12 | §3.6 |
| FR-PROT-13 | §3.7 |
| FR-PROT-14 | §3.8 |
| FR-PROT-15 | §3.10 |
| FR-PROT-16、17 | §3.4、CORE `choose_fallback`；心跳與通知屬 CORE 缺口 |
| FR-PROT-18 | P7、§3.3、§3.7、§3.8 |

---

## 5. 之後（只列名稱）

原型版本比較（兩版 diff）、受測者操作記錄回收（屬 1→100）、原型公開分享給非受測用途、匯出原型包。

---

## 6. 待確認與差異

| # | 項目 | 狀態 |
| --- | --- | --- |
| 1 | `PrototypeVersion.proposal`（視覺提案內容欄位）已入 A.12 20.6（欄位 `{name, layout, palette[], components[], tradeoff}`，`stage=visual_candidate` 時必填）。`prototype_proposals`、`generate_prototype` 已在 A.12 19.8；`confirmed_by`／`confirmed_at` 已在 19.5 | 已決（A.12 20.6） |
| 2 | 選定與確認登錄流程已由 A.12 19.5 定案（P4）；無剩餘差異 | 已決（A.12 19.5） |
| 3 | `confirmation_required`、`confirmation_mismatch` 需寫入 CORE §4.2（程式期列入 T101 清單；A.12 19.6 已定共用檢查） | 已決（機制）；錯誤表待 T101 |
| 4 | 視覺提案縮圖的產生方式（T95 提案輸出只有 JSON；設計稿要 3 張縮圖與指標表） | 待決（AI科學家、UIUX） |
| 5 | CSP 對單檔內嵌腳本需要 `'unsafe-inline'`，是否改 nonce；正式版網域（Q-011）；原型可否載入外部資源（demo 不可） | 待確認 |
| 6 | HNDF 帶入項能否指定特定 `PrototypeVersion`（目前帶入原型連結）；`HandoffOut` 加 `prototype_version_ref` | 待決（HNDF／T101） |
| 7 | PLAN 只能選已登錄 AI 草稿版本（`prototype_not_confirmed`，422）：已由 A.12 20.6 定案；PLAN 端程式與 SRS 於 PLAN 切片實作時對齊 | 已決（A.12 20.6） |
| 8 | feature 20 Background 要「確認過的概念書」，本檔採「有概念書」；BDD 缺口（檢查、沙箱、受測連結、續跑） | 待決（T100） |
| 9 | 心跳、通知、逾時秒數、預算（opus）、自動重產上限、畫面數與檔案大小上限 | 待確認 |
| 10 | 受測連結到期天數（假設 7 天）、外部人身分與資料保存（Q-010 同型） | 待確認 |
| 11 | 決策紀錄物件（US-027，T103 定義）：選定、確認、送去測試是否另寫一筆決策紀錄；本檔只寫 `Run`／版本欄位 | 待決（與 T103 對名） |
| 12 | T107c（使用者 2026-12-22）：送測時尚未推進→同時記錄推進；**端點形狀照架構師 T101c（05 §9.7）：一支 send-to-test、後端由 HNDF 在同一交易內先寫推進決策再交接**（取代我先前提的「PROT 依序呼叫 DIRC 再 HNDF」）。`direction_not_approved` 現在是前端跳確認框的訊號（409）；`direction_decision_required` 不再使用 | 已決 | — |
