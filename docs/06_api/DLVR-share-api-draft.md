# DLVR 唯讀分享連結端點草案（F16）

> **版本:** v0.1 草稿 | **任務:** T103 | **語域:** L3（工程）
>
> **依據與權威**：
> * 需求：[05-DLVR SRS v0.2](../18_srs/05-DLVR-deliverables-export.md) FR-DLVR-19～27、[BDD 28](../03_bdd/features/28-closeout-share-link.feature)、PRD US-028、§4.2「免註冊連結」、NFR-01。
> * 規則與物件：[ADR-014](../04_adr/ADR-014-external-participants-and-tokenized-links.md)（單一用途免註冊連結、權杖雜湊、到期與撤銷、暫停由規則推算）、[ADR-004 附錄 A.12 第 3 點](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) `AccessLink`（`purpose=deliverable_view`）。
> * **既有草案**：[DLVR-api-draft](./DLVR-api-draft.md)（交付物、匯出）。本檔不改它；交付物的版本與「已核定」判斷用它的欄位。
> * 與問卷填答連結（F05，T102）**共用 `AccessLink` 物件與權杖機制**；兩邊的外部端點各自分開（本檔 `/api/v1/share/…`，問卷屬 T102），不可混用。
>
> **狀態**：**只有草案**，程式未動。**模組邊界：提議**。路徑與狀態碼是 DLVR 的提議。**上線成效錄入接回原決策屬 HNDF**（FR-HNDF-06～09、12，US-011），本檔不重複；注意 HNDF 目前的 API 草案只到 HNDF-1（開啟新輪次），**HNDF-3（上線成效）還沒有端點草案**（見 §6 D6）。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| H1 | **demo 不分角色**：同專案成員都能建立與撤銷分享連結；`created_by`／`revoked_by` 必須是人；他案成員 404。「PM 可停用」是資料欄位，不是權限 | 已決（使用者 2026-12-21） |
| H2 | 連結綁定**一個交付物的一個版本**（`target_ref=Deliverable@版本`），建立後不可改；交付物有新版本時舊連結仍只顯示原版本，要分享新版須建立新連結 | A.12 第 3 點；SRS §3.2（是否跟隨最新版待確認） |
| H3 | 只有**已核定**（可匯出）的交付可建立連結；草稿、未審核者 `409 approval_required`（`details.target_kind=deliverable`） | PRD US-028；SRS §6.2 #14 |
| H4 | 原權杖（密碼學安全亂數）**只在建立回應出現一次**；資料庫只存雜湊；之後查不到、也不能重新顯示 | ADR-014 第 1 點 |
| H5 | 外部端點**只認權杖**、只有 `GET`；與一般端點分開授權；失效、已撤銷、已到期、不存在回**同一種**回應 | ADR-014；FR-DLVR-21；NFR-01 |
| H6 | 分享狀態（有效／暫停／已撤銷／已到期）是**推算**，不存；暫停＝交付內含**未遮蔽片段**（問 CLIP）或引用的證據被撤回（FR-DLVR-27，提議）；條件消失即**自動恢復**，不需人再按 | ADR-014 第 6 點；BDD 28；FR-DLVR-22 |
| H7 | 暫停時外部頁**不顯示任何交付內容** | BDD 28；FR-DLVR-22(b) |
| H8 | 撤銷不可恢復；要分享須建立新連結（新權杖） | FR-DLVR-23(c) |
| H9 | 分享頁只含交付本文（遮蔽版）與其引用註腳（只顯示本文已有的引用標示與標題，不連到證據物件）；片段只含已遮蔽版 | FR-DLVR-21；SRS §6.2 #15 |
| H10 | 存取紀錄只含連結 ID、時間、結果代碼；不含內容；來源網址或 IP（個資）是否記錄待確認 | FR-DLVR-26 |
| H11 | 建立連結必須帶 `Idempotency-Key`（建立層） | 已決（PM） |
| H12 | 連結到期預設 7 天（**假設**）；權杖長度與格式由架構師定，不在此編數字；demo 不示範防濫用（重複填答、機器人、暴力猜測） | ADR-014 §5；§6 D5 |

專案端路徑前綴：`/api/v1/projects/{project_id}`；外部端路徑前綴：`/api/v1/share/{token}`。

---

## 2. 物件形狀

### 2.1 AccessLink（A.12 第 3 點，非版本化營運紀錄）

