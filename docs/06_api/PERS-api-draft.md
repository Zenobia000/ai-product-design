# PERS AI 人設與辯論端點草案（PERS-1～5）

> **版本:** v0.1 草稿 | **任務:** T102（工程開發1） | **語域:** L3（工程）
>
> **模組邊界：提議**（代碼與邊界由架構師 T101 收斂）。
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A.12](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) 第 5～8 點（`SyntheticPersona`、`DebateSession`、`Hypothesis`）、第 10 點（路由欄位）；A.12 與 A.1～A.11 衝突時以後者為準。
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
| P4 | 人審點（再辯／改題目／結束）以 `POST /debates/{id}/review` 表達；它內部呼叫 CORE 的恢復機制。CORE `resume_run` 目前要 `decision_ref`（把關決策），辯論的「再辯一輪」不是決策 → 見 §6 #1 | 提議，待 T101 |
| P5 | 路由：`SyntheticPersona`／`DebateSession` 的 `sensitivity` 為計算結果（取 `grounding_refs` 最嚴）；`exportable` 才可走雲端；失敗不自動改走；雲端失敗後人可按「改用地端重試」＝新 Run `route_override=onprem`（記錄觸發者） | 已決（使用者 d；A.12 §10） |
| P6 | 建立 v1 必帶 `Idempotency-Key`（建立層）；產生人設與辯論走任務層冪等（`project_id`＋`task_type`＋排序後 `input_refs`） | 已決（CORE §3.0） |
| P7 | 決策級的人按動作（開始辯論之外：勾選假設）要求 `confirmation`（Q-007 二次確認，共用設計 §6）：缺少回 422 `confirmation_required` | 提議 |
| P8 | 非成員、他案、不存在一律 404 `not_found`；demo 不分角色（CORE §2.1） | 已決 |

＊`reference_type_invalid`：CORE §4.2 沒有獨立碼，A.12 說「沿用 CORE 的引用類型錯誤」，實作時以 CORE 現行碼為準（現為 `validation_failed`＋`param`），見 §6 #2。

**新增 TaskType（提議）**：`persona_generate`、`debate_round`（A.12 §9.4 已列）、`debate_converge`；佇列：`light`（人設產生、單輪發言）、`heavy`（收斂）。

路徑前綴：`/api/v1`。

---

## 2. 物件形狀

### 2.1 SyntheticPersona（A.12 §5；版本化）

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| 共同信封 | — | `id`、`version`、`project_id`、`created_by`（`module:pers`）、`created_at`、`sensitivity`（計算結果）、`origin=ai_draft` |
| `purpose` | enum{debate, usability_test} | 本模組固定 `debate` |
| `profile` | object | `name`（代稱）、`background`、`goals`、`pains`、`voice` |
| `grounding_refs` | list<ref> | ≥1；痛點群或證據（PAIN 的 `PainPointCluster`） |
| `spot_checks` | list<ref<PersonaSpotCheck>> | 只由人加（新版本）；提議，A.12 未列物件名 |
| `calibration`（推算，回應附上） | enum{uncalibrated, calibrated} | 不存；門檻待確認，目前只回 `uncalibrated`＋`spot_check_count` |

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

### 2.3 PersonaSpotCheck（提議，A.12 未列；人工紀錄）

`{id, version, persona_ref, items[{item_id, persona_turn_ref, real_quote_ref, label: like|unlike, reason?}], created_by(人), created_at}`。`real_quote_ref` 指向真人 `Evidence`（`human_observation` 或 `survey_response`）；沒有真人引述時該項不產生。`created_by` 必須是人；寫入後不可改，要改新增一版。

### 2.4 Hypothesis（A.12 §8，節錄）

`{statement, source_refs[{ref, point_id?}], validation_plan: survey|interview_guide|none, status, created_by(人)}`。

---

## 3. 端點

### 3.1 產生人設

