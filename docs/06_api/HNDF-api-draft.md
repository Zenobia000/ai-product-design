# HNDF 0→1 交接端點草案（HNDF-1）

> **版本:** v0.1 草稿 | **任務:** T73 | **語域:** L3（工程）
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) A.2 的 `Project.source_project_ref`、`Round.carried_items`、`Round.gaps`；A.5 的 `Decision`（direction）。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)。專案、輪次（§3.13）、判重鍵（§3.0）、錯誤格式（§4）引用它，本檔不重寫。
> * 需求：[05-HNDF SRS](../18_srs/05-HNDF-zero-to-hundred-handoff.md)、[feature 11](../03_bdd/features/11-zero-to-hundred-handoff.feature)、[UIUX 畫面規格](../design/onpr-hndf-screens-spec.md) §3、§6、[DIRC-api-draft](./DIRC-api-draft.md)（已核可方向的來源）、[KICK-api-draft](./KICK-api-draft.md)（研究設定）。格式比照 [REDS-api-draft](./REDS-api-draft.md)。
>
> **狀態**：欄位與規則依 ADR-004 與 CORE 草案；路徑與狀態碼是 HNDF 的提議。程式預計放在 `backend/src/insightdock/modules/hndf/`（現為空殼）。**文件規劃期：尚未實作，不動 `backend/`。**
>
> **範圍**：HNDF-1（FR-HNDF-01~03）：把已核可的 0→1 方向帶進一個新的 1→100 專案。HNDF-2（既有產品開案）、HNDF-3（上線成效）、HNDF-4（不可比、待觀察）只列名稱與待決（§5）。**本模組沒有 AI**（SRS §4），不呼叫模型閘道、不需要 Worker 處理器，`worker.build_handlers` 不新增項目。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| A1 | **demo 不分角色**：來源專案的成員都能預覽與開啟新輪次；他案帳號一律 404。「PM 按下開啟」在 demo 是「成員按下」，不檢查角色 | 已決（使用者，2026-12-21；SRS §3.1 人工把關點） |
| A2 | **新輪次＝新的 1→100 專案**，以 `Project.source_project_ref` 指回 0→1 專案；不建在同一專案下 | 已決（UIUX §9 #4，依 ADR-004 附錄 A；SRS §6.2 #10） |
| A3 | **帶入＝引用**：資料層只存來源引用（`Round.carried_items[].source_ref`），不複製內容；來源版本隨引用保留；0→1 的物件一律不被改（寫入不可變） | 已決（UIUX §9 #5；ADR-004 規則 2；SRS §6.2 #9） |
| A4 | 只有「已核可推進」的方向能開新輪次：該 0→1 專案最新一筆 direction 決策的結果為 `proceed`，且其 `target_ref` 是研究設定**目前最新版**；其他情況 409 並說明原因，**系統不自動開輪次** | 暫定（PM 暫定 2026-12-21，使用者可推翻；SRS §6.2 #3） |
| A5 | 六類帶入項：客群、問題、假設、原型連結、成功條件、證據。缺漏的類別**不擋建立**：新輪次標 `PARTIAL`，逐項列在 `gaps` | 已決（SRS §3.2、§3.3；UIUX H5） |
| A6 | 建立新專案與新輪次必須帶 `Idempotency-Key`，沒帶回 422（core 統一檢查） | 已決（PM） |
| A7 | 只接受人為操作者：`module:*` 不得開啟 | 引用 CORE §2.1 |
| A8 | 新專案的成員＝**來源專案在開啟當下的全部成員**（暫定），讓來源引用在新專案內仍符合專案隔離（見 D3） | **暫定**（本檔提議） |

路徑前綴：`/api/v1/projects/{project_id}`，其中 `{project_id}` 是**來源 0→1 專案**，除非特別說明。HNDF 端點在架構 §4.4 目前不存在，屬缺口。

**型別化模型（OpenAPI）**：請求 `HandoffInput`、`CarriedItemRevisionInput`，都 `extra=forbid`；回應 `HandoffPreviewOut`（含 `PreviewItemOut`）、`HandoffOut`（含 `CarriedItemOut`）。新建回 201，重複送出命中回 200。

---

## 2. 物件與推算欄位

### 2.1 儲存的物件（都已在契約，不新增物件種類）

