# ONPR 地端機敏分析端點草案（ONPR-1）

> **版本:** v0.2 草稿（依架構師 T81 決定修訂）| **任務:** T73 | **語域:** L3（工程）
>
> **v0.2 改動**（ADR-004 A.11，提議中）：`Evidence.derived_from`（系統欄位）取代原提議的 `source_refs`；`analysis_mode`、`analysis_source` 也列系統欄位；段落以換行切分；DataRoutingAssignment 版本化不可修改；每份資料一次呼叫；`Run.error_code`；人工研判改走 TRIA 模組呼叫入口；受限制內容比對 6 字；逾時分兩個設定鍵。
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) A.4 的 `Evidence`（`analysis_mode`、`analysis_source`、**A.11 的 `derived_from`**）、A.7 的 `DataRoutingAssignment`、`Run`、`ModelCallRecord`。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)。run（§3.1）、模型閘道與路由（§3.9）、失敗後重試或人工（§3.8）、判重鍵（§3.0）、錯誤格式（§4）引用它，本檔不重寫。
> * 需求：[03-ONPR SRS](../18_srs/03-ONPR-onprem-sensitive-analysis.md)、[feature 07](../03_bdd/features/07-onprem-sensitive-analysis.feature)、[UIUX 畫面規格](../design/onpr-hndf-screens-spec.md) §2、§5、[ONPR AI 輸出規格](../ai/ONPR-ai-output-spec.md)、[TRIA-api-draft](./TRIA-api-draft.md)（證據與審核流程）。格式比照 [REDS-api-draft](./REDS-api-draft.md)。
>
> **狀態**：欄位與規則依 ADR-004 與 CORE 草案；路徑與狀態碼是 ONPR 的提議。程式預計放在 `backend/src/insightdock/modules/onpr/`（現為空殼）。**文件規劃期：尚未實作，不動 `backend/`。**
>
> **範圍**：ONPR-1（FR-ONPR-01~04）。失敗與邊界（FR-ONPR-05~11，切片 ONPR-2~4）的行為也一併定義在同一組端點，因為它們共用同一個 run 與同一個失敗出口；切片仍依 SRS 歸屬。只處理**文字資料**（逐字稿）：原型、操作紀錄、影音不在本輪（PRD D-003；SRS §1.2）。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| A1 | **demo 不分角色**：同專案成員都能指定走地端、發起分析、登錄人工研判；他案帳號一律 404（FR-CORE-01），這就是 demo 的「未授權」。`assigned_by` 記指定人，不檢查角色 | 已決（PM 暫定 2026-12-21，使用者可推翻；SRS §1.4、UIUX O3） |
| A2 | **機敏與未知分級資料只走地端**：run 的模型呼叫目的地只有 `onprem`；任何情況（成功、失敗、重試、預算已達）外部呼叫數＝0。地端失敗**不改走外部**，沒有任何「改用外部」的請求值、欄位或選項 | 已決（FR-ONPR-05、07；NFR-01） |
| A3 | 失敗出口恰為兩個：`retry`（core `POST /runs/{id}/fallback`）與 `manual`（本檔 §3.5 人工研判）。回應的 `fallback_options` 恰為 `["retry","manual"]` | 已決（AI 規格 R2；UIUX O1） |
| A4 | 分級 `unknown` 的資料視同機敏，固定走地端，**不需要**指定；`sensitive` 資料有指定紀錄才算「指定走地端」；`exportable` 且未指定的資料**不能**用 ONPR 分析（見 D7） | 已決／暫定（B4；D7） |
| A5 | 地端結果是 AI 產出：`kind=ai_observation`，`usable=false`，畫面標「地端分析結果・待研究員判讀」，不等於真人證據；人工研判結果是 `kind=human_observation`、`analysis_mode=manual` | 已決（SRS §1.3；UIUX O7；AI 規格 §2） |
| A6 | 建立新物件（指定紀錄、人工研判）必須帶 `Idempotency-Key`，沒帶回 422（core 統一檢查） | 已決（PM） |
| A7 | 處理紀錄**不含任何受限制內容**：只記 ID、目的地、結果、耗時、成本。回應與日誌都不回傳逐字稿內容（結果內容除外，那是研究員要看的輸出） | 已決（FR-ONPR-06；NFR-CORE-03） |
| A8 | 只接受人為操作者：`module:*` 不得指定、發起或登錄 | 引用 CORE §2.1 |

