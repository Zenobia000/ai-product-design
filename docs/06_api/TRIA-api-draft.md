# TRIA 真人證據判定端點草案（TRIA-1）

> **版本:** v0.1 草稿 | **任務:** T16 | **語域:** L3（工程）
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) 的 A.1（共同信封）與 A.4（Evidence、Issue、Judgment）。讀的是分支 `docs/adr-004-data-contract` 的目前 tip（e69a0f5，含 17b1dc3），尚未併入本分支，仍為提議中。本檔不另定欄位名。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)（分支 `docs/core-interface-draft`，目前 tip 4945785，尚未併入本分支）。版本寫入、錯誤格式、Repository 介面引用它，本檔不重寫。
> * 需求：[02-TRIA SRS](../18_srs/02-TRIA-human-evidence-triage.md)、[feature 03](../03_bdd/features/03-human-evidence-triage.feature)。格式比照 [PLAN-api-draft](./PLAN-api-draft.md)（在分支 `docs/plan-api-draft`）。
>
> **狀態**：所有端點與欄位皆**暫定**。CORE 草案不定 URL、HTTP 動詞與狀態碼（技術棧 ADR-009 待使用者決定），本檔的路徑與狀態碼是 TRIA 的提議，技術棧定案後可能整批改。
>
> **範圍**：TRIA-1（FR-TRIA-01~07）完整展開；TRIA-2（FR-TRIA-08~11）只列名稱與待決（§5）。TRIA-3（外部匯入）延後，不列。

---

## 1. 前提與暫定假設

| # | 假設 | 狀態 |
| --- | --- | --- |
| A1 | **demo 不分角色**：同專案成員都能讀寫；他案帳號一律拒絕 | 已決定（使用者，2026-12-21）。CORE §2.1 仍寫「研究員寫、成員讀」，需 T02 改 |
| A2 | 每個請求由介面層解出使用者與 `project_id`；不接受 payload 自填操作者或角色（CORE §1、§2.1） | 引用 CORE |
| A3 | 共同信封欄位（`id`、`version`、`prev_version`、`schema_version`、`project_id`、`created_by`、`created_at`、`idempotency_key`、`sensitivity`、`review_flag`）由 CORE 提供（ADR-004 A.1、CORE §1.1） | 引用 CORE |
| A4 | 版本寫入走 CORE §3.3 `write_object_version` 與 §3.4 `get_object`；寫入即不可變；每次儲存都產生新版 | 已決定（使用者，2026-12-21） |
| A5 | 錯誤格式與錯誤碼用 CORE §4。TRIA 需要一個 CORE 沒有的錯誤碼，見 §3.5 與差異 D3 | 引用 CORE；新增碼為提議 |
| A6 | 專案、輪次（Round）、原型版本的建立都歸 CORE | 已決定（使用者，2026-12-21）。Round 的操作與欄位 CORE 草案還沒寫完整，見 D6 |
| A7 | **`evidence_ids` 只指向真人證據**（`Evidence.kind=human`）。AI 預檢的操作軌跡放 `Issue.trace_step_ids`，不放 `evidence_ids`（PM 指示，對應 ADR-004 A.4 的註記） | 已指示；與 ADR-004 的 `kind` 列舉有落差，見 D1 |
| A8 | 判定與證據寫入只接受人為操作者；`created_by`、`judged_by` 是 `module:*` 的請求一律拒絕（FR-TRIA-07） | 暫定 |
| A9 | 跨專案讀取回 `not_found`，與「不存在」回應相同（CORE §4.1，CORE §6 #8） | 暫定，與 CORE 一致 |

路徑前綴：`/api/v1/projects/{project_id}`。TRIA 端點在架構 §4.4 目前不存在，屬缺口。

---

## 2. 物件形狀

共同信封欄位見 [CORE §1.1](./CORE-interface-draft.md)，本節不重列。

### 2.1 Evidence（只列 TRIA-1 會寫的部分）

欄位依 ADR-004 A.4。TRIA 端點只建立 `kind=human` 的證據；`ai`、`onprem` 由 PREC、ONPR 寫入，不經 TRIA 端點。

