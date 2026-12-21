# KICK 0→1 端點草案（KICK-1）

> **版本:** v0.1 草稿 | **任務:** T12 | **語域:** L3（工程）
>
> **狀態說明**：本檔所有端點、欄位與錯誤碼皆為**暫定**。依據是 [01-KICK SRS](../18_srs/01-KICK-zero-to-one-kickoff.md) 與 [feature 08](../03_bdd/features/08-zero-to-one-kickoff.feature)；ADR-004、ADR-005 仍是「提議中」。
>
> **範圍**：KICK-1（FR-KICK-01~05）完整展開。KICK-2、KICK-3 只列名稱與待決點（§5）。
>
> **引用關係（避免重寫）**：
> - 通用部分以 `docs/06_api/CORE-interface-draft.md` 為準（T02，分支 `docs/core-interface-draft`，尚未併入本分支）：權限（CORE §2.1）、版本寫入契約（§3.3.0）、建立判重鍵（§3.0）、建立專案與專案清單（§3.13）、Repository 介面（§3.14）、錯誤格式與錯誤碼（§4.1、§4.2）。本檔只寫 KICK 專屬部分。
> - 欄位名以 [ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)（T01，分支 `docs/adr-004-data-contract`）為權威，本檔不另定。
> - 路徑風格比照 `PLAN-api-draft.md`（T08）：前綴 `/api/v1`（架構 §4.4）。CORE 草案本身不綁 URL，此處的路徑是**提議**，0→1 專用端點在架構 §4.4 目前不存在（SRS KICK §6.2 #4 的缺口）。

---

## 1. 前提與暫定假設

| # | 假設 | 狀態 |
| --- | --- | --- |
| K1 | 建立專案與專案清單歸 CORE（使用者決定 2026-12-21，Project 是共用實體；CORE §3.13）；KICK 在其上多一條「0→1 專案須無原型版本」的檢查 | 已決定 |
| K2 | 每個請求由 CORE 解出使用者與 `project_id`；demo **不分角色**，同專案成員都能讀寫，只做專案隔離（使用者決定 2026-12-21；CORE §2.1）。「確認判定條件」只要求專案成員且為人 | 已決定 |
| K3 | 研究設定七項 = `segment`、`problem`、`alternatives`、`need_hypotheses`、`business_hypotheses`、`method`、`decision_criteria`（附錄 A.3 KickoffSetup） | 依附錄 A |
| K4 | 「材料足夠」的必填集合與筆數下限未定（Q-001）。demo 暫以「七項皆非空」為 `READY` 的必要條件，並以此計算資料缺口 | 暫定，待 Q-001 |
| K5 | 「非空」＝去除前後空白後長度 > 0；清單欄位（`need_hypotheses`、`business_hypotheses`）至少一筆且各筆非空。與 PLAN-api-draft A6 同一規則 | 暫定 |
| K6 | 一個專案只有一份 KickoffSetup（以版本演進）。重複建立的處理見 §3.1 | 暫定 |
| K7 | 判定條件由人撰寫並確認；系統不產生、不補寫（FR-KICK-05）。確認者必須是人（`created_by` 不得為 `module:*`）。「判定條件未確認不得 READY」成立 | 已決定（使用者決定 2026-12-21）；SRS §2.2 與 FR-KICK-05 的不一致由 T14 修 |
| K8 | 每次儲存都產生新版本，不允許原地更新草稿（使用者決定 2026-12-21；CORE §3.3.0）。KICK-1 仍只做建立 v1 與確認；編輯＝對設定寫新版（§5 KICK-3） | 已決定 |

---

## 2. 資料形狀

### 2.1 Project（0→1，節錄）

欄位依附錄 A.1、A.2；共同信封（`id`、`version`、`prev_version`、`schema_version`、`project_id`、`created_by`、`created_at`、`sensitivity`、`review_flag`）見 CORE §1.1，此處不重列。

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| `path` | `zero_to_one` | KICK 建立的專案固定為此值 |
| `name` | text | 專案名稱（假設欄位，附錄 A.2） |
| `status` | `draft` \| `awaiting_confirmation` \| `ready` | 架構師定案（ADR-004，採本草案命名）。對應 SRS §2.2：`ready`＝`READY`；`draft`＝`PARTIAL`（有缺口）；`awaiting_confirmation`＝七項齊備、等研究員確認判定條件（見 §2.3） |

### 2.2 KickoffSetup（研究設定，附錄 A.3）

