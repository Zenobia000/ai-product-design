# INTK 對話式建立專案與反問補齊端點草案（INTK-1～5）

> **版本:** v0.1 草稿 | **任務:** T102（工程開發1）| **語域:** L3（工程）
>
> **模組邊界：提議**（代碼與邊界由架構師 T101 收斂）。
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) A.1～A.3、A.7、A.11、A.12（含第 19 點）。`ProjectDraft`、`SourceMaterial` 見 A.12 第 19.4 點，欄位細節以本檔為準。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)。權限（§2）、冪等（§3.0）、`create_run`（§3.1）、`resume_run`（§3.7）、`choose_fallback`（§3.8）、`invoke_model`（§3.9）、錯誤（§4）引用它，本檔不重寫。
> * 需求：[07-INTK SRS](../18_srs/07-INTK-conversational-intake.md)、[feature 13](../03_bdd/features/13-conversational-project-setup.feature)、[feature 14](../03_bdd/features/14-ai-guided-requirement-draft.feature)、[畫面規格 N0、N1](../design/zero-to-one-expansion-screens-spec.md)、AI 規格 [F02](../ai/scope-expansion-ai-specs.md)。格式比照 [KICK-api-draft](./KICK-api-draft.md)。
>
> **狀態**：文件規劃期，**尚無程式**。路徑與狀態碼是 INTK 的提議；欄位名依 A.12。
>
> **T107 對齊（依 A.12 第 20 點）**：confirm、finish 非決策級端點（已決）；`GET /projects` 預設排除 `drafting`、`?include=drafting` 只回本人建立的草稿（已決）；`retry-onprem` 冪等鍵加 `route_override`、`retry_of`。
> **T102b 對齊（依 T99c 定案，A.12 第 19.3、19.4、19.6～19.8 點、ADR-006 §6）**：第一則訊息即建 `Project` v1（`status=drafting`），`ProjectDraft` 帶正常 `project_id`；佇列改依路由 `local_gpu`／`cloud`；刪除 INTK 專屬 `retry-onprem`，改用 CORE `POST /api/v1/runs/{run_id}/retry-onprem`；反問回答是 `human_input`（`resume_payload`）；`KickoffSetup.ai_inferred_fields` 為系統欄位。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| I1 | **第一則訊息就建立 `Project` v1（`status=drafting`）**，之後的 `ProjectDraft` 都帶這個 `project_id`；確認時才把專案轉入既有流程：0→1 走 KICK 的 `register_setup`（[KICK §3.1](./KICK-api-draft.md) 的模組呼叫），1→100 走 PLAN。建立專案走 CORE `create_project`（INTK 不直接寫 `Project` 表） | 已決（A.12 第 19.3 點；PRD US-013；feature 13） |
| I2 | `drafting` 專案只有建立者是成員、只有本人看得到（他人 404，與「不存在」相同），首頁最近專案不列；確認後 `status` 轉入既有流程；放棄的草稿專案由建立者軟刪。A.1 信封不放寬 | 已決（A.12 第 19.3 點） |
| I3 | `path` 必選、不預選；未選確認回 422 `validation_failed`，`param=["path"]` | 已決（設計稿 N0） |
| I4 | 使用者輸入與附件 `sensitivity` 預設 `unknown`（只走地端）；人可逐份改標，改標寫人工紀錄（操作者、時間、前後值）；`module:*` 不得改標 | 已決（ADR-003；設計稿 Z5） |
| I5 | 語音：demo 用**錄製回放**，端點收 `replay_id`（預錄資料的代號），回預錄逐字稿；不收音訊串流、不呼叫語音辨識 | 已決（使用者 2026-12-21） |
| I6 | 反問補齊只限 0→1 專案；一次一題；判定條件欄 AI 可預擬，一律 `field_sources=ai_inferred`、標「AI 推測」，**不可確認** | 已決（使用者 2026-12-21 T107；KICK K6 同步修訂） |
| I7 | 草稿欄位對應 KICK 研究設定七項（`segment`、`problem`、`alternatives`、`need_hypotheses`、`business_hypotheses`、`method`、`decision_criteria`）；每欄 `field_sources[field]`∈{`user`,`ai_inferred`,`empty`}，`ai_inferred` 由程式依 `cited_ids` 是否為空填寫，不採模型自報 | 已決（AI 規格共通規則） |
| I8 | 整理草稿、分析附件、反問每一題都是 CORE `Run`（`task_type`：`intake_organize`、`material_analyze`、`clarify`，A.12 第 19.8 點）；佇列依路由：機敏、未知→`local_gpu`，可外送→`cloud`（ADR-006 §6.1），不依 `task_type` | 已決（T99c） |
| I9 | 「就照這樣開始」寫入 KICK 的 `KickoffSetup` 新版本（`expected_prev_version`）；**不寫** `criteria_confirmed_*`（只能成員在 S3 勾選；AI 預擬的判定條件也要人勾選確認才算） | 已決 |
| I10 | 雲端失敗不自動改走；人按下 CORE 通用 `POST /api/v1/runs/{run_id}/retry-onprem`（僅 `error_code=cloud_model_unavailable` 的 `ERROR` run；新建 Run，`route_override=onprem`、`created_by`＝操作者；否則 409 `invalid_state`），進 `local_gpu` 佇列。INTK 不另設專屬路徑。地端能力不足時回失敗，不改走雲端；任務層冪等鍵＝hash(project_id, task_type, sorted input_refs, route_override, retry_of)（A.12 20.6）：連按同一個重試回同一個新 run，對失敗的重試 run 再按可再開一個 | 已決（使用者決定 d；A.12 第 19.7 點） |
| I11 | 建立草稿（同時建立 `drafting` 專案）與確認是建立層，一律必帶 `Idempotency-Key`（沒帶 422）；編輯用 `expected_prev_version`；Run 任務層鍵含 `project_id`／草稿 id＋`task_type`＋排序後 `input_refs` | 已決（CORE §3.0） |

