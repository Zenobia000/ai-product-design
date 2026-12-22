# TRIA 真人證據判定端點草案（TRIA-1）

> **版本:** v0.2 草稿 | **任務:** T16、T27 | **語域:** L3（工程）
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) 的 A.1（共同信封）與 A.4（Evidence、Issue、Judgment）。本版依分支 `docs/project-structure-and-adr-009` 的 fa74ebc 校對（本分支的 ADR-004 還是舊版）；架構師還會補一個 commit 修正證據規則，以最終版為準。仍為提議中。本檔不另定欄位名。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)。版本寫入、判重鍵（§3.0）、錯誤格式、Repository 介面引用它，本檔不重寫。
> * 需求：[02-TRIA SRS](../18_srs/02-TRIA-human-evidence-triage.md)、[feature 03](../03_bdd/features/03-human-evidence-triage.feature)。格式比照 [PLAN-api-draft](./PLAN-api-draft.md)。
>
> **狀態**：欄位與規則依 ADR-004 與 CORE 草案；路徑與狀態碼是 TRIA 的提議（CORE 不定 URL、HTTP 動詞與狀態碼）。後端棧 FastAPI＋Pydantic 已定（ADR-009，使用者已核准），但狀態碼仍待實作時定案。
>
> **範圍**：TRIA-1（FR-TRIA-01~07，含提前的 FR-TRIA-09）完整展開；TRIA-2 只列名稱與待決（§5）。TRIA-3（外部匯入）延後，不列。

---

## 1. 前提與暫定假設

| # | 假設 | 狀態 |
| --- | --- | --- |
| A1 | **demo 不分角色**：同專案成員都能讀寫；他案帳號一律拒絕 | 已決定（使用者，2026-12-21）；已寫入 CORE §2.1 |
| A2 | 每個請求由介面層解出使用者與 `project_id`；不接受 payload 自填操作者或角色（CORE §1、§2.1） | 引用 CORE |
| A3 | 共同信封欄位（`id`、`version`、`prev_version`、`schema_version`、`project_id`、`created_by`、`created_at`、`sensitivity`、`review_flag`）由 CORE 提供（ADR-004 A.1、CORE §1.1） | 引用 CORE |
| A4 | 版本寫入走 CORE §3.3 `write_object_version` 與 §3.4 `get_object`；寫入即不可變；每次儲存都產生新版 | 已決定（使用者，2026-12-21） |
| A5 | 錯誤格式與錯誤碼用 CORE §4。TRIA 需要一個 CORE 沒有的錯誤碼，見 §3.5 與 D3 | 引用 CORE；新增碼為提議 |
| A6 | 專案、輪次（Round）、原型版本的建立都歸 CORE（§3.13 `create_round`） | 已決定（使用者，2026-12-21） |
| A7 | **`evidence_ids` 只指向 `kind=human_observation` 的證據**。AI 預檢的操作軌跡放 `Issue.trace_step_ids`，不放 `evidence_ids` | 已決定（ADR-004 A.4） |
| A8 | 判定與證據寫入只接受人為操作者；`created_by` 是 `module:*` 的請求一律拒絕（FR-TRIA-07、CORE §2.1） | 引用 CORE |
| A9 | 跨專案讀取回 `not_found`，與「不存在」回應相同（CORE §4.1，CORE §6 #8） | 暫定，與 CORE 一致 |
| A10 | 建立新物件（證據、判定、人工問題）用請求標頭 `Idempotency-Key`（UUID，前端每次送出表單產生一個）；改既有物件（Issue 新版）在 body 帶 `expected_prev_version`，前版不是最新就回 `stale_version` | 引用 CORE §3.0（ADR-004 規則 6，仍為提議中） |
| A11 | 欄位一律用 `task_type`（若 TRIA 之後有任務層操作）；本檔 TRIA-1 沒有 run，不用到 | 已決定（架構師） |

路徑前綴：`/api/v1/projects/{project_id}`。TRIA 端點在架構 §4.4 目前不存在，屬缺口。

