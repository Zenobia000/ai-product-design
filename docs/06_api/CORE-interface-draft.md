# CORE 對外介面草案

> **版本:** v0.2 | **更新:** 2026-12-21 | **狀態:** 草稿（T02、T02c） | **OpenAPI 定義:** 無（尚未選技術棧）
>
> **用途**：定義 CORE 共用能力（[SRS 00-CORE](../18_srs/00-CORE-core-shared-capabilities.md)，CORE-1~4）對其他模組公開的**操作**。工程開發1 定介面，工程開發2 與各模組消費。
>
> **語域**：L3 工程語言，業務詞見 SRS §1.4。
>
> **層級**：操作、輸入輸出欄位、錯誤／失敗行為。本檔不綁 URL；T23 實作的 HTTP 對應見 §8（URL 是提議）。技術棧已由 ADR-009 定案（FastAPI＋Pydantic）。
>
> **依據與狀態**：欄位名稱依 [ADR-004](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)；其欄位清單尚未核定（D1），**本檔所有欄位名皆為草案**，以架構師 T01 為準，確認後全文替換。ADR-001~008 全為「提議中」，本檔寫「依 ADR-xxx」處都不是既定決策。demo 範圍（使用者決定）：只用去識別化種子資料、單一模型路由、地端標「假設」。

---

## 1. 設計約定

| 項目 | 約定 | 依據／狀態 |
| :--- | :--- | :--- |
| 欄位命名 | `snake_case` | 範本 06 慣例 |
| 時間 | ISO 8601 UTC | 範本 06 慣例 |
| 隔離 | 每個操作的呼叫者身分與 `project_id` 由介面層解出，**不由呼叫者在 payload 自填角色** | FR-CORE-01；解出機制待確認（ADR-005 Supabase Auth 為提議） |
| 引用 | 只用 ID，不複製他物件內容 | ADR-004 規則 2 |
| 寫入 | 不修改任何既有版本；只新增版本與紀錄 | FR-CORE-05、SRS §2.3 |
| 錯誤形狀 | 見 §4；錯誤碼為草案 | 範本 06 §3 |
| 同步／非同步 | 受理為同步回應，執行為非同步（以 §3.2 查狀態） | FR-CORE-09(a) |

### 1.1 共通物件欄位（草案）

所有研究物件必含（ADR-004 規則 1）：

| 欄位 | 說明 | 狀態 |
| :--- | :--- | :--- |
| `schema_version` | 契約版本 | 依 ADR-004 |
| `project_id` | 所屬專案 | 依 ADR-004 |
| `id` | 物件 ID（跨版本不變） | ADR-004 附錄 A.1 |
| `version` | 版本號，從 1 起遞增整數 | 附錄 A.1；遞增整數為假設，版本號規則待確認 |
| `prev_version` | 前一版版本號，首版為空 | 附錄 A.1 |
| `created_by` | 建立者：人（使用者 ID）或模組（`module:<代號>`） | 附錄 A.1 |
| `created_at` | 建立時間 | 附錄 A.1 |
| `sensitivity` | 資料標籤，預設 `unknown` | 附錄 A.1 |
| `review_flag` | `none`／`pending_review`，預設 `none`；改動一律寫成新版本 | 附錄 A.1（D2） |
| `idempotency_key` | 建立層冪等鍵（建立 v1 時帶入的 `Idempotency-Key`）；寫入層不另帶鍵，以 `id`＋`version` 唯一約束為準 | 附錄 A.1 |

> **欄位名權威**：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)（架構師；以整合分支上的最新版為準）。引用一律用 `*_ref`（內容為「ID＋版本」）；清單型引用保留 `evidence_ids`。本檔不另定欄位，只引用。

### 1.2 enum 與引用形狀（草案）

- **ref 的 JSON 形狀**：`{"id": "…", "version": 3}`（ADR-004 提議）。本檔先前寫的「`id`＋`version`」都指這個形狀；清單型引用 `evidence_ids` 的每個元素同形。
- **推算值與存入欄位**：**推算值**（API 讀取時計算、不寫入契約）：`missing_fields`、`PrototypeVersion` 的 `approval_status`、`RedesignProposal` 的 `status`、`Issue` 的 `verdict`、`Comparison` 的 `decision_ref`（ADR-004 T38／T55，提議中）；Run 的 `available_actions` 也是推算值（見 §3.8）。**存入的欄位**：`gaps`（KickoffSetup，A.3）與 `Project.status`（含 `awaiting_confirmation`，A.2）。`LOCKED`／`SUPERSEDED` 屬 PLAN，以 ADR-004 為準，本檔不列。

| enum | 值 | 依據 |
| :--- | :--- | :--- |
| `status`（Run） | `RUNNING`／`AWAITING_HUMAN`／`DONE`／`PARTIAL`／`ERROR`／`BLOCKED_BUDGET` | SRS §2.2；名稱為假設，與 LangGraph 內部狀態對應待確認（ADR-002、SRS §6.2 #5） |
| `sensitivity` | `exportable`（可外送）／`sensitive`（機敏）／`unknown`（未知，視同機敏；預設） | ADR-003 三級假設（提議）；分級表待確認（Q-004） |
| `analysis_mode` | `onprem`（地端）／`external`（外部）／`manual`（人工） | BDD 07；demo 單一路由，`external` 暫不實際使用 |
| `decision_type` | `direction`／`approval`／`adoption`／`deliverable_review` | ADR-004 附錄 A.5 |
| `outcome`（依 `decision_type`） | `direction`：`proceed`／`pivot`／`need_evidence`／`stop`；`adoption`：`adopt`／`adjust`／`defer`／`end`（「不採用」記為 `defer`）；`approval` 與 `deliverable_review` 的值依附錄 A.5 | ADR-004 提議；0→1 與 1→100 決策詞分兩套，不混成單一列舉 |
| `Project.status` | `draft`／`awaiting_confirmation`／`ready` | ADR-004 提議（採 KICK 草案命名） |
| `Evidence.kind` | `human_observation`／`ai_observation`／`market`／`competitor`；地端另記在 `analysis_mode=onprem`，不是 kind | ADR-004 提議；`privacy_status` 重新列入（§3.3.1） |
| `review_flag` | `none`／`pending_review` | 附錄 A.1、D2（新增狀態版本）；Evidence 另有 `retracted` |

---

## 2. 權限模型（草案）

| 角色／授權 | 說明 | 狀態 |
| :--- | :--- | :--- |
| 專案成員 | 可讀寫所屬 `project_id` 內的物件與 run；demo **不分角色**（使用者決定 2026-12-21，見 §2.1） | FR-CORE-01 |
| 他案成員 | 對本案任何操作一律拒絕 | FR-CORE-01、NFR-CORE-01 |
| 匯出（證據匯出） | 專案成員可匯出、非成員不可；沒有獨立的匯出授權開關（使用者 2026-12-21 決定），「未授權匯出」＝他案成員，已被專案隔離涵蓋 | FR-CORE-02 |
| 資料負責人 | 設定 `sensitivity`；demo 不分角色，暫由專案成員設定 | 暫定，待確認（Q-004） |
| 人工核可角色 | demo 不分角色：CORE 只驗「專案成員且為人」。進真案後依消費模組指定角色（例：PM 核可複測版本），CORE 屆時只驗「是被指定的角色」，不寫死角色名 | SRS §3.2；使用者決定 2026-12-21 |

