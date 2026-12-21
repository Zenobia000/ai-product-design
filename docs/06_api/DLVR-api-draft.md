# DLVR 交付草稿與決策報告匯出端點草案（DLVR-1）

> **版本:** v0.1 草稿 | **任務:** T74（依 T69 WIP 實作 `origin/feat/dlvr-1` b7d3222） | **語域:** L3（工程）
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) A.6（Deliverable、RequirementItem、ExportRecord）。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)（錯誤格式 §4、判重鍵 §3.0、run 受理與 fallback、匯出閘與撤回阻擋、`X-Demo-User`、他案一律 404）。本檔不重寫。
> * AI 行為：[DLVR AI 輸出規格](../ai/DLVR-ai-output-spec.md)（斷言 L1～L10）、[提示詞樣板](../ai/prompts/README.md)。
> * 需求：[05-DLVR SRS](../18_srs/05-DLVR-deliverables-export.md)、[feature 06](../03_bdd/features/06-deliverables-export.feature)、UIUX cmpr-dlvr 規格。
> * 「AI 管家改草稿」的對口：[GUIDE-api-draft.md](./GUIDE-api-draft.md)（在 `origin/feat/guide-backend`，工程開發1）。
>
> **狀態**：欄位依 ADR-004；路徑、狀態碼與錯誤碼是 DLVR 的提議。程式在 `backend/src/insightdock/modules/dlvr/`（WIP、**未整合**；這份草案照該實作寫，實作與草案不一致時以後續討論為準）。
>
> **範圍**：DLVR-1（FR-DLVR-01～06）：採用決策 → 三份草稿 → PM 編輯 → 匯出決策報告 Markdown 並留紀錄。PRD（DLVR-2）、非採用與阻擋矩陣（DLVR-3）、證據索引 CSV（DLVR-4）不在本檔。

路徑前綴：`/api/v1/projects/{project_id}`。所有請求帶 `X-Demo-User`；非本專案成員一律 `404 not_found`（與「不存在」回應相同，先於其他檢查）。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| D1 | **只有「採用」（`adopt`）決策能產生交付物**。`adjust`／`defer`／`end` 回 `409 invalid_state`、不建立 run；非採用的交付（DLVR-3）另案 | 已決（PM T69） |
| D2 | demo 不分角色：同專案成員都能產生、編輯、匯出；**操作者必須是人**（`module:*` 一律拒絕） | 已決（使用者，2026-12-21） |
| D3 | AI 產生走 Worker＋模型閘道（`TaskType.generate_deliverables`，**這是 core 的新增列舉，需工程開發1 知悉**）；一次呼叫、一份結構化輸出，拆成三份草稿；地端不可用 → run `ERROR`，**不改走外部**，可 `retry` 或 `manual`（CORE `POST /runs/{id}/fallback`） | 已決 |
| D4 | 草稿的 `origin=ai_draft`、`review_status=unreviewed`、`source_decision_ref`、需求項的 `is_formal=false`／`decision_ref`、引用版本號**都由程式補**；模型自標的一律不採用（多給欄位使整份輸出無效） | 已決 |
| D5 | 輸入由系統從採用決策往上找（Comparison → 兩輪 → 核可的改版方案 → 問題 → 證據最新版 → 原型版本）；模型**只看得到仍可用且未撤回**的證據，需求項的 `evidence_ids` 以問題自己的可用證據為允許清單 | 已決 |
| D6 | 斷言 L1～L10 **每次查詢時依目前證據狀態重算**，不存檢查報告；沒通過的草稿**降級顯示、不刪除**（標「AI 草稿（未通過檢查）」） | 已決 |
| D7 | 編輯＝存新版本（`expected_prev_version`）；`origin` 與 `review_status` **不變**（仍是 AI 草擬、未審核），只在畫面標「PM 已編輯」；原產出版本永遠可查 | 已決（PM T69） |
| D8 | 本輪**只能匯出決策報告**（主管摘要、需求草稿匯出 → `409 invalid_state`） | 暫定（DLVR-2 起放寬） |
| D9 | 匯出時內文的 `[ev:ID@版本]` 轉成 Markdown 註腳；轉換是確定性的（同版本逐字相同） | 已決（ADR-004） |
| D10 | 同一版本再匯出：**不新增紀錄**，沿用既有成功紀錄與同樣內容 | 已決（PM T69、UIUX R9） |

---

## 2. 物件形狀

### 2.1 Deliverable（儲存，ADR-004 A.6）