| 欄位 | 型別 | 必填 | 說明 |
| --- | --- | --- | --- |
| `segment` | text | 否（缺則記缺口） | 客群（FR-KICK-02） |
| `problem` | text | 否（缺則記缺口） | 問題（FR-KICK-02） |
| `alternatives` | text | 否（缺則記缺口） | 現有替代方案（FR-KICK-03）。附錄 A 型別為 text；SRS 寫「至少一筆」，暗示清單，**待對齊**（§6 Q4） |
| `need_hypotheses` | list<text> | 否 | 需求假設（FR-KICK-04），與商業假設分開 |
| `business_hypotheses` | list<text> | 否 | 商業假設（FR-KICK-04） |
| `method` | text | 否 | 研究方法（FR-KICK-05） |
| `decision_criteria` | text | 否 | 判定條件，研究員撰寫（FR-KICK-05） |
| `criteria_confirmed_by` | id \| null | 條件 | 確認人；`Project.status=ready` 時必填 |
| `criteria_confirmed_at` | ts \| null | 條件 | 確認時間 |
| `gaps` | list<text> | 否 | 資料缺口：值為上列欄位名（FR-KICK-09）。由「欄位是否為空」的規則算出，不經模型（SRS §4） |

### 2.3 狀態推導（SRS §2.2、FR-KICK-08、09、05）

| 情況 | `Project.status` | 對外呈現（SRS 狀態） |
| --- | --- | --- |
| `gaps` 非空 | `draft` | `PARTIAL`：逐項列出缺的項目 |
| `gaps` 為空，但判定條件尚未確認 | `awaiting_confirmation` | SRS 未命名此狀態（SRS §2.2 只有 `READY`／`PARTIAL`），由 T14 補；不得顯示為 `READY` |
| `gaps` 為空且判定條件已確認 | `ready` | `READY` |

- `READY` 的必要條件：沒有任何缺口（FR-KICK-09）。「且判定條件已確認」依 FR-KICK-05，使用者已決定成立（2026-12-21）。PRD 與 BDD 沒有明寫，SRS §2.2 的 `READY` 條件尚未同步，由 T14 修。
- `Project.status` 隨專案版本持久化，但**由設定內容推得**，不是呼叫者傳入的欄位；呼叫者不能直接把專案設為 `ready`。`gaps` 與 `awaiting_confirmation` 是推算值，API 計算後回傳，不寫進契約（架構師定案）。

---

## 3. 端點（KICK-1）

### 3.1 建立 0→1 專案並登錄研究設定

`POST /api/v1/projects`（`path=zero_to_one`）

- **對應**：FR-KICK-01、02、03、04、05；BDD `08-zero-to-one-kickoff.feature`／「登錄構想與研究設定」（Then 0→1 專案被建立）。
- **權限**：已登入者建立專案；建立者成為該專案成員（demo 不分角色，CORE §2.1、§3.13）。專案建立本身屬 CORE，本節只寫 KICK 專屬的請求內容與檢查。
- **請求標頭**：`Idempotency-Key`（建立層判重鍵：前端每次送出表單產生一個 UUID；規則見 CORE §3.0，架構師定案）。
- **請求 body**：

```json
{
  "path": "zero_to_one",
  "name": "…",
  "setup": {
    "segment": "…",
    "problem": "…",
    "alternatives": "…",
    "need_hypotheses": ["…"],
    "business_hypotheses": ["…"],
    "method": "…",
    "decision_criteria": "…"
  }
}
```

  - `setup` 內七項皆可省略或為 null；缺漏時的行為是 KICK-3（§5），KICK-1 的示範只走七項皆有內容的分支。
  - 判定條件不在此請求內被「確認」：本請求只登錄內容，確認是獨立的人工動作（§3.3）。
- **規則**：
  1. 建立時專案沒有任何原型版本（FR-KICK-01、SRS §3.2 專案類型判定）。新專案天然成立。
  2. 專案與 KickoffSetup 都以 v1 寫入，寫入即不可變（CORE §3.3.0）。
  3. 系統依 §2.3 計算 `gaps` 與 `status`，**不接受**請求自帶 `gaps`、`status`、`criteria_confirmed_*`（忽略或拒絕，待確認）。
- **成功回應**：`201 Created`

```json
{
  "project": { "id": "…", "version": 1, "path": "zero_to_one", "name": "…", "status": "awaiting_confirmation" },
  "setup": { "id": "…", "version": 1, "…七項…": "…", "gaps": [], "criteria_confirmed_by": null, "criteria_confirmed_at": null }
}
```

  七項皆有內容時 `gaps` 為 `[]`，但因判定條件尚未確認，`status` 為 `awaiting_confirmation`（§2.3）；有缺項時為 `draft`。重新讀取（§3.2）七項內容須與輸入一致（FR-KICK-02~05 通過條件）。
- **失敗回應**（錯誤格式與碼見 CORE §4.1、§4.2）：