| 物件 | 在 HNDF 的值 | 對應 FR |
| --- | --- | --- |
| `Project`（新） | `path=one_to_hundred`、`name`、`source_project_ref`＝`{id: 來源專案, version: 來源專案最新版}`；`status` 保持預設 `draft`（`status` 的 `draft`／`awaiting_confirmation`／`ready` 是 0→1 設定狀態，1→100 專案不使用，不經 `computed`，D4） | FR-HNDF-01 |
| `Round`（新專案的第 1 輪） | `round_no=1`、`carried_items`、`gaps`、`test_plan_ref`（見 D1：開啟當下還沒有測試計畫） | FR-HNDF-02、03 |
| `CarriedItem` | `{kind, source_ref}`：`kind`∈{`segment`,`problem`,`hypothesis`,`prototype`,`success_criteria`,`evidence`}；`source_ref` 是來源物件的 `{id, version}`（A3） | FR-HNDF-02、03 |

來源對照（A3；`source_ref` 都指向 0→1 專案內的物件版本）：

| `kind` | 來源物件與欄位 | 筆數 |
| --- | --- | --- |
| `segment` | 研究設定（KickoffSetup）的 `segment` | 1，缺（空白）則進 `gaps` |
| `problem` | 研究設定的 `problem` | 1，同上 |
| `hypothesis` | 研究設定的 `need_hypotheses` 與 `business_hypotheses`（兩種分開顯示，同一個 `source_ref`；DONE 要求至少有一條） | 1 |
| `success_criteria` | 研究設定的 `decision_criteria`（成功條件取 KICK 的判定條件，PM 暫定 2026-12-21） | 1，同上 |
| `prototype` | 首個方案的原型版本（DIRC-4 產出，PrototypeVersion）。**DIRC-4 尚未做，目前恆缺**（D5） | 0 或 1 |
| `evidence` | 來源專案內 `usable=true`、`retracted=false`、`kind=human_observation` 的證據，每筆一個 `CarriedItem` | 0～N |

因為客群、問題、假設、成功條件都來自**同一份研究設定版本**，它們的 `source_ref` 相同、靠 `kind` 區分欄位。要保證「帶入的是 PM 核可的那一版」：`source_ref` 取決策的 `target_ref`（A4），不是開啟當下的最新版。

### 2.2 系統欄位怎麼走 `computed=`（ADR-004 A.1）

`Project.source_project_ref`、`Round.carried_items`、`Round.gaps` 都是**由 HNDF 算出、使用者不能填**的欄位，不應是一般欄位：

* 建議在契約宣告 `Project.system_fields = {"status", "source_project_ref"}`、`Round.system_fields = {"carried_items", "gaps"}`（D2）。宣告後，通用 `POST /projects`、`POST /rounds` 與任何一般建立路徑帶這些鍵一律 422，**只有 HNDF 經 `computed=` 才寫得進去**。這同時堵住「用通用端點偽造交接來源」的繞法。
* HNDF 寫入寫法：`create_v1(…, computed={"source_project_ref": ref})`（專案）、`create_v1(…, computed={"carried_items": [...], "gaps": [...]})`（輪次）。目前 `ProjectService.create_project` 沒有 `source_project_ref` 參數，`RoundService.create_round` 把 `carried_items` 當一般欄位傳（`core/rounds.py`），兩者都要改成 `computed`（CORE 改動，D2）。
* 讀取時推算、**不儲存**：見 §2.3。沒有任何欄位走 `system_only_fields`（那只屬 core 的撤回流程）。

### 2.3 讀取時推算的欄位（不儲存）

