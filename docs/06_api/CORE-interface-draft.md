# CORE 對外介面草案

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿（T02） | **OpenAPI 定義:** 無（尚未選技術棧）
>
> **用途**：定義 CORE 共用能力（[SRS 00-CORE](../18_srs/00-CORE-core-shared-capabilities.md)，CORE-1~4）對其他模組公開的**操作**。工程開發1 定介面，工程開發2 與各模組消費。
>
> **語域**：L3 工程語言，業務詞見 SRS §1.4。
>
> **層級**：只寫到「操作、輸入輸出欄位、錯誤／失敗行為」。**不綁框架**，不定 URL、HTTP 動詞、序列化格式；技術棧待架構師提案、使用者拍板（T03）。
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
| `idempotency_key` | 寫入層冪等鍵，可選（demo 以 `id`＋`version` 唯一約束為準） | 附錄 A.1 |

> **欄位名權威**：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)（架構師 T01，分支 `docs/adr-004-data-contract`，尚未併入本分支）。引用一律用 `*_ref`（內容為「ID＋版本」）；清單型引用保留 `evidence_ids`。本檔不另定欄位，只引用。

### 1.2 enum（草案）

| enum | 值 | 依據 |
| :--- | :--- | :--- |
| `run_status` | `RUNNING`／`AWAITING_HUMAN`／`DONE`／`PARTIAL`／`ERROR`／`BLOCKED_BUDGET` | SRS §2.2；名稱為假設，與 LangGraph 內部狀態對應待確認（ADR-002、SRS §6.2 #5） |
| `sensitivity` | `exportable`（可外送）／`sensitive`（機敏）／`unknown`（未知，視同機敏；預設） | ADR-003 三級假設（提議）；分級表待確認（Q-004） |
| `analysis_mode` | `onprem`（地端）／`external`（外部）／`manual`（人工） | BDD 07；demo 單一路由，`external` 暫不實際使用 |
| `decision_type` | `direction`／`approval`／`adoption`／`deliverable_review` | ADR-004 附錄 A.5；0→1 與 1→100 決策詞以 `outcome` 區分，不混成單一列舉 |
| `review_flag` | `none`／`pending_review` | 附錄 A.1、D2（新增狀態版本）；Evidence 另有 `retracted` |

---

## 2. 權限模型（草案）

| 角色／授權 | 說明 | 狀態 |
| :--- | :--- | :--- |
| 專案成員 | 可讀寫所屬 `project_id` 內的物件與 run | FR-CORE-01 |
| 他案成員 | 對本案任何操作一律拒絕 | FR-CORE-01、NFR-CORE-01 |
| 匯出授權（證據匯出） | 獨立於成員身分；匯出類操作額外檢查 | FR-CORE-02 |
| 資料負責人 | 設定 `sensitivity` | 暫定，待確認（Q-004） |
| 人工核可角色 | 依消費模組指定（例：PM 核可複測版本） | SRS §3.2；CORE 只驗「是被指定的角色」，不寫死角色名 |

NFR-CORE-01 的測試帳號至少：他案成員、無匯出授權成員、有授權成員。

### 2.1 demo 的角色與權限（暫定，供 PLAN 等模組引用）

> 依 PLAN-1 需求（工程開發2 提出）。**demo 是否分角色屬待確認**，以下為暫定寫法，由 PM 向使用者確認。

| 權限 | 可做 | 暫定對應角色 | 狀態 |
| :--- | :--- | :--- | :--- |
| `read` | 讀取本專案物件、查 run、查紀錄 | 專案成員（含研究員） | 暫定 |
| `write` | 建立物件／新增版本、送出 run | 研究員 | 暫定：「研究員寫、成員讀」是否在 demo 分開，待確認 |

