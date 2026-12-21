# SYNT AI 受測人設與內測視覺化端點草案（F09、F10）

> **版本:** v0.1 草稿 | **任務:** T103 | **語域:** L3（工程）
>
> **依據與權威**：
> * 需求：[02-SYNT SRS](../18_srs/02-SYNT-ai-test-personas-and-pretest-visualization.md)（FR-SYNT-01～14）、[BDD 21、22](../03_bdd/features/21-ai-test-personas.feature)、PRD US-021、US-022。
> * 物件名與欄位：[ADR-004 附錄 A.12](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) 第 5 點 `SyntheticPersona`、第 7 點 `SyntheticTestRun`、第 2 點 `PrototypeVersion.screens／hotspots`；規則 [ADR-015](../04_adr/ADR-015-synthetic-persona-and-debate-contract.md)。**A.12 是提議中**，與上文衝突時以上文為準。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)（版本寫入、判重鍵 §3.0、錯誤格式 §4）與 [CORE-3 編排草案](./CORE-3-orchestration-api-draft.md)（續跑、心跳、通知、改用地端重試）。形式比照 [PREC-api-draft](./PREC-api-draft.md)。
> * AI 輸出：[AI 規格 F09、F10](../ai/scope-expansion-ai-specs.md)。
>
> **狀態**：**只有草案**，程式未動（docs-only 階段）。**模組邊界：提議**（架構師 T101）。路徑與狀態碼是 SYNT 的提議。本輪沒有任何 AI 行為實測過。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| S1 | **demo 不分角色**：同專案成員都能建立與查看；他案帳號一律 404 | 已決（使用者 2026-12-21） |
| S2 | 建立 v1 必須帶 `Idempotency-Key`（人手動建立人設、觀察表）；由 run 產生的物件走任務層與節點層冪等（A.12 通則） | 已決（PM） |
| S3 | **開始內測由人按下**；沒有任何系統自動開始內測的路徑；啟動者與時間可查 | FR-SYNT-06 |
| S4 | 人設、內測、觀察表**型別上不能當證據**：放進任何 `evidence_ids`、`cited_evidence_ids` 一律被拒（引用類型錯誤，沿用 CORE 的 `validation_failed`，`param` 指出欄位） | A.12「不能當決策證據」；FR-SYNT-05 |
| S5 | 人設分級與內測分級＝輸入中最嚴一級（機敏與未知只走地端）；分級是**計算結果**，人工只能改來源資料的分級 | A.12 第 10 點；ADR-003 R3 |
| S6 | 校準狀態（已校準／未校準）、問題信心（高／低）都是**讀取時推算**，不存 | ADR-004 D6；FR-SYNT-03、12 |
| S7 | 熱點、點擊、路徑、卡住次數、完成率由程式從 `sessions` 算；模型不寫數字；`hotspot_id` 只能是當下畫面的熱區（schema enum 限制） | AI 規格 F10；FR-SYNT-08 |
| S8 | 雲端失敗不自動改走地端；地端失敗不改走雲端；只有人可按「改用地端重試」 | CORE-3 §4 |
| S9 | 他案人設或原型版本被引用 → `reference_not_found`（不洩漏存在） | CORE §4.2 |

路徑前綴：`/api/v1/projects/{project_id}`。

---

## 2. 物件形狀

### 2.1 SyntheticPersona（A.12 第 5 點，版本化）

| 欄位 | 說明 | 來源 |
| --- | --- | --- |
| 共同信封 | `id`、`version`、`project_id`、`created_by`（`module:synt` 或人）、`created_at`、`sensitivity`（計算結果）、`origin=ai_draft`（人手動建立者 `human`） | A.1、A.12 |
| `purpose` | 固定 `usability_test`（辯論用 `debate` 屬 0→1） | A.12 |
| `test_plan_ref` | 依據的測試計畫版本（**正式欄位**，`purpose=usability_test` 時**必填**；ADR-004 A.12 第 20.8 點） | A.12 第 20.8 點 |
| `profile` | `{name, background, goals[], pain_points[], style}`；`name` 是描述性稱呼，不用真人姓名 | A.12；畫面規格 A1 |
| `grounding_refs` | 依據：`ref<Evidence>`（真人證據）或痛點群等非證據來源；**必填但可為空**（沒有真人資料仍可建立，標「未校準（沒有真人資料）」）；非證據來源不讓人設變成已校準 | ADR-004 A.12 第 20 點.4 |
| `spot_checks` | 人工抽查紀錄參照（只由人加入新版本）；SYNT 暫不使用，保留給辯論人設 | A.12 |

