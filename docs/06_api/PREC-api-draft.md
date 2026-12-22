# PREC AI 預檢端點草案（PREC-1）

> **版本:** v0.1 草稿 | **任務:** T63 | **語域:** L3（工程）
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) A.4（Issue、origin=ai_observation、`trace_step_ids`）、A.7（Run、ModelCallRecord）。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)。run 的受理、進度、重試、改走人工、PARTIAL、預算閘、模型閘道引用它，本檔不重寫。
> * AI 行為：[PREC AI 輸出規格](../ai/PREC-ai-output-spec.md)（斷言 A1～A7、R1～R3、提示詞約束）、[提示詞樣板](../ai/prompts/README.md)。
> * 需求：[02-PREC SRS](../18_srs/02-PREC-ai-precheck.md)、[feature 02](../03_bdd/features/02-ai-precheck.feature)、[UIUX tria-prec 規格](../design/tria-prec-screens-spec.md)。格式比照 [CMPR-api-draft](./CMPR-api-draft.md)。
>
> **狀態**：欄位與規則依 ADR-004、PREC 規格與 CORE 草案；路徑與狀態碼是 PREC 的提議。程式在 `backend/src/insightdock/modules/prec/`。
>
> **範圍**：PREC-1（FR-PREC-01~06），加上 FR-PREC-14（沒通過檢查的候選預設不勾選，PM 已決）與 PARTIAL 的呈現（FR-PREC-12）。失敗重試與改走人工由 CORE-3 的 run 機制提供，本檔只說明接法。**操作原型用種子紀錄，不開瀏覽器**（ADR-007 demo 簡化，PM 指示）；實際用 Playwright 操作排在 PREC-2。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| P1 | **demo 不分角色**：同專案成員都能啟動與查看；他案帳號一律 404 | 已決（使用者，2026-12-21） |
| P2 | **授權範圍＝原型版本的 `allowed_domains`**（ADR-004 A.3：要跑預檢時必填）。啟動前檢查：測試計畫已完整、`allowed_domains` 非空；不齊就回 422，**不建立 run**（FR-PREC-01） | 設計決定 |
| P3 | run 的輸入是 `[原型版本, 測試計畫]`；受理走 CORE 的任務層冪等（`project_id`＋`task_type`＋排序後 `input_refs` 取雜湊）：相同條件重複送出回傳既有的那一份（FR-PREC-07）；**啟動不需要 `Idempotency-Key`**（任務層不用 client 鍵，CORE §3.0） | 已決（ADR-004 規則 6） |
| P4 | 模型只經模型閘道（唯一入口），帶 `system` 與 `schema`；地端不可用 → run `ERROR`，**不改走外部**；每次呼叫寫一筆 ModelCallRecord，不含提示詞與回應 | 已決（ADR-003） |
| P5 | 模型只產生 `title`、`location`、`steps`、`trace_step_ids` 四欄；信封、`run_id`、`origin`、`prototype_version_ref`、`evidence_ids`、狀態由程式補。`trace_step_ids` 用 schema enum 限制在 `result=ok` 的步驟，被擋與逾時的步驟選不到 | 已決（PREC 規格 §3、提示詞 README §2） |
| P6 | 模型輸出不是合法 JSON、或不符 schema（多給欄位、引用 enum 外的步驟、空字串）：整份視同 `ERROR`，顯示原因，可重試或改走人工；**不採信、不修補** | 已決（PREC 規格 §4.3、提示詞 README §3） |
| P7 | **完成狀態由程式依操作紀錄判定**：有任何非 `ok` 的步驟就是 `PARTIAL`，並逐項列原因（被擋與逾時分開）；模型自報的狀態不採信，模型也沒有這個欄位 | 已決（PM；規格 R1、R2） |
| P8 | **範圍守門**：授權範圍外的步驟一律記成 `blocked_out_of_scope`，不管來源紀錄寫什麼；相對路徑視為原型自己的網域。範圍內的逾時、錯誤維持原樣 | 設計決定（FR-PREC-06） |
| P9 | 候選問題是 `Issue`，`origin=ai_observation`、`created_by=module:prec`；**`evidence_ids` 預檢階段一律為空**，AI 軌跡放 `trace_step_ids`；AI 觀察不會自動成為證據或判定 | 已決（PM；ADR-004 A.4、斷言 A7） |
| P10 | 候選問題逐筆跑斷言 A1～A7（`modules/prec/checks.py`，與 `evals/checks/check_prec_output.py` 同一組規則，有對照測試）。沒通過的**降級顯示**：標示改成「AI 觀察（證據未通過檢查）」、列出失敗原因、**預設不勾選**（FR-PREC-14）；不刪除、不隱藏；降級標示是衍生結果，**記在預檢報告，不寫回 Issue** | 已決（PM） |
| P11 | 預檢沒發現任何候選：完成並明示「未發現」（`no_findings=true`），不是錯誤也不是空白（FR-PREC-03） | 已決（SRS） |

