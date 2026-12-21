# PLAN 計畫端點草案（PLAN-1）

> **版本:** v0.2 草稿 | **任務:** T08、T08b | **語域:** L3（工程）
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)（分支 `docs/adr-004-data-contract`，af45a1a，尚未併入本分支，仍為提議中）。附錄 A.3 的 TestPlan 與 A.1 共同信封是本檔欄位的權威，本檔不另定欄位名。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)（分支 `docs/core-interface-draft`，f29f944，尚未併入本分支）。版本寫入、權限、錯誤格式、Repository 介面都引用它，本檔不重寫。
> * 需求：[01-PLAN SRS](../18_srs/01-PLAN-project-and-test-plan.md)、[feature 01](../03_bdd/features/01-project-and-test-plan.feature)。
>
> **狀態**：所有端點與欄位皆為**暫定**。CORE 草案**不定 URL、HTTP 動詞與序列化格式**（技術棧待架構師 T03、使用者拍板），所以本檔的路徑與狀態碼是 PLAN 自己的提議，技術棧定案後可能整批改。
>
> **範圍**：PLAN-1（FR-PLAN-01~03）完整展開；PLAN-2 以後只列名稱與待決點（§5）。

---

## 1. 前提與暫定假設

| # | 假設 | 狀態 |
| --- | --- | --- |
| A1 | 建立專案、登錄原型版本歸 CORE（[CORE §3.13](./CORE-interface-draft.md)）。PLAN 只以 `prototype_version_ref` 參照 | 已決定（使用者，2026-12-21）：原型版本、輪次、建立專案都歸 CORE |
| A2 | 每個請求由介面層解出使用者與 `project_id`，不接受 payload 自填角色（CORE §1、§2.1） | 引用 CORE |
| A2a | **demo 不分角色**：同專案成員都能讀寫；他案帳號一律拒絕 | 已決定（使用者，2026-12-21）；Q1 結案。CORE §2.1 的「研究員寫、成員讀」暫定寫法需 T02 改 |
| A3 | 共同信封（`id`、`version`、`prev_version`、`schema_version`、`project_id`、`created_by`、`created_at`、`idempotency_key`、`sensitivity`、`review_flag`）由 CORE 契約提供（CORE §1.1，ADR-004 A.1） | 引用 CORE |
| A4 | 版本寫入走 CORE §3.3.0「建立 v1」與「依 ID＋版本讀取」；寫入即不可變 | 引用 CORE |
| A5 | 錯誤格式與錯誤碼用 CORE §4；PLAN 不另發明錯誤碼 | 引用 CORE |
| A6 | 儲存用 CORE §3.14 的 Repository 介面，不綁資料庫 | 引用 CORE；儲存選型併入 T03 |
| A7 | 七欄先用文字；「非空」＝去除前後空白後長度 > 0（`core_tasks` 見 §2.2） | 暫定（PM 同意）；Q-002 待確認 |
| A8 | 每次儲存都產生新版（CORE §3.3.0 選項 B）。PLAN-1 只寫 v1，不受影響 | 已決定（使用者，2026-12-21；PLAN §6.2 #4 結案） |
| A9 | 跨專案讀取回 `not_found`，與「不存在」回應相同（CORE §4.1、§6 #8） | 暫定，與 CORE 一致 |

---

## 2. TestPlan 資料形狀

### 2.1 欄位

共同信封欄位見 [CORE §1.1](./CORE-interface-draft.md)，本表不重列。PLAN 專屬欄位依 ADR-004 附錄 A.3：

