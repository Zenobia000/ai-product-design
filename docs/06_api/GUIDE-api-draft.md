# GUIDE（AI 管家與階段軌）端點草案

> **版本:** v0.1 草稿 | **任務:** T68 | **語域:** L3（工程）
>
> **依據與權威**：
> * 欄位：[ADR-004 附錄 A.10](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)（GuideMessage、EditProposal，提議中）。本檔另提 §6 的少量補充欄位，**需架構師確認後併入附錄**。
> * 決策：[ADR-010](../04_adr/ADR-010-ai-guide-assistant.md)（Accepted，U1～U4、§2.8 拒絕兩層）。
> * 需求：[06-GUIDE SRS](../18_srs/06-GUIDE-ai-guide-stage-rail.md)（FR-GUIDE-01～18）、[feature 12](../03_bdd/features/12-ai-guide.feature)、[ai-guide-spec](../design/ai-guide-spec.md)（畫面）、[GUIDE AI 規格](../ai/GUIDE-ai-output-spec.md)（模型輸出與評估）。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)（錯誤格式 §4、判重鍵 §3.0、`X-Demo-User`、他案一律 404）。本檔不重寫。
>
> **狀態**：欄位依 ADR-004；路徑、狀態碼、錯誤碼是 GUIDE 的提議。程式在 `backend/src/insightdock/modules/guide/`（GUIDE 是最下游模組：可讀其他模組，其他模組不得依賴它）。
>
> **切片**：GUIDE-1 階段軌與下一步（不用模型）→ GUIDE-2 對話與引用 → GUIDE-3 修改建議與套用 → GUIDE-4 拒絕與失敗處理。

路徑前綴：`/api/v1/projects/{project_id}/guide`。所有請求帶 `X-Demo-User`；非本專案成員一律 `404 not_found`（與「不存在」回應相同）。

---

## 1. 已決與暫定規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| G1 | 階段與下一步清單**用規則推算，不存**；不用模型，地端掛了、預算已達也照常回（FR-GUIDE-02、04） | 已決（ADR-010 §2.4） |
| G2 | 對話經 CORE 模型閘道；成員輸入與 GuideMessage 的 `sensitivity` 一律 `unknown`，所以 demo 只走地端；絕不改走外部 | 已決（ADR-010 §2.2） |
| G3 | 上下文：只取本專案、發問者讀得到、與目前階段相關的物件最新版；**最多 20 個物件、每個摘要最多 60 字、修改目標的單一欄位最多 1,500 字**；超過依「與目前階段相關」排序後截斷，並在回覆的 `notices` 註記「上下文已截斷」 | 暫定（AI科學家 T62 實測建議，ADR-010 §2.1 待確認；數字放設定檔） |
| G4 | 引用只能是**這次放進上下文的物件**（`context_refs` 的子集）；其他由伺服端剔除並標示 | 已決（ADR-010 §2.1） |
| G5 | `next_actions` 的 `action_id` 只能來自規則清單；`label`、`route` 由規則帶出，模型改不了 | 已決（ADR-010 §2.4） |
| G6 | **AI 唯一的寫入是產生建議**：GuideMessage（只新增，使用者可整串刪除，§2.6）與 EditProposal（只有 v1）。套用由人按、由擁有模組寫新版本，`created_by` 是按下套用的人 | 已決（ADR-010 §2.3、U3） |
| G7 | 可修改的物件只有三種草稿：KickoffSetup、TestPlan、`review_status=unreviewed` 的 Deliverable；**本輪實作 KickoffSetup 與 TestPlan**，Deliverable 等 DLVR-1 完成後接（PM 2026-12-21） | 已決（U2）；範圍依 PM |
| G8 | 拒絕分兩層：能力層（結構上寫不進判定、核可、決策、匯出）＋意圖層（地端模型分類，**失敗一律不放行**）。任何一層錯，都不會寫入決策 | 已決（ADR-010 §2.8） |
| G9 | 建立 GuideMessage 與（隱含的）EditProposal 屬「建立 v1」，**一律要 `Idempotency-Key`**；沒帶回 `422 validation_failed` | 已決（PM M3，CORE §3.0） |
| G10 | 同步等完整回覆，不串流；模型逾時 60 秒 | 已決（U4）；秒數暫定 |
| G11 | 「放棄」建議**不呼叫後端**：建議是固定的紀錄，放棄只是畫面收合（SRS §2.2「不寫入」）。代價：重新整理後，沒套用也沒過期的建議會再出現為 `pending`。要不要為「放棄」另寫紀錄，待確認（§7 #3） | 暫定 |
| G13 | 對話串**只有發起者本人看得到、刪得掉**，別人一律 404；刪除＝軟刪並清除內容，不影響已套用的研究物件與其 `source_proposal_ref`（§2.6） | 已決（使用者 2026-12-21；ADR-010 U1、ADR-004 A.10） |
| G12 | 重試＝再送一次同一句話（新的 `Idempotency-Key`）。失敗的 AI 回覆也存成 GuideMessage（帶 `status` 與 `error`），所以重新整理後看得到「當時失敗了」 | 暫定 |