路徑前綴：`/api/v1/projects/{project_id}/prechecks`。PREC 端點在架構 §4.4 目前不存在，屬缺口。

**型別化模型（OpenAPI）**：請求 `PrecheckInput`（`extra=forbid`，多給 `authorized_scope` 等回 422）；回應 `PrecheckOut`（`run`＋`report`＋`candidates`＋`no_findings`）、`CandidateOut`、`RunInfo`、`PrecheckList`。啟動新建回 202，相同條件重複送出回 200。

---

## 2. 物件形狀

### 2.1 PrecheckReport（新增，core 契約 `core/contracts/precheck.py`）

每次預檢一份，寫入即固定。為什麼需要它：Run 的 DONE／PARTIAL 至少要一筆 `result_refs`（ADR-004 A.7），但預檢可能「未發現」任何候選；而且降級標示不能寫回 Issue，需要有地方留下檢查紀錄。**ADR-004 附錄 A 目前沒有這個物件，見 D1。**

| 欄位 | 型別 | 來源 | 說明 |
| --- | --- | --- | --- |
| `run_id` | id | 系統 | 這次預檢 |
| `prototype_version_ref`、`test_plan_ref` | ref | 系統 | 預檢所選的版本與計畫 |
| `authorized_scope` | list&lt;text&gt;，非空 | 系統 | 啟動時原型版本的 `allowed_domains` |
| `trace` | list&lt;TraceStep&gt;，非空 | 系統 | 操作紀錄（經範圍守門）：`step_id`、`location`、`action`、`result`（`ok`／`blocked_out_of_scope`／`timeout`／`error`）、`note`；`step_id` 不重複 |
| `issue_refs` | list&lt;ref&lt;Issue&gt;&gt; | 系統 | 候選問題；空＝未發現 |
| `status` | `DONE`／`PARTIAL` | **系統算** | 有非 `ok` 的步驟就是 `PARTIAL` |
| `incomplete_steps` | list&lt;{step_id, reason}&gt; | **系統算** | 每個非 `ok` 的步驟逐項列出；契約要求與 `trace` 完全一致 |
| `checks` | list&lt;{issue_ref, failures}&gt; | **系統算** | 每筆候選的斷言結果；`failures` 空＝通過；契約要求與 `issue_refs` 一一對應 |

`status`、`incomplete_steps`、`checks` 宣告為系統欄位，只能經 `computed=` 寫入（core 強制，ADR-004 A.1）。契約另擋：有未完成步驟卻是 `DONE`、全部完成卻是 `PARTIAL`、`incomplete_steps` 漏列或多列、`checks` 對不上候選。

### 2.2 候選問題（Issue，ADR-004 A.4）

| 欄位 | 來源 | 規則 |
| --- | --- | --- |
| `title`、`location`、`steps`、`trace_step_ids` | 模型 | `trace_step_ids` 至少一筆，且 schema 限制在成功的步驟 |
| `origin` | 系統 | 固定 `ai_observation`（畫面的「AI 觀察」由此推導，不採模型給的值） |
| `prototype_version_ref`、`run_id` | 系統 | 等於預檢所選版本與本次 run |
| `evidence_ids` | 系統 | 空 |
| `created_by` | 系統 | `module:prec` |

寫入用節點層鍵（`run_id`＋節點 ID＋輪次）：Worker 重投、重試不會多出第二份，也不會重複呼叫模型。

---

## 3. 端點（PREC-1）

### 3.1 啟動預檢

`POST /api/v1/projects/{project_id}/prechecks`

