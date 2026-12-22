# SURV 競品缺口、專家問卷與結果端點草案（SURV-1～8）

> **版本:** v0.1 草稿 | **任務:** T102（工程開發1） | **語域:** L3（工程）
>
> **模組邊界：提議**（代碼與邊界由架構師 T101 收斂）。
>
> **T107 對齊（依 A.12 第 20 點）**：`ResearchAdoption` 併入 `Decision`（`decision_type=research_adoption`、`outcome=adopted`），§2.6、§3.9 改寫（端點建立 Decision，刪除 `research-adoptions` 物件）；問卷連結用 core 的 `AccessLink`（`core/links`，20.3），§2.3 與 S2 改為引用 core 介面；「排進訪談大綱」引用 `InterviewGuide`（INTV，A.12 20.1）；`options_considered` 由本模組帶入；retry-onprem 冪等鍵加 `route_override`、`retry_of`（20.6）。
>
> **T102b 對齊（依 T99c 定案，A.12 第 19 點、ADR-006 §6）**：佇列改為依路由的 `cloud`／`local_gpu`；`surveys/{id}/review` 人審點為 `awaiting_kind=human_input`（`resume_payload`，不需 `decision_ref`、不產生 Decision）；`confirmation` 引用 CORE 共用檢查（422 `confirmation_required`／409 `confirmation_mismatch`）；`retry-onprem` 引用 CORE 通用端點；`GapAnalysis`、`OpenAnswerCluster`、`ResearchAdoption`、TaskType 對齊 A.12 第 19.4、19.8 點；可用真人證據＝`human_observation`＋`survey_response`。
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A.12](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) 第 1 點（`Evidence.kind=survey_response`）、第 3 點（`AccessLink`）、第 8 點（`Hypothesis`）；A.12 與 A.1～A.11 衝突以後者為準。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)——錯誤格式（§4）、冪等四層（§3.0）、`create_run`／`get_run`（§3.1、§3.2）、`resume_run`（§3.7）、`choose_fallback`（§3.8）、`list_versions`（§3.14）。本檔不重寫。
> * 需求：[07-SURV SRS](../18_srs/07-SURV-gap-survey-results.md)、[feature 17](../03_bdd/features/17-competitor-gap-expert-survey.feature)、[feature 18](../03_bdd/features/18-expert-survey-results.feature)、[ADR-014](../04_adr/ADR-014-external-participants-and-tokenized-links.md)、[ADR-011](../04_adr/ADR-011-external-community-data-acquisition.md)、[AI 規格 F05、F06](../ai/scope-expansion-ai-specs.md)、[畫面規格 N4、N5](../design/zero-to-one-expansion-screens-spec.md)。格式比照 [KICK-api-draft](./KICK-api-draft.md)。
>
> **狀態**：只有草案，無程式。路徑與狀態碼是提議。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| S1 | 外部端點群（`/api/v1/public/survey/{token}…`）與一般端點**分開授權**：只認權杖雜湊，不收 `X-Demo-User`，不產生使用者；一般端點收到問卷權杖當身分一律拒絕 | 已決（ADR-014 §3.2、§4） |
| S2 | 權杖：隨機（≥32 bytes，base64url）、DB 只存雜湊、原權杖只在建立回應出現一次；連結 `url` 由前端基底網址＋權杖組成（基底待部署定）。**建立、撤銷、驗證由 core（`core/links`）提供**，本模組呼叫之（A.12 20.3） | 已決（A.12 §3、20.3） |
| S11 | 假設的驗證去向：`Hypothesis.validation_plan=survey` 才進問卷草擬的候選；`interview_guide` 的假設由人排進 `InterviewGuide`（INTV 模組，A.12 20.1），本模組不建立訪綱；`none` 不處理 | 已決（A.12 20.1） |
| S3 | `AccessLink.target_ref` 綁定**已發布**的問卷版本，建立後不可改；問卷修改＝新版本，舊連結仍指舊版本 | 已決（A.12 §3） |
| S4 | 平台**不代寄**Email：沒有任何寄信端點與呼叫 | 已決（使用者 c） |
| S5 | 一條連結只收**一份**回覆；回覆為不可變的 `Evidence(kind=survey_response)` v1（不可由填答者修改） | 提議（ADR-014 §4 重評觸發：外部人要能改答案） |
| S6 | `survey_response` 算可用真人證據（`human_observation`＋`survey_response`，0→1 與 1→100 皆適用），`public_post` 不算；AI 人設不計入人數 | 已決（使用者 a；A.12 第 19.1 點） |
| S7 | 決策級人按動作（寄出問卷、採納研究結論）引用 **CORE 共用二次確認檢查**（A.12 第 19.6 點）：請求必帶 `confirmation:{acknowledged:true, shown_evidence_refs, unverified_count}`；缺或 `acknowledged`≠true → `422 confirmation_required`；與伺服端以規則重算的結果不符 → `409 confirmation_mismatch`；`confirmation` 不存成獨立欄位 | 已決（A.12 第 19.6 點） |
| S8 | 建立 v1 必帶 `Idempotency-Key`；改版本帶 `expected_prev_version`；Run 型任務走任務層冪等 | 已決（CORE §3.0） |
| S9 | 非成員、他案、不存在一律 404（一般端點）；外部端點無效／他案權杖一律同一個 404 | 已決 |
| S10 | AI 產物（`GapAnalysis`、`Survey` 草稿題目、`OpenAnswerCluster`）`origin=ai_draft`，不是證據；`sensitivity` 為計算結果；只有 `exportable` 走雲端；雲端失敗人可按「改用地端重試」 | 已決（D-006、使用者 d） |