路徑前綴：`/api/v1`。非成員（含他人草稿）一律 404，與「不存在」回應相同；`X-Demo-User` 切換身分。

**型別化模型（OpenAPI）**：請求都 `extra=forbid`；多給系統欄位（`field_sources`、`analyzed_where`、`created_by`…）回 422。

---

## 2. 物件形狀

### 2.1 ProjectDraft（A.12 第 19.4 點；版本化）

共同信封（A.1，`project_id` 為正常的 `drafting` 專案 ID）＋：

| 欄位 | 型別 | 寫入 | 說明 |
| --- | --- | --- | --- |
| `owner_id` | id | 系統 | 建立者（＝`Project.created_by`）；專案 `drafting` 期間唯一成員與可讀者 |
| `path` | enum{`zero_to_one`,`one_to_hundred`}／null | 一般 | 必選才可確認 |
| `idea_text` | text | 一般 | 成員說出或貼上的想法（語音走轉文字後存此） |
| `input_mode` | enum{`text`,`voice_replay`} | 一般 | 語音＝錄製回放 |
| `name` | text | 一般 | 專案名（AI 可提議，成員可改） |
| `setup` | object | 一般 | KICK 七項欄位的草稿值 |
| `field_sources` | map<field, enum{`user`,`ai_inferred`,`empty`}> | **系統**（`computed`） | 每欄來源標記；寫入 KICK 時由 INTK 計算 `KickoffSetup.ai_inferred_fields`（系統欄位，A.12 第 19.4 點） |
| `turns` | list<{round, question_id, target_field, question, why, answer, skipped}> | 系統（追加） | 反問歷史；不得被任何 `evidence_ids` 引用 |
| `material_refs` | list<ref<SourceMaterial>> | 一般 | 附件 |
| `sensitivity` | enum | **系統**（計算：自身與附件最嚴；人可標「非機敏」降級需人工紀錄） | |
| `origin` | enum{`human`,`ai_draft`} | 系統 | 整理後未被成員改過的欄位來源由 `field_sources` 表示；物件層 `origin=ai_draft` 直到成員確認的版本 |