* **對應**：FR-PREC-01、02、06、07；feature 02「啟動預檢並取得候選問題」。
* **CORE 操作**：[§3.1 `create_run`](./CORE-interface-draft.md)（`task_type=precheck`）。
* **權限**：專案成員即可（P1）；`module:*` 不得啟動。
* **請求 body**：`{ "prototype_version_ref": {"id": "…", "version": 3}, "test_plan_ref": {"id": "…", "version": 1} }`。授權範圍不由請求給，取自原型版本。
* **檢查順序**：成員且是人 → 原型版本與測試計畫存在且種類正確 → 計畫完整 → 原型版本已授權範圍 → 受理。
* **成功回應**：`202 Accepted`，body 為 `PrecheckOut`：`run.status=RUNNING`、`run.progress` 為進度文字（例如「已受理，排隊中」）、`report=null`、`candidates=[]`。進度由 Worker 推進：排隊中 → 執行中 → 完成／部分完成／失敗。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員 | 404 | `not_found` | |
| 引用不存在、或種類不對（例如把計畫當原型） | 422 | `reference_not_found` | |
| 測試計畫不完整 | 422 | `validation_failed` | `param=["test_plan_ref"]`；不建立 run |
| 原型版本沒有授權範圍 | 422 | `validation_failed` | `param=["prototype_version_ref"]`；不建立 run |
| 多給欄位 | 422 | `validation_failed` | `param` 是欄位名 |
| 相同條件重複送出 | 200 | — | 回傳既有的那一份，只有一個 run |
| `module:*` 身分 | 403 | `permission_denied` | |

### 3.2 查進度與結果

`GET /api/v1/projects/{project_id}/prechecks/{run_id}`（單筆）
`GET /api/v1/projects/{project_id}/prechecks`（清單，舊到新）

* **對應**：FR-PREC-02、03、04、05、12、14；feature 02（Then 可查看預檢進度、完成後看到清單、每筆有位置步驟版本、標示「AI 觀察」）。
* **權限**：專案成員即可。
* **成功回應**：`200`，`PrecheckOut`：

| 欄位 | 說明 |
| --- | --- |
| `run` | `run_id`、`status`（`RUNNING`／`DONE`／`PARTIAL`／`ERROR`／`BLOCKED_BUDGET`）、`progress`、`error_reason`（`ERROR` 時非空）、`partial_reasons`（`PARTIAL` 時逐項，例如「step-05：被擋（範圍外）」「step-06：逾時」）、`fallback`、`available_actions`（`ERROR`：`retry`、`manual`；地端不可用時沒有外部選項） |
| `report` | 預檢報告（§2.1）；還沒完成或失敗時為 `null` |
| `candidates[]` | 每筆：`issue`、`label`、`degraded`、`failures[]`、`default_selected` |
| `no_findings` | 完成但沒有候選＝`true`（明示「未發現」） |

* **`candidates[]` 的規則**：
  * `label`：通過是「AI 觀察」，沒通過是「AI 觀察（證據未通過檢查）」；**永遠由程式依檢查結果決定**，不看模型給的任何欄位，畫面不出現「已證實」類字樣。
  * `default_selected`：沒通過檢查的是 `false`（FR-PREC-14）；研究員檢視後仍可手動勾選（屬前端與 TRIA 的互動）。`PARTIAL` 中被擋的步驟與重複候選**不算**沒通過檢查（PM 2026-12-21）：被擋的步驟本來就不會被候選引用（schema 擋掉）。
  * 順序：依模型輸出順序。
* **失敗**：他案、不存在、或 `run_id` 不是預檢 → 404 `not_found`。

### 3.3 失敗後重試與改走人工（CORE，不是 PREC 的端點）

`POST /api/v1/runs/{run_id}/fallback`，body `{ "fallback": "retry" | "manual" }`。

* **對應**：FR-PREC-08~11；feature 02「預檢失敗後重試」「預檢失敗後改走人工測試」（CORE-3 提供）。
* `retry`：只有 `ERROR` 可重試；run 回到 `RUNNING` 重新排入佇列，重新執行並回報進度；處理器用節點層鍵，重試不會產生第二份最終結果（測試驗證）。
* `manual`：run 維持 `ERROR`，不假裝成功，之後沒有任何流程把它當成完成；專案不依賴預檢結果（候選問題為空，TRIA 照常可用）。

---

## 4. 與 SRS 的對照（驗收追溯）