| 欄位 | 業務意義 | 型別 | 必填 | 對應 FR |
| --- | --- | --- | --- | --- |
| `target_segment` | 目標族群 | text | 是（完整的條件） | FR-PLAN-01 |
| `research_question` | 問題 | text | 是（同上） | FR-PLAN-01 |
| `prototype_version_ref` | 原型版本 | ref&lt;PrototypeVersion&gt;（`id`＋`version`） | 是（同上） | FR-PLAN-01 |
| `core_tasks` | 核心任務 | list&lt;text&gt; | 是（同上） | FR-PLAN-01 |
| `sample_criteria` | 樣本條件 | text | 是（同上） | FR-PLAN-01 |
| `success_criteria` | 成功條件 | text | 是（同上） | FR-PLAN-01 |
| `retest_threshold` | 複測門檻 | text | 是（同上） | FR-PLAN-01 |
| `completeness` | 完整／不完整 | enum{`complete`, `incomplete`} | 是，由系統推得，不接受輸入 | FR-PLAN-03 |

說明：
* ADR-004 把七欄標「必填」，但 SRS 要求不完整也能存成草稿（PLAN-2）。本檔的解讀：「必填」指「要完整必須有」，缺漏時由 `completeness=incomplete` 表示，而不是拒絕儲存。PLAN-1 示範只走完整分支。這個解讀與 ADR-004 的寫法有落差，見 §6 差異 D1。
* `completeness` 是持久化欄位，值 `complete`／`incomplete` 對應 SRS §2.2 的 `COMPLETE`／`DRAFT`。`LOCKED`、`SUPERSEDED` 屬 PLAN-3 以後，不在 PLAN-1。
* `prototype_version_ref` 的 JSON 形狀（`{"id": …, "version": …}` 或字串 `id@version`）CORE 未定，本檔暫用物件形式。

### 2.2 完整性判定（FR-PLAN-03）

* 純函式：輸入七欄，輸出 `completeness` 與 `missing_fields`。對同一輸入結果一致。
* 一個欄位視為空的條件：null、缺省、空字串、僅空白字元；`core_tasks` 為空清單，或所有項目皆為空白。
* `prototype_version_ref` 為空＝缺省或 null；有值但指向不存在的物件，不算「空」，屬 `reference_not_found`（§3.1）。
* 佔位文字（例如「待定」）不當作空。是否要當作空，待決（PLAN §6.2 #9）。
* `missing_fields` 是**回應用**的衍生資料，不是持久化欄位：列出空欄位的欄位名，`complete` 時為空陣列，長度必等於空欄位數（FR-PLAN-05 的前置）。

---

## 3. 端點（PLAN-1）

CORE 草案只定操作，不定 HTTP。下面的路徑與動詞是 PLAN 的提議，每個端點註明對應的 CORE 操作。

### 3.1 建立測試計畫

`POST /api/v1/projects/{project_id}/test-plans`

* **對應**：FR-PLAN-01、FR-PLAN-03（完整分支）；feature 01「記錄完整的原型與測試計畫」（Then 測試計畫被儲存）。
* **CORE 操作**：[§3.3.0 建立 v1](./CORE-interface-draft.md)（`write_object_version`，`id` 缺省＝新建）。
* **權限**：專案成員即可（A2a，demo 不分角色）。非成員一律拒絕。
* **請求 body**：

```json
{
  "target_segment": "…",
  "research_question": "…",
  "prototype_version_ref": { "id": "…", "version": 1 },
  "core_tasks": ["…"],
  "sample_criteria": "…",
  "success_criteria": "…",
  "retest_threshold": "…",
  "idempotency_key": "…"
}
```

七個內容欄位皆可省略（缺漏分支屬 PLAN-2）。共同信封的 `id`、`version`、`created_by`、`created_at` 由系統產生，不接受輸入。`sensitivity` 缺省為 `unknown`（CORE §1.1）。`idempotency_key` 選填，見 §6 差異 D2。

* **成功回應**：`201 Created`，body 為共同信封加 §2.1 欄位，另附 `missing_fields`。PLAN-1 示範：`version=1`、`prev_version` 為空、`completeness=complete`、`missing_fields=[]`。重新讀取時七欄與輸入一致。
* **失敗**（錯誤格式與 `code` 引用 [CORE §4](./CORE-interface-draft.md)；狀態碼為提議）：