### 2.2 SourceMaterial（A.12 第 19.4 點；版本化）

| 欄位 | 型別 | 寫入 | 說明 |
| --- | --- | --- | --- |
| `kind` | enum{`document`,`audio`,`image`,`url`} | 一般 | |
| `name`、`size_bytes`、`storage_ref`／`url` | — | 一般 | 檔案存放位置只存參照；機敏檔存受控位置（ADR-005） |
| `sensitivity` | enum{`exportable`,`unknown`,`sensitive`} | 一般（人工紀錄） | 預設 `unknown` |
| `analysis_status` | enum{`pending`,`analyzed`,`failed`} | 系統 | |
| `summary` | text | 系統 | AI 產出，標「AI 推測」 |
| `analyzed_where` | enum{`onprem`,`cloud`} | **系統**（推算自路由紀錄） | 畫面標「只在地端處理」或「雲端處理（非機敏）」 |
| `call_id` | id | 系統 | 對應 `ModelCallRecord` |

---

## 3. 端點

### 3.1 建立草稿（說出想法）

`POST /api/v1/intake/drafts`（建立 `drafting` 專案與草稿）

* **對應**：FR-INTK-01、02、03；feature 13「用對話說出想法並選擇路徑」。**請求標頭**：`Idempotency-Key`（必帶）。
* **請求**：`{"idea_text": "…", "input_mode": "text"|"voice_replay", "replay_id": "…"?, "path": "zero_to_one"|"one_to_hundred"|null}`。`input_mode=voice_replay` 時 `idea_text` 可省，由 `replay_id` 對應的預錄逐字稿填入。
* **成功**：`201`，`{"project": {"project_id", "status": "drafting", …}, "draft": ProjectDraft v1}`（`setup` 全空）；專案只有建立者看得到。**不建立 Run、不呼叫模型**，所以成員先檢查轉文字結果、再按「整理」（§3.3）。同鍵同內容重送回 `200` 既有草稿。
* **失敗**：

| 情境 | 狀態碼 | `code` | 備註 |
| --- | --- | --- | --- |
| `idea_text` 空白且非語音 | 422 | `validation_failed` | `param=["idea_text"]` |
| `replay_id` 不存在 | 422 | `validation_failed` | 麥克風不可用的提示由前端處理 |
| 沒帶 `Idempotency-Key` | 422 | `validation_failed` | `param=["Idempotency-Key"]` |
| 同鍵不同內容 | 409 | `version_conflict` | |
| `module:*` 身分 | 403 | `permission_denied` | AI 不建立草稿 |

### 3.2 讀取、編輯草稿

* `GET /api/v1/intake/drafts/{draft_id}`：回最新版；專案 `drafting` 期間非建立者 404；轉入正式流程後依專案成員規則（非成員 404）。
* `DELETE /api/v1/intake/drafts/{draft_id}`：放棄草稿（FR-INTK-18）。僅建立者、僅專案仍是 `drafting`；軟刪專案與草稿（保留供稽核），回 `204`；之後讀取回 404；已轉入正式流程回 409 `invalid_state`；`module:*` 403。
* `PATCH /api/v1/intake/drafts/{draft_id}`：請求 `{"expected_prev_version": n, "path"?, "name"?, "idea_text"?, "setup"?: {…}, "remove_material_ids"?: [...]}`。寫新版；被改寫的欄位 `field_sources` 轉 `user`，清成空字串／空清單的轉 `empty`。前版不是最新回 409 `stale_version`。`setup.decision_criteria` 可由成員寫入（`user`），**請求不得帶 `ai_inferred`**（系統欄位）。
* `GET /api/v1/intake/drafts/{draft_id}/versions`：版本摘要（對應 CORE `list_versions`）。

### 3.3 整理成專案草稿

`POST /api/v1/intake/drafts/{draft_id}/organize`

