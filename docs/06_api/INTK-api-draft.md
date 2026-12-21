# INTK 對話式建立專案與反問補齊端點草案（INTK-1～5）

> **版本:** v0.1 草稿 | **任務:** T102（工程開發1）| **語域:** L3（工程）
>
> **模組邊界：提議**（代碼與邊界由架構師 T101 收斂）。
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) A.1～A.3、A.7、A.11、A.12（提議中）。A.12 沒有的物件（`ProjectDraft`、`SourceMaterial`）用提議名，標「提議，A.12 未列；待 T101」。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)。權限（§2）、冪等（§3.0）、`create_run`（§3.1）、`resume_run`（§3.7）、`choose_fallback`（§3.8）、`invoke_model`（§3.9）、錯誤（§4）引用它，本檔不重寫。
> * 需求：[07-INTK SRS](../18_srs/07-INTK-conversational-intake.md)、[feature 13](../03_bdd/features/13-conversational-project-setup.feature)、[feature 14](../03_bdd/features/14-ai-guided-requirement-draft.feature)、[畫面規格 N0、N1](../design/zero-to-one-expansion-screens-spec.md)、AI 規格 [F02](../ai/scope-expansion-ai-specs.md)。格式比照 [KICK-api-draft](./KICK-api-draft.md)。
>
> **狀態**：文件規劃期，**尚無程式**。路徑與狀態碼是 INTK 的提議；欄位名依 A.12。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| I1 | 專案草稿在**確認之前不產生 `Project`**；確認時 0→1 走 KICK 的「建立 0→1 專案並登錄研究設定」同一服務（[KICK §3.1](./KICK-api-draft.md) 的模組呼叫），1→100 走 PLAN 的建立專案。INTK 不直接寫 `Project` | 已決（PRD US-013；feature 13） |
| I2 | `ProjectDraft` 建立前沒有專案：`project_id` 為空、只有建立者（`owner`）讀得到；確認後新版本才填 `project_id` 並成為專案成員可見。A.1 要求 `project_id` 的例外需 T101 收斂 | 提議（A.12 未列） |
| I3 | `path` 必選、不預選；未選確認回 422 `validation_failed`，`param=["path"]` | 已決（設計稿 N0） |
| I4 | 使用者輸入與附件 `sensitivity` 預設 `unknown`（只走地端）；人可逐份改標，改標寫人工紀錄（操作者、時間、前後值）；`module:*` 不得改標 | 已決（ADR-003；設計稿 Z5） |
| I5 | 語音：demo 用**錄製回放**，端點收 `replay_id`（預錄資料的代號），回預錄逐字稿；不收音訊串流、不呼叫語音辨識 | 已決（使用者 2026-12-21） |
| I6 | 反問補齊只限 0→1 專案；一次一題；判定條件欄不問、不補、不預填 | 已決（US-014；KICK K6） |
| I7 | 草稿欄位對應 KICK 研究設定七項（`segment`、`problem`、`alternatives`、`need_hypotheses`、`business_hypotheses`、`method`、`decision_criteria`）；每欄 `field_sources[field]`∈{`user`,`ai_inferred`,`empty`}，`ai_inferred` 由程式依 `cited_ids` 是否為空填寫，不採模型自報 | 已決（AI 規格共通規則） |
| I8 | 整理草稿、分析附件、反問每一題都是 CORE `Run`（`task_type`：`intake_organize`、`material_analyze`、`clarify`）；這三個 `task_type` 是 A.12 §9.4 之外的提議，待加入 A.7 列舉 | 提議（待 T101） |
| I9 | 「就照這樣開始」寫入 KICK 的 `KickoffSetup` 新版本（`expected_prev_version`）；**不寫** `criteria_confirmed_*`（只能成員在 S3 勾選） | 已決 |
| I10 | 雲端失敗不自動改走；`available_actions` 另含 `retry_onprem`（人按下，新建 Run，`route_override=onprem`，記錄觸發者）。地端能力不足時回失敗，不改走雲端 | 已決（使用者決定 d）；`available_actions` 擴充為提議 |
| I11 | 建立草稿與確認建立專案是建立層，一律必帶 `Idempotency-Key`（沒帶 422）；編輯用 `expected_prev_version`；Run 任務層鍵含 `project_id`／草稿 id＋`task_type`＋排序後 `input_refs` | 已決（CORE §3.0） |

路徑前綴：`/api/v1`。非成員（含他人草稿）一律 404，與「不存在」回應相同；`X-Demo-User` 切換身分。

**型別化模型（OpenAPI）**：請求都 `extra=forbid`；多給系統欄位（`field_sources`、`analyzed_where`、`created_by`…）回 422。

---