**型別化模型（OpenAPI）**：請求與回應都是 Pydantic 模型，前端用 openapi-typescript 產生型別。請求：`EvidenceInput`、`EvidenceLink`、`JudgmentInput`（都 `extra=forbid`，多給系統欄位會回 422）；回應：`Evidence`、`EvidenceOut`（附 `lineage`）、`Issue`、`IssueOut`（附讀取時推算的 `verdict`、`human_evidence_count`、`latest_judgment`）、`Judgment`，清單用 `EvidenceList`、`IssueList`、`JudgmentList`。建立類端點新建回 201，重複送出命中回 200（OpenAPI 兩個狀態碼都有宣告）。請求格式錯（型別、多餘欄位、缺必填）在進 service 前就擋下，回統一錯誤格式，`param` 是欄位名。

---

## 2. 物件形狀

共同信封欄位見 [CORE §1.1](./CORE-interface-draft.md)，本節不重列。

### 2.1 Evidence（只列 TRIA-1 會寫的部分）

欄位依 ADR-004 A.4。`kind` 的值只有 `human_observation`、`ai_observation`、`market`、`competitor`；「地端」不是類型，記在 `analysis_mode`。TRIA 端點只建立 `kind=human_observation` 的證據；`ai_observation` 由 PREC 寫入，`market`、`competitor` 由 KICK 寫入，地端分析結果由 ONPR 以 `analysis_mode=onprem` 標示，都不經 TRIA 端點。

| 欄位 | 業務意義 | 型別 | 必填 | 對應 FR |
| --- | --- | --- | --- | --- |
| `kind` | 真人觀察 | 固定為 `human_observation`，不接受輸入 | 系統設定 | FR-TRIA-10 |
| `content` | 觀察內容（demo 只收去識別化文字） | text | 是 | FR-TRIA-01 |
| `question_or_task_ref` | 對應研究問題或任務 | ref&lt;TestPlan&gt;（demo 限定為測試計畫，D9 已決；0→1 的 KickoffSetup 進契約後再放寬，TODO(KICK)） | 是 | FR-TRIA-01 |
| `round_ref` | 測試或訪談輪次 | ref&lt;Round&gt; | 是 | FR-TRIA-01 |
| `consent_scope` | 同意／授權範圍 | text | 是（無則填「無此項」） | FR-TRIA-02 |
| `reviewer_id` | 審核人 | id | 是（無則填「無此項」） | FR-TRIA-03 |
| `prototype_version_ref` | 對應產品版本 | ref&lt;PrototypeVersion&gt; | 條件：有版本時必填 | FR-TRIA-04 |
| `privacy_status` | 去識別化狀態 | enum{`raw`, `sanitized`} | 是；demo 匯入逐字稿預設 `sanitized`（demo 只用去識別化種子資料）。**預設值待確認**（ADR-004 A.9 #9） | ADR-008 |
| `source_uri` | 原始材料參照 | text | 否 | — |
| `usable` | 是否可用 | bool，由系統推得，不接受輸入 | 系統設定 | FR-CORE-03 |
| `retracted` | 已撤回 | bool，預設 false，不由 TRIA 寫入 | — | CORE §3.11 |

`analysis_mode`、`analysis_source` 只在證據由模型產出或人工研判取代模型時必填；真人觀察不填。

**`usable` 規則**：`question_or_task_ref`、`round_ref`、`consent_scope`、`reviewer_id` 四項皆有值，才可為 true（有產品版本時 `prototype_version_ref` 也要有值；沒有版本不影響）。`privacy_status` 為 `raw` 的證據是否可用，待確認（ADR-008 規則）。

### 2.2 Issue（候選問題）

TRIA-1 不建立 AI 觀察問題（那是 PREC），只更新 `evidence_ids`，並讀取判定結果與來源標示。TRIA-2 才新增人工問題。

| 欄位 | 用途 | 備註 |
| --- | --- | --- |
| `title`、`origin` | 清單顯示與來源標示。`origin` 只用 `human`、`ai_observation` 兩值：`human` 顯示「真人發現」，`ai_observation` 顯示「AI 觀察」 | FR-TRIA-08、10 |
| `round_ref` | 問題被觀察到的輪次 | `origin=human` 時必填；AI 觀察改以 `prototype_version_ref`＋`run_id` 定位（ADR-004 A.4）。整輪進度（TRIA-2）用它歸輪 |
| `evidence_ids` | 連結的真人證據（A7） | 只指 `kind=human_observation` 的 Evidence |
| `trace_step_ids` | AI 操作軌跡 | TRIA 只讀，不寫 |
| （`verdict`） | **不儲存**：讀取時取該 Issue 最新一筆 Judgment 的 `verdict`，沒有判定為 `none` | ADR-004 A.4（架構師 D4）。判定**不產生**新的 Issue 版本 |