**TaskType**（A.12 第 19.8 點已列）：`gap_analyze`、`survey_draft`（由 `survey_draft_graph` 編排；圖名不是任務種類）、`survey_cluster`。**佇列依路由決定、不依 task_type**（ADR-006 §6.1）：可外送→`cloud`；機敏或未知、或人按「改用地端重試」→`local_gpu`。

路徑前綴：`/api/v1`。

---

## 2. 物件形狀

### 2.1 GapAnalysis（提議；版本化；`origin=ai_draft`）

```
matrix:        [{feature, competitors:[{competitor_ref, status: has|partial|none|unknown, cited_refs[]}]}]
complaints:    [{theme, review_refs[], quote:{review_ref, text}}]          # text 為原文連續子字串
opportunities: [{opportunity_id, statement, basis:[{kind: matrix|complaint, ref}]}]
unavailable:   [{competitor_ref, reason}]                                  # 評價取不到者
```
非 `unknown` 的格必有 `cited_refs`。`sensitivity` 取輸入最嚴。

### 2.2 Survey（提議；版本化）

| 欄位 | 說明 |
| --- | --- |
| 共同信封 | `id`、`version`、`project_id`、`created_by`（`module:survey` 或人）、`created_at`、`sensitivity` |
| `title`、`intro` | 給專家看的標題與說明 |
| `status` | `draft`｜`published`；`published` 版本只能由人建立（`created_by`＝人），之後不可改 |
| `origin` | `ai_draft`（模組產生）｜`human`（人建立或編輯的版本） |
| `questions[]` | `{question_id, text, type: scale_5\|single\|multi\|open\|rank, options[], required, hypothesis_ref?, ai_inferred}`；`rank` 為提議題型 |
| `skipped[]` | `{hypothesis_ref, reason, cited_refs[]}`（證據充足而略過） |
| `response_sensitivity` | `unknown`（預設）｜`exportable`；發布時人設定 |
| `source_refs` | 依據的 `GapAnalysis`、`Hypothesis` 版本（構成任務層 `input_refs`） |

### 2.3 AccessLink（A.12 §3；歸 core，A.12 20.3）

本模組不自建連結表與權杖邏輯，只呼叫 core（`core/links`）的建立、撤銷、驗證；`persona_generate` 與本模組無關。欄位照 A.12：`link_id`、`project_id`、`purpose=survey_response`、`target_ref`（已發布問卷版本）、`token_hash`、`respondent_label`、`expires_at`、`revoked_at`、`revoked_by`、`created_by`（人）、`created_at`、`idempotency_key`。**推算（不存）**：`state`∈{active, expired, revoked, submitted}。

### 2.4 Evidence(kind=survey_response)（A.12 §1）

