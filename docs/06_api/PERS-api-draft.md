# PERS AI 人設與辯論端點草案（PERS-1～5）

> **版本:** v0.1 草稿 | **任務:** T102（工程開發1） | **語域:** L3（工程）
>
> **模組邊界：提議**（代碼與邊界由架構師 T101 收斂）。
>
> **T102b 對齊（依 T99c 定案，A.12 第 19 點、ADR-006 §6）**：佇列改為依路由的 `cloud`／`local_gpu`；人審點為 `awaiting_kind=human_input`，經 `resume_run` 帶 `resume_payload`，不需 `decision_ref`、不產生 Decision；`confirmation` 引用 CORE 共用檢查；`retry-onprem` 引用 CORE 通用端點；`PersonaSpotCheck`、TaskType 已列入 A.12 第 19.4、19.8 點；可用真人證據＝`human_observation`＋`survey_response`。
>
> **T107 對齊（依 A.12 第 20 點）**：①「已校準」＝`grounding_refs` 至少 1 筆通過可用證據函式（含 `survey_response`），推算不存；`PersonaSpotCheck` 不屬校準，只供概念書相似度報告；`grounding_refs` 必填但可為空（20.4）；②`interview_guide` 排程改引用 `InterviewGuide`（INTV，0→1 與 1→100 共用，A.12 第 20.1 點）；③`persona_generate` 以 `SyntheticPersona.purpose` 區分辯論／受測，兩路徑共用（20.3）；④`retry-onprem` 任務層冪等鍵加 `route_override`、`retry_of`（20.6）；⑤拿掉 `record_human_action` 佔位。
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A.12](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) 第 5～8 點（`SyntheticPersona`、`DebateSession`、`Hypothesis`）、第 10 點（路由欄位）、第 19.4～19.8 點（`PersonaSpotCheck`、二次確認、`retry-onprem`／`awaiting_kind`、TaskType）；A.12 與 A.1～A.11 衝突時以後者為準。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)——錯誤格式（§4）、冪等四層（§3.0）、`create_run`／`get_run`（§3.1、§3.2）、`resume_run`（§3.7）、`choose_fallback`（§3.8）。本檔不重寫。
> * 需求：[07-PERS SRS](../18_srs/07-PERS-persona-debate.md)、[feature 16](../03_bdd/features/16-persona-debate.feature)、[ADR-015](../04_adr/ADR-015-synthetic-persona-and-debate-contract.md)、[AI 規格 F04](../ai/scope-expansion-ai-specs.md)、[畫面規格 N3](../design/zero-to-one-expansion-screens-spec.md)。格式比照 [KICK-api-draft](./KICK-api-draft.md)。
>
> **狀態**：只有草案，無程式。路徑與狀態碼是提議。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| P1 | 人設、辯論都是 AI 產物：`origin=ai_draft`，**不能**出現在任何 `evidence_ids`／`cited_evidence_ids`（型別擋，錯誤碼沿用 CORE 引用類型錯誤 `reference_type_invalid`＊） | 已決（ADR-015 §3.2） |
| P2 | `Hypothesis` 只能由人建立：`created_by` 必須是使用者，`create_v1_by_module` 拒絕（A.12 §8） | 已決（A.12，提議中） |
| P3 | 辯論一輪一個 Run（`task_type=debate_round`）；整場由 `debate_graph` 編排（SRS §2.4）；每輪寫 `DebateSession` 新版本，寫入帶 `expected_prev_version` | 提議（A.12 §6） |
| P4 | 人審點（再辯／改題目／結束）以 `POST /debates/{id}/review` 表達；它內部呼叫 CORE `resume_run`，此點 `Run.awaiting_kind=human_input`：帶 `resume_payload`＋`expected_prev_version`，不需 `decision_ref`，**不是把關決策、不產生 Decision**（A.12 第 19.7 點） | 已決（A.12 第 19.7 點） |
| P5 | 路由：`SyntheticPersona`／`DebateSession` 的 `sensitivity` 為計算結果（取 `grounding_refs` 最嚴）；`exportable` 才可走雲端；失敗不自動改走；雲端失敗後人可按「改用地端重試」＝新 Run `route_override=onprem`（記錄觸發者） | 已決（使用者 d；A.12 §10） |
| P6 | 建立 v1 必帶 `Idempotency-Key`（建立層）；產生人設與辯論走任務層冪等（`project_id`＋`task_type`＋排序後 `input_refs`） | 已決（CORE §3.0） |
| P7 | 決策級的人按動作（勾選假設成 `Hypothesis`）引用 **CORE 共用二次確認檢查**（A.12 第 19.6 點）：請求必帶 `confirmation:{acknowledged:true, shown_evidence_refs, unverified_count}`；缺或 `acknowledged`≠true → 422 `confirmation_required`；與伺服端重算不符 → 409 `confirmation_mismatch`。再辯／改題目／結束屬 `human_input`，不是決策級，不要求 | 已決（A.12 第 19.6 點） |
| P8 | 非成員、他案、不存在一律 404 `not_found`；demo 不分角色（CORE §2.1） | 已決 |