| 欄位 | 業務意義 | 型別 | 必填 | 對應 FR |
| --- | --- | --- | --- | --- |
| `kind` | 真人觀察 | 固定為 `human`，不接受輸入 | 系統設定 | FR-TRIA-10 |
| `content` | 觀察內容（demo 只收去識別化文字） | text | 是 | FR-TRIA-01 |
| `question_or_task_ref` | 對應研究問題或任務 | ref | 是 | FR-TRIA-01 |
| `round_ref` | 測試或訪談輪次 | ref&lt;Round&gt; | 是 | FR-TRIA-01 |
| `consent_scope` | 同意／授權範圍 | text | 是（無則填「無此項」） | FR-TRIA-02 |
| `reviewer_id` | 審核人 | id | 是（無則填「無此項」） | FR-TRIA-03 |
| `prototype_version_ref` | 對應產品版本 | ref&lt;PrototypeVersion&gt; | 條件：有版本時必填 | FR-TRIA-04 |
| `source_uri` | 原始材料參照 | text | 否 | — |
| `usable` | 是否可用 | bool，由系統推得，不接受輸入 | 系統設定 | FR-CORE-03 |
| `retracted` | 已撤回 | bool，預設 false，不由 TRIA 寫入 | — | CORE §3.11 |

**`usable` 規則**：`question_or_task_ref`、`round_ref`、`consent_scope`、`reviewer_id` 四項皆有值，才可為 true（有產品版本時 `prototype_version_ref` 也要有值；沒有版本不影響）。

### 2.2 Issue（候選問題）

TRIA-1 不建立 AI 觀察問題（那是 PREC），只更新 `evidence_ids`，並讀取 `verdict` 與來源標示。TRIA-2 才新增人工問題。

| 欄位 | 用途 | 備註 |
| --- | --- | --- |
| `title`、`origin` | 清單顯示與來源標示。`origin=human` 顯示「真人發現」，`ai_observation` 顯示「AI 觀察」 | FR-TRIA-08、10 |
| `evidence_ids` | 連結的真人證據（A7） | 只指 `kind=human` 的 Evidence |
| `trace_step_ids` | AI 操作軌跡 | TRIA 只讀，不寫 |
| `verdict` | 最新判定：`supported`／`refuted`／`insufficient`／`none` | ADR-004 標「衍生自 Judgment」。是讀取時推得，還是判定時另寫一版 Issue，見 D4 |

### 2.3 Judgment（研究員判定）

| 欄位 | 業務意義 | 型別 | 必填 | 對應 FR |
| --- | --- | --- | --- | --- |
| `issue_ref` | 判定對象問題與版本 | ref&lt;Issue&gt; | 是 | FR-TRIA-05 |
| `verdict` | 支持／反駁／證據不足 | enum{`supported`, `refuted`, `insufficient`} | 是 | FR-TRIA-05 |
| `reason` | 理由，不得為空（空＝去除前後空白後長度為 0） | text | 是 | FR-TRIA-06 |
| `evidence_ids` | 判定依據的證據 | list&lt;ref&lt;Evidence&gt;&gt; | 見 §3.5 規則 | FR-TRIA-05、09 |
| `judged_by`、`judged_at` | 判定人與時間，由介面層寫入，必為人 | id、ts | 系統設定 | FR-TRIA-07 |

---

## 3. 端點（TRIA-1）

### 3.1 登錄真人證據

`POST /api/v1/projects/{project_id}/evidence`

* **對應**：FR-TRIA-01、02、03、04；feature 03「登錄可回查的真人證據」。
* **CORE 操作**：[§3.3 `write_object_version`](./CORE-interface-draft.md)（`id` 缺省＝新建）。
* **權限**：專案成員即可（A1）。
* **請求 body**：

```json
{
  "content": "…",
  "question_or_task_ref": { "id": "…", "version": 1 },
  "round_ref": { "id": "…", "version": 1 },
  "consent_scope": "…",
  "reviewer_id": "…",
  "prototype_version_ref": { "id": "…", "version": 1 },
  "source_uri": "…",
  "idempotency_key": "…"
}
```

`kind`、`usable`、`retracted`、共同信封的 `id`／`version`／`created_by`／`created_at` 由系統設定，不接受輸入。`prototype_version_ref` 可省略（無版本時不被擋，FR-TRIA-04）。`sensitivity` 缺省為 `unknown`（CORE §1.1）。