## 2. 物件形狀

### 2.1 ProjectDraft（提議，A.12 未列；版本化）

共同信封（A.1）＋：

| 欄位 | 型別 | 寫入 | 說明 |
| --- | --- | --- | --- |
| `owner_id` | id | 系統 | 建立者；確認前唯一可讀者 |
| `path` | enum{`zero_to_one`,`one_to_hundred`}／null | 一般 | 必選才可確認 |
| `idea_text` | text | 一般 | 成員說出或貼上的想法（語音走轉文字後存此） |
| `input_mode` | enum{`text`,`voice_replay`} | 一般 | 語音＝錄製回放 |
| `name` | text | 一般 | 專案名（AI 可提議，成員可改） |
| `setup` | object | 一般 | KICK 七項欄位的草稿值 |
| `field_sources` | map<field, enum> | **系統**（`computed`） | 每欄來源標記 |
| `turns` | list<{round, question_id, target_field, question, why, answer, skipped}> | 系統（追加） | 反問歷史；不得被任何 `evidence_ids` 引用 |
| `material_refs` | list<ref<SourceMaterial>> | 一般 | 附件 |
| `sensitivity` | enum | **系統**（計算：自身與附件最嚴；人可標「非機敏」降級需人工紀錄） | |
| `project_ref` | ref／null | 系統 | 確認後的專案 |
| `origin` | enum{`human`,`ai_draft`} | 系統 | 整理後未被成員改過的欄位來源由 `field_sources` 表示；物件層 `origin=ai_draft` 直到成員確認的版本 |

### 2.2 SourceMaterial（提議，A.12 未列；版本化）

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

`POST /api/v1/intake/drafts`

* **對應**：FR-INTK-01、02、03；feature 13「用對話說出想法並選擇路徑」。**請求標頭**：`Idempotency-Key`（必帶）。
* **請求**：`{"idea_text": "…", "input_mode": "text"|"voice_replay", "replay_id": "…"?, "path": "zero_to_one"|"one_to_hundred"|null}`。`input_mode=voice_replay` 時 `idea_text` 可省，由 `replay_id` 對應的預錄逐字稿填入。
* **成功**：`201`，回 `ProjectDraft` v1（`setup` 全空）。**不建立 Run、不呼叫模型**，所以成員先檢查轉文字結果、再按「整理」（§3.3）。同鍵同內容重送回 `200` 既有草稿。
* **失敗**：

| 情境 | 狀態碼 | `code` | 備註 |
| --- | --- | --- | --- |
| `idea_text` 空白且非語音 | 422 | `validation_failed` | `param=["idea_text"]` |
| `replay_id` 不存在 | 422 | `validation_failed` | 麥克風不可用的提示由前端處理 |
| 沒帶 `Idempotency-Key` | 422 | `validation_failed` | `param=["Idempotency-Key"]` |
| 同鍵不同內容 | 409 | `version_conflict` | |
| `module:*` 身分 | 403 | `permission_denied` | AI 不建立草稿 |

### 3.2 讀取、編輯草稿

* `GET /api/v1/intake/drafts/{draft_id}`：回最新版；非建立者（確認前）／非成員（確認後）404。
* `PATCH /api/v1/intake/drafts/{draft_id}`：請求 `{"expected_prev_version": n, "path"?, "name"?, "idea_text"?, "setup"?: {…}, "remove_material_ids"?: [...]}`。寫新版；被改寫的欄位 `field_sources` 轉 `user`，清成空字串／空清單的轉 `empty`。前版不是最新回 409 `stale_version`。`setup.decision_criteria` 可由成員寫入（`user`），**請求不得帶 `ai_inferred`**（系統欄位）。
* `GET /api/v1/intake/drafts/{draft_id}/versions`：版本摘要（對應 CORE `list_versions`）。

### 3.3 整理成專案草稿

`POST /api/v1/intake/drafts/{draft_id}/organize`

* **對應**：FR-INTK-05、16。CORE `create_run`（`task_type=intake_organize`，`input_refs`＝草稿目前版本與附件版本；任務層冪等：重複請求回既有 Run，`reused=true`）。佇列 `light`。
* **請求**：`{"expected_prev_version": n}`；選填 `{"route_override": "onprem"}`（僅供「改用地端重試」，I10）。
* **成功**：`202`，`{"run": {"run_id", "status": "RUNNING", "progress": "整理中…"}}`。完成後草稿新增版本：`setup` 欄位由 AI 填入、`field_sources=ai_inferred`（無檔案或回答支撐者）；**判定條件欄永遠不被填**。
* **失敗**：Run 失敗時 `GET /runs/{run_id}` 回 `ERROR`、`error_code`∈{`cloud_model_unavailable`,`local_model_unavailable`,`model_output_invalid`,`timeout`,`budget_exceeded`}，`available_actions`＝`["retry","manual"]`；`cloud_model_unavailable` 時加 `"retry_onprem"`。已輸入內容不遺失。