| 欄位 | 規則 | 對應 FR |
| --- | --- | --- |
| `eligible`／`blocked_reason` | 依 A4：`direction_not_approved`（沒有決策，或最新是 `pivot`／`need_evidence`／`stop`）／`approval_stale`（決策對象不是研究設定最新版）。可開則 `eligible=true`、`blocked_reason=null` | FR-HNDF-01 |
| `state`（新輪次） | 六類都有 `source_ref`（`evidence` 至少一筆）→ `DONE`；有任何缺漏 → `PARTIAL`（`gaps` 逐項列原因）。`OPENING`、`ERROR` 是請求處理中與失敗，不儲存 | SRS §2.2 |
| 每個帶入項的 `origin` | `zero_to_one`（沿用來源）／`new_round`（在新輪次新增或修改，§3.4）。標籤文字由前端組（「來自 0→1・研究設定 v1」「新輪次 v2（改自 0→1 v1）」） | FR-HNDF-03 |
| `resolved`（顯示用內容） | 讀取來源物件對應欄位的**當下內容**（引用即時解析）；來源版本固定，所以內容不會變。解析時以**呼叫者**的身分讀取，沒有讀取權限的項目回 `access="source_project_no_access"` 與空內容（D3） | FR-HNDF-02、H6 |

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
| `items[]` | 六類的預覽：每筆 `PreviewItemOut`：`kind`、`source_ref`（缺為 `null`）、`gap`（缺漏原因，有來源則 `null`）、`summary`（內容摘要）。`evidence` 每筆證據一列 |
| `state_if_opened` | `DONE` 或 `PARTIAL`，供按鈕旁提示 |

不論是否 `eligible` 都回預覽（UIUX H1：其他決策顯示原因、按鈕不出現）。
* **失敗**：非成員、不存在 → 404；專案不是 0→1 → 409 `invalid_state`。

### 3.2 開啟 1→100 新輪次

`POST /api/v1/projects/{project_id}/handoffs`

* **對應**：FR-HNDF-01、02、03（人工把關點）；feature 11「帶入 0→1 成果開啟新輪次」。UIUX H1 按鈕、H2 結果。
* **CORE 操作**：[§3.13 `create_project`](./CORE-interface-draft.md)（`path=one_to_hundred`，`computed={"source_project_ref": …}`）＋ `create_round`（`computed={"carried_items", "gaps"}`）＋成員複製（A8）。
* **權限**：來源專案成員即可（A1）；`module:*` 不得開啟（A7）。操作者成為新專案成員，其餘成員依 A8 加入。
* **請求標頭**：`Idempotency-Key`（必帶，A6）。專案與輪次共用同一個鍵（建立層唯一性含物件種類與範圍，互不干擾）；專案的作用域是**呼叫者＋鍵**（新專案還沒有 `project_id`，同 CORE §3.0 的 `create_project`）。
* **請求 body**：

```json
{ "name": "社區共餐預約・1→100", "decision_ref": { "id": "…", "version": 1 } }
```

`name` 必填；`decision_ref` 是 PM 畫面上看到的方向決策（`GET …/handoff-preview` 的 `decision`），必填。`source_project_ref`、`carried_items`、`gaps`、`state`、`status` 等不接受輸入（多給回 422）。
* **檢查順序**（任一不過就不建立任何東西；被拒請求只進稽核紀錄）：
  1. 成員且是人。
  2. 欄位齊全；`name` 非空白 → 否則 422。
  3. 來源專案是 0→1 → 否則 409 `invalid_state`。
  4. `decision_ref` 是本專案的 direction 決策 → 否則 422 `reference_not_found`。
  5. **已核可**：該決策的 `outcome` 是 `proceed`，**且是本專案最新一筆 direction 決策** → 否則 409 `direction_not_approved`（新增錯誤碼，放 `modules/hndf/errors.py`，`state_error` 類，比照 REDS 的 `issue_not_supported`，D6）。
  6. **舊版阻擋**：決策的 `target_ref`（研究設定）不是目前最新版 → 409 `stale_version`（NFR-02；「舊版核可不適用新版」）。
  7. 組出六類帶入項與 `gaps`（§2.1）。
  8. 建立專案 → 建立第 1 輪 → 複製成員。任何一步失敗：回錯誤，且以**同一個 `Idempotency-Key` 重送會補完缺的部分**，不會產生第二個專案（輪次用建立層鍵 `{key}:round-1`，成員加入本身是冪等的；D7）。
