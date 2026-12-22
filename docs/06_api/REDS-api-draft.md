# REDS 改版方案與核可端點草案（REDS-1）

> **版本:** v0.1 草稿 | **任務:** T47 | **語域:** L3（工程）
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) A.5 的 `RedesignProposal` 與 `Decision`（approval）。方案的 `status` 不儲存，讀取時取該版本最新一筆 approval 決策推算（待核可／已核可／已退回，T38）。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)。版本寫入、判重鍵（§3.0）、決策紀錄與舊版核可阻擋（`record_decision`）、錯誤格式引用它，本檔不重寫。
> * 需求：[03-REDS SRS](../18_srs/03-REDS-redesign-proposal-approval.md)、[feature 04](../03_bdd/features/04-redesign-proposal-approval.feature)、[UIUX 畫面規格](../design/dirc-reds-screens-spec.md)。格式比照 [TRIA-api-draft](./TRIA-api-draft.md)。
>
> **狀態**：欄位與規則依 ADR-004 與 CORE 草案；路徑與狀態碼是 REDS 的提議。程式在 `backend/src/insightdock/modules/reds/`。
>
> **範圍**：REDS-1（FR-REDS-01~05）。REDS-2（AI 草擬）與 REDS-3（修改已核可版本須重審）只列待決（§5）。REDS-4（自動生成原型）延後。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| A1 | **demo 不分角色**：同專案成員都能提交與核可；他案帳號一律 404（與「不存在」回應相同）。「PM 核可」在 demo 是「由另一位成員按核可」，不檢查角色 | 已決（使用者，2026-12-21；SRS §6.2 #7） |
| A2 | 只有判定為「支持」的問題能提交方案；反駁、證據不足、尚未判定都擋下並說明原因 | 已決（SRS §6.2 #1） |
| A3 | 問題與證據由系統從問題帶入（提交當下問題的最新版與其 `evidence_ids`），使用者不填 | 設計決定，與 ADR-004 A.5「問題的證據」一致 |
| A4 | 新版原型走 CORE 的原型版本登錄（`create_v1` PrototypeVersion）：每份方案登錄一個新的原型版本物件，不是修改原有原型的版本鏈 | 暫定（PM 暫定 2026-12-21；版本號顯示見 D3） |
| A5 | 核可用 CORE 的 `record_decision`（`decision_type=approval`，`outcome` 為 `approved`／`rejected`）；核可只對被核可的版本有效，對象不是最新版回 `stale_version`（FR-CORE-07） | 已決（PM） |
| A6 | 不核可須填理由，方案記為「已退回」；修改後存成新版再提（REDS-3），舊版保留 | PM 暫定 2026-12-21，使用者可推翻（SRS §6.2 #3）。UIUX 規格目前不做「不核可」按鈕，API 先支援 |
| A7 | 提交缺必含項：**擋下**，一次列出全部缺項，不存草稿 | 已決（PM 暫定 2026-12-21，UIUX §8 #4）。與 SRS §6.2 #2「存草稿」不同，見 D2 |
| A8 | 建立 v1（方案、原型）與核可決策一律必須帶 `Idempotency-Key`，沒帶回 422（core 統一檢查） | 已決（PM） |
| A9 | REDS-1 沒有 AI 草擬 | 已決（PM） |
| A10 | 只接受人為操作者：`module:*` 不得提交或核可 | 引用 CORE §2.1 |

路徑前綴：`/api/v1/projects/{project_id}`。REDS 端點在架構 §4.4 目前不存在，屬缺口。

**型別化模型（OpenAPI）**：請求 `ProposalInput`（含 `NewPrototypeInput`）、`ApprovalInput`，都 `extra=forbid`；回應 `ProposalOut`（方案本體加推算的 `status`、`retest_ready`、`approval`）、`ProposalList`、`ApprovalInfo`。新建回 201，重複送出命中回 200（兩個狀態碼都有宣告）。請求格式錯在進 service 前擋下，回統一錯誤格式，`param` 是欄位名。

---

## 2. 物件形狀

### 2.1 RedesignProposal（儲存的欄位，ADR-004 A.5）

共同信封見 [CORE §1.1](./CORE-interface-draft.md)。`status` **不儲存**。

