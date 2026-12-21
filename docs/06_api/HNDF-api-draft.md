# HNDF 0→1 交接與上線成效端點草案（HNDF-1、HNDF-3）

> **版本:** v0.2 草稿（依架構師 T81 決定改寫帶入項位置）| **任務:** T73 | **語域:** L3（工程）
>
> **T107：補 HNDF-3**（上線成效登錄、連回原決策、依成效開下一輪；§1.1、§2.4、§3.5～3.9、§4、§5、§6 D13～D18）。F16 後半（US-028「上線成效接回原決策」，feature 28）屬本模組；分享連結（F16 前半）不在本檔。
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
> **範圍**：HNDF-1（FR-HNDF-01~03）：把已核可的 0→1 方向帶進一個新的 1→100 專案。HNDF-2（既有產品開案）、HNDF-4（不可比、待觀察）只列名稱與待決（§5）；**HNDF-3（FR-HNDF-06～09）見 §3.5～3.9**。**本模組沒有 AI**（SRS §4），不呼叫模型閘道、不需要 Worker 處理器，`worker.build_handlers` 不新增項目。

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

### 1.1 HNDF-3 補充規則（T107）

| # | 規則 | 狀態 |
| --- | --- | --- |
| O1 | 上線成效紀錄 `OutcomeRecord` 存在 **1→100 專案**內（上線發生在改版之後）；連回的「原決策」是同專案的 `adoption` 決策（CMPR，A.5）；不跨專案，一般引用檢查照常 | 提議（SRS §1.4「原決策」；A.5） |
| O2 | `OutcomeRecord` 是**人工紀錄**：只由人建立，`module:*` 拒絕；版本化，寫入後不可改，要改就以 `expected_prev_version` 寫新版本；PM 才是操作者的角色限制 demo 不做（A1） | 提議（比照 HNDF-1 與 A.12 的人工紀錄） |
| O3 | 四項：版本（上線的原型版本）、**一項**指標、觀察期間、回饋來源。**手動錄入**；匯入摘要延後（SRS §6.2 #6） | 已決（demo 預設，archive C5） |
| O4 | 缺項**不擋儲存**：存草稿，缺的列入 `gaps`，狀態 `PARTIAL`，並標「待觀察」（`watch=pending_observation`，不等於未改善） | 已決（SRS §6.2 #5，archive C5） |
| O5 | 找不到原決策（沒帶 `decision_ref`）：存成「未連結」（`gaps` 含 `decision`），`PARTIAL`；帶了但不存在或不是 `adoption` 決策才 422。**此為本檔提議，SRS §6.2 #5 仍待決** | 提議，待 PM、SA |
| O6 | 兩方向同一組識別碼：`OutcomeRecord.decision_ref={id,version}` 指向決策；反查用同一組 `{id,version}`（§3.8），不靠標題猜測。`decision_ref` 由使用者在畫面選擇，**不自動推算**，由系統驗證類型與專案 | 已決（FR-HNDF-07） |
| O7 | 「下一輪」＝**同一 1→100 專案**新增 `Round`（`round_no`＋1），不是新專案（與 HNDF-1 的 A2「0→1 交接開新專案」不同）。`Round` 增加兩個**系統欄位**（提議，A.2 未列）：`previous_round_ref`、`trigger_ref`（指向觸發它的 `OutcomeRecord`），一律走 `computed=`，請求不得自帶 | 已決（A.12 第 20.8 點：`Round` 加 `previous_round_ref`、`trigger_ref`；同一專案新增 Round；SRS FR-HNDF-08 已同步改寫，見 §6 D14） |
| O8 | 開啟下一輪是**人工把關**：人按、不自動；屬決策級端點，請求必帶 CORE 共用 `confirmation`（A.12 19.6；缺→422 `confirmation_required`，與重算不符→409 `confirmation_mismatch`）；依據＝觸發的 `OutcomeRecord` 與其原決策的證據，未驗證數＝`gaps` 數＋（HNDF-4 判定為不可比時）1 | 已決（A.12 19.6）；依據組成為提議 |
| O9 | 可比性（`COMPARABLE`／`NOT_COMPARABLE`）屬 HNDF-4，**本檔不判定**；`comparability` 欄位保留為 `null`，HNDF-4 才寫（系統欄位，走 `computed=`）。「條件不可比」不阻擋開下一輪，只在確認視窗列為未驗證事項 | 提議 |
| O10 | 全部是同步 API，**不用佇列、不呼叫模型**（SRS §4 無 AI） | 已決 |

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