* **成功回應**：`201 Created`，body 為共同信封加 §2.1 欄位。示範：四個必要欄位皆有值時 `usable=true`，且回應的 `question_or_task_ref`、`round_ref`、`consent_scope`、`reviewer_id` 與輸入一致；有 `prototype_version_ref` 時回應的值等於所選版本。
* **失敗**：

| 情境 | 狀態碼（提議） | CORE `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員 | 403 | `permission_denied` | 不產生資料；成功次數須為 0（NFR-01） |
| 專案不存在，或他案 | 404 | `not_found` | A9 |
| 缺 `content`、`question_or_task_ref`、`round_ref`、`consent_scope`、`reviewer_id` 任一項 | 422 | `validation_failed` | `param` 列出**全部**缺項；不寫入。SRS §3.3 說「不視為可用證據、已填內容保留」，本檔解讀為「不寫入，內容保留在前端」。落差見 D2 |
| `round_ref`、`question_or_task_ref`、`prototype_version_ref` 指向不存在或不屬本專案的物件 | 422 | `reference_not_found` | |
| 請求以 `module:*` 身分送出 | 403 | `permission_denied` | A8 |
| 同 `idempotency_key` 同內容重複送出 | 200 | — | 回傳既有版本，不建立第二份（NFR-02）；建立操作的判重鍵未定，見 D5 |
| 同鍵不同內容 | 409 | `version_conflict` | 不覆寫 |

### 3.2 查證據

`GET /api/v1/projects/{project_id}/evidence/{evidence_id}`（單筆）
`GET /api/v1/projects/{project_id}/evidence`（清單）

* **對應**：FR-TRIA-01~04（回查）、FR-TRIA-10（分開標示）；feature 03「登錄可回查的真人證據」（Then 該證據可回查…）。
* **CORE 操作**：單筆＝[§3.4 `get_object`](./CORE-interface-draft.md)，`include_lineage` 為 true 時回傳走查結果；清單＝[§3.14 `list_by_project`](./CORE-interface-draft.md)（`object_kind=Evidence`）。
* **權限**：專案成員即可（A1）。
* **查詢參數**：單筆 `version`（缺省取最新）、`include_lineage`；清單 `kind`（`human`／`ai`／`onprem` 篩選）、`round_ref`、`limit`、`starting_after`。
* **成功回應**：`200`。清單每筆含 `id`、`version`、`kind`、`content` 摘要、`usable`、四個血緣欄位與 `prototype_version_ref`。`kind` 讓畫面分開標示（FR-TRIA-10）。
* **失敗**：他案或不存在 → 404 `not_found`。

### 3.3 把證據連結到候選問題

`POST /api/v1/projects/{project_id}/issues/{issue_id}/evidence-links`

* **對應**：SRS §3.1 步驟 3；為 FR-TRIA-05、09 的前置。feature 03「對候選問題做判定」（Given 候選問題已有相關真人觀察）。
* **CORE 操作**：[§3.3 `write_object_version`](./CORE-interface-draft.md)，寫入 Issue 的新版本（`evidence_ids` 加入此筆，前版不變，`prev_version` 指向前版）。
* **權限**：專案成員即可（A1）。
* **請求 body**：`{ "evidence_ref": { "id": "…", "version": 1 } }`。
* **規則**：
  1. 證據必須存在於本專案，且 `kind=human`、`usable=true`；否則拒絕（A7）。
  2. 已連結同一證據時重複送出，回傳既有 Issue 版本，不產生新版。
* **成功回應**：`201 Created`，body 為 Issue 新版本（`version` 加 1）。
* **失敗**：

| 情境 | 狀態碼（提議） | CORE `code` |
| --- | --- | --- |
| 非專案成員 | 403 | `permission_denied` |
| `issue_id` 或 `evidence_ref` 不存在、他案 | 404／422 | `not_found`／`reference_not_found` |
| 證據 `kind` 不是 `human`，或 `usable=false` | 422 | `validation_failed`（`param=evidence_ref`） |

### 3.4 查候選問題清單

`GET /api/v1/projects/{project_id}/issues`
`GET /api/v1/projects/{project_id}/issues/{issue_id}`

* **對應**：FR-TRIA-05（狀態顯示）、FR-TRIA-10（分開標示）；feature 03「對候選問題做判定」（Then 問題的狀態顯示…）。
* **CORE 操作**：清單＝[§3.14 `list_by_project`](./CORE-interface-draft.md)；單筆＝[§3.4 `get_object`](./CORE-interface-draft.md)。
* **權限**：專案成員即可（A1）。
* **成功回應**：`200`。每個問題含：`id`、`version`（最新）、`title`、`origin`（來源標示）、`verdict`、`human_evidence_count`（連結的 `kind=human` 證據數）、`ai_observation`（是否為 AI 觀察，由 `origin` 推得）、最新判定的 `reason`、`judged_by`、`judged_at`（有判定時）。
* **計數規則**：`human_evidence_count` 只算 `evidence_ids` 內 `kind=human` 的筆數；AI 軌跡（`trace_step_ids`）不計入（FR-TRIA-10）。
* **狀態**：問題層的 `PENDING`／`JUDGED`／`INSUFFICIENT` 由 `verdict` 推得（`none`／`supported` 或 `refuted`／`insufficient`）；`BLOCKED` 不是持久化狀態，是判定請求被拒的回應（§3.5）。

### 3.5 對候選問題下判定

`POST /api/v1/projects/{project_id}/issues/{issue_id}/judgments`

* **對應**：FR-TRIA-05、06、07、09；feature 03「對候選問題做判定」（三組 Examples 全跑）、「沒有真人觀察不可作真人判定」。
* **CORE 操作**：[§3.3 `write_object_version`](./CORE-interface-draft.md)，物件種類為 Judgment。Judgment 是 TRIA 自己的物件，**不走** CORE `record_decision`（那是 Decision，用於核可與決策）。
* **權限**：專案成員即可（A1）。操作者由介面層解出，寫入 `judged_by`；`judged_at` 由系統寫入，兩者都不接受輸入（FR-TRIA-07）。
* **請求 body**：

```json
{
  "issue_ref": { "id": "…", "version": 2 },
  "verdict": "supported",
  "reason": "…",
  "evidence_ids": [ { "id": "…", "version": 1 } ],
  "idempotency_key": "…"
}
```

* **規則（依序檢查，任一不過即不寫入，不產生任何資料變更）**：
  1. `judged_by` 必須是人（A8）；`module:*` 或系統呼叫 → `permission_denied`。FR-TRIA-07：沒有任何由系統或 AI 自動寫入的判定。
  2. `reason` 去除前後空白後長度 > 0；否則 `validation_failed`（`param=reason`）。FR-TRIA-06。
  3. `evidence_ids` 內每筆都須存在、屬本專案、`kind=human`、`usable=true`，且已連結在該問題上（§3.3）。
  4. `verdict=supported` 時，`evidence_ids` 至少一筆；否則拒絕，回 `human_evidence_required`（見下）。FR-TRIA-09。
  5. `verdict=refuted`／`insufficient` 是否同樣要求至少一筆真人證據：**待決**。SRS §6.2 #2 說 BDD 只覆蓋「支持」；ADR-004 A.4 把 `evidence_ids` 標成「至少一筆真人觀察」，沒有按判定值區分。本檔暫依 SRS：只對 `supported` 強制，其他兩種不強制。落差見 D1。
* **成功回應**：`201 Created`，body 為 Judgment（含 `judged_by`、`judged_at`）。之後 §3.4 讀到該問題 `verdict` 等於送出值，且 `reason` 與送出時一致（FR-TRIA-05、06）。
* **失敗**：

| 情境 | 狀態碼（提議） | CORE `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員 | 403 | `permission_denied` | |
| 問題不存在、他案 | 404 | `not_found` | |
| `reason` 留空、`verdict` 不在列舉內 | 422 | `validation_failed` | SRS §3.3 說這是規劃假設，BDD 無情境，見 §5 |
| 判「支持」但沒有真人證據（只有 AI 觀察，或沒有任何證據） | 409（提議） | `human_evidence_required`（**提議新增**，CORE §4.2 沒有） | 對應 SRS `BLOCKED`；回應 message 為繁體中文「需先連結可回查的真人觀察」；問題 `verdict` 維持原樣，不寫入判定 |
| `evidence_ids` 含 AI 或不可用的證據 | 422 | `validation_failed`（`param=evidence_ids`） | A7 |
| `issue_ref` 不是該問題的最新版 | 409 | `stale_version` | 是否要擋待決，見 D7 |
| 同鍵同內容重複送出 | 200 | — | 回傳既有 Judgment，不建立第二份（NFR-02） |
| 同鍵不同內容 | 409 | `version_conflict` | |