路徑前綴：`/api/v1/projects/{project_id}`。ONPR 端點在架構 §4.4 目前不存在，屬缺口。

**型別化模型（OpenAPI）**：請求 `RoutingInput`、`AnalysisInput`、`ManualFindingInput`，都 `extra=forbid`；回應 `OnpremDataList`（含 `OnpremDataOut`）、`RoutingOut`、`AnalysisOut`（含 `AnalysisResultOut`、`UnanalyzedOut`）、`ManualFindingOut`、`OnpremStatusOut`。新建回 201，重複送出命中回 200，受理非同步任務回 202。

---

## 2. 物件與推算欄位

### 2.1 DataRoutingAssignment（指定走地端，儲存，ADR-004 A.7）

契約目前**還沒有**，要加在 `core/contracts/`。**決定（A.11）**：做成帶共同信封的版本化物件、`allow_new_version=False`（只有指定、沒有取消，比照 `Decision`），沿用既有 repository 與建立層判重，不需要新資料表；A.7 的「非版本化」分類改為此說明。

| 欄位 | 業務意義 | 型別 | 必填 | 對應 FR |
| --- | --- | --- | --- | --- |
| `data_ref` | 被指定的資料（證據，含指定當下的版本） | ref&lt;Evidence&gt; | 是，伺服器依 `data_id` 取最新版帶入 | FR-ONPR-01 |
| `route` | 指定路徑，demo 只有 `onprem` | enum{`onprem`} | 是，固定值 | FR-ONPR-01 |
| `assigned_by`、`assigned_at` | 指定人與時間，**不接受輸入**；`assigned_at` 列入 `idempotency_exclude` | id、ts | 是 | FR-ONPR-01 |

指定針對**資料 ID**（對該證據的所有版本有效）。沒有「取消指定」：契約的 `route` 只有 `onprem`，取消等於讓機敏資料可外送，demo 不提供（D5）。**沒有系統欄位，不用 `computed=`。**

### 2.2 分析結果＝Evidence（儲存，ADR-004 A.4）

**不另開結果物件**，沿用 `Evidence`（AI 規格 §2 的組裝規則）。處理器以 `create_v1_by_module`（`created_by=module:onpr`）寫入：

| 欄位 | 值 | 怎麼寫 |
| --- | --- | --- |
| `kind` | `ai_observation` | 一般欄位（處理器設定） |
| `content` | 模型的一句發現 | 一般欄位 |
| `analysis_mode` | `onprem` | **系統欄位，走 `computed=`**（A.11：只有 ONPR 能寫；`Evidence` 契約要求 AI 觀察必填） |
| `analysis_source` | `{資料ID}#{段落號}`，例如 `T-07#3`（人看得懂的定位文字） | **系統欄位，走 `computed=`** |
| `derived_from` | 被分析的逐字稿證據版本（`[{id, version}]`，至少一筆） | **系統欄位，走 `computed=`**（A.11；取代原草案的 `source_refs`，保證來源版本可回查） |
| `sensitivity` | **沿用來源資料**，不得降級（AI 規格 O4） | 信封欄位，處理器設定 |
| `question_or_task_ref`、`round_ref`、`consent_scope`、`reviewer_id` | 沿用來源資料（`Evidence` 契約這四項必填） | 一般欄位 |
| `usable` | `false`（研究員判讀前不可用） | **系統欄位，走 `computed={"usable": False}`**（`Evidence.system_fields`，core 強制，ADR-004 A.1） |

因此 ONPR 的 `create_v1_by_module` 一次 `computed` 帶 `usable`、`analysis_mode`、`analysis_source`、`derived_from` 四個鍵；TRIA 公開登錄端點與通用 `POST /objects` 帶這些鍵一律 422（避免真人證據自填來源標記）。`retracted`、`review_flag` 屬 `system_only_fields`／信封欄位，只有 core 撤回流程寫（名稱與實作 `core/versioning.py` 一致）。
| `retracted`、`review_flag` | 預設值 | 只有 core 的撤回流程可寫（`system_only_fields`），ONPR 不碰 |

節點層鍵：`via_run=run_id`＋`node_id=result:{資料ID}#{段落號}`＋輪次：Worker 重投、重試不會多出第二份（FR-CORE-08）。