| 欄位 | 業務意義 | 型別 | 必填 | 對應 FR |
| --- | --- | --- | --- | --- |
| `issue_ref` | 針對的問題（提交當下的版本） | ref&lt;Issue&gt; | 是，系統帶入 | FR-REDS-01 |
| `evidence_ids` | 問題的真人證據 | list&lt;ref&lt;Evidence&gt;&gt;，至少一筆 | 是，系統帶入 | FR-REDS-01 |
| `change_summary` | 改動內容 | text，非空白 | 是 | FR-REDS-02 |
| `expected_improvement` | 預期改善 | text，非空白 | 是 | FR-REDS-02 |
| `new_prototype_version_ref` | 新版原型 | ref&lt;PrototypeVersion&gt; | 是，由 `new_prototype` 登錄後帶入 | FR-REDS-02 |

契約另擋：`created_by` 不得是 `module:*`。

### 2.2 讀取時推算的欄位（`ProposalOut`）

| 欄位 | 規則 | 對應 FR |
| --- | --- | --- |
| `status` | 取**該版本**最新一筆 approval 決策：`approved`→`approved`；`rejected`→`rejected`；沒有→`pending_approval`。先核可、後退回回傳退回。舊版的核可不適用新版（只比對完全相同的 ref） | FR-REDS-03、04 |
| `retest_ready` | `status=approved` 且該版本是方案目前的最新版 | FR-REDS-03、04 |
| `approval` | 該版本最新一筆決策：`decision_ref`、`outcome`、`decided_by`、`decided_at`、`target_ref`、`reason`；沒有決策為 `null` | FR-REDS-05 |

SRS §2.2 的 `SUPERSEDED`、`PARTIAL` 不單獨回傳：`SUPERSEDED` 以「舊版 `retest_ready=false` 且有較新版本」表示（REDS-3）；`PARTIAL`（已核可、待複測）由 `retest_ready=true` 加 CMPR 尚無結果組成，不在 REDS 判斷。

---

## 3. 端點（REDS-1）

### 3.1 提交改版方案

`POST /api/v1/projects/{project_id}/issues/{issue_id}/proposals`

* **對應**：FR-REDS-01、02、03；feature 04「設計師提交改版方案」。
* **CORE 操作**：[§3.13 原型版本登錄](./CORE-interface-draft.md)（`create_v1` PrototypeVersion）＋ [§3.3 `write_object_version`](./CORE-interface-draft.md)（RedesignProposal，建立層判重）。
* **權限**：專案成員即可（A1）。
* **請求標頭**：`Idempotency-Key`（必帶，A8）。原型與方案共用同一個鍵（建立層唯一性含物件種類，互不干擾）。
* **請求 body**：

```json
{
  "change_summary": "把年繳方案入口放到首頁",
  "expected_improvement": "任務完成率提高",
  "new_prototype": { "label": "v4", "url": "https://demo.example/subscribe-v4", "allowed_domains": [] }
}
```

全部可選填，缺漏由 service 一次列出。`issue_ref`、`evidence_ids`、`status` 等不接受輸入（多給回 422）。

* **檢查順序**：成員且是人 → 問題存在且是 Issue → 問題判定為支持 → 必含項齊全（`change_summary`、`expected_improvement`、`new_prototype.label`、`new_prototype.url`，空白視為缺）→ 登錄原型 → 寫入方案。前面任一步不過，後面都不執行，不留孤兒原型。
* **成功回應**：`201 Created`，body 為 `ProposalOut`。示範：`status=pending_approval`、`retest_ready=false`、`approval=null`，`issue_ref`、`evidence_ids`、`change_summary`、`expected_improvement`、`new_prototype_version_ref` 都有值。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員，或問題屬他案 | 404 | `not_found` | A1 |
| `issue_id` 不是問題 | 404 | `not_found` | |
| 問題不是「支持」 | 409 | `issue_not_supported` | 新增錯誤碼，放在 `modules/reds/errors.py`（D1）。message 依判定：反駁「判定為反駁，不需改版」；證據不足「證據不足，先補真人觀察」；未判定「尚未判定，請先在證據判定中判定為支持」（對齊 UIUX R1） |
| 缺必含項 | 422 | `validation_failed` | `param` 列出全部缺項，例如 `["change_summary", "new_prototype.url"]`；不寫入任何東西 |
| 多給系統欄位、型別錯 | 422 | `validation_failed` | `param` 是欄位名 |
| 沒帶 `Idempotency-Key` | 422 | `validation_failed` | `param=["Idempotency-Key"]` |
| 同鍵同內容重複送出 | 200 | — | 回傳既有方案；只有一份方案、一個新版原型（NFR-02） |
| 同鍵不同內容 | 409 | `version_conflict` | |
| `module:*` 身分 | 403 | `permission_denied` | A10 |