### 2.3 Judgment（研究員判定）

| 欄位 | 業務意義 | 型別 | 必填 | 對應 FR |
| --- | --- | --- | --- | --- |
| `issue_ref` | 判定對象問題與版本 | ref&lt;Issue&gt; | 請求可省略（省略時取該問題最新版）；有給時 `id` 必須等於路徑的問題 | FR-TRIA-05 |
| `verdict` | 支持／反駁／證據不足 | enum{`supported`, `refuted`, `insufficient`} | 是 | FR-TRIA-05 |
| `reason` | 理由，不得為空（空＝去除前後空白後長度為 0） | text | 是 | FR-TRIA-06 |
| `evidence_ids` | 判定依據的證據；有填時每筆都必須是 `human_observation` | list&lt;ref&lt;Evidence&gt;&gt; | `verdict=supported` 時至少一筆；`refuted`、`insufficient` 可為空（使用者決定，2026-12-21） | FR-TRIA-05、09 |
| 判定人與時間 | 就是 `created_by`／`created_at`，由介面層寫入，必為人，不另存、回應也不另列 `judged_*`（ADR-004 A.4，架構師 T43 確認）；兩者都不接受輸入 | id、ts | 系統設定 | FR-TRIA-07 |

---

## 3. 端點（TRIA-1）

### 3.1 登錄真人證據

`POST /api/v1/projects/{project_id}/evidence`

* **對應**：FR-TRIA-01、02、03、04；feature 03「登錄可回查的真人證據」。
* **CORE 操作**：[§3.3 `write_object_version`](./CORE-interface-draft.md)（`id` 缺省＝新建，建立層判重，A10）。
* **權限**：專案成員即可（A1）。
* **請求標頭**：`Idempotency-Key`（UUID，必帶，A10；PM 決定建立 v1 一律必須帶鍵，沒帶回 422 `validation_failed`、`param=["Idempotency-Key"]`）。檢查在 core 的 `ObjectService.create_v1`，TRIA 不另寫（T40 已對齊，已決）。
* **請求 body**：

```json
{
  "content": "…",
  "question_or_task_ref": { "id": "…", "version": 1 },
  "round_ref": { "id": "…", "version": 1 },
  "consent_scope": "…",
  "reviewer_id": "…",
  "prototype_version_ref": { "id": "…", "version": 1 },
  "privacy_status": "sanitized",
  "source_uri": "…"
}
```

`kind`、`usable`、`retracted`、共同信封的 `id`／`version`／`created_by`／`created_at` 由系統設定，不接受輸入。`prototype_version_ref` 可省略（無版本時不被擋，FR-TRIA-04）。`privacy_status` 缺省時取預設 `sanitized`（待確認）。`sensitivity` 缺省為 `unknown`（CORE §1.1）。

* **成功回應**：`201 Created`，body 為共同信封加 §2.1 欄位。示範：四個必要欄位皆有值時 `usable=true`，且回應的 `question_or_task_ref`、`round_ref`、`consent_scope`、`reviewer_id` 與輸入一致；有 `prototype_version_ref` 時回應的值等於所選版本。
* **失敗**：