NFR-CORE-01 的測試帳號至少：同專案兩個成員、他案成員。「不分角色」含匯出：專案成員可匯出、非成員不可（FR-CORE-02）。

### 2.1 demo 的權限（已決定，供 PLAN、KICK 等模組引用）

> 使用者決定（2026-12-21）：demo **不分角色**，同專案成員都能讀寫，只做專案隔離。

- 權限判斷只有一條：呼叫者是否為 `project_id` 的成員。是，則可讀、可寫（建立物件、新增版本、送出 run、記決策）；否，則一律拒絕。
- 每個請求由介面層解出「使用者身分＋`project_id`」；不接受 payload 自填角色。
- **他案帳號讀取成功次數為 0**（FR-CORE-01、NFR-CORE-01）。測試至少需要：同專案兩個帳號、他案一個帳號。匯出同樣只驗專案成員（FR-CORE-02）。
- 「人工」動作（核可、確認判定條件、判定）的操作者必須是人，不得是 `module:*`（ADR-004 附錄 A）。
- 無權限的回應格式見 §4.1（`permission_denied`／`not_found`），被拒絕的請求不產生資料變更。
- 進真案後是否分角色：未決定，不在 demo 範圍；`ProjectMember.role`（附錄 A.2）改為選填，demo 不使用。

---

## 3. 操作定義

> 格式：**輸入**／**輸出**／**失敗與權限**／**冪等**。每個操作標出對應的 CORE FR 與切片。

### 3.0 冪等與判重（四層，各自適用範圍）

> 架構師定案（ADR-004 規則 6，分支 `docs/adr-contract-and-privacy-fixes`，742a2bf；ADR 仍為提議中）。建立新物件時還沒有 `id`，寫入層鍵判不出重複，因此分四層，**各管不同的操作，不互相取代**。

| 層 | 適用操作 | 判重鍵 | 命中／衝突時 |
| :--- | :--- | :--- | :--- |
| 任務層 | 有輸入的工作：`create_run`（預檢、地端分析等，§3.1） | `project_id`＋`task_type`＋排序後 `input_refs` 取雜湊；**不含 `run_id`**，不需 client 鍵 | 回傳原 run（`reused=true`） |
| 建立層 | 建立新物件 v1：專案、證據、計畫、原型版本、輪次等（§3.13、§3.3.0） | client 端 `Idempotency-Key`（前端每次送出表單產生一個 UUID）；唯一性 = `project_id`＋物件種類＋鍵。`create_project` 尚無 `project_id`，作用域改為呼叫者＋鍵（本草案補充，待架構師確認） | 同鍵：回傳既有物件（同內容）；同鍵不同內容：`409 version_conflict` |
| 寫入層 | 改既有物件（新增版本） | 不另帶鍵；靠 `id`＋`version` 唯一約束。請求須帶**預期前版**（`expected_prev_version`）；前版不是最新就拒絕（`stale_version`） | 撞到 `id`＋`version` 唯一約束：一律回 `stale_version`（請重新讀取後再存；同一個儲存請求重送且前次已成功，則回傳既有新版本） |
| 流程節點層 | 流程節點恢復時重跑 | `run_id`＋節點 ID＋輪次（不變，ADR-002） | 副作用不重複產生結果 |

- 為何建立層用 client 鍵、不用內容雜湊：使用者合理地會用相同內容建立兩個不同物件（例如兩個同名專案），內容雜湊會誤判成重複；client 鍵在「同一次提交」內重用，才能區分「重複送出」與「刻意再建一個」。
- 為何任務層不用 client 鍵：任務重複觸發（Worker 重投、頁面重新整理）時前端不一定持有同一個鍵，且同輸入同任務本來就該只有一份結果（FR-CORE-08）。
- 單一請求只適用一層。
- **已決定（PM，M3）**：建立新物件（v1）時**一律要帶 `Idempotency-Key`**，沒帶回 `validation_failed`（`param=["Idempotency-Key"]`），與 ADR-004 A.1 一致。module（Worker 任務）建立的結果不要求 client 鍵，走節點層鍵。
- **待確認**：建立層鍵的保留期限（範本 06 為 24 小時）；`create_project` 的作用域（目前＝呼叫者＋鍵）。

### 3.1 `create_run` — 建立 run（受理）

- **對應**：FR-CORE-08、FR-CORE-09(a)、FR-CORE-01 ｜ CORE-1
- **輸入**：`project_id`、`task_type`（任務種類，由消費模組定義）、`input_refs`（輸入物件的 ref 清單，每個 `{"id","version"}`）、`sensitivity`（缺省視同 `unknown`）。
- **輸出**：`run_id`、`status`（受理後為 `RUNNING`）、`reused`（布林，true＝命中冪等，回傳的是既有 run）。
- **權限**：呼叫者須為 `project_id` 成員，否則拒絕並記錄，**不產生 run**（SRS §3.3）。
- **冪等**：任務層，見 §3.0。鍵 = `project_id`＋`task_type`＋排序後 `input_refs` 取雜湊。
  - 任務層鍵**不含 `run_id`**（受理前還沒有 `run_id`），格式見 ADR-004 規則 6（提議中）。
  - 命中既有鍵：回傳原本的 `run_id`，`reused=true`，不新建；沒命中才建立新 run。
  - 相同鍵重複送出（含 Worker 重投）：不新建，回傳既有 run，`reused=true`；專案內該任務結果數為 1（FR-CORE-08）。
- **失敗**：
  - 預算已達：不用錯誤碼，以 run 狀態 `BLOCKED_BUDGET` 表示（受理但不入佇列），回傳停止原因；人工流程不受影響（FR-CORE-13）。預算數值待確認（Q-005）。
  - 參數缺失（含 `input_refs` 為空）：`validation_failed`；輸入物件不存在或不屬本專案：`reference_not_found`。都不產生 run。

### 3.2 `get_run` — 查 run 狀態與進度

- **對應**：FR-CORE-09、FR-CORE-14(a)、FR-CORE-16 ｜ CORE-1
- **輸入**：`run_id`。
- **輸出**（欄位名照 ADR-004 附錄 A.7）：`status`、`progress`（**文字**：目前步驟名稱，不給百分比，因為 LLM 任務無法誠實估算）、`error_reason`（`ERROR` 時必非空）、`awaiting_role`／`awaiting_target_ref`（`AWAITING_HUMAN` 時必填：等哪個角色核可哪個版本；demo 不分角色，`awaiting_role` 可空待確認）、`partial_reasons`（`PARTIAL` 時必非空：逐項未達原因）、`fallback`（`retry`／`manual`／`none`：失敗後使用者的選擇，見 §3.8）、`result_refs`（結果物件 ref，`DONE`／`PARTIAL` 時；已在附錄 A.7）。`ERROR` 時可選的動作固定為重試或改走人工（回應附推算的 `available_actions`，不存進 run），地端不可用時**不含**外部選項。
- **權限**：僅 run 所屬專案成員；他案成員拒絕且不洩漏 run 是否存在（回應與「不存在」不可區分，待確認是否採此做法）。
- **不變量**：`status` 只會是 §1.2 列舉值；`PARTIAL` 不得顯示為成功，且不觸發只在 `DONE` 才允許的下游動作（FR-CORE-16(c)）。

