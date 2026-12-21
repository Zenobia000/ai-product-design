# HNDF 0→1 交接端點草案（HNDF-1）

> **版本:** v0.2 草稿（依架構師 T81 決定改寫帶入項位置）| **任務:** T73 | **語域:** L3（工程）
>
> **v0.2 改動**：帶入項改放新物件 **HandoffRecord**（ADR-004 A.11 第 1 點，採 B 案），交接**不建立 Round**；`Round.carried_items`／`Round.gaps` 移除。§2.1、§2.2、§3.2、§3.3、§3.4 因此改寫，原 D1 已決。
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) **A.11 第 1 點**（HandoffRecord；T81，提議中，在架構師分支 `docs/adr-004-dirc-onpr-hndf-contracts`）、A.2 的 `Project.source_project_ref`、A.5 的 `Decision`（direction）。A.11 與上文衝突時以 A.11 為準。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)。專案（§3.13）、判重鍵（§3.0）、錯誤格式（§4）引用它，本檔不重寫。
> * 需求：[05-HNDF SRS](../18_srs/05-HNDF-zero-to-hundred-handoff.md)、[feature 11](../03_bdd/features/11-zero-to-hundred-handoff.feature)、[UIUX 畫面規格](../design/onpr-hndf-screens-spec.md) §3、§6、[DIRC-api-draft](./DIRC-api-draft.md)（已核可方向）、[KICK-api-draft](./KICK-api-draft.md)（研究設定）。格式比照 [REDS-api-draft](./REDS-api-draft.md)。
>
> **狀態**：欄位與規則依 ADR-004 A.11 與 CORE 草案；路徑與狀態碼是 HNDF 的提議。程式預計放在 `backend/src/insightdock/modules/hndf/`（現為空殼）。**文件規劃期：尚未實作，不動 `backend/`。**
>
> **範圍**：HNDF-1（FR-HNDF-01~03）：把已核可的 0→1 方向帶進一個新的 1→100 專案。HNDF-2（既有產品開案）、HNDF-3（上線成效）、HNDF-4（不可比、待觀察）只列名稱與待決（§5）。**本模組沒有 AI**（SRS §4），不呼叫模型閘道、不需要 Worker 處理器，`worker.build_handlers` 不新增項目。

**名詞對照**：SRS 的「新輪次」在資料層是「**新的 1→100 專案＋一份 HandoffRecord**」，不是 `Round` 物件。`Round`（測試或訪談輪次）仍在 PLAN 有測試計畫之後才建立（A.11 第 1 點）。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| A1 | **demo 不分角色**：來源專案的成員都能預覽與開啟；他案帳號一律 404。「PM 按下開啟」在 demo 是「成員按下」，不檢查角色 | 已決（使用者，2026-12-21；SRS §3.1 人工把關點） |
| A2 | **新輪次＝新的 1→100 專案**，以 `Project.source_project_ref` 指回 0→1 專案；不建在同一專案下。帶入項放 HandoffRecord（B 案）定案 | **已決（使用者，2026-12-21）**；UIUX §9 #4；ADR-004 A.11 第 1 點 |
| A3 | **帶入＝引用**：`HandoffRecord.carried_items[].source_ref` 指 0→1 的物件版本，**永不改**；在新輪次修改只寫 `override`；0→1 物件一律不被寫入 | 已決（ADR-004 A.11 第 1 點；UIUX §9 #5） |
| A4 | 只有「已核可推進」的方向能開：該 0→1 專案最新一筆 direction 決策的結果為 `proceed`，且其 `target_ref` 是研究設定**目前最新版**；其他情況 409 並說明原因，**系統不自動開** | 暫定（PM 暫定 2026-12-21，使用者可推翻；SRS §6.2 #3） |
| A5 | 六類帶入項：客群、問題、假設、原型連結、成功條件、證據。缺漏的類別**不擋建立**：記入 `gaps`，新專案標 `PARTIAL` | 已決（SRS §3.3；UIUX H5）；P4 推薦同此，待使用者決定 |
| A6 | 建立新專案與 HandoffRecord 必須帶 `Idempotency-Key`，沒帶回 422（core 統一檢查） | 已決（PM） |
| A7 | 只接受人為操作者：`module:*` 不得開啟、不得修改帶入項 | 引用 CORE §2.1 |
| A8 | 新專案成員＝開啟者＋來源專案**開啟當下**的全部成員（讓帶入項在新專案內讀得到） | **待使用者決定（P2）**；本檔暫依架構師推薦 |
| A9 | 同一個方向決策可以開多個新專案（不同 `Idempotency-Key`）；預覽回應列出已由此決策開過的專案，避免誤開 | **待使用者決定（P1）**；本檔暫依架構師推薦 |
| A10 | `evidence` 類帶入項**不可** override（證據是事實） | 已決（ADR-004 A.11） |