信封欄位＋ `access_link_ref`、`respondent_label`、`answers[{question_id, value}]`、`target_ref`（問卷版本，提議為明確欄位；A.12 只有 `access_link_ref`，可由連結推出）、`created_by=module:survey`、`sensitivity`（取 `Survey.response_sensitivity`）。

### 2.5 OpenAnswerCluster（提議；版本化；`origin=ai_draft`）

`{survey_ref, question_id, clusters:[{cluster_id, title, summary, response_refs[], quotes:[{response_ref, text}]}], unclustered_response_refs[]}`；人調整寫新版本（`created_by`＝人，`origin` 仍標 AI 整理並加 `edited_by`）。

### 2.6 採納研究結論＝Decision（A.12 20.2；已決）

不另立物件。使用 CORE 的 `Decision`：`decision_type=research_adoption`、`outcome`∈{`adopted`}、`evidence_ids`（≥1 筆通過可用證據函式，含 `survey_response`）、`target_ref`＝被採納的問卷版本集合中的一份（多份寫入 `basis_refs`，欄位名依 CORE `Decision` 契約）、`reason?`、`options_considered`（系統欄位，由本模組經 `computed` 帶入：`[{label:"採納"},{label:"不採納"}]`，對齊 FR-CORE-24 凍結卡片）、`pending_review_count`（系統算，不由請求帶）。寫入後不可改，要改另記新決策（FR-CORE-25）。

---

## 3. 端點

### 3.1 缺口分析（SURV-1）

* `POST /api/v1/projects/{pid}/gap-analyses`（`Idempotency-Key` 必填；202／重複 200 `reused=true`）。請求：`{"competitor_refs"?: [...], "review_batch_refs"?: [...]}`（省略＝專案內全部競品與評價證據）。回應：`{"run": {run_id, status, task_type:"gap_analyze", queue:"cloud"|"local_gpu"（依路由）}}`。
* `GET /api/v1/projects/{pid}/gap-analyses`、`GET …/{id}`（`?version=`）→ `GapAnalysis`（含 `unavailable` 與 `PARTIAL` 標示）。
* 錯誤：`409 invalid_state`（專案沒有任何競品資料；`message` 導向「手動新增競品或略過」）；`Run.error_code`：`cloud_model_unavailable`／`local_model_unavailable`／`model_output_invalid`／`timeout`／`budget_exceeded`。
* 評價與競品資料的匯入不在本模組：商店評價經 PAIN 的來源匯入入口（`source_importer`）進來，存為 `Evidence(kind=competitor)`；競品功能由 KICK-2 匯入。

### 3.2 草擬問卷（SURV-2；`survey_draft_graph`）

* `POST /api/v1/projects/{pid}/surveys/draft`（`Idempotency-Key` 必填；202）。請求：`{"hypothesis_refs":[…], "gap_ref"?: {…}, "instruction"?: "…"}`。回應：`{"run": {…task_type:"survey_draft", status}, "survey": null}`；完成後 `GET /runs/{id}` 結果含 `survey_ref`。
* `409 invalid_state`：沒有任何 `Hypothesis`（導向辯論或手動建立）。
* `POST /api/v1/projects/{pid}/surveys/{id}/review`：人審點。請求：`{"decision":"redraft"|"done", "instruction"?: "…", "expected_prev_version": n}`；run 必須 `AWAITING_HUMAN` 且 `awaiting_kind=human_input`（否則 `409 invalid_state`）；伺服端轉成 CORE `resume_run` 的 `resume_payload`（`decision`、`instruction`）；`redraft` → `round+1` 接續，前輪版本保留；`done` 結束圖。同 `(survey_id, version, decision)` 重送冪等。
* 中斷續跑：Worker 重啟後 run 由 checkpoint 恢復，不重複寫 `Survey` 版本（節點鍵 `run_id`＋節點＋輪次）。

### 3.3 讀取與人工編輯問卷（SURV-3）