---

## 2. 端點

### 2.1 `GET /guide/stage` — 階段軌與下一步（GUIDE-1，不用模型）

* **對應**：FR-GUIDE-01、02、03、04；feature 12「階段軌依路徑標出目前階段」「依專案狀態提示下一步」。
* **權限**：專案成員。
* **回應 200** `StageOut`：

```json
{
  "path": "one_to_hundred",
  "stages": [
    {"key": "plan", "label": "測試計畫", "status": "done", "route": "plan", "available": true},
    {"key": "precheck", "label": "AI 預檢", "status": "done", "route": "precheck", "available": true},
    {"key": "triage", "label": "證據判定", "status": "done", "route": "evidence", "available": true},
    {"key": "redesign", "label": "改版方案", "status": "current", "route": "redesign", "available": true},
    {"key": "compare", "label": "複測對照", "status": "upcoming", "route": "compare", "available": true},
    {"key": "deliver", "label": "交付", "status": "upcoming", "route": "deliverables", "available": true}
  ],
  "current_stage": "redesign",
  "summary": "目前在「改版方案」：方案已提交，等 PM 核可。",
  "waiting_for": {"who": "PM", "what": "核可改版方案"},
  "next_actions": [
    {"action_id": "act-redesign-approve", "label": "前往核可改版方案", "route": "redesign", "detail": "方案「…」待核可",
     "target": {"kind": "redesign_proposal", "id": "redesign_proposal_…", "version": 1}}
  ],
  "ai": {"status": "available", "reason": null, "checked_at": "2026-12-21T05:00:00Z"}
}
```

* **階段**：0→1 為 `kickoff 研究設定 → triage 證據判定 → direction 方向決策 → handoff 交接`（4 段）；1→100 為 `plan 測試計畫 → precheck AI 預檢 → triage 證據判定 → redesign 改版方案 → compare 複測對照 → deliver 交付`（6 段）。兩條路徑不混用。名稱依 PRD US-012（架構師 T67 統一用詞中，ADR-010 §2.4 的「改版核可、比較與決策」同一段）。
* `status`：`done`／`current`／`upcoming`。恰有一個 `current`（全部完成時 `current_stage=null`，最後一段仍為 `done`）。`available`＝這個階段的畫面本輪有沒有做（`false` 時前端標「尚未開放」）。
* **完成判準（讀取時推算，不存）**：

| 階段 | 完成判準 |
| --- | --- |
| kickoff | `Project.status=ready`（KickoffSetup 齊備且判定條件已確認） |
| plan | 專案有 `completeness=complete` 的 TestPlan |
| precheck | 專案有預檢 run 或預檢報告（略過預檢直接做人工測試，這一段維持未完成，下一步清單會說明可以略過） |
| triage | 至少一個候選問題有判定（Judgment） |
| redesign | 有核可的改版方案（`approval_state=approved`） |
| compare | 有 Comparison，且其採用決策（adoption Decision）存在 |
| deliver | 有 Deliverable 且有成功的匯出紀錄 |
| direction | 有 `decision_type=direction` 的 Decision |
| handoff | HNDF 已開新輪次（HNDF 未實作前一律未完成） |