* **成功回應**：`201 Created`，`HandoffOut`：`project`（新專案）、`source_project_ref`、`round`（`id`、`version`、`round_no=1`）、`carried_items[]`（`CarriedItemOut`：`kind`、`source_ref`、`origin=zero_to_one`、`resolved`）、`gaps[]`、`state`（`DONE`／`PARTIAL`）、`created_by`、`created_at`。**來源 0→1 專案的任何物件版本與數量不變**（寫入前後比對，FR-HNDF-02「內容與 0→1 來源版本一致」）。同鍵同內容重複送出回 `200` 與既有結果（NFR-02；只有一個新專案）。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非來源專案成員，或專案不存在 | 404 | `not_found` | A1 |
| 來源專案不是 0→1 | 409 | `invalid_state` | |
| `name` 空白、缺 `decision_ref`、多給欄位、型別錯 | 422 | `validation_failed` | `param` 是欄位名 |
| 沒帶 `Idempotency-Key` | 422 | `validation_failed` | `param=["Idempotency-Key"]` |
| `decision_ref` 不存在或不是 direction 決策 | 422 | `reference_not_found` | |
| 方向未核可（無決策或最新不是 `proceed`） | 409 | `direction_not_approved` | message 說明須先在 DIRC 記錄「推進」；系統不自動開輪次（FR-HNDF-01） |
| 決策對象研究設定已有新版 | 409 | `stale_version` | 請重新檢視後再開 |
| 同鍵同內容重複送出 | 200 | — | 回既有結果 |
| 同鍵不同內容 | 409 | `version_conflict` | |
| `module:*` 身分 | 403 | `permission_denied` | A7 |

### 3.3 查新輪次與來源版本

`GET /api/v1/projects/{project_id}/handoff`（這裡的 `{project_id}` 是**新的 1→100 專案**）

* **對應**：FR-HNDF-02、03（重開後仍查得到、每項指出來源版本）；feature 11「帶入 0→1 成果開啟新輪次」（Then 帶入項保留來源版本）；UIUX H2。
* **權限**：新專案成員即可；他案 404。
* **成功回應**：`200`，`HandoffOut`（同 §3.2，取第 1 輪的**最新版本**）。每個帶入項帶 `kind`、`source_ref`（來源專案內的 `{id, version}`）、`origin`、`resolved`，證據項另帶 `consent_scope`、`reviewer_id`、來源證據 ID（FR-HNDF-02：可回查授權範圍與審核人；UIUX H6）。`source_project_ref` 與來源專案名稱一併回傳，前端據此畫「來自 0→1・研究設定 v1」。
* **失敗**：他案、不存在 → 404；專案不是由交接建立的（沒有 `source_project_ref`） → 409 `invalid_state`（既有產品開案屬 HNDF-2）。

### 3.4 在新輪次修改帶入項（暫定，取決於 D1）

`POST /api/v1/projects/{project_id}/handoff/carried-items/{kind}/revisions`（`{project_id}` 是新專案）

* **對應**：FR-HNDF-03（在新輪次修改任一帶入項會產生新版本，0→1 來源版本內容不變）；UIUX H4。
* **CORE 操作**：寫入層：新版本（`expected_prev_version`）。
* **請求 body**：`{ "expected_prev_version": 1, "content": "…", "index": 0 }`。`content` 是修改後的文字（`segment`、`problem`、`success_criteria` 單一文字；`hypothesis` 以 `index` 指哪一條與哪一類；`evidence` 不可修改，證據是事實，改它會讓血緣失真，回 422）。
* **行為**：把修改後的內容寫成**新專案內**的新物件（來源專案的物件屬另一個專案，不可寫入），再寫新輪次的新版本，該項的 `source_ref` 換成新物件，並記 `derived_from`＝原來源 `source_ref`、`origin=new_round`。0→1 來源版本內容不變（測試比對來源專案寫入前後）。畫面顯示「新輪次 v2（改自 0→1 v1）」。
* **失敗**：`expected_prev_version` 不是最新 → 409 `stale_version`；`kind` 不是六類之一或是 `evidence` → 422；非成員 → 404。
* **為什麼標暫定**：`Round` 目前是「開始即固定」（`allow_new_version=False`），且 `CarriedItem` 沒有 `derived_from`，這個端點需要先決定 D1。

---

## 4. 與 SRS 的對照（驗收追溯）

