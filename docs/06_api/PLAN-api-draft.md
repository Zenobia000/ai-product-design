# PLAN 計畫端點草案（PLAN-1）

> **版本:** v0.1 草稿 | **任務:** T08 | **語域:** L3（工程）
>
> **狀態說明**：本檔所有端點、欄位與錯誤碼皆為**暫定**。依據是 [01-PLAN SRS](../18_srs/01-PLAN-project-and-test-plan.md) 與 [feature 01](../03_bdd/features/01-project-and-test-plan.feature)；ADR-004、ADR-005 仍是「提議中」。標「待對齊 T02」的項目，等 `docs/06_api/CORE-interface-draft.md` 出來後以它為準，不在此重寫。
>
> **範圍**：PLAN-1（FR-PLAN-01~03）完整展開。PLAN-2 以後只列名稱與待決點（§5）。

---

## 1. 前提與暫定假設

| # | 假設 | 狀態 |
| --- | --- | --- |
| A1 | CORE 提供「建立專案」「登錄原型版本」，PLAN 只以 ID 參照原型版本（PM 指示；歸屬由架構師建議，PLAN §6.2 #6） | 暫定 |
| A2 | 每個請求由 CORE 解出使用者與專案角色；路徑帶 `project_id`；跨專案存取一律拒絕 | 待對齊 T02 |
| A3 | 版本化物件的共用欄位（`schema_version`、`project_id`、物件 ID、`version`、`created_by`、`created_at`、前版指標）與寫入即不可變，由 CORE 契約提供 | 待對齊 T02 |
| A4 | 錯誤回應格式、狀態碼約定由 CORE 定義；本檔只列 PLAN 專屬錯誤碼 | 待對齊 T02 |
| A5 | 儲存透過 Repository 介面，不綁資料庫（§4）；ADR-005 未核定 | 暫定 |
| A6 | 七欄先用自由文字；「非空」＝去除前後空白後長度 > 0（PLAN §6.2 #9）。複測門檻表達形式待 Q-002 | 暫定 |
| A7 | PLAN-1 的物件只有 v1，「改版」不在 PLAN-1 實作；但寫入一開始就是不可變、帶 `version`（為 PLAN-4 預留） | 暫定 |
| A8 | 輪次開始前編輯是否產生新版，尚未決定（PLAN §6.2 #4，已轉架構師）。本檔不假設 | 待決 |

路徑前綴：`/api/v1`（架構 §4.4）。計畫端點在架構 §4.4 目前不存在，屬缺口，本檔提議新增。

---

## 2. TestPlan 資料形狀

### 2.1 欄位

| 欄位 | 型別 | 來源 | 說明 |
| --- | --- | --- | --- |
| `plan_id` | string | CORE（A3） | 計畫物件 ID，跨版本不變 |
| `project_id` | string | CORE | 所屬專案 |
| `version` | integer | CORE | PLAN-1 固定為 1 |
| `previous_version` | integer \| null | CORE | PLAN-1 為 null |
| `schema_version` | string | CORE | 待對齊 T02 |
| `created_by` | string | CORE | 建立者 |
| `created_at` | string（ISO 8601） | CORE | 建立時間 |
| `target_audience` | string \| null | PLAN | 目標族群 |
| `problem` | string \| null | PLAN | 問題 |
| `prototype_version_id` | string \| null | PLAN | 原型版本參照（ID，不複製內容；A1） |
| `core_task` | string \| null | PLAN | 核心任務 |
| `sample_conditions` | string \| null | PLAN | 樣本條件 |
| `success_criteria` | string \| null | PLAN | 成功條件 |
| `retest_threshold` | string \| null | PLAN | 複測門檻（A6，Q-002） |
| `status` | `COMPLETE` \| `DRAFT` | PLAN | 由七欄是否皆非空推得；是持久化狀態（PLAN §2.2） |
| `missing_fields` | string[] | PLAN | 空欄位的欄位名；`COMPLETE` 時為空陣列 |

七個內容欄位的英文名為暫定，工程詞與業務詞對照見上表「說明」欄。