* `GET /api/v1/projects/{pid}/surveys`、`GET …/{id}`（`?version=`）、`GET …/{id}/versions`（CORE `list_versions`）。
* `PUT /api/v1/projects/{pid}/surveys/{id}`：人編輯。請求：`{"title","intro","questions":[…],"skipped":[…], "expected_prev_version": n}`；寫新版本（`origin=human`、`created_by`＝操作者）；`status` 不可由此改成 `published`。對 `published` 版本編輯：`409 invalid_state`（請先 `POST …/{id}/new-draft`）。題數超過上限（假設 15）→ `422 validation_failed`，`param=questions`。`stale_version` 同 CORE。
* `POST /api/v1/projects/{pid}/surveys/{id}/new-draft`：由已發布版本開新草稿（`expected_prev_version`），舊版與其連結不受影響。
* **AI 提議修改（FR-SURV-07）**：不在本模組開端點。`Survey` 草稿登記為 GUIDE EditProposal 的合法目標（欄位白名單：`questions[].text/options/type/required`、`title`、`intro`）；套用時由本模組的 `PUT` 同一寫入路徑存新版本，並記 `source_proposal_ref`。見 GUIDE 擴充 API 草案（`GUIDE-shell-api-draft`，T102 另檔）。

### 3.4 發布問卷（SURV-3）

`POST /api/v1/projects/{pid}/surveys/{id}/publish`（`Idempotency-Key` 必填）

* 請求：`{"expected_prev_version": n, "response_sensitivity": "unknown"|"exportable"}`。
* 規則：只有人；題目≥1；寫 `status=published` 新版本（`created_by`＝操作者）；`response_sensitivity` 的設定寫人工紀錄；已發布再發布（版本沒變）回 200 原結果。
* 回應：`200/201 Survey`。錯誤：`422 validation_failed`（0 題）、`409 stale_version`。

### 3.5 產生連結／寄出問卷（SURV-4）

`POST /api/v1/projects/{pid}/surveys/{id}/links`（`Idempotency-Key` 必填）

* 請求：
```
{ "survey_version": n,
  "recipients": [{"respondent_label": "專家 A"}, …],
  "expires_in_days": 7,                                 // 可省；預設 7（假設，待確認）
  "confirmation": {"acknowledged": true, "shown_evidence_refs": [...], "unverified_count": 2} }
```
* 規則：`survey_version` 必須是 `published`；`recipients` ≥1、`respondent_label` 非空且同批不重複；缺 `confirmation` → `422 confirmation_required`；`created_by`＝操作者（人）；**不寄信**。
* 回應 `201`：`{"links":[{"link_id","respondent_label","url","expires_at"}]}`——`url`（含原權杖）**只在此回應出現一次**，之後只能撤銷重發。
* 錯誤：`409 invalid_state`（未發布）、`422 validation_failed`（0 收件人、0 題）。
* 冪等：同 `Idempotency-Key`＋同內容回原結果（**此時不再回原權杖**，只回 `link_id`，`url=null`＋提示重發；避免二次洩漏），內容不同 `409 version_conflict`。

其他：

* `GET /api/v1/projects/{pid}/surveys/{id}/links` → `[{link_id, respondent_label, state, expires_at, submitted_at?}]`（不含權杖）。
* `POST /api/v1/projects/{pid}/links/{link_id}/revoke`：寫 `revoked_at`／`revoked_by`；已撤銷重送 200 冪等。
* `GET /api/v1/projects/{pid}/surveys/{id}/collection` → `{sent, responded, pending, closed}`（回收進度；推算）。

### 3.6 外部填答端點群（SURV-5；無登入）

* `GET /api/v1/public/survey/{token}`
  * 200：`{"state":"open", "survey":{title, intro, questions:[{question_id, text, type, options, required}]}, "respondent_label"}`（**不含** `hypothesis_ref`、`skipped`、專案名、成員）；已填過：`{"state":"already_submitted"}`（200）。
  * `404 not_found`（無效／他案權杖，回應相同）；`410 link_expired`、`410 link_revoked`。
