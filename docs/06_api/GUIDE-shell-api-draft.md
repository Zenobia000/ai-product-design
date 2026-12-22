# GUIDE 外框與 AI 面板擴充端點草案（F17：GUIDE-5～9）

> **版本:** v0.1 草稿 | **任務:** T102（工程開發1） | **語域:** L3（工程）
>
> **模組邊界：提議**（F17 外框歸 GUIDE 或獨立成外框模組，由架構師 T101 收斂）。
>
> **依據與權威**：
> * 需求：[06-GUIDE SRS](../18_srs/06-GUIDE-ai-guide-stage-rail.md)（FR-GUIDE-19～30、§3.5）、[feature 29](../03_bdd/features/29-app-shell-save-and-versions.feature)、PRD v0.8 US-029。
> * 欄位：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) A.1（共同信封）、A.10（GuideMessage、EditProposal）、A.12（`Survey`、`ConceptBook` 在 A.12 尚未列入，見 §6）。
> * 使用者決定（2026-12-21 第二輪）：Q-007（面板可放決策按鈕、二次確認）、Q-008（角色名）、決定 b（AI 可提議修改問卷題目與概念書草稿）、決定 d（雲端失敗由人按「改用地端重試」）。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)（錯誤格式 §4、判重鍵 §3.0、`list_versions` §3.14、`choose_fallback` §3.8、`X-Demo-User`、他案一律 404）。本檔不重寫。
> * 既有端點：[GUIDE-api-draft](./GUIDE-api-draft.md)（`/guide/stage`、`/guide/messages`、`/guide/proposals/*`）。**本檔不改它**（它在 T68 分支另有未整合的修改，避免合併衝突）；本檔只列 F17 對它的**增量**，整合時由 T68 併回。
>
> **狀態**：路徑、狀態碼、錯誤碼是 GUIDE 擴充的提議；T68 的程式（`feat/guide-backend`）凍結在 GUIDE-1，本檔不影響它。
>
> **T107 補**：§2.6 決策回看問答（GUIDE-10，F15）；`options_considered` 依 A.12 第 20.2 點；二次確認、retry-onprem 的冪等鍵（A.12 20.6：`route_override`、`retry_of`）不變。
>
> **T102b 對齊（T99c 定案）**：二次確認＝CORE 共用檢查（19.6）；`retry-onprem` 統一為 CORE 通用端點（19.7）；面板輸入分級預設 sensitive（19.2）；概念書／問卷名稱照 A.12 第 12、13 點。
>
> **切片**：GUIDE-5 儲存狀態與版本紀錄 → GUIDE-6 三種角色 → GUIDE-7 決策按鈕與二次確認 → GUIDE-8 新增可修改對象 → GUIDE-9 階段軌新階段 → GUIDE-10 決策回看問答（F15，T107 補）→ GUIDE-11 批次階段端點（首頁，T107c）。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| S1 | GUIDE 本身**沒有寫入判定、核可、決策、發布、寄出的路徑**（能力層，沿用 ADR-010 §2.8 與 FR-GUIDE-14）。面板的決策按鈕只是「擁有模組既有端點」的入口；呼叫者是按下的人，`created_by` 是人 | 已決（使用者 Q-007；能力層沿用 ADR-010） |
| S2 | 按鈕由**規則**產生（`next_actions[].kind=decision_action`），模型不能新增、不能改按鈕內容；模型輸出中自創的按鈕剔除並標 `PARTIAL`（FR-GUIDE-24） | 提議 |
| S3 | 二次確認的內容（依據證據、未驗證事項）由**規則**算，不由模型寫；伺服端在決策級端點重算並比對（`confirmation`，**CORE 共用檢查**，A.12 19.6，§3.3） | 提議（§6 #2） |
| S4 | 角色由頁面路徑以規則對應，client 傳 `page.route`，伺服端查表；client 不能直接宣告角色 | 提議 |
| S5 | 角色顯示名（研究大師、設計大師、開發大師）由設定檔提供；API 只有 `role`∈{`research`,`design`,`dev`}，改名不改 API | 已決（使用者 Q-008） |
| S6 | 版本紀錄是 CORE `list_versions` 的通用入口，不為每個模組各做一份；摘要欄位最少 `id`、`version`、`created_by`、`created_at`、`review_flag`（CORE §3.14）加 `source_proposal_ref`（有則顯示「AI 建議、{確認人} 確認」） | 提議（CORE 目前只有原型版本的專屬路徑，見 §6 #1） |
| S7 | 「已儲存」不是伺服端狀態：以**寫入回應**為準（回 `version`、`created_at`）；伺服端不存「已儲存」旗標（衍生狀態不存，ADR-004）。另提供最近寫入的唯讀清單供外框顯示「最後儲存」 | 提議 |
| S8 | 新增可修改對象：`Survey`（未發布版本）、`ConceptBook`（最新版尚未被 PM 確認者）；欄位白名單見 §3.4；套用由擁有模組（SURV、CNPT）寫新版本，`created_by`＝按下套用的人 | 提議（白名單待確認，SRS §6.2 #19） |
| S9 | 路由依 ADR-010 §6.4：使用者輸入取專案「面板輸入分級」（預設 sensitive＝走地端，A.12 19.2；可勾「這則含機敏內容」）；專案為 exportable 且上下文全可外送時對話與拒絕分類可走雲端；不自動改走。「改用地端重試」出現在雲端失敗時（GUIDE 對話與被按鈕觸發的其他模組任務皆適用） | 已決（ADR-010 §6.4，架構師提議；設定入口待 PM） |