| 情境 | 狀態碼（提議） | CORE `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員 | 404 | `not_found` | 與「專案不存在」回應相同（A9）；不產生資料；成功次數須為 0（NFR-01）。先驗成員，再驗欄位 |
| 專案不存在，或他案 | 404 | `not_found` | A9 |
| 缺 `content`、`question_or_task_ref`、`round_ref`、`consent_scope`、`reviewer_id` 任一項 | 422 | `validation_failed` | `param` 列出**全部**缺項；不寫入。SRS §3.3 說「不視為可用證據、已填內容保留」，本檔解讀為「不寫入，內容保留在前端」。落差見 D2 |
| `round_ref`、`question_or_task_ref`、`prototype_version_ref` 指向不存在或不屬本專案的物件 | 422 | `reference_not_found` | |
| 請求以 `module:*` 身分送出（且是專案成員） | 403 | `permission_denied` | A8 |
| 同 `Idempotency-Key` 同內容重複送出 | 200 | — | 回傳既有物件，不建立第二份（CORE §3.0 建立層；NFR-02） |
| 同 `Idempotency-Key` 不同內容 | 409 | `version_conflict` | 不覆寫 |

### 3.2 查證據

`GET /api/v1/projects/{project_id}/evidence/{evidence_id}`（單筆）
`GET /api/v1/projects/{project_id}/evidence`（清單）

* **對應**：FR-TRIA-01~04（回查）、FR-TRIA-10（分開標示）；feature 03「登錄可回查的真人證據」（Then 該證據可回查…）。
* **CORE 操作**：單筆＝[§3.4 `get_object`](./CORE-interface-draft.md)，`include_lineage` 為 true 時回傳走查結果；清單＝[§3.14 `list_by_project`](./CORE-interface-draft.md)（`object_kind=Evidence`，回各物件最新版）。
* **權限**：專案成員即可（A1）。
* **查詢參數**：單筆 `version`（缺省取最新）、`include_lineage`；清單 `kind`（`human_observation`／`ai_observation`／`market`／`competitor` 篩選）、`round_id`（證據所屬輪次的 ID，不是 Ref 物件）。游標分頁（`limit`／`starting_after`）**demo 不實作**，清單一次回全部（單案約 20 筆，NFR-03 暫定）。
* **成功回應**：`200`。清單每筆含 `id`、`version`、`kind`、`content` 摘要、`usable`、`privacy_status`、四個血緣欄位與 `prototype_version_ref`。`kind` 讓畫面分開標示（FR-TRIA-10）。
* **失敗**：他案或不存在 → 404 `not_found`。

### 3.3 把證據連結到候選問題

`POST /api/v1/projects/{project_id}/issues/{issue_id}/evidence-links`

* **對應**：SRS §3.1 步驟 3；為 FR-TRIA-05、09 的前置。feature 03「對候選問題做判定」（Given 候選問題已有相關真人觀察）。
* **CORE 操作**：[§3.3 `write_object_version`](./CORE-interface-draft.md)，寫入 Issue 的新版本（`evidence_ids` 加入此筆，前版不變，`prev_version` 指向前版）。這是「改既有物件」，走寫入層（A10）。
* **權限**：專案成員即可（A1）。
* **請求 body**：

```json
{
  "evidence_ref": { "id": "…", "version": 1 },
  "expected_prev_version": 2
}
```

* **規則**：
  1. 證據必須存在於本專案，且 `kind=human_observation`、`usable=true`；否則拒絕（A7）。
  2. `expected_prev_version` 必須等於該問題目前的最新版；否則 `stale_version`，不寫入（兩人同時連結不互蓋）。
  3. 已連結同一證據時重複送出，回傳既有 Issue 版本，不產生新版。
* **成功回應**：`201 Created`，body 為 Issue 新版本（`version` 加 1，`prev_version` 為舊版）。
* **失敗**：

| 情境 | 狀態碼（提議） | CORE `code` |
| --- | --- | --- |
| 非專案成員 | 404 | `not_found` |
| `issue_id` 或 `evidence_ref` 不存在、他案 | 404／422 | `not_found`／`reference_not_found` |
| 證據 `kind` 不是 `human_observation`，或 `usable=false` | 422 | `validation_failed`（`param=evidence_ref`） |
| `expected_prev_version` 不是最新版 | 409 | `stale_version` |

### 3.4 查候選問題清單

`GET /api/v1/projects/{project_id}/issues`
`GET /api/v1/projects/{project_id}/issues/{issue_id}`

* **對應**：FR-TRIA-05（狀態顯示）、FR-TRIA-10（分開標示）；feature 03「對候選問題做判定」（Then 問題的狀態顯示…）。
* **CORE 操作**：清單＝[§3.14 `list_by_project`](./CORE-interface-draft.md)；單筆＝[§3.4 `get_object`](./CORE-interface-draft.md)。
* **權限**：專案成員即可（A1）。
* **成功回應**：`200`。每個問題含：`id`、`version`（最新）、`title`、`origin`（來源標示）、`round_ref`（`origin=human` 時）、`verdict`、`human_evidence_count`（連結的可用真人證據數：`kind` ∈ {`human_observation`, `survey_response`}，ADR-004 A.12 第 19.1 點）、`latest_judgment`（最新一筆判定，有判定時；判定人與時間是其 `created_by`、`created_at`）。
* **`verdict` 是讀取時推得**：取該問題最新一筆 Judgment 的 `verdict`，沒有則為 `none`（A4 之外的 ADR-004 A.4 規則，架構師 D4）。判定不產生新的 Issue 版本。
* **計數規則**：`human_evidence_count` 只算 `evidence_ids` 內通過「可用證據」共用函式者（`kind` ∈ {`human_observation`, `survey_response`}、`usable=true`、未撤回；使用者 2026-12-21 修訂）的筆數；`public_post` 與 AI 觀察不計；AI 軌跡（`trace_step_ids`）不計入（FR-TRIA-10）。
* **狀態**：問題層的 `PENDING`／`JUDGED`／`INSUFFICIENT` 由推得的 `verdict` 對應（`none`／`supported` 或 `refuted`／`insufficient`）；`BLOCKED` 不是持久化狀態，是判定請求被拒的回應（§3.5）。

### 3.5 對候選問題下判定

`POST /api/v1/projects/{project_id}/issues/{issue_id}/judgments`

* **對應**：FR-TRIA-05、06、07、09（**FR-TRIA-09 依 PM 決定提前到 TRIA-1 驗收**）；feature 03「對候選問題做判定」（三組 Examples 全跑）、「沒有真人觀察不可作真人判定」。
* **CORE 操作**：[§3.3 `write_object_version`](./CORE-interface-draft.md)，物件種類為 Judgment，是新建（建立層判重，A10）。Judgment 是 TRIA 自己的物件，**不走** CORE `record_decision`（那是 Decision）。**不寫 Issue 新版本**（verdict 不儲存，§2.2）。
* **權限**：專案成員即可（A1）。操作者由介面層解出，寫入 `created_by`（即判定人）；`created_at`（即判定時間）由系統寫入，兩者都不接受輸入（FR-TRIA-07）。
* **請求標頭**：`Idempotency-Key`（UUID，必帶，A10）。
* **請求 body**：

```json
{
  "issue_ref": { "id": "…", "version": 2 },
  "verdict": "supported",
  "reason": "…",
  "evidence_ids": [ { "id": "…", "version": 1 } ]
}
```

* **規則（依序檢查，任一不過即不寫入，不產生任何資料變更）**：
  1. 判定人（`created_by`）必須是人（A8）；`module:*` 或系統呼叫 → `permission_denied`。FR-TRIA-07：沒有任何由系統或 AI 自動寫入的判定。
  2. `reason` 去除前後空白後長度 > 0；否則 `validation_failed`（`param=reason`）。FR-TRIA-06。
  3. `evidence_ids` 有填時，每筆都須存在、屬本專案、`kind=human_observation`、`usable=true`，且已連結在該問題上（§3.3，以該問題最新版為準，暫定）。
  4. `verdict=supported` 時，`evidence_ids` 至少一筆；否則拒絕，回 `human_evidence_required`（見下）。FR-TRIA-09。
  5. `verdict=refuted`／`insufficient`：`evidence_ids` 可為空（使用者決定，2026-12-21）。有填時仍須通過規則 3。
* **成功回應**：`201 Created`，body 為 Judgment（判定人與時間是 `created_by`、`created_at`）。之後 §3.4 讀到該問題 `verdict` 等於送出值，且 `reason` 與送出時一致（FR-TRIA-05、06）。
* **失敗**：

| 情境 | 狀態碼（提議） | CORE `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員 | 404 | `not_found` | 與專案不存在回應相同 |
| 問題不存在、他案 | 404 | `not_found` | |
| `reason` 留空、`verdict` 不在列舉內 | 422 | `validation_failed` | SRS §3.3 說這是規劃假設，BDD 無情境，見 §5 |
| 判「支持」但 `evidence_ids` 為空（只有 AI 觀察，或沒有任何證據） | 409（提議） | `human_evidence_required`（**提議新增**，CORE §4.2 沒有） | 對應 SRS `BLOCKED`；回應 message 為繁體中文「需先連結可回查的真人觀察」；問題 `verdict` 維持原樣，不寫入判定 |
| `evidence_ids` 含非 `human_observation`、不可用、已撤回、或沒有連結在該問題上的證據 | 422 | `validation_failed`（`param=evidence_ids`） | A7。證據不存在或不是證據：422 `reference_not_found` |
| `issue_ref` 與路徑的問題不是同一個 | 422 | `validation_failed`（`param=issue_ref`） | `issue_ref` 不是最新版時**不擋**：判定不產生 Issue 版本，記錄判定當時所見的版本（D7 暫定做法，待架構師確認） |
| 同 `Idempotency-Key` 同內容重複送出 | 200 | — | 回傳既有 Judgment，不建立第二份（NFR-02） |
| 同 `Idempotency-Key` 不同內容 | 409 | `version_conflict` | |