* `POST /api/v1/public/survey/{token}/responses`
  * 請求：`{"client_request_id":"<uuid>", "answers":[{"question_id","value"}]}`（`value`：量表為 1–5 整數、單選為選項 id、複選為 id 陣列、開放題為文字）。
  * 驗證：必答、選項存在、分數範圍、題目存在；不合 → `422 validation_failed`（`param`），不寫入。
  * 成功 `201`：`{"state":"submitted"}`（不回證據內容）；內部寫 `Evidence(kind=survey_response)` v1。
  * 冪等：同 token＋同 `client_request_id` 重送 → 200 原結果；同 token 不同 `client_request_id` 且已有回覆 → `409 already_submitted`。
  * 過期／撤銷 → 410；送出失敗（5xx）不寫入，前端保留答案以同 `client_request_id` 重試。
* 外部端點只有這兩支；**沒有**列出、讀專案、讀其他問卷的路徑。契約測試：以問卷權杖呼叫所有一般端點與其他問卷的外部路徑，全數被拒（FR-SURV-14）。
* 防濫用（速率限制、機器人）demo 不做；連結外流風險已知（ADR-014 §4）。

### 3.7 統計與回查（SURV-6）

* `GET /api/v1/projects/{pid}/surveys/{id}/results?survey_version=n`（程式計算；`PARTIAL` 時附 `collection`）。回應：
```
{ "respondent_count": 3, "sent": 3,
  "questions": [
    {"question_id","type":"scale_5","distribution":[{"value":1,"count":0,"percent":0.0},…],"summary_text":"…",
     "conclusion_id":"c1"},
    {"question_id","type":"single","options":[{"option_id","count","percent"}],"conclusion_id":"c2"},
    {"question_id","type":"rank","avg_rank":[{"option_id","avg_rank","n"}],"conclusion_id":"c3"},
    {"question_id","type":"open","cluster_ref"?: {…}}
  ] }
```
  `percent` 與人數由程式算；`summary_text` 是程式模板文字（例「2 位給 1–2 分」），不經模型。
* `GET /api/v1/projects/{pid}/surveys/{id}/results/conclusions/{conclusion_id}/responses` → `[{evidence_ref, respondent_label, answer, review_flag}]`；回傳數必須等於該結論統計所用回覆數。

### 3.8 開放題分群（SURV-7）

* `POST /api/v1/projects/{pid}/surveys/{id}/open-clusters`（`Idempotency-Key`；202）請求：`{"question_id":"q4","survey_version":n}`；一次一題；回 `run`（`task_type:"survey_cluster"`，queue 依路由）。回覆分級決定路由：`unknown`／`sensitive` 只走地端。
* `GET …/open-clusters?question_id=` → 最新 `OpenAnswerCluster`（標「AI 整理」；`quotes` 逐字比對通過）。
* `POST …/open-clusters/{id}/edit`：`{"op":"merge"|"split"|"rename", …, "expected_prev_version": n}`——`merge:{cluster_ids[], title}`、`split:{cluster_id, groups:[{title, response_refs[]}]}`、`rename:{cluster_id, title}`；寫新版本（`created_by`＝人）；每則回覆仍最多一群（違反 `422`）。

### 3.9 採納研究結論（SURV-8）

`POST /api/v1/projects/{pid}/decisions`（CORE 決策級端點，`decision_type=research_adoption`；`Idempotency-Key` 必填；本模組提供該類型的檢查與選項快照）

* 請求：`{"decision_type":"research_adoption","outcome":"adopted","target_ref":{"id","version"},"evidence_ids":[…],"reason"?: "…","confirmation":{"acknowledged":true,"shown_evidence_refs":[…],"unverified_count":n}}`。**不接受** `options_considered`、`pending_review_count`、決策者、時間（系統欄位，請求自帶回 422）。
* 規則：`decided_by` 必須是人（`module:*` 拒絕）；`evidence_ids` 中可用真人證據（`human_observation`、`survey_response`）數＝0 → `409 no_human_evidence`；`public_post` 或 AI 產物放進 `evidence_ids` → 422 `reference_type_invalid`（型別擋）；`pending_review_count`（證據 `review_flag` 待複核數）由系統算，>0 時 `confirmation.acknowledged` 必須為 true，否則 `422 confirmation_required`；與重算不符 `409 confirmation_mismatch`（CORE 共用檢查，A.12 19.6）。
* 回應 `201 Decision`。查詢走 CORE-8 決策紀錄（`GET /projects/{pid}/decisions?decision_type=research_adoption`）。
* 階段完成判準（供 GUIDE）：存在一筆 `decision_type=research_adoption` 的 Decision。