路徑前綴：`/api/v1/projects/{project_id}`，其中 `{project_id}` 是**來源 0→1 專案**，除非特別說明。HNDF 端點在架構 §4.4 目前不存在，屬缺口。

**型別化模型（OpenAPI）**：請求 `HandoffInput`、`OverrideInput`，都 `extra=forbid`；回應 `HandoffPreviewOut`（含 `PreviewItemOut`、`PriorHandoffOut`）、`HandoffOut`（含 `CarriedItemOut`）。新建回 201，重複送出命中回 200。

---

## 2. 物件與推算欄位

### 2.1 儲存的物件

**HandoffRecord（交接紀錄，新物件，ADR-004 A.11 第 1 點）**：版本化，**存在新專案內**，每個由交接建立的 1→100 專案一份；`check_refs_in_project=false`（來源引用跨專案）。契約目前**還沒有**，要加在 `core/contracts/` 並註冊 `OBJECT_KINDS`（程式期）。

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| --- | --- | --- | --- | --- |
| 共同信封 | `project_id`＝**新專案** | — | 是 | 系統 |
| `source_project_ref` | 來源 0→1 專案（含版本） | ref&lt;Project&gt; | 是 | 計算結果（`computed`） |
| `decision_ref` | 開啟所依據的方向決策（`proceed`） | ref&lt;Decision&gt; | 是 | 計算結果（`computed`） |
| `carried_items` | 每項 `{kind, source_ref, override, override_reason}` | list&lt;CarriedItem&gt; | 是 | 見下 |
| `gaps` | 缺漏的帶入類別 `{kind, reason}` | list | 是（可空） | 計算結果（`computed`） |

`CarriedItem`：`kind`∈{`segment`,`problem`,`hypothesis`,`prototype`,`success_criteria`,`evidence`}；`source_ref` 指 0→1 物件版本，**永不改**；`override` 是在新輪次修改後的文字（`null`＝沿用來源）；`override_reason` 是使用者寫的修改理由（選填）。

來源對照（`source_ref` 都指向 0→1 專案內的物件版本；取決策的 `target_ref` 那一版，不是開啟當下的最新版）：

| `kind` | 來源物件與欄位 | 筆數 |
| --- | --- | --- |
| `segment` | 研究設定（KickoffSetup）的 `segment` | 1；空白則進 `gaps` |
| `problem` | 研究設定的 `problem` | 1；同上 |
| `hypothesis` | 研究設定的 `need_hypotheses` 與 `business_hypotheses`（畫面分開顯示，資料層為**同一項**，override 蓋整個假設區塊，D4） | 1；兩者皆空則進 `gaps` |
| `success_criteria` | 研究設定的 `decision_criteria`（成功條件取 KICK 判定條件，PM 暫定 2026-12-21） | 1；同上 |
| `prototype` | 首個方案的原型版本（DIRC-4 產出）。**DIRC-4 尚未做，目前恆缺**（D5） | 0 或 1 |
| `evidence` | 來源專案內 `usable=true`、`retracted=false`、`kind=human_observation` 的證據，每筆一項 | 0～N |