* **新增錯誤碼的理由**：CORE 現有碼沒有「缺真人證據」。借用 `validation_failed` 會讓畫面分不出「欄位格式錯」與「需要先連結證據」（FR-TRIA-09 要的是專屬提示）。提議由 CORE 在 §4.2 新增 `human_evidence_required`（類別 `state_error`）。見 D3。

### 3.6 查判定紀錄

`GET /api/v1/projects/{project_id}/issues/{issue_id}/judgments`

* **對應**：FR-TRIA-05、06、07（重新載入後理由仍在，判定人與時間可查）；feature 03「對候選問題做判定」（And 理由被保存）。
* **CORE 操作**：[§3.14 `list_by_project`](./CORE-interface-draft.md)（`object_kind=Judgment`，依 `issue_ref` 篩選）；稽核面另可用 CORE §3.12 `list_audit_records`。
* **權限**：專案成員即可（A1）。
* **成功回應**：`200`，`{ "items": [<Judgment>] }`，新到舊排序。同一問題多次判定時全部保留（寫入即不可變），最新一筆決定 §3.4 的 `verdict`。

---

### 3.7 模組呼叫入口：以研究員名義登錄人工研判（ONPR 用，不是 HTTP 端點）

> 依據：架構師 T81（`Evidence.derived_from`、通用 `POST /decisions` 唯讀）與 [ONPR 草案](./ONPR-api-draft.md) §3.5、D3。**程式期實作**；文件規劃期不動 `backend/`。