| 欄位 | 說明 | 寫入 |
| --- | --- | --- |
| `link_id`、`project_id` | 連結 ID、所屬專案 | 系統 |
| `purpose` | 固定 `deliverable_view`（問卷 `survey_response`、原型受測 `prototype_session` 屬他模組） | 建立時 |
| `target_ref` | `{deliverable_id, version}`；之後不可改 | 建立時 |
| `token_hash` | 權杖雜湊 | 系統 |
| `expires_at` | 到期時間（預設建立後 7 天，假設） | 建立時 |
| `revoked_at`、`revoked_by` | 撤銷時間與操作者（更新原紀錄，帶 `updated_at`） | 撤銷時 |
| `created_by`、`created_at`、`idempotency_key` | 建立者（人）、時間、建立層冪等鍵 | 系統 |

**推算（只在回應出現）**：`state`（`active`／`paused`／`revoked`／`expired`）、`pause_reasons[]`（`{kind: unmasked_clips|evidence_retracted, count}`，只有代碼與數量）。**不存**。

---

## 3. 專案端端點（需成員身分）

### 3.1 建立連結

`POST …/deliverables/{deliverable_id}/share-links`（需 `Idempotency-Key`；**由人按下**）

- 請求：`{ "version": n, "expires_in_days"?: 7 }`；`version` 缺省不允許（必須明示綁哪一版）；`expires_in_days` 有上限，上限值待確認。
- 前置：交付物該版已核定（H3）；非本專案 `404`。
- 回應：`201 {link_id, url, token, expires_at, state, target_ref}`；**`token` 與含權杖的 `url` 只在這個回應出現**（H4）。同鍵同內容 `200`（回應**不含** `token`，只含 `link_id`，因為原權杖不再可得；使用者需要時建立新連結）；同鍵不同內容 `409 version_conflict`。
- 失敗：`approval_required`（409，`details.target_kind=deliverable`）、`validation_failed`（422）；失敗不留半成品，重試只一份（冪等）。

### 3.2 連結清單

`GET …/share-links?deliverable_id=`

- 回應：`200 {items[{link_id, target_ref, created_by, created_at, expires_at, state, pause_reasons[], revoked_by?, revoked_at?}]}`；新到舊。
- `state` 與 `pause_reasons` 在讀取時問 CLIP（`unmasked_clips`）與核心撤回紀錄推算，**不快取舊值**（FR-DLVR-22(c)）。
- 暫停時 `pause_reasons` 含 `{kind:"unmasked_clips", count:n}`，前端顯示「n 則片段待遮蔽」並導向轉錄遮蔽（CLIP）。
- **不回權杖**；他案成員 `404`。

### 3.3 撤銷連結

`POST …/share-links/{link_id}/revoke`

- 請求：`{ "confirm": true }`（對應確認對話框；缺則 `422`）。
- 動作：寫 `revoked_at`、`revoked_by`（人）；不可恢復（H8）；不影響交付物與其他連結。
- 回應：`200`；重複撤銷回 `200` 同內容（冪等）。他案 `404`。

### 3.4 存取紀錄

`GET …/share-links/{link_id}/access-log?limit=`

- 回 `{items[{at, outcome}]}`；`outcome ∈ served／paused／revoked／expired`；**只有代碼**，不含內容、不含受限制內容。
- 不存在的權杖無法歸屬到連結，只累計一個不含權杖的通用計數（供稽核，不供個別查詢）。

---

## 4. 外部端點（免登入，只認權杖）

### 4.1 讀取分享內容

`GET /api/v1/share/{token}`

| 連結狀況 | 回應 |
| --- | --- |
| 有效 | `200 SharedDeliverableOut`（見下） |
| 暫停（H6） | `200 {"state":"paused","message":"分享已暫停"}`——**沒有任何交付內容**（含標題以外的內容皆不回）；條件消失後下次讀取即回有效內容 |
| 已撤銷／已到期／權杖不存在 | `404 {"state":"unavailable","message":"這個分享連結已失效或已撤回"}`——三種**不可區分**（同一回應體、同一狀態碼） |
| 非 `GET`（POST、PUT、PATCH、DELETE） | `405`；不產生任何變更；不區分連結是否有效 |

`SharedDeliverableOut`（只含下列，不含專案其他任何資料）：

```
{ "state": "active",
  "kind": "decision_report" | "formal_prd" | ...,    // 交付物種類
  "title", "version",
  "exported_at": "ts",                               // 頁尾「內容於 {日期} 匯出」
  "body": "…（遮蔽版 Markdown／結構化內容）",
  "citations": [{"label": "[1]", "title": "…"}],     // 只有本文已出現的引用標示與標題；沒有證據物件參照
  "clips": [{"clip_id","caption": "遮蔽後逐字稿","playback": "/api/v1/share/{token}/clips/{clip_id}"}],
  "notice": "這是唯讀分享頁" }
```