**其餘物件**：`Project`（新）：`path=one_to_hundred`、`name`、`source_project_ref`；`status` 保持預設 `draft`（那是 0→1 設定狀態，D6）。**不建立 `Round`、不建立 TestPlan。**

### 2.2 系統欄位怎麼走 `computed=`（ADR-004 A.1、A.11）

* `Project.source_project_ref` **列入 `Project.system_fields`**（A.11 第 7 點）：通用建立路徑帶它回 422，只有 HNDF 經 `computed={"source_project_ref": …}` 寫得進去。`ProjectService.create_project` 目前沒有這個參數，程式期改成接收 `computed`。
* `HandoffRecord.system_fields = {source_project_ref, decision_ref, gaps, carried_items}`，全部只能由 HNDF 經 `computed=` 寫入，**沒有任何 API 請求能直接帶這些鍵**。`carried_items` 雖含使用者可填的 `override`，但請求只送 `override` 與理由（§3.4 `OverrideInput`），由 HNDF 把它**合併進舊版的 `carried_items`** 再以 `computed` 寫新版。
* **只能改 override 的保證（A.11）**：新版 `carried_items` 的 `kind`、`source_ref` 與前版逐項相同，由 HNDF service 在寫入前比對；契約的單一物件驗證看不到前版，所以另有測試（把 `source_ref` 改掉的新版被拒絕）。
* 沒有任何欄位走 `system_only_fields`（那是 core 撤回流程專用，名稱與實作 `core/versioning.py` 一致）。

### 2.3 讀取時推算的欄位（不儲存）

| 欄位 | 規則 | 對應 FR |
| --- | --- | --- |
| `eligible`／`blocked_reason` | 依 A4：`direction_not_approved`（沒有決策，或最新是 `pivot`／`need_evidence`／`stop`）／`approval_stale`（決策對象不是研究設定最新版）。可開則 `eligible=true` | FR-HNDF-01 |
| `state`（新專案的交接狀態） | **由 HandoffRecord 推算**：`gaps` 為空且六類都有 `source_ref`（`evidence` 至少一筆）→ `DONE`；有任何 `gaps` → `PARTIAL`。`OPENING`、`ERROR` 是請求處理中與失敗，不儲存 | SRS §2.2 |
| 每個帶入項的 `origin` | `override` 為 `null`→`zero_to_one`；有 `override`→`new_round`（「改自 0→1 v1」＝`source_ref` 加 `override` 是否為 null，不需要另建物件）。標籤文字由前端組 | FR-HNDF-03 |
| `resolved`（顯示用內容） | 讀取來源物件對應欄位的**當下內容**（來源版本固定，內容不變）；`override` 非 null 時另回 `override` 文字。**不放寬 `resolve_as` 與專案隔離**：由 core 提供**專用唯讀方法**（程式期新增，例如 `read_carried_source`），以呼叫者身分先檢查他是不是**來源專案成員**，是才回內容，否則該項回 `access="source_project_no_access"` 與空內容（「無來源權限」，ADR-004 A.11 第 1 點，定案）。證據項另回來源證據的撤回狀態 | FR-HNDF-02、H6 |

---

## 3. 端點（HNDF-1）

### 3.1 預覽可帶入的內容

`GET /api/v1/projects/{project_id}/handoff-preview`

* **對應**：FR-HNDF-01、02（缺項先標出）；UIUX H1（來源卡、預覽）。
* **權限**：來源專案成員即可（A1）；他案 404。
* **前提**：專案是 0→1，否則 409 `invalid_state`。
* **成功回應**：`200`，`HandoffPreviewOut`：

| 欄位 | 說明 |
| --- | --- |
| `source_project` | `{id, version, name}` |
| `kickoff_ref` | 研究設定的目前最新版 |
| `decision` | 最新一筆 direction 決策（`id`、`outcome`、`reason`、`decided_by`、`decided_at`、`target_ref`）；沒有為 `null` |
| `eligible`、`blocked_reason` | §2.3 |
| `items[]` | 六類預覽：`PreviewItemOut`：`kind`、`source_ref`（缺為 `null`）、`gap`（缺漏原因）、`summary`（內容摘要）。`evidence` 每筆一列 |
| `state_if_opened` | `DONE` 或 `PARTIAL` |
| `prior_handoffs[]` | 已由**同一個方向決策**開過的新專案：`PriorHandoffOut`（`project_id`、`name`、`created_by`、`created_at`），沒有為空陣列（A9 的防誤開） |