### 2.4 儲存的物件（HNDF-3）：OutcomeRecord（上線成效紀錄）

**`OutcomeRecord`（提議；ADR-004 A.12 沒有此名稱，舊稿 §5 曾暫稱 `LaunchResult`，統一用本名，待 T101 併入附錄）**：版本化人工紀錄，存在 1→100 專案內。

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| --- | --- | --- | --- | --- |
| 共同信封 | `project_id`＝1→100 專案；`created_by` 必為人 | — | 是 | 系統 |
| `released_version_ref` | 上線的版本（原型版本） | ref&lt;PrototypeVersion&gt; | 否（缺→`gaps`） | 人 |
| `metric` | **一項**上線指標 `{name, definition, unit}`；`definition` 是指標定義（HNDF-4 比對用） | object | 否（缺→`gaps`） | 人 |
| `value_before`、`value_after` | 上線前後數值（PRD §2.1「錄入前後數值」）；是否獨立欄位待決（SRS §6.2 #5），本檔先列為選填 | number／text | 否 | 人 |
| `observation_period` | 觀察期間 `{start, end}`（日期） | object | 否（缺→`gaps`） | 人；`end` 不得早於 `start`，否則 422 |
| `feedback_source` | 回饋來源 `{kind, note}`；`kind`∈{`manual`, `summary_import`}（demo 只用 `manual`） | object | 否（缺→`gaps`） | 人 |
| `decision_ref` | 原決策（`adoption`），連回用 | ref&lt;Decision&gt; | 否（缺→`gaps`，O5） | 人選，系統驗證 |
| `gaps` | 缺漏項 `[{item, reason}]`，`item`∈{`version`,`metric`,`period`,`feedback_source`,`decision`} | list | 是（可空） | **系統欄位**，`computed=` |
| `comparability` | 可比性（HNDF-4 才寫） | enum｜null | 否 | **系統欄位**，`computed=`；本檔恆為 `null` |

讀取時推算（不存）：`state`（`gaps` 空→`DONE`，否則 `PARTIAL`；`OPENING`／`ERROR` 是請求狀態）、`watch`（`gaps` 含 `metric` 或 `period` 時為 `pending_observation`，否則 `null`）、`next_rounds[]`（以 `Round.trigger_ref` 反查已由此紀錄開啟的輪次）。

`Round` 增量（提議，O7）：`previous_round_ref`（ref&lt;Round&gt;，系統欄位）、`trigger_ref`（ref&lt;OutcomeRecord&gt;，系統欄位）。其餘 `Round` 規則照 CORE `create_round`（§3.13：`round_no` 不重複、1→100 必帶 `test_plan_ref`、寫入後固定）。

---

## 3. 端點（HNDF-1：§3.1～3.4；HNDF-3：§3.5～3.9）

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
  5. **已核可**（T107c：這筆 `proceed` 決策也可以由 §3.10「送去測試」在同一交易內先寫入再交接；本端點只檢查「現在有沒有」）：該決策的 `outcome` 是 `proceed`，**且是本專案最新一筆 direction 決策** → 否則 409 `direction_not_approved`（新增錯誤碼，放 `modules/hndf/errors.py`，`state_error` 類，比照 REDS 的 `issue_not_supported`，D7）。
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

### 3.5 登錄上線成效（HNDF-3）

`POST /api/v1/projects/{project_id}/outcomes`（`{project_id}` 是 **1→100 專案**）

* **對應**：FR-HNDF-06、07；feature 11「上線後登錄成效並開啟下一輪」（When 登錄、Then 結果連回原決策）；feature 28「上線成效接回原決策」。
* **CORE 操作**：`create_v1`（`OutcomeRecord`，`computed` 帶 `gaps`）。
* **權限**：專案成員即可（A1）；`module:*` 拒絕（O2）。
* **請求標頭**：`Idempotency-Key`（必帶，A6；建立層鍵，作用域＝專案）。
* **請求 body**（全部選填；多給欄位回 422，`extra=forbid`）：

```json
{ "released_version_ref": {"id": "…", "version": 3},
  "metric": {"name": "年繳轉換率", "definition": "完成年繳訂閱人數／進入結帳人數", "unit": "%"},
  "value_before": "12", "value_after": "15",
  "observation_period": {"start": "2026-01-05", "end": "2026-01-19"},
  "feedback_source": {"kind": "manual", "note": "客服工單與問卷摘要"},
  "decision_ref": {"id": "…", "version": 1} }
```