＊`reference_type_invalid`：CORE §4.2 沒有獨立碼，A.12 說「沿用 CORE 的引用類型錯誤」，實作時以 CORE 現行碼為準（現為 `validation_failed`＋`param`），見 §6 #2。

**TaskType**（A.12 第 19.8 點已列）：`persona_generate`、`debate_round`、`debate_converge`。**佇列依路由決定、不依 task_type**（ADR-006 §6.1）：受理時依 ADR-003 R2 算路由，可外送→`cloud`，機敏或未知、或人按「改用地端重試」→`local_gpu`。

路徑前綴：`/api/v1`。

---

## 2. 物件形狀

### 2.1 SyntheticPersona（A.12 §5；版本化）

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| 共同信封 | — | `id`、`version`、`project_id`、`created_by`（`module:pers`）、`created_at`、`sensitivity`（計算結果）、`origin=ai_draft` |
| `purpose` | enum{debate, usability_test} | 本模組固定 `debate` |
| `profile` | object | `name`（代稱）、`background`、`goals`、`pains`、`voice` |
| `grounding_refs` | list<ref> | 必填但可為空（A.12 第 20.4 點）；痛點群或證據（PAIN 的 `PainPointCluster`；痛點群只收貼文與評價）。可引用非證據來源，但只有通過可用證據函式者讓人設「已校準」 |
| `spot_checks` | list<ref<PersonaSpotCheck>> | 只由人加（新版本）；物件見 A.12 第 19.4 點 |
| `calibration`（推算，回應附上） | enum{uncalibrated, calibrated} | 不存；`grounding_refs` 中至少 1 筆通過可用證據函式（`human_observation`＋`survey_response`）＝`calibrated`，否則 `uncalibrated`（A.12 第 20.4 點）；`spot_check_count` 只是抽查次數，**不影響**校準；`grounding_refs` 空時回 `no_human_data=true`，畫面標「未校準（沒有真人資料）」 |

### 2.2 DebateSession（A.12 §6；版本化，每輪一版）

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| `persona_refs` | list<ref> | ≥2 |
| `topic_refs` | list<ref> | 痛點群 ref（A.12） |
| `topic_text`（提議） | text | 人訂或人確認的辯論題目 |
| `turns` | list<{turn_id, round, persona_ref, stance, text, responds_to[], cited_refs[], ai_inferred}> | 系統追加；`stance`∈{support, oppose, neutral} |
| `stance_spectrum` | list<{persona_ref, position}> | **計算結果**（程式依 `turns` 統計）；另附 `matrix`（人設×輪次→立場）給表格 |
| `unresolved_points` | list<{point_id, text, route_to, from_turn_ids[]}> | **計算結果**；`route_to`∈{survey, interview_guide} |
| `agreed` | list<{text, from_turn_ids[]}> | 計算結果；無引用者不進 |
| `max_rounds` | int | 預設待確認 |
| `closed`（提議） | bool | 人按結束後的新版本為 true |