### 2.2 完整性判定（FR-PLAN-03）

* 純函式，輸入七欄、輸出 `status` 與 `missing_fields`；對同一輸入結果一致。
* 欄位值為 null、空字串、僅空白字元，皆視為空（A6，暫定）。佔位文字（例如「待定」）是否算空，待決（PLAN §6.2 #9），本草案不當作空。
* `missing_fields` 長度必等於空欄位數（FR-PLAN-05 的前置）。

---

## 3. 端點（PLAN-1）

### 3.1 建立測試計畫

`POST /api/v1/projects/{project_id}/test-plans`

* **對應**：FR-PLAN-01、FR-PLAN-03（完整分支）；feature 01「記錄完整的原型與測試計畫」（Then 測試計畫被儲存）。
* **權限**：專案成員且具寫入權限（角色粒度待對齊 T02，見 §6 Q1）。
* **請求 body**：

```json
{
  "target_audience": "…",
  "problem": "…",
  "prototype_version_id": "…",
  "core_task": "…",
  "sample_conditions": "…",
  "success_criteria": "…",
  "retest_threshold": "…"
}
```

七欄皆可省略或為 null；缺漏的處理屬 PLAN-2（§5），PLAN-1 的示範只走七欄皆有內容的分支。

* **請求標頭**：`Idempotency-Key`（選填，暫定，見 §6 Q3）。
* **成功回應**：`201 Created`，body 為 §2.1 的完整計畫物件，`version` 為 1，`status` 為 `COMPLETE`，`missing_fields` 為 `[]`。重新讀取時七欄內容須與輸入一致（FR-PLAN-01 通過條件）。
* **失敗回應**：

| 情境 | 狀態碼（暫定） | 錯誤碼（暫定） | 備註 |
| --- | --- | --- | --- |
| 非專案成員或無寫入權限 | 403 | 由 CORE 定義 | 不產生任何資料；成功次數須為 0（NFR-01） |
| 專案不存在 | 404 | 由 CORE 定義 | |
| `prototype_version_id` 有值但不存在或不屬於該專案 | 422 | `PLAN_PROTOTYPE_NOT_FOUND` | PLAN §3.3 的推論；DRAFT 或 ERROR 的取捨待決（PLAN §6.2 #6） |
| 欄位型別錯誤（非字串） | 422 | 由 CORE 定義 | |
| 儲存失敗 | 5xx | 由 CORE 定義 | 不產生半份版本（原子寫入，A5） |

### 3.2 讀取單一計畫

`GET /api/v1/projects/{project_id}/test-plans/{plan_id}`

* **對應**：FR-PLAN-02；feature 01「記錄完整的原型與測試計畫」（And 計畫可被團隊成員查閱）。
* **權限**：專案成員（讀）。他案帳號讀取成功次數為 0。
* **查詢參數**：`version`（選填）。省略回最新版；PLAN-1 只有 v1，兩者結果相同。
* **成功回應**：`200`，§2.1 的計畫物件。
* **失敗回應**：

| 情境 | 狀態碼（暫定） | 備註 |
| --- | --- | --- |
| 非專案成員 | 403 | 回應不得洩漏計畫是否存在，細節待對齊 T02（§6 Q2） |
| `plan_id` 或 `version` 不存在 | 404 | |

### 3.3 列出專案內的計畫

`GET /api/v1/projects/{project_id}/test-plans`

* **對應**：FR-PLAN-02（讓另一位成員找到計畫）。
* **權限**：專案成員（讀）。
* **成功回應**：`200`，`{ "items": [<計畫摘要>] }`。摘要含 `plan_id`、`version`（最新）、`status`、`missing_fields`、`created_by`、`created_at`，不含七欄全文。
* **分頁、排序**：不展開，單案規模小（PRD NFR-03 試測規模），待確認。

---

## 4. Repository 介面（不綁資料庫，A5）

邏輯操作，語言與簽名待實作時定。每個操作都必須帶 `project_id`，由 Repository 層強制過濾，不依賴呼叫端自律。