* **檢查順序**（任一不過就不寫入）：成員且是人 → 欄位型別、`observation_period.end` ≥ `start`、`feedback_source.kind` 在列舉內 → `released_version_ref` 是本專案的 `PrototypeVersion`（否則 422 `reference_not_found`；跨專案一律 `reference_not_found`，不洩漏存在與否）→ `decision_ref`（若有）是本專案的 `adoption` 決策（否則 422 `reference_not_found`；類型不符 422 `validation_failed`、`param=["decision_ref"]`）→ 算 `gaps` → 寫 v1。
* **成功回應**：`201 Created`，`OutcomeOut`：`outcome_ref`、全部欄位、`gaps`、`state`、`watch`、`decision`（連回的原決策摘要：`decision_ref`、`outcome`、`reason`、`decided_by`、`decided_at`、`target_ref`；未連結為 `null`）、`created_by`、`created_at`。同鍵同內容重送回 `200` 與既有結果（只有一筆）。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非成員、不存在 | 404 | `not_found` | A1 |
| 專案不是 1→100 | 409 | `invalid_state` | |
| 欄位型別錯、期間顛倒、多給欄位 | 422 | `validation_failed` | `param` 是欄位名 |
| 沒帶 `Idempotency-Key` | 422 | `validation_failed` | `param=["Idempotency-Key"]` |
| `released_version_ref`／`decision_ref` 不存在或不屬本專案 | 422 | `reference_not_found` | |
| `decision_ref` 不是 `adoption` 決策 | 422 | `validation_failed` | |
| 同鍵不同內容 | 409 | `version_conflict` | |
| `module:*` 身分 | 403 | `permission_denied` | O2 |

### 3.6 查成效

`GET /api/v1/projects/{project_id}/outcomes`、`GET /api/v1/projects/{project_id}/outcomes/{outcome_id}`

* **對應**：FR-HNDF-06（儲存後重開可查回、四項各為獨立欄位）。
* **權限**：專案成員；他案、不存在一律 404。
* **清單**：`200`，`items[]`（`OutcomeOut` 摘要，各筆最新版），新到舊；可加查詢參數 `decision_id`＋`decision_version`（§3.8 的同一組識別碼）。
* **單筆**：`200`，`OutcomeOut`（最新版）；`?version=N` 取指定版本；版本清單走 CORE `list_versions`（GUIDE-5 的通用版本紀錄入口）。

### 3.7 修改成效（寫新版本）

`POST /api/v1/projects/{project_id}/outcomes/{outcome_id}/revisions`

* **對應**：FR-HNDF-06（補齊缺項後 `gaps` 縮小、`PARTIAL`→`DONE`）；NFR-02（舊版不可改）。
* **請求 body**：`expected_prev_version`（必填）＋§3.5 的任何欄位（只送要改的；`null` 表示清空該項）。
* **行為**：讀最新版 → 比對 `expected_prev_version`（不是最新回 409 `stale_version`）→ 合併 → 重算 `gaps`（`computed`）→ 寫新版本；前版內容不變；`decision_ref` 改指另一筆決策會產生新版本，反查（§3.8）以**各紀錄最新版**為準。
* **成功回應**：`201 Created`，`OutcomeOut`（新版本）。**失敗**：同 §3.5，另有 404、409 `stale_version`。

### 3.8 從決策反查成效、從成效連回決策（兩方向同一組識別碼）

* **成效→決策**：`OutcomeOut.decision`（§3.5）；點進去用決策的 `{id, version}` 開凍結卡片（CORE-8，FR-CORE-24）。
* **決策→成效**：`GET /api/v1/projects/{project_id}/decisions/{decision_id}/outcomes?version=N`（`version` 省略＝全部版本）；回 `200`，`items[]`＝以該決策（`{id,version}`）為 `decision_ref` 的 `OutcomeRecord` 最新版摘要；沒有為空陣列。唯讀，不寫入、不修改決策卡片（決策不可改，FR-CORE-25）。
* 決策必須在本專案，否則 404；非成員 404。

### 3.9 依成效開啟下一輪（人工把關）

`POST /api/v1/projects/{project_id}/outcomes/{outcome_id}/next-round`

* **對應**：FR-HNDF-08（新輪次標明前一輪與觸發的成效紀錄）、FR-HNDF-09（人工把關：未經人操作不自動開，可查操作者、時間、依據成效與結果）。
* **CORE 操作**：[`create_round`](./CORE-interface-draft.md)（§3.13；`round_no`＝目前最大＋1，`computed` 帶 `previous_round_ref`、`trigger_ref`）。**不新建專案**（O7）。
* **權限**：專案成員；`module:*` 拒絕。
* **請求標頭**：`Idempotency-Key`（必帶）。
* **請求 body**：