人工研判結果（§3.5）：`kind=human_observation`、`created_by`＝操作者；`analysis_mode=manual`、`analysis_source`（同格式）、`derived_from`（被分析的逐字稿版本；採用某筆 AI 結果時再加上該 AI 結果）與 `usable` 都是系統欄位，由 ONPR 經 `computed` 帶入，`usable` 依 TRIA 的規則算（四項血緣欄位皆有才為 true）。ONPR 呼叫的是 **TRIA 的「模組呼叫用」登錄入口**（由工程開發2 在 TRIA 開，**不是 HTTP 端點、API 不對外開放**；上游邊 `onpr→tria.service` 在 08 的上游表已有，不需另補，D8）。

### 2.3 讀取時推算的欄位（不儲存）

| 欄位 | 規則 | 對應 FR |
| --- | --- | --- |
| `path`（資料列的分析路徑） | `unknown` 分級→`onprem_fixed`（固定走地端）；`sensitive` 且有指定紀錄→`onprem_assigned`；`sensitive` 無指定紀錄→`not_assigned`；`exportable`→`not_applicable` | FR-ONPR-01、09 |
| `state`（分析狀態） | 由 run 與其模型呼叫紀錄推算：`RUNNING`→`RUNNING`；`DONE`→`DONE`；`PARTIAL`→`PARTIAL`；`BLOCKED_BUDGET`→`BUDGET_STOPPED`；`ERROR` 且 `Run.error_code=local_model_unavailable`→`UNAVAILABLE`；其他 `ERROR`→`ERROR`（`error_code` 為 `budget_exceeded` 時對應 `BUDGET_STOPPED`） | SRS §2.2；ADR-004 A.11 第 7 點 |
| `fallback_options` | `UNAVAILABLE`、`PARTIAL`、`ERROR` 時恰為 `["retry","manual"]`；`BUDGET_STOPPED` 時為 `["manual"]`（重試只會再被擋）；`RUNNING`、`DONE` 為 `[]`。**永遠不含 `external`** | FR-ONPR-07、10 |
| `unanalyzed[]` | 該次指定的資料中沒有結果的項目與原因（「地端失敗」「預算已達」） | FR-ONPR-11 |
| `external_calls` | 該專案 `route=external` 且 `sensitivity` 為 `sensitive`／`unknown` 的 `ModelCallRecord` 筆數；**合格驗收＝0** | FR-ONPR-05；AI-ONPR-01、05 |

---

## 3. 端點（ONPR-1）

### 3.1 列機敏資料與分析路徑

`GET /api/v1/projects/{project_id}/onprem/data`

* **對應**：FR-ONPR-01、09；UIUX O1（資料表）。
* **權限**：專案成員即可（A1）。
* **成功回應**：`200`，`OnpremDataList.items[]`，每筆 `OnpremDataOut`：`id`、`version`、`name`（取內容第一行前 20 字，顯示用，不存）、`type`（固定「文字」）、`sensitivity`、`path`（§2.3）、`assigned_by`、`assigned_at`、`paragraph_count`。只列 `sensitivity` 為 `sensitive`／`unknown` 的證據，加上已有指定紀錄的證據；`exportable` 且未指定者不列。**不回傳內容本文**（要看內容走 TRIA 的證據端點）。
* **失敗**：非成員、不存在 → 404 `not_found`。

### 3.2 指定資料走地端

`POST /api/v1/projects/{project_id}/onprem/routing`

* **對應**：FR-ONPR-01（人工把關：資料路徑決定權）；feature 07 Background「專案資料負責人已要求指定資料走地端」；UIUX O1 開關。
* **CORE 操作**：[§3.3 `write_object_version`](./CORE-interface-draft.md)（DataRoutingAssignment，建立層判重）。
* **權限**：專案成員即可（A1）；他案成員 404（開關停用並說明，UIUX O3）。
* **請求標頭**：`Idempotency-Key`（必帶，A6）。
* **請求 body**：`{ "data_id": "…" }`。`route`、`assigned_by`、`assigned_at`、`data_ref` 不接受輸入。
* **檢查順序**：成員且是人 → `data_id` 是本專案證據 → 寫入（`exportable` 資料也允許指定，指定後視同機敏，見 D7）。
* **成功回應**：`201 Created`，body 為 `RoutingOut`（指定紀錄本體加該資料的 `path`）。同資料已有指定紀錄（不同鍵）：回 `200` 與既有紀錄（指定是冪等狀態，不累積第二筆）。同鍵同內容重複送出回 `200`。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員，或資料屬他案 | 404 | `not_found` | A1；稽核記一筆被拒請求（SRS §3.3「未授權」） |
| `data_id` 不存在或不是證據 | 404 | `not_found` | |
| 缺 `data_id`、多給欄位 | 422 | `validation_failed` | `param` 是欄位名 |
| 沒帶 `Idempotency-Key` | 422 | `validation_failed` | |
| 同鍵不同內容 | 409 | `version_conflict` | |
| `module:*` 身分 | 403 | `permission_denied` | A8 |