### 3.4 附件

* `POST /api/v1/intake/drafts/{draft_id}/materials`（`Idempotency-Key` 必帶）：`multipart/form-data`（`kind`=document|audio|image＋檔案）或 JSON `{"kind":"url","url":"…"}`。回 `201 SourceMaterial`（`sensitivity=unknown`、`analysis_status=pending`）並建立一個 `material_analyze` Run（`light`）。檔案過大或格式不支援：該檔 422 `validation_failed`，其他檔不受影響（部分成功）。
* `PUT /api/v1/intake/materials/{material_id}/sensitivity`：`{"expected_prev_version": n, "sensitivity": "exportable"|"unknown"|"sensitive", "reason": "…"}`。寫新版與人工紀錄；`module:*` 403。改標「非機敏」才會讓後續整理與反問可走雲端。
* `GET /api/v1/intake/drafts/{draft_id}/materials`：已分析檔案清單（`kind`、`name`、`sensitivity`、`analysis_status`、`summary`、`analyzed_where`）。對應 FR-INTK-04、11。
* **地端不可用且 `sensitivity∈{unknown,sensitive}`**：Run `ERROR`、`error_code=local_model_unavailable`；`available_actions=["retry","manual"]`，**不含**任何改送雲端。

### 3.5 確認並建立專案

`POST /api/v1/intake/drafts/{draft_id}/confirm`

* **對應**：FR-INTK-06；feature 13「成員確認草稿後才建立專案」。**請求標頭**：`Idempotency-Key`（必帶）。
* **請求**：`{"expected_prev_version": n}`。
* **檢查順序**：人為操作者 → `path` 非空 → 草稿為建立者本人 → 建立專案。0→1：呼叫 KICK 建立並登錄目前已有的欄位（缺的記資料缺口，`criteria_confirmed=false`）；1→100：呼叫 PLAN 建立專案。附件以新版本帶進專案（`project_id` 填入，內容與分級不變）。
* **成功**：`201`，`{"project": {…}, "draft": {…, "project_ref": {…}}, "next": {"route": "/projects/{pid}/kickoff/clarify"|"…S5"}}`；專案 `created_by` 為成員。同鍵同內容重送 `200`，只有一個專案。
* **失敗**：未選路徑 422 `validation_failed`（`param=["path"]`）；草稿已確認過且鍵不同 409 `invalid_state`；`stale_version` 409；`module:*` 403；他人草稿 404。

### 3.6 首頁最近專案（含階段）

`GET /api/v1/intake/recent-projects?limit=…`

* **對應**：FR-INTK-08；feature 13「首頁的最近專案顯示目前階段」。
* **成功**：`200`，`items[]`＝`{project_id, name, path, stage: {key, label, waiting_on}, updated_at}`；`stage` 取自 `GuideService.stage`（GUIDE-1），INTK 不重算。專案階段計算失敗時該列 `stage=null` 並標 `PARTIAL`，其他列照常。只回發問者是成員的專案；沒有專案回 `items=[]`。
* 與 KICK §3.5「列出專案」的關係待 T101（SRS §6.2 #11）。

### 3.7 反問補齊（`clarify_graph`）

> 流程與節點見 [SRS §2.4](../18_srs/07-INTK-conversational-intake.md)。以下端點只是 graph 的 HTTP 面。

* `POST /api/v1/projects/{pid}/clarify/sessions`：開始。請求 `{"draft_id": "…"}`；建立 Run（`task_type=clarify`，`input_refs`＝草稿版本與附件版本）。**0→1 專案才可**；1→100 回 422 `validation_failed`（`param=["path"]`）。回 `202`，`{"run": {…}, "state": {...}}`。同一專案已有進行中的反問 Run 時回既有 Run（任務層冪等）。
* `GET /api/v1/projects/{pid}/clarify/sessions/{run_id}`：目前狀態。
  * `status`：`RUNNING`（AI 整理下一題）／`AWAITING_HUMAN`（等回答）／`ERROR`／`SUCCEEDED`。
  * `question`：`{question_id, round, target_field, text, why, options[], allow_other, allow_skip}`（`AWAITING_HUMAN` 時才有；一次至多一題）。
  * `gaps_remaining`：還缺的欄位清單（程式算）；`draft_ref`：草稿目前版本；`available_actions`。