* **新增錯誤碼的理由**：CORE 現有碼沒有「缺真人證據」。借用 `validation_failed` 會讓畫面分不出「欄位格式錯」與「需要先連結證據」（FR-TRIA-09 要的是專屬提示）。提議由 T02 在 CORE §4.2 新增 `human_evidence_required`（類別 `state_error`）；若 T02 不收，PLAN 外的模組各自加碼會違反 CORE 的統一約定。見 D3。

### 3.6 查判定紀錄

`GET /api/v1/projects/{project_id}/issues/{issue_id}/judgments`

* **對應**：FR-TRIA-05、06、07（重新載入後理由仍在，判定人與時間可查）；feature 03「對候選問題做判定」（And 理由被保存）。
* **CORE 操作**：[§3.14 `list_by_project`](./CORE-interface-draft.md)（`object_kind=Judgment`，依 `issue_ref` 篩選）；稽核面另可用 CORE §3.12 `list_audit_records`。
* **權限**：專案成員即可（A1）。
* **成功回應**：`200`，`{ "items": [<Judgment>] }`，新到舊排序。同一問題多次判定時全部保留（寫入即不可變），最新一筆決定 `verdict`。

---

## 4. 與 SRS 的對照（驗收追溯）

| 端點 | FR | BDD Scenario | 切片 |
| --- | --- | --- | --- |
| `POST …/evidence`（§3.1） | FR-TRIA-01、02、03、04 | 登錄可回查的真人證據 | TRIA-1 |
| `GET …/evidence`、`…/evidence/{id}`（§3.2） | FR-TRIA-01~04、10 | 登錄可回查的真人證據（Then 該證據可回查…） | TRIA-1 |
| `POST …/issues/{id}/evidence-links`（§3.3） | FR-TRIA-05、09 的前置 | 對候選問題做判定（Given 已有相關真人觀察） | TRIA-1 |
| `GET …/issues`、`…/issues/{id}`（§3.4） | FR-TRIA-05、10 | 對候選問題做判定（Then 問題的狀態顯示…） | TRIA-1 |
| `POST …/issues/{id}/judgments`（§3.5） | FR-TRIA-05、06、07、09 | 對候選問題做判定；沒有真人觀察不可作真人判定 | TRIA-1（FR-TRIA-09 屬 TRIA-2，見 §5） |
| `GET …/issues/{id}/judgments`（§3.6） | FR-TRIA-05、06、07 | 對候選問題做判定（And 理由被保存） | TRIA-1 |