### 3.3 發起地端分析

`POST /api/v1/projects/{project_id}/onprem/analyses`

* **對應**：FR-ONPR-02、03、04、05、09、10；feature 07「在核准環境分析機敏資料」「機敏內容不送外部模型」「達案預算時停止新增計費工作，人工流程可繼續」。
* **CORE 操作**：[§3.1 `create_run`](./CORE-interface-draft.md)（`task_type=onprem_analysis`，列舉已存在）。`input_refs` ＝所選資料的 ref（排序後）。
* **權限**：專案成員即可（A1）；他案成員 404、**不產生 run**（FR-ONPR-02：他案成功發起次數為 0）。
* **請求 body**：`{ "data_ids": ["T-07", "T-08"] }`，至少一筆。**不接受 `sensitivity`、路由、模型名**（run 的敏感度由伺服器依資料取最嚴者：任一筆 `sensitive`→`sensitive`，否則 `unknown`；兩者在 core 路由表都只回地端）。
* **檢查順序**：成員且是人 → 每筆 `data_id` 是本專案證據 → 每筆可走地端（`sensitive` 且已指定，或 `unknown`；`sensitive` 未指定回 422、`exportable` 未指定見 D7）→ 受理（含預算閘）。
* **成功回應**：`202 Accepted`，`AnalysisOut`：`run_id`、`state=RUNNING`、`progress`（文字，不給百分比）、`analysis_mode_label="地端"`、`results=[]`。重複啟動（同資料集）回 `200` 與既有 run。預算已達：受理但不入佇列，回 `202`、`state=BUDGET_STOPPED`、帶停止原因與 `fallback_options=["manual"]`；人工研判不受影響（FR-ONPR-10）。
* **冪等**：**任務層**（不需 `Idempotency-Key`）：`project_id`＋`task_type`＋排序後 `input_refs`。鍵含資料版本，所以資料有新版時是新的分析。
* **Worker**：處理器 `OnpremAnalysisJob` 於 `worker.build_handlers` 註冊：

```python
def build_handlers(core: CoreServices) -> dict[TaskType, Handler]:
    return {
        TaskType.precheck: PrecheckJob(core.objects, core.gateway, SeedTraceProvider()),
        TaskType.direction_classify: DirectionClassifyJob(core.objects, core.gateway),  # DIRC-1
        TaskType.onprem_analysis: OnpremAnalysisJob(core.objects, core.gateway),        # ONPR-1
    }
```

  處理器：**每筆資料一次模型呼叫**（D6）→ 結構化輸出，schema 限制 `data_id` 與 `paragraph` 為輸入範圍、`finding` 40 字內 → 程式組裝成 Evidence（§2.2）→ 檢查器 O1~O5（AI 規格 §4）。逐筆處理的結果：成功＝寫結果；地端失敗＝記入 `partial_reasons`（「T-08：地端失敗」）並**停止剩餘資料**（地端已不可用，繼續只會再失敗並多記呼叫）；預算已達＝同樣停止、原因「預算已達」。有任何資料沒有結果＝`PARTIAL`；全部沒有結果且地端不可用＝`ERROR`（`UNAVAILABLE`）。模型呼叫用 `sensitivity=sensitive|unknown`，閘道只回地端；`ModelCallRecord` 不含內容。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員 | 404 | `not_found` | 不產生 run |
| `data_ids` 空、含不存在或不屬本專案者 | 422 | `validation_failed` / `reference_not_found` | 不產生 run |
| 資料不可走地端（`sensitive` 未指定等） | 422 | `validation_failed` | `param=["data_ids"]`，message 指出哪些，並說明先指定走地端 |
| 多給欄位 | 422 | `validation_failed` | |
| `module:*` 身分 | 403 | `permission_denied` | |
| 地端不可用、逾時 | （不是請求錯誤） | — | 非同步：run `ERROR`→`state=UNAVAILABLE`；外部呼叫仍為 0（FR-ONPR-05、07） |