* `POST /api/v1/projects/{pid}/clarify/sessions/{run_id}/answer`：請求 `{"question_id": "…", "expected_prev_version": n, "answer": {"choice_id"?: "…", "other_text"?: "…", "skip"?: true}}`。對應 CORE `resume_run`（`decision_ref`＝該題 `turn` 版本）；題目已被新版取代回 409 `stale_version`；Run 不在 `AWAITING_HUMAN` 回 409 `invalid_state`。回 `202`。節點層冪等鍵 `run_id`＋`apply_answer`＋`round`，重送同一答案不重複寫版本。
* `PATCH` 草稿欄位用 §3.2（成員隨時可改；改完下一輪以 `round+1` 續跑）。
* `POST /api/v1/projects/{pid}/clarify/sessions/{run_id}/finish`：「就照這樣開始」。請求 `{"expected_prev_version": n, "confirm_missing": true|false}`；仍有 `empty` 欄位時 `confirm_missing` 必須為 `true`（對應確認對話框列出缺的欄位），否則 422 `confirmation_required`（`param=["confirm_missing"]`，回應列出缺的欄位）。成功：呼叫 KICK 編輯寫 `KickoffSetup` 新版本（`expected_prev_version`；前版不變）；回 `200`，`{"setup": {"version": n+1, …}, "next": {"route": "/projects/{pid}/kickoff#criteria-confirm"}}`。**不寫** `criteria_confirmed_*`。
* `POST /api/v1/projects/{pid}/clarify/sessions/{run_id}/retry-onprem`：「改用地端重試」。僅 `error_code=cloud_model_unavailable` 的 Run 可用，否則 409 `invalid_state`；建立新 Run（`route_override=onprem`、`triggered_by`＝操作者）；`202`。**永遠不產生外部呼叫**。
* **失敗碼**：`invalid_state`、`stale_version`、`not_found`、`validation_failed`，以及 Run 的 `error_code`（同 §3.3）。

---

## 4. 與 SRS 的對照（驗收追溯）

| FR | 端點 | 驗收重點 |
| --- | --- | --- |
| FR-INTK-01、02 | §3.1 | 草稿建立不呼叫模型；語音只收 `replay_id` |
| FR-INTK-03 | §3.1、§3.5 | 未選路徑確認 422 |
| FR-INTK-04、11、07 | §3.4 | 四種附件、分級、`analyzed_where`；未知／機敏外部呼叫＝0 |
| FR-INTK-05 | §3.3 | 整理後專案數不變；判定條件欄不被填 |
| FR-INTK-06 | §3.5 | 確認才建立；冪等 |
| FR-INTK-08 | §3.6 | `stage` 取自 GUIDE |
| FR-INTK-09、10、15、17 | §3.7 | 一次一題；`field_sources`；重啟接續；檢查器 |
| FR-INTK-12、13 | §3.7 `finish` | 新版本、不寫 `criteria_confirmed_*` |
| FR-INTK-14 | §3.3、§3.7 `retry-onprem` | 不自動改走；新 Run 記觸發者 |
| FR-INTK-16 | Run 回應 | 心跳與失敗通知（CORE 缺口） |

---

## 5. 之後（只列名稱與待決）

* 附件分析的批次與進度推播（WS `runs/{id}/events`）。
* 1→100 草稿確認後的 PLAN 預填欄位（PLAN 負責，欄位待定）。
* 對話歷史的保存期限（Q-005）。

---

## 6. 待確認與差異

1. **提議，A.12 未列；待 T101**：`ProjectDraft`、`SourceMaterial`、`task_type`（`intake_organize`、`material_analyze`、`clarify`）、`available_actions` 的 `retry_onprem`。
2. `ProjectDraft` 建立前沒有 `project_id`（I2）：A.1 信封例外與讀取權限規則待 T101。
3. KickoffSetup 需標示 AI 推測欄位（提議系統欄位 `ai_inferred_fields`），否則寫入 KICK 後失去標示；KICK 屬既有 API 草案，本批不改。
4. 設計稿 N1 預標 AI 推測的判定條件，與 KICK K6 衝突；本檔不預填。
5. CORE 沒有 Run 心跳與失敗通知（D2-1、D2-2）；狀態名沿用 CORE 現行（`RUNNING`、`AWAITING_HUMAN`、`ERROR`）。
6. 附件類型與大小上限、網址擷取、預算、反問題數上限（假設）待確認。
7. 與 [GUIDE-api-draft](./GUIDE-api-draft.md) 的關係：階段讀取用 `GuideService.stage`；「AI 面板決策按鈕＋二次確認」（Q-007）對 `confirm`／`finish` 的 `confirmation` 欄位要求，見 GUIDE 外框草案。本檔兩個動作不屬決策級（不記錄判定、核可或決策），暫不要求 `confirmation`，由 PM 確認。