ONPR 的「人工研判」與「研究員採用地端分析結果」最後都是一筆 `kind=human_observation` 的證據。為避免 ONPR 依賴 TRIA（模組互相獨立），做法分兩層：

* **規則放 core**：`is_usable`（四項血緣欄位皆有值才可用，見 §2.1）搬到 `core/contracts`（比照 `core/contracts/plan.py` 的 `missing_plan_fields`）。TRIA 與 ONPR 都用同一個函式，**不新增 `onpr→tria` 的 import 邊**。程式期實作。
* **登錄走 service 層**：TRIA 的證據登錄方法多開一組**只有程式呼叫端能給**的參數：`analysis_mode`（人工研判為 `manual`）、`analysis_source`（`{資料ID}#{段落號}`）、`derived_from`（`list<ref<Evidence>>`：原始資料與被採用的 AI 結果的 Ref；撤回沿它往上找，CORE-4）。`analysis_mode`、`analysis_source`、`derived_from` 在契約中都是**系統欄位**（走 `computed=`，公開 API 不收），不是一般欄位。
  * **HTTP 的 §3.1 端點不收這三個欄位**，多給回 `422 validation_failed`（`extra=forbid`），所以使用者不能在一般登錄時自填來源標記。
  * 登錄人＝**研究員本人**（`created_by`＝操作者，不是 `module:onpr`）；`kind`、`usable`（走 `computed=`）一樣由系統決定，ONPR 傳不進。
  * 其餘檢查與 §3.1 相同：四項血緣欄位缺一回 422、參照須屬本專案。