- `body` 只用**已遮蔽版本**組成；`[ev:ID@版本]` 轉成 `[n]` 註腳，`citations` 不回 `id`／`version`／證據內容（H9）。
- 回應標頭（提議）：`Cache-Control: no-store`、`Referrer-Policy: no-referrer`、`X-Robots-Tag: noindex`；不設任何 cookie。
- 每次讀取寫一筆存取紀錄（H10）。

### 4.2 讀取分享內的片段

`GET /api/v1/share/{token}/clips/{clip_id}`

- 只回該交付物**本文引用**的片段，且為已遮蔽版；其他 `clip_id`、不在該交付物內的片段、連結非有效狀態一律與 4.1 的失效回應**同一種** `404`。
- 播放形式（受控串流）待確認（CLIP D2）。

### 4.3 刻意沒有的東西

沒有列出交付物、沒有列出片段、沒有列出專案、沒有搜尋、沒有跳轉到證據、沒有寫入。持有連結者**無法**用改網址、換 ID、換標的版本、用他案連結讀本案，取得交付以外的內容（FR-DLVR-21(a)）；以兩個專案各一條連結做交叉測試，讀到範圍外內容的次數為 0（NFR-DLVR-02）。

---

## 5. 與 SRS／BDD 的對照

| FR | 端點 | BDD 28 Scenario | 切片 |
| --- | --- | --- | --- |
| FR-DLVR-19 | §3.1 | 產生唯讀分享連結 | DLVR-7 |
| FR-DLVR-20 | §4.1（只有 GET、無編輯入口） | 產生唯讀分享連結（But 不能修改） | DLVR-7 |
| FR-DLVR-21 | §4.1～4.3 | 連結只開放交付內容 | DLVR-7 |
| FR-DLVR-25 | §3.2 | （畫面規格 X4） | DLVR-7 |
| FR-DLVR-23 | §3.3、§4.1 失效回應 | PM 停用分享連結 | DLVR-8 |
| FR-DLVR-26 | §3.4 | 無（缺口） | DLVR-8 |
| FR-DLVR-22 | §3.2 `pause_reasons`、§4.1 暫停回應、H6 | 有未遮蔽片段時暫停分享 | DLVR-9 |
| FR-DLVR-27 | §3.2 `pause_reasons` `evidence_retracted`、§4.1 | 無（提議） | DLVR-9 |
| FR-DLVR-24 上線成效 | 不在本檔（HNDF） | 上線成效接回原決策 | （HNDF-3） |

---

## 6. 待確認與差異（回報用）

| # | 項目 | 狀態 |
| --- | --- | --- |
| D1 | 暫停後恢復方式：**已決（PM 2026-12-21）**自動恢復；畫面規格 X4 須由 UIUX 改成自動恢復 | 已決 |
| D2 | 可分享的交付物種類（決策報告？全項核可的 PRD？主管摘要？）；是否跟隨最新版 | 待確認（PM） |
| D3 | 分享頁引用註腳的詳細程度（本檔最保守：只標示與標題） | 待確認（PM、UIUX） |
| D4 | 撤回證據時分享是否暫停（FR-DLVR-27 為本檔提議，BDD、PRD 未明寫） | 待 PM |
| D5 | 權杖長度與格式、到期上限、存取紀錄是否含來源網址或 IP、外部檢視者是否需驗證（Q-010 的外部身分在分享場景只限「持有連結者」） | 待確認 |
| D6 | **上線成效（US-028 第二部分）屬 HNDF-3，但 [HNDF-api-draft](./HNDF-api-draft.md) 只有 HNDF-1（開啟新輪次）**，登錄成效、連回原決策、開啟下一輪（FR-HNDF-06～09、12）**沒有端點草案** | 缺口（回報 PM；0→1／交接屬 T102 範圍） |
| D7 | `AccessLink` **歸 core**（`core/links`），問卷填答、原型受測、交付唯讀分享三種用途共用；各模組只呼叫 core 的建立、撤銷、驗證（ADR-004 A.12 第 20 點.3）。本檔的建立、撤銷、驗證端點實作時改為呼叫 core，專案端路徑仍由 DLVR 提供 | 已決 |
| D8 | BDD 缺口：存取紀錄、撤回暫停、建立時未核定的拒絕、交叉隔離 | 缺口（回報 PM／T100） |