* **對應**：FR-INTK-05、16。CORE `create_run`（`task_type=intake_organize`，`input_refs`＝草稿目前版本與附件版本；任務層冪等：重複請求回既有 Run，`reused=true`）。佇列依路由（ADR-006 §6.1）：草稿與附件中最嚴分級為 `exportable`→`cloud`，否則→`local_gpu`；`route_override=onprem`→`local_gpu`。
* **請求**：`{"expected_prev_version": n}`；選填 `{"route_override": "onprem"}`（僅供「改用地端重試」，I10）。
* **成功**：`202`，`{"run": {"run_id", "status": "RUNNING", "progress": "整理中…"}}`。完成後草稿新增版本：`setup` 欄位由 AI 填入、`field_sources=ai_inferred`（無檔案或回答支撐者）；判定條件欄也可被預擬（同樣 `ai_inferred`、標「AI 推測」），但 AI 不能確認。
* **失敗**：Run 失敗時 `GET /runs/{run_id}` 回 `ERROR`、`error_code`∈{`cloud_model_unavailable`,`local_model_unavailable`,`model_output_invalid`,`timeout`,`budget_exceeded`}，`available_actions`＝`["retry","manual"]`；`cloud_model_unavailable` 時另可呼叫 CORE `POST /api/v1/runs/{run_id}/retry-onprem`（I10）。已輸入內容不遺失。

### 3.4 附件

* `POST /api/v1/intake/drafts/{draft_id}/materials`（`Idempotency-Key` 必帶）：`multipart/form-data`（`kind`=document|audio|image＋檔案）或 JSON `{"kind":"url","url":"…"}`。回 `201 SourceMaterial`（`sensitivity=unknown`、`analysis_status=pending`）並建立一個 `material_analyze` Run（依該附件分級進 `cloud` 或 `local_gpu`）。檔案過大或格式不支援：該檔 422 `validation_failed`，其他檔不受影響（部分成功）。
* `PUT /api/v1/intake/materials/{material_id}/sensitivity`：`{"expected_prev_version": n, "sensitivity": "exportable"|"unknown"|"sensitive", "reason": "…"}`。寫新版與人工紀錄；`module:*` 403。改標「非機敏」才會讓後續整理與反問可走雲端。
* `GET /api/v1/intake/drafts/{draft_id}/materials`：已分析檔案清單（`kind`、`name`、`sensitivity`、`analysis_status`、`summary`、`analyzed_where`）。對應 FR-INTK-04、11。
* **地端不可用且 `sensitivity∈{unknown,sensitive}`**：Run `ERROR`、`error_code=local_model_unavailable`；`available_actions=["retry","manual"]`，**不含**任何改送雲端。

### 3.5 確認並轉入正式流程

`POST /api/v1/intake/drafts/{draft_id}/confirm`

* **對應**：FR-INTK-06；feature 13「成員確認草稿後才建立專案」（專案已於第一則訊息建為 `drafting`，此處是轉入正式流程）。**請求標頭**：`Idempotency-Key`（必帶）。
* **請求**：`{"expected_prev_version": n}`。
* **檢查順序**：人為操作者 → `path` 非空 → 草稿為建立者本人 → 轉入正式流程。0→1：呼叫 KICK `register_setup` 登錄目前已有的欄位（缺的記資料缺口，`criteria_confirmed=false`），並以 `computed` 寫入 `KickoffSetup.ai_inferred_fields`；1→100：呼叫 PLAN。專案 `status` 由 `drafting` 轉入既有流程，專案此時才成為一般專案（出現在首頁清單）；附件隨專案不變（`project_id` 本來就相同）。
* **成功**：`200`，`{"project": {…, "status": 轉入後的狀態}, "draft": {…}, "next": {"route": "/projects/{pid}/kickoff/clarify"|"…S5"}}`；確認者與時間由系統填。同鍵同內容重送 `200`，只轉換一次。
* **失敗**：未選路徑 422 `validation_failed`（`param=["path"]`）；專案已轉入正式流程且鍵不同 409 `invalid_state`；`stale_version` 409；`module:*` 403；他人草稿 404。
* **二次確認**：本動作不是決策級（不記錄判定、核可或決策），不要求 `confirmation`（A.12 20.6 已決：INTK 的 confirm、finish 不是決策級端點）。