* **防止重複採用**：建立層判重鍵＝（**來源證據版本**、段落號、研究員）。同一研究員對同一來源版本的同一段重複採用（來源有新版則是新的一筆），不論 `Idempotency-Key` 是否相同，回既有那筆（`200`，不新增）；不同研究員各自一筆。
* **對 TRIA 其他部分的影響**：Issue、Judgment 只收通過「可用證據」共用函式者（`kind` ∈ {`human_observation`, `survey_response`}、`usable=true`、未撤回，A.12 第 19.1 點，1→100 也適用），AI 觀察（`usable=false`）與 `public_post` 進不去；§3.2 清單的 `kind` 篩選與回應已含 `analysis_mode`、`analysis_source`，ONPR 的 AI 結果會出現在 `kind=ai_observation` 的清單，標「AI 觀察・待研究員判讀」。

## 4. 與 SRS 的對照（驗收追溯）

| 端點 | FR | BDD Scenario | 切片 |
| --- | --- | --- | --- |
| `POST …/evidence`（§3.1） | FR-TRIA-01、02、03、04 | 登錄可回查的真人證據 | TRIA-1 |
| `GET …/evidence`、`…/evidence/{id}`（§3.2） | FR-TRIA-01~04、10 | 登錄可回查的真人證據（Then 該證據可回查…） | TRIA-1 |
| `POST …/issues/{id}/evidence-links`（§3.3） | FR-TRIA-05、09 的前置 | 對候選問題做判定（Given 已有相關真人觀察） | TRIA-1 |
| `GET …/issues`、`…/issues/{id}`（§3.4） | FR-TRIA-05、10 | 對候選問題做判定（Then 問題的狀態顯示…） | TRIA-1 |
| `POST …/issues/{id}/judgments`（§3.5） | FR-TRIA-05、06、07、09 | 對候選問題做判定；沒有真人觀察不可作真人判定 | TRIA-1（FR-TRIA-09 依 PM 決定提前） |
| `GET …/issues/{id}/judgments`（§3.6） | FR-TRIA-05、06、07 | 對候選問題做判定（And 理由被保存） | TRIA-1 |

TRIA-1 DoD 對應：研究員登錄一筆真人觀察（§3.1），開啟時四個血緣欄位逐項可見（§3.2）；連結到「找不到入口」（§3.3）；判定為支持並填理由（§3.5）；問題狀態顯示「支持」，重新載入後理由仍在（§3.4、§3.6）。

**種子資料**：TRIA-1 的候選問題用種子資料，沿用 BDD 的三個範例（找不到入口、文案誤解、流程過長），與 UIUX T15 原型對齊（PM 決定，2026-12-21）。種子檔 `backend/seed/one_to_hundred/tria-candidate-issues.json`，載入函式 `modules/tria/seed.py::seed_candidate_issues`（以 `seed_key` 當建立層冪等鍵，重複載入不會多建；問題 `origin=ai_observation`，視同 PREC 預檢產生，由 `module:prec` 寫入）。尚未接進 `main.py` 的 `seed_demo`（共用檔，且它目前只建 `zero_to_one` 專案），由 PM 決定接線時機。

---

## 5. TRIA-2 以後（只列名稱與待決，不展開）

| 切片 | 端點（名稱，暫定） | 對應 FR | 待決點 |
| --- | --- | --- | --- |
| TRIA-2 | 新增人工問題：`POST …/issues`（`origin=human`，`round_ref` 必填，附至少一筆真人證據；建立層判重，帶 `Idempotency-Key`） | FR-TRIA-08；feature 03「新增 AI 未找到的問題」 | 一次請求同時建問題與連結證據，還是兩步；`location`、`steps` 對 `origin=human` 不必填（ADR-004 A.4） |
| TRIA-2 | 整輪進度：`GET …/rounds/{round_id}/triage-summary`，回 `PARTIAL`／`DONE` 與逐項原因 | FR-TRIA-11 | SRS §6.2 #4：判定規則是推論。`round_ref` 已加到 Issue（D8 已決），`origin=human` 的問題可歸輪；AI 觀察問題以 `prototype_version_ref`＋`run_id` 定位，怎麼歸到某輪待確認。`PARTIAL` 是回應狀態，不寫進 CORE 的 `run_status` |
| TRIA-2 | AI／真人分開標示 | FR-TRIA-10 | 已在 §3.2、§3.4 的欄位處理；BDD 無專屬情境（SRS §6.2 #5） |
| 邊界 | 缺必填欄位、理由留空、清單為空的行為 | FR-TRIA-06、SRS §3.3 | BDD 無情境，需補（SRS §6.2 #5，不在本任務範圍） |
| 撤回 | 證據撤回後，引用它的判定標「待複核」 | CORE §3.11 | 屬 CORE，TRIA 只消費 `review_flag`；撤回政策 Q-005 待確認 |