不論是否 `eligible` 都回預覽（UIUX H1：其他決策顯示原因、按鈕不出現）。
* **失敗**：非成員、不存在 → 404；專案不是 0→1 → 409 `invalid_state`。

### 3.2 開啟 1→100 新輪次

`POST /api/v1/projects/{project_id}/handoffs`

* **對應**：FR-HNDF-01、02、03（人工把關點）；feature 11「帶入 0→1 成果開啟新輪次」。UIUX H1 按鈕、H2 結果。
* **CORE 操作**：[§3.13 `create_project`](./CORE-interface-draft.md)（`path=one_to_hundred`，`computed={"source_project_ref": …}`）＋ HandoffRecord v1（`create_v1`，`computed` 帶 `source_project_ref`、`decision_ref`、`carried_items`、`gaps`）＋成員加入（A8）。**不呼叫 `create_round`。**
* **權限**：來源專案成員即可（A1）；`module:*` 不得開啟（A7）。操作者成為新專案成員，其餘成員依 A8 加入。
* **請求標頭**：`Idempotency-Key`（必帶，A6）。專案的作用域是**呼叫者＋鍵**（新專案還沒有 `project_id`，同 CORE §3.0 的 `create_project`）；HandoffRecord 用建立層鍵 `{key}:handoff`（在新專案範圍內）。
* **請求 body**：

```json
{ "name": "社區共餐預約・1→100", "decision_ref": { "id": "…", "version": 1 } }
```

`name`、`decision_ref` 必填；`decision_ref` 是 PM 畫面上看到的方向決策（`GET …/handoff-preview` 的 `decision`）。`source_project_ref`、`carried_items`、`gaps`、`state`、`status` 等不接受輸入（多給回 422）。
* **檢查順序**（任一不過就不建立任何東西；被拒請求只進稽核紀錄）：
  1. 成員且是人。
  2. 欄位齊全；`name` 非空白 → 否則 422。
  3. 來源專案是 0→1 → 否則 409 `invalid_state`。
  4. `decision_ref` 是本專案的 direction 決策 → 否則 422 `reference_not_found`。
  5. **已核可**：該決策的 `outcome` 是 `proceed`，**且是本專案最新一筆 direction 決策** → 否則 409 `direction_not_approved`（新增錯誤碼，放 `modules/hndf/errors.py`，`state_error` 類，比照 REDS 的 `issue_not_supported`，D7）。
  6. **舊版阻擋**：決策的 `target_ref`（研究設定）不是目前最新版 → 409 `stale_version`（NFR-02）。
  7. 組出六類帶入項與 `gaps`（§2.1）。
  8. 建立專案 → 建立 HandoffRecord v1 → 加入成員。任何一步失敗：回錯誤，且**同一個 `Idempotency-Key` 重送會補完缺的部分**，不會產生第二個專案（D8）。