### 3.3 `write_object_version` — 結果落地（寫入版本化物件）

- **對應**：FR-CORE-03、FR-CORE-05、FR-CORE-11(c)、FR-CORE-04 ｜ CORE-1、CORE-2
- **輸入**：物件本體（含 §1.1 共通欄位；`id` 缺省表示新建、帶值表示新增版本）、`analysis_mode`（模型產出時必填，標「地端」或「人工」）、`evidence_ids`（引用證據）、血緣欄位（§3.3.1）。
- **輸出**：寫入後的 `id`＋`version`。
- **規則**：
  - 新增版本時 `version` 大於前版，`prev_version` 指向前版，**前版內容與指標不變**（FR-CORE-05(a)(b)）。
  - 引用的 ID 必須存在（引用完整性，ADR-004 §4 負面後果），否則 `reference_not_found`。
  - 結果物件必含 `project_id`、`version`、`evidence_ids`（CORE-1 DoD）。
- **冪等與併發**：寫入層鍵 `id`＋`version`（唯一約束，最後一道防線）。新增版本（帶 `id`）時請求須帶 `expected_prev_version`；它不是最新版就拒絕（`stale_version`），避免兩人同時存檔互蓋（§3.0）。建立（無 `id`）改帶 `Idempotency-Key`。同一個儲存請求重送（前次其實已成功）：回傳既有版本，不建立第二份；撞到 `id`＋`version` 唯一約束但內容不同：一律 `stale_version`，不覆寫。
- **失敗與權限**：非本專案成員拒絕；缺必要欄位拒絕並逐項列出。
- **待確認**：不可變由資料庫約束、應用層或兩者共同保證（ADR-004、ADR-005）。

#### 3.3.0 版本寫入契約（可被引用的段落）

給 PLAN 等模組引用：最小操作只有兩個，從 v1 起就不可變。

| 操作 | 輸入 | 輸出 | 失敗 |
| :--- | :--- | :--- | :--- |
| 建立 v1 | `project_id`、物件本體（§1.1 欄位，`id` 由系統產生、`version=1`、`prev_version` 為空） | `id`＋`version` | `permission_denied`、`validation_failed`、`reference_not_found` |
| 依 ID＋版本讀取（`get_object`，§3.4） | `id`、`version`（缺省取最新） | 物件本體 | `permission_denied`、`not_found` |

- 引用只用 ID（`id`＋`version`），不複製內容。
- 重複送出：**建立 v1**（尚無 `id`）用建立層的 `Idempotency-Key` 標頭判重（§3.0）；**已有 `id` 後的寫入**才用寫入層唯一約束 `id`＋`version`（最後一道防線）。**建立層**同鍵同內容回傳既有物件、同鍵不同內容為 `version_conflict`；**寫入層**（已有 `id`）撞到唯一約束為 `stale_version`（FR-CORE-08、NFR-02）。
- 版本號規則（是否連續、是否由系統指派）：待確認（ADR-004 D1）。

**已決定（使用者，2026-12-21）：每次儲存都產生新版本，不允許原地更新草稿。**（PM 稱此為「選項 A」；本檔前一版稱「選項 B」，內容相同。）

- 沒有可變區：草稿也是版本，改草稿＝寫 `version+1`、`prev_version` 指向前版，前版不變。因此 ADR-004 規則 3「寫入即不可變」沒有例外。
- 後果：版本數隨儲存次數增加。使用者看到的「版本」（對外有意義的版本，例如測試計畫第幾版）與「儲存次數」是否要區分顯示，屬消費模組的呈現問題（PLAN／KICK），CORE 只保證每次儲存＝一個版本。
- 重複儲存同內容：寫入層鍵 `id`＋`version` 由系統指派（不由呼叫者填），故連續兩次相同內容的儲存會成為兩個版本；是否在內容相同時略過（不產生新版），待確認（§6 #13）。

**輪次（Round）為 CORE 實體**（使用者決定 2026-12-21）：Round 是共用物件（ADR-004 附錄 A.2），操作見 §3.13。PLAN-3 的「第 N 輪使用計畫版本 V」以 `Round.test_plan_ref` 記錄（開始即固定，FR-CORE-05(c)）；證據以 `round_ref` 引用輪次（§3.3.1）。

**AI 產出物件**：附錄 A 的 `EvidenceStance`（AI 對證據的立場分類，DIRC）與 `RedesignDraft`（AI 草擬的改版方案，REDS）也經本操作寫入。附錄 A 沒有為它們定義 `analysis_mode` 欄位，AI 產出以 `created_by=module:<代號>` 區分；且**不含任何決策欄位**（`outcome` 等）——決策只能由 `record_decision`（§3.6）產生。

#### 3.3.1 證據血緣欄位（FR-CORE-03，草案）

證據物件在共通欄位之外含：

| 欄位 | 說明 |
| :--- | :--- |
| `question_or_task_ref` | 研究問題或任務 |
| `round_ref` | 訪談或測試輪次 |
| `consent_scope` | 同意／授權範圍 |
| `reviewer_id` | 審核人 |
| `prototype_version_ref` | 對應產品版本，可空（明確標「無此項」） |
| `sensitivity` | 敏感標籤（缺省視同 `unknown`） |
| `kind` | 見 §1.2 |
| `privacy_status` | 去識別化狀態（ADR-008；demo 只收去識別化文字） |
| `retracted` | 已撤回（以新版本寫入） |
| `usable` | 是否可用（必要欄位齊全才可為 true） |

規則：上述欄位皆有值或明確標「無此項」；缺必要欄位的證據不能被標為「可用」（FR-CORE-03）。「必要」的範圍待確認。

### 3.4 `get_object` — 讀物件與血緣回查

- **對應**：FR-CORE-03、FR-CORE-04(b)、FR-CORE-01 ｜ CORE-1、CORE-2
- **輸入**：`id`、`version`（缺省取最新）、`include_lineage`（布林）。
- **輸出**：物件本體；`include_lineage=true` 時回傳沿引用鏈走查的結果（需求→問題→版本→測試證據→核可決策，FR-CORE-04(b) 四類回查）。
- **權限**：本專案成員；跨專案讀取拒絕（FR-CORE-01(a)），拒絕請求不產生任何資料變更（FR-CORE-01(b)）。
- **失敗**：引用斷鏈時回傳已走查部分並標出斷點（`lineage_broken`），不回報完整。

### 3.5 `mark_requirement_official` — 需求標為正式

- **對應**：FR-CORE-04(a) ｜ CORE-2
- **輸入**：需求物件的 `id`＋`version`、`evidence_ids`、`decision_ref`。
- **輸出**：新版本（狀態為正式）。
- **失敗**：缺 `evidence_ids` 或 `decision_ref` 任一：拒絕，物件維持草稿，**逐項標缺項**（`missing_fields`）。run 若因此未達目標，狀態為 `PARTIAL`（SRS §3.3）。

### 3.6 `record_decision` — 記錄人工核可／決策