共同信封加：`doc_type`（`exec_summary`／`decision_report`／`requirements`）、`source_decision_ref`、`origin`（`ai_draft`／`human`）、`body`（Markdown，內文引用 `[ev:ID@版本]`）、`review_status`（`unreviewed`／`reviewed`）、`requirements[]`（只有 `requirements` 類，至少一項）。

`RequirementItem`：`item_id`（`req-01`…，同一份不重複）、`issue_ref`、`evidence_ids[]`（帶版本）、`decision_ref`（核可決策）、`is_formal`（草稿階段恆 `false`；缺 `evidence_ids` 或 `decision_ref` 不得為 `true`）。

### 2.2 讀取時推算的欄位（`DraftOut` ＝ Deliverable＋下列欄位，**不存**）

| 欄位 | 說明 |
| --- | --- |
| `label` | 畫面標示，由程式決定：`AI 草擬・未審核`（v1）／`AI 草擬（PM 已編輯）・未審核`（`edited` 且 `source_proposal_ref=null`）／`AI 建議・{確認人}已套用・未審核`（`source_proposal_ref` 有值）／`AI 草稿（未通過檢查）`（降級優先）。畫面不採信任何模型自標的狀態 |
| `edited` | 該版本由人寫入（版本 > 1 且 `created_by` 是人）。**不能只看寫入者**：套用 AI 建議後寫入者也是人，所以還要看 `source_proposal_ref`：為 `null`＝人手動編輯；有值＝AI 建議、由該人確認套用。`origin` 仍是 `ai_draft` |
| `degraded` | 任一斷言未通過 |
| `failures[]` | 未通過的斷言，字串以規則碼開頭（例如 `L10 …73.5…`、`L5 …`） |
| `item_checks[]` | `requirements` 類每項：`{item_id, failures[], traceable}`；`traceable`＝問題、版本、測試證據、核可決策四項皆可解析（AI-DLVR-01） |
| `blocked_by[]` | 內文引用中**已撤回**的證據 ID：待複核，不可匯出 |

斷言 L1～L10 的規則碼與意義見 AI 輸出規格 §4；實作是 `evals/checks/DLVR-check_output.py` 的字典版搬移，並有與 evals 種子的對照測試。L10（數字照抄）是啟發式。

---

## 3. 端點

### 3.1 `POST /deliveries` — 要求產生交付物

* **對應**：FR-DLVR-01、02、03；feature 06「產生可編輯的交付草稿」。
* **權限**：專案成員（人）。**冪等層級**：任務層（CORE 判重鍵：專案＋任務類型＋排序後 `input_refs` 雜湊）。**不需要 `Idempotency-Key`**。
* **請求** `DeliveryInput`（`extra=forbid`）：`{"adoption_ref": {"id": "decision_…", "version": 1}}`。
* **回應**：`202`＋`DeliveryOut`（新 run）；同一個輸入再送 `200`＋既有的 run。

```json
{
  "run": {"run_id": "run_…", "status": "RUNNING", "progress": "…", "error_reason": null,
          "partial_reasons": [], "fallback": "none", "available_actions": []},
  "drafts": [],
  "missing_types": []
}
```

* **run `input_refs`**：採用決策、核可決策、改版方案、問題、原型版本、證據最新版（這樣 Worker 用 `read_run_input` 讀得到，也讓判重鍵隨證據更新而變）。
* **錯誤**：

| 情境 | HTTP | `code` |
| --- | --- | --- |
| `adoption_ref` 不是決策、或不是 `decision_type=adoption` | 422 | `validation_failed`（`param=["adoption_ref"]`） |
| `adoption_ref` 找不到 | 422 | `reference_not_found` |
| 決策結果不是 `adopt`（`adjust`／`defer`／`end`） | 409 | `invalid_state`（說明只有「採用」能產生交付物；**沒有建立 run**） |
| 找不到對應複測版本、核可的改版方案或核可決策 | 409 | `invalid_state` |
| 操作者是 `module:*` | 403 | `permission_denied` |
| 非成員 | 404 | `not_found` |

### 3.2 `GET /deliveries/{run_id}` — 進度與結果

* **權限**：專案成員。run 不存在、非本專案、或不是 `generate_deliverables` 的 run → 404。
* **回應 200** `DeliveryOut`：`run`（狀態、進度、錯誤原因、`available_actions`）、`drafts[]`（每個 doc_type 的**最新版**，`DraftOut`）、`missing_types[]`（沒產生的類型；畫面顯示「未產生」，PM 可手寫）。
* **run 狀態**：`RUNNING`→`DONE`；失敗 `ERROR`（`error_reason` 說明；`available_actions=["retry","manual"]`，由 CORE `POST /runs/{id}/fallback` 處理）。失敗**沒有半成品**：三份草稿全有或全無。