* **`ai.status`**：`available`／`unavailable`／`budget_exhausted`。**不主動探測模型**（探測也是一次呼叫），而是依這個專案最近一次 guide 的模型呼叫結果推算：最近一次失敗→`unavailable`（`reason` 寫原因）、被預算擋→`budget_exhausted`、否則（含從未呼叫）→`available`。所以「不可用」要等第一次失敗後才會顯示；之後成功一次就恢復。
* **`next_actions[].target`（選填，N1，UIUX T75 §7.1）**：`{kind, id, version}`，指出「要做這件事的那個物件」，讓前端精準落到決策區（`route` 仍是頁面詞）。`kind` 用 §3.4 的列舉。**只指位置，不帶任何可執行動作**；判定、核可、決策仍由人在主內容按（能力層不變）。
  * 由**規則**依專案現況挑，不由模型給；該動作沒有單一對象（例如「建立測試計畫」「登錄真人觀察」）、或對象不唯一時為 `null`。對象不唯一時挑**最早建立**的那一個，並在 `detail` 說「還有 N 個」；`version` 一律是該物件目前**最新版**。
  * 對照：`act-triage-judge`→`issue`（最早一個未判定）、`act-redesign-approve`→`redesign_proposal`（最早一個待核可）、`act-adoption`→`comparison`、`act-kickoff-confirm`→`kickoff_setup`、`act-plan-complete`→`test_plan`、`act-deliver-export`→`deliverable`；其餘動作無 `target`。
  * 要實作時 `modules/guide/stage.py` 的 `Snapshot` 要多帶這些 ref（現在只帶數量）。
* **錯誤**：`401`（缺 `X-Demo-User`）、`404`（非成員）。

### 2.2 `GET /guide/messages` — 對話紀錄

* **對應**：FR-GUIDE-08（重新整理後對話仍在）。
* **查詢參數**：`thread_id`（選填；省略＝呼叫者的預設對話串 `thread_default_{user_id}`）、`limit`（預設 100，最多 500）。
* **回應 200** `{"thread_id": "...", "items": [GuideMessageOut, …]}`，**舊到新**。
* **權限**：專案成員，且只讀得到**自己發起**的對話串（G13）；讀別人的 `thread_id` 回 404，他案 404。

### 2.3 `POST /guide/messages` — 送出一句話並取得 AI 回覆（GUIDE-2、3、4）

* **對應**：FR-GUIDE-05～11、14～18。
* **標頭**：`Idempotency-Key`（必填，G9）。同鍵同內容重送回 `200` 與原本的兩則訊息，**不重新呼叫模型**；同鍵不同內容回 `409 version_conflict`。
* **請求** `SendMessageIn`（`extra=forbid`）：

```json
{
  "thread_id": null,
  "message": "成功條件改成 30 秒內完成年繳訂閱",
  "mode": "revise",
  "target_ref": {"id": "test_plan_…", "version": 1},
  "page": "plan"
}
```

  * `message`：必填，非空白，最長 2,000 字。
  * `mode`：`guide`（預設，回答與引導）或 `revise`（修改建議）。**由前端依畫面決定**（例如使用者在草稿頁用「請 AI 修改」入口送出）；伺服端不靠模型猜（§7 #1）。
  * `target_ref`：`mode=revise` 必填，指向要修改的草稿**最新版**；`mode=guide` 不得帶。
  * `page`：選填，目前所在畫面（用 `route` 的詞），只用來挑上下文的優先順序。
* **處理順序**：①成員檢查（先於冪等）→ ②寫使用者那則 GuideMessage → ③**拒絕分類**（地端模型；失敗＝不放行，狀態 `UNAVAILABLE`）→ ④若是決策請求，回拒絕訊息並結束（不組上下文、不產生建議）→ ⑤組上下文 → ⑥經閘道呼叫模型（逾時 60 秒）→ ⑦驗證與剔除（引用、動作、欄位、決策類鍵）→ ⑧存 assistant 的 GuideMessage（revise 時另存 EditProposal v1）。
* **回應 201** `SendMessageOut`：