* **成功回應**：`201 Created`，`HandoffOut`：`project`（新專案）、`handoff_record_ref`、`source_project_ref`、`decision_ref`、`carried_items[]`（`CarriedItemOut`：`kind`、`source_ref`、`origin`、`override`、`override_reason`、`resolved`）、`gaps[]`、`state`（§2.3）、`created_by`、`created_at`。**來源 0→1 專案的任何物件版本與數量不變**（寫入前後比對，FR-HNDF-02）。同鍵同內容重複送出回 `200` 與既有結果（NFR-02；只有一個新專案）。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非來源專案成員，或專案不存在 | 404 | `not_found` | A1 |
| 來源專案不是 0→1 | 409 | `invalid_state` | |
| `name` 空白、缺 `decision_ref`、多給欄位、型別錯 | 422 | `validation_failed` | `param` 是欄位名 |
| 沒帶 `Idempotency-Key` | 422 | `validation_failed` | `param=["Idempotency-Key"]` |
| `decision_ref` 不存在或不是 direction 決策 | 422 | `reference_not_found` | |
| 方向未核可（無決策或最新不是 `proceed`） | 409 | `direction_not_approved` | message 說明須先在 DIRC 記錄「推進」；系統不自動開（FR-HNDF-01） |
| 決策對象研究設定已有新版 | 409 | `stale_version` | 請重新檢視後再開 |
| 同鍵同內容重複送出 | 200 | — | 回既有結果 |
| 同鍵不同內容 | 409 | `version_conflict` | |
| `module:*` 身分 | 403 | `permission_denied` | A7 |

### 3.3 查新輪次與來源版本

`GET /api/v1/projects/{project_id}/handoff`（這裡的 `{project_id}` 是**新的 1→100 專案**）

* **對應**：FR-HNDF-02、03（重開後仍查得到、每項指出來源版本）；feature 11「帶入 0→1 成果開啟新輪次」（Then 帶入項保留來源版本）；UIUX H2。
* **權限**：新專案成員即可；他案 404。
* **成功回應**：`200`，`HandoffOut`（同 §3.2，取 HandoffRecord 的**最新版本**；`state` 由它推算，§2.3）。每個帶入項帶 `kind`、`source_ref`（來源專案內的 `{id, version}`）、`origin`、`override`、`override_reason`、`resolved`，證據項另帶 `consent_scope`、`reviewer_id`、來源證據 ID（FR-HNDF-02；UIUX H6）。`source_project_ref` 與來源專案名稱一併回傳，前端據此畫「來自 0→1・研究設定 v1」。
* **失敗**：他案、不存在 → 404；專案不是由交接建立的（沒有 HandoffRecord） → 409 `invalid_state`（既有產品開案屬 HNDF-2）。

### 3.4 在新輪次修改帶入項（只改 override）

`POST /api/v1/projects/{project_id}/handoff/carried-items/{kind}/override`（`{project_id}` 是新專案）

* **對應**：FR-HNDF-03（在新輪次修改任一帶入項會產生新版本，0→1 來源版本內容不變）；UIUX H4。
* **CORE 操作**：寫入層：HandoffRecord 新版本（`expected_prev_version`）。
* **權限**：新專案成員即可；`module:*` 不得（A7）。
* **請求 body**：`{ "expected_prev_version": 1, "override": "…", "override_reason": "…" }`。`override` 是修改後的文字，`null` 表示取消修改（回到沿用來源）；`override_reason` 選填。`kind` 取自路徑（`segment`／`problem`／`hypothesis`／`success_criteria`／`prototype`）。不接受 `source_ref`、`kind` 等其他欄位（多給回 422）。
* **行為**：讀 HandoffRecord 最新版 → 比對 `expected_prev_version` → 只把該項的 `override`、`override_reason` 換掉，`kind`、`source_ref`、其他項、`gaps` 全部原樣 → 以 `computed` 寫新版本（`prev_version`＝前版）。**0→1 來源物件不被寫入**（測試比對來源專案寫入前後）。畫面顯示「新輪次 v2（改自 0→1 v1）」，來源 v1 內容不變。
* **成功回應**：`201 Created`，`HandoffOut`（新版本）。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非成員、不存在 | 404 | `not_found` | |
| `expected_prev_version` 不是最新 | 409 | `stale_version` | 請重新讀取（寫入層，CORE §3.0） |
| `kind` 是 `evidence`（A10） | 422 | `validation_failed` | `param=["kind"]`，說明證據不可修改 |
| `kind` 不是六類之一，或該項在 `gaps`（沒有可修改的對象） | 422 | `validation_failed` | `param=["kind"]` |
| `override` 空白字串 | 422 | `validation_failed` | 要取消修改請傳 `null` |
| `module:*` 身分 | 403 | `permission_denied` | |