### 3.2 PM 核可或不核可

`POST /api/v1/projects/{project_id}/proposals/{proposal_id}/approval`

* **對應**：FR-REDS-04、05（人工把關點）；feature 04「PM 核可複測版本」；舊版核可阻擋屬 FR-REDS-09（REDS-3，core 已具備）。
* **CORE 操作**：[§3.6 `record_decision`](./CORE-interface-draft.md)（`decision_type=approval`）。
* **權限**：專案成員即可（A1）。操作者由介面層解出，寫入 `decided_by`；`decided_at` 由系統寫入，兩者都不接受輸入。
* **請求標頭**：`Idempotency-Key`（必帶，A8）。
* **請求 body**：

```json
{ "outcome": "approved", "proposal_ref": { "id": "…", "version": 1 }, "reason": "…" }
```

`outcome` 必填（`approved`／`rejected`）。`proposal_ref` 選填，是 PM 畫面上看到的版本；省略時核可最新版。`reason` 在 `rejected` 時必填。

* **成功回應**：`201 Created`，body 為 `ProposalOut`。核可後 `status=approved`、`retest_ready=true`、`approval` 含核可者、時間、對象版本、結果（FR-REDS-05）。退回後 `status=rejected`、`retest_ready=false`。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員、或方案不存在 | 404 | `not_found` | |
| `outcome` 不是 `approved`／`rejected` | 422 | `validation_failed` | `param=["outcome"]` |
| 不核可沒填理由 | 422 | `validation_failed` | `param=["reason"]` |
| `proposal_ref.id` 與路徑不同 | 422 | `validation_failed` | `param=["proposal_ref"]` |
| `proposal_ref` 不是最新版 | 409 | `stale_version` | CORE 阻擋；核可不寫入，舊版原有核可仍可查（FR-REDS-09） |
| 沒帶 `Idempotency-Key` | 422 | `validation_failed` | |
| 同鍵重複送出 | 201 | — | 只記一筆決策（CORE 建立層，測試驗證）；回應是目前的方案狀態，不分新建或重放，一律 201 |

### 3.3 查方案

`GET /api/v1/projects/{project_id}/proposals`（清單，可加 `issue_id` 篩選）
`GET /api/v1/projects/{project_id}/proposals/{proposal_id}`（單筆，`version` 缺省取最新）

* **對應**：FR-REDS-03、04、05（狀態、可複測、核可者與時間）；UIUX R1「已有方案的問題顯示狀態標籤」。
* **權限**：專案成員即可。
* **成功回應**：`200`。清單 `{ "items": [ProposalOut] }`，各方案最新版、舊到新；游標分頁**demo 不實作**，一次回全部（單案規模小）。單筆指定 `version` 可看舊版（舊版核可仍可查，但 `retest_ready=false`）。
* **失敗**：他案或不存在、或 ID 不是方案 → 404 `not_found`。

---

## 4. 與 SRS 的對照（驗收追溯）

| 端點 | FR | BDD Scenario | 切片 |
| --- | --- | --- | --- |
| `POST …/issues/{id}/proposals`（§3.1） | FR-REDS-01、02、03 | 設計師提交改版方案 | REDS-1 |
| `POST …/proposals/{id}/approval`（§3.2） | FR-REDS-04、05 | PM 核可複測版本 | REDS-1 |
| `GET …/proposals`、`…/proposals/{id}`（§3.3） | FR-REDS-03、04、05 | 同上（Then 狀態、核可者與時間） | REDS-1 |

