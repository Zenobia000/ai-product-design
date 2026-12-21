# PAIN 社群痛點收集與分群端點草案（PAIN-1～4）

> **版本:** v0.1 草稿 | **任務:** T102（工程開發1）| **語域:** L3（工程）
>
> **模組邊界：提議**（代碼與邊界由架構師 T101 收斂）。
>
> **T102b 對齊（依 T99c 定案，A.12 第 19.1～19.8 點、ADR-006 §6）**：佇列改依路由 `local_gpu`／`cloud`；`PainSelection` 取代 `PainPointCluster.selected_cluster_ids`（該欄刪除）、`PainPointCluster` 無開放題來源值；二次確認改為 CORE 共用檢查（422 `confirmation_required`／409 `confirmation_mismatch`），`confirmation` 不另存；改用地端重試引用 CORE 通用端點；資料負責人＝任一專案成員。
>
> **T107 對齊（依 A.12 第 20 點）**：`unclustered_post_refs`、`Evidence.author_type`、`Evidence.import_batch_id` 已決（20.6）；`record_human_action` 佔位移除，`PainSelection` 維持人工紀錄物件；`retry-onprem` 冪等鍵加 `route_override`、`retry_of`；`AccessLink` 歸 core、本模組不使用。
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) A.1、A.4（Evidence）、A.7（Run）、A.12（含第 19 點：`Evidence.kind=public_post`、`Hypothesis`、`PainSelection`）。`PainPointCluster` 見 A.12 第 12、17 點（欄位細節以本檔為準，T101 收斂時併入）。
> * 取得方式與分級：[ADR-011](../04_adr/ADR-011-external-community-data-acquisition.md)、[ADR-003](../04_adr/ADR-003-model-routing-and-data-boundary.md)、[ADR-015](../04_adr/ADR-015-synthetic-persona-and-debate-contract.md)。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)（權限 §2、冪等 §3.0、`create_run` §3.1、`write_object_version` §3.3、`invoke_model` §3.9、錯誤 §4）。
> * 需求：[07-PAIN SRS](../18_srs/07-PAIN-community-pain-points.md)、[feature 15](../03_bdd/features/15-community-pain-points.feature)、[畫面規格 N2](../design/zero-to-one-expansion-screens-spec.md)、AI 規格 [F03](../ai/scope-expansion-ai-specs.md)。格式比照 [KICK-api-draft](./KICK-api-draft.md)。
>
> **狀態**：文件規劃期，**尚無程式**。路徑與狀態碼是 PAIN 的提議；欄位名依 A.12。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| P1 | 貼文存為 `Evidence(kind=public_post)`；`author_hash` 是**系統欄位**（`computed=`，由匯入器依平台代號計算，不存原帳號、不存個人頁網址）；請求自帶 `author_hash` 回 422 | 已決（ADR-011 §3.3；A.12 §1） |
| P2 | `public_post` **不計可用真人證據**：「可用證據」共用函式只收可用真人證據，任何 `evidence_ids`／`cited_evidence_ids` 欄位寫入 `public_post` 或痛點群一律拒絕（沿用 CORE 引用類型錯誤 `validation_failed`＋`param`） | 已決（使用者第二輪 a） |
| P3 | 預設 `sensitivity=unknown`（只走地端）；資料負責人逐批改標 `exportable`，改標是人工紀錄（操作者、時間、前後值、理由）；`module:*` 不得改標；只有 `exportable` 批次可走雲端 `claude-sonnet-5-5` | 已決（ADR-011 §3.4；D-006）；匯入時整批改標＋資料負責人＝任一專案成員（PM、A.12 第 19.2 點） |
| P4 | 匯入器介面只收 `{source_platform, text, source_url, posted_at, author_code}`；demo 只接種子檔（`seed_id`），端點不收即時網址爬取 | 已決（ADR-011 §3 選項 D） |
| P5 | 痛點群＝AI 整理，`origin=ai_draft`；寫入即固定，人調整（合併、改名）寫新版本；`PainPointCluster` 與群標籤**不是證據** | 已決（ADR-015；ADR-011 §3.2） |
| P6 | 引述必須是原貼文連續子字串（檢查器逐字比對）；每貼文至多一群；群數 ≤8、每群引述 ≤3 由程式截斷；人數由程式算 | 已決（AI 規格 F03） |
| P7 | 選定痛點是**人工紀錄**（`PainSelection`，`created_by` 必須是人，`module:*` 拒絕，寫入後不可改、要改就新增一版）；至少 1 個、理由必填；AI 不代選 | 已決（ADR-011 §3.5；feature 15） |
| P8 | 採納是決策級動作，引用 **CORE 共用二次確認檢查**（A.12 第 19.6 點）：請求必帶 `confirmation: {acknowledged: true, shown_evidence_refs: [...], unverified_count: n}`；缺或 `acknowledged`≠true→422 `confirmation_required`；與伺服端以規則重算不符→409 `confirmation_mismatch`；`confirmation` 不存成獨立欄位 | 已決（使用者 Q-007；A.12 第 19.6 點） |
| P9 | `pain_cluster` 是 CORE `Run`（`task_type=pain_cluster`，A.12 第 19.8 點）；任務層冪等＝`project_id`＋`pain_cluster`＋排序後 `input_refs`；佇列依路由（ADR-006 §6.1）：批次最嚴分級 `exportable`→`cloud`，`unknown`／`sensitive`→`local_gpu`，不依 `task_type` | 已決（T99c） |
| P10 | 雲端失敗不自動改走；人按下 CORE 通用 `POST /api/v1/runs/{run_id}/retry-onprem`（新 Run，`route_override=onprem`、`created_by`＝操作者，進 `local_gpu`） | 已決（使用者 d；A.12 第 19.7 點） |