| 情境 | 狀態碼（暫定） | 錯誤碼 | 備註 |
| --- | --- | --- | --- |
| 未登入或無權建立 | 403 | `permission_denied` | 不產生任何資料（NFR-01） |
| 欄位型別錯誤（非字串／非清單） | 422 | `validation_failed` | `param` 列出全部不合格欄位 |
| `path` 不是 `zero_to_one` | 422 | `validation_failed` | 1→100 走 PLAN 入口 |
| 專案已有原型版本卻要建為 0→1 | 409 | `KICK_PROJECT_HAS_PROTOTYPE` | SRS §3.3 標「行為待確認」；暫定拒絕，不自動轉 1→100 |
| 儲存失敗（服務中斷等） | 5xx | `internal_server_error` | 不產生半份版本（專案與設定同一原子寫入）；使用者已輸入內容不得被靜默丟失，保留機制待確認（SRS §2.2 `ERROR`） |

- **冪等**：建立專案時還沒有 `id`，寫入層鍵 `id`＋`version` 判不出重複，改用 CORE §3.0 的建立判重鍵 `Idempotency-Key`（SRS §3.3、NFR-02）。同鍵同內容回傳原專案，`200`；同鍵不同內容回 `409 version_conflict`。未帶 `Idempotency-Key` 時的行為（拒絕或不判重）待確認（§6 Q3）。
- **一專案一份設定（K6）**：對已有 KickoffSetup 的專案再建立設定，暫定回 `409 invalid_state`；修改走編輯（§5，K8：寫新版）。

### 3.2 讀取研究設定

`GET /api/v1/projects/{project_id}/kickoff-setup`

- **對應**：FR-KICK-02~05（「儲存後重開專案可查回」）；SRS KICK-1 DoD（重開後七項設定可查回）；NFR-02。
- **權限**：專案成員（`read`）。他案帳號讀取成功次數為 0（NFR-01）。
- **查詢參數**：`version`（選填）。省略回最新版（CORE §3.3.0 的「依 ID＋版本讀取」）。
- **成功回應**：`200`，body 同 §3.1 成功回應的 `project`＋`setup`。
- **失敗回應**：

| 情境 | 狀態碼（暫定） | 錯誤碼 | 備註 |
| --- | --- | --- | --- |
| 非專案成員 | 404 | `not_found` | 與「專案不存在」回應相同，不洩漏存在與否（CORE §4.1，暫定） |
| 專案存在但尚無設定 | 404 | `not_found` | |
| 指定的 `version` 不存在 | 404 | `not_found` | |

### 3.3 確認判定條件（人工把關點）

`POST /api/v1/projects/{project_id}/kickoff-setup/confirm-criteria`

- **對應**：FR-KICK-05（判定條件由研究員撰寫並確認；人工把關點）；SRS §3.1 步驟 5。BDD 無對應 Scenario（SRS §6.2 #7）。
- **權限**：專案成員（demo 不分角色）。操作者由介面層解出，**不接受 body 自填**；`module:*` 不得確認（K7）。
- **請求 body**：

```json
{ "setup_version": 1 }
```

  `setup_version` 必填：確認只對這個版本有效，與核可只對被核可的版本有效同一原則（FR-CORE-07 的類比，**KICK 套用此原則待確認**）。
- **規則**：
  1. 該版 `decision_criteria` 非空，否則不可確認。
  2. 寫入一個新版 KickoffSetup，帶 `criteria_confirmed_by`、`criteria_confirmed_at`（不改前版）；若新版 `gaps` 為空，同時寫入新版 Project，`status=ready`。
  3. 留操作紀錄：操作者、時間、對象版本、結果（CORE §3.12）。
  4. 後續修改 `decision_criteria` 會寫新版（K8），新版不帶 `criteria_confirmed_*`，須對新版重新確認，專案狀態重新推算（有缺口為 `draft`，否則 `awaiting_confirmation`；確認只對被確認的版本有效）。此為暫定，待 PM 確認（§6 Q5）。
- **成功回應**：`200`，body 同 §3.2，`setup.version` 為新版，`criteria_confirmed_*` 有值；有缺口時 `project.status` 為 `draft`，`gaps` 逐項列出（`PARTIAL`）。
- **冪等**：對同一 `setup_version` 重複確認，回傳既有確認結果，不再寫新版。
- **失敗回應**：

| 情境 | 狀態碼（暫定） | 錯誤碼 | 備註 |
| --- | --- | --- | --- |
| 非專案成員 | 404 | `not_found` | 與「專案不存在」回應相同，同 §3.2 |
| `decision_criteria` 為空 | 422 | `validation_failed` | `param=decision_criteria` |
| `setup_version` 不是最新版 | 409 | `stale_version` | 確認不得套在已被取代的版本（類比 FR-CORE-07） |
| 操作者不是人 | 403 | `permission_denied` | K7 |