```json
{ "test_plan_ref": {"id": "…", "version": 2},
  "prototype_version_ref": {"id": "…", "version": 3},
  "expected_outcome_version": 1,
  "confirmation": {"acknowledged": true, "shown_evidence_refs": [], "unverified_count": 1} }
```

`test_plan_ref` 必填（1→100 的輪次必帶，CORE §3.13）；`prototype_version_ref` 選填；`expected_outcome_version` 必填，不是該紀錄最新版 → 409 `stale_version`（避免依舊成效開輪）。`confirmation` 走 **CORE 共用檢查**（O8）。
* **帶入規則**：下一輪的測試條件由人在 PLAN 另存新版 `TestPlan`（FR-PLAN 變更測試條件須另存新版）後以 `test_plan_ref` 帶入；本端點**不複製**前一輪的帶入項。SRS FR-HNDF-08 已依 D14 改寫（不沿用 FR-HNDF-02、03 的帶入規則）。
* **成功回應**：`201 Created`，`RoundOut`：`round_ref`、`round_no`、`previous_round_ref`、`trigger_ref`（指向該 `OutcomeRecord` 與版本）、`created_by`、`created_at`。同鍵同內容重送回 `200` 與既有輪次（只有一輪）。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非成員、不存在 | 404 | `not_found` | |
| 沒帶或沒勾 `confirmation` | 422 | `confirmation_required` | CORE 共用檢查 |
| `confirmation` 與重算不符 | 409 | `confirmation_mismatch` | 畫面重新顯示確認框 |
| `expected_outcome_version` 不是最新 | 409 | `stale_version` | |
| 專案沒有任何前一輪（無 `previous_round_ref` 可標） | 201（不是錯誤） | — | 直接建第 1 輪，`previous_round_ref` 為空，`trigger_ref` 照填（A.12 20.8：沒有前一輪時可建立第 1 輪，不回 409） |
| `test_plan_ref` 不是本專案的 TestPlan | 422 | `reference_not_found` | |
| `round_no` 衝突（不同鍵同時開輪） | 409 | `version_conflict` | CORE `round_no` 唯一 |
| `module:*` 身分 | 403 | `permission_denied` | |

---

### 3.10 送去測試（合併寫入，T107c／T101c）

`POST /api/v1/projects/{pid}/send-to-test`（PROT 頁「送去測試」呼叫，**後端由 HNDF 執行**；PROT 不自己呼叫 DIRC 與 HNDF，見 [PROT §3.8](./PROT-api-draft.md)）

* **依據**：使用者 2026-12-22 決定「第 9 頁按送去測試時，尚無推進則跳方向決策確認框，確認後同時記錄推進並交接送測；已推進則直接送測」；端點形狀照架構師 T101c（05 §9.7「送去測試的合併寫入」）。
* **對應**：FR-HNDF-01、02、03（交接）、FR-PROT-14、19；DIRC FR-DIRC-02、03（推進規則）。
* **權限**：專案成員且是人；`module:*` 不得（A7）。
* **請求標頭**：`Idempotency-Key`（必帶）。
* **請求 body**：

```json
{
  "name": "社區共餐預約・1→100",
  "prototype_version_ref": {"id": "…", "version": 3},
  "confirmation": {"acknowledged": true, "shown_evidence_refs": [{"id": "…", "version": 1}], "unverified_count": 2},
  "direction": {"kickoff_ref": {"id": "…", "version": 1}, "reason": "六位受訪者中四位主動提到想要預約功能", "evidence_ids": [{"id": "…", "version": 1}]}
}
```