路徑前綴：`/api/v1`。非成員一律 404（與「不存在」相同）；`X-Demo-User` 切換身分；建立新物件（v1）一律必帶 `Idempotency-Key`，沒帶回 422。

---

## 2. 物件形狀

### 2.1 Evidence(kind=public_post)（A.4＋A.12 §1；只列本模組會寫的部分）

| 欄位 | 型別 | 寫入 | 說明 |
| --- | --- | --- | --- |
| `kind` | `public_post` | 系統 | |
| `content` | text | 匯入器 | 貼文原文（種子已去識別化） |
| `source_platform` | enum{`ptt`,`dcard`,`mobile01`,`other`} | 匯入器 | |
| `source_url`、`posted_at` | text、ts | 匯入器 | 原文網址、發文時間 |
| `author_hash` | text | **系統**（`computed`） | 平台代號雜湊 |
| `author_type` | text | 匯入器（種子標註） | 抱怨者類型（家長、上班族…）；匯入時由種子標註或人填，**不由模型猜**，只用於 `public_post`；**已決**（A.12 第 20.6 點） |
| `question_or_task_ref` | ref<KickoffSetup> | 匯入器 | 指向 0→1 研究設定 |
| `round_ref` | ref<Round> | 匯入器 | 0→1 外部來源填法待確認（A.12 §9.2） |
| `consent_scope`、`reviewer_id` | text | 匯入器 | 公開貼文填「無此項」 |
| `sensitivity` | enum | 預設 `unknown`；人工改標 | |
| `privacy_status` | `sanitized` | 匯入器 | 種子已去識別化 |
| `import_batch_id` | id | 系統 | 同一次匯入的批次，供整批改標分級與來源摘要；**已決**（A.12 第 20.6 點） |

### 2.2 PainPointCluster（A.12 第 12、17 點；版本化；`origin=ai_draft`；只收貼文與評價，無開放題來源值、無 `selected_cluster_ids`）

| 欄位 | 型別 | 寫入 | 說明 |
| --- | --- | --- | --- |
| `run_id` | id | 系統 | 產生它的 `pain_cluster` Run |
| `input_refs` | list<ref<Evidence>> | 系統 | 本次分群的貼文 |
| `clusters` | list<{`cluster_id`, `title`, `summary`, `post_refs`, `quotes[{post_ref, quote}]`, `who[]`}> | 系統；人調整後新版本 | `title` ≤30 字、`summary` ≤80 字（AI 規格） |
| `unclustered_post_refs` | list<ref<Evidence>> | **系統**（`computed`） | 輸入減去已分群 |
| `counts` | `{clusters[{cluster_id, post_count, source_count}], total_posts, clustered_posts}` | **系統**（`computed`） | 數字由程式算 |
| `sensitivity` | enum | **系統**（計算：輸入貼文最嚴） | |
| `adjusted_from` | ref／null | 系統 | 人調整產生的版本記上一版 |

### 2.3 PainSelection（A.12 第 19.4 點；版本化；人工紀錄；取代 `PainPointCluster.selected_cluster_ids`）