---

## 6. 待確認與差異

已結案的項目保留原編號，標「已決」並註明出處；未結案的標「待決」。

| # | 狀態 | 差異或問題 | 出處或處理者 |
| --- | --- | --- | --- |
| D1 | 已決 | `evidence_ids` 只指真人證據：`Evidence.kind` 列舉改為 `human_observation`／`ai_observation`／`market`／`competitor`，「地端」記在 `analysis_mode`；Issue 與 Judgment 的 `evidence_ids` 限 `human_observation` | ADR-004 附錄 A.4（fa74ebc）；架構師還會補一個 commit，以最終版為準 |
| D2 | 待決 | 缺必填欄位的證據：SRS 說「不視為可用證據、已填內容保留」，ADR 有 `usable` 欄位（暗示可存不可用的證據）。本檔解讀為「不寫入，回 422」，沒有存成 `usable=false` | PM、SA |
| D3 | 暫定 | CORE §4.2 沒有「缺真人證據」的錯誤碼。目前實作放在 `modules/tria/errors.py::HumanEvidenceRequired`（code=`human_evidence_required`，409，類別 `state_error`）；CORE 想收進去再搬 | CORE（工程開發1） |
| D4 | 已決 | `Issue.verdict` 不儲存，讀取時取最新一筆 Judgment 推算；判定不產生新的 Issue 版本 | ADR-004 附錄 A.4（架構師 D4，fa74ebc） |
| D5 | 已決 | 建立證據、判定、人工問題的重複送出：建立層判重鍵，請求標頭 `Idempotency-Key`；唯一性＝`project_id`＋物件種類＋鍵。仍待確認：鍵的保留期限、未帶鍵的行為 | ADR-004 規則 6、CORE §3.0 |
| D6 | 已決 | Round 歸 CORE，操作 `create_round`；查輪次用 `get_object`，列輪次用 `list_by_project`（`object_kind=Round`） | CORE §3.13 |
| D7 | 已決 | 判定不產生 Issue 版本後，`issue_ref` 是否仍要求為最新版（`stale_version`）。§3.3 連結證據會產生 Issue 新版，畫面持有舊版時，規則 3「已連結在該問題上」以最新版為準，與舊版 `issue_ref` 可能不一致 | 架構師 T43 確認：判定不產生 Issue 版本，不要求 `issue_ref` 是最新版；「是否已連結」以最新版 Issue 檢查 |
| D8 | 已決 | `Issue` 加 `round_ref`，`origin=human` 時必填；AI 觀察以 `prototype_version_ref`＋`run_id` 定位。AI 觀察問題怎麼歸輪仍待確認（§5） | ADR-004 附錄 A.4（fa74ebc） |
| D9 | 已決 | `question_or_task_ref` 在 demo 限定指向 TestPlan（1→100，研究問題與核心任務都在計畫裡）；KickoffSetup 進契約後放寬為 TestPlan 或 KickoffSetup。service 用 `resolve_as(…, TestPlan)` 檢查，指向其他種類回 422 `reference_not_found` | 架構師 T43 決定（ADR-004 A.4 會補） |
| D10 | 已決 | 候選問題清單 TRIA-1 用種子資料，沿用 BDD 三個範例；清單長期由誰產出（PLAN／PREC）仍待決（SRS §6.2 #1） | PM（2026-12-21） |
| D11 | 待決 | 路徑與 403／404／409／422 是 TRIA 的提議，CORE 草案不定 URL、HTTP 動詞與狀態碼。後端棧已定（ADR-009），但狀態碼與路徑仍待實作時定案 | 工程開發1、工程開發2 |
| D12 | 待決 | 分頁與排序：清單端點沿用 CORE §3.14 的游標分頁；單案約 20 筆（NFR-03，暫定），是否需要分頁待確認 | PM |
| D13 | 待決 | `privacy_status` 預設 `sanitized`（demo 匯入）與 `raw` 證據是否可用，待確認 | ADR-004 A.9 #9、ADR-008 |