### 2.3 PersonaSpotCheck（A.12 第 19.4 點；人工紀錄；欄位以本檔為準）

`{id, version, persona_ref, items[{item_id, persona_turn_ref, real_quote_ref, label: like|unlike, reason?}], created_by(人), created_at}`。`real_quote_ref` 指向真人 `Evidence`（`human_observation` 或 `survey_response`）；沒有真人引述時該項不產生。`created_by` 必須是人；寫入後不可改，要改新增一版。

### 2.4 Hypothesis（A.12 §8，節錄）

`{statement, source_refs[{ref, point_id?}], validation_plan: survey|interview_guide|none, interview_guide_ref?（ref<InterviewGuide>，人把假設排進某版訪綱時回填，A.12 第 20.1 點；本模組不寫訪綱）, status, created_by(人)}`。

---

## 3. 端點

### 3.1 產生人設

`POST /api/v1/projects/{pid}/personas/generate`（202；重複 200 `reused=true`）

* 標頭：`Idempotency-Key`（必填）。
* 請求：`{"selection_ref": {"id","version"}, "count": 3}`（`selection_ref` 為 PAIN 的 `PainSelection`；`count` 可省，預設待確認，≥2）。
* 回應：`{"run": {run_id, status, task_type:"persona_generate", queue:"cloud"|"local_gpu"（依路由）}}`。完成後 `GET /runs/{id}` 的結果含 `persona_refs`。
* 錯誤：`409 invalid_state`（沒有 `PainSelection`；`message` 導向痛點頁）；`422 validation_failed`；`cloud_model_unavailable`／`local_model_unavailable`／`model_output_invalid` 以 `Run.error_code` 回（不是 HTTP 錯誤）。
* 規則：名稱與種子真人姓名相同者由檢查器拒絕並重產（最多次數待確認）；`grounding_refs` 可為空（空者 `calibration=uncalibrated`、`no_human_data=true`）。`purpose` 由請求帶入：辯論人設 `debate`；1→100 的 `usability_test` 共用同一任務種類（歸 1→100 模組，本檔只負責 `debate`）。

### 3.2 讀人設

* `GET /api/v1/projects/{pid}/personas` → `{items:[SyntheticPersona…]}`（最新版，含 `calibration`、`spot_check_count`）。
* `GET /api/v1/projects/{pid}/personas/{id}`（`?version=`）。

### 3.3 開始辯論

`POST /api/v1/projects/{pid}/debates`（202；重複 200）

* 標頭：`Idempotency-Key`（必填）。
* 請求：`{"persona_refs":[{"id","version"}…], "topic_text":"…", "topic_refs":[…], "max_rounds":3}`（`max_rounds` 可省）。
* 回應：`{"debate": {id, version:1, …}, "run": {run_id, status:"RUNNING", task_type:"debate_round"}}`。
* 規則：開始辯論是人按下的動作；`persona_refs` 必須全屬本專案、≥2。任務層冪等＝同題目同人設版本只一個進行中的 run。
* 錯誤：`409 invalid_state`（人設不足、已有進行中的辯論 run 且輸入不同）；`422 validation_failed`。

### 3.4 讀辯論與進度

* `GET /api/v1/projects/{pid}/debates/{id}`（`?version=`；預設最新）→ `DebateSession` ＋ `run`（`status`、`progress`、`round`、`max_rounds`、`available_actions`）＋ `stance_matrix`。
* `GET /api/v1/projects/{pid}/debates/{id}/versions` → 對應 CORE `list_versions`，新到舊（每輪一版）。
* 狀態對照：`RUNNING`＝模擬中；`AWAITING_HUMAN`＝等 PM 決定；`PARTIAL`＝某輪失敗或發言被移除（回應附 `dropped_turns:[{persona_ref, reason}]`）；`ERROR`＝失敗，見 `error_code`；`DONE`＝已 `closed`。

### 3.5 人審：再辯／改題目／結束

`POST /api/v1/projects/{pid}/debates/{id}/review`