- **對應**：FR-CORE-06、FR-CORE-07、FR-CORE-14(c) ｜ CORE-2
- **輸入**：`target_ref`（對象 `id`＋**版本**，必填；核可只對此版本有效）、`decision_type`、`outcome`（依 type，見附錄 A.5）、`reason`、`evidence_ids`（依 type 條件必填）、操作者由介面層解出（不由 payload 自填）。
- **輸出**：決策紀錄 `decision_ref`（Decision 為單一物件，以 `decision_type` 區分），含操作者（`decided_by`）、時間（`decided_at`）、對象版本（`target_ref`）、結果（`outcome`）四欄皆非空，可由 ID 查回（FR-CORE-06）。
- **舊版阻擋（FR-CORE-07）**：`target_ref` 的版本不是該物件**當前最新版**時，拒絕（`stale_version`），不寫入核可；舊版原有核可紀錄仍可查；新版狀態為待核可。
- **權限**：操作者須為專案成員且為人（demo 不分角色，§2.1），否則 `permission_denied`／`not_found`。進真案後的指定角色檢查不在 demo 範圍。
- **對外入口（ADR-004 A.11 第 3 點，T73 同步）**：通用 `POST /api/v1/projects/{pid}/decisions` **不再收任何 `decision_type`**（direction、approval、adoption、deliverable_review 一律回 422），只保留 `GET /decisions` 讀取。決策只能經各模組端點寫入（direction→DIRC、approval→REDS、adoption→CMPR、deliverable_review→DLVR），由模組呼叫本操作；理由是各模組有自己的檢查（證據集比對、核可版本、判定結果、逐項審核），通用端點會繞過。`evidence_ids` 的必填條件：`decision_type=direction` 且 `outcome∈{proceed, pivot}`，或 `decision_type=adoption`。**文件規劃期，程式（`core/api.py`、`decision.py`）尚未改。**
- **冪等**：建立 Decision 屬建立層，以 `Idempotency-Key` 判重（§3.0）；**不以「同操作者＋同 `target_ref`」判重**，否則會擋掉正當的改判（先核可、後駁回）。改判＝新增另一筆 Decision，前筆不改；同一版本是否允許多筆不同結果的規則待確認（§6 #9）。

### 3.7 `resume_run` — 把關點核可後恢復

- **對應**：FR-CORE-14 ｜ CORE-2
- **輸入**：`run_id`、`decision_ref`。
- **輸出**：`status`（恢復後為 `RUNNING`）。
- **規則**：
  - run 為 `AWAITING_HUMAN` 時，未核可前後續步驟不執行（FR-CORE-14(b)）。
  - `decision_ref` 的對象版本須等於 `get_run.awaiting_target_ref` 的當前版本，否則拒絕。
  - 恢復時有副作用的節點不重複產生結果（節點層冪等鍵 `run_id`＋節點 ID＋輪次，FR-CORE-14(d)、ADR-002）。
- **失敗**：run 不在 `AWAITING_HUMAN`：`invalid_state`。

### 3.8 `choose_fallback` — 失敗後選擇重試或改走人工

- **對應**：FR-CORE-10、FR-CORE-12、FR-CORE-13(c) ｜ CORE-3（`POST /api/v1/runs/{run_id}/fallback`，body `{"fallback": "retry"|"manual"}`）
- **輸入**：`run_id`、`fallback`（`retry`／`manual`；`none` 或其他值 → `validation_failed`）。選擇寫入 run 的 `fallback` 欄位（附錄 A.7）。
- **輸出與規則**：
  - `retry`：**只有 `ERROR`** 可重試。清掉 `error_reason`、`fallback=retry`、`status` 回 `RUNNING`、`progress="重新執行中"`，重新排入佇列。可重複重試（次數上限待確認，ADR-006）。處理器靠節點層鍵不重複產生結果。
  - `manual`：`ERROR` 或 `BLOCKED_BUDGET` 都可改走人工。run **維持原狀態**（不假裝成功），`fallback=manual`、`progress="改走人工"`；**改走人工是終局**，之後不能再重試（`invalid_state`）。沒有任何結果可被引用；下游入口用 `require_done`（只有 `DONE` 放行，`PARTIAL`／`ERROR`／`BLOCKED_BUDGET` 一律擋下）。人工研判結果寫入時 `analysis_mode=manual`（Evidence，`analysis_source=manual:<使用者>`）。
  - `BLOCKED_BUDGET` 只能選 `manual`（重試只會再被擋）。
  - 其他狀態呼叫 → `invalid_state`；他案 → 404。
- **`available_actions`（推算值，隨 run 回應附上，不存進 run）**：`ERROR` → `["retry","manual"]`；`BLOCKED_BUDGET` → `["manual"]`；已選 `manual` 或其他狀態 → `[]`。**永遠沒有「改走外部」**。
- **地端不可用且標籤為 `sensitive`／`unknown`**：`retry` 仍只走地端；外部呼叫數為 0（NFR-01）。`exportable` 資料在地端不可用時可否改走外部，**待確認（Q-004）**，確認前同樣不自動改走（實作：三種標籤在地端停機時都不改走外部，有測試）。
- 逾時值：待確認（ADR-006，SRS §6.2 #5）。

### 3.9 `invoke_model` — 模型呼叫（經閘道）

- **對應**：FR-CORE-11、FR-CORE-12、FR-CORE-13、AI-CORE-01、AI-CORE-02 ｜ CORE-1、CORE-3
- **輸入**：`run_id`、`sensitivity`、提示與輸入物件參照（內容不入日誌）、`call_id` 由系統產生。
- **輸出**：模型結果、`analysis_mode`、來源標示、用量紀錄一筆。
- **路由規則（依 ADR-003，提議）**：`sensitive`／`unknown`＝只走地端；`exportable`＝可走外部。**demo 範圍為單一模型路由、地端標「假設」**，因此 demo 內此操作只有一條路徑，路由表仍保留以供 G1 單元測試。
- **用量紀錄（FR-CORE-13(a)）**：每次呼叫一筆，含路徑、用量、耗時、成本四欄；`call_id` 為計數單位（SRS 附錄自檢）。
- **失敗**：
  - 地端不可用：run 進入 `ERROR`，可選 `fallback=retry` 或 `manual`，不改走外部（FR-CORE-12）。
  - 預算已達：不呼叫模型，寫一筆 `outcome=blocked_budget` 的紀錄（成本 0），丟 `BudgetExhausted`；處理器未接住時 run 轉 `BLOCKED_BUDGET`，`progress` 寫原因（FR-CORE-13(b)）。已花費＝該專案所有 `outcome=ok` 呼叫的 `cost` 加總，達到或超過 `configs/model-routing.yaml` 的 `budget.per_project_cost` 即擋；**數值未定（Q-005，不編造），預設 `null`＝不設上限**，測試以測試用門檻驗證機制。
  - 模型輸出不合契約：在模組邊界擋下（ADR-004 §2 優點），run 為 `ERROR`。
- **邊界**：應用程式不得直連模型供應商，此操作是唯一入口；靜態檢查或測試證明無繞過路徑（FR-CORE-11(d)）。處理紀錄不含受限制內容（NFR-CORE-03）。

### 3.10 `request_export` — 匯出前檢查