- PLAN-1 只需要 `read`、`write` 兩種權限；匯出授權、人工核可角色、資料負責人不是 PLAN-1 的阻擋項。
- 每個請求由介面層解出「使用者身分＋`project_id`」，並以該專案內的權限判斷；不接受 payload 自填角色。
- 同專案成員可讀；**他案帳號讀取成功次數為 0**（FR-CORE-01、NFR-CORE-01）。測試至少需要：同專案兩個帳號（一寫一讀）、他案一個帳號。
- 無權限的回應格式見 §4.1（`permission_denied`），被拒絕的請求不產生資料變更。

---

## 3. 操作定義

> 格式：**輸入**／**輸出**／**失敗與權限**／**冪等**。每個操作標出對應的 CORE FR 與切片。

### 3.1 `create_run` — 建立 run（受理）

- **對應**：FR-CORE-08、FR-CORE-09(a)、FR-CORE-01 ｜ CORE-1
- **輸入**：`project_id`、`task_kind`（任務種類，由消費模組定義）、`input_ref`（輸入物件的 `id`＋`version`）、`sensitivity`（缺省視同 `unknown`）。
- **輸出**：`run_id`、`run_status`（受理後為 `RUNNING`）、`reused`（布林，true＝命中冪等，回傳的是既有 run）。
- **權限**：呼叫者須為 `project_id` 成員，否則拒絕並記錄，**不產生 run**（SRS §3.3）。
- **冪等**：任務層鍵 = `project_id`＋`task_kind`＋排序後的輸入引用（`id@version`）取雜湊（架構師提議，ADR-004 附錄 A.9 第 7 項，**待確認**）。
  - 原 ADR-004 規則 6 的鍵含 `run_id`，但受理前沒有 `run_id`，無法用來查重，故改此格式。ADR-004 規則 6 本文、ADR-006、05 §4.2 要一起改，架構師已報 PM，本檔先照提議寫。
  - 命中既有鍵：回傳原本的 `run_id`，`reused=true`，不新建；沒命中才建立新 run。
  - 相同鍵重複送出（含 Worker 重投）：不新建，回傳既有 run，`reused=true`；專案內該任務結果數為 1（FR-CORE-08）。
- **失敗**：
  - `BLOCKED_BUDGET`：案預算已達且任務為計費任務時，受理即拒絕，回傳停止原因；人工流程不受影響（FR-CORE-13）。預算數值待確認（Q-005）。
  - 參數缺失或 `input_ref` 不存在：`parameter_invalid`，不產生 run。

### 3.2 `get_run` — 查 run 狀態與進度

- **對應**：FR-CORE-09、FR-CORE-14(a)、FR-CORE-16 ｜ CORE-1
- **輸入**：`run_id`。
- **輸出**：`run_status`、`progress`（**文字**：目前步驟名稱，不給百分比，因為 LLM 任務無法誠實估算；暫定，回覆架構師）、`failure_reason`（`ERROR` 時必非空）、`awaiting`（`AWAITING_HUMAN` 時：指定角色與對象 `id`＋`version`）、`partial_items`（`PARTIAL` 時：逐項未達原因）、`result_refs`（結果物件的 `id`＋`version`，`DONE`／`PARTIAL` 時）、`available_actions`（`ERROR` 時：`retry`、`switch_to_manual`；地端不可用時**不含**外部選項）。
- **權限**：僅 run 所屬專案成員；他案成員拒絕且不洩漏 run 是否存在（回應與「不存在」不可區分，待確認是否採此做法）。
- **不變量**：`run_status` 只會是 §1.2 列舉值；`PARTIAL` 不得顯示為成功，且不觸發只在 `DONE` 才允許的下游動作（FR-CORE-16(c)）。

### 3.3 `write_object_version` — 結果落地（寫入版本化物件）