---

## 4. 與 SRS 的對照（驗收追溯）

| 端點 | FR | BDD Scenario（feature 11） | 切片 |
| --- | --- | --- | --- |
| `GET …/handoff-preview`（§3.1） | FR-HNDF-01、02 | 帶入 0→1 成果開啟新輪次（Given 已核可方向） | HNDF-1 |
| `POST …/handoffs`（§3.2） | FR-HNDF-01、02、03 | 帶入 0→1 成果開啟新輪次（When 開啟新輪次；Then 帶入項與來源版本） | HNDF-1 |
| `POST …/handoffs`，缺漏與未核可（§3.2） | FR-HNDF-02（缺項標示）、FR-HNDF-01（不自動） | 無（SRS §6.2 #3、#7 缺口；BDD 只有一個 Scenario 涵蓋六類帶入） | HNDF-1 |
| `GET …/handoff`（§3.3） | FR-HNDF-02、03 | 帶入 0→1 成果開啟新輪次（Then 保留來源版本） | HNDF-1 |
| `POST …/handoff/carried-items/{kind}/override`（§3.4） | FR-HNDF-03（修改產生新版本） | 無（SRS 缺口） | HNDF-1 |

HNDF-1 DoD 對應：PM 對已核可方向預覽（§3.1）→ 開啟新輪次（§3.2）→ 新專案內看到客群、問題、假設、原型連結、成功條件與證據，每項指出來源版本（§3.3）→ 重開頁面仍查得到。

**BDD 綁定（預計）**：`backend/tests/bdd/steps/test_11_zero_to_hundred_handoff.py` 綁「帶入 0→1 成果開啟新輪次」。未綁：「直接從既有產品開案」（HNDF-2）、「上線後登錄成效並開啟下一輪」（HNDF-3）、「條件不可比時標示限制」（HNDF-4）。種子：專案甲（0→1）需要一筆 `proceed` 決策與（依 D5）一個首個原型，才有完整 `DONE` 的示範；沒有原型的版本示範 `PARTIAL`。

---

## 5. HNDF-2 以後（只列名稱與待決，不展開）

| 切片 | 內容 | 待決點 |
| --- | --- | --- |
| HNDF-2 | 以既有產品開案：`POST /api/v1/projects`（沿用 core，`path=one_to_hundred`，不帶 `source_project_ref`、沒有 HandoffRecord）後直接進 PLAN | 專案其實已有 0→1 專案時的行為（SRS §3.3、§6.2 #10）；既有產品的原型連結或上線版本資訊放哪裡（可能是第一個 PrototypeVersion） |
| HNDF-3 | 上線成效登錄（版本、一項指標、觀察期間、回饋來源）、連回原決策、開啟下一輪 | 需要新物件 `LaunchResult`（ADR-004 附錄 A 沒有）；連回的是 adoption 決策；「下一輪」是新專案還是同專案新輪次（FR-HNDF-08 與 A2）；缺項與找不到原決策的行為（SRS §6.2 #5）；可比性 `state` 判定是**系統欄位，屆時走 `computed=`** |
| HNDF-4 | 條件不可比、待觀察、原型與上線分區 | 精確比對規則與「已改善」判斷（Q-002） |
| HNDF-5 | 上線指標自動串接、多輪次自動規劃 | 延後（PRD §4.4） |

---

## 6. 待確認與差異