| 操作 | 輸入 | 輸出 | 備註 |
| --- | --- | --- | --- |
| `add_version` | 計畫物件（含 `plan_id`、`version`） | 已寫入的物件 | 「物件 ID＋版本」唯一，重複寫入回傳既有，不新增（寫入層冪等，ADR-004 規則 6，暫定） |
| `get` | `project_id`、`plan_id`、`version`（可省略＝最新） | 物件或不存在 | |
| `list_latest` | `project_id` | 各 `plan_id` 的最新版 | |

PLAN-1 不需要「列出某計畫的所有版本」，那是 PLAN-4 的事。

---

## 5. PLAN-2 以後（只列名稱與待決，不展開）

| 切片 | 端點（名稱，暫定） | 對應 FR | 待決點 |
| --- | --- | --- | --- |
| PLAN-2 | 草稿儲存與補齊：沿用 §3.1，或另立 `PUT/PATCH …/test-plans/{plan_id}` | FR-PLAN-03（不完整分支）、04、05 | 草稿編輯是原地更新還是新版（PLAN §6.2 #4）；若原地更新，與寫入即不可變（ADR-004 規則 3）的關係 |
| PLAN-3 | `POST …/test-plans/{plan_id}/rounds`（開始第一輪） | FR-PLAN-06、07 | 輪次物件由誰擁有（CORE 或 PLAN）；草稿被拒的錯誤碼與缺漏欄位回應格式；「開始」操作者與時間紀錄是否為 CORE 決策紀錄 |
| PLAN-4 | `POST …/test-plans/{plan_id}/versions`（另存新版）、`GET …/versions`、`GET …/rounds/{n}/plan` | FR-PLAN-08、09、10 | 哪些欄位算測試條件（PLAN §6.2 #3）；版本號規則（ADR-004 未定）；LOCKED／SUPERSEDED 狀態是推得還是持久化 |

---

## 6. 待確認

| # | 問題 | 對象 | 卡住 |
| --- | --- | --- | --- |
| Q1 | 角色粒度：寫入只限研究員，還是所有專案成員？一般成員是否只讀？ | T02／架構師 | §3.1 權限 |
| Q2 | 跨專案讀取回 403 還是 404（是否洩漏存在性）？ | T02 | §3.2 |
| Q3 | 冪等鍵：用 `Idempotency-Key` 標頭，還是客戶端產生 `plan_id`？寫入層鍵是「物件 ID＋版本」，建立請求的重複判定要靠其中之一 | T02／架構師 | §3.1 重複送出（NFR-02） |
| Q4 | 原型版本登錄入口歸屬（A1 暫定歸 CORE） | 架構師 | `prototype_version_id` 的驗證 |
| Q5 | 複測門檻與其他欄位的結構化形式（Q-002）；現為自由文字 | UX、SA、PM | §2.1 欄位型別 |
| Q6 | 佔位文字是否算空（PLAN §6.2 #9 的剩餘部分） | SA | §2.2 |
| Q7 | PLAN-1 是否要連同「同一份儲存請求重複送出只一份」一起交付，還是延到 G2 | PM | §3.1 |
| Q8 | PLAN §6.2 #4：輪次前編輯是否產生新版（A8） | 架構師 | PLAN-2 |

## 7. 與 SRS 的對照（驗收追溯）

| 端點 | FR | BDD Scenario | 切片 |
| --- | --- | --- | --- |
| `POST …/test-plans` | FR-PLAN-01、FR-PLAN-03 | 記錄完整的原型與測試計畫 | PLAN-1 |
| `GET …/test-plans/{plan_id}` | FR-PLAN-02 | 記錄完整的原型與測試計畫（And 計畫可被團隊成員查閱） | PLAN-1 |
| `GET …/test-plans` | FR-PLAN-02 | 同上 | PLAN-1 |

PLAN-1 DoD 對應：帳號 A 呼叫 §3.1 建立，回應 `status=COMPLETE`；同專案帳號 B 呼叫 §3.2 取得相同七欄；他案帳號 C 呼叫 §3.2 被拒。