```json
{
  "user_message": { "…GuideMessageOut，role=user…": "" },
  "assistant_message": {
    "message_id": "…", "thread_id": "…", "role": "assistant", "mode": "revise",
    "status": "DONE", "content": "建議把「成功條件」改為…",
    "citations": [{"id": "…", "version": 1, "kind": "test_plan", "label": "測試計畫 v1"}],
    "next_actions": [], "refusal": false, "redirect_route": null,
    "proposal_ref": {"id": "edit_proposal_…", "version": 1},
    "dropped": [], "notices": [], "call_id": "call_…", "error": null
  },
  "proposal": { "…EditProposalOut，status=pending，草稿本身沒有改…": "" }
}
```

  * `status`（assistant）：`DONE`／`PARTIAL`（有內容被剔除，`dropped` 逐項列出）／`REFUSED`／`UNAVAILABLE`／`BLOCKED_BUDGET`／`ERROR`。**這些是回覆的結果，HTTP 一律 201**（失敗的回覆也存下來，G12）；請求本身有問題才回 4xx。
  * `UNAVAILABLE`／`BLOCKED_BUDGET`／`ERROR` 時，assistant 訊息只有 `status`、`error`（原因），沒有內容、引用、建議；**沒有外部呼叫**。
  * `REFUSED` 時 `refusal=true`、`redirect_route` 是允許的頁面之一（`evidence`／`redesign`／`direction`／`adoption`／`deliverables`），`next_actions` 與 `proposal` 一律為空。另帶選填 `redirect_target: {kind, id, version}`（N2）：由**規則**依 `redirect_route` 與專案現況挑（同 §2.1 `target` 的對象與規則），**不是模型回的**；挑不出單一對象時為 `null`，前端退回總覽頁。只指位置，不帶動作。
* **錯誤**：

| 情境 | HTTP | `code` | 備註 |
| --- | --- | --- | --- |
| 缺 `Idempotency-Key` | 422 | `validation_failed` | `param=["Idempotency-Key"]` |
| `message` 空白或過長、`mode=revise` 沒帶 `target_ref`、`mode=guide` 帶了 `target_ref` | 422 | `validation_failed` | `param` 列欄位名 |
| `target_ref` 不是草稿三種之一，或 Deliverable 已審核 | 422 | `guide_target_not_editable` | 說明只能修改三種草稿；回應仍為 4xx、不呼叫模型。**SRS §3.3 寫成「回 DONE（無建議）」，兩者擇一待確認（§7 #2）** |
| `target_ref` 不存在、不屬於本專案、或不是最新版 | 422／409 | `reference_not_found`／`stale_version` | 最新版以外不給修改（避免對舊版產生建議） |
| 非成員 | 404 | `not_found` | |
| 同鍵不同內容 | 409 | `version_conflict` | |

### 2.4 `GET /guide/proposals/{proposal_id}` — 修改建議

* **對應**：FR-GUIDE-11、12、13。回 `EditProposalOut`（含推算的 `status`、伺服端帶出的 `before`）。非成員 404；不是修改建議的 id 也 404。

```json
{
  "id": "edit_proposal_…", "version": 1, "origin": "ai_draft",
  "target_ref": {"id": "test_plan_…", "version": 1},
  "target_kind": "test_plan", "target_label": "測試計畫", "instruction_ref": {"id": "…", "version": 1},
  "edits": [
    {"field": "success_criteria", "field_label": "成功條件", "before": "30 秒內找到年繳入口",
     "after": "30 秒內完成年繳訂閱", "reason": "照你的指示改寫", "citations": []}
  ],
  "status": "pending",
  "applied": null,
  "created_by": "module:guide", "created_at": "…"
}
```

  * `status`（**讀取時推算，不存**）：`pending`（目標最新版仍是 `target_ref`）／`applied`（目標某一版的 `source_proposal_ref` 指向這份建議，`applied` 帶 `{ref, confirmed_by, confirmed_at}`）／`stale`（目標最新版已不是 `target_ref`）。
  * `before` 由伺服端從 `target_ref` 那一版帶出，**不是模型填的**，也不存進建議。

### 2.5 `POST /guide/proposals/{proposal_id}/apply` — 套用（人工把關點）

* **對應**：FR-GUIDE-12、13；feature 12「請 AI 修改草稿須經確認才存成新版本」。
* **標頭**：不需要 `Idempotency-Key`（寫入層：靠 `expected_prev_version`；同一建議只能套用一次，重複回既有結果）。
* **請求** `{"expected_prev_version": 1}`：必填，使用者看到的目標版本。必須等於建議的 `target_ref.version`，**也必須是目標目前的最新版**。
* **做的事**：交給擁有該物件的模組寫成新版本（KickoffSetup→kick、TestPlan→plan；Deliverable 待 DLVR-1）：帶 `expected_prev_version`、跑模組自己的規則（例如 TestPlan 重算完整度、KickoffSetup 重算缺口與專案狀態）、新版本的系統欄位 `source_proposal_ref` 指回這份建議、`created_by`＝按下套用的人。前版保留不變。
* **回應 201**：`{"proposal": EditProposalOut(status=applied), "target": {"ref": {"id","version"}, "route": "plan", "created_by", "created_at"}, "reused": false}`。`target.route`（N5）是頁面詞（`plan`／`kickoff`／`deliverables`），由 `target_kind` 對照得出，前端用它導到修改後的頁面。
* **同一建議再次套用**：`200`，`reused=true`，**不產生新版本**，回原結果。
* **錯誤**：