### 3.6 首頁最近專案（含階段）

`GET /api/v1/intake/recent-projects?limit=…`

* **對應**：FR-INTK-08；feature 13「首頁的最近專案顯示目前階段」。
* **成功**：`200`，`items[]`＝`{project_id, name, path, status, updated_at}`；**不含 `stage`**：階段由前端以**一次批次呼叫** `GET /api/v1/guide/stages?project_ids=…`（一次最多 50 個，只回呼叫者是成員的專案；GUIDE-11，見 [GUIDE-shell-api-draft](./GUIDE-shell-api-draft.md) §2.3b）取得，INTK 後端不讀 GUIDE（05 §9.1 邊界規則 1；T107b、T107c）。只回發問者是成員、且 `status` 不是 `drafting` 的專案；沒有專案回 `items=[]`。
* 與 KICK §3.5「列出專案」的關係：已決（A.12 20.6）——`GET /api/v1/projects` 預設排除 `drafting`；`?include=drafting` 只回本人建立的草稿；首頁最近專案用預設清單（SRS §6.2 #11）。

### 3.7 反問補齊（`clarify_graph`）

> 流程與節點見 [SRS §2.4](../18_srs/07-INTK-conversational-intake.md)。以下端點只是 graph 的 HTTP 面。

* `POST /api/v1/projects/{pid}/clarify/sessions`：開始。請求 `{"draft_id": "…"}`；建立 Run（`task_type=clarify`，`input_refs`＝草稿版本與附件版本）。**0→1 專案才可**；1→100 回 422 `validation_failed`（`param=["path"]`）。回 `202`，`{"run": {…}, "state": {...}}`。同一專案已有進行中的反問 Run 時回既有 Run（任務層冪等）。
* `GET /api/v1/projects/{pid}/clarify/sessions/{run_id}`：目前狀態。
  * `status`：`RUNNING`（AI 整理下一題）／`AWAITING_HUMAN`（等回答）／`ERROR`／`SUCCEEDED`。
  * `question`：`{question_id, round, target_field, text, why, options[], allow_other, allow_skip}`（`AWAITING_HUMAN` 時才有；一次至多一題）。
  * `gaps_remaining`：還缺的欄位清單（程式算）；`draft_ref`：草稿目前版本；`available_actions`。
* `POST /api/v1/projects/{pid}/clarify/sessions/{run_id}/answer`：請求 `{"question_id": "…", "expected_prev_version": n, "answer": {"choice_id"?: "…", "other_text"?: "…", "skip"?: true}}`。對應 CORE `resume_run`，屬 `awaiting_kind=human_input`：帶 `resume_payload`（＝上述 `answer`）與 `expected_prev_version`（該題 `turn` 版本），**不需 `decision_ref`、不產生 Decision**（A.12 第 19.7 點）；題目已被新版取代回 409 `stale_version`；Run 不在 `AWAITING_HUMAN` 回 409 `invalid_state`。回 `202`。節點層冪等鍵 `run_id`＋`apply_answer`＋`round`，重送同一答案不重複寫版本。
* `PATCH` 草稿欄位用 §3.2（成員隨時可改；改完下一輪以 `round+1` 續跑）。
* `POST /api/v1/projects/{pid}/clarify/sessions/{run_id}/finish`：「就照這樣開始」。請求 `{"expected_prev_version": n, "confirm_missing": true|false}`；仍有 `empty` 欄位時 `confirm_missing` 必須為 `true`（對應確認對話框列出缺的欄位），否則 422 `validation_failed`（`param=["confirm_missing"]`，回應列出缺的欄位；不用 `confirmation_required`，該碼專屬 CORE 共用確認檢查）。成功：呼叫 KICK 編輯寫 `KickoffSetup` 新版本（`expected_prev_version`；前版不變）；回 `200`，`{"setup": {"version": n+1, …}, "next": {"route": "/projects/{pid}/kickoff#criteria-confirm"}}`。**不寫** `criteria_confirmed_*`。
* 「改用地端重試」：用 CORE `POST /api/v1/runs/{run_id}/retry-onprem`（I10），INTK 不另設路徑；新 Run **永遠不產生外部呼叫**。
* **失敗碼**：`invalid_state`、`stale_version`、`not_found`、`validation_failed`，以及 Run 的 `error_code`（同 §3.3）。