`name`、`prototype_version_ref`、`confirmation` 必填；`direction` 只在尚未推進時需要（欄位語意與 [DIRC §3.3](./DIRC-api-draft.md) 相同，`outcome` 固定 `proceed`，不由請求帶）。
* **判斷與順序**：
  1. 成員且是人；`prototype_version_ref` 是本專案已登錄的版本（`origin=ai_draft` 須 `confirmed_at` 非空，否則 422 `prototype_not_confirmed`；人工原型不受限）；`confirmation` 走 **CORE 共用檢查**（一個確認框涵蓋推進與送測兩件事：`shown_evidence_refs`＝方向決策的證據，已推進時為原決策的證據；`unverified_count` 照常重算；不符 409 `confirmation_mismatch`）。
  2. 取本專案**最新一筆** `Decision(direction)`：是 `proceed` → 忽略 `direction`，**直接交接**；不是或沒有 → 必須帶 `direction`，**沒帶回 409 `direction_not_approved`**（前端據此跳方向決策確認框）；帶了就照 DIRC 規則檢查（`proceed` 至少 1 筆可用真人證據——`human_observation`＋`survey_response`——加理由必填；舊版阻擋），**不符回 422**（DIRC 的錯誤碼）。
  3. **同一個資料庫交易內**：先寫 `Decision(decision_type=direction, outcome=proceed)`（`created_by`＝按的人、`options_considered` 照常由 DIRC 帶入），再做 HNDF 交接（建立 1→100 專案與 `HandoffRecord`，`source_decision_ref` 指向剛寫的決策，`prototype_version_ref` 當帶入項）。**任一步失敗整筆回滾**，不會出現「推進了沒交接」或「交接了沒推進」。模型呼叫不在交易內（兩步都是資料寫入）。
* **重送**：同一把 `Idempotency-Key`（建立層）→ 回傳第一次的結果（決策與新專案），不再寫；換鍵（例如重新整理再按）→ 此時最新決策已是 `proceed`，走直接送測，不寫第二筆推進，是否再開一個 1→100 專案依 A.11 P1 處理（預覽列出已由此決策開過的專案）；兩人同時按 → 寫入層預期前版檢查讓第二筆回 409 `stale_version`，重送後走換鍵那條。
* **成功回應**：`201`，`HandoffOut`＋`prototype_version_ref`＋`direction_decision_ref`（本次寫入或既有的 `proceed` 決策）＋`direction_decision_applied`（本次是否同時記錄了推進）。
* **錯誤**：409 `direction_not_approved`（沒推進也沒帶 `direction`）；422（`direction` 不合 DIRC 規則，沿用 DIRC 錯誤碼）；422 `prototype_not_confirmed`；422／409 `confirmation_required`／`confirmation_mismatch`；409 `stale_version`；403；404。
* 與 §3.2 `POST /projects/{project_id}/handoffs` 的關係：§3.2 是「已有推進決策、從交接預覽頁開新輪次」；本端點是「從原型頁送測，必要時同時推進」。兩者建立的 `HandoffRecord` 相同，交接規則（六類帶入項、A4 核可檢查）共用。

## 4. 與 SRS 的對照（驗收追溯）

| 端點 | FR | BDD Scenario（feature 11） | 切片 |
| --- | --- | --- | --- |
| `GET …/handoff-preview`（§3.1） | FR-HNDF-01、02 | 帶入 0→1 成果開啟新輪次（Given 已核可方向） | HNDF-1 |
| `POST …/handoffs`（§3.2） | FR-HNDF-01、02、03 | 帶入 0→1 成果開啟新輪次（When 開啟新輪次；Then 帶入項與來源版本） | HNDF-1 |
| `POST …/handoffs`，缺漏與未核可（§3.2） | FR-HNDF-02（缺項標示）、FR-HNDF-01（不自動） | 無（SRS §6.2 #3、#7 缺口；BDD 只有一個 Scenario 涵蓋六類帶入） | HNDF-1 |
| `GET …/handoff`（§3.3） | FR-HNDF-02、03 | 帶入 0→1 成果開啟新輪次（Then 保留來源版本） | HNDF-1 |
| `POST …/handoff/carried-items/{kind}/override`（§3.4） | FR-HNDF-03（修改產生新版本） | 無（SRS 缺口） | HNDF-1 |
| `POST …/outcomes`（§3.5）、`POST …/outcomes/{id}/revisions`（§3.7） | FR-HNDF-06 | 上線後登錄成效並開啟下一輪（When 登錄版本、一項指標、觀察期間與回饋來源）；缺項存草稿與待觀察無 Scenario（SRS §6.2 #5 缺口） | HNDF-3 |
| `GET …/outcomes`、`…/outcomes/{id}`（§3.6） | FR-HNDF-06（重開可查回） | 同上（Then 結果連回原決策） | HNDF-3 |
| `OutcomeOut.decision`、`GET …/decisions/{id}/outcomes`（§3.8） | FR-HNDF-07 | 上線後登錄成效並開啟下一輪（Then 結果連回原決策）；feature 28「上線成效接回原決策」 | HNDF-3 |
| `POST …/outcomes/{id}/next-round`（§3.9） | FR-HNDF-08、09 | 上線後登錄成效並開啟下一輪（And PM 可據此開啟下一輪）；「未經人操作不自動開」無 Scenario（缺口） | HNDF-3 |