| 欄位 | 型別 | 寫入 | 說明 |
| --- | --- | --- | --- |
| `cluster_set_ref` | ref<PainPointCluster> | 人 | 選定時所依據的分群版本（`Ref{id,version}`） |
| `selected_cluster_ids` | list<cluster_id> | 人 | ≥1 |
| `reason` | text | 人 | 必填 |
| `basis_refs` | list<ref<Evidence>> | 系統（取自通過檢查的 `confirmation.shown_evidence_refs`） | 二次確認時顯示的依據，存在紀錄自身欄位（A.12 第 19.6 點） |
| `created_by`、`created_at` | — | 系統 | 必須是人；時間由系統寫 |

---

## 3. 端點

### 3.1 匯入種子貼文（來源匯入器）

`POST /api/v1/projects/{pid}/pain/imports`

* **對應**：FR-PAIN-01、02、03；feature 15 Background。**請求標頭**：`Idempotency-Key`（必帶）。
* **請求**：`{"source": "seed", "seed_id": "community-elder-meal", "sensitivity": "exportable"|"unknown"?, "sensitivity_reason": "…"?}`。`sensitivity` 省略＝`unknown`；填 `exportable` 時 `sensitivity_reason` 必填，且操作者是**人**（資料負責人，demo 不分角色，專案成員皆可；`module:*` 403）。
* **成功**：`201`，`{"batch_id", "count": n, "by_platform": {"ptt": a, …}, "sensitivity": "…"}`；每筆貼文寫成 `Evidence(public_post)`。同鍵同內容 `200` 回既有批次，貼文各只有一份。同一 `seed_id` 以不同鍵再匯入：內容雜湊相同的貼文**不重複建立**（以 `source_url` 為唯一性），回傳 `count_new`、`count_skipped`。
* **失敗**：

| 情境 | 狀態碼 | `code` |
| --- | --- | --- |
| `seed_id` 不存在 | 404 | `not_found` |
| 專案不是 0→1 | 409 | `invalid_state` |
| 請求含原帳號／個人頁欄位或 `author_hash` | 422 | `validation_failed`（`param` 列欄位名） |
| `exportable` 但沒寫理由 | 422 | `validation_failed`（`param=["sensitivity_reason"]`） |
| 沒帶 `Idempotency-Key` | 422 | `validation_failed` |
| 同鍵不同內容 | 409 | `version_conflict` |
| `module:*` 身分 | 403 | `permission_denied` |

* 正式取得（即時、官方介面、人工上傳 CSV）介面形狀相同、`source` 值不同，待 Q-009 後補；本輪回 422 `validation_failed`（`param=["source"]`）。

### 3.2 改標整批分級（人工紀錄）

`PUT /api/v1/projects/{pid}/pain/imports/{batch_id}/sensitivity`

* **請求**：`{"sensitivity": "exportable"|"unknown"|"sensitive", "reason": "…", "expected_prev_version": n?}`。寫新版與人工紀錄（操作者、時間、前後值、理由）；`module:*` 403。改回較嚴一級也允許（不降低保護）。
* **成功**：`200`，回批次摘要。已完成的分群 Run 與模型呼叫紀錄不改（標籤沿用當時值）；改標後需重新分群才會改變路由。

### 3.3 查貼文與批次

* `GET /api/v1/projects/{pid}/pain/posts?batch_id=&platform=&cursor=`：貼文清單（`Evidence` 摘要＋`sensitivity`＋`author_type`；**不含**任何可識別帳號）；游標分頁。
* `GET /api/v1/projects/{pid}/pain/posts/{evidence_id}`：單則原文與來源（`content`、`source_platform`、`source_url`、`posted_at`、`sensitivity`、`retracted`）。對應 FR-PAIN-08。
* `GET /api/v1/projects/{pid}/pain/sources`：來源摘要 `{platform, count, last_import_at, status: ok|no_data}`（對應畫面「各來源則數 chip」與部分來源失敗提示）。

### 3.4 分群（Celery，佇列依路由）

`POST /api/v1/projects/{pid}/pain/clusters`