| 端點 | FR | BDD Scenario（feature 11） | 切片 |
| --- | --- | --- | --- |
| `GET …/handoff-preview`（§3.1） | FR-HNDF-01、02 | 帶入 0→1 成果開啟新輪次（Given 已核可方向） | HNDF-1 |
| `POST …/handoffs`（§3.2） | FR-HNDF-01、02、03 | 帶入 0→1 成果開啟新輪次（When 開啟新輪次；Then 帶入項與來源版本） | HNDF-1 |
| `POST …/handoffs`，缺漏與未核可（§3.2） | FR-HNDF-02（缺項標示）、FR-HNDF-01（不自動） | 無（SRS §6.2 #3、#7 缺口；BDD 只有一個 Scenario 涵蓋六類帶入） | HNDF-1 |
| `GET …/handoff`（§3.3） | FR-HNDF-02、03 | 帶入 0→1 成果開啟新輪次（Then 保留來源版本） | HNDF-1 |
| `POST …/handoff/carried-items/{kind}/revisions`（§3.4） | FR-HNDF-03（修改產生新版本） | 無（SRS 缺口） | HNDF-1（暫定） |

HNDF-1 DoD 對應：PM 對已核可方向預覽（§3.1）→ 開啟新輪次（§3.2）→ 新輪次內看到客群、問題、假設、原型連結、成功條件與證據，每項指出來源版本（§3.3）→ 重開頁面仍查得到。

**BDD 綁定（預計）**：`backend/tests/bdd/steps/test_11_zero_to_hundred_handoff.py` 綁「帶入 0→1 成果開啟新輪次」。未綁：「直接從既有產品開案」（HNDF-2）、「上線後登錄成效並開啟下一輪」（HNDF-3）、「條件不可比時標示限制」（HNDF-4）。種子：專案甲（0→1）需要一筆 `proceed` 決策與（依 D5）一個首個原型，才有完整 `DONE` 的示範；沒有原型的版本示範 `PARTIAL`。

---

## 5. HNDF-2 以後（只列名稱與待決，不展開）

| 切片 | 內容 | 待決點 |
| --- | --- | --- |
| HNDF-2 | 以既有產品開案：`POST /api/v1/projects`（沿用 core，`path=one_to_hundred`，不帶 `source_project_ref`）後直接進 PLAN | 專案其實已有 0→1 專案時的行為（SRS §3.3 待確認、§6.2 #10）；`POST /projects` 目前只有名稱與路徑，既有產品的原型連結或上線版本資訊要放哪裡（可能是第一個 PrototypeVersion）|
| HNDF-3 | 上線成效登錄（版本、一項指標、觀察期間、回饋來源）、連回原決策、開啟下一輪 | 需要新物件 `LaunchResult`（ADR-004 附錄 A 沒有）；連回的是 adoption 決策（CMPR 的採用）；「下一輪」是新專案還是同專案新輪次（FR-HNDF-08 與 A2 的關係）；缺項與找不到原決策的行為（SRS §6.2 #5）；`state` 判定規則（可比、不可比、待觀察）會是**系統欄位，屆時走 `computed=`** |
| HNDF-4 | 條件不可比、待觀察、原型與上線分區 | 精確比對規則與「已改善」判斷（Q-002）；原型測試與上線表現分區是前端與讀取模型的事 |
| HNDF-5 | 上線指標自動串接、多輪次自動規劃 | 延後（PRD §4.4） |

---

## 6. 待確認與差異（SRS、ADR 或契約之間的矛盾，不直接改）