| 情境 | HTTP | `code` |
| --- | --- | --- |
| 目標已被改過（最新版 ≠ `expected_prev_version`，或 `expected_prev_version` ≠ 建議的 `target_ref.version`） | 409 | `stale_version`（不寫入；畫面顯示「內容已更新，請重新產生建議」） |
| 建議不存在、非本專案、不是修改建議 | 404 | `not_found` |
| 建議修改後的內容不合擁有模組的規則（例如欄位型別不符） | 422 | `validation_failed`（`param` 列欄位名，不寫入） |
| 目標物件已不可修改（例如 Deliverable 已審核） | 409 | `invalid_state` |
| 缺 `expected_prev_version` | 422 | `validation_failed` |

* **套用不需要模型**：地端不可用或預算已達時照樣可以套用（套用只是把已經產生的建議寫成版本）。SRS §3.3 寫「套用停用」，兩者擇一待確認（§7 #4）。

### 2.6 對話串：列出與刪除（使用者 2026-12-21 決定；規則依 ADR-010 U1 與 ADR-004 A.10「刪除規則」）

**可見範圍**：對話串**只有發起者本人看得到、刪得掉**（發起者＝該串第一則訊息的 `created_by`）。同專案其他成員讀不到、列不出，也不能刪。

**`GET /guide/threads`** — 只列出**呼叫者自己**的對話串。回應 200 `{"items": [{"thread_id", "message_count", "last_at", "deleted_at"}]}`；已刪除的串仍列出（`deleted_at` 有值、`message_count` 為原筆數），內容已清空。

**`DELETE /guide/threads/{thread_id}`** — 刪除自己的一個對話串（整串，不逐則）。

* **權限**：只能刪自己的串。**別人的串、不存在的串、非專案成員，一律 `404 not_found`**（不回 403，避免洩漏別人有哪些對話串）。`module:*` 不得刪除（403 `permission_denied`，只對機器身分）。
* **請求**：無 body、不需 `Idempotency-Key`。重複刪除同一串：串已是「已刪除」狀態，回 200 且 `deleted_messages=0`（冪等）。
* **回應 200**：`{"thread_id", "deleted_messages": 12, "withdrawn_proposals": 1, "kept_applied_proposals": 2, "deleted_at"}`。
* **方式：軟刪＋清除內容**：該串每則訊息的 `content`、`context_refs`、`citations`、`next_actions` **實際清空**（內容不再存在於資料庫，不是只隱藏），加上 `deleted_at`、`deleted_by`（只能是本人）；只留 `message_id`、`thread_id`、`role`、`mode`、`proposal_ref`、`call_id`、時間等中繼資料。選軟刪不選硬刪，是因為 EditProposal 與已套用的版本要能回指。刪除後 `GET /guide/messages?thread_id=…` 回已清空的訊息（只有中繼資料）或前端不顯示；之後的上下文不含這些訊息。同一個 `thread_id`（例如預設串）之後再送訊息會開始新的串。
* **EditProposal**：
  1. **未套用**（`status` 為 `pending` 或 `stale`）的建議：一併清除 `edits` 內容並標 `withdrawn`，**不能再套用**（`POST …/apply` 回 `409 invalid_state`；`GET …/proposals/{id}` 回 `status=withdrawn`、`edits=[]`）。
  2. **已套用**（`applied`）的建議：**保留原樣**，因為它是已套用版本的來源依據。
* **已套用的版本不受影響**：目標物件（TestPlan、KickoffSetup）的 `source_proposal_ref` 照舊指向該 EditProposal，畫面仍顯示「AI 建議、某人確認」；從建議回指到的對話訊息只剩中繼資料（`instruction_ref` 解析得到訊息，但 `content` 為空）。目標物件的任何版本、數量都不變（測試比對）。
* **稽核**：寫一筆 AuditEntry，`kind=guide_thread_deleted`，只記**操作者、時間、`thread_id`、訊息數**，不記內容（沿用 `AuditRecord` 只存名稱不存內容的原則）。`ModelCallRecord` 本來就不含內容，不受影響。
* **失敗**：