### 3.4 列出專案（找到 0→1 專案）

`GET /api/v1/projects?path=zero_to_one`

- **對應**：FR-KICK-01 通過條件「可由專案清單查到」。
- **權限**：已登入者；只回呼叫者所屬專案。
- **成功回應**：`200`，`{ "items": [<專案摘要>] }`，摘要含 `id`、`name`、`path`、`status`、`gaps` 筆數。不含七項全文。
- **歸屬**：專案清單屬 CORE（使用者決定 2026-12-21，CORE §3.13），本節只列 KICK 的呼叫方式與篩選 `path=zero_to_one`；回應形狀以 CORE 為準。

---

## 4. Repository 與寫入

只用 CORE §3.14 的 `append_version`、`get_by_id_version`、`list_by_project`，KICK 不另建儲存介面。專案與設定的**同一請求寫入須為單一原子操作**（§3.1 失敗列）；是否為單一交易取決於 ADR-005（待確認）。

---

## 5. KICK-2 以後（只列名稱與待決，不展開）

| 切片 | 端點（名稱，暫定） | 對應 FR／BDD | 待決點 |
| --- | --- | --- | --- |
| KICK-2 | `POST /projects/{project_id}/evidence-imports`（加入市場、競品、真人資料，註明來源）、`GET …/evidence/{id}` | FR-KICK-06、07；08 feature／「加入具來源的資料」 | ① `Evidence.kind` 已由架構師補為 `human_observation`／`ai_observation`／`market`／`competitor`（市場、競品、真人三類可對應；原缺口已解）；② 「來源」用哪個欄位（附錄 A 只有 `source_uri`，是受控儲存參照，不等於來源說明）；③ 缺來源時擋下或存為缺口（SRS §6.2 #2）；④ 匯入資料 `sensitivity` 預設 `unknown`；⑤ 真人資料格式（Q-003，demo 只收文字逐字稿，D-003） |
| KICK-3 | 草稿保存＝§3.1 的缺項分支；補齊缺口＝對設定寫新版（K8 已決定，不原地更新） | FR-KICK-08、09；08 feature／「材料不足時存草稿並標示缺口」 | ① 缺口判準與必填集合（Q-001）；② `PARTIAL`／`awaiting_confirmation` 的命名（§6 Q2）；③ 補齊後缺口標記消失的驗收（版本間 `gaps` 的差異呈現） |

---

## 6. 待確認

| # | 問題 | 對象 | 卡住 |
| --- | --- | --- | --- |
| Q2 | `Project.status` 已由架構師定為 `draft`／`awaiting_confirmation`／`ready`（採本草案命名）；SRS §2.2 仍只有 `READY`／`PARTIAL`，需 SRS 補 `awaiting_confirmation` 的對應 | 疑難排解（T14） | KICK-1 |
| Q3 | 建立判重鍵（CORE §3.0）：client 端 `Idempotency-Key` 的保留期限、未帶時的行為 | 架構師 | KICK-1（NFR-02） |
| Q4 | `alternatives` 是 text 或 list（SRS「至少一筆」）；附錄 A 型別為 text | 架構師（ADR-004 D1） | KICK-1 |
| Q5 | 判定條件確認後被修改：本檔暫定確認失效、專案狀態重新推算（§3.3 規則 4） | PM | KICK-1 之後（編輯） |
| Q6 | 對已有原型版本的專案要建 0→1：拒絕（維持暫定，PM 指示）或轉 1→100 入口 | PM | KICK-1 |
| Q7 | 「材料足夠」的必填集合與筆數下限（Q-001） | PM、UX、SA | KICK-1（`READY` 條件）、KICK-3 |
| Q8 | 請求自帶 `gaps`／`status`／`criteria_confirmed_*` 時，忽略或拒絕 | 工程開發 | KICK-1 |

## 7. 發現的來源問題（回報 PM，未修改）

- SRS KICK §3.4 的 FR-KICK-05 通過條件提到「未確認不得 `READY`」，但 §2.2 的 `READY` 條件只寫「七項皆已登錄且沒有缺口」，兩處條件不一致；且「七項齊備但未確認」沒有對應狀態（本檔 Q2）。已轉疑難排解（T14）修。
- `Project.status`（`draft`／`awaiting_confirmation`／`ready`）與 SRS KICK §2.2 的 `READY`／`PARTIAL` 不是同一組詞，SRS 需補對照；本檔 §2.3 先提一版。
- （已解）附錄 A 的 `Evidence.kind` 原本沒有市場、競品兩類，架構師已補。