| # | 狀態 | 差異或問題 | 出處或處理者 |
| --- | --- | --- | --- |
| D1 | 待決（**阻擋 HNDF-1 實作**） | **`Round` 在 HNDF 開啟當下無法建立**：ADR-004 A.2 與 `RoundService.create_round` 規定 1→100 的輪次 `test_plan_ref` 必填（`ValidationFailed`），但交接時 PM 還沒進 PLAN，沒有測試計畫（SRS §3.1 步驟 3：測試計畫由 PLAN 接手）；同時 `Round` 宣告 `allow_new_version=False`（開始即固定，FR-CORE-05 (c)），所以不能「先建、之後補計畫」，也不能在新輪次修改帶入項（FR-HNDF-03 後半，§3.4）。選項：(A) 讓 `Round` 在 `carried_items` 非空時免填 `test_plan_ref`，並允許 `Round` 有受控的新版本（HNDF 改帶入項、PLAN 補計畫，都走模組寫入路徑＋`expected_prev_version`）；(B) 帶入項改放在新物件（例如 `HandoffRecord`，可版本化），`Round` 照舊在 PLAN 之後才建。**本檔 §3.2、§3.4 暫依 (A) 寫**；(B) 較少動 `Round` 的不變量，但偏離 ADR-004 A.2 的欄位位置。這是契約與 ADR 的決定，不是文件措辭 | 架構師、PM、CORE（工程開發1） |
| D2 | 待補 | 系統欄位宣告（§2.2）：`Project.source_project_ref`、`Round.carried_items`、`Round.gaps` 目前是一般欄位，通用端點與 `RoundService` 可寫；`ProjectService.create_project` 也沒有 `source_project_ref` 參數。要做到「只有 HNDF 能寫」需改 core 契約與兩個 service，並更新 ADR-004 A.1 的系統欄位表 | CORE（工程開發1）、架構師 |
| D3 | 待決 | **專案隔離 vs 跨專案引用**：A3 規定帶入是引用，來源物件屬 0→1 專案；新專案的成員若不是來源專案成員，依 FR-CORE-01 本來讀不到那些物件。本檔暫定 A8（新專案成員＝開啟當下的來源專案成員）讓 demo 可行，但這會讓「從來源專案複製成員」成為一個沒有 FR 依據的行為，而且 `Round`、`Project` 以外的物件引用跨專案時，core 的引用檢查（`check_refs_in_project`）要對 `Round.carried_items` 例外（目前只有 `Project` 例外）。替代：解析時以呼叫者身分讀，讀不到就顯示「無來源權限」（已列在 §2.3 `access`）。要不要真的複製成員、或讓來源專案成員明確邀請，待決 | PM、架構師 |
| D4 | 備註 | `Project.status`（`draft`／`awaiting_confirmation`／`ready`）語意是 0→1 的研究設定狀態（FR-KICK-05）；1→100 專案沒有對應意義。本檔讓新專案保持預設 `draft`。若前端用 `status` 判斷專案能不能進入下一步，1→100 專案會一直是 `draft`，建議前端不要讀它，或之後把欄位語意拆開 | KICK、UIUX |
| D5 | 已知缺口 | `kind=prototype` 的來源是 DIRC-4 的首個方案，**DIRC-4 尚未實作**，連資料契約都沒有，所以真實流程下新輪次恆為 `PARTIAL`（缺原型連結）。UIUX 的種子假設 `meal-proto` v1 已登錄（UIUX §1、§9 #3）；種子要預先寫一個 PrototypeVersion 才能示範 `DONE` | DIRC-4、種子 |
| D6 | 待補 | 錯誤碼 `direction_not_approved`：CORE §4.2 沒有，放 `modules/hndf/errors.py`（409，`state_error`），比照 REDS 的 `issue_not_supported`。CORE 想收進去再搬 | CORE |
| D7 | 待決 | 三個寫入（專案、輪次、成員）不在同一個交易。本檔用「同鍵重送補完」處理，缺點：中途失敗時，使用者看到一個已存在但沒有輪次的專案（空專案）。更穩的做法是 core 提供跨物件交易，或建立順序改成先輪次再專案（做不到：輪次需要 `project_id`）。demo 接受補完做法 | CORE |
| D8 | 待決 | 同一方向可否重複開啟新輪次。SRS 只說「PM 主動開啟」，沒說只能一次；本檔允許（不同 `Idempotency-Key` 就是不同專案），誤點雙擊靠同鍵保護。若要限制「一個決策只能開一個專案」，要有 FR 依據 | PM、SA |
| D9 | 已決（備註） | SRS §3.2 寫「方向已核可＝DIRC 有『推進』決策（archive C6）」，未提「最新一筆」與「對象是最新版」；A4、§3.2 檢查 5、6 是本檔對「舊版核可不適用新版」（NFR-02）的解讀。PM 暫定 2026-12-21，使用者可推翻 | PM |
| D10 | 待決 | 缺項下是否允許開輪次（SRS §3.3 與 §6.2 #3 寫待確認）；本檔依 UIUX H5 允許並標 `PARTIAL`。若要擋，`blocked_reason` 要加 `incomplete_source` | PM |
| D11 | 待決 | 證據撤回後已帶入新輪次的處理（SRS §6.2 #4，Q-005）：因為是引用，撤回在來源專案發生後，`resolved` 會顯示撤回與 `review_flag`；core 的 `references_to` 目前只掃**同一專案**內的引用者，新專案的 `Round` 不會被標待複核。要標，撤回流程要能跨專案找引用者（牽涉專案隔離，D3） | CORE、架構師 |