**推算（只在回應出現）**：`calibration`（`calibrated`／`uncalibrated`）＝`grounding_refs` 中是否有 ≥1 筆**可用真人證據**（已定，ADR-004 A.12 第 20 點.4）（共用函式 `is_usable`，含專家問卷回覆 `survey_response`，kind ∈ {human_observation, survey_response}、`usable`、未撤回；0→1 與 1→100 一律適用，ADR-004 A.12 第 19.1 點）；`calibration_basis[]`＝算進去的證據 ref；`ungrounded`（bool）＝沒有任何 `ref<Evidence>`。證據之後被撤回，下次讀取就變 `uncalibrated`。**注意**：`spot_checks` 不屬校準（ADR-004 A.12 第 20 點.4，抽查只用於概念書相似度報告）。

### 2.2 SyntheticTestRun（A.12 第 7 點，版本化、寫入即固定）

| 欄位 | 說明 | 寫入 |
| --- | --- | --- |
| `run_id` | `task_type=synthetic_test` 的 run | 系統 |
| `persona_refs`、`prototype_version_ref`、`test_plan_ref` | 輸入的固定版本 | 一般 |
| `sessions[]` | 每位人設：`{persona_ref, status(ok／gave_up／step_limit／failed), failure_code?, steps[]}`；`steps[]`＝`{step_id, t, screen_id, action(click／give_up／done), hotspot_id?, think_aloud, stuck}` | 系統 |
| `heatmap` | 每個畫面的 `{screen_id, cells[{hotspot_id, name, stuck_persona_count, click_count}]}` | **計算結果** |
| `findings[]` | `{finding_id, location{screen_id, hotspot_id?}, text, confidence, found_by_personas[], reruns_seen}` | **計算結果** |
| `reportable_finding_ids` | 高信心、可進報告者 | **計算結果** |
| `status`／`failures[]` | `DONE`／`PARTIAL`；`failures[]={persona_ref, error_code}` | **系統算** |

`heatmap`、`findings`、`reportable_finding_ids`、`status`、`failures` 是系統欄位，只能經 `computed=` 寫入。契約另擋：統計與 `sessions` 重算不一致、`hotspot_id` 不屬 `screen_id`、`reportable_finding_ids` 含低信心項。

**信心規則（計算，不採模型自報）**：低信心＝只有 1 位人設遇到，**或**同一人設重跑 3 次只出現 1 次（3 為假設），**或**遇到它的人設全是 `uncalibrated`（取聯集；SRS §3.2、§6.2 #5）。

### 2.3 觀察表 ObservationTable（**歸 PLAN**，版本化，只由人寫入；ADR-004 A.12 第 20 點.1）

| 欄位 | 說明 |
| --- | --- |
| 共同信封 | `created_by` 必須是**人**（模組呼叫拒絕）；`sensitivity` 取項目中最嚴 |
| `test_plan_ref` | 對應的測試計畫版本 |
| `items[]` | `{issue_ref, source(ai_synthetic／ai_precheck／human), added_by, added_at, confidence}`；`confidence` 為加入當下由規則算出的來源問題信心（高／低），不採人填 |

規則：每次加入項目寫新版本（帶 `expected_prev_version`）；項目的 `issue_ref` 必須是 `Issue` 且屬本專案；項目仍是「AI 觀察」，不成為證據。**這個物件同時解掉 PREC §6.2 #14（「檢視後勾選納入真人測試」的後端缺口）**；PREC 不必另做勾選端點。

---

## 3. 端點

### 3.1 建立人設

**(a) 依測試計畫產生**：`POST …/synthetic-personas/generate`

- 請求：`{ "test_plan_ref": {id, version}, "count": 6 }`（`count` 預設 6，假設；上限由程式定，待確認）。
- 人設的 `grounding_refs` 由系統自本專案**可用真人證據**中選入（ID 在 schema enum 內，模型不能引用輸入以外的證據，AI-SYNT-01）；沒有可用真人證據時 `grounding_refs` 為空，全部 `uncalibrated`（標「未校準（沒有真人資料）」）。
- 回應：`202`（新建）／`200`（命中任務層冪等，`reused=true`）`{ "run_id", "status": "RUNNING", "reused": false }`；輪詢 `GET /api/v1/runs/{run_id}`。
- 路由：`sensitivity`＝輸入證據最嚴一級；含機敏或未知證據只走地端。
- 失敗：測試計畫不存在／不是本專案 `reference_not_found`；計畫目標族群為空 `validation_failed`（`param=target_segment`）；雲端或地端不可用見 §6。

**(b) 人手動新增**：`POST …/synthetic-personas`（需 `Idempotency-Key`）

- 請求：`{ "test_plan_ref", "profile": {…}, "grounding_refs": [ … ] }`；`created_by`＝呼叫者（人）；手動新增而沒有可用真人證據的人設一律 `uncalibrated`。
- 回應：`201` `SyntheticPersonaOut`；同鍵同內容 `200`；同鍵不同內容 `409 version_conflict`。