- **對應**：FR-CORE-03、FR-CORE-05、FR-CORE-11(c)、FR-CORE-04 ｜ CORE-1、CORE-2
- **輸入**：物件本體（含 §1.1 共通欄位；`id` 缺省表示新建、帶值表示新增版本）、`analysis_mode`（模型產出時必填，標「地端」或「人工」）、`evidence_ids`（引用證據）、血緣欄位（§3.3.1）。
- **輸出**：寫入後的 `id`＋`version`。
- **規則**：
  - 新增版本時 `version` 大於前版，`prev_version` 指向前版，**前版內容與指標不變**（FR-CORE-05(a)(b)）。
  - 引用的 ID 必須存在（引用完整性，ADR-004 §4 負面後果），否則 `reference_not_found`。
  - 結果物件必含 `project_id`、`version`、`evidence_ids`（CORE-1 DoD）。
- **冪等**：寫入層鍵 `id`＋`version`（唯一約束，最後一道防線）。以相同鍵重複寫入：回傳既有版本，不建立第二份；**內容不同但鍵相同**視為衝突，拒絕（`version_conflict`），不覆寫。
- **失敗與權限**：非本專案成員拒絕；缺必要欄位拒絕並逐項列出。
- **待確認**：不可變由資料庫約束、應用層或兩者共同保證（ADR-004、ADR-005）。

#### 3.3.0 版本寫入契約（可被引用的段落）

給 PLAN 等模組引用：最小操作只有兩個，從 v1 起就不可變。

| 操作 | 輸入 | 輸出 | 失敗 |
| :--- | :--- | :--- | :--- |
| 建立 v1 | `project_id`、物件本體（§1.1 欄位，`id` 由系統產生、`version=1`、`prev_version` 為空） | `id`＋`version` | `permission_denied`、`validation_failed`、`reference_not_found` |
| 依 ID＋版本讀取（`get_object`，§3.4） | `id`、`version`（缺省取最新） | 物件本體 | `permission_denied`、`not_found` |

- 引用只用 ID（`id`＋`version`），不複製內容。
- 重複送出：寫入層唯一約束 `id`＋`version`＝冪等鍵（FR-CORE-08、NFR-02）；同鍵同內容回傳既有版本，同鍵不同內容為 `version_conflict`。
- 版本號規則（是否連續、是否由系統指派）：待確認（ADR-004 D1）。

**選項（待確認，PLAN §6.2 #4，已請架構師建議，會改變本契約）：**

| 選項 | 寫入契約 | 代價 |
| :--- | :--- | :--- |
| A：草稿原地更新，定稿才產生版本 | 草稿期有可變區，定稿＝寫 v1；需定義「草稿」物件的不變量例外 | 與「寫入即不可變」（ADR-004 規則 3）有例外，需在契約寫明例外範圍 |
| B：每次儲存都產生新版 | 沒有可變區，契約最單純 | 版本數量增加；使用者看到的「版本」與「儲存次數」需區分顯示 |

本草案**預設寫 B**（與 ADR-004 規則 3 一致），架構師回覆後再調整。

**輪次（Round）預留位置**：PLAN-3 要記「第 N 輪使用計畫版本 V」。歸屬（CORE 或 PLAN）未定。預留方式：物件可帶 `round_ref`（§3.3.1 已列），並Round 為 CORE 共用物件，依 ADR-004 附錄 A.2 以 `test_plan_ref` 記「本輪依據的測試計畫版本」（開始即固定，FR-CORE-05(c)），`prototype_version_ref` 記本輪測的原型版本。Round 歸 CORE 或 PLAN 的最終分界仍待確認。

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
- **權限**：操作者角色須為該把關點指定角色，否則 `permission_denied`。
- **冪等**：同一操作者對同一 `target_ref` 的重複核可，回傳既有 `decision_ref`。是否允許同一版本被不同結果覆蓋（例：先核可、後駁回），待確認；暫定為新增另一筆決策紀錄，不改前筆。

### 3.7 `resume_run` — 把關點核可後恢復

- **對應**：FR-CORE-14 ｜ CORE-2
- **輸入**：`run_id`、`decision_ref`。
- **輸出**：`run_status`（恢復後為 `RUNNING`）。
- **規則**：
  - run 為 `AWAITING_HUMAN` 時，未核可前後續步驟不執行（FR-CORE-14(b)）。
  - `decision_ref` 的對象版本須等於 `get_run.awaiting` 的當前版本，否則拒絕。
  - 恢復時有副作用的節點不重複產生結果（節點層冪等鍵 `run_id`＋節點 ID＋輪次，FR-CORE-14(d)、ADR-002）。