* 請求：`{"decision": "another_round"|"revise_topic"|"close", "topic_text"?: "…", "expected_prev_version": n}`；伺服端轉成 CORE `resume_run` 的 `resume_payload`（`awaiting_kind=human_input`）。
* 規則：run 必須在 `AWAITING_HUMAN` 且 `awaiting_kind=human_input`，否則 `409 invalid_state`；`expected_prev_version` 不是最新 → `409 stale_version`；`revise_topic` 必帶新 `topic_text`（輪次重編 1、舊版保留）；`another_round` 不得超過上限的規則待確認（§6 #3）；記錄操作者與時間（人工紀錄，不是 `module:*`）。回應：`{"run": {…}, "debate": {…}}`。
* 冪等：同一 `(debate_id, version, decision)` 重送回同一結果，不多開一輪。

### 3.6 失敗後重試與改用地端

沿用 CORE：`POST /api/v1/runs/{run_id}/fallback` body `{"fallback":"retry"|"manual"}`。

* **改用地端重試**：引用 CORE 通用端點 `POST /api/v1/runs/{run_id}/retry-onprem`（A.12 第 19.7 點；PAIN、SURV、CNPT、PROT 同用，各模組不另設路徑）：人按下；只有 `error_code=cloud_model_unavailable` 的 `ERROR` run 可用，否則 `409 invalid_state`；建立新 Run（`route_override=onprem`，`created_by`＝操作者）；進 `local_gpu`。輸入含非 `exportable` 時本來就走地端，不會有此錯誤碼。**任務層冪等鍵**＝hash(`project_id`, `task_type`, 排序後 `input_refs`, `route_override`, `retry_of`)，`retry_of`＝被重試的原 run（Run 新欄位）：連按同一個重試回傳同一個新 Run；對失敗的重試 Run 再按，`retry_of` 不同、可再開一個（A.12 第 20.6 點）。

### 3.7 AI 推測不可當證據的拒絕（P1）

不新增端點。在任何接受 `evidence_ids`／`cited_evidence_ids` 的寫入（Judgment、Decision、Hypothesis `evidence_ids`、ConceptBook 的真人證據欄…）收到指向 `SyntheticPersona`、`DebateSession` 的 ref：回 `422`，`code` 沿用 CORE 引用類型錯誤，`param` 為欄位，`message`＝「這是 AI 推測，需以真人資料驗證」。測試：每個接受證據欄的端點各一條契約測試（FR-PERS-08）。

### 3.8 抽查「像不像真人」

* `POST /api/v1/projects/{pid}/personas/{id}/spot-check-samples`（建立抽樣；`Idempotency-Key`）→ 回 `{"sample_id", "items":[{item_id, persona_statement, real_quote}]}`：後端隨機抽 5 則（假設）人設發言，各配 1 則同痛點群真人引述（`Evidence`），**打亂順序且不標哪個是 AI**；真人引述不足時 `items` 減少並回 `insufficient_real_quotes:true`；沒有任何真人引述回 `409 invalid_state`（「真人不足，無法比對」）。
* `POST /api/v1/projects/{pid}/personas/{id}/spot-checks`（記錄；`Idempotency-Key`）請求：`{"sample_id", "labels":[{"item_id","label":"like"|"unlike","reason"?}]}`；回 `201 PersonaSpotCheck`，並寫 `SyntheticPersona` 新版本（`spot_checks` 加入；`expected_prev_version`）。`created_by`＝操作者；`module:*` 拒絕。
* `GET /api/v1/projects/{pid}/personas/{id}/spot-checks` → 列表＋彙整 `{like_count, total}`（計算結果；供 CNPT 相似度報告讀取）。

### 3.9 沒談攏的點轉待驗證假設

`POST /api/v1/projects/{pid}/hypotheses`（`Idempotency-Key` 必填）