HNDF-1 DoD 對應：PM 對已核可方向預覽（§3.1）→ 開啟新輪次（§3.2）→ 新專案內看到客群、問題、假設、原型連結、成功條件與證據，每項指出來源版本（§3.3）→ 重開頁面仍查得到。

**BDD 綁定（預計）**：`backend/tests/bdd/steps/test_11_zero_to_hundred_handoff.py` 綁「帶入 0→1 成果開啟新輪次」。HNDF-3 預計綁「上線後登錄成效並開啟下一輪」（`test_11_…` 同檔，另有 F16 的 feature 28「上線成效接回原決策」）。未綁：「直接從既有產品開案」（HNDF-2）、「條件不可比時標示限制」（HNDF-4）。種子：專案甲（0→1）需要一筆 `proceed` 決策與（依 D5）一個首個原型，才有完整 `DONE` 的示範；沒有原型的版本示範 `PARTIAL`。

---

## 5. HNDF-2 以後（只列名稱與待決，不展開）

| 切片 | 內容 | 待決點 |
| --- | --- | --- |
| HNDF-2 | 以既有產品開案：`POST /api/v1/projects`（沿用 core，`path=one_to_hundred`，不帶 `source_project_ref`、沒有 HandoffRecord）後直接進 PLAN | 專案其實已有 0→1 專案時的行為（SRS §3.3、§6.2 #10）；既有產品的原型連結或上線版本資訊放哪裡（可能是第一個 PrototypeVersion） |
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
| D13 | 提議（T107） | `OutcomeRecord` 不在 ADR-004 A.12（已查 T99 分支 A.12 全文，無此名稱；舊稿暫稱 `LaunchResult`）；欄位、`gaps`、`comparability`、`Round.previous_round_ref`／`trigger_ref` 都是本檔提議，待 T101 併入附錄；`gaps`、`comparability` 走 `computed=` | T101 |
| D14 | 已決（T107b） | FR-HNDF-08「開啟下一輪」＝**同一 1→100 專案新增 `Round`**；`Round` 加系統欄位 `previous_round_ref`、`trigger_ref`（A.12 第 20.8 點，走 `computed`）；新輪的測試條件由人另存新版 `TestPlan` 後以 `test_plan_ref` 帶入，**不複製**上一輪的帶入項，也不沿用 0→1 交接的 HandoffRecord 帶入規則（FR-HNDF-08 原寫「沿用 FR-HNDF-02、03」，SRS 已改寫）。若日後要把上一輪結論與成效帶入新輪，需另立物件（重新評估觸發） | 已同步 SRS |
| D15 | 待決（SRS §6.2 #5 未決部分） | 找不到原決策時存「未連結」並標 `PARTIAL`（O5）是提議；上線前後數值是否為獨立欄位（`value_before`／`value_after`）待決 | PM、SA |
| D16 | 已決（引用） | 與 F16 分享連結的關係：成效紀錄不經分享連結寫入；分享連結（`AccessLink` `purpose=deliverable_view`）是唯讀，只引用不展開，歸 F16 前半（DLVR／T103）。看連結的人不能新增或修改 `OutcomeRecord` | DLVR、T103 |
| D17 | 待對齊 | 與決策紀錄回看（CORE-8，FR-CORE-23～26）：凍結決策卡片可顯示「已連到的成效紀錄」，由 §3.8 的反查提供，唯讀；決策不可改（FR-CORE-25）所以連結存在 `OutcomeRecord.decision_ref`，不寫回決策。「問 AI 當時為什麼選 A」只答決策本身，不含成效（GUIDE 另處理） | T103、GUIDE |
| D18 | 已決（T107b） | CORE `create_round` 要加 `previous_round_ref`／`trigger_ref`（A.12 20.8，程式期）；專案沒有任何前一輪時**不回 409，直接建第 1 輪**（既有產品開案 HNDF-2 的首輪上線成效可記，`previous_round_ref` 為空） | CORE 程式期 |
| D19 | 待決（T107c） | §3.10 的 `source_decision_ref` 欄位名與 A.11 `HandoffRecord` 現行欄位 `decision_ref` 的對照；同一決策是否可開多個專案（A.11 P1）影響「換鍵重送」是否再建專案。與 T101c 的 05 §9.7 對齊，以他為準 | 架構師 T101 |