---

## 4. 與 SRS 的對照（驗收追溯）

| FR | 端點 | 驗收重點 |
| --- | --- | --- |
| FR-INTK-01、02 | §3.1 | 草稿建立不呼叫模型；語音只收 `replay_id` |
| FR-INTK-03 | §3.1、§3.5 | 未選路徑確認 422 |
| FR-INTK-04、11、07 | §3.4 | 四種附件、分級、`analyzed_where`；未知／機敏外部呼叫＝0 |
| FR-INTK-05 | §3.3 | 整理後專案仍是 `drafting`；判定條件若由 AI 預擬則標 `ai_inferred` |
| FR-INTK-06 | §3.5 | 確認才轉入正式流程；冪等 |
| FR-INTK-18 | §2.1 I2、§3.2 `DELETE` | `drafting` 他人 404、首頁不列、放棄軟刪 |
| FR-INTK-08 | §3.6 | 階段由前端呼叫 GUIDE 端點；INTK 清單不含 `stage` |
| FR-INTK-09、10、15、17 | §3.7 | 一次一題；`field_sources`；重啟接續；檢查器 |
| FR-INTK-12、13 | §3.7 `finish` | 新版本、不寫 `criteria_confirmed_*` |
| FR-INTK-14 | §3.3、I10（CORE `retry-onprem`） | 不自動改走；新 Run 記觸發者 |
| FR-INTK-16 | Run 回應 | 心跳與失敗通知（CORE 缺口） |

---

## 5. 之後（只列名稱與待決）

* 附件分析的批次與進度推播（WS `runs/{id}/events`）。
* 1→100 草稿確認後的 PLAN 預填欄位（PLAN 負責，欄位待定）。
* 對話歷史的保存期限（Q-005）。

---

## 6. 待確認與差異

1. `ProjectDraft`、`SourceMaterial`、`task_type`（`intake_organize`、`material_analyze`、`clarify`）已由 A.12 第 19.3、19.4、19.8 點定案；`Project.status` 新列舉值 `drafting`、`KickoffSetup.ai_inferred_fields` 也已定案（KICK 既有 API 草案需同步，本批不改）。
2. 資料負責人（改標分級者）demo 為任一專案成員（A.12 第 19.2 點）；改標寫人工紀錄。
3. 設計稿「首頁最近專案」要排除 `drafting` 專案；`GET /projects` 與 KICK §3.5 一併預設排除，`?include=drafting` 只回本人建立的草稿——已決（A.12 20.6）。
4. 設計稿 N1 預標 AI 推測的判定條件：使用者 2026-12-21（T107）決定允許；本檔採用，KICK K6 同步修訂（見 KICK-api-draft）。
5. CORE 的 Run 心跳欄位與失敗通知（D2-1、D2-2；心跳 15 秒×3、重排上限 3 次為 ADR-006 §6 已接受的假設）；`Run.awaiting_kind` 與 `resume_payload` 由 A.12 第 19.7 點定案；狀態名沿用 CORE 現行（`RUNNING`、`AWAITING_HUMAN`、`ERROR`）。
6. 附件類型與大小上限、網址擷取、預算、反問題數上限（假設）待確認。
7. 與 [GUIDE-api-draft](./GUIDE-api-draft.md) 的關係：階段由前端直接呼叫 GUIDE 端點，INTK 不依賴 GUIDE；「AI 面板決策按鈕＋二次確認」（Q-007）的 `confirmation` 已是 CORE 共用檢查（A.12 第 19.6 點）。本檔 `confirm`／`finish` 不屬決策級（不記錄判定、核可或決策），暫不要求；是否列入決策級清單待 PM 確認。