| 情境 | 狀態碼 | `code` | 備註 |
| --- | --- | --- | --- |
| 缺 `X-Demo-User` | 401 | `authentication_failed` | |
| 非專案成員、專案不存在、串不存在、**串屬於別人** | 404 | `not_found` | 四種情況回應相同，不可區分 |
| `module:*` 身分 | 403 | `permission_denied` | |

* **刪除與進行中的回覆**：同步呼叫沒有「進行中」可刪；若刪除與同一串的新訊息同時送出，以先到者為準，後到的新訊息開新串（不處理競態，demo）。
* **BDD／測試（預計）**：feature 12 目前**沒有**刪除對話的 Scenario（SRS 缺口，交 SA 補）。測試覆蓋：只有發起者列得到、刪得掉，別人刪或讀一律 404；刪後訊息 `content`、`context_refs`、`citations`、`next_actions` 皆空（直接查儲存層確認內容真的不在）；pending 建議撤下且不能套用、applied 建議與目標物件版本、`source_proposal_ref` 不變；稽核只含操作者、時間、`thread_id`、訊息數；`ModelCallRecord` 筆數不變。

--- | --- | --- | --- |
| 缺 `X-Demo-User` | 401 | `authentication_failed` | |
| 非專案成員，或專案不存在 | 404 | `not_found` | 與不存在不可區分 |
| 串不存在（含已被刪光） | 404 | `not_found` | 重送刪除的結果；前端視為成功 |
| 刪別人的串 | 403 | `permission_denied` | 不產生任何變更；被拒請求進稽核紀錄（不含內容） |
| `module:*` 身分 | 403 | `permission_denied` | |

* **刪除與進行中的回覆**：同步呼叫沒有「進行中」可刪；若刪除與同一串的新訊息同時送出，以先到者為準，後到的新訊息開新串（不處理競態，demo）。
* **BDD／測試（預計）**：feature 12 目前**沒有**刪除對話的 Scenario（SRS 缺口，交 SA 補）。測試覆蓋：只能刪自己的串；刪後 `GET /messages` 為空；pending 建議刪除後 404；applied 建議保留且目標物件版本與 `source_proposal_ref` 不變；`ModelCallRecord` 筆數不變；稽核紀錄不含內容。

---

## 3. 物件形狀

### 3.1 `GuideMessageOut`

欄位依 A.10：`message_id`、`project_id`、`thread_id`、`role`、`mode`、`content`、`context_refs`、`citations`、`next_actions`、`refusal`、`redirect_route`、`proposal_ref`、`call_id`、`error`、`sensitivity`（恆為 `unknown`）、`created_by`（使用者 id 或 `module:guide`）、`created_at`；外加 §6 的 `status`、`dropped`、`notices`。

* `citations[]`／`context_refs[]` 回應時帶 `{id, version, kind, label}`（`kind`、`label` 由伺服端依物件補，方便前端畫 chip；**儲存的只有 `{id, version}`**）。引用 AI 觀察（Issue 的 `origin=ai_observation`）時 `label` 前綴「AI 觀察・不是證據」（FR-GUIDE-09）。
* `next_actions[]`＝`{action_id, label, route, reason, citations, target}`；`label`、`route`、`target` 由規則帶出（`target` 見 §2.1，選填）。
* `dropped[]`＝`{kind: citation|action|field|decision_key, detail, reason}`，**只列名稱與原因，不含被剔除的內容**。
* GuideMessage 只新增、不可修改；**使用者可刪除自己的整個對話串**（§2.6）：軟刪並清除 `content`、`context_refs`、`citations`、`next_actions`，只留中繼資料；沒有單則刪除與修改的端點。欄位 `deleted_at`、`deleted_by` 隨 A.10。

### 3.2 `EditProposalOut`

新增 `target_kind`（N4）：`kickoff_setup`／`test_plan`／`deliverable`，由 `target_ref` 指向的物件種類推得，**不靠解析 `target_label`**；`target_label` 只是顯示文字。

見 §2.4。儲存的 EditProposal（ADR-004 A.10）：共同信封（`created_by=module:guide`）、`origin=ai_draft`、`target_ref`、`instruction_ref`、`edits[{field, after, reason, citations}]`；`before`、`status`、`applied` 都是讀取時推算。