### 3.3 `GET /deliverables`、`GET /deliverables/{deliverable_id}`

* `GET /deliverables?decision_id=`：本專案各草稿的最新版（`items: DraftOut[]`），可依 `source_decision_ref.id` 篩。
* `GET /deliverables/{id}?version=`：指定版本（省略＝最新）；用來看「原產出版本」。
* 非成員、id 不是 Deliverable → 404。

### 3.4 `POST /deliverables/{deliverable_id}/versions` — PM 編輯（也是「人套用修改」的入口）

* **對應**：FR-DLVR-04（人工把關）。
* **權限**：專案成員（人）。**冪等層級**：寫入層（`expected_prev_version`，不需要 `Idempotency-Key`）。
* **請求** `DraftEdit`（`extra=forbid`）：

```json
{ "expected_prev_version": 1,
  "body": "## 決策報告\n…",
  "requirements": [{"item_id": "req-01", "issue_ref": {"id": "issue_…", "version": 1},
                    "evidence_ids": [{"id": "evidence_…", "version": 2}], "decision_ref": {"id": "decision_…", "version": 1}}] }
```

  * `expected_prev_version`：必填整數（`"1"` 字串被拒）。`body`、`requirements` 至少給一個。
  * 沒有 `origin`、`review_status`；`RequirementEdit` **沒有 `is_formal`**（多給 → 422，正式需求只能經逐項審核，DLVR-2）。`requirements` 只能用在 `requirements` 類。
* **回應 201** `DraftOut`：新版本 `version=n+1`、`prev_version=n`、`created_by`＝編輯者、`origin` 與 `review_status` 不變、`edited=true`、`label=AI 草擬（PM 已編輯）・未審核`。前版保留。
* **錯誤**：

| 情境 | HTTP | `code` |
| --- | --- | --- |
| 前版不是最新版 | 409 | `stale_version` |
| `body` 空白；沒有任何要改的內容；多給 `origin`／`review_status`／`is_formal` 等欄位；`requirements` 用在非需求類 | 422 | `validation_failed`（`param` 列欄位名） |
| 非成員、id 不是 Deliverable | 404 | `not_found` |

### 3.5 `POST /deliverables/{deliverable_id}/export` — 匯出決策報告 Markdown

* **對應**：FR-DLVR-05、06；feature 06「匯出 Markdown 與 CSV」報告段。
* **標頭**：`Idempotency-Key`（必填，建立匯出紀錄屬建立 v1，CORE §3.0）。查詢參數 `version`（選填，省略＝最新；可匯出舊版）。
* **處理順序**：成員且是人 → 只收 `decision_report`（否則 `invalid_state`）→ **內文引用的證據都未撤回**（否則 `export_blocked_pending_review`）→ 同一個版本已有成功的 markdown 紀錄就沿用 → 否則走 CORE 匯出閘寫紀錄（閘另外沿引用鏈檢查決策依據的證據是否被撤回）→ 引用轉註腳。
* **回應**：`201`（新匯出）或 `200`（沿用既有紀錄）：

```json
{ "record": {"project_id": "…", "target_ref": {"id": "deliverable_…", "version": 1},
             "format": "markdown", "outcome": "success", "reason": null,
             "actor_id": "bob", "at": "2026-12-21T05:00:00Z", "idempotency_key": "exp-1"},
  "filename": "decision-report-v1.md",
  "content": "## 決策報告\n…依據[^1]…\n\n[^1]: …證據原文…",
  "reused": false }
```

* **註腳規則**：`[ev:ID@V]` 依**首次出現順序**編號 `[^1]`、`[^2]`…；同一證據同一版本共用一個註腳；註腳內容＝該版證據原文（取不到時只寫 ID 與版本）。轉換後內文不得殘留 `[ev:`。同一版本逐字相同。
* **匯出紀錄**（ADR-004 A.6，非版本化、只新增）：`actor_id`、`at`、`target_ref`（含版本）、`format`、`outcome`。可由 CORE 的匯出紀錄查詢取得。
* **同一版本再匯出**（不論換鍵或換人）：`200`、`reused=true`、`record` 與 `content` 與第一次相同、**紀錄數不增加**。編輯出新版後再匯出＝新紀錄，檔名 `decision-report-v{n}.md`。
* **錯誤**：