### 3.4 查分析進度與結果

`GET /api/v1/projects/{project_id}/onprem/analyses/{run_id}`（單筆）
`GET /api/v1/projects/{project_id}/onprem/analyses`（清單，舊到新）

* **對應**：FR-ONPR-03、04、07、11；feature 07「在核准環境分析機敏資料」（Then 結果標明分析方式與來源）、「地端不可用時改用人工研判」；UIUX O2。
* **權限**：專案成員即可。
* **成功回應**：`200`，`AnalysisOut`：

| 欄位 | 說明 |
| --- | --- |
| `run_id`、`state`、`progress`、`error_reason`、`partial_reasons` | §2.3；`error_reason` 在 `ERROR` 時非空 |
| `results[]` | 每筆：Evidence 的 `id`、`version`、`content`、`analysis_mode`（`onprem`）、`analysis_source`（`T-07#3`）、`source`（`{data_id, version, paragraph}`：`data_id` 與 `version` 取自 `derived_from`，`paragraph` 取自 `analysis_source`）、`sensitivity`、`review_status="pending_interpretation"`（待研究員判讀）、`analysis_mode_label="地端"`、`usable=false`。**100% 地端結果的分析方式＝地端且來源非空**（FR-ONPR-04） |
| `unanalyzed[]` | 沒有結果的資料：`data_id`、`reason`（FR-ONPR-11） |
| `fallback_options` | §2.3，恰為 `["retry","manual"]` 或 `["manual"]` 或 `[]`，不含 `external` |
| `external_calls` | §2.3；畫面常駐「外部模型呼叫：0」 |

* **失敗**：他案、不存在、或 `run_id` 不是地端分析 → 404 `not_found`。
* **重試**：`POST /api/v1/runs/{run_id}/fallback`，`{ "fallback": "retry" }`（core §3.8，CORE-3 提供，不是 ONPR 的端點）。只有 `ERROR` 可重試；處理器用節點層鍵，重試不產生第二份結果、已有結果的資料不重跑。

### 3.5 登錄人工研判（地端不可用或部分失敗時）

`POST /api/v1/projects/{project_id}/onprem/manual-findings`

* **對應**：FR-ONPR-08、10（人工流程可繼續）；feature 07「地端不可用時改用人工研判」（Then 人工研判的結果標明分析方式為「人工」）；UIUX 人工研判表單。
* **CORE／TRIA 操作**：呼叫 **TRIA 的「模組呼叫用」登錄入口**（工程開發2 在 TRIA 開；不是 HTTP 端點，API 不對外開放，A.11）。ONPR 經 `computed` 帶入 `analysis_mode=manual`、`analysis_source`、`derived_from`（依請求的 `data_id` 帶入被分析的逐字稿版本）與 `usable`；公開的 TRIA 證據端點拒收這些鍵。不經模型閘道，所以**預算已達與地端不可用都不影響**。
* **權限**：專案成員即可（A1）；`module:*` 不得登錄。
* **請求標頭**：`Idempotency-Key`（必帶，A6）。
* **請求 body**：`{ "data_id": "T-07", "paragraph": 3, "content": "…" }`，三項必填。研判人由介面層解出；`kind`、`analysis_mode`、`analysis_source`、`usable`、`created_by` 不接受輸入（由伺服器填）。
* **檢查順序**：成員且是人 → `data_id` 是本專案證據 → `paragraph` 在該資料的段落範圍（1～`paragraph_count`）→ `content` 非空白 → 寫入（`question_or_task_ref`、`round_ref`、`consent_scope`、`reviewer_id` 沿用來源資料）。
* **成功回應**：`201 Created`，`ManualFindingOut`：Evidence 本體加 `analysis_mode_label="人工"`、`review_status="pending_interpretation"`。同鍵同內容重複送出回 `200`。人工結果與地端結果出現在**同一個審核佇列**（FR-ONPR-08；佇列是 TRIA 的證據清單，D3）。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員，或資料屬他案 | 404 | `not_found` | |
| `paragraph` 超出範圍 | 422 | `validation_failed` | `param=["paragraph"]` |
| `content` 空白、缺欄位、多給欄位 | 422 | `validation_failed` | |
| 沒帶 `Idempotency-Key` | 422 | `validation_failed` | |
| 同鍵不同內容 | 409 | `version_conflict` | |
| `module:*` 身分 | 403 | `permission_denied` | |