| 端點 | FR | BDD Scenario | 切片 |
| --- | --- | --- | --- |
| `POST …/prechecks`（§3.1） | FR-PREC-01、02、06、07 | 啟動預檢並取得候選問題（When、Then 可查看進度）；重複送出（CORE-1 已綁） | PREC-1 |
| `GET …/prechecks/{run_id}`（§3.2） | FR-PREC-02~05、12、14 | 啟動預檢並取得候選問題（Then 完成後看到清單、位置步驟版本、「AI 觀察」） | PREC-1 |
| `POST /runs/{id}/fallback`（§3.3） | FR-PREC-08~11 | 預檢失敗後重試／改走人工（CORE-3；integration 驗處理器接得上） | PREC-3、4（core 提供） |

**BDD 綁定**：`backend/tests/bdd/steps/test_02_precheck_candidates.py` 綁「啟動預檢並取得候選問題」。CORE-1 的 `test_02_ai_precheck.py` 已綁「重複送出只建立一份結果」。

**種子**：`backend/seed/one_to_hundred/prec-trace.json` 是操作紀錄（取自 `evals/data/prec-subscribe-run-input.json`：六步，step-05 付款頁在範圍外、step-06 逾時）；種子原型版本都授權 `demo.example`。

**實際跑過**：PostgreSQL＋本機模型 `ollama_chat/qwen3-vl:8b-instruct`（經 LiteLLM、結構化輸出）：種子專案丙的 v3 預檢 → 2 筆候選、狀態 `PARTIAL`（原因「step-05：被擋（範圍外）」「step-06：逾時」）、斷言全過；同條件再送回 200 同一個 run。另有 `RUN_LOCAL_MODEL=1` 才跑的測試（`tests/integration/test_prec_local_model.py`）。

---

## 5. PREC-2 以後（只列名稱與待決）

| 切片 | 內容 | 待決點 |
| --- | --- | --- |
| PREC-2 | 用 Playwright 實際操作原型，取代種子操作紀錄（換一個 `TraceProvider` 實作，其餘不動）；截圖證據 | 容器隔離延後、網域白名單照做（ADR-007 demo 簡化）；截圖存放位置與如何放進模型訊息（多模態，ADR-005／007 待確認）；實際逾時值 |
| PREC-3、4 | PARTIAL 的畫面呈現、失敗與改走人工的畫面 | 後端已具備（core run 機制）；研究員「檢視後才納入真人測試」的互動（FR-PREC-13）與 TRIA 銜接（SRS §6.2 #6） |
| 其他 | 重複候選的合併；`PARTIAL` 與重複不算沒通過檢查的實際判斷 | SRS §6.2 #12；demo 沒做去重 |

---

## 6. 待確認與差異

| # | 狀態 | 差異或問題 | 處理者 |
| --- | --- | --- | --- |
| D1 | 待決 | **ADR-004 附錄 A 沒有 `PrecheckReport`**（也沒有 `TraceStep`、`IncompleteStep`、`CandidateCheck`）。附錄 A 把操作紀錄與檢查結果寫成「Worker 提供的輸入」與「檢查器衍生結果」，沒有落地的物件；實作需要一個版本化物件承接（理由見 §2.1）。需要架構師補進附錄 A，或指定替代做法 | 架構師 |
| D2 | 待決 | PREC 規格 R3「至少一筆 ModelCallRecord」由模型閘道保證，PREC 沒有另外檢查（模組拿不到 repo）；測試驗證了每次預檢（成功與失敗）都有紀錄、不含提示詞 | 架構師 |
| D3 | 暫定 | 進度只有 core 的 run 文字（排隊中／執行中／完成），不按步驟更新。FR-PREC-02 只要求「可看到目前進度」；若 UI 要顯示「正在執行第幾步」，處理器要能更新 run 的進度（core 目前沒有這個入口） | UIUX、工程開發1 |
| D4 | 暫定 | `PrecheckOut` 沒有「檢視後勾選納入真人測試」的欄位：`default_selected` 只是預設值，勾選動作與 TRIA 的銜接屬 FR-PREC-13（SRS §6.2 #6），後端還沒有對應端點 | PM、UIUX |
| D5 | 暫定 | 模型輸出用極簡 schema 驗證器（與 `evals/run_eval.py` 同一組規則），不是完整 JSON Schema；LiteLLM 的結構化輸出在解碼時已套用 schema，這是第二道 | 架構師 |
| D6 | 待決 | Q-004：地端模型與資料所在地仍待確認；demo 的「地端」是本機小模型（假設），畫面與說明一律標「假設」 | PM→使用者 |
| D7 | 待決 | 提示詞只在文字 trace 上跑過（無截圖）；措辭是否需要 few-shot 要看更多實測（`evals/README.md` §3） | AI科學家 |