| 情境 | HTTP | `code` |
| --- | --- | --- |
| 缺 `Idempotency-Key` | 422 | `validation_failed`（`param=["Idempotency-Key"]`，**不寫紀錄**） |
| 目標不是決策報告（主管摘要、需求草稿） | 409 | `invalid_state` |
| 內文引用已撤回的證據，或決策依據的證據已撤回 | 409 | `export_blocked_pending_review`（`param` 列證據 ID；**沒有成功紀錄**） |
| 非成員 | 404 | `not_found` |

### 3.6 `POST /deliveries/{run_id}/manual-drafts` — 地端不可用時改為人工撰寫

> 依據：使用者決定（2026-12-21，經 PM）：地端模型不能用時，給 PM 一份帶章節標題的空白草稿讓他自己寫；**不改送外部**。實作屬程式期；DLVR-1 WIP 尚未有此端點。

* **對應**：FR-DLVR-04 的人工路徑；CORE 的 run 失敗出口 `manual`（CORE §3.8，`POST /runs/{id}/fallback`）。
* **前提（與 `Run.error_code` 的關係）**：該 run 是 `generate_deliverables`，狀態為 `ERROR`，且 `Run.error_code=UNAVAILABLE`（地端模型連不上或逾時；`error_code` 為架構師 T81 新增）。
  * 其他 `ERROR`（例如 `model_output_invalid`）與 `BLOCKED_BUDGET` 是否也開放人工撰寫：**待 PM 確認**；暫定同樣開放，因為兩者都是「這次產不出來、人要能繼續」，且人工撰寫不呼叫模型。
  * `RUNNING`／`DONE`／`PARTIAL`（已有三份）時回 `409 invalid_state`。
  * 畫面在 `UNAVAILABLE` 時固定顯示：**「地端模型暫時無法使用，不會改送外部」**，並提供「改為人工撰寫」與「重試」兩個出口（`available_actions=["retry","manual"]`）；文字由前端依 `error_code` 決定，不由伺服器回傳。
* **權限**：專案成員（人）。**冪等層級**：建立層，`Idempotency-Key` 必填（建立 v1）；同 run 同 `doc_type` 已建立過，回 `200` 與既有草稿，不新增。
* **請求** `ManualDraftInput`（`extra=forbid`）：`{"doc_types": ["exec_summary","decision_report","requirements"]}`；省略＝三份全建。可只建其中幾份（例如 AI 已失敗前就沒有任何一份，所以通常三份）。
* **做的事（不呼叫模型）**：依該 run 的 `input_refs` 還原輸入，為每個 `doc_type` 建一份 v1：
  * `origin=human`、`review_status=unreviewed`、`source_decision_ref`＝該 run 的採用決策、`created_by`＝操作者（不是 `module:dlvr`）。
  * `body`＝**只有章節標題的骨架**（例如決策報告：「## 決策結果」「## 依據」「## 風險與限制」「## 下一步」；標題清單與提示詞樣板的章節一致），**不帶任何 AI 內容**。
  * `requirements` 類契約要求至少一項，所以預先放**一個空殼項目**：`item_id=req-01`、`issue_ref`＝輸入的問題、`evidence_ids=[]`、`decision_ref`＝核可決策、`is_formal=false`；PM 之後經 §3.4 補 `evidence_ids` 與增減項目。
* **回應 201**：`DeliveryOut`（同 §3.2；`run` 仍是 `ERROR`，`drafts` 為三份人工草稿，`missing_types=[]`）。run 的狀態不因此變成 `DONE`（它記錄的是 AI 產生失敗的事實）。
* **錯誤**：非成員 404；缺 `Idempotency-Key` 422；run 不是 `generate_deliverables` 或不存在 404；run 不是 `ERROR`（或 `error_code` 不符前提）409 `invalid_state`；`module:*` 403。

**人工草稿的編輯與標示**