路徑前綴：`/api/v1`；以下路徑省略前綴。

---

## 2. 端點

### 2.1 `GET /projects/{pid}/versions/recent` — 外框「最近儲存」（GUIDE-5，FR-GUIDE-19）

專案內最近寫入的版本，新到舊；成員限定，他案 404。

| 查詢參數 | 說明 |
| --- | --- |
| `limit` | 預設 20，上限待確認 |
| `cursor` | 游標分頁（沿用 CORE 慣例） |

回 200：`items[]`＝`{object_kind, id, version, created_by, created_at, source_proposal_ref?}`；`last_saved_at`＝第一筆的 `created_at`（可為 null）。不含物件內文。

### 2.2 `GET /projects/{pid}/objects/{kind}/{id}/versions` — 版本紀錄入口（GUIDE-5，FR-GUIDE-20）

CORE `list_versions` 的通用 HTTP 入口（§1 S6）。`{kind}` 為版本化物件種類（`kickoff_setup`、`test_plan`、`survey`、`concept_book`、`prototype_version`、`deliverable` …；列舉由 CORE 維護）。

回 200：`items[]` 新到舊，每筆 `{version, created_by, created_at, review_flag, source_proposal_ref?, ai_assisted}`；`ai_assisted`＝`source_proposal_ref` 非空（推算，不存）。不存在、非本專案、非成員一律 404 `not_found`（與不存在不可區分）。

既有的 `GET /projects/{pid}/prototype-versions/{id}/versions`（CORE §8）與本端點等價，整合時擇一，見 §6 #1。

### 2.3 `GET /projects/{pid}/guide/stage` 的增量（GUIDE-6、7、9）

沿用既有端點，只加欄位；舊欄位不變。

| 增量欄位 | 說明 |
| --- | --- |
| `role` | `research`／`design`／`dev`；由查詢參數 `route`（目前頁面路徑，client 傳）查表得出（S4）。沒傳或查不到時回 `research` 並在 `role_source` 標 `default` |
| `role_label` | 顯示名（設定檔）：研究大師、設計大師、開發大師 |
| `stages[].optional` | bool；選用階段（痛點、辯論、問卷、概念書、原型）為 true（SRS §6.2 #17） |
| `stages[].status` | 既有值不變；選用階段只用「未開始／進行中／已完成」 |
| `next_actions[].kind` | `navigate`（前往頁面，既有）或 `decision_action`（決策按鈕，新） |
| `next_actions[].role` | 該動作所屬的角色（用於依角色過濾，FR-GUIDE-21） |
| `next_actions[].decision` | 僅 `kind=decision_action`：`{endpoint: {method, path}, requires_confirmation: true, confirmation_summary_path}`；`path` 指向**擁有模組**的端點（例：`POST /projects/{pid}/pain-selections`），不是 guide 端點 |