### 3.2 查與改人設

- `GET …/synthetic-personas?test_plan_id=&calibration=`：各人設最新版，附推算的 `calibration`；`calibration` 篩選在讀取時算。
- `GET …/synthetic-personas/{id}?version=`：單筆。
- `POST …/synthetic-personas/{id}/versions`：改人設（`profile` 或 `grounding_refs`），帶 `expected_prev_version`，舊版仍在；不符 `409 stale_version`。**匯入自有資料後的「重新校準」＝用這個端點把新證據加進 `grounding_refs`**（FR-SYNT-04）。
- **沒有刪除**：人設不可變。畫面的「移除」＝不把它放進這次內測的 `persona_refs`，不是刪資料。

### 3.3 匯入自有資料（走 TRIA，不在本模組）

1. 研究員以 TRIA 的證據登錄（`POST …/evidence`，`kind=human_observation`，帶血緣欄位、`sensitivity`；分級預設 `unknown`，未知與機敏只走地端）登錄訪談或試用紀錄。
2. 以 §3.2 的 `versions` 把該證據加進人設 `grounding_refs`。
3. 兩步全程在地端；外部呼叫數為 0（NFR-01）。本模組**沒有**專屬匯入端點，避免繞過 TRIA 的血緣檢查。

### 3.4 開始內測

`POST …/synthetic-tests`

- 請求：`{ "persona_refs": [{id, version}, …], "prototype_version_ref": {id, version}, "test_plan_ref": {id, version} }`。
- 前置檢查（任一不過都**不建立 run**）：
  - `persona_refs` 為空 → `422 validation_failed`（`param=persona_refs`）。
  - 原型版本沒有 `screens` 或 `hotspots` → `422 prototype_not_testable`（`message` 說明缺哪個；ADR-004 A.12 第 20 點.5）；畫面請研究員手動標註畫面與可點處（寫成原型版本的新版本），種子 `proto-subscribe` 預先附標註。人工提供的原型沒有這兩欄的缺口見 SRS §6.2 #1。
  - 人設、原型、計畫任一不屬本專案 → `reference_not_found`。
- 回應：`202`／`200 reused`：`{ "run_id", "status", "reused" }`。任務層冪等鍵＝`project_id`＋`synthetic_test`＋排序後 `input_refs`（人設版本、原型版本、計畫版本）；同一組重複按只一個 run（FR-SYNT-06）。
- 執行：LangGraph 流程每位人設一個節點（`run_id`＋人設＋輪次為節點層鍵）；每步一次模型呼叫，上限 15 步（假設），到上限視為 `give_up`；節點完成寫檢查點，失敗從該節點續跑（CORE-3 §3）。單一人設失敗：run `PARTIAL`，其餘照常（FR-SYNT-11）。
- 記錄：啟動者（`created_by`）與時間；操作紀錄一筆。

### 3.5 查內測結果

`GET …/synthetic-tests/{run_id}` → `200 SyntheticTestRunOut`

- 未完成：回 run 狀態與 `progress`（固定樣板：「第 3／6 位人設正在走『{畫面代號}』」，只放代號）。
- 完成（`DONE`／`PARTIAL`）：`sessions`（不含 `steps` 全文，附 `step_count`）、`heatmap`、`findings`（含推算的 `confidence`）、`reportable_finding_ids`、`failures[]`，另附 `labels`：`{"ai_label":"AI 觀察・待真人確認","calibration_summary":{"calibrated":k,"total":n}}`。
- 所有輸出帶「AI 觀察」標示欄位；引用時用「AI 受測者」稱呼（FR-SYNT-09）。

`GET …/synthetic-tests/{run_id}/heatmap?screen_id=`

- 回應 `{ screen_id, cells[], summary_text, table_rows[], total_personas }`：`summary_text` 是由資料**以樣板產生的中文摘要**（最多 3 句：哪裡最多、哪裡沒人到、與問題的關係），**不經模型**；`table_rows` 供前端的資料表替代（區域名稱、點擊次數、卡住人數 `n／m`、佔比、對應問題）。對應畫面規格 §4.1 的四項替代。
- 點擊圖同端點 `?kind=clicks`，`table_rows` 為點擊位置彙總。

`GET …/synthetic-tests/{run_id}/sessions/{persona_id}/replay`

- 回應 `{ persona_ref, steps[{step_id, t, screen_id, action, hotspot_id, think_aloud, stuck}] }`；`think_aloud` 帶 `ai_simulated=true`（畫面標「AI 模擬的放聲思考」，FR-SYNT-10）。步驟數不超過上限。