TRIA-1 DoD 對應：研究員登錄一筆真人觀察（§3.1），開啟時四個血緣欄位逐項可見（§3.2）；連結到「找不到入口」（§3.3）；判定為支持並填理由（§3.5）；問題狀態顯示「支持」，重新載入後理由仍在（§3.4、§3.6）。

**切片歸屬提醒**：SRS 把 FR-TRIA-09（無真人觀察不可判支持）排在 TRIA-2，但 §3.5 的規則 4 在 TRIA-1 就會被觸及（同一個端點）。實作時兩者一起做較自然；請 PM 確認是否把規則 4 提前到 TRIA-1 驗收。

---

## 5. TRIA-2 以後（只列名稱與待決，不展開）

| 切片 | 端點（名稱，暫定） | 對應 FR | 待決點 |
| --- | --- | --- | --- |
| TRIA-2 | 新增人工問題：`POST …/issues`（`origin=human`，附至少一筆真人證據） | FR-TRIA-08；feature 03「新增 AI 未找到的問題」 | 一次請求同時建問題與連結證據，還是兩步；`location`、`steps` 對 `origin=human` 不必填（ADR-004 A.4） |
| TRIA-2 | 整輪進度：`GET …/rounds/{round_id}/triage-summary`，回 `PARTIAL`／`DONE` 與逐項原因 | FR-TRIA-11 | SRS §6.2 #4：判定規則是推論；**Issue 沒有 `round_ref`**，整輪的範圍怎麼定（D8）；`PARTIAL` 是回應狀態，不寫進 CORE 的 `run_status` |
| TRIA-2 | AI／真人分開標示 | FR-TRIA-10 | 已在 §3.2、§3.4 的欄位處理；BDD 無專屬情境（SRS §6.2 #5） |
| 邊界 | 缺必填欄位、理由留空、清單為空的行為 | FR-TRIA-06、SRS §3.3 | BDD 無情境，需補（SRS §6.2 #5，不在本任務範圍） |
| 撤回 | 證據撤回後，引用它的判定標「待複核」 | CORE §3.11 | 屬 CORE，TRIA 只消費 `review_flag`；撤回政策 Q-005 待確認 |