| # | 狀態 | 差異或問題 | 出處或處理者 |
| --- | --- | --- | --- |
| D1 | **已決**（使用者 2026-12-21 定案 B 案；v0.2） | 原「Round 在交接當下無法建立」：架構師採 B 案、使用者確認「交接時另開 1→100 新專案」，帶入項改放 HandoffRecord，Round 不動，`Round.carried_items`／`Round.gaps` 自 A.2 移除；§2.1、§3.2、§3.4 已照改 | ADR-004 A.11 第 1 點（T81，提議中） |
| D2 | 待實作 | `Project.system_fields` 加 `source_project_ref`；`create_project` 經 `computed` 接收；`HandoffRecord` 契約新增並註冊 `OBJECT_KINDS`；`RoundService` 與 `Round` 契約要刪掉 `carried_items`、`gaps`（A.2 移除） | CORE（工程開發1），程式期 |
| D3 | 待使用者決定（P2；讀取方式已決） | 新專案成員是誰（A8）待決。**讀取已決**：`resolve_as` 不放寬，用 core 專用唯讀方法檢查呼叫者是否為來源專案成員（§2.3），不是就顯示「無來源權限」，所以即使 A8 不複製成員也不會洩漏來源內容。HandoffRecord 的 `check_refs_in_project=false` 是**整個物件**免檢，不只 `source_ref`：`decision_ref` 與其他欄位的引用也不再被檢查，實作時要自行確認它們都指向預期專案（`decision_ref` 屬來源專案） | PM、架構師 |
| D4 | 備註 | A.11 的 `CarriedItem` 一種 `kind` 一項（`evidence` 除外）。UIUX 畫面把「假設」分成需求假設與商業假設兩塊，資料層是同一項，override 要蓋整個假設區塊。若要分開 override，要拆成兩個 `kind`（需改 A.11 與 SRS 名詞） | UIUX、架構師 |
| D12 | 備註 | 使用者 2026-12-21 決定 KICK 材料齊備＝七項都要填並確認判定條件、不設最少筆數。因此 0→1 專案要到 `ready` 才有完整的客群、問題、假設、成功條件，§2.1 這四類的 `gaps` 在正常流程下不會出現（只有跳過 KICK 流程的資料才會缺）；`prototype` 缺口（DIRC-4）與 `evidence` 為 0 筆仍會出現 | KICK |
| D5 | 已知缺口 | `kind=prototype` 的來源是 DIRC-4 的首個方案，**DIRC-4 尚未實作**，連資料契約都沒有，所以真實流程下恆為 `PARTIAL`（缺原型連結）。UIUX 種子假設 `meal-proto` v1 已登錄；種子要預先寫一個 PrototypeVersion 才能示範 `DONE` | DIRC-4、種子 |
| D6 | 備註 | `Project.status`（`draft`／`awaiting_confirmation`／`ready`）語意是 0→1 設定狀態；1→100 專案沒有對應意義，一律預設 `draft`，前端不讀（A.11） | KICK、UIUX |
| D7 | 待補 | 錯誤碼 `direction_not_approved`：CORE §4.2 沒有，放 `modules/hndf/errors.py`（409，`state_error`）。CORE 想收進去再搬 | CORE |
| D8 | 待決 | 兩到三個寫入（專案、HandoffRecord、成員）不在同一個交易，本檔用「同鍵重送補完」。缺點：中途失敗時使用者會看到一個已存在但沒有 HandoffRecord 的專案；`GET …/handoff` 對它回 409 `invalid_state`，重送後補齊。若要更穩，要 core 提供跨物件交易 | CORE |
| D9 | 已決（備註） | 「已核可」判定（最新一筆 proceed、對象是最新版）是本檔對「舊版核可不適用新版」（NFR-02）的解讀；SRS §3.2 只寫「有推進決策」。PM 暫定 2026-12-21，使用者可推翻 | PM |
| D10 | 待使用者決定（P4） | 缺項下是否允許開（A5）。架構師推薦允許並標 `PARTIAL`；若要擋，`blocked_reason` 要加 `incomplete_source` | PM |
| D11 | **已知落差**（已決） | 證據撤回**不跨專案**：`references_to` 只掃同一專案，來源專案撤回證據後，新專案的 HandoffRecord 不會被標 `pending_review`，也不會阻擋新專案的匯出。demo 只在 `resolved` 顯示來源證據的撤回狀態。這與 PRD §4.2（撤回時標記相關結論待複核並阻擋受影響匯出）有落差，列為已知落差（SRS §6.2 #4，Q-005） | 架構師（已決） |