### 3.10 失敗後重試與改用地端

沿用 CORE：`POST /api/v1/runs/{run_id}/fallback`；雲端失敗後的「改用地端重試」引用 CORE 通用端點 `POST /api/v1/runs/{run_id}/retry-onprem`（A.12 第 19.7 點；說明見 [PERS-api-draft §3.6](./PERS-api-draft.md)），建立新 Run 進 `local_gpu`，本模組不另設路徑。冪等鍵為 `hash(project_id, task_type, sorted input_refs, route_override, retry_of)`（A.12 20.6）：連按同一個重試回傳同一個新 Run；對失敗的重試 Run 再按，`retry_of` 不同、可再開一個。

---

## 4. 與 SRS 的對照（驗收追溯）

| FR | 端點 | 備註 |
| --- | --- | --- |
| FR-SURV-01、02、03 | 3.1 | `unavailable`＝PARTIAL |
| FR-SURV-04、06、22 | 3.2 | graph；review |
| FR-SURV-05、07、08、09 | 3.3、3.4 | AI 提議改題目走 GUIDE |
| FR-SURV-10、11、12 | 3.5 | 二次確認；不寄信 |
| FR-SURV-13、14、15、16、17 | 3.6、3.5（collection） | 外部端點群、冪等 |
| FR-SURV-18、19 | 3.7 | 程式計算 |
| FR-SURV-20、23 | 3.8 | |
| FR-SURV-21、25 | 3.10、P（路由） | |
| FR-SURV-24 | 3.9 | |

---

## 5. 之後再做（只列名稱）

* 問卷結果匯出 CSV（歸 DLVR）。
* 外部填答者修改已送出答案（ADR-014 重評觸發）。
* 防濫用（速率限制、重複填答偵測）。
* 事件推播（回收進度即時更新；沿用 CORE run events，待 T101）。

---

## 6. 待確認與差異

| # | 項目 | 說明 |
| --- | --- | --- |
| 1 | 可用證據共用函式收 `human_observation`＋`survey_response`（0→1 與 1→100 皆適用）；DIRC 門檻、TRIA 判定由 T99c 對齊 | 已決（A.12 第 19.1 點）；對齊待 T99c |
| 2 | `GapAnalysis`、`OpenAnswerCluster` 已列入 A.12 第 19.4 點；`ResearchAdoption` 已併入 `Decision`（A.12 20.2，已決）；`Survey` 名稱照 A.12 第 12 點。`response_sensitivity`、題型 `rank`、`Evidence.target_ref` 為本檔提議欄位 | 名稱已決；欄位待 T101 併入 A.12 |
| 3 | 連結冪等重送是否重發原權杖：本檔提議不重發（`url=null`）；重發需撤銷再建 | 待 T101／UIUX |
| 4 | 外部端點的基底網址與 CORS／頁面（`/s/:token`）歸前端，API 以 `/api/v1/public/survey/{token}` 為準 | 待前端 |
| 5 | `confirmation` 已做成 CORE 共用檢查（A.12 第 19.6 點） | 已決 |
| 6 | 分級銜接：回覆預設 `unknown`，發布時人可標 `exportable`；商店評價／競品由資料負責人匯入時標 `exportable`（ADR-011 預設 `unknown` 的銜接）。資料負責人（demo）＝任一專案成員，改標寫 AuditRecord（A.12 第 19.2 點） | 已決（PM，A.12 第 19.2 點） |
| 7 | 商店評價匯入端點歸 PAIN 的 `source_importer`（路徑以 PAIN API 草案為準） | 跨模組 |
| 8 | 心跳（15 秒×3，假設）與失敗通知已由 ADR-006 §6.2 決定，CORE 欄位與通知待程式期；TaskType 已列 A.12 第 19.8 點 | 已決；實作待程式期 |
| 9 | 「寄出問卷」「採納研究結論」寫入決策紀錄的物件名由 T103 定 | 跨模組待決 |
| 10 | 與 T103 命名分歧：目前無（只用 A.12 名稱＋上述提議名） | — |