### 3.6 外部呼叫計數與處理紀錄

`GET /api/v1/projects/{project_id}/onprem/status`

* **對應**：FR-ONPR-05、06；AI-ONPR-01、04、05；UIUX O6（側欄「外部模型呼叫：0」與處理紀錄）。
* **權限**：專案成員即可。
* **成功回應**：`200`，`OnpremStatusOut`：`external_calls`（§2.3）、`onprem_calls`、`processing_log[]`。每筆 `processing_log`：`call_id`、`run_id`、`route`、`outcome`（`ok`／`error`／`blocked_budget`）、`called_at`、`latency_ms`、`cost`、`result_count`（該 run 已寫入的結果筆數）。**不含任何內容、不含 prompt**（A7；驗收：連續 6 字比對為 0，依 ADR-008；AI 規格 R3 原寫 8 字，待同步）。資料來源就是 `ModelCallRecord` 加 run 的結果筆數；run 的狀態轉換歷程 demo 不保存（ADR-004 A.7），所以沒有「事件」欄（D9）。
* **失敗**：非成員 404。

---

## 4. 與 SRS 的對照（驗收追溯）

| 端點 | FR | BDD Scenario（feature 07） | 切片 |
| --- | --- | --- | --- |
| `GET …/onprem/data`（§3.1） | FR-ONPR-01、09 | Background（資料負責人已指定走地端）；機敏內容不送外部模型（未知分級，SRS §6.2 #4 缺口） | ONPR-1、2 |
| `POST …/onprem/routing`（§3.2） | FR-ONPR-01 | Background（已要求指定資料走地端） | ONPR-1 |
| `POST …/onprem/analyses`（§3.3） | FR-ONPR-02、03、04 | 在核准環境分析機敏資料 | ONPR-1 |
| `POST …/onprem/analyses`，重複與失敗路徑（§3.3） | FR-ONPR-05、09 | 機敏內容不送外部模型 | ONPR-2 |
| `GET …/onprem/analyses/{id}`（§3.4） | FR-ONPR-03、04、07、11 | 在核准環境分析機敏資料；地端不可用時改用人工研判（部分失敗 PARTIAL，SRS §6.2 #5 缺口） | ONPR-1、3 |
| `POST …/onprem/manual-findings`（§3.5） | FR-ONPR-08、10 | 地端不可用時改用人工研判；達案預算時停止新增計費工作，人工流程可繼續 | ONPR-3、4 |
| `POST …/onprem/analyses`，預算已達（§3.3） | FR-ONPR-10 | 達案預算時停止新增計費工作，人工流程可繼續 | ONPR-4 |
| `GET …/onprem/status`（§3.6） | FR-ONPR-05、06 | 機敏內容不送外部模型（Then 未送外部、處理紀錄不含受限制內容） | ONPR-2 |

ONPR-1 DoD 對應：成員指定一份機敏文字走地端（§3.2）→ 發起分析（§3.3）→ 結果卡顯示「地端」、來源段落、待研究員判讀（§3.4）→ 結果出現在與一般案件相同的審核佇列（D3）。

**BDD 綁定（預計）**：`backend/tests/bdd/steps/test_07_onprem_sensitive_analysis.py` 綁四個 Scenario。模型一律用 `FakeModelClient`（`onprem_available=False` 模擬地端不可用，`external_call_count()` 驗外送為 0，預算用 `budget_limit`）；另有 `RUN_LOCAL_MODEL=1` 才跑的真模型測試。輸出檢查沿用 `evals/checks/ONPR-check_output.py` 的 O1~O5、R1~R4（移植成 `modules/onpr/checks.py`）。**真實停機實測**（關掉 Ollama 跑一次，AI 規格 §6 未驗證項）待程式期。

---

## 5. 之後的切片與延後項

| 切片 | 內容 | 待決點 |
| --- | --- | --- |
| ONPR-2~4 | 邊界、失敗、預算 | 端點已含在 §3.3～§3.6；差在 BDD 缺口（SRS §6.2 #4、#5） |
| ONPR-5（延後） | 多案件、非桌面；受控外部環境第二路徑；「可外送」資料地端失敗後改走外部（demo 已決不改） | Q-004 |
| 其他資料類型 | 原型、操作紀錄、影音（影音須先經 ADR-008 遮蔽審核） | 隨 CLIP 延後；本草案只有文字 |