- **對應**：FR-CORE-02、FR-CORE-15(b)(d)、FR-CORE-01 ｜ CORE-1、CORE-4
- **輸入**：`project_id`、匯出對象（物件清單或匯出種類）、請求者由介面層解出。
- **輸出**：准許（可進入匯出產生）或拒絕。
- **規則（依序檢查）**：
  1. 是本專案成員？否則拒絕。
  2. （已移除）原「證據匯出授權」檢查：使用者 2026-12-21 決定 demo 不做匯出授權開關。非成員在第 1 步就被拒絕，**沒有任何檔案產生**（FR-CORE-02）。
  3. 匯出內容所引用的證據有 `pending_review` 或被撤回？有則拒絕該正式匯出並列出受影響項（FR-CORE-15(b)）；**未受影響的匯出不被誤擋**（FR-CORE-15(d)）。
- **失敗**：拒絕回應含原因碼，並寫操作紀錄。
- **注意**：CORE 只負責檢查並回傳判斷；匯出檔案產生屬 DLVR。

### 3.11 `withdraw_evidence` — 撤回證據

- **對應**：FR-CORE-15 ｜ CORE-4（`POST /api/v1/projects/{pid}/retractions`，body `{evidence_ref, reason?}`；`GET …/retractions` 列出）
- **輸入**：`evidence_ref`（使用者看到的那一版）、`reason`（選填）。操作者由介面層解出。
- **做的事（全走 core 內部的 `system_version`，不對模組開放）**：
  1. 證據寫一個 `retracted=true` 的新版本（原版不動；`evidence_ref` 不是最新版 → `stale_version`）。
  2. 專案內所有**引用這個證據的結論**（各物件最新版：問題、判定、決策、方案、交付等，沿 `refs()` 找）各寫一個 `review_flag=pending_review` 的新版本。內容固定的種類（Decision、Round）也能寫這種「狀態版本」，內容不變（ADR-004 D2）。
  3. 寫一筆 `RetractionRecord`（`evidence_ref`、`affected_refs`＝被標待複核的新版本、`actor_id`、`at`、`reason`）；同一個證據物件只會有一筆（資料庫 PK），再撤回回 200（`reused=true`）。
  - **可重入**：做到一半被中斷，再撤回一次會補完剩下的。
- **匯出阻擋**：`request_export` 檢查匯出對象沿引用鏈（取各物件最新版，最深 6 層）走到的物件，只要有已撤回的證據或 `review_flag=pending_review` 的物件 → 寫 `denied`（`reason=export_blocked_pending_review`）並回 409 `export_blocked_pending_review`，`param` 列出受影響的引用；**沒牽涉到的匯出不被誤擋**（FR-CORE-15 (d)）。同鍵同內容重送回原紀錄，不重新檢查。
- **權限**：專案成員（demo 不分角色）；他案 404。「誰可以撤回」「保存期限」「已交付文件怎麼更新」屬撤回政策，demo 不做（B5，Q-005）。
- **複核完成（把 pending_review 清掉）**：demo 不做，沒有對應的操作。

### 3.12 `list_audit_records` — 查操作紀錄

- **對應**：FR-CORE-06、NFR-CORE-05、M1 ｜ CORE-2、CORE-4（`GET /api/v1/projects/{pid}/audit-records?actor=&kind=&limit=`）
- **輸出**：`{items:[AuditEntry]}`（新到舊），每列 `at`、`actor_id`、`kind`（`rejected_request`／`decision`／`export`／`retraction`）、`outcome`、`target_ref`（對象與版本）、`code`、`detail`。決策、匯出、撤回讀各自既有的紀錄；被拒絕的請求讀專用的 `audit_log`。
- **被拒絕的請求一律寫入**（4xx 的領域錯誤與請求格式錯誤）：只存 操作者、時間、操作（路由模板）、錯誤碼、出錯的欄位名，**不存請求內容與錯誤訊息**（NFR-CORE-03）。範圍：專案存在才寫；沒有 `project_id` 的路徑（如 `/runs/{id}`）暫不寫；匯出路徑不重複寫（`ExportRecord` 已記）；401（沒身分）不寫。非成員的被拒嘗試也寫在該專案底下，成員可查，回應仍同「不存在」。
- **權限**：專案成員；他案 404。

### 3.13 專案、原型版本、輪次（CORE 正式範圍）

> 使用者決定（2026-12-21）：原型版本登錄、輪次（Round）、建立專案與專案清單都歸 CORE（Project 是共用實體）。欄位依 ADR-004 附錄 A.2、A.3。

- **`create_project`**：輸入 `name`、`path`（`zero_to_one`／`one_to_hundred`）與模組專屬初始內容（例：KICK 的研究設定）；輸出 `project_id` 與 v1。建立者由介面層解出，成為專案成員。建立判重鍵見 §3.0（建立層）。專案成員管理與資料負責人指定（Q-004）demo 不展開。
  - 本操作只做共用部分；各路徑的專屬檢查由消費模組寫（例：KICK 的「0→1 專案須無原型版本」，見 `KICK-api-draft.md`）。
- **`list_projects`**：輸入可選篩選 `path`、游標分頁；輸出呼叫者所屬專案的摘要清單（`id`、`name`、`path`、`status`、最新 `version`）。只回傳呼叫者所屬專案；他案專案不出現。摘要不含各模組專屬內容全文。
- **`register_prototype_version`**：輸入 `project_id`、`label`、`url`（附錄 A.3 PrototypeVersion；`allowed_domains` 於要跑預檢時才必填）；輸出該原型版本的 `id`＋`version`，之後被計畫、輪次等物件以 `prototype_version_ref` 引用。本質是 §3.3.0 的「建立 v1」。核可狀態不存進物件，由 `approval_state` 推算（見 §8）。原型內容與沙箱屬 ADR-007，不在 CORE。
- **`create_round`**：輸入 `project_id`、`round_no`、`prototype_version_ref`（0→1 可無）、`test_plan_ref`（1→100 必填）、`carried_items`（HNDF 新輪次才有）；輸出 Round 的 `id`＋`version`。Round 開始後內容固定；變更測試條件須另存新版（FR-CORE-05(c)）。
- 權限：專案成員（`create_project` 對已登入者開放，誰可建立專案待確認）。
- 失敗：`validation_failed`（缺必填、`round_no` 與同專案既有輪次衝突）、`reference_not_found`（引用的原型或計畫不存在或屬他案）。

### 3.14 Repository 介面（儲存層，不綁資料庫）

> 依 ADR-005（提議中）；demo 用何種儲存併入架構師 T03，這裡只定介面。

| 操作 | 輸入 | 輸出 | 說明 |
| :--- | :--- | :--- | :--- |
| `list_by_project` | `project_id`、`object_kind`（可選）、游標分頁 `limit`／`starting_after`（範本 06 慣例） | 各物件**最新版**的摘要清單 | 每個 `id` 只出現一次（最新版）；只回傳本專案；每次查詢強制帶 `project_id` |
| `list_versions` | `project_id`、`id`、游標分頁 | 該物件**所有版本**的摘要，新到舊 | 供版本比較與血緣走查（PLAN-4、CMPR）；只回傳本專案 |
| `get_by_id_version` | `id`、`version` | 物件本體 | 缺 `version` 取最新 |
| `append_version` | 物件本體 | `id`＋`version` | **只新增**，無更新與刪除操作；唯一約束 `id`＋`version`；引用完整性檢查在此層 |