- **失敗**：run 不在 `AWAITING_HUMAN`：`invalid_state`。

### 3.8 `retry_run` ／ `switch_to_manual` — 失敗後的選擇

- **對應**：FR-CORE-10、FR-CORE-12 ｜ CORE-3
- **輸入**：`run_id`、選擇（`retry`／`switch_to_manual`）。
- **輸出**：
  - `retry`：任務重新執行並重新回報進度，`run_status` 回到 `RUNNING`。
  - `switch_to_manual`：標記該結果不被採用；真人流程照常；後續流程不得以該失敗結果為前置條件。人工結果寫入時 `analysis_mode=manual`。
- **失敗與邊界**：
  - 僅 `ERROR` 狀態可呼叫，其他狀態 `invalid_state`。
  - **地端不可用且標籤為 `sensitive`／`unknown`**：`retry` 仍只走地端；**不提供、也不接受**改走外部（NFR-01，外部呼叫數為 0）。`exportable` 資料在地端不可用時可否改走外部，**待確認（Q-004）**，確認前同樣不自動改走。
  - 重試次數上限、逾時值：待確認（ADR-006，SRS §6.2 #5）。

### 3.9 `invoke_model` — 模型呼叫（經閘道）

- **對應**：FR-CORE-11、FR-CORE-12、FR-CORE-13、AI-CORE-01、AI-CORE-02 ｜ CORE-1、CORE-3
- **輸入**：`run_id`、`sensitivity`、提示與輸入物件參照（內容不入日誌）、`call_id` 由系統產生。
- **輸出**：模型結果、`analysis_mode`、來源標示、用量紀錄一筆。
- **路由規則（依 ADR-003，提議）**：`sensitive`／`unknown`＝只走地端；`exportable`＝可走外部。**demo 範圍為單一模型路由、地端標「假設」**，因此 demo 內此操作只有一條路徑，路由表仍保留以供 G1 單元測試。
- **用量紀錄（FR-CORE-13(a)）**：每次呼叫一筆，含路徑、用量、耗時、成本四欄；`call_id` 為計數單位（SRS 附錄自檢）。
- **失敗**：
  - 地端不可用：run 進入 `ERROR`，`available_actions` 含 `retry`、`switch_to_manual`，不改走外部（FR-CORE-12）。
  - 預算已達：拒絕新增計費呼叫，回傳 `BLOCKED_BUDGET` 原因（FR-CORE-13(b)）。
  - 模型輸出不合契約：在模組邊界擋下（ADR-004 §2 優點），run 為 `ERROR`。
- **邊界**：應用程式不得直連模型供應商，此操作是唯一入口；靜態檢查或測試證明無繞過路徑（FR-CORE-11(d)）。處理紀錄不含受限制內容（NFR-CORE-03）。

### 3.10 `request_export` — 匯出授權檢查

- **對應**：FR-CORE-02、FR-CORE-15(b)(d)、FR-CORE-01 ｜ CORE-1、CORE-4
- **輸入**：`project_id`、匯出對象（物件清單或匯出種類）、請求者由介面層解出。
- **輸出**：准許（可進入匯出產生）或拒絕。
- **規則（依序檢查）**：
  1. 是本專案成員？否則拒絕。
  2. 持有「證據匯出授權」？否則拒絕，**沒有任何檔案產生**（FR-CORE-02）。
  3. 匯出內容所引用的證據有 `pending_review` 或被撤回？有則拒絕該正式匯出並列出受影響項（FR-CORE-15(b)）；**未受影響的匯出不被誤擋**（FR-CORE-15(d)）。
- **失敗**：拒絕回應含原因碼，並寫操作紀錄。
- **注意**：CORE 只負責檢查並回傳判斷；匯出檔案產生屬 DLVR。