REDS-1 DoD 對應：從一個支持的問題出發提交完整方案（§3.1）→ 回應顯示 `pending_approval`、`retest_ready=false` → PM 核可（§3.2）→ `approved`、`retest_ready=true`，並可查到核可者與時間（§3.3）。

**BDD 綁定**：`backend/tests/bdd/steps/test_04_reds_proposal_approval.py` 綁「設計師提交改版方案」「PM 核可複測版本」（用真正的方案）。CORE-2 的 `test_04_redesign_proposal_approval.py` 以 PrototypeVersion 代替方案，也綁了「PM 核可複測版本」，兩者重複，待 PM 與工程開發1 決定保留哪一個。

---

## 5. REDS-2 以後（只列名稱與待決，不展開）

| 切片 | 內容 | 待決點 |
| --- | --- | --- |
| REDS-2 | AI 草擬建議（`RedesignDraft`，另一個物件）；設計師修改後以修改版提交，AI 原稿可回查 | 草擬後怎麼轉成 Proposal（採用端點）；`cited_evidence_ids` 只能是問題自己 `evidence_ids` 的子集（寫入檢查）；AI 指標只記錄 |
| REDS-3 | 修改已核可版本須重審：設計師改方案（含原型）→ 新版本回到待核可；舊版核可不適用 | 修改方案的端點（新增方案版本，帶 `expected_prev_version`）；修改原型時要不要連帶登錄新原型版本；舊版 `SUPERSEDED` 的回傳方式（目前用 `retest_ready=false` 加較新版本）。核心行為（核可只對該版本、對象不是最新版回 `stale_version`）已在 core 與 `test_approval_is_for_one_version_only` 驗證 |
| REDS-4 | 自動生成原型 | 延後（PRD §4.4） |

---

## 6. 待確認與差異

| # | 狀態 | 差異或問題 | 出處或處理者 |
| --- | --- | --- | --- |
| D1 | 暫定 | CORE §4.2 沒有「問題不是支持」的錯誤碼。目前放在 `modules/reds/errors.py::IssueNotSupported`（`issue_not_supported`，409，`state_error`）；CORE 想收進去再搬 | CORE（工程開發1） |
| D2 | 待決 | SRS §6.2 #2 寫「提交缺項存草稿」（archive C9），UIUX §8 #4 與 PM 規則是「只擋提交、不做草稿」，ADR-004 A.5 的欄位也全部必填，無法存半份。本檔照後者，SRS 需要同步 | PM、SA |
| D3 | 待決 | UIUX 規格寫「新版原型走 CORE 登錄，由 CORE 給版本號 v4」，暗示是原型 `proto-subscribe` 的版本鏈（v3→v4）。實作是每份方案登錄一個新的 PrototypeVersion 物件（自己的 v1），`label` 放使用者填的版本名（例如 `v4`）。用版本鏈會讓同一原型上的多份方案互相擋（`stale_version`），所以先不用 | UIUX、架構師 |
| D4 | 待決 | `RedesignProposal` 契約是我加在 `core/contracts/redesign.py`（core 檔，已和工程開發1 說明），並註冊進 `OBJECT_KINDS`。通用 `POST /objects` 只收原型版本，所以方案一定走 REDS 端點 | 工程開發1 |
| D5 | 待決 | 重複送出重放時，提交會重新檢查「問題仍是支持」。若期間問題被改判，重放回 409 而不是既有方案；若期間問題連結了新證據，方案內容雜湊不同會回 `version_conflict`。demo 不處理 | 架構師 |
| D6 | 待決 | 「PM 角色」不檢查（A1）。SRS §6.2 #7 具名核可人以組員分工取代；進真案後是否分角色未決 | PM |
| D7 | 待決 | 核可是否要恢復被暫停的 run（SRS §3.1 步驟 3 的「核可閘門」，ADR-002）。REDS-1 沒有 run，核可只寫決策；CORE 的 `resume_run` 對 REDS 暫不使用 | 架構師 |
| D8 | 待決 | SRS §6.2 #10：核可前「不可建立複測」、對已取代版本核可被阻擋，BDD 無對應步驟。CMPR 側是否檢查 `retest_ready` 待 CMPR 實作時確認 | SA、CMPR |