* 請求：`{"statement": "…", "source_refs":[{"ref":{"id":"<debate>","version":n}, "point_id":"p1"}], "validation_plan":"survey"|"interview_guide", "confirmation":{"acknowledged":true,"shown_evidence_refs":[…],"unverified_count":n}}`。
* 規則：`created_by`＝操作者，不接受請求自帶；`module:*` → `403/404`（沿用 CORE 人工紀錄規則）；`source_refs` 的 `point_id` 必須存在於該 `DebateSession` 版本的 `unresolved_points`；一個 point 只能轉一次（再轉 `409 invalid_state`，改用編輯）；`statement` 預設帶入 point 文字，人可改。缺 `confirmation` → `422 confirmation_required`。
* 回應：`201 Hypothesis`（v1，`status=未驗證`）。
* `GET /api/v1/projects/{pid}/hypotheses`、`GET …/{id}`（此兩支歸 Hypothesis 的擁有模組；SURV 草擬題目時讀取，見 §6 #5）。

---

## 4. 與 SRS 的對照（驗收追溯）

| FR | 端點 | 備註 |
| --- | --- | --- |
| FR-PERS-01、02、03 | 3.1、3.2 | 阻擋 `409 invalid_state`；名稱檢查；任務層冪等 |
| FR-PERS-04、05 | 3.3、3.4 | 光譜為計算結果 |
| FR-PERS-06 | 3.5 | 再辯／改題目／結束 |
| FR-PERS-07 | 3.4（resume 後讀 versions） | 續跑由 graph checkpoint；整合測試驗 |
| FR-PERS-08、09 | 3.7、2.1、2.2 | 型別擋；`origin=ai_draft` |
| FR-PERS-10、11 | 3.4（`dropped_turns`、`PARTIAL`） | |
| FR-PERS-12 | 3.6、P5 | 路由與改用地端重試 |
| FR-PERS-13 | 3.9 | |
| FR-PERS-14、15 | 3.8 | |

---

## 5. 之後再做（只列名稱）

* PERS 的 WebSocket 進度事件（沿用 CORE run events，待 T101）。
* `usability_test` 用途人設（T103，F09）。
* AI 提議修改人設或辯論題目：不在 GUIDE 可修改對象內（使用者 b 只加問卷題目與概念書）。

---

## 6. 待確認與差異

| # | 項目 | 說明 |
| --- | --- | --- |
| 1 | `resume_run` 帶 `resume_payload`、`Run.awaiting_kind`∈{`decision_gate`,`human_input`}：辯論人審點屬 `human_input` | 已決（A.12 第 19.7 點）；程式期落實 |
| 2 | 「引用類型錯誤」碼：CORE §4.2 沒有獨立碼 | 暫以 `validation_failed`＋`param`；是否新增 `reference_type_invalid` 待 T101 |
| 3 | `another_round` 是否可超過 `max_rounds`（人再多辯一輪） | 提議：可，但每次由人明確按；上限待確認（ADR-015 §5.3） |
| 4 | `retry-onprem` 為 CORE 通用端點（A.12 第 19.7 點）；冪等鍵含 `route_override`、`retry_of`（第 20.6 點） | 已決 |
| 5 | `Hypothesis` 的擁有模組與端點（PERS、SURV、DIRC 都會用） | 提議歸 PERS 寫入、他模組讀取；擁有者仍待 T101（`Hypothesis` 的 `validation_plan=interview_guide` 排進訪綱歸 INTV，見第 20.1 點） |
| 6 | `PersonaSpotCheck` 已列入 A.12 第 19.4 點；`topic_text`、`closed`、`agreed` 為提議欄位 | 欄位待 T101 併入 A.12 |
| 7 | TaskType `persona_generate`、`debate_converge` | 已決（A.12 第 19.8 點） |
| 8 | 勾選假設與「結束」是否寫入決策紀錄（US-027）；物件名由 T103 定 | 跨模組待決 |
| 9 | 心跳（15 秒×3，假設）與失敗通知已由 ADR-006 §6.2 決定；CORE 欄位與通知待程式期 | 已決；實作待程式期 |
| 10 | 分歧紀錄：無與 T103 的命名分歧（本檔只用 A.12 名稱＋上述提議名） | — |