### 3.11 `withdraw_evidence` — 撤回證據

- **對應**：FR-CORE-15 ｜ CORE-4
- **輸入**：`evidence_id`、撤回原因（欄位待確認）。
- **輸出**：一筆新增的撤回狀態版本；受影響的結論清單（引用該證據者）。
- **規則（依 ADR-004 Demo 範圍 D2，仍為提議）**：
  - 原證據紀錄維持不可變，**另寫一筆**狀態版本；不新增可變狀態欄位。
  - 引用該證據的結論以新增狀態版本標 `pending_review`（FR-CORE-15(a)）。
  - 操作紀錄含操作者與時間（FR-CORE-15(c)）。
- **不做（demo）**：保存期限、撤回後已核可方案的處理（Q-005，ADR-004 Demo 範圍）。
- **權限**：可撤回者的角色待確認。

### 3.12 `list_audit_records` — 查操作與決策紀錄

- **對應**：FR-CORE-06、NFR-CORE-05 ｜ CORE-2、CORE-4
- **輸入**：`project_id`、可選篩選（對象物件、操作者、時間區間）。
- **輸出**：紀錄清單，每筆含操作者、時間、對象版本、結果。
- **權限**：本專案成員。
- **規則**：服務重啟後，已確認儲存的紀錄可查回（NFR-CORE-05）。未完成 run 的恢復或標示中斷：機制待確認（ADR-002 checkpoint 位置未定）。

### 3.13 `create_project` ／ `register_prototype_version` — 建立專案、登錄原型版本（暫定歸屬 CORE）

- **歸屬待確認**：屬 CORE 或 PLAN 未定（已請架構師提建議）。本草案先列為 CORE 能力並標「暫定」，PLAN-1 需要。
- **`create_project`**：輸入專案名稱與初始成員；輸出 `project_id`。建立者由介面層解出，成為 `write` 成員。專案成員管理與資料負責人指定（Q-004）demo 不展開。
- **`register_prototype_version`**：輸入 `project_id`、原型參照（連結或描述，欄位待確認）；輸出該原型版本的 `id`＋`version`，之後被計畫等物件以 ID 引用。本質是 §3.3.0 的「建立 v1」，物件種類為原型版本。原型內容與沙箱屬 ADR-007，不在 CORE。
- 權限：`create_project` 對已登入者開放（誰可建立專案待確認）；`register_prototype_version` 需 `write`。

### 3.14 Repository 介面（儲存層，不綁資料庫）

> 依 ADR-005（提議中）；demo 用何種儲存併入架構師 T03，這裡只定介面。

| 操作 | 輸入 | 輸出 | 說明 |
| :--- | :--- | :--- | :--- |
| `list_by_project` | `project_id`、`object_kind`（可選）、游標分頁 `limit`／`starting_after`（範本 06 慣例） | 物件摘要清單 | 只回傳本專案；每次查詢強制帶 `project_id` |
| `get_by_id_version` | `id`、`version` | 物件本體 | 缺 `version` 取最新 |
| `append_version` | 物件本體 | `id`＋`version` | **只新增**，無更新與刪除操作；唯一約束 `id`＋`version`；引用完整性檢查在此層 |

- Repository 不提供「更新既有版本」與「刪除版本」；不可變由介面形狀與儲存約束共同表達（約束由誰保證，待確認，ADR-004／005）。
- 所有操作需 `project_id`，隔離檢查不得只靠呼叫者自覺（應用層另做授權，SRS §2.1）。

### 3.15 PLAN-1 最小子集

PLAN-1 只用：§2.1（`read`／`write`）、§3.3.0（建立 v1、讀取）、§3.13、§3.14、§4（錯誤格式）。**不依賴**：§3.1~3.2 非同步 run、§3.6~3.9 人工把關與模型閘道、預算閘、§3.10~3.11 匯出與撤回；這些照 SRS 寫，不是 PLAN-1 阻擋項。

---