* 編輯沿用 §3.4：新版本、`origin` 保持 `human`、`review_status` 保持 `unreviewed`。`label` 固定 `人工撰寫・未審核`（`origin=human` 時；不顯示「PM 已編輯」，因為整份本來就是人寫的）。
* **`origin` 值**：契約的 `Origin` 列舉本來就有 `human`（`Deliverable.origin` 預設即 `human`），所以**不用新增值**。但「`human` 代表 PM 在 AI 失敗後自行撰寫」是否與 ADR-004 A.6 對 `origin` 的語意一致：**待架構師確認**；確認前不依賴其他語意。
* **引用規則**：與 AI 草稿**相同格式**：`[ev:ID@版本]`，匯出時同樣轉註腳。PM 可在 `body` 內任意處插入；插入的是**證據 ID 與版本**，不是證據內容。
  * 引用的證據必須存在於本專案、`usable=true`、未撤回；否則存檔仍允許（人可以先寫後補），但該草稿 `degraded`、`failures` 列 L5，匯出被擋（同 §3.5）。
  * 沒帶版本的引用視同缺版本（L5）；伺服器**不替人補版本**。人工草稿沒有模型的「照抄數字」問題，所以**不跑 L10**（數字照抄屬 AI 草稿的檢查）；L5（引用有效）、`blocked_by`（已撤回）照跑。
  * 畫面提供「插入證據引用」選單（列本案可用證據，插入時帶目前最新版本）；選單由前端用 TRIA 的證據清單組出，不是 DLVR 端點。
* **匯出**：人工撰寫的決策報告可匯出（同 §3.5，紀錄與註腳規則一樣）；匯出內容不標「AI 草擬」。

---

## 4. 與 AI 管家（GUIDE）的介面

GUIDE 把「未審核（`review_status=unreviewed`）的 Deliverable」列為可由 AI 建議修改的對象（GUIDE 草案 G7、§3.3：可改欄位 `body`、`requirements`）。**AI 只產生建議（EditProposal），不寫 Deliverable；人按「套用」才寫入**，由 DLVR 擁有寫入：

* **套用入口**：`DeliverableService.edit(user_id, project_id, deliverable_id, expected_prev_version, body=…, requirements=…)`（即 §3.4 的同一個方法）。GUIDE 的 `POST /guide/proposals/{id}/apply` 以**按下套用的人**為 `user_id` 呼叫它，`expected_prev_version` 為建議當時的目標版本。
* **規則沿用**：新版本、`stale_version`、空白內文被拒、`is_formal` 被拒、`origin` 與 `review_status` 不變。套用後的版本仍是 AI 草擬、未審核、標「PM 已編輯」。
* **`source_proposal_ref`**（架構師已定案，T78）：型別 `ref<EditProposal>` 或 `null`，屬計算結果類系統欄位，只加在 KickoffSetup、TestPlan、Deliverable 三種物件。套用時由 DLVR 經 `computed=` 寫入，指向該建議；它只描述**該版本**，之後 PM 手動存的版本回到 `null`。API 與請求都不能填。DLVR-1 尚未實作：`edit` 需增補一個由 GUIDE 套用路徑傳入的 `source_proposal_ref` 參數（只走 `computed=`，§3.4 的公開編輯端點仍不收）。
* **可改範圍**：`edit` 只改 `body` 與 `requirements`；`doc_type`、`source_decision_ref`、`origin`、`review_status` 不能經它改。已審核（`reviewed`）的 Deliverable 是否拒絕修改，DLVR-2 做逐項審核時一併定（目前沒有 `reviewed` 的來源）。
* 模組依賴方向：GUIDE 是最下游，可讀 DLVR，DLVR 不得依賴 GUIDE（import-linter 契約不變）。

---

## 5. 錯誤碼、冪等與 computed

**錯誤碼**（沿用 CORE §4，列本檔用到的）：

| `code` | HTTP | 情境 |
| --- | --- | --- |
| `validation_failed` | 422 | 欄位或標頭缺漏、不合格（含多給禁止的欄位） |
| `reference_not_found` | 422 | `adoption_ref` 不存在 |
| `not_found` | 404 | 非成員、物件不存在 |
| `permission_denied` | 403 | 操作者不是人 |
| `invalid_state` | 409 | 非採用決策、找不到核可鏈、匯出非決策報告 |
| `stale_version` | 409 | 編輯的前版不是最新版 |
| `export_blocked_pending_review` | 409 | CORE-4：引用已撤回的證據（內文引用由 DLVR 查，決策依據由 CORE 匯出閘查） |
| `model_output_invalid` | 502（run 的 `error_reason`，非 HTTP 回應） | 模型輸出不是合法 JSON 或不符 schema → run `ERROR`；DLVR 專屬碼，放 `modules/dlvr/errors.py` |

**冪等層級**：產生＝任務層（CORE 判重鍵）；Worker 內每份草稿＝節點層（run＋`doc_type`，重投或重試不會多出第二份，也不重複呼叫模型）；編輯＝寫入層（`expected_prev_version`）；匯出＝建立層（`Idempotency-Key`）加「同一版本沿用既有成功紀錄」。