規則：`decision_action` 項目只在「該動作現在可做」時出現（例：有痛點群且尚無 `PainSelection`；問卷已確認但未發布）；出現條件由規則函式讀擁有模組狀態，不經模型。

### 2.3b `GET /api/v1/guide/stages?project_ids=…` — 批次階段（首頁用，GUIDE-11，FR-GUIDE-34；T107c）

首頁「最近專案」一次取得多個專案的階段（架構師 T101b，05 §9.1 邊界規則 1：INTK 不讀 GUIDE，前端直接呼叫本端點）。**不用模型**。

| 項目 | 規則 |
| --- | --- |
| 請求 | `project_ids` 逗號分隔，**一次最多 50 個**；超過 → 422 `validation_failed`（`param=project_ids`）；空 → 422 |
| 範圍 | 只回**呼叫者是成員**的專案；非成員、不存在、他案的 ID **一律略過、不報錯**（與「不存在」不可區分，不洩漏存在性）；`drafting` 專案只有建立者看得到，其他人略過 |
| 回 200 | `items[]`＝`{project_id, path, stage: {key, label, waiting_on}, partial?}`，順序同請求中保留下來的 ID；單一專案階段計算失敗該列 `stage=null` 並標 `partial=true`，其他列照常 |
| 與單專案端點 | 每列 `stage` 與 `GET /projects/{pid}/guide/stage` 的 `current`／`waiting_on` 同一份規則函式算出（不另寫一份） |
| 成本 | 一次呼叫、規則推算，不呼叫模型；P95 指標沿用階段軌（NFR-03，非模型回覆） |

### 2.4 `GET /projects/{pid}/guide/actions/{action_id}/confirmation` — 二次確認內容（GUIDE-7，FR-GUIDE-25）

按鈕按下後、確認視窗顯示前呼叫。**不呼叫模型**。

回 200：

```json
{
  "action_id": "adopt_pain:project-123",
  "title": "採納 2 個痛點",
  "shown_evidence_refs": [{"id": "ev-1", "version": 1, "kind": "public_post"}],
  "unverified_items": [{"text": "痛點群為 AI 分群，尚未經真人驗證", "source": "rule"}],
  "unverified_count": 1,
  "no_evidence_notice": null
}
```

- `shown_evidence_refs` 與 `unverified_items` 由擁有模組提供的規則函式算出（同一份函式也供決策級端點重算，§3.3）；沒有依據證據時 `shown_evidence_refs` 為空、`no_evidence_notice` 為「沒有依據證據」。
- `action_id` 不在目前規則清單 → 404 `not_found`；非成員 404。
- 每次呼叫重算，不快取。

### 2.5 面板被按鈕觸發的任務失敗：「改用地端重試」（GUIDE-7，FR-GUIDE-27）

GUIDE 不新增端點，沿用各模組共用的通用端點（PAIN、SURV、CNPT、PROT、INTK 皆引用；A.12 19.7 定案為 CORE 通用端點）：

`POST /api/v1/runs/{run_id}/retry-onprem`

| 規則 | 說明 |
| --- | --- |
| 前置 | 僅當 `Run.error_code=cloud_model_unavailable` 時接受，否則 409 `invalid_state`；呼叫者必須是人（`module:*` 拒絕） |
| 效果 | 建立**新的 Run**（`route_override=onprem`），記錄觸發者與時間；原 Run 不變。資料分級為 sensitive／unknown 的任務本來就只走地端，不會有此錯誤碼 |
| 面板 | `error_code=cloud_model_unavailable` 時顯示「改用地端重試」；系統不自動改走地端，也不自動重送雲端（ADR-003） |