---

## 6. 待確認與差異

| # | 差異或問題 | 影響 | 建議處理者 |
| --- | --- | --- | --- |
| D1 | **`evidence_ids` 與 `Evidence.kind`**：PM 要求 `evidence_ids` 只指真人證據，AI 軌跡放 `trace_step_ids`。但 ADR-004 A.4 的 `Evidence.kind` 仍有 `ai`、`onprem`，Issue 的 `evidence_ids` 註記是「只指 Evidence 物件」（沒限 `kind`），Judgment 的 `evidence_ids` 又標「至少一筆真人觀察」，不分判定值。是否把 `evidence_ids` 的型別收窄成 `list<ref<Evidence(kind=human)>>`，或 `ai`、`onprem` 證據改另一欄，需明定；以及 `onprem` 地端分析結果算不算真人證據（我暫不算） | §3.3、§3.5 規則 3、4、5 | 架構師（ADR-004） |
| D2 | 缺必填欄位的證據：SRS 說「不視為可用證據、已填內容保留」，ADR 有 `usable` 欄位（暗示可存不可用的證據）。本檔解讀為「不寫入，回 422」，沒有存成 `usable=false` | §3.1 | PM、SA |
| D3 | CORE §4.2 沒有「缺真人證據」的錯誤碼。提議新增 `human_evidence_required` | §3.5 | T02（CORE） |
| D4 | Issue 的 `verdict` 在 ADR-004 標「衍生自 Judgment」。是讀取時推得，還是寫 Judgment 時另寫一版 Issue。後者會讓每次判定產生 Issue 新版，並影響 `issue_ref` 的版本比對。本檔 §3.4 當讀取時推得 | §2.2、§3.4、§3.5 | 架構師 |
| D5 | 建立證據與判定的重複送出沒有天然判重鍵（同 PLAN 草案 D2）：CORE §3.3.0 規定建立時 `id` 由系統產生，`idempotency_key` 是選填，CORE 沒說建立操作用它判重 | §3.1、§3.5 | T02（CORE） |
| D6 | Round 歸 CORE（已決定），但 CORE 草案只有預留說明，沒有「建立輪次」「查輪次」操作與欄位。TRIA-1 的 `round_ref` 需要實際可參照的輪次，測試也要先建輪次 | §3.1 的測試前置 | T02（CORE） |
| D7 | 對舊版 Issue 下判定是否要擋（`stale_version`）：CORE §3.6 只對 Decision 寫了舊版阻擋；Judgment 沒寫。§3.3 連結證據會產生 Issue 新版，若畫面持有舊版就會碰到 | §3.5 | 架構師、SA |
| D8 | Issue 沒有 `round_ref`，「整輪」的候選問題範圍沒定（SRS §1.4 說「本輪所有候選問題」）。TRIA-1 不受影響，TRIA-2 的整輪進度會卡 | §5 | 架構師（ADR-004 A.4） |
| D9 | `question_or_task_ref` 在 ADR-004 A.4 型別只寫 `ref`，沒說指向哪種物件（Issue？PLAN 的 `core_tasks`？KICK 的 `method`？） | §3.1 的 `reference_not_found` 驗證 | 架構師 |
| D10 | 候選問題清單由誰產出（PLAN、PREC 或兩者）仍待決（SRS §6.2 #1）。TRIA-1 測試需要種子問題，要有寫入 `origin=ai_observation` 的測資來源 | TRIA-1 開工前 | PM、UX |
| D11 | CORE 草案不定 URL、HTTP 動詞、狀態碼；本檔的路徑與 403／404／409／422 是 TRIA 的提議，ADR-009 定案後可能整批改。`ref` 的 JSON 形狀（物件或 `id@version`）CORE 也未定，本檔暫用物件 | 全部端點 | ADR-009、T02 |
| D12 | 分頁與排序：清單端點沿用 CORE §3.14 的游標分頁；單案約 20 筆（NFR-03，暫定），是否需要分頁待確認 | §3.2、§3.4 | PM |