---

## 6. 待確認與差異（SRS、ADR 或契約之間的矛盾，不直接改）

| # | 狀態 | 差異或問題 | 出處或處理者 |
| --- | --- | --- | --- |
| D1 | 已決（備註） | SRS 寫「資料負責人指定、授權研究員分析」，demo 不分角色（A1）。真案要重啟角色模型，屆時 §3.2、§3.3 的權限檢查才有內容 | PM |
| D2 | **已決**（v0.2） | 原「Evidence 缺來源欄位」：A.11 新增 `Evidence.derived_from`（list&lt;ref&lt;Evidence&gt;&gt;，系統欄位，只由 ONPR 經 `computed` 寫），`analysis_mode`、`analysis_source` 也列系統欄位；段落以換行切分、資料名稱取首行前 20 字（顯示用，不存）。仍待實作：`Evidence.system_fields` 加三個欄位並讓 TRIA 公開端點拒收；`DataRoutingAssignment` 契約新增（版本化、`allow_new_version=False`）。AI 規格與 UIUX 提到的 `source_refs`、`review_queue` 以 `derived_from` 與「TRIA 清單篩選」取代，需同步改字 | ADR-004 A.11；CORE、AI科學家、UIUX |
| D3 | **已決**（v0.2，實作依賴 TRIA） | 「進入同一審核佇列」＝TRIA 證據清單（回應加 `analysis_mode`、`analysis_source`，可依 `kind=ai_observation` 篩選）；研究員「判讀可採用」＝以自己名義登錄一筆人工研判，AI 結果維持 `usable=false` 不被改寫（A.11 第 5 點）。TRIA 清單加欄位與篩選、以及「模組呼叫用」登錄入口，都由工程開發2 在 TRIA 實作 | 工程開發2（TRIA） |
| D4 | **已決**（v0.2） | `UNAVAILABLE`／`BUDGET_STOPPED` 由 `Run.error_code`（enum：`local_model_unavailable`、`budget_exceeded`、`model_output_invalid`、`timeout`、`internal`；`ERROR` 時必填）推得，不再掃模型呼叫紀錄（A.11 第 7 點）。程式期 core 加欄位；`model_output_invalid` 升為 core 共用錯誤碼 | CORE（工程開發1），程式期 |
| D5 | 待決 | UIUX 的「走地端」是可開可關的開關；契約只有 `onprem`、沒有取消（A.11 確認不可修改）。本檔只支援「開」，UIUX 開關開啟後應停用（或標「已指定，不可取消」） | UIUX、PM |
| D6 | **已決**（v0.2） | 呼叫粒度：**每份資料一次模型呼叫**（A.11），讓 FR-ONPR-11（部分資料失敗＝PARTIAL）可驗；AI 規格實測是一次呼叫處理兩份，耗時隨資料數增加，demo 可接受 | 架構師（已決） |
| D7 | 待使用者決定（P3） | `exportable`（可外送）資料能否用地端分析：架構師推薦「可，指定後視同機敏」，本檔暫依此（§3.1 不列未指定的 `exportable`，發起分析回 422） | PM |
| D8 | **已決**（v0.2） | `onpr→tria.service` 的依賴邊在 08 的上游表已有，不需另補；ONPR 呼叫的是 TRIA 的模組呼叫用入口（不是 HTTP） | 工程開發1 |
| D9 | 已知落差 | AI 規格的 `processing_log` 有「事件」欄，demo 不保存 run 狀態轉換歷程（ADR-004 A.7），所以本檔的紀錄只有呼叫層資訊（§3.6）。要不要保存事件，看 Q-005 | 架構師、PM |
| D10 | 已決（備註） | SRS §3.3「他案成員要求發起分析」寫狀態 `ERROR`；API 一律 404（core 的做法）並記稽核。畫面文案由前端處理 | CORE |
| D11 | **已決**（v0.2） | 逾時分兩個設定鍵、不共用（A.11 第 6 點）：AI 管家（同步）60 秒；Worker 長任務（預檢、地端分析、方向分類、產生交付）`model.timeout` 120 秒。ONPR 屬後者：實測冷啟動 57 秒在 120 秒內。設定檔要新增管家專用的鍵（目前只有 `model.timeout: 120`），數值寫進量測紀錄 | 架構師（已決）；CORE、GUIDE（程式期） |