地端能否勝任 opus 級任務（F07、F08）待 AI科學家（SRS §6.2 #15）。

### 2.6 決策回看問答（GUIDE-10，F15，FR-GUIDE-31～33；T107 補）

不新增端點，沿用 `POST /projects/{pid}/guide/messages`（GUIDE-api-draft §2.3），增量如下：

| 增量 | 說明 |
| --- | --- |
| 請求欄位 `decision_ref`（可選） | `{id, version}`：成員從決策清單或凍結卡片「問 AI」時帶入；沒帶時由模型判斷是回看問題，伺服端依問句比對決策清單（只在本專案決策內挑，不跨專案） |
| 上下文組裝 | 伺服端以發問者身分呼叫 CORE-8 的唯讀方法（FR-CORE-26）取得該決策（凍結版本）、固定版本的依據證據與理由，放進 `context_refs`；`decision_ref` 不屬本專案或非成員 → 404 `not_found` |
| 回應 | `citations` 必須包含該 `Decision`（`id@版本`）；卡片沒寫理由時回覆含「當時的紀錄沒有寫理由」類語句，`PARTIAL` 規則不變 |
| 能力限制 | 回看路徑沒有 `EditProposal`、沒有任何寫入；要求改決策 → 拒絕卡並導向「另記新決策」入口（決策不可改，FR-CORE-25） |
| 拒絕分類 | 「回看」不是「請 AI 做決定」，不得判為 `is_decision_request`（評估見 AI-GUIDE-04、AI-GUIDE-08） |

「當時的選項」由 `Decision.options_considered`（系統欄位，A.12 第 20.2 點）提供；回答可轉述當時的選項、被選者、理由與依據證據。

---

## 3. 物件形狀（增量）

### 3.1 `StageOut` 增量
見 §2.3。`role` 與 `role_label` 是頁面層資訊，**不存**。

### 3.2 `VersionSummary`

```json
{"version": 3, "created_by": "alice", "created_at": "2026-12-21T09:30:00Z", "review_flag": null, "source_proposal_ref": {"id": "prop-9", "version": 1}, "ai_assisted": true}
```

### 3.3 `confirmation`（決策級端點的請求欄位；CORE 共用檢查，A.12 19.6）

所有「人按下的記錄動作」端點（採納痛點、採納待驗證假設、寄出問卷、採納研究結論、確認概念書、選視覺提案並產出原型、送去測試，以及 1→100 的採納改版、開始內測…）共用：

```json
"confirmation": {"acknowledged": true, "shown_evidence_refs": [{"id":"ev-1","version":1}], "unverified_count": 1}
```

| 情況 | 回應 |
| --- | --- |
| 沒帶 `confirmation` 或 `acknowledged` 不是 `true` | 422 `confirmation_required`，不寫入 |
| `shown_evidence_refs` 或 `unverified_count` 與伺服端以規則重算的結果不一致（確認後資料已變） | 409 `confirmation_mismatch`，不寫入；回應內含最新的確認內容，前端重新顯示視窗 |
| 呼叫者是 `module:*` | 403 `forbidden`（沿用 CORE） |
| 一致 | 照端點本身規則寫入，`created_by`＝呼叫者 |

檢查由 **CORE 共用**（T99c 定案，A.12 19.6）：各模組決策級端點與 GUIDE §2.4 都呼叫同一個 CORE 檢查，依「擁有模組註冊的依據函式」重算；`confirmation` 不存成獨立欄位。

### 3.4 新增可修改對象的白名單（GUIDE-8，S8）

| `target_kind` | 條件 | 可改 `field` | 套用者 |
| --- | --- | --- | --- |
| `survey` | 最新版 `status=draft` | `questions[i].text`、`questions[i].options` | SURV 服務 |
| `concept_book` | 最新版 `confirmed_by` 為空 | `sections[key].body` | CNPT 服務；套用後重跑引用與數字檢查，不合格 → 409 `invalid_state`、不寫入 |