| 情境 | 狀態碼（提議） | CORE `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員 | 403 | `permission_denied` | 不產生資料；他案成功次數須為 0（NFR-01） |
| `project_id` 不存在，或他案 | 404 | `not_found` | 與「不存在」回應相同（A9） |
| 欄位型別錯誤（例：`core_tasks` 不是清單） | 422 | `validation_failed` | `param` 列出全部不合格欄位 |
| `prototype_version_ref` 指向不存在或不屬於本專案的物件 | 422 | `reference_not_found` | 取代 v0.1 草案的 `PLAN_PROTOTYPE_NOT_FOUND`。是否存成草稿屬 PLAN §6.2 #6，PM 同意先回 422 |
| 同鍵同內容重複送出 | 200 或 201 | — | 回傳既有版本，不建立第二份（CORE §3.3 冪等）；詳見 D2 |
| 同鍵不同內容 | 409 | `version_conflict` | 不覆寫 |
| 儲存失敗 | 5xx | 由 CORE 定義 | 不產生半份版本 |

### 3.2 讀取單一計畫

`GET /api/v1/projects/{project_id}/test-plans/{plan_id}`

* **對應**：FR-PLAN-02；feature 01「記錄完整的原型與測試計畫」（And 計畫可被團隊成員查閱）。
* **CORE 操作**：[§3.4 `get_object`](./CORE-interface-draft.md)（`include_lineage` 不使用）。
* **權限**：專案成員即可（A2a）。他案帳號成功次數為 0（FR-CORE-01、NFR-CORE-01）。
* **查詢參數**：`version`（選填，缺省取最新；PLAN-1 只有 v1）。
* **成功回應**：`200`，同 §3.1 的物件形狀。
* **失敗**：

| 情境 | 狀態碼（提議） | CORE `code` |
| --- | --- | --- |
| 非專案成員 | 404 | `not_found`（不洩漏存在性，A9） |
| `plan_id` 或 `version` 不存在 | 404 | `not_found` |

被拒絕的請求不產生任何資料變更，並寫操作紀錄（CORE §4.1）。

### 3.3 列出專案內的計畫

`GET /api/v1/projects/{project_id}/test-plans`

* **對應**：FR-PLAN-02（讓另一位成員找到計畫）。
* **CORE 操作**：[§3.14 Repository `list_by_project`](./CORE-interface-draft.md)（`object_kind=TestPlan`）。
* **權限**：專案成員即可（A2a）。
* **查詢參數**：`limit`、`starting_after`（游標分頁，沿用 CORE §3.14）。
* **成功回應**：`200`，`{ "items": [<摘要>] }`。摘要含 `id`、`version`（最新）、`completeness`、`missing_fields`、`created_by`、`created_at`，不含七欄全文。「最新版」的取法（`list_by_project` 回所有版本還是各物件最新版）CORE 未寫，見 D3。

---

## 4. 儲存（引用 CORE §3.14）

PLAN-1 使用的 Repository 操作：`append_version`、`get_by_id_version`、`list_by_project`。三者的輸入輸出以 [CORE §3.14](./CORE-interface-draft.md) 為準，本檔不重列。PLAN 專屬的要求只有一條：每次查詢都帶 `project_id`，隔離不靠呼叫端自覺。

PLAN-1 不需要「列出某計畫的所有版本」，那是 PLAN-4。

---

## 5. PLAN-2 以後（只列名稱與待決，不展開）

| 切片 | 端點（名稱，暫定） | 對應 FR | 待決點 |
| --- | --- | --- | --- |
| PLAN-2 | 草稿補齊：新增版本（`POST …/test-plans/{id}/versions` 或 `PUT`） | FR-PLAN-03（不完整分支）、04、05 | 缺漏欄位的儲存行為（D1）；每次儲存都產生新版（A8，已決定） |
| PLAN-3 | `POST …/test-plans/{id}/rounds`（開始第一輪） | FR-PLAN-06、07 | Round 歸 CORE 或 PLAN（CORE §3.3.0 預留 `test_plan_ref`，ADR-004 A.2 把 Round 列為共用物件）；草稿被拒的錯誤碼；開始操作的紀錄是否走 CORE `record_decision` |
| PLAN-4 | `POST …/test-plans/{id}/versions`、`GET …/versions`、`GET …/rounds/{n}/plan` | FR-PLAN-08、09、10 | 哪些欄位算測試條件（PLAN §6.2 #3）；ADR-004 A.3 註記 `success_criteria` 為「事前門檻，開測後不可改」，與「改了另存新版」的關係待釐清；版本號規則 |

---

## 6. 與 CORE、ADR-004 對齊後的剩餘差異

| # | 差異 | 影響 | 建議處理者 |
| --- | --- | --- | --- |
| D1 | ADR-004 A.3 把七欄標「必填：是」，並有 `completeness` 欄位；SRS 要求缺欄也能存草稿。本檔解讀為「完整的條件」，ADR 需要明確寫成「草稿可缺欄，`completeness=incomplete`」 | 影響 PLAN-2 的驗證實作 | 架構師（ADR-004） |
| D2 | **建立 v1 的重複送出沒有天然鍵**：CORE §3.3.0 規定建立時 `id` 由系統產生，寫入層鍵 `id`＋`version` 此時抓不到重複；`idempotency_key` 在 CORE 是選填，CORE 沒說「建立」用它判重。FR-PLAN 的 NFR-02 情境（PM 已決定放進 PLAN-1）要靠它 | PLAN-1 重複送出驗收 | T02（CORE）：明定建立操作的判重鍵（`idempotency_key` 或客戶端給 `id`） |
| D3 | `list_by_project` 回傳「所有版本」還是「各物件最新版」，CORE 未定 | §3.3 摘要語意 | T02 |
| D4 | CORE 草案不定 URL、HTTP 動詞、狀態碼；本檔的 403／404／409／422 與路徑是 PLAN 的提議 | 技術棧定案後可能整批改 | T03 技術棧 |
| D5 | `ref` 的序列化形狀（物件或 `id@version` 字串）未定 | `prototype_version_ref` 的 JSON | T02 |
| D6 | ADR-004 A.3 沒有 `status` 與 `missing_fields`；`missing_fields` 本檔當回應衍生資料。`LOCKED`／`SUPERSEDED` 在 ADR-004 也沒有欄位，PLAN-3 以後是推得還是持久化未定 | PLAN-3 以後 | 架構師 |
| D7 | v0.1 草案的 `target_audience`、`problem`、`core_task`、`sample_conditions`、`prototype_version_id` 已改成 ADR-004 的欄位名。PLAN SRS 仍用業務詞，不受影響；但 SRS 若引用工程詞需同步 | 文件一致 | PM（SRS 不在本任務範圍，未改） |
| D8 | PLAN §6.2 的待決仍在：#1（Q-002 欄位格式）、#3（測試條件範圍）、#4（草稿原地更新）、#6（原型版本入口歸屬）、#9（佔位文字） | 見 §1 與 §5 | 使用者、PM、架構師 |

## 7. 與 SRS 的對照（驗收追溯）

| 端點 | FR | BDD Scenario | 切片 |
| --- | --- | --- | --- |
| `POST …/test-plans` | FR-PLAN-01、FR-PLAN-03 | 記錄完整的原型與測試計畫 | PLAN-1 |
| `GET …/test-plans/{plan_id}` | FR-PLAN-02 | 記錄完整的原型與測試計畫（And 計畫可被團隊成員查閱） | PLAN-1 |
| `GET …/test-plans` | FR-PLAN-02 | 同上 | PLAN-1 |

PLAN-1 DoD 對應：帳號 A 呼叫 §3.1，回應 `completeness=complete`；同專案帳號 B 呼叫 §3.2，取得相同七欄；他案帳號 C 呼叫 §3.2，得到 `not_found`。重複送出：帳號 A 以相同 `idempotency_key` 與內容再送一次，只存在一份（依 D2 定案）。