### 3.4 引用 `kind` 的列舉（N3）

`citations[]`、`context_refs[]`、`target`、`redirect_target` 的 `kind` 只會是下列 11 個值（等於 core 的 `object_kind` 名稱）；伺服端依物件種類補，**儲存的只有 `{id, version}`**：

`evidence`、`issue`、`test_plan`、`kickoff_setup`、`round`、`redesign_proposal`、`comparison`、`decision`、`deliverable`、`prototype_version`、`precheck_report`

* 上下文只會放這 11 種；其他種類（`judgment`、`project`、`edit_proposal`、`guide_message` 等）不放進上下文、不能被引用。要新增種類須同步更新此表與 UIUX 的 chip 對照；前端遇到未知 `kind` 顯示為不可點的標籤。
* `evidence` 再依 `Evidence.kind` 區分真人與 AI／市場／競品，前端 chip 樣式用另一個欄位 `evidence_kind`（引用 `evidence` 時帶，其他種類為 null）；AI 觀察（`Issue.origin=ai_observation`）仍依 FR-GUIDE 規則在 `label` 加前綴。

### 3.3 可修改欄位白名單

| 物件 | 可由 AI 建議修改的欄位 |
| --- | --- |
| TestPlan | `target_segment`、`research_question`、`core_tasks`、`sample_criteria`、`success_criteria`、`retest_threshold`（**不含** `prototype_version_ref`：引用不是文字欄位；也不含 `completeness`，由 plan 規則重算） |
| KickoffSetup | `segment`、`problem`、`alternatives`、`need_hypotheses`、`business_hypotheses`、`method`、`decision_criteria`（**不含** `gaps`、`criteria_confirmed_by`、`criteria_confirmed_at`：系統欄位） |
| Deliverable（本輪未做） | `body`、`requirements`（待 DLVR-1） |

**不可改**：Evidence、Judgment、Decision、Comparison、Round、RedesignProposal、PrototypeVersion、系統欄位與計算結果（U2）。

> 注意：`decision_criteria` 是「判定條件」，由研究員撰寫並**確認**（FR-KICK-05）。AI 建議修改後，套用會寫成新版本，新版本**不帶確認**（確認人與時間清空，專案狀態重新計算為 `awaiting_confirmation`），研究員要重新確認。這是 KICK 自己的規則，套用路徑直接沿用，GUIDE 不另外繞過。

---

## 4. 失敗與降級

| 情境 | 回覆 `status` | 面板顯示 | 備註 |
| --- | --- | --- | --- |
| 地端模型連不上、服務不可用、逾時（60 秒） | `UNAVAILABLE` | 「AI 目前不可用」＋重試；階段軌與下一步照常 | **不改走外部**；ModelCallRecord 記 `onprem`＋`error`（FR-CORE-12） |
| 拒絕分類失敗 | `UNAVAILABLE` | 同上 | 不放行（ADR-010 §2.8） |
| 案預算已達 | `BLOCKED_BUDGET` | 「本案模型預算已達上限，AI 暫停」 | 被擋的呼叫寫 `blocked_budget` 紀錄；人工流程、階段軌、套用照常 |
| 回覆含不在上下文的引用／不在清單的 `action_id`／不可改欄位／決策類鍵 | `PARTIAL` | 保留合規部分，逐項標被剔除的 | `dropped` 列出；不寫任何決策 |
| 回覆格式完全無法解析 | `ERROR` | 原因＋重試 | 不寫入任何東西 |
| 判為決策請求 | `REFUSED` | 拒絕卡＋導向按鈕 | 沒有任何寫入按鈕 |

**展示備援（回放模式）**：`model.client=replay`（設定或環境變數）時，閘道讀 `evals/recordings/demo-backup/` 的人工核對輸出代替模型；該呼叫的 `ModelCallRecord` 標示為回放（§6）。只用於現場出狀況時的切換，不是正式路徑。

---

## 5. 錯誤碼（沿用 CORE §4，新增一個）