## 4. 錯誤（草案，供各模組引用）

### 4.1 統一錯誤格式

驗證失敗、無權限、找不到三類先定一次，其他模組沿用，不各自發明。形狀沿用範本 06 §3：

```
error:
  type:       錯誤類別（invalid_request_error／permission_error／not_found_error／state_error）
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
| `permission_denied` | 非本專案成員、無匯出授權、非指定核可角色 | FR-CORE-01、02 |
| `validation_failed` | 參數格式、缺失或不合契約 | — |
| `not_found` | 物件、run 或版本不存在（含他案） | — |
| `parameter_invalid`／`parameter_missing` | 同 `validation_failed` 的細分，**暫保留**，待確認是否合併 | — |
| `reference_not_found` | 引用的 ID 不存在 | ADR-004 引用完整性 |
| `version_conflict` | 同鍵不同內容的重複寫入 | FR-CORE-05 |
| `stale_version` | 對已被新版取代的版本核可 | FR-CORE-07 |
| `missing_fields` | 正式需求缺 `evidence_ids`／`decision_ref` | FR-CORE-04 |
| `invalid_state` | 對不適用狀態的 run 操作 | FR-CORE-09、10、14 |
| `budget_exhausted` | 案預算已達，拒絕計費請求 | FR-CORE-13 |
| `export_blocked_pending_review` | 匯出涉及待複核證據 | FR-CORE-15 |
| `local_model_unavailable` | 地端不可用，且不改走外部 | FR-CORE-12 |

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
| 2 | 任務層冪等鍵格式（已有提議：`project_id`＋`task_kind`＋排序後 `id@version` 雜湊；需連動改 ADR-004 規則 6、ADR-006、05 §4.2） | 架構師、PM |
| 3 | run 對外狀態名與 LangGraph 內部狀態的對應 | ADR-002；SRS §6.2 #5 |
| 4 | 不可變由資料庫、應用層或兩者保證 | ADR-004、ADR-005 |
| 5 | 逾時、重試次數、Worker 數 | ADR-006；SRS §6.2 #5 |
| 6 | 「可外送」資料在地端不可用時可否改走外部 | Q-004 |
| 7 | 資料分級表與設定者；預算數值；撤回與保存政策 | Q-004、Q-005 |
| 8 | 他案成員查詢是否回應「不存在」以避免洩漏 | 技術負責人 |
| 9 | 同一版本多筆不同結果決策的處理 | PM／SA |
| 10 | 必要血緣欄位的範圍；哪些角色可撤回證據 | 資料負責人 |
| 11 | 上述契約是否以契約測試／替身消費者驗證（SRS §6.2 #6） | SA、技術負責人 |
| 12 | demo 是否分角色（研究員寫／成員讀）；見 §2.1 | PM 向使用者確認 |
| 13 | 草稿原地更新 vs 每次儲存產生新版（§3.3.0）；草案預設 B，架構師建議相同，使用者尚未拍板 | 使用者（經 PM） |
| 14 | 建立專案與登錄原型版本歸屬 CORE 或 PLAN（§3.13，暫定 CORE，架構師建議相同，使用者尚未拍板） | 使用者（經 PM） |
| 15 | 輪次（Round）歸屬與欄位（§3.3.0 預留） | 架構師、PLAN-3 |
| 16 | `parameter_invalid`／`parameter_missing` 是否併入 `validation_failed` | 工程開發1／2 |

## 7. 發現的來源問題（回報 PM，未修改）

- SRS §1.5 CORE-1 的 FR 列為 01、02、03、08、09、11，但 DoD 含「寫入結果帶血緣欄位」與「寫入版本化物件」，此依賴 FR-CORE-05（列於 CORE-2）。CORE-1 與 CORE-2 的 `write_object_version` 因此需在 CORE-1 就先做最小版本，建議確認切片邊界。
- ADR-004 規則 6 的任務層冪等鍵含 `run_id`，但受理前尚無 `run_id`（見 §6 #2）。