- **已明定**：`list_by_project` 回各物件最新版，要看歷史版本用 `list_versions`；兩者不混。摘要欄位（最少：`id`、`version`、`created_by`、`created_at`、`review_flag`）依 `object_kind` 補，不含本文全文。
- Repository 不提供「更新既有版本」與「刪除版本」；不可變由介面形狀與儲存約束共同表達（約束由誰保證，待確認，ADR-004／005）。
- 所有操作需 `project_id`，隔離檢查不得只靠呼叫者自覺（應用層另做授權，SRS §2.1）。

### 3.15 PLAN-1 最小子集

PLAN-1 只用：§2.1（不分角色，只驗專案成員）、§3.0（建立判重鍵）、§3.3.0（建立 v1、讀取）、§3.13、§3.14、§4（錯誤格式）。**不依賴**：§3.1~3.2 非同步 run、§3.6~3.9 人工把關與模型閘道、預算閘、§3.10~3.11 匯出與撤回；這些照 SRS 寫，不是 PLAN-1 阻擋項。

---

## 4. 錯誤（草案，供各模組引用）

### 4.1 統一錯誤格式

驗證失敗、無權限、找不到三類先定一次，其他模組沿用，不各自發明。形狀沿用範本 06 §3：

```
error:
  type:       錯誤類別（invalid_request_error／permission_error／not_found_error／state_error／authentication_error／internal_error）
  code:       見下表
  message:    繁體中文，給人讀；不含受限制內容
  param:      出錯欄位（驗證失敗時）；可為清單
  request_id: 追蹤用
```

- 驗證失敗：`code=validation_failed`，`param` 列出**全部**缺項或不合格欄位（不只第一項）。
- 無權限：`code=permission_denied`，`message` 不透露他案物件是否存在。
- 找不到：`code=not_found`。本專案內不存在的 ID 與「他案的 ID」對呼叫者**回應相同**（避免洩漏；是否採此做法待確認，見 §6 #8）。
- 被拒絕的請求不產生任何資料變更；一律寫操作紀錄（操作者、時間、操作、結果）。

### 4.2 錯誤碼

| `code` | 情境 | 對應 |
| :--- | :--- | :--- |
| `not_found` ／ `permission_denied` | 非本專案成員一律回 `not_found`（同「不存在」）；`permission_denied` demo 不使用，保留給進真案後的指定角色檢查 | FR-CORE-01、02 |
| `validation_failed` | 參數格式、缺失或不合契約 | — |
| `not_found` | 物件、run 或版本不存在（含他案） | — |
| `reference_not_found` | 引用的 ID 不存在 | ADR-004 引用完整性 |
| `version_conflict` | 建立層：同 `Idempotency-Key` 但內容不同（含匯出） | FR-CORE-05、08 |
| `stale_version` | 對已被新版取代的版本核可；新增版本時預期前版不是最新（含同時存檔撞到同版本） | FR-CORE-07、05 |
| （`validation_failed` 的 `param`） | 正式需求缺 `evidence_ids`／`decision_ref`：回 `validation_failed`，`param` 逐項列缺項（沒有獨立的 `missing_fields` 錯誤碼） | FR-CORE-04 |
| `invalid_state` | 對不適用狀態的 run 操作 | FR-CORE-09、10、14 |
| `export_blocked_pending_review` | 匯出涉及待複核證據 | FR-CORE-15 |
| `local_model_unavailable` | 地端不可用，且不改走外部 | FR-CORE-12 |
| `authentication_failed` | 缺 `X-Demo-User` 標頭（demo 帳號切換）；HTTP 401，`type=authentication_error` | 範本 06 §3 |
| `internal_server_error` | 未預期的伺服器錯誤；HTTP 500，`type=internal_error` | 範本 06 §3 |

**規則**：被拒絕的請求不產生任何資料變更（FR-CORE-01(b)）；錯誤訊息不得含受限制內容（NFR-CORE-03）。

---

## 5. FR 對照

| FR | 對應操作 |
| :--- | :--- |
| FR-CORE-01 | 全部操作的前置檢查；§3.4 |
| FR-CORE-02 | §3.10 |
| FR-CORE-03 | §3.3、§3.3.1、§3.4 |
| FR-CORE-04 | §3.4、§3.5 |
| FR-CORE-05 | §3.3 |
| FR-CORE-06 | §3.6、§3.12 |
| FR-CORE-07 | §3.6 |
| FR-CORE-08 | §3.1 |
| FR-CORE-09 | §3.1、§3.2 |
| FR-CORE-10 | §3.8 |
| FR-CORE-11 | §3.9 |
| FR-CORE-12 | §3.8、§3.9 |
| FR-CORE-13 | §3.1、§3.9 |
| FR-CORE-14 | §3.2、§3.7 |
| FR-CORE-15 | §3.10、§3.11 |
| FR-CORE-16 | §3.2 |

---

## 6. 待確認

| # | 項目 | 決策者／出處 |
| :--- | :--- | :--- |
| 1 | 全部欄位名與物件清單（ADR-004 D1 未核定） | 架構師 T01 |
| 2 | 四層冪等已定案（§3.0）；**未帶鍵一律 `validation_failed`（已決，PM M3）**。仍待確認：建立層鍵的保留期限、`create_project` 的作用域（現為呼叫者＋鍵）；ADR-006、05 §4.2 是否已連動 | 架構師 |
| 3 | run 對外狀態名與 LangGraph 內部狀態的對應 | ADR-002；SRS §6.2 #5 |
| 4 | 不可變由資料庫、應用層或兩者保證 | ADR-004、ADR-005 |
| 5 | 逾時、重試次數、Worker 數 | ADR-006；SRS §6.2 #5 |
| 6 | 「可外送」資料在地端不可用時可否改走外部 | Q-004 |
| 7 | 資料分級表與設定者；預算數值；撤回與保存政策 | Q-004、Q-005 |
| 8 | 他案成員查詢是否回應「不存在」以避免洩漏 | 技術負責人 |
| 9 | 同一版本多筆不同結果決策的處理 | PM／SA |
| 10 | 必要血緣欄位的範圍；哪些角色可撤回證據 | 資料負責人 |
| 11 | 上述契約是否以契約測試／替身消費者驗證（SRS §6.2 #6） | SA、技術負責人 |
| 12 | 內容與前版完全相同的儲存，是否略過不產生新版（§3.3.0） | 架構師、PM |

**已由使用者決定（2026-12-21）**：原型版本登錄、Round、建立專案與專案清單歸 CORE（§3.13）；每次儲存都產生新版本（§3.3.0）；demo 不分角色（§2.1）。

## 8. 實作對照（CORE-1：T23；CORE-2：T29；`backend/`）