| `code` | HTTP | 情境 |
| --- | --- | --- |
| `validation_failed` | 422 | 欄位或標頭缺漏、不合格 |
| `not_found` | 404 | 非成員、物件或建議不存在 |
| `reference_not_found` | 422 | `target_ref` 不存在或不屬本專案 |
| `stale_version` | 409 | 目標已被改過 |
| `version_conflict` | 409 | 同鍵不同內容 |
| `invalid_state` | 409 | 目標已不可修改 |
| `guide_target_not_editable` | 422 | **新增**：目標不是三種可修改的草稿（§2.3，SRS 寫法待確認） |

AI 回覆本身的失敗（`UNAVAILABLE` 等）不是 HTTP 錯誤，見 §4。

---

## 6. 對 ADR-004 A.10 的補充（需架構師確認）

| # | 補充 | 理由 |
| --- | --- | --- |
| 1 | `GuideMessage.status`（`DONE`／`PARTIAL`／`REFUSED`／`UNAVAILABLE`／`BLOCKED_BUDGET`／`ERROR`；user 訊息為 null） | A.10 只有 `error` 文字，前端與 FR-GUIDE-18 需要機器可讀的狀態。寫入當下由規則決定，不是會變的狀態，所以存入 |
| 2 | `GuideMessage.dropped[]`（`{kind, detail, reason}`）與 `notices[]`（例如「上下文已截斷」） | FR-GUIDE-18 要逐項標被剔除的內容與原因；只存名稱與原因，不存被剔除的內容（NFR-CORE-03） |
| 3 | `TestPlan`、`KickoffSetup`（以及之後的 `Deliverable`）加系統欄位 `source_proposal_ref`（選填，走 `computed=`） | A.10 已寫「套用後的新版本增加系統欄位」，此處落實；使用者與 API 不能填 |
| 4 | `ModelCallRecord` 標示回放（例如 `replay: bool`，預設 false） | 回放模式的呼叫不是真的模型呼叫，稽核要看得出來（NFR-GUIDE-01 不能把回放算成地端呼叫的證據） |
| 5 | 對話串：`thread_id` 由伺服端給（預設 `thread_default_{user_id}`），GuideMessage 受專案隔離，但**只有發起者本人讀得到**（使用者 2026-12-21，A.10 已寫入） | A.10 有 `thread_id` 但沒說誰建立、誰讀得到 |

---

## 7. 待確認

| # | 項目 | 對象 |
| --- | --- | --- |
| 1 | `mode` 由前端決定（`guide`／`revise`）：是否符合畫面？若畫面只有一個輸入框，要靠模型或規則自動判斷 guide／revise，這會多一次分類 | UIUX、PM |
| 2 | 要求修改不可改的物件時：回 4xx `guide_target_not_editable`（本檔）還是回 `DONE` 加說明、無建議（SRS §3.3） | PM、SA |
| 3 | 「放棄」建議要不要寫一筆紀錄（G11）；現行：不寫，重新整理後建議會再出現 | PM、UIUX |
| 4 | 地端不可用時「套用」要不要停用（SRS §3.3 寫停用；本檔因為套用不需要模型，不停用） | PM |
| 5 | 對話串可見範圍：**已決**，只有發起者本人看得到（§2.6、G13） | — |
| 6 | GuideMessage 刪除與可見範圍**已決**（§2.6）；仍待：保存期限、含機敏內容的保存規則（Q-005） | PM |
| 7 | 上下文上限與逾時數字（G3、G10）補進 ADR-010 | 架構師 |
| 8 | 1→100 階段名稱統一（SRS §6.2 #7，架構師 T67） | 架構師 |
| 9 | **N1～N5 的判斷（UIUX T75 §7.1）**：N1、N2、N4、N5 照提議收下；調整三處。(a) N1／N2 的 `target` 由規則挑、不由模型給，對象不唯一時取最早建立者（UIUX 若要「列出全部待辦」要另開清單，不是 `target` 的事）；(b) N2 的 `redirect_target` 不是從使用者那句話推，因為意圖層分類只回 `redirect_route`，讓模型指物件會多一個可被誘導的輸出；(c) N3 的 11 個 `kind` 照收，但 `judgment` 不在其中（判定不是 AI 管家會引用的物件，引用它沒有決策區可落點），另加 `evidence_kind` 供 chip 樣式 | UIUX、PM |
| 10 | 序列化相容：`target`、`redirect_target`、`target_kind`、`target.route`、`evidence_kind` 都是新增的選填欄位，不改既有欄位意義；`next_actions[].target` 為 `null` 與缺欄位兩者前端都要接受 | UIUX |