`POST /api/v1/projects/{pid}/personas/generate`（202；重複 200 `reused=true`）

* 標頭：`Idempotency-Key`（必填）。
* 請求：`{"selection_ref": {"id","version"}, "count": 3}`（`selection_ref` 為 PAIN 的 `PainSelection`；`count` 可省，預設待確認，≥2）。
* 回應：`{"run": {run_id, status, task_type:"persona_generate", queue:"light"}}`。完成後 `GET /runs/{id}` 的結果含 `persona_refs`。
* 錯誤：`409 invalid_state`（沒有 `PainSelection`；`message` 導向痛點頁）；`422 validation_failed`；`cloud_model_unavailable`／`local_model_unavailable`／`model_output_invalid` 以 `Run.error_code` 回（不是 HTTP 錯誤）。
* 規則：名稱與種子真人姓名相同者由檢查器拒絕並重產（最多次數待確認）；`grounding_refs` ≥1。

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

* 請求：`{"decision": "another_round"|"revise_topic"|"close", "topic_text"?: "…", "expected_prev_version": n}`。
* 規則：run 必須在 `AWAITING_HUMAN`，否則 `409 invalid_state`；`expected_prev_version` 不是最新 → `409 stale_version`；`revise_topic` 必帶新 `topic_text`（輪次重編 1、舊版保留）；`another_round` 不得超過上限的規則待確認（§6 #3）；記錄操作者與時間（人工紀錄，不是 `module:*`）。回應：`{"run": {…}, "debate": {…}}`。
* 冪等：同一 `(debate_id, version, decision)` 重送回同一結果，不多開一輪。

### 3.6 失敗後重試與改用地端

沿用 CORE：`POST /api/v1/runs/{run_id}/fallback` body `{"fallback":"retry"|"manual"}`。

* **改用地端重試**（新增，提議）：`POST /api/v1/runs/{run_id}/retry-onprem`（人按下；只有 `error_code=cloud_model_unavailable` 的 `ERROR` run 可用；建立新 Run，`route_override=onprem`，`triggered_by`＝操作者）。其他狀態 `409 invalid_state`；輸入含 `exportable` 以外時本來就是地端，不適用（回 `409 invalid_state`，message 說明）。屬 CORE 通用端點，待 T101 決定歸屬（§6 #4）。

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
| 1 | `resume_run` 需要 `decision_ref`，辯論人審點的「再辯一輪／改題目」不是把關決策 | 提議：`resume_run` 擴充為可帶 `resume_payload`（人審選擇）；或以 PERS 自己的端點內部恢復。待 T101／CORE |
| 2 | 「引用類型錯誤」碼：CORE §4.2 沒有獨立碼 | 暫以 `validation_failed`＋`param`；是否新增 `reference_type_invalid` 待 T101 |
| 3 | `another_round` 是否可超過 `max_rounds`（人再多辯一輪） | 提議：可，但每次由人明確按；上限待確認（ADR-015 §5.3） |
| 4 | `retry-onprem` 為通用能力，歸 CORE 或各模組 | 待 T101；PAIN、SURV、CNPT、PROT 共用 |
| 5 | `Hypothesis` 的擁有模組與端點（PERS、SURV、DIRC 都會用） | 提議歸 PERS 寫入、他模組讀取；待 T101 |
| 6 | `PersonaSpotCheck`、`topic_text`、`closed`、`agreed` 為提議名／欄位，A.12 未列 | 待 T101 併入 A.12 |
| 7 | 新 TaskType `persona_generate`、`debate_converge` | 待 A.7 列舉更新 |
| 8 | 勾選假設與「結束」是否寫入決策紀錄（US-027）；物件名由 T103 定 | 跨模組待決 |
| 9 | 心跳與失敗通知欄位 CORE 尚無（D2-1、D2-2） | 待 T101／T99 |
| 10 | 分歧紀錄：無與 T103 的命名分歧（本檔只用 A.12 名稱＋上述提議名） | — |