* **對應**：FR-PAIN-05、06、07、09、14；feature 15「AI 把貼文整理成痛點群」。CORE `create_run`（`task_type=pain_cluster`，`input_refs`＝所選貼文的 `Ref` 清單；預設全專案 `public_post`）。任務層冪等：重複請求回既有 Run（`reused=true`）。
* **請求**：`{"batch_ids": [...]?, "route_override": "onprem"?}`（`route_override` 僅供「改用地端重試」）。**請求標頭**：`Idempotency-Key` 不需要（任務層鍵）。
* **成功**：`202`，`{"run": {"run_id", "status": "RUNNING", "progress": "整理中（n 則）"}}`。完成後 `GET` 取 `PainPointCluster` v1。
* **執行規則**：路由依輸入貼文最嚴 `sensitivity`；模型輸出經檢查器（引述連續子字串、`post_ids` 屬輸入、每貼文至多一群、截斷上限）；數字由程式算。不合規引述丟棄並記 `review_flag`；整群無合規引述則該群不顯示。
* **Run 失敗**：`error_code`∈{`cloud_model_unavailable`,`local_model_unavailable`,`model_output_invalid`,`timeout`,`budget_exceeded`}；`available_actions`＝`["retry","manual"]`，`cloud_model_unavailable` 時另可呼叫 CORE `retry-onprem`（P10）；原始貼文不受影響。
* **失敗（受理階段）**：專案內沒有貼文 → 409 `invalid_state`（`param=["posts"]`，畫面顯示空狀態）；非 0→1 → 409 `invalid_state`。

`POST /api/v1/runs/{run_id}/retry-onprem`（**CORE 通用端點**，A.12 第 19.7 點；本模組引用、不另設）：僅 `error_code=cloud_model_unavailable` 的 `ERROR` run 可用，其他 409 `invalid_state`；建立新 Run，`route_override=onprem`、`created_by`＝操作者；`202`。永遠不產生外部呼叫。任務層冪等鍵＝hash(`project_id`, `task_type`, 排序後 `input_refs`, `route_override`, `retry_of`)，`retry_of`＝被重試的原 run（Run 新欄位）：連按同一個重試回傳同一個新 Run；對失敗的重試 Run 再按可再開一個（A.12 第 20.6 點）。

### 3.5 查痛點群

* `GET /api/v1/projects/{pid}/pain/clusters`：最新 `PainPointCluster`（含 `clusters`、`unclustered_post_refs`、`counts`、標記 `label: "AI 整理"`、`state`: `clustered|partial|selected` 推算值）。
* `GET /api/v1/projects/{pid}/pain/clusters/versions`：版本摘要（CORE `list_versions`）。
* `GET /api/v1/projects/{pid}/pain/clusters/{cluster_id}/quotes/{index}`：引述回查——回該引述的 `quote`、所在 `Evidence`（`post_ref`）與 `source_url`；原貼文已撤回時 `retracted=true`。對應 FR-PAIN-08。

### 3.6 調整分群（合併、改名）

`PATCH /api/v1/projects/{pid}/pain/clusters`

* **對應**：FR-PAIN-12。**請求**：`{"expected_prev_version": n, "ops": [{"op": "merge", "cluster_ids": ["c1","c3"], "title": "…"} | {"op": "rename", "cluster_id": "c2", "title": "…", "summary": "…"?}]}`。
* **成功**：`200`，寫 `PainPointCluster` 新版本（`adjusted_from`＝前版）；合併後引述聯集仍受「每群 ≤3 則」顯示截斷但全部可回查；`counts` 由程式重算。前版不變。
* **失敗**：前版不是最新 409 `stale_version`；`cluster_id` 不存在 422 `validation_failed`；合併少於 2 群 422；`module:*` 403；已有 `PainSelection` 引用舊版不受影響（選定紀錄記的是當時 `Ref`）。

### 3.7 採納痛點（人選定）

`POST /api/v1/projects/{pid}/pain/selections`

* **對應**：FR-PAIN-10、11、15；feature 15「由人選定要解決的痛點並記錄理由」。**請求標頭**：`Idempotency-Key`（必帶）。
* **請求**：`{"cluster_set_ref": {"id": "…", "version": n}, "selected_cluster_ids": ["c1","c2"], "reason": "…", "confirmation": {"acknowledged": true, "shown_evidence_refs": [...], "unverified_count": 2}}`。
* **檢查順序**：人為操作者（`module:*` 403）→ `cluster_set_ref` 屬本專案 → 版本等於目前最新（否則 409 `stale_version`）→ `selected_cluster_ids` ≥1 且存在（否則 422）→ `reason` 非空 → CORE 共用確認檢查（缺→422 `confirmation_required`，與重算不符→409 `confirmation_mismatch`）→ 寫入。
* **成功**：`201`，回 `PainSelection`（`created_by` 為操作者、`created_at` 為系統時間）；`PainSelection` 本身是人工紀錄物件（A.12 第 19.4 點），不另寫 Decision；是否列入決策紀錄清單待 T103／T101。同鍵同內容 `200` 回既有一筆。
* **失敗**：