不開：`hypothesis_ref`、`skip` 紀錄、`status`、`unverified`、`cited_refs`、`feasibility`、`similarity_report`、系統欄位與計算結果、決策類鍵（`outcome`、`decision`、`verdict`、`approved`、`review_status`）。白名單外的建議被剔除並標 `PARTIAL`。

既有端點的增量：`EditProposalOut.target_kind` 列舉加 `survey`、`concept_book`；`apply` 回應的 `target.route` 指向對應頁面；已發布的問卷、已確認的概念書回 409 `invalid_state`，訊息導向「先存成新草稿」。

---

## 4. 失敗與降級

| 情境 | 行為 |
| --- | --- |
| 地端不可用、逾時、預算已達 | 沿用 GUIDE-api-draft §4；階段軌、版本紀錄、最近儲存、決策按鈕的確認內容**照常**（都不用模型） |
| `GET .../confirmation` 時擁有模組不可讀 | 502 `upstream_unavailable`（新）；按鈕停用並說明，不可略過確認 |
| 寫入失敗（網路、服務） | 外框顯示儲存失敗與重試，輸入不丟（前端責任）；重送靠 `Idempotency-Key` 不產生第二筆 |
| `stale_version` | 外框顯示「內容已被更新」，不顯示已儲存（FR-GUIDE-19） |

## 5. 錯誤碼

沿用 CORE §4 與 GUIDE-api-draft §5。`confirmation_required`（422）、`confirmation_mismatch`（409）由 CORE 共用檢查定義（A.12 19.6）。本檔新增（提議）：`upstream_unavailable`（502）。

---

## 6. 待確認與差異

| # | 項目 | 類型 |
| --- | --- | --- |
| 1 | CORE 目前只有原型版本的專屬版本紀錄路徑（CORE §8）；本檔 §2.2 提通用路徑 `GET /projects/{pid}/objects/{kind}/{id}/versions`。要通用化或維持各模組專屬路徑，待 T101 | 待決 |
| 2 | 已由 T99c 定案（A.12 19.6／19.7），見上文 | 已決 |
| 3 | `Survey`、`ConceptBook` 名稱與欄位以 A.12 第 12、13 點為準；與 [SURV API 草案](./SURV-api-draft.md)、[CNPT API 草案](./CNPT-api-draft.md) 欄位若有差異，由各草案 §6 列出 | 已決（名稱）；欄位待併入 |
| 4 | 已由 T99c 定案（A.12 19.6／19.7），見上文 | 已決 |
| 5 | 角色對應頁面的表與是否允許手動切換角色（SRS §6.2 #18）；`route` 由 client 傳是否足夠（可被偽造但只影響建議的類型，不影響權限） | 待決 |
| 6 | `GET /versions/recent` 的 `limit` 上限、保存期限（Q-005） | 待確認 |
| 7 | 與 GUIDE-api-draft（T68 分支）的合併：本檔是增量，整合時 `StageOut`、`EditProposalOut` 由 T68 併入 | 待整合 |

## 7. 與 SRS 的對照（驗收追溯）

| FR | 本檔位置 |
| --- | --- |
| FR-GUIDE-19 | §2.1、§4（寫入回應即已儲存，S7） |
| FR-GUIDE-20 | §2.2、§3.2 |
| FR-GUIDE-21、22 | §2.3（`role`、`role_label`） |
| FR-GUIDE-23 | S1、既有 `POST /guide/messages` 的拒絕卡（GUIDE-api-draft §2.3） |
| FR-GUIDE-24 | §2.3（`next_actions[].kind=decision_action`）、S2 |
| FR-GUIDE-25 | §2.4 |
| FR-GUIDE-26 | §3.3 |
| FR-GUIDE-27 | §2.5 |
| FR-GUIDE-28、29 | §3.4 |
| FR-GUIDE-30 | §2.3（`stages[].optional`） |
| FR-GUIDE-31、32、33 | §2.6 |
| FR-GUIDE-34 | §2.3b |