**computed**：DLVR 沒有儲存的系統欄位。`label`、`edited`、`degraded`、`failures`、`item_checks`、`blocked_by` 都是讀取時推算，不能由請求寫入（`DraftEdit` 不收）。

---

## 6. 與 SRS／BDD 的對照與待確認

**對照**

| FR | 本檔 | 驗證（`feat/dlvr-1` 的測試） |
| --- | --- | --- |
| FR-DLVR-01～03 | §3.1、3.2 | BDD「產生可編輯的交付草稿」（綁在 `test_06_deliverables_draft.py`）；`test_dlvr_api.py` 三份草稿、AI 草擬未審核、需求項四項可回查 |
| FR-DLVR-04 | §3.4 | 同上「PM 可編輯這些草稿」；編輯新版本、origin 不變、原版可查、`stale_version`、`is_formal` 被拒 |
| FR-DLVR-05 | §3.5 | 註腳、確定性、與該版本一致 |
| FR-DLVR-06 | §3.5 | 紀錄含操作者、時間、版本、結果；同版本再匯出只有一筆（BDD 沒有直接斷言紀錄，靠 integration） |
| AI-DLVR-01、L1～L10 | §2.2 | `test_dlvr_checks.py`（與 evals 種子對照）；真模型 `test_dlvr_local_model.py`（`RUN_LOCAL_MODEL=1`，連跑 3 次通過） |

**待辦與待確認**

| # | 狀態 | 項目 | 處理者 |
| --- | --- | --- | --- |
| 1 | **待辦** | **PG 測試還沒跑**（只跑過記憶體實作：709 passed／27 skipped）。補跑要在自己的容器，且 `TEST_DATABASE_URL` 要含資料庫名 | 工程開發2 |
| 2 | **待辦** | **第三個反向驗證沒做完**：「跳過 schema 驗證」的故意破壞，要確認測試會失敗後還原（前兩個，編輯改 origin、匯出不沿用紀錄，已做並還原） | 工程開發2 |
| 3 | **待辦** | **Judgment 撤回的繞道要改回去**：測試目前撤回「決策引用、但不被 Judgment 引用」的證據，是因為 core 撤回遇到被 Judgment 引用的證據會失敗。工程開發1 已在 `origin/feat/guide-backend`（54e40b3）修（狀態版本不重新署名）；該修正整合後，把 `test_dlvr_api.py` 的撤回改成「被 Judgment 引用的證據」並加回歸 | 工程開發2（待整合） |
| 4 | 已決 | `TaskType.generate_deliverables` 已列進 ADR-004 A.7（架構師）；程式端的列舉在 `feat/dlvr-1` 的 `core/contracts/ops.py`，整合時需工程開發1 知悉 | 工程開發1 |
| 5 | 待辦 | `edited`／`label` 的區分依賴此欄位（§2.2）。欄位已定案（§4，T78 043314a）。DLVR 尚未實作：Deliverable 契約加 `source_proposal_ref` 與 `system_fields`、`edit` 增補參數並經 `computed=` 寫入、手動編輯版本回 `null`，並加測試；等使用者說開始開發程式碼 | 工程開發2、工程開發1 |
| 6 | 待確認 | 非本專案成員或非人操作者的錯誤碼：`permission_denied` 對 `module:*` 的使用與 CORE §4 是否一致 | 工程開發1 |
| 7 | 暫定 | `model_output_invalid` 不在 CORE §4.2；PREC 也有同名同碼的一份（模組之間不互相 import）。是否升到 core | 工程開發1、架構師 |
| 8 | 暫定 | 真模型實測：偶爾把兩筆引用寫成 `[ev:a, ev:b]`，已加確定性正規化（拆成各自帶版本的引用）。L10 是啟發式，抓不到整句沒標引用與語意誇大，需研究員審 | AI科學家 |
| 9 | 待確認 | 同一版本再匯出的「沿用」是依 `target_ref`＋markdown＋成功去找，不是 CORE 的鍵判重；若 CORE 之後改成版本層判重，這段可移除 | 工程開發1 |
| 11 | 待確認 | 人工撰寫的路徑（§3.6）：`BLOCKED_BUDGET` 與非 `UNAVAILABLE` 的 `ERROR` 是否同樣開放；`origin=human` 的語意（待架構師） | PM、架構師 |
| 10 | 待決 | 非採用決策的交付（DLVR-3）、PRD（DLVR-2）、CSV（DLVR-4）、撤回後的複核流程（DLVR-5）尚未設計 | PM |