| 情境 | 狀態碼 | `code` |
| --- | --- | --- |
| 未選任何痛點 | 422 | `validation_failed`（`param=["selected_cluster_ids"]`） |
| 理由空白 | 422 | `validation_failed`（`param=["reason"]`） |
| 缺 `confirmation` | 422 | `confirmation_required` |
| `confirmation` 與重算不符（資料已變） | 409 | `confirmation_mismatch` |
| 分群版本已被新版取代 | 409 | `stale_version` |
| `module:*`（含 AI 面板代為建立） | 403 | `permission_denied` |
| 同鍵不同內容 | 409 | `version_conflict` |

* `GET /api/v1/projects/{pid}/pain/selections/latest`：最新一筆；`.../selections`：歷史（新到舊，要改就新增一筆）。
* **AI 不代選**：沒有 GUIDE 或模型能呼叫本端點的路徑；AI 面板「採納」按鈕呼叫的是本端點、身分為按下的人，且需通過二次確認（P8）。要求 AI 選定時 GUIDE 只回建議與導向（見 [GUIDE 外框草案](./GUIDE-shell-api-draft.md)）。
* **二次確認內容**：`GET /api/v1/projects/{pid}/pain/selections/confirmation-preview?cluster_ids=…` 回規則算出的 `shown_evidence_refs`、`unverified_count`、固定提示（「全部是 AI 整理、還沒驗證」），供前端對話框使用。

---

## 4. 與 SRS 的對照（驗收追溯）

| FR | 端點 | 驗收重點 |
| --- | --- | --- |
| FR-PAIN-01、02 | §3.1、§3.3 | 匯入器欄位；`author_hash`；無原帳號 |
| FR-PAIN-03 | §3.1、§3.2 | 預設 `unknown`；改標＝人工紀錄 |
| FR-PAIN-04 | 全部 `evidence_ids` 寫入點 | 型別拒絕 |
| FR-PAIN-05、06、07 | §3.4、§3.5 | 分群、引述、數字、逐字 |
| FR-PAIN-08 | §3.3、§3.5 | 引述回查原貼文 |
| FR-PAIN-09 | §3.4 | 路由依分級 |
| FR-PAIN-10、11、15 | §3.7 | 人選定、二次確認、AI 不代選 |
| FR-PAIN-12、13 | §3.6、§3.3 `sources`、§3.4 | 調整新版本；部分來源失敗；失敗保留貼文 |
| FR-PAIN-14 | §3.4、CORE `retry-onprem`（P10） | 心跳、失敗通知（CORE 缺口）、不自動改走 |

---

## 5. 之後（只列名稱與待決）

* 正式取得方式（即時、官方介面、CSV 上傳）：待 Q-009。
* 貼文撤回後對分群與選定的連帶標示（沿用 CORE 撤回血緣，`references_to`）。
* 痛點排序建議（AI 只排序不選）的獨立端點；本輪由 `GET clusters` 的 `suggested_order` 欄位（提議）附上，待確認。

---

## 6. 待確認與差異

1. `PainSelection`、`task_type=pain_cluster`、`/runs/{id}/retry-onprem` 已由 A.12 第 19.4、19.7、19.8 點定案；`PainPointCluster` 欄位（含 `unclustered_post_refs`）、`Evidence.author_type`、`Evidence.import_batch_id` 已由 A.12 第 20.6 點確認。
2. 可用真人證據已由 A.12 第 19.1 點定案（`human_observation`＋`survey_response`；`public_post` 不算）。
3. 分級銜接（SRS §6.2 #3）：靠匯入時人工整批改標銜接；資料負責人＝任一專案成員（PM 已決，A.12 第 19.2 點），改標寫人工紀錄。
4. `PainSelection` 是否列入決策紀錄清單（CORE-8 FR-CORE-23 目前只列 `Decision`）待 T103／T101；`record_human_action` 佔位已移除；共用物件命名若分歧，以 A.12 為準。
5. CORE 沒有 Run 心跳與失敗通知（D2-1、D2-2）；Run 狀態名沿用 CORE 現行（`RUNNING`、`AWAITING_HUMAN`、`ERROR`）。
6. `confirmation`（P8）已是 CORE 共用檢查（A.12 第 19.6 點）；1→100 既有決策級端點程式期一次改齊（T101 清單）。
7. 貼文筆數上限、分群逾時、預算、`round_ref` 填法（A.12 §9.2）待確認。