### 3.6 問題清單與觀察表

- `GET …/synthetic-tests/{run_id}/issues`：本次內測產生的 `Issue`（`origin=ai_observation`、`created_by=module:synt`、`trace_step_ids` 指回 `sessions.steps`），附推算的 `confidence`（`high`／`low`）與 `found_by`（`k／n` 位人設）。`evidence_ids` 一律為空（PREC P9 同規則）。
- `POST …/observation-tables`（需 `Idempotency-Key`，**由人按下**）：`{ "test_plan_ref", "items": [{ "issue_ref", "source": "ai_synthetic" }] }` → `201`；轉入全部時 `items` 帶全部。
- `POST …/observation-tables/{id}/versions`：再加項目，帶 `expected_prev_version`。
- `GET …/observation-tables/{id}`、`GET …/observation-tables?test_plan_id=`：INTV 與 RPRT 讀取。
- 規則：低信心項目**可以**進觀察表（`confidence=low`）；報告（RPRT）只取 `reportable_finding_ids`（FR-SYNT-14）。

---

## 4. 內部契約（不是 HTTP）

| 呼叫 | 說明 |
| --- | --- |
| `is_usable(evidence)` | 共用函式（已決，移到 `core/contracts`）：SYNT 用它推算校準；人設與內測的任何 ref 不被它接受 |
| 報告過濾（給 RPRT） | `synthetic_tests.reportable(run_id)` 回 `reportable_finding_ids`；RPRT 不自己判斷信心 |
| 模型閘道 | 每次呼叫帶 `route` 依 `sensitivity`；寫 `ModelCallRecord`（含 `model` 完整 ID）；不含提示詞與回覆 |

---

## 5. 與 SRS 的對照（驗收追溯）

| FR | 端點 | 切片 |
| --- | --- | --- |
| FR-SYNT-01、02、03、05 | §3.1、§3.2（`calibration` 推算）、S4 | SYNT-1 |
| FR-SYNT-04 | §3.3（TRIA 登錄＋§3.2 versions） | SYNT-2 |
| FR-SYNT-06、07 | §3.4 | SYNT-3 |
| FR-SYNT-08、09、10 | §3.5 | SYNT-3 |
| FR-SYNT-11 | §3.4 執行、§3.5 `failures[]` | SYNT-3 |
| FR-SYNT-12、13、14 | §3.6、§4 | SYNT-4 |

---

## 6. 失敗行為與錯誤碼

| 情境 | 結果 | 備註 |
| --- | --- | --- |
| 雲端不可用（非機敏） | run `ERROR`，`error_code=cloud_model_unavailable`；`available_actions` 含 `retry`、`manual`（改走真人測試）、`retry_onprem` | CORE-3 §4 |
| 地端不可用（含機敏） | `local_model_unavailable`；不改走雲端；可重試、改走真人測試、手動新增人設 | FR-CORE-12 |
| 輸出不合 schema、被截斷、拒答 | `model_output_invalid`；不顯示半成品 | AI 規格 §3 |
| 逾時／預算 | `timeout`／`budget_exceeded`（`BLOCKED_BUDGET`）；人工流程照常 | FR-CORE-13 |
| 新錯誤碼 | `prototype_not_testable`（422）、`immutable`（沿用）；其餘沿用 CORE §4.2 | — |

---

## 7. 待確認與差異（回報用）

| # | 項目 | 狀態 |
| --- | --- | --- |
| D1 | `ObservationTable` 歸 PLAN、`persona_generate` 已列（ADR-004 A.12 第 20 點.1、20.3）；`SyntheticPersona.test_plan_ref` 已定為正式欄位（usability_test 必填） | 大致已決 |
| D2 | 人工原型缺 `screens`／`hotspots`：**已定**，422 `prototype_not_testable`＋研究員標註＋種子預附（ADR-004 A.12 第 20 點.5） | 已決 |
| D3 | 校準規則：**已定**（ADR-004 A.12 第 20 點.4） | 已決 |
| D4 | `grounding_refs` 必填可為空：**已定**（ADR-004 A.12 第 20 點.4） | 已決 |
| D5 | 人設數預設 6、步數上限 15、重跑 3 次、信心聯集規則：皆假設 | 待 AI科學家 |
| D6 | 內測用的模型（雲端 Claude 或本機視覺模型）與成本：預算「之後再定」，不編數字 | 待確認 |
| D7 | 佇列：`synthetic_test` 跟著模型路由進 `cloud` 或 `local_gpu`（ADR-006 已定） | 已決 |
| D8 | Q-011：若內測用 F08 產生的原型，執行隔離待確認；本模組只讀畫面與可點處資料，不執行原型 | 待確認 |