| 操作 | 實作 | 備註 |
| :--- | :--- | :--- |
| `create_project`／`list_projects` | `core/projects.py`；`POST/GET /api/v1/projects` | `Idempotency-Key` 標頭；作用域＝呼叫者＋鍵 |
| `write_object_version` 建立 v1／新版 | `core/versioning.py`（`create_v1`、`new_version`）；`POST /api/v1/projects/{pid}/objects` | 通用端點**只收 CORE 自己擁有的種類（`prototype_version`）**，其他種類回 422，由各模組自己的路由建立（避免繞過模組規則，例如七欄空白卻標 complete 的 TestPlan）；系統欄位（信封欄位、`usable`、`retracted`…）不得由呼叫者填。`new_version` 的 `changes` 同樣不得含信封欄位，且重送同一個儲存回傳既有新版本、不回 `stale_version`；寫入撞到同版本一律轉 `stale_version`。模組（Worker）建立結果用 `create_v1_by_module(via_run=…, node_id=…)`（`created_by=module:<代號>`，節點層鍵 `via_run＋node_id＋輪次`），重跑前用 `node_result()` 找既有結果，避免中斷重跑時多呼叫一次模型。模組取引用物件用 `resolve_as(user, pid, ref, Model, predicate=None)`（型別、專案、條件不符一律 `reference_not_found`） |
| `get_object` | `GET /api/v1/projects/{pid}/objects/{id}?version=` | 血緣走查目前是「依 Ref 逐步 `resolve`」，一次回傳整條鏈（`include_lineage`）未做 |
| `create_run`／`get_run` | `core/runs.py`；`POST /api/v1/projects/{pid}/runs`（202／重複 200）、`GET /api/v1/runs/{id}` | 任務層冪等鍵＝`core/idempotency.py::task_key` |
| `invoke_model` | `core/model_gateway.py` | 路由表在建立時驗證：機敏與未知不得設成外部。預算閘、重試、改走人工屬 CORE-3，未做 |
| `request_export`（匯出前檢查） | `core/exports.py`；`POST /api/v1/projects/{pid}/exports`（見下方「匯出紀錄」） | 只驗專案成員；撤回阻擋屬 CORE-4，未做 |
| `record_decision`／`list_audit_records`（決策部分） | `core/decisions.py`；`GET /api/v1/projects/{pid}/decisions`（現況另有 `POST`，依 A.11 程式期改為不收任何決策種類，§3.6） | 決策寫入後固定（`allow_new_version=False`）；改判＝新增另一筆。對象不是最新版 → `stale_version`，不寫入。`outcome` 依 `decision_type` 驗證（ADR-004 A.5）；`decided_by` 由呼叫者身分填入，`module:*` 不得決策。冪等＝建立層 `Idempotency-Key`；`decided_at` 是系統時間，不納入「同鍵是否同內容」比對 |
| 核可狀態查詢 | `DecisionService.approval_state(ref)` | 核可狀態是**推算值**（ADR-004 T38）：取 `decision_type=approval` 且 `target_ref` 等於該 (id, version) 的**最新一筆**決策——approved→已核可、rejected→已退回、沒有→待核可（先核可、後退回回傳已退回）。**不改被核可的物件**。舊版核可只適用舊版；新版天然是待核可。`PrototypeVersion` 已不存 `approval_status`，`GET …/objects/{id}` 對 prototype_version 在回應裡附上推算值 |
| 原型版本列表 | `GET /api/v1/projects/{pid}/prototype-versions` | 各原型物件的**最新版**＋推算核可狀態（`approval_status`：pending_approval／approved／rejected，不存進物件）；他案 404、缺標頭 401（T39，給 PLAN 表單下拉用） |
| 單一原型物件的所有版本 | `GET /api/v1/projects/{pid}/prototype-versions/{id}/versions` | 新到舊，每版附推算核可狀態（對應 §3.14 `list_versions`）；`{id}` 不是原型物件／不存在／他案一律 404。種子的「專案丙」把原型 v1~v4 做成**同一物件的四個版本**，選 v3 要走這支 |
| 輪次列表 | `GET /api/v1/projects/{pid}/rounds` | `{items:[各輪次最新版]}`，依 `round_no` 排序，形狀同 prototype-versions 列表（每項含 `id`、`version`、`round_no`、`prototype_version_ref`、`test_plan_ref`…）；他案 404、缺標頭 401。TRIA 登錄證據的 `round_ref` 必填，畫面靠這支取輪次 id（T39c） |
| `create_round` | `core/rounds.py`；`POST /api/v1/projects/{pid}/rounds` | 1→100 專案必須帶 `test_plan_ref`（指向 TestPlan 版本）；同專案 `round_no` 不可重複；輪次寫入後固定（FR-CORE-05 (c)）。通用 `POST …/objects` 不收 `round`／`decision`／`project` |
| `mark_requirement_official` | `core/requirements.py`；`POST …/deliverables/{id}/requirements/{item_id}/mark-official` | 缺 `evidence_ids` 或 `decision_ref` 任一 → `validation_failed`，`param` 逐項列缺項，需求維持草稿；成功寫入交付草稿新版本（須帶 `expected_prev_version`） |
| 需求回查（`get_object` 的 `include_lineage` 之需求面） | `RequirementService.trace`（尚無 HTTP） | 回傳問題、版本、測試證據、核可決策四類；取不到的列在 `broken`，不假裝完整 |
| `resume_run` | `core/runs.py`；`POST /api/v1/runs/{run_id}/resume` | 處理器在把關點拋 `AwaitHuman(target_ref)` → run 轉 `AWAITING_HUMAN`（`awaiting_target_ref`）；`resume_run` 驗：run 在等待中、決策針對的正是等待中的版本、結果為放行類（approved／proceed／adopt／adjust／reviewed）。恢復後重新排入佇列，處理器從 `run.resume_decision_ref` 判斷已過把關點。把關點前的有副作用節點恢復時會重跑，靠節點層鍵（`idempotency.node_key`）不重複產生結果 |
| demo 帳號清單 | `insightdock/demo.py`；`GET /demo/accounts`（不需身分） | 資料來自 `configs/demo-accounts.yaml`，回 `{accounts:[{user_id, projects:[專案名]}]}`；供前端頁首帳號選單用。身分只從 `X-Demo-User` 標頭讀（`core/api.py::current_user`），沒有其他來源（`Authorization` 無效） |
| 錯誤格式 | `core/api.py::install_error_handlers` | 請求本身格式錯（body 不是 JSON 物件、缺必填欄位）也回統一錯誤格式（`validation_failed`，`param` 列欄位名；整個 body 錯時為 `["body"]`），不回 FastAPI 預設的 `detail` 格式 |

**身分**：`X-Demo-User` 標頭切換帳號（demo 不做登入畫面）。缺標頭回 401 `authentication_failed`。
**Run**：照 ADR-004 附錄 A.7（可更新的流程狀態；`created_at`、`updated_at`（每次狀態轉移都更新）、`result_refs`（`DONE`／`PARTIAL` 時至少一筆；處理器回傳空結果＝`ERROR`，不會停在 RUNNING 或讓 worker 崩潰）；沒有 `created_by`）。`resume_decision_ref`（人工把關由哪一筆決策放行）已由 T38 納入。
**匯出紀錄**：`core/exports.py`；`POST /api/v1/projects/{pid}/exports`（body：`target_ref`、`format`；標頭 `Idempotency-Key` 必帶）。**順序：先驗成員，再查冪等**；冪等鍵的作用域是「專案＋操作者＋鍵」並比對內容雜湊（`target_ref`＋`format`）——同一位成員同鍵同內容回原紀錄（200）、同鍵不同內容回 `version_conflict`（409）、不同操作者用同一把鍵互不相干，**非成員永遠拿不到別人的紀錄**。成員成功寫 `ExportRecord(success)`；非成員的嘗試寫一筆自己的 `denied`（`reason=not_member`）後回 404（同「不存在」）；成員對不存在的對象匯出寫 `denied`（`reason=reference_not_found`）後回 `reference_not_found`；專案不存在則不寫紀錄（沒有可歸屬的專案）。BDD 06「使用者沒有證據匯出授權」以他案成員實作。
**Run 欄位**：實作依附錄 A.7 含 `status`、`progress`、`error_reason`、`fallback`、`partial_reasons`、`awaiting_role`、`awaiting_target_ref`，另有 `result_refs`、`updated_at`（已在附錄 A.7）。`AWAITING_HUMAN` 必須有 `awaiting_target_ref`；`awaiting_role` demo 不分角色，可空。
**CORE-2 實作時發現（需他人處理）**：
1. （已解，T38）核可狀態改為推算值，不存進 `PrototypeVersion`／`RedesignProposal`。
2. 需求項目的「工程驗收條件」（BDD 06「正式改版 PRD 的需求可逐項回查」的 And）在 A.6 `RequirementItem` 沒有欄位；CORE 無法驗，歸 DLVR。
3. 通用 `POST …/objects` 只收 `prototype_version`；`test_plan`、`evidence`、`issue`、`judgment`、`decision`、`round`、`project` 各有專屬路由與規則。

**CORE-3 實作（T52）**：
| 操作 | 實作 | 備註 |
| :--- | :--- | :--- |
| `choose_fallback` | `RunService.choose_fallback`；`POST /api/v1/runs/{id}/fallback` | §3.8 |
| 下游入口檢查 | `RunService.require_done` | 只有 `DONE` 放行（FR-CORE-10(b)、16(c)） |
| PARTIAL | 處理器回傳 `PartialResult(result_refs, reasons)` → run 轉 `PARTIAL`、逐項列 `partial_reasons`；沒給原因視為處理器有誤，轉 `ERROR` | FR-CORE-16 |
| 預算閘 | `ModelGateway(budget=BudgetPolicy(...))`；run → `BLOCKED_BUDGET` | §3.9 |
| 閘道注入測試 | `tests/unit/test_core3.py`；匯出紀錄餵 `evals/checks/CORE-check_model_calls.py`（不加 `--demo-single-route`） | AI-CORE-01、02 與 docs/ai/CORE-ai-output-spec.md §5 |

**模型呼叫的 system／schema 與 Worker 讀輸入（T64 前置，給 PREC 用）**：
| 項目 | 實作 | 備註 |
| :--- | :--- | :--- |
| 結構化輸出 | `ModelClient.complete(route, prompt, *, system=None, schema=None)`、`ModelGateway.complete(..., system=None, schema=None)` 原樣轉傳；LiteLLM 客戶端有 `system` 就加 system 訊息、有 `schema` 就帶 `response_format={"type":"json_schema","json_schema":{"name":"output","schema":…,"strict":True}}` 與 `temperature=0`（`ollama_chat/` 前綴會轉成 Ollama 的結構化輸出，AI科學家 T45 實測；真打過 `ollama_chat/qwen3-vl:8b-instruct` 成功） | 預設都沒有，行為不變；呼叫紀錄仍不含提示詞、system、回應內容。`FakeModelClient.queue_response(內容)` 可指定接下來的回傳（dict／list 轉 JSON，先進先出），`requests` 記錄完整請求 |
| Worker 讀 run 輸入 | `ObjectService.read_run_input(run, ref, Model)` | 沒有使用者身分的處理器用；只允許讀 `run.input_refs` 內的 ref、屬於 `run.project_id`、型別要對，唯讀、不做成員檢查（受理時 `create_run` 已查過）；其他一律 `reference_not_found` |

**CORE-4 實作（T64）**：
| 項目 | 實作 | 備註 |
| :--- | :--- | :--- |
| 撤回 | `core/retraction.py`；`POST/GET /api/v1/projects/{pid}/retractions` | §3.11；`retractions` 表（PK project_id＋evidence_id） |
| 匯出阻擋 | `core/exports.py::_blocked_by` | 錯誤碼 `export_blocked_pending_review`（409） |
| 操作紀錄 | `core/audit.py`；`GET …/audit-records`；`audit_log` 表 | §3.12；`install_error_handlers(app, core.audit)` 才會寫 |
| 系統寫入路徑 | `system_version` 現在也能對 Decision、Round 寫狀態版本 | 仍只能改系統欄位與 `review_flag`；輪次唯一約束改為只管 v1（migration 0002） |
| NFR 量測 | `tests/nfr/`；結果記在 [CORE-nfr-measurements.md](./CORE-nfr-measurements.md) | SRS §6.1 G4 的量測紀錄 |

**T52 其他實作**：
| 項目 | 實作 | 備註 |
| :--- | :--- | :--- |
| 回應模型 | `core/api.py`：`ProjectCreated`、`ObjectCreated`、`ProjectList`、`PrototypeVersionList`、`PrototypeVersionOut`、`RoundList`、`ObjectOut`（GET objects 的各契約聯集） | OpenAPI 帶出型別，新建回 201、冪等重放回 200（`responses` 宣告）；JSON 形狀與先前相同，前端可刪手寫型別 |
| 系統計算欄位（T43-A） | `create_v1`／`new_version`／`create_v1_by_module` 的 `computed={…}` | 模型的 `system_fields`（`Evidence.usable`／`retracted`、`Project.status`）一般欄位一律拒絕（`validation_failed`，param 列欄位名）；`computed` 只收該模型的 `system_fields`，多的鍵一律拒絕；`computed` 的值算在建立層內容雜湊裡。模組算出來的值（TRIA 的 `usable`、CMPR 的 `delta`／`result`／`result_reasons`、KICK 的 `gaps`／`status`）走這個入口 |
| 系統寫入路徑 | `ObjectService.system_version(project_id, id, expected_prev_version, **changes)` | 只能改該模型的 `system_fields` 與 `review_flag`，不經成員檢查、只新增版本、帶預期前版；`created_by=module:core`。**只給 core 內部（CORE-4 撤回）用，modules 不得呼叫**（測試掃 modules 原始碼擋下） |
| 模型客戶端 | `platform/llm/litellm_client.py`；`model.client: fake｜litellm` | 連不上、逾時、服務不可用 → `LocalModelUnavailable`；其他錯誤 → 一般失敗，不誤報成「地端不可用」。外部路由未設定。真的打 Ollama 測過（`qwen3-vl:8b-instruct`，首次約 9 秒） |

**CORE-4 後仍未做**：撤回政策（保存期限、誰可撤回、已交付文件如何更新）與「複核完成」操作（B5，Q-005）；沒有 `project_id` 的路徑（如 `/runs/{id}`）的被拒紀錄。

## 7. 發現的來源問題（回報 PM，未修改）

- SRS §1.5 CORE-1 的 FR 列為 01、02、03、08、09、11，但 DoD 含「寫入結果帶血緣欄位」與「寫入版本化物件」，此依賴 FR-CORE-05（列於 CORE-2）。CORE-1 與 CORE-2 的 `write_object_version` 因此需在 CORE-1 就先做最小版本，建議確認切片邊界。
- （已解）ADR-004 規則 6 的任務層冪等鍵原含 `run_id`，現已改為不含；ADR-006、05 §4.2 是否已連動待確認（§6 #2）。
