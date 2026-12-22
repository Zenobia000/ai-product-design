# ADR-004: Pydantic 資料契約與證據血緣

> **狀態:** 已接受（Accepted，demo 版，使用者 2026-12-21；真案前再審） | **日期:** 2026-12-17（demo 版核定 2026-12-21） | **決策者:** 使用者（demo 版）；真案前由 SA／架構負責人與 PM 重審
>
> **範圍說明:** 核定的是本檔與附錄 A（含 A.11）作為 demo 版契約；文中仍標「提議中」「待確認」「待使用者決定」的個別項目（如 A.11 的 P1～P4）不因此視為已決。

> **語域:** L2 橋接。每個工程名詞旁附對應業務詞。

---

> **ADR 閘門檢查（三條件）**
>
> 1. **難以逆轉**：研究物件的欄位、ID 與版本規則一旦被九個模組、資料庫與匯出文件依賴，事後改動等同全面遷移。
> 2. **沒有背景會讓人困惑**：未來讀者會問「為什麼不直接讓 Agent 傳文字？」「為什麼改版不直接更新原紀錄？」。
> 3. **真實取捨**：選項 B、C 都可行，各有明確代價（見 §2）。

---

## 1. 背景與問題

- **上下文**:
  InsightDock 把一個研究任務串成多個模組（M01–M09，見 [prodcut_thinking §5.3](../prodcut_thinking.md)）與 Agent 節點（0→1 Phase A 共 34 節點，見 [remand §4.4](../remand.md)）。業務上，PM 要能對客戶說明「這條需求為什麼存在、依據哪些證據、誰核可過」（BR-03）。
- **問題**:
  模組與 Agent 之間以什麼形式傳遞研究物件（證據、痛點、問題、改版方案、PRD），才能同時做到：
  1. 正式需求可回溯到證據與人工決策；
  2. 改版後保留舊版研究結果，不被覆寫。
- **來源依據**:
  - [prodcut_thinking §5.5](../prodcut_thinking.md)：「不建議讓 Agent 直接交換自由格式文字…應建立統一的資料契約（Data Contract），透過 ID 傳遞結構化研究物件」；「資料血緣（Data Lineage）：最終的產品需求必須能回溯至…使用者證據、測試結果與人工決策」；「改版…產生新版本及對應的測試紀錄，而非覆寫原本的研究結果」。
  - [prodcut_thinking §5.2](../prodcut_thinking.md)：「每個階段產出的資料物件均需持久化與版本管理」。
  - [prodcut_thinking §6.1](../prodcut_thinking.md)：Pydantic 判定「新增」，用途為「模組資料契約與結構驗證」；§6.3 Sprint 1 第一項為「定義 Pydantic Schema 與資料庫」。
  - [remand §4.3](../remand.md)：Agent 不以聊天紀錄為主要交換介面；Graph State 只存 ID、版本、狀態，大型原始資料存獨立資料庫或物件儲存；平行寫入欄位需 Reducer，`artifact_refs` 拒絕同一 ID 的衝突寫入。
  - [PRD](./../02_project_brief_and_prd.md)：US-003（證據可回查來源、授權範圍、審核人）、US-004（修改已核可版本須重審新版）、US-006（每項需求可回查問題、版本、測試證據與核可決策）、US-011（新輪次保留來源版本）；NFR-02（舊版核可遭阻擋，決策與匯出可查操作者、時間、版本、結果）；BR-02、BR-03、BR-06、BR-08。
- **驅動因素/約束**:
  - 可回溯與不覆寫是 BR-03、NFR-02 的直接要求。
  - 與 LangGraph 的 Graph State 約束相容（只放 ID、版本、狀態，見 [ADR-002](./ADR-002-langgraph-workflow-orchestration.md)）。
  - 資料庫與物件儲存選型未定（見 [ADR-005](./ADR-005-database-and-storage.md)），本決策不得綁死特定儲存。
  - 去識別化狀態需隨物件流動（`privacy_status`，見 [ADR-008](./ADR-008-privacy-pipeline-and-media-processing.md)）。
  - 雛形期走 happy path，首版為單案 20 筆證據量級（NFR-03），不必為大規模預先設計。

## 2. 考量的選項

### 選項一（A）: Pydantic schema + ID 引用 + 版本化不可變紀錄
- **描述**: 每類研究物件（Evidence、PainPoint、Issue、PrototypeVersion、Decision、PRD 等）定義 Pydantic 模型，帶 `schema_version`、`project_id`、自身 ID、`version`。物件之間只以 ID（如 `evidence_ids`）引用。已寫入的版本不原地更新；變更產生新版本並指向前一版。人工決策（核可／駁回／暫緩）也是一筆有操作者、時間、對象版本的紀錄。血緣由引用鏈走查得到（需求 → Issue → Evidence／測試結果 → 人工決策）。
- **優點**:
  - 直接對應來源 §5.5 的示例（`issue_id`、`evidence_ids`、`validation_status`、`privacy_status`）。
  - 入口驗證：不合契約的 LLM 輸出在模組邊界就被擋下。
  - 符合 Graph State 只存 ID 的約束，也利於冪等寫入（NFR-02 重複送出只建立一份）。
  - 實作門檻低，適合 Sprint 1。
- **缺點**:
  - 需預先設計並維護 schema，欄位演進要有 `schema_version` 與遷移規則。
  - 「不可變」要靠寫入層與資料庫約束落實，僅靠慣例會被繞過。
  - 查「某一時刻的整體狀態」需自行組合各物件版本。
- **成本/複雜度**: 中

### 選項二（B）: 自由格式文字／Prompt 傳遞
- **描述**: 模組與 Agent 之間以自然語言摘要或長 Prompt 交換結果，必要時附在對話紀錄中。
- **優點**: 起步最快，不需設計 schema；對 LLM 友善。
- **缺點**:
  - 無法機器驗證，也無穩定 ID，血緣只能靠人讀回去；與 US-006「每項需求可回查」直接衝突。
  - 全量塞入 Prompt 造成成本與上下文膨脹，且違背來源 §5.5 與 remand §4.3 的明確建議。
  - 難以做重複送出去重與舊版核可阻擋（NFR-02）。
- **成本/複雜度**: 低（短期）；後續補救成本高

### 選項三（C）: 事件溯源（Event Store）
- **描述**: 所有狀態變化記為追加式事件流，現況由重播事件得出；版本與血緣是事件流的自然副產品。
- **優點**: 天然完整稽核與時間回溯；不覆寫是結構保證。
- **缺點**:
  - 需事件模型、投影（read model）、重播與事件 schema 演進機制，對首版（單案、約 20 筆證據）過重。
  - 來源文件未提出此方案，也沒有驗證過與 LangGraph checkpointer、所選資料庫的搭配。
  - 團隊需額外學習成本，拖慢 Sprint 1。
- **成本/複雜度**: 高

## 3. 決策

**選擇（提議）**: 選項一（A）——Pydantic schema + ID 引用 + 版本化不可變紀錄。

**理由**:
- A 與來源明確建議一致（資料契約、ID 傳遞、版本不覆寫、Pydantic 列為新增），是三者中唯一同時滿足「可驗證、可回溯、首版做得動」者。
- B 與 BR-03 / US-006 的可回查要求相衝，且來源已明確不建議。
- C 能力超出首版需要；若日後稽核需求升高，A 的不可變版本紀錄可平滑演進為事件流（見重評觸發），不是死路。

**最小契約規則（建議，待確認）**:
1. 每個物件必含 `schema_version`、`project_id`、物件 ID、`version`、建立者（人或模組）與時間。
2. 引用只用 ID；不在物件內複製他物件內容。大型原始資料（影音、網頁、Embedding）存物件儲存，物件只存參照。
3. 寫入即不可變；修改產生新版本，保留前版指標。
4. 人工決策為獨立紀錄，記操作者、時間、對象版本與結果；對「已被新版取代的版本」的核可須被阻擋（NFR-02、US-004）。
5. 正式需求（PRD 項目）必須帶 `evidence_ids` 與決策紀錄 ID，缺任一則不得標為正式（US-006）。
6. 冪等鍵分四層，各層鍵不同、互不取代（任務層與建立層於 2026-12-21 經 PM 核定為選項 A，仍屬 Proposed；ADR-002、ADR-006 與 05 §4.2 皆引用本段）：

   | 層 | 管什麼 | 冪等鍵（暫定） | 定義於 |
   | :--- | :--- | :--- | :--- |
   | 流程節點層 | LangGraph 節點恢復時重跑，副作用不重複 | `run_id` + 節點 ID + 輪次 | ADR-002 |
   | 任務層 | 重複送出或 Worker 重投，同一任務只執行一次、回傳既有 run | `project_id` + `task_type` + 排序後 `input_refs`（`id@version`）取雜湊；受理前即可算出，**不含 `run_id`** | ADR-006 |
   | 建立層 | 建立新物件（v1）時重複送出只建立一個物件 | 用戶端每次「送出表單」產生一個 `Idempotency-Key`（UUID），以 `project_id` + 物件種類 + 該鍵唯一；命中時回傳既有物件 | 本檔 |
   | 寫入層 | 對既有物件寫新版本，重複寫入只建立一份版本 | 物件 ID + 版本（唯一約束）；寫入時帶「預期前版」，前版已不是最新即拒絕 | 本檔 |

   **適用分工**：有輸入物件、由系統執行的工作（預檢、地端分析）用任務層鍵——內容相同即同一任務，不論從哪個畫面送出。使用者直接建立新物件（專案、證據、計畫 v1）沒有可比對的輸入版本，用建立層的用戶端鍵。修改既有物件不需另帶鍵，寫入層的 (`id`,`version`) 唯一約束即足夠。雜湊演算法與鍵的保存期限待確認。

   **資料庫層唯一約束（必建，2026-12-21 T43／T46）**：以上各層若只靠應用程式「先查再寫」，並行請求會穿透，所以持久層必須有下列唯一約束，撞到時轉成對應錯誤：

   | 約束 | 保護什麼 | 撞到時 |
   | :--- | :--- | :--- |
   | 版本化物件 (`id`, `version`) | 寫入層：同一版本只一份 | `StaleVersion`（請重新讀取） |
   | 建立層 scope（`project_id`＋物件種類＋`Idempotency-Key`；同列存內容雜湊） | 建立 v1 只一份 | 同內容→回傳既有物件；不同內容→`VersionConflict` |
   | 輪次 (`project_id`, `round_no`) | 同專案不得有兩個同號輪次 | `ValidationFailed` |
   | 任務層 (`project_id`, 任務層冪等鍵) | 同條件任務只一個 run | 回傳既有 run |

   記憶體版 Repository 以鎖模擬同樣行為；PostgreSQL 版以 migrations 建立（ADR-005 demo 簡化、ADR-009）。

**待確認事項（因此狀態維持 Proposed）**:
- 來源只給出方向與一個 Issue 範例，**沒有**完整物件清單、欄位表與版本號規則；§5.5 範例中的欄位視為草案。
- 不可變性由資料庫約束、應用層，或兩者共同保證：取決於 [ADR-005](./ADR-005-database-and-storage.md)，**待確認**。
- 撤回證據（PRD §4.2「撤回」）時，「標記待複核」是新增版本還是狀態欄位，與「不可變」如何並存：**待確認**（demo 預設已答：新增狀態版本，見下方「Demo 範圍決定」）。
- 此選擇尚未經 owner／客戶核可，亦未以原型驗證（假設：Pydantic v2 可滿足需求，未驗證）。

## 4. 後果

- **正面**:
  - 需求到證據、決策的回查路徑可程式化走查，可作為 NFR-02 的驗收依據（舊版核可被擋、決策可查操作者／時間／版本／結果）。
  - 模組邊界有統一契約，M01–M09 可平行開發，各自以 schema 測試。
  - 改版不覆寫，1→100 的初測／複測比較（US-005；跨輪次帶入見 US-011）有可比基準。
- **負面**:
  - 前期要花時間設計 schema，欄位變更需遷移紀律。
  - 不可變版本使儲存量隨改版增長（首版規模預期可忽略，未量測）。
  - 引用完整性（ID 懸空）需由寫入層檢查，否則血緣可能斷鏈。
- **影響範圍**:
  - 所有模組（M01–M09）與 LangGraph Graph State 設計（[ADR-002](./ADR-002-langgraph-workflow-orchestration.md)）。
  - 資料庫表結構與物件儲存參照方式（[ADR-005](./ADR-005-database-and-storage.md)）。
  - Worker 的冪等寫入（[ADR-006](./ADR-006-async-task-queue.md)）。
  - 去識別化狀態欄位語意（[ADR-008](./ADR-008-privacy-pipeline-and-media-processing.md)）。
  - 模型輸出需先過 schema 驗證（與 [ADR-003](./ADR-003-model-routing-and-data-boundary.md) 的路由層介接）。
  - 總體架構見 [ADR-001](./ADR-001-modular-monolith-vs-microservices.md)。
- **重新評估觸發**:
  - 稽核或客戶要求「任意時間點完整重播」，A 的版本紀錄不足以回答。
  - schema 變更頻率高到每個 Sprint 都需遷移，維護成本超過預期。
  - 實測發現血緣斷鏈（引用懸空）或重複寫入問題，無法由寫入層檢查解決。
  - 資料庫選型（ADR-005）結果無法支撐不可變約束。
  - 模組拆為獨立服務（偏離 ADR-001）而需跨服務傳遞契約時。

## 5. 執行計畫 (選填)

1. Sprint 1：列出首版必要物件清單與 ID 命名規則（對應 §6.3「定義 Pydantic Schema 與資料庫」）。
2. 先做 Evidence、Issue、PrototypeVersion、Decision 四類的 schema 與版本規則，走一條 happy path 的回溯查詢。
3. 於寫入層加入冪等鍵與引用完整性檢查。
4. 以 NFR-02 情境（重複送出、舊版核可、服務重啟）寫驗收測試。

## Demo 範圍決定（2026-12-19）

> 來源：[srs-open-decisions](../archive/srs-open-decisions.md)。**本 ADR 狀態仍為 Proposed**；下列 D2 屬「demo 預設（整批接受）」，是依 demo 目標提議、整批接受的預設，不是技術負責人與 SA 逐項核定。

**採用**

- D2：撤回證據時採「**新增狀態版本**」——原紀錄維持不可變，另寫一筆「待複核」狀態紀錄；不新增可變的狀態欄位。這與原「寫入即不可變」一致，視為上方第三項待確認（撤回如何並存）的 demo 預設答案。**寫法**：撤回產生的新版本（`retracted`=true、受影響結論的 `review_flag`=pending_review）一律走 core 的系統寫入路徑，不經一般 `new_version`（見附錄 A.1「系統欄位」，2026-12-21 T46）。
- **冪等鍵不動**：三層冪等鍵（流程節點層、任務層、寫入層）維持上方暫定寫法，demo 不調整。（**2026-12-21 已被取代**：PM 核定改為四層，新增建立層、任務層改用內容雜湊，現行寫法以 §3 規則 6 為準。）
- 撤回政策本身（保存期限、撤回後已核可方案的處理）demo 不實作，只保留「撤回標記待複核」（B5）。

**仍待確認**

- D1：物件清單與欄位表、版本號規則（來源仍沒有完整定義）；demo 範圍草案見附錄 A，仍待核定。
- 不可變性由資料庫約束、應用層或兩者共同保證（取決於 ADR-005）。
- 進入真案前，D2 須由技術負責人與 SA 逐項重審。

## 附錄 A：Demo 欄位清單草案（T01，2026-12-21）

> **狀態：草案，隨本 ADR 維持 Proposed。** 回應上方「仍待確認」D1 的 demo 部分；涵蓋 [SRS README §3.1](../18_srs/README.md) 的 14 個切片（CORE-1~4、PLAN-1、KICK-1、TRIA-1、PREC-1、DIRC-1、REDS-1、ONPR-1、CMPR-1、DLVR-1、HNDF-1）。CLIP 本輪延後，不列。
>
> **讀法：** 欄位名稱是工程識別字（snake_case），中文欄是業務意義。型別為邏輯型別（`id`＝字串 ID、`ref<X>`＝引用 X 的 ID 與版本、`enum`、`text`、`int`、`ts`＝含時區時間、`list<…>`），不綁定資料庫型別（ADR-005 未定）。必填：**是**／否／條件（寫明條件）。來源欄寫 SRS FR；無 FR 直接支撐者標「待確認」或「假設」。
>
> **ref 的 JSON 形狀（D5）：** `{"id": "<物件 ID>", "version": <int>}`；清單型為此物件的陣列。不帶物件種類，種子與 API 由欄位名稱決定型別。
>
> **衍生狀態不進契約（D6）：** 由物件自身內容決定的業務狀態（如 `completeness`、`Project.status`）是欄位，隨版本保存。**由「另一筆紀錄是否存在」決定的狀態不存**——核可狀態取決於有沒有針對該版本的核可 Decision，寫回物件就得改它或產生新版本，新版本又不再是被核可的那一版，所以一律推算（2026-12-21，T38）。`missing_fields`、「已鎖定」（LOCKED：已被某 Round 的 `test_plan_ref` 引用）、「已被取代」（SUPERSEDED：存在更高版本）皆由現有資料推得，**不儲存**；API 可在回應中計算回傳。
>
> **命名權威：** 本附錄是欄位名稱的權威來源，CORE 介面草案（T02）引用本表；改名須先改本表。

### A.1 共同信封（所有版本化研究物件都帶）

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `id` | 物件識別碼，跨版本不變 | id | 是 | 本檔規則 1；FR-CORE-05 |
| `version` | 版本號，從 1 起遞增整數 | int | 是 | FR-CORE-05 (b)；遞增整數為**假設**（版本號規則待確認） |
| `prev_version` | 前一版版本號；第 1 版為空 | int | 條件：`version`>1 時必填 | FR-CORE-05 (a) |
| `schema_version` | 契約格式版本，供欄位演進 | text | 是 | 本檔規則 1（無 FR，架構要求） |
| `project_id` | 所屬專案，隔離邊界 | ref<Project> | 是 | FR-CORE-01 |
| `created_by` | 建立者：人（使用者 ID）或模組（`module:<代號>`） | text | 是 | 本檔規則 1；FR-TRIA-07（區分人與系統） |
| `created_at` | 建立時間 | ts | 是 | 本檔規則 1 |
| `idempotency_key` | **建立層**冪等鍵：建立 v1 時用戶端帶的 `Idempotency-Key`，以 `project_id`＋物件種類＋鍵唯一。寫新版本（v2 起）不帶鍵，由寫入層的 (`id`,`version`) 唯一約束與預期前版檢查負責 | text | 條件：`version`=1 時必填 | FR-CORE-08；本檔規則 6 |
| `sensitivity` | 資料標籤：可外送／機敏／未知（未知視同機敏） | enum{exportable, sensitive, unknown} | 是（預設 unknown） | FR-CORE-11；三級分級見 ADR-003 demo 決定 |
| `review_flag` | 撤回造成的「待複核」旗標；以新版本寫入，不原地改 | enum{none, pending_review} | 是（預設 none） | FR-CORE-15；D2（新增狀態版本） |

**不可變規則**：同一 (`id`,`version`) 寫入後不可更新；任何修改、撤回標記、狀態變化都寫成 `version+1`。

**系統欄位（2026-12-21 T43／T46）**：下列欄位只由系統計算或由系統事件改變，**只能經 core 的系統寫入路徑修改**；模組的一般建立／新版本與所有 API 請求都不得寫入，帶了就拒絕：信封欄位（`id`、`version`、`prev_version`、`schema_version`、`project_id`、`created_by`、`created_at`、`idempotency_key`）、`review_flag`，以及各物件宣告的系統欄位。`sensitivity` 是使用者可設的資料標籤，不在此列。

系統欄位分兩類，寫入入口不同（**已定**，依實作 `core/versioning.py`，T67）：

| 類別 | 欄位 | 誰寫 | 入口 |
| :--- | :--- | :--- | :--- |
| 計算結果 | 各模型 `system_fields` 宣告的欄位：`Evidence.usable`；`Comparison.retest_rate`、`delta`、`result`、`result_reasons`；`KickoffSetup.gaps`、`criteria_confirmed_by`、`criteria_confirmed_at`；`Project.status`；`PrecheckReport.status`、`incomplete_steps`、`checks` | 擁有該物件的模組，以自己的規則算出 | `create_v1`／`create_v1_by_module`／`new_version` 的 `computed={…}`：一般欄位帶到 `system_fields` 一律拒絕；`computed` 只收該模型 `system_fields` 內的鍵 |
| 系統事件 | `review_flag`、`Evidence.retracted`、信封欄位 | 只有 core | `ObjectService.system_version`（撤回流程，FR-CORE-15），不對模組與 API 開放 |

實作以單一類別屬性 `system_fields` 宣告計算結果（沒有另設 `computed_fields`）。API 請求一律不得帶任何一類。

**已修（T67 發現，T78 註記）**：`Evidence.retracted` 原本列在 `Evidence.system_fields`，模組可經 `computed` 寫入。工程開發1 已在 `3775a1a` 修正（只能經撤回流程／`system_version` 寫入，並有反向測試）；**該修正在 `feat/guide-backend`，截至 c286146 尚未整合**，整合前整合版仍有此落差。

### A.2 專案與輪次

**Project（專案）**

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `path` | 路徑：0→1 或 1→100 | enum{zero_to_one, one_to_hundred} | 是 | FR-KICK-01；FR-HNDF-01 |
| `name` | 專案名稱 | text | 是 | 假設（FR 未寫，清單顯示所需） |
| `status` | 0→1 設定狀態：草稿／待確認判定條件（必要項齊備但判定條件未經研究員確認）／就緒 | enum{draft, awaiting_confirmation, ready} | 是 | FR-KICK-05（使用者 2026-12-21 確認「未確認不得就緒」成立） |
| `source_project_ref` | 1→100 新輪次的來源 0→1 專案與版本 | ref<Project> | 條件：由 HNDF 開啟時必填 | FR-HNDF-03 |

**ProjectMember（成員與角色）**——非版本化。demo 讀寫與匯出都不分角色，同專案成員皆可（使用者 2026-12-21）；FR-CORE-02「未授權匯出」由他案成員扮演，原 `can_export_evidence` 已刪除

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `project_id`、`user_id` | 誰屬於哪個專案 | id | 是 | FR-CORE-01、FR-PLAN-02 |
| `role` | 角色：PM／研究員／設計師／資料負責人 | enum | 否（demo 不分角色，同專案成員皆可讀寫，使用者 2026-12-21 決定；欄位保留供真案） | FR-TRIA-07、FR-REDS-04、FR-ONPR-01 |

**Round（測試或訪談輪次）**

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `round_no` | 第幾輪 | int | 是 | FR-TRIA-01、FR-CMPR-01 |
| `prototype_version_ref` | 本輪測的原型版本 | ref<PrototypeVersion> | 否（0→1 可無原型） | FR-TRIA-04 |
| `test_plan_ref` | 本輪依據的測試計畫版本（開始即固定） | ref<TestPlan> | 條件：1→100 必填 | FR-CORE-05 (c) |
| `carried_items` | HNDF 帶入項清單：類別＋來源引用 | list<{kind, source_ref}> | 條件：HNDF 新輪次必填 | FR-HNDF-02、03；kind＝客群／問題／假設／原型連結／成功條件／證據 |
| `gaps` | 來源缺漏的帶入項 | list<text> | 否 | FR-HNDF-02 |

### A.3 計畫與設定

**TestPlan（1→100 測試計畫，PLAN-1）**——缺欄可存為草稿；七欄「必填」指 `completeness`=complete 時必填（工程開發2 D1）。每次儲存都產生新版本（使用者決定，2026-12-21）

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `target_segment` | 目標族群 | text | 是 | FR-PLAN-01 |
| `research_question` | 研究問題 | text | 是 | FR-PLAN-01 |
| `prototype_version_ref` | 原型版本 | ref<PrototypeVersion> | 是 | FR-PLAN-01 |
| `core_tasks` | 核心任務 | list<text> | 是 | FR-PLAN-01 |
| `sample_criteria` | 樣本條件 | text | 是 | FR-PLAN-01 |
| `success_criteria` | 成功條件（事前門檻，開測後不可改） | text | 是 | FR-PLAN-01、FR-CMPR-04；Q-002 已決（使用者 2026-12-21）：demo 的達標門檻固定為複測完成比例 > 70%（見 A.5 Comparison.result），本欄維持文字，供人閱讀 |
| `retest_threshold` | 複測門檻 | text | 是 | FR-PLAN-01 |
| `completeness` | 完整／不完整；七欄齊備才可為 complete | enum{complete, incomplete} | 是 | PLAN-1 DoD；FR-PREC-01 前置 |

**KickoffSetup（0→1 研究設定，KICK-1）**

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `segment` | 客群 | text | 否（缺則記缺口） | FR-KICK-02 |
| `problem` | 問題 | text | 否（缺則記缺口） | FR-KICK-02 |
| `alternatives` | 現有替代方案，每項一筆 | list<text> | 否（空清單即記缺口） | FR-KICK-03 |
| `need_hypotheses` | 需求假設 | list<text> | 否 | FR-KICK-04（與商業假設分開） |
| `business_hypotheses` | 商業假設 | list<text> | 否 | FR-KICK-04 |
| `method` | 研究方法 | text | 否 | FR-KICK-05 |
| `decision_criteria` | 判定條件（研究員撰寫，系統不產生） | text | 否 | FR-KICK-05 |
| `criteria_confirmed_by`、`criteria_confirmed_at` | 判定條件確認人與時間 | id、ts | 條件：`Project.status`=ready 時必填 | FR-KICK-05（待 PM 確認） |
| `gaps` | 資料缺口 | list<text> | 否 | FR-KICK-09 |

**PrototypeVersion（原型版本）**——**版本鏈與新物件的分工**（T51）：同一份設計的修改（例如修正文案、補畫面）在同一物件上產生新版本；另一份替代方案（例如 REDS 針對某問題提出的改版）建立**新的** PrototypeVersion 物件，並以 `based_on_ref` 指回出發的那一版。核可狀態依 (`id`,`version`) 推算，所以各方案互不影響、不會因另一方案改版而讓已核可的版本失效（FR-CORE-07）

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `label` | 版本名稱（如 v1、v2） | text | 是 | FR-PLAN-01、FR-CMPR-01 |
| `url` | 原型連結（同時是預檢授權範圍） | text | 是 | FR-PREC-06、FR-HNDF-02 |
| `allowed_domains` | AI 可操作的網域 | list<text> | 條件：要跑預檢時必填 | FR-PREC-06；ADR-007 |
| `based_on_ref` | 這份方案從哪一個原型版本改出來；保留 v1→v2 的來源關係，供 CMPR 對照與 HNDF 交接顯示 | ref<PrototypeVersion> | 否（替代方案建議填；版本鏈內的新版本不填，前版由 `prev_version` 表達） | REDS D3；T51 |
| （`approval_status`） | **不儲存，讀取時推算**：取 `decision_type`=approval 且 `target_ref` 等於此 (`id`,`version`) 的最新一筆 Decision；無→pending_approval，outcome=approved→approved，rejected→rejected。舊版的核可不延續到新版 | enum{pending_approval, approved, rejected}（只在 API 回應出現） | — | FR-REDS-03、04、FR-CORE-07；T38 |

### A.4 證據與問題

**Evidence（證據）**

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `kind` | 證據來源類型：真人觀察／AI 觀察／市場資料／競品資料。「地端」不是類型，改記在 `analysis_mode` | enum{human_observation, ai_observation, market, competitor} | 是 | FR-PREC-05、FR-KICK（KICK-2 具來源資料）；market／competitor 為依 KICK-2 補入 |
| `privacy_status` | 去識別化狀態：原始／已去識別化並經人工審核 | enum{raw, sanitized} | 是（demo 匯入逐字稿預設 sanitized，因 demo 只用去識別化種子資料；**待確認**） | ADR-008（規則見該檔收窄後版本） |
| `content` | 觀察內容（demo 只收去識別化文字） | text | 是 | FR-TRIA-01；D-003 |
| `question_or_task_ref` | 對應研究問題或任務。**只能指向** TestPlan（1→100：研究問題與核心任務在計畫內）或 KickoffSetup（0→1）；其他種類拒絕（D9，2026-12-21） | ref<TestPlan \| KickoffSetup> | 是 | FR-TRIA-01、FR-CORE-03；T40 審查 |
| `round_ref` | 測試或訪談輪次 | ref<Round> | 是 | FR-TRIA-01 |
| `consent_scope` | 同意／授權範圍 | text | 是（無則填「無此項」） | FR-TRIA-02、FR-CORE-03 |
| `reviewer_id` | 審核人 | id | 是（無則填「無此項」） | FR-TRIA-03、FR-CORE-03 |
| `prototype_version_ref` | 對應產品版本 | ref<PrototypeVersion> | 條件：有版本時必填 | FR-TRIA-04 |
| `source_uri` | 原始材料參照（受控儲存位置） | text | 否 | 本檔規則 2；ADR-005 |
| `usable` | 是否可用（上列必要欄位齊全才可為 true）。**系統欄位**，由系統計算 | bool | 是 | FR-CORE-03 |
| `analysis_mode`、`analysis_source` | 分析方式（地端／外部／人工）與來源 | enum、text | 條件：由模型產出（`kind`=ai_observation，或任何經模型分析的證據）或人工研判取代模型時必填；值為 onprem／external／manual | FR-ONPR-04、FR-CORE-11 (c)、FR-CORE-12 (c) |
| `retracted` | 已撤回（以新版本寫入）。**系統欄位**，只經撤回流程寫入 | bool | 是（預設 false） | FR-CORE-15；D2 |
| `source_id` | 來源層級假名鍵（如同一受訪者），供評估切分；不得含可識別資訊。**demo 只出現在評估資料（`evals/data`），程式契約不實作** | text | 否 | 無 FR，AI 評估需要（AI科學家 T11）；**假設**；T42 |

**Issue（候選問題）**

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `title` | 問題描述 | text | 是 | FR-PREC-03、FR-TRIA-05 |
| `origin` | 來源：AI 觀察／人工提出 | enum IssueOrigin{human, ai_observation} | 是 | FR-PREC-05；**依物件分列舉**（T42）：Issue 用 IssueOrigin，Deliverable 與 RedesignDraft 用 Origin{human, ai_draft}，EvidenceStance 固定 ai_observation——各物件只能出現自己合法的值，不共用一個大列舉 |
| `location` | 發生位置 | text | 條件：`origin`=ai_observation 時必填 | FR-PREC-04 |
| `steps` | 重現步驟 | list<text> | 條件：`origin`=ai_observation 時必填 | FR-PREC-04 |
| `trace_step_ids` | 預檢操作紀錄的步驟 ID（AI 操作軌跡，**不是** Evidence） | list<id> | 條件：AI 觀察時至少一筆 | FR-PREC-04；與 `evidence_ids` 刻意分開，避免 AI 軌跡被當成真人證據 |
| `prototype_version_ref` | 對應版本 | ref<PrototypeVersion> | 條件：AI 觀察時必填，且等於預檢所選版本 | FR-PREC-04 |
| `run_id` | 產生它的預檢 run | id | 條件：AI 觀察時必填 | FR-PREC-01 |
| `round_ref` | 問題被觀察到的輪次 | ref<Round> | 條件：`origin`=human 時必填；AI 觀察以 `prototype_version_ref`＋`run_id` 定位 | 工程開發2 TRIA D8；FR-TRIA-01 |
| `evidence_ids` | 相關證據，**只能指可用證據函式通過者**（`kind`∈{human_observation, survey_response}，使用者 2026-12-21 修訂，見 A.12 第 19.1 點）；AI 預檢剛產生時為空，TRIA 登錄真人觀察時連上 | list<ref<Evidence>> | 否 | FR-REDS-01；限定真人為 TRIA D1 |
| （`verdict`） | **不儲存**：讀取時取該 Issue 最新一筆 Judgment 的 `verdict`，無判定為 none（D6 衍生值原則；TRIA D4）。判定不產生新的 Issue 版本 | — | — | FR-TRIA-05 |

**PrecheckReport（AI 預檢報告，PREC-1）**——版本化物件，每次預檢一份，寫入即固定。用途：Run 的 DONE 需要 `result_refs`，但預檢可能「未發現」任何候選問題；檢查器對 AI 候選的檢查結果不寫回 Issue，收在這裡（PREC 規格 §4.3；工程開發2 D1，T67 依實作補入）

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| 共同信封 | 見 A.1；`created_by`=`module:prec` | — | 是 | — |
| `run_id` | 產生它的預檢 run | id | 是 | FR-PREC-01 |
| `prototype_version_ref`、`test_plan_ref` | 預檢的原型版本與計畫版本 | ref<PrototypeVersion>、ref<TestPlan> | 是 | FR-PREC-01、04 |
| `authorized_scope` | 授權可操作的網域 | list<text>（≥1） | 是 | FR-PREC-06、ADR-007 |
| `trace` | 操作紀錄，每步 TraceStep{`step_id`、`location`、`action`、`result` enum{ok, blocked_out_of_scope, timeout, error}、`note`}；`step_id` 不得重複 | list<TraceStep>（≥1） | 是 | FR-PREC-04；Issue.`trace_step_ids` 指向此處 |
| `issue_refs` | 本次產生的候選問題；空＝明示「未發現」 | list<ref<Issue>> | 是（可空） | FR-PREC-03 |
| `status` | DONE／PARTIAL（**計算結果**：有任一步不是 ok 即 PARTIAL） | enum{DONE, PARTIAL} | 是 | FR-CORE-16 |
| `incomplete_steps` | 未完成的步驟與原因，**必須逐項列出 `trace` 中所有非 ok 的步驟**（被擋與真的壞分開）（**計算結果**） | list<{step_id, reason}> | 是（可空） | ADR-007 |
| `checks` | 每筆候選問題的檢查結果 `{issue_ref, failures}`，與 `issue_refs` 一一對應；失敗者降級顯示、不刪除（**計算結果**） | list<CandidateCheck> | 是（可空） | PREC 規格 R1、R2 |

**Judgment（研究員判定）**——人工把關，只能由人寫入

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `issue_ref` | 判定對象問題與版本 | ref<Issue> | 是 | FR-TRIA-05 |
| `verdict` | 支持／反駁／證據不足 | enum{supported, refuted, insufficient} | 是 | FR-TRIA-05 |
| `reason` | 理由，不得為空 | text | 是 | FR-TRIA-06 |
| `evidence_ids` | 判定依據的證據；有填時**每筆都必須通過可用證據函式**（`kind`∈{human_observation, survey_response}，使用者 2026-12-21 修訂，見 A.12 第 19.1 點） | list<ref<Evidence>> | 條件：`verdict`=supported 時至少一筆；refuted、insufficient 可為空 | FR-TRIA-05；使用者 2026-12-21 決定「只有判支持須有真人證據」；寫入檢查 |
| （`judged_by`、`judged_at`） | 判定人與時間（必為人，不得是 `module:*`）。**不另存**：即信封的 `created_by`、`created_at`（Judgment 寫入後固定，兩者必然相同）；API 回應以 `created_by`／`created_at` 呈現 | — | — | FR-TRIA-07；T43／T46 |

### A.5 決策、方案與比較

**Decision（人工決策／核可紀錄）**——統一一個物件，以 `decision_type` 區分；0→1 與 1→100 決策詞分開列舉

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `decision_type` | 方向決策／方案核可／採用決策／交付審核 | enum{direction, approval, adoption, deliverable_review} | 是 | FR-DIRC-03、FR-REDS-05、FR-CMPR-05、FR-DLVR-04 |
| `target_ref` | 對象物件與**版本**（核可只對此版本有效） | ref | 是 | FR-CORE-06、07 |
| `outcome` | 結果，**依 `decision_type` 用不同列舉，路徑由類型決定，不共用值**：direction（0→1）＝DirectionOutcome{proceed, pivot, need_evidence, stop}（推進／轉向／補證／停止）；adoption（1→100）＝AdoptionOutcome{adopt, adjust, defer, end}（採用／調整／暫緩／結束，「不採用」一律記為 defer，使用者 2026-12-21 決定）；approval＝{approved, rejected}；deliverable_review＝{reviewed} | enum（依 type） | 是 | FR-DIRC-02、FR-CMPR-05、FR-REDS-04；PRD 決策詞 |
| `reason` | 理由 | text | 條件：direction 必填；其他類型為**假設**選填 | FR-DIRC-02 |
| `evidence_ids` | 決策時看到的證據 | list<ref<Evidence>> | 條件：direction、adoption 必填 | FR-DIRC-01、03 |
| `decided_by`、`decided_at` | 操作者與時間 | id、ts | 是 | FR-CORE-06、NFR-02 |

寫入前檢查：`target_ref` 不是最新版本 → 拒絕（FR-CORE-07）。

**RedesignProposal（改版方案，REDS-1）**

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `issue_ref` | 針對的問題（須判定為支持） | ref<Issue> | 是 | FR-REDS-01 |
| `evidence_ids` | 問題的證據 | list<ref<Evidence>> | 是 | FR-REDS-01 |
| `change_summary` | 改動內容 | text | 是 | FR-REDS-02 |
| `expected_improvement` | 預期改善 | text | 是 | FR-REDS-02 |
| `new_prototype_version_ref` | 新版原型 | ref<PrototypeVersion> | 是 | FR-REDS-02 |
| （`status`） | **不儲存，讀取時推算**，規則同 PrototypeVersion 的核可狀態（以 RedesignProposal 本身的版本為對象）：待 PM 核可／已核可／已退回 | enum{pending_approval, approved, rejected}（只在 API 回應出現） | — | FR-REDS-03、04；rejected 為 PM 暫定；T38 |

**Comparison（v1／v2 比較，CMPR-1）**

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `baseline_round_ref`、`retest_round_ref` | 初測輪、複測輪 | ref<Round> | 是 | FR-CMPR-01 |
| `rounds` | 兩輪結果，**剛好兩筆**（初測、複測各一，不得重複、不得同一輪）；每筆為 RoundResult{`round_ref` ref<Round>、`valid_samples` int≥0、`completed` int≥0、`valid_attempts` int≥0，且 `completed` ≤ `valid_attempts`}，完成與嘗試並列，不合併成比率 | list<RoundResult> | 是 | FR-CMPR-01、02；CMPR-1 實作 |
| `retest_rate` | 複測輪完成比例＝`completed` ÷ `valid_attempts`（**計算結果**），供顯示與紀錄；`valid_attempts`=0 時為 null | number（0～1）\| null | 是 | FR-CMPR-03、04；Q-002 已決（使用者 2026-12-21） |
| `delta` | 差值，**僅供參考，不參與判定**（**計算結果**）；＝複測完成數 − 初測完成數 | int | 是 | FR-CMPR-03；Q-002 已決（使用者 2026-12-21） |
| `observation` | 觀察 | text | 否 | FR-CMPR-03 |
| `threshold_ref` | 判定用的事前門檻（指向初測輪開測時固定的計畫版本） | ref<TestPlan> | 條件：`result` 為 met／not_met 時必填；undeterminable 可空（事前標準缺漏時沒有計畫版本可指） | FR-CMPR-04；CMPR D2 |
| `result` | 達標／未達標／無法判定（**計算結果**）。**判定規則（Q-002 已決，使用者 2026-12-21）**：先檢查無法判定的條件（事前標準缺漏、樣本不足、測試條件不可比、複測輪無有效嘗試），任一成立即 undeterminable；否則複測輪完成比例 **> 70%**（剛好 70% 不算）為 met，其餘為 not_met。程式以整數比較 `completed`×10 > `valid_attempts`×7，不用浮點數 | enum{met, not_met, undeterminable} | 是 | FR-CMPR-04；FR-CORE-16 |
| `result_reasons` | 無法判定或未達的原因（**計算結果**） | list<text> | 條件：result≠met 時必填 | FR-CORE-16 (b) |
| （`decision_ref`） | **不儲存，讀取時推算**：取 `decision_type`=adoption 且 `target_ref` 等於此 (`id`,`version`) 的最新一筆 Decision。API 另回 `decision_status`：blocked（無法判定，不能記錄決策）／pending（判定完成，決策未記錄）／decided | — | — | FR-CMPR-11；CMPR D1（同 T38 原則） |

**EvidenceStance（AI 對證據的立場分類，DIRC）**——AI 產出，只供 PM 參考；不含任何決策欄位（`outcome` 等）

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| 共同信封 | 見 A.1 | — | 是 | — |
| `origin` | 固定 ai_observation | enum IssueOrigin（只用 ai_observation） | 是 | FR-PREC-05 同原則 |
| `run_id` | 產生它的 run | id | 是 | FR-CORE-09 |
| `kickoff_ref` | 分類所針對的 0→1 設定版本（其中待驗的需求假設） | ref<KickoffSetup> | 是 | FR-DIRC-01；AI科學家已確認對象 |
| `evidence_ref` | 被分類的證據 | ref<Evidence> | 是 | FR-DIRC-01 |
| `stance` | 支持／反對／未知 | enum{support, oppose, unknown} | 是 | FR-DIRC-01 |
| `rationale` | 分類理由 | text | 是 | AI-DIRC 指標（T11） |

**RedesignDraft（AI 草擬的改版方案，REDS）**——與 RedesignProposal 分開；設計師採用後另建 Proposal

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| 共同信封 | 見 A.1 | — | 是 | — |
| `origin` | 固定 ai_draft | enum Origin{human, ai_draft} | 是 | T11 |
| `run_id` | 產生它的 run | id | 是 | FR-CORE-09 |
| `issue_ref` | 針對的問題 | ref<Issue> | 是 | FR-REDS-01 |
| `cited_evidence_ids` | 引用證據，只能是該 Issue 自己的 `evidence_ids` 子集 | list<ref<Evidence>> | 是 | FR-REDS-01；子集限制為寫入檢查 |
| `change_summary`、`expected_improvement` | 改動內容、預期改善 | text | 是 | FR-REDS-02 |

不得含 `new_prototype_version_ref`、`status`（核可流程只屬 RedesignProposal，FR-REDS-03、04；其核可狀態亦為推算值）。

### A.6 交付與匯出

**Deliverable（交付草稿，DLVR-1）**

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `doc_type` | 主管摘要／決策報告／需求草稿 | enum{exec_summary, decision_report, requirements} | 是 | FR-DLVR-01~03 |
| `source_decision_ref` | 依據的採用決策 | ref<Decision> | 是 | FR-DLVR-01 |
| `origin` | 來源：AI 草擬／人工撰寫。第一版決定後跨版本沿用，PM 編輯不會把它變成「人工」；畫面「AI 草稿」標示由它與 `review_status` 共同決定 | enum Origin{human, ai_draft} | 是 | FR-DLVR-04（AI科學家 T17）；不從 `created_by` 推導 |
| `body` | 內容（Markdown）。引用標記 `[ev:<證據ID>@<版本>]` 是內容的一部分，隨版本保存 | text | 是 | FR-DLVR-04、05 |
| `review_status` | 未審核／已審核 | enum{unreviewed, reviewed} | 是（預設 unreviewed） | FR-DLVR-04 |
| `requirements[]` | 需求項目（僅 requirements 類） | list<RequirementItem> | 條件：requirements 類至少一項 | FR-DLVR-03 |

**RequirementItem（需求項目，嵌於需求草稿）**

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `item_id` | 需求項目 ID | id | 是 | FR-CORE-04 |
| `issue_ref` | 對應問題 | ref<Issue> | 是 | FR-DLVR-03 |
| `evidence_ids` | 證據 | list<ref<Evidence>> | 條件：標為正式時必填 | FR-CORE-04 (a) |
| `decision_ref` | 核可決策 | ref<Decision> | 條件：標為正式時必填 | FR-CORE-04 (a) |
| `is_formal` | 是否為正式需求（缺上兩項不可為 true） | bool | 是 | FR-CORE-04 |

**匯出規則（FR-DLVR-05）**：匯出 Markdown 是對 `body` 的確定性轉換——每個 `[ev:…]` 轉成註腳，註腳列出證據 ID、版本與來源；同一版本重匯出結果逐字相同。「匯出內容與該版本一致」即以此轉換為準驗收。不刪除引用，避免對外交付失去回查依據（BR-03）。

**ExportRecord（匯出紀錄）**——非版本化，只新增

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `project_id` | 所屬專案（被拒的匯出也記，供稽核） | id | 是 | FR-CORE-01、02；T42 |
| `target_ref` | 匯出的物件與版本 | ref | 是 | FR-DLVR-06 |
| `format` | 格式 | enum{markdown, csv} | 是 | FR-DLVR-05、FR-CORE-02 |
| `outcome` | 成功／拒絕（含原因：未授權、待複核阻擋） | enum{success, denied} | 是 | FR-CORE-02、FR-CORE-15 (b) |
| `reason` | 拒絕原因（如 not_member、pending_review） | text | 條件：`outcome`=denied 時填 | FR-CORE-02、FR-CORE-15 (b)；T42 |
| `actor_id`、`at` | 操作者與時間 | id、ts | 是 | FR-DLVR-06 |
| `idempotency_key` | 建立層冪等鍵（用戶端 `Idempotency-Key`），重複送出只一筆 | text | 是 | FR-DLVR-06；本檔規則 6 |

### A.7 執行與營運紀錄（非版本化；Run 可更新，其餘只新增）

**Run（非同步任務）**——**可更新的流程狀態**，不是研究物件：不套共同信封的不可變規則，`status`、`progress`、`result_refs` 等欄位在原紀錄上更新（帶 `updated_at`）。研究結果本身另存為版本化物件，以 `result_refs` 連回。狀態轉換歷程 demo 不保存（待確認）

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `run_id`、`project_id` | 任務 ID、所屬專案 | id | 是 | FR-CORE-09 |
| `created_at`、`updated_at` | 受理時間、最後更新時間 | ts | 是 | FR-CORE-09 |
| `result_refs` | 本 run 產出的研究物件（如 Evidence、Issue）與版本 | list<ref> | 條件：DONE／PARTIAL 時至少一筆 | FR-CORE-09、CORE-1 DoD（T23 實作回饋） |
| `task_type` | 任務種類 | enum TaskType{precheck（AI 預檢）, onprem_analysis（地端分析）, generate_deliverables（產生交付草稿，DLVR）} | 是 | FR-CORE-08；generate_deliverables 由工程開發2 在 DLVR API 草案 T74 新增（尚未進程式） |
| `input_refs` | 輸入物件與版本（構成冪等鍵） | list<ref> | 是 | FR-CORE-08；本檔規則 6 任務層 |
| `idempotency_key` | 任務層冪等鍵，受理前即可算出（不含 `run_id`） | text | 是 | FR-CORE-08；格式見 §3 規則 6 |
| `status` | RUNNING／AWAITING_HUMAN／DONE／PARTIAL／ERROR／BLOCKED_BUDGET | enum | 是 | FR-CORE-09、14、16；名稱為 CORE §2.2 **假設** |
| `progress` | 進度：目前步驟名稱（不估百分比，LLM 任務無法誠實估算） | text | 是 | FR-CORE-09 (c)、FR-PREC-02；與 T02 對齊 |
| `error_reason` | 失敗原因 | text | 條件：ERROR 時必填 | FR-CORE-09 (d) |
| `fallback` | 失敗後選擇：重試／人工 | enum{retry, manual, none} | 否 | FR-CORE-10、12 |
| `partial_reasons` | 未達項原因 | list<text> | 條件：PARTIAL 時必填 | FR-CORE-16 |
| `awaiting_target_ref` | 等待核可的對象版本 | ref | 條件：AWAITING_HUMAN 時必填 | FR-CORE-14 |
| `awaiting_role` | 等哪個角色核可 | text | **demo 選填（不分角色）**；真案 AWAITING_HUMAN 時必填 | FR-CORE-14；T42 |
| `resume_decision_ref` | 把關點被哪一筆決策放行（離開 AWAITING_HUMAN 時寫入；決策的 `target_ref` 必須等於當時的 `awaiting_target_ref`，且為放行類結果） | ref<Decision> | 條件：曾經從 AWAITING_HUMAN 恢復時必填 | FR-CORE-14 (c)；工程開發1 CORE-2；T38 |

**ModelCallRecord（模型呼叫與用量）**——內容不含受限制資料

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `call_id`、`run_id`、`project_id` | 呼叫 ID 與歸屬 | id | 是 | AI-CORE-01、FR-CORE-13 |
| `called_at` | 呼叫開始時間；同一 run 內依此排序判斷「地端失敗後是否改走外部」，不靠紀錄排列順序 | ts | 是 | FR-CORE-12、AI-CORE-01（AI科學家 T17） |
| `sensitivity` | 請求的資料標籤 | enum | 是 | FR-CORE-11 |
| `route` | 路徑：地端／外部 | enum{onprem, external} | 是 | FR-CORE-11、13；demo「地端」＝本機小模型（**假設**） |
| `tokens`、`latency_ms`、`cost` | 用量、耗時、成本 | int、int、number | 是 | FR-CORE-13 |
| `outcome` | 成功／失敗／被預算擋 | enum{ok, error, blocked_budget} | 是 | FR-CORE-12、13 |

**RetractionRecord（撤回操作紀錄）**

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `project_id` | 所屬專案 | id | 是 | FR-CORE-01；T67 依實作補 |
| `evidence_ref` | 被撤回的證據版本（使用者撤回時看到的那一版） | ref<Evidence> | 是 | FR-CORE-15 |
| `affected_refs` | 因此被標「待複核」的結論；**指向撤回時新寫入的那一版**（`review_flag`=pending_review，經 `system_version`） | list<ref> | 是（可為空） | FR-CORE-15 (a) |
| `actor_id`、`at` | 操作者與時間 | id、ts | 是 | FR-CORE-15 (c) |
| `reason` | 撤回原因 | text | 否 | 待確認（Q-005） |

**AuditRecord（被拒請求紀錄，CORE-4）**——非版本化，只新增。**只存誰、何時、哪個操作、錯誤碼與出錯欄位名，不存請求內容與錯誤訊息**（NFR-CORE-03）

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `project_id`、`actor_id`、`at` | 專案、操作者、時間 | id、id、ts | 是 | NFR-CORE-05 |
| `operation` | 被拒的操作（如 `POST /api/v1/projects/{project_id}/objects`） | text | 是 | NFR-02 |
| `code` | 錯誤碼（not_found、validation_failed、stale_version…） | text | 是 | CORE 草案 §4.2 |
| `params` | 出錯的欄位名（不含值） | list<text> | 否 | NFR-CORE-03 |

**稽核時間序（AuditEntry，只在 API 回應出現，不儲存）**：`list_audit_records` 把被拒請求、Decision、ExportRecord、RetractionRecord 合併成一份時間序，每列 `{at, actor_id, kind enum{rejected_request, decision, export, retraction}, outcome, target_ref, code, detail}`，`detail` 只放欄位名或受影響引用的 key（NFR-CORE-05）。

**DataRoutingAssignment（指定資料走地端，ONPR-1）**——demo：本專案任何成員都可指定、可發起地端分析，他案成員不行（由 FR-CORE-01 專案隔離擋）；分級 unknown 的資料不需指定，固定走地端（PM 暫定，2026-12-21）

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `data_ref` | 被指定的資料 | ref | 是 | FR-ONPR-01 |
| `route` | 指定路徑（demo 只有地端） | enum{onprem} | 是 | FR-ONPR-01 |
| `assigned_by`、`assigned_at` | 指定人與時間（demo 不檢查角色；真案限資料負責人） | id、ts | 是 | FR-ONPR-01；角色限制 demo 不強制（A.9 第 4 項） |

### A.8 血緣走查路徑（驗 FR-CORE-04）

正式需求 `RequirementItem` → `issue_ref`（問題）→ `Issue.prototype_version_ref`（版本）→ `evidence_ids`（測試證據，回查 `round_ref`、`consent_scope`、`reviewer_id`）→ `decision_ref`（核可決策，回查 `decided_by`／`decided_at`／`target_ref` 版本）。0→1 經 HNDF 帶入者再沿 `Round.carried_items[].source_ref` 回到 0→1 來源版本。

### A.9 本附錄的待確認

1. 版本號採遞增整數（假設）；`idempotency_key` 各層格式（本檔規則 6）。
2. `Decision` 統一單一物件、以 `decision_type` 區分——若 T02 偏好分表，需在此先改。
3. `Run.status` 名稱與 05 §4.4 草案、LangGraph 內部狀態的對應（ADR-002）。
4. demo 不分角色（使用者 2026-12-21），FR-ONPR-01「只有資料負責人可指定」與 FR-TRIA-07 等角色限制在 demo 不強制；真案前須補角色模型。
5. ~~`success_criteria`／`delta` 的結構化計算式（Q-002）~~：已決（使用者 2026-12-21），複測完成比例 > 70% 為達標，`delta` 只當參考。剩：`reason` 在非方向決策是否必填。
6. ~~KICK `ready` 須判定條件經確認~~：使用者 2026-12-21 確認成立，已反映於 `Project.status`。
7. 一份 KickoffSetup 有多條 `need_hypotheses` 且要逐條分類時，EvidenceStance 需加假設索引或 ID（demo 只有一條，延後）。
8. ~~任務層冪等鍵~~：PM 2026-12-21 核定選項 A，已改 §3 規則 6、ADR-006、05 §4.2（T13）。剩：雜湊演算法與鍵保存期限。
9. Evidence `privacy_status` 在 demo 匯入預設 sanitized（待確認）。
10. A.10：ADR-010 U1～U4 已由使用者 2026-12-21 決定；剩上下文上限、逾時秒數、GuideMessage 保存期限（Q-005）待確認。

### A.10 AI 管家（ADR-010 已接受；欄位清單隨本附錄為草案，T60）

**GuideMessage（對話訊息）**——非版本化；受專案隔離。**對話串屬於發起它的使用者，只有本人看得到、刪得掉**（使用者 2026-12-21 改為可刪除，ADR-010 U1）。保存期限隨 Q-005，**待確認**

**刪除規則（T81）**：
- **誰能刪**：只能刪自己的對話串（`thread_id` 的第一則訊息 `created_by`＝本人）；以整串為單位，不逐則刪。
- **方式：軟刪＋清除內容**。該串每則訊息的 `content`、`context_refs`、`citations`、`next_actions` 實際清空，加上 `deleted_at`、`deleted_by`；只留下 `message_id`、`thread_id`、`role`、`mode`、`proposal_ref`、`call_id`、時間等中繼資料。**內容真的不再存在於資料庫**（不是只隱藏）。選軟刪不選硬刪，是因為 EditProposal 與已套用版本要能回指（見下）。
- **EditProposal**：未套用的建議（status 為 pending 或 stale）一併清除 `edits` 內容並標 withdrawn，不能再套用；**已套用的建議保留原樣**，因為它是已套用版本的來源依據。
- **已套用的版本不受影響**：`source_proposal_ref` 照舊指向該 EditProposal，畫面仍顯示「AI 建議、某人確認」；回指到的對話訊息只剩中繼資料。
- **操作紀錄**：寫一筆稽核（AuditEntry `kind`=guide_thread_deleted），只記操作者、時間、`thread_id`、訊息數，不記內容。
- ModelCallRecord 本來就不含內容，不受影響。


| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| `message_id`、`project_id`、`thread_id` | 訊息、專案、對話串 | id | 是 | US-012 |
| `role` | 誰說的：使用者／AI | enum{user, assistant} | 是 | US-012 |
| `mode` | AI 回覆的類型：下一步引導／修改建議 | enum{guide, revise} | 條件：`role`=assistant 時必填 | ADR-010 §2.3、2.4 |
| `content` | 訊息文字（使用者輸入，或 AI 給人看的說明）；對話串刪除後清空 | text | 是（刪除後為空） | US-012 |
| `deleted_at`、`deleted_by` | 對話串刪除的時間與操作者（只能是本人） | ts、id | 否 | 使用者 2026-12-21 |
| `context_refs` | 組上下文時實際送給模型的物件 | list<ref> | 條件：assistant 必填 | ADR-010 §2.1 |
| `citations` | 回答引用的物件；**只能是 `context_refs` 的子集**，其他由伺服端剔除 | list<ref> | 條件：assistant 且回答含事實陳述時至少一筆 | ADR-010 §2.1 |
| `next_actions` | 下一步建議：每項 `{action_id, label, route, reason, citations}`；**`action_id` 必須來自規則推算的清單**（ADR-010 §2.4），`route` 隨之決定，模型不能自創 | list<object> | 條件：`mode`=guide | ADR-010 §2.4 |
| `refusal`、`redirect_route` | 使用者要 AI 代為判定／核可／決策時拒絕，並指向該動作的頁面 | bool、text | 否（預設 false） | ADR-010 §2.8 |
| `proposal_ref` | 這則 revise 回覆產生的修改建議 | ref<EditProposal> | 條件：`mode`=revise 且有建議 | ADR-010 §2.3 |
| `call_id` | 對應的 ModelCallRecord | id | 條件：assistant 必填 | FR-CORE-13 |
| `error` | 失敗原因（如地端不可用、預算已達）；有值時其他 AI 欄位為空 | text | 否 | ADR-010 §2.6 |
| `sensitivity` | 使用者輸入一律 unknown；AI 回覆取上下文最高一級 | enum | 是 | ADR-003 |
| `created_by`、`created_at` | 使用者 ID 或 `module:guide`；時間 | text、ts | 是 | — |

**EditProposal（AI 修改建議）**——版本化物件但只有 v1，寫入後固定（`allow_new_version`=false）；`origin` 固定 ai_draft

| 欄位 | 業務意義 | 型別 | 必填 | 來源 |
| :--- | :--- | :--- | :--- | :--- |
| 共同信封 | 見 A.1；`created_by`=`module:guide` | — | 是 | — |
| `origin` | 固定 ai_draft | enum Origin{human, ai_draft} | 是 | ADR-010 §2.3 |
| `target_ref` | 要修改的物件與版本；只能是 KickoffSetup、TestPlan、或 `review_status`=unreviewed 的 Deliverable | ref | 是 | ADR-010 §2.3（U2） |
| `instruction_ref` | 使用者提出要求的那則訊息 | ref<GuideMessage>（以 `message_id`） | 是 | US-012 |
| `edits` | 每項 `{field, after, reason, citations}`；`field` 只能是目標的使用者可填欄位；`before` 由伺服端依 `target_ref` 帶出，不存 | list<object> | 是（至少一項） | ADR-010 §2.3 |
| （`status`） | **不儲存，讀取時推算**：目標任一版本的 `source_proposal_ref` 等於此建議→applied；目標最新版已不是 `target_ref`→stale；其餘→pending | enum{pending, applied, stale}（只在 API 回應出現） | — | T38 原則 |

**套用後的新版本（定案，T78；回答工程開發2 T74 與 GUIDE 草案 §6 #3）**：

| 欄位 | 業務意義 | 型別 | 必填 | 寫入方式 | 加在哪些物件 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `source_proposal_ref` | 這一版是套用哪一份 AI 修改建議產生的；畫面據此顯示「AI 建議、某人確認」 | ref<EditProposal> \| null | 否（預設 null） | **系統欄位（計算結果類）**：列入該模型 `system_fields`，由擁有模組（kick、plan、dlvr）在套用時經 `new_version(…, computed={"source_proposal_ref": …})` 寫入；使用者與 API 不能填 | KickoffSetup、TestPlan、Deliverable（只有這三種可被 AI 建議修改，ADR-010 U2） |

- **不沿用到後續版本**：只描述「這一版」的來源。之後使用者手動再存一版時，新版本的值回到 null（`new_version` 由前版複製欄位時，模組須以 `computed={"source_proposal_ref": None}` 覆寫，或 core 對此欄位不複製——實作二選一，結果須一致）。
- `created_by` 為按下套用的人（ADR-010 U3）；與 Deliverable 既有的 `origin` 無關，`origin` 不因套用而改變。
- 套用前檢查：EditProposal 的 `target_ref` 必須等於目標目前最新版，否則 StaleVersion（建議已過期）。

**禁止由模型產出的鍵**：`outcome`、`decision`、`verdict`、`approved`、`review_status`，以及所有系統欄位、計算結果；出現即剔除。

### A.11 DIRC、ONPR、HNDF、DLVR 草案提出的契約決定（T81，2026-12-21；demo 版已核定，P1～P4 仍提議中）

> 來源：工程開發1 T73（DIRC、ONPR、HNDF API 草案）、工程開發2 T74（DLVR）。本節是架構師的決定與提議；標「待使用者決定」者另列 PM。**文件規劃期：程式尚未改動**，下列契約變更等使用者說「開始開發程式碼」後實作。本節若與上文衝突，以本節為準，下次整理時併回各節。

**1. HNDF 帶入項的位置（HNDF D1，阻擋 HNDF-1）——決定採 B：新物件 HandoffRecord，Round 不動**（使用者 2026-12-21 確認：交接時另開 1→100 新專案；**取代 archive C6**）

理由：Round 的意義是「第 N 輪使用計畫版本 V，開始即固定」，CMPR 的事前標準依賴這個不變量（FR-CORE-05 (c)）。交接發生在測試計畫之前，帶入的是新專案的起點，不是一輪測試；把它塞進 Round 會同時破壞「1→100 輪次必有計畫」與「輪次固定」兩條。A 案（放寬 Round）因此不採用。A.2 的 `Round.carried_items`、`Round.gaps` **移除**，改放這裡；`Project.source_project_ref` 保留。

**HandoffRecord（0→1 交接紀錄）**——版本化物件，每個由交接建立的 1→100 專案一份，存在**新專案**內；`check_refs_in_project`=false（來源引用跨專案）

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| 共同信封 | `project_id`＝新專案 | — | 是 | — |
| `source_project_ref` | 來源 0→1 專案 | ref<Project> | 是 | 計算結果（HNDF，`computed`） |
| `decision_ref` | 開啟所依據的方向決策（proceed） | ref<Decision> | 是 | 計算結果 |
| `carried_items` | 每項 `{kind, source_ref, override, override_reason}`：`kind`∈{segment, problem, hypothesis, prototype, success_criteria, evidence}；`source_ref` 指 0→1 物件版本，**永不改**；`override` 為在新輪次修改後的文字（null＝沿用來源） | list<CarriedItem> | 是 | `kind`、`source_ref` 為計算結果；`override`、`override_reason` 為使用者可填 |
| `gaps` | 缺漏的帶入類別與原因 | list<{kind, reason}> | 是（可空） | 計算結果 |

- **修改帶入項（FR-HNDF-03）**：寫 HandoffRecord 的新版本、只改該項 `override`（`expected_prev_version`）；`source_ref` 不變，所以「改自 0→1 v1」可由 `source_ref` 加 `override` 是否為 null 推得，不需要另建物件或 `derived_from`。`evidence` 類不可 override（證據是事實）。0→1 來源物件一律不被寫入。
- `Project.source_project_ref`：列入 Project 的系統欄位，只有 HNDF 經 `computed` 寫入。`Project.status` 對 1→100 專案無意義，前端不讀（HNDF D4）。
- Round：交接**不建立** Round；1→100 的第 1 輪照常由 PLAN 在有測試計畫後建立。
- 新專案成員（HNDF A8／D3）：**待使用者決定**（見下方清單 P2）。
- **跨專案讀取的範圍（HNDF D3，定案）**：`resolve_as` 與專案隔離**不放寬**。唯一例外是 HandoffRecord 本身可以存跨專案的 Ref（`check_refs_in_project`=false，只影響寫入時的引用檢查）。解析帶入項內容（`resolved`）時，core 提供專用的唯讀方法，**以呼叫者身分**檢查他是否為來源專案成員：是才回內容，否則回 `access`=source_project_no_access 與空內容。因此不存在「透過新專案讀到來源專案」的路徑（FR-CORE-01）。
- **已知落差（HNDF D11）**：撤回不跨專案。來源 0→1 專案的證據被撤回時，新專案的 HandoffRecord 不會被標待複核；`resolved` 讀取時會顯示該證據已撤回，但新專案的匯出閘不會因此擋下。demo 接受，真案需設計跨專案撤回通知。

**2. Decision（direction）的證據要求（DIRC D1）——使用者 2026-12-21 確認**

- `proceed`、`pivot`：`evidence_ids` **至少 1 筆可用真人證據**（依第 7 點「可用證據」共用定義），且理由必填。
- `need_evidence`、`stop` 可為空（「沒有證據」正是需要補證或停止的情境）。
- 方向決策頁的 AI 分類（EvidenceStance）**只供參考**；核可條件由 PM 依證據自行判斷，**不設硬性門檻**（例如不以支持比例自動判斷）。

`adoption` 照舊必填（CMPR 由系統帶入兩輪證據）。A.5 Decision 的 `evidence_ids` 必填條件改為：`decision_type`=direction 且 `outcome`∈{proceed, pivot}，或 `decision_type`=adoption。

**2b. 交付物在地端不可用時（使用者 2026-12-21）**

產生交付物的 run 失敗、PM 選「改走人工」時，DLVR 建立三份**空白草稿**：`origin`=human（Origin 列舉已有 human，不需新增）、`review_status`=unreviewed、`source_decision_ref` 同採用決策、`body` 只含各類文件的章節標題樣板；畫面標「人工撰寫」。PM 之後的編輯照一般編輯（新版本）。不呼叫模型，所以地端與預算狀態都不影響。

**3. 通用決策端點（DIRC D2）——決定：通用 `POST /decisions` 不收任何 `decision_type`**

direction（DIRC）、approval（REDS）、adoption（CMPR）、deliverable_review（DLVR）都有各自模組的檢查（證據集比對、核可版本、判定結果、逐項審核），通用端點會繞過它們。通用端點只保留讀取（`GET /decisions`）；寫入一律經各模組端點，由模組呼叫 core 的 `record_decision`。

**4. Decision 與撤回（DIRC D8）**：Decision 寫入後固定（`allow_new_version`=false），撤回流程**不為 Decision 寫狀態版本**。「依據證據已撤回」在讀取時推算（`evidence_ids` 中任一筆已撤回），回應加 `basis_retracted: bool`。

**5. ONPR 的審核佇列與來源（ONPR D3、D2）**

- **佇列**（D3）：採工程開發1 提議。審核佇列＝TRIA 證據清單（EvidenceOut 已有 `analysis_mode`、`analysis_source`，`?kind=ai_observation` 已可篩選，只需補文件說明）。研究員「判讀可採用」＝以自己名義登錄一筆人工研判（`kind=human_observation`、`analysis_mode=manual`），**AI 結果本身維持 `usable=false`，不被改寫**。
- **防止重複採用**：同一來源證據版本、同一段落、同一研究員只能有一筆人工研判；重複送出回既有那一筆（伺服器以這三者組建立層鍵，不靠用戶端鍵）。
- **不需要 onpr→tria.service 依賴**（工程開發2 建議）：可用性規則（四項血緣欄位齊全）搬到 `core/contracts`；ONPR 直接用 core 的 `create_v1`（人工研判，`created_by`＝研究員）／`create_v1_by_module`（地端結果），可用性經 `computed={"usable": …}` 寫入。
- **來源與血緣**（D2；工程開發2 指出的「血緣斷裂」）：Evidence 新增欄位 `derived_from`（工程開發2 的命名，取代草案的 `source_refs`）：

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| `derived_from` | 這筆證據從哪些證據版本得出：地端結果指向被分析的逐字稿；人工研判採用 AI 結果時同時指向原逐字稿與該 AI 結果 | list<ref<Evidence>> | 條件：由 ONPR 產生（`analysis_mode` 為 onprem 或 manual）時至少一筆 | **系統欄位**（計算結果），只經 `computed` 由 ONPR 寫入 |

  因為是 Ref，撤回流程沿 `references_to` 追得到：原逐字稿被撤回時，AI 結果與依它登錄的人工研判都會被標待複核，受影響的匯出被擋（FR-CORE-15）。
- **來源標記不開放給 API**（工程開發2 洞 2）：`analysis_mode`、`analysis_source`、`derived_from` 一併列入 `Evidence.system_fields`，只能由 ONPR 經 `computed` 寫入；TRIA 的公開登錄端點繼續拒收，避免真人證據自填來源標記。

  `analysis_source` 保留為人看得懂的定位文字（`資料ID#段落號`）。段落：demo 不另存段落結構，約定 `content` 以換行切分、第 1 行＝第 1 段；資料名稱取首行前 20 字（顯示用，不存）。
- **DataRoutingAssignment**（ONPR §2.1）：採工程開發1 提議，做成帶共同信封的版本化物件、`allow_new_version`=false（只有指定、沒有取消）。A.7「非版本化」的分類改為此說明。
- **呼叫粒度**（ONPR D6）：**每份資料一次模型呼叫**，讓「部分資料失敗＝PARTIAL」（FR-ONPR-11）可驗；耗時隨資料數增加，demo 可接受。
- **受限制內容比對**：ONPR 草案寫「連續 8 字」，依 ADR-008（T78）改為 6 字。

**6. 逾時（ONPR D11 與 GUIDE）——決定：兩個值，依互動性分開**

- AI 管家（同步、使用者在等）：60 秒（ADR-010）。
- Worker 長任務（預檢、地端分析、方向分類、產生交付）：`model.timeout` 120 秒。冷啟動（實測 57 秒）兩者都容得下。設定檔分開兩個鍵，不共用。

**7. Run 與列舉的補充（待實作清單）**

| 項目 | 內容 | 來源 |
| :--- | :--- | :--- |
| `Run.error_code` | 機器可讀的失敗原因，enum{local_model_unavailable, budget_exceeded, model_output_invalid, timeout, internal}；`ERROR` 時必填，`error_reason` 保留給人看。ONPR 的 `UNAVAILABLE` 由 `error_code`=local_model_unavailable 推得，不再靠掃模型呼叫紀錄；PREC 同樣使用 | ONPR D4、工程開發2 |
| `model_output_invalid` | 升為 core 共用錯誤碼（PREC、DLVR 目前各一份） | DLVR #7 |
| `TaskType` | 補 `direction_classify`（DIRC）；`generate_deliverables` 已列（T78） | DIRC D4 |
| EvidenceStance | 契約（A.5 已定欄位）尚未進程式，需加檔並註冊 `OBJECT_KINDS` | DIRC D4 |
| DataRoutingAssignment | 同上（見第 5 點） | ONPR D2 |
| HandoffRecord | 新物件（見第 1 點） | HNDF D1 |
| `Project.source_project_ref` | 列入系統欄位，`create_project` 經 `computed` 接收 | HNDF D2 |
| `Evidence.derived_from` | 新欄位，系統欄位（見第 5 點）；`analysis_mode`、`analysis_source` 也列入 `system_fields` | ONPR D2、工程開發2 |
| 「可用證據」共用函式 | core 提供單一定義：`kind`∈{human_observation, survey_response}（**使用者 2026-12-21 修訂**，A.12 第 19.1 點）、`usable`=true、`retracted`=false；DIRC 的證據集、TRIA 的判定依據、HNDF 的帶入證據都呼叫它（ONPR 佇列加入後清單會混有 ai_observation，各模組不得自己判斷） | DIRC、工程開發2 |
| 可用性規則 | 從 TRIA 搬到 `core/contracts`，ONPR 共用 | 工程開發2 |
| `Decision.basis_retracted` | 讀取時推算，不存（見第 4 點） | DIRC D8 |

**8. 待使用者決定（交 PM）**

| 編號 | 問題 | 選項 | 架構師推薦 |
| :--- | :--- | :--- | :--- |
| P1 | 同一個方向決策能不能開多個 1→100 專案（HNDF D8） | 允許／一個決策只能開一個 | 允許；預覽畫面列出已由此決策開過的專案，避免誤開 |
| P2 | 交接建立的新專案成員是誰（HNDF A8、D3） | 開啟者＋來源專案當下所有成員／只有開啟者，其他人另外邀請 | 前者（demo）：帶入內容是引用，成員讀不到來源就看不到帶入項 |
| P3 | 可外送（exportable）資料能不能用地端分析（ONPR D7） | 可，指定後視同機敏／不可 | 可，指定後視同機敏 |
| P4 | 缺項時能不能開新輪次（HNDF D10） | 允許並標 PARTIAL／擋下 | 允許並標 PARTIAL（缺項逐項列出） |

### A.12 範圍擴大的新物件契約（T97，2026-12-21；**提議中（D-005 擴充）**）

> 來源：使用者 2026-12-21 決定 D-005（範圍擴大）、D-006（demo 雲端路由）；規則依據 [ADR-011](./ADR-011-external-community-data-acquisition.md)～[ADR-015](./ADR-015-synthetic-persona-and-debate-contract.md)。**本節是提議，不屬於已接受的 demo 版**；上文 A.1～A.11 一字不改。本節與上文衝突時，以上文為準，並列入第 9 點待確認。
>
> **共通規則（全部沿用上文，不另立）**：版本化物件帶 A.1 共同信封、(`id`,`version`) 唯一、改動寫 `version+1`；v1 必帶 `Idempotency-Key`（建立層）；產生它的模型任務走 Run 與任務層冪等鍵（`project_id`＋`task_type`＋排序後 `input_refs` 的雜湊）；同一 run 內的節點重試走節點層鍵（`run_id`＋節點＋輪次）。系統欄位一律經 `computed={…}`；衍生狀態不存（D6）。`sensitivity` 依 ADR-003：取所有輸入參照中最高一級，未知視同機敏，D-006 下只有 `exportable` 可走雲端。

**1. Evidence.kind 新增兩值**（A.4 的列舉擴充為 `{human_observation, ai_observation, market, competitor, public_post, survey_response}`）

| 值 | 意義 | 額外規則 |
| :--- | :--- | :--- |
| `public_post` | 外部公開社群貼文（ADR-011） | 新增欄位 `source_platform`（enum{ptt, dcard, mobile01, other}）、`source_url`（text）、`posted_at`（ts）、`author_hash`（平台代號雜湊，**系統欄位**，由匯入器計算；不存原帳號）。`sensitivity` 預設 unknown。`round_ref` 在 0→1 指向收集用的輪次（**待確認**：0→1 外部來源是否要另立輪次，見第 9 點） |
| `survey_response` | 外部填答者的問卷回覆（ADR-014） | 新增欄位 `access_link_ref`（ref<AccessLink>）、`respondent_label`（建立連結者填的代號，如「專家 A」）、`answers`（list<{question_id, value}>）。`created_by`=`module:survey`（填答者不是使用者）。`sensitivity` 預設 unknown |

**證據身分（使用者 2026-12-21 決定，見第 19.1 點）**：`survey_response` 計入可用真人證據（0→1 與 1→100 皆適用）；`public_post` 不計入，只能被 Hypothesis、痛點分群、概念書引用為來源。

**2. PrototypeVersion 擴充（A.3 既有物件，ADR-012）**——既有欄位與核可推算不變，新增：

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| `origin` | 人工提供／AI 產生 | enum Origin{human, ai_draft}（沿用既有列舉） | 是（既有資料視為 human） | 第一版決定，跨版本沿用 |
| `bundle_ref` | 靜態檔組在原型存放區的位置與雜湊 `{path, sha256}` | object | 條件：`origin`=ai_draft | 系統欄位（產生原型的模組計算） |
| `candidate_group` | 同一次「產 3 個提案」的群組 ID | id | 條件：視覺提案時必填 | 一般欄位 |
| `stage` | 視覺提案／可互動版 | enum{visual_candidate, interactive} | 條件：`origin`=ai_draft | 一般欄位 |
| `screens`、`hotspots` | 畫面清單、可點處清單（對應 HTML 的 `data-screen`、`data-hotspot`，檢查見 ADR-012 H1、H2） | list<{screen_id, name}>、list<{hotspot_id, screen_id, goes_to}> | 條件：`stage`=interactive | 一般欄位 |
| `demo_data_marked` | 是否含示範資料標示 | bool | 條件：`stage`=interactive | 一般欄位 |
| `coverage` | 概念書功能覆蓋表 `{feature_id, covered}`，未涵蓋者必須列出（H5） | list<object> | 否 | **系統欄位**（計算結果） |
| `source_refs` | 產生時依據的概念書、設計提案版本 | list<ref> | 條件：`origin`=ai_draft | 一般欄位；構成任務層冪等鍵的 `input_refs` |

- `url` 在 `origin`=ai_draft 時由系統依 `bundle_ref` 組出原型來源網址（系統欄位）；`allowed_domains` 自動含該來源（ADR-012 第 6 點）。
- **「由人選定一個提案」不另立物件**：人在畫面選定後，以本人名義建立 `stage`=interactive 的新 PrototypeVersion，`based_on_ref` 指向被選的 candidate；`created_by`＝人。同一 `candidate_group` 中被引用者即「被選」（推算，不存）。

**3. AccessLink（免註冊連結，ADR-014）**——非版本化營運紀錄，只新增；撤銷以 `revoked_at` 更新原紀錄（同 Run 的可更新規則，帶 `updated_at`）

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| `link_id`、`project_id` | 連結 ID、所屬專案 | id | 是 | 系統 |
| `purpose` | 用途 | enum{survey_response, prototype_session, deliverable_view} | 是 | 建立時 |
| `target_ref` | 綁定的標的版本（問卷版本／PrototypeVersion／Deliverable） | ref | 是 | 建立時，之後不可改 |
| `token_hash` | 權杖雜湊（原權杖只在建立回應出現一次） | text | 是 | 系統 |
| `respondent_label` | 外部人代號 | text | 否 | 建立時 |
| `expires_at` | 到期時間（demo 預設 7 天，**假設**） | ts | 是 | 建立時 |
| `revoked_at`、`revoked_by` | 撤銷時間與操作者 | ts、text | 否 | 撤銷時 |
| `created_by`、`created_at`、`idempotency_key` | 建立者（必須是人）、時間、建立層冪等鍵 | — | 是 | — |

- （`active`）**不存**：未撤銷、未到期，且 `purpose`=deliverable_view 時標的無未遮蔽片段（ADR-014 第 6 點）。
- 問卷本身（題目、版本）用哪個物件：**待補**——建議新增 `Survey`（版本化，`origin`=ai_draft 的題目草稿經人確認後發布為新版本），本輪未列入 T97 範圍（第 9 點）。

**4. LiveSession（即時訪談場次，ADR-013）**——非版本化、可更新的流程狀態（同 Run 規則）；即時產物都是草稿，不是證據

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| `session_id`、`project_id`、`round_ref` | 場次、專案、輪次 | id、id、ref<Round> | 是 | 建立時 |
| `interviewer_id` | 主訪者（預設看遮蔽版；唯一可按「看原文」的人，每次查看留紀錄，第 20.7 點） | id | 是 | 建立時 |
| `status` | 進行中／已結束／待審核／已審核 | enum{live, ended, pending_review, reviewed} | 是 | 系統 |
| `raw_audio_uri`、`raw_transcript_uri` | 原始錄音與原文逐字稿在受控地端儲存的位置（**不存內容**） | text | 條件：`status`≠live | 系統；`privacy_status`=raw |
| `masked_segments` | 遮蔽版逐字稿段落 `{seq, start_ms, end_ms, speaker, text}`；`(session_id, seq)` 唯一，重送同段不重複 | list<object>（追加） | 是（可空） | 系統（地端遮蔽後追加） |
| `copilot_hints` | 離題提醒、接話建議 `{seq, kind, text}`，標「AI 建議」 | list<object>（追加） | 否 | 系統 |
| `guide_progress` | 訪綱各題是否已問 | list<{question_id, covered}> | 否 | **計算結果** |
| `consent_recorded_by` | 記錄受訪者同意錄音的人 | id | 是 | 人（**待確認**同意形式） |

- `sensitivity` 固定 sensitive，不可改；所有模型呼叫只走地端。
- 結束後經 ADR-008 人工審核，通過才建立 `Evidence`（`kind`=human_observation、`privacy_status`=sanitized、`source_uri` 指向審核後衍生物）；`masked_segments` 與 `copilot_hints` 本身不能被任何 `evidence_ids` 引用。

**5. SyntheticPersona（AI 人設，ADR-015）**——版本化

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| 共同信封 | `created_by`=`module:<產生模組>` 或人（匯入自有資料時） | — | 是 | — |
| `purpose` | 辯論用／受測用 | enum{debate, usability_test} | 是 | 一般 |
| `profile` | 名稱、背景、目標、痛點、用語風格 | object | 是 | 一般（AI 產出） |
| `grounding_refs` | 依據的證據或痛點群（F09「出自哪些真人證據」） | list<ref> | 是（**可為空**，第 20.4 點） | 一般 |
| `spot_checks` | 「像不像真人」抽查：指向 `PersonaSpotCheck`（第 19.4 點） | list<ref<PersonaSpotCheck>> | 否 | 只由人加入（新版本） |
| （`calibration`） | **不存**：`grounding_refs` 中至少 1 筆通過可用證據函式為 calibrated，否則 uncalibrated（第 20.4 點；抽查不屬校準） | enum | — | 推算 |

**6. DebateSession（辯論，ADR-015）**——版本化；每多一輪寫一個新版本

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| `persona_refs` | 參與人設 | list<ref<SyntheticPersona>> | 是（≥2） | 一般 |
| `topic_refs` | 辯論的痛點或主張來源 | list<ref> | 是 | 一般 |
| `turns` | 發言 `{round, persona_ref, stance, text}` | list<object> | 是 | 系統（模組追加，寫成新版本） |
| `stance_spectrum` | 立場光譜 | list<{persona_ref, position}> | 否 | **計算結果** |
| `unresolved_points` | 沒談攏的點（候選，供人勾選） | list<{point_id, text}> | 否 | **計算結果** |
| `max_rounds` | 輪數上限 | int | 是 | 一般（預設值**待確認**） |

- 每一輪是一個 Run（`task_type`=debate_round），任務層 `input_refs`＝本 DebateSession 的目前版本，所以同一輪不會重跑兩次；寫入新版本時檢查預期前版。

**7. SyntheticTestRun（AI 內測，ADR-015）**——版本化，寫入即固定（形態同 PrecheckReport）

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| `run_id` | 產生它的 run（`task_type`=synthetic_test） | id | 是 | 系統 |
| `persona_refs`、`prototype_version_ref`、`test_plan_ref` | 受測人設、原型版本、計畫版本 | list<ref>、ref、ref | 是 | 一般 |
| `sessions` | 每個人設的路徑、點擊、停留、放聲思考 `{persona_ref, steps[]}` | list<object> | 是 | 系統 |
| `heatmap`、`findings` | 卡點熱點、觀察 `{finding_id, location, text, confidence}` | object、list | 是（可空） | **計算結果** |
| `reportable_finding_ids` | 達信心門檻、可進報告的觀察 | list<id> | 是（可空） | **計算結果**（門檻**待確認**） |

- 觀察要進問題清單：以既有 `Issue`（`origin`=ai_observation，`trace_step_ids` 指向本物件 `sessions` 的步驟）建立，規則同 PREC。

**8. Hypothesis（待驗證假設，ADR-015）**——版本化；**只能由人建立**（`created_by` 必須是使用者，`create_v1_by_module` 拒絕）

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| `statement` | 假設內容 | text | 是 | 人 |
| `source_refs` | 來源：DebateSession（含 `point_id`）、痛點群、Evidence | list<{ref, point_id?}> | 是（≥1） | 人勾選 |
| `validation_plan` | 排進哪裡 | enum{survey, interview_guide, none} | 是 | 人 |
| `status` | 未驗證／驗證中／已驗證／已否定 | enum | 是 | 人（新版本） |
| `evidence_ids` | 驗證結果的證據，**只收「可用證據」共用函式通過者** | list<ref<Evidence>> | 條件：`status`∈{已驗證, 已否定} | 人 |

**型別上不能當證據的物件（對照 ADR-015 第 2 點；第 17 點再加四種）**：`SyntheticPersona`、`DebateSession`、`SyntheticTestRun`、`LiveSession` 的任何欄位、`PrototypeVersion.coverage`、`Evidence`(`public_post`)。（`survey_response` 依使用者 2026-12-21 決定計入可用證據，不在此列。）所有 `evidence_ids`、`cited_evidence_ids` 欄位的寫入檢查一律只收 `ref<Evidence>` 且經「可用證據」函式；上述物件的參照放進去即拒絕（錯誤碼沿用 CORE 的引用類型錯誤）。

**10. 模型路由相關欄位（D-006，AI科學家 T95 §7）**

- `Run.error_code`（A.11）列舉加 `cloud_model_unavailable`：雲端模型連不上或供應商回錯，且依雙向不自動改走規則不改走地端（ADR-003、ADR-009 §6）。
- `ModelCallRecord` 加 `model`（完整模型 ID，text，必填），成本依模型核算；`route` 沿用 enum{onprem, external}。
- `ModelCallRecord` 加 `call_key`（text，必填；算法見 ADR-002 §6），續跑時據此判斷可否重用（T99b）。只存雜湊，不存輸入內容。
- **回放標示（demo）**：demo 主路徑是現場跑（`replay_source`=live、`transcript_source`=asr，使用者 2026-12-21 選 C）；`authored` 與 `recorded` 只用在備援。以錄製回放產生的結果（F11、F12 備援、runbook 方案 B）在其結果物件或 LiveSession 帶 `replay_source`（enum{live, recorded}，預設 live）與 `route`（錄製時的實際路由）；逐字稿另帶 `transcript_source`（enum{asr, authored}；`authored`＝人工撰寫的示範逐字稿）。畫面依此標「錄製回放」「示範逐字稿」。欄位名與 `docs/ai/f11-f12-recording-plan.md` §4 一致。
- AI 產出物件的 `sensitivity` 為**計算結果**（取 `source_refs`／`grounding_refs`／`input_refs` 中最嚴一級，ADR-003 R3）；人工只能改來源資料的分級。

**11. 第二輪決定（使用者 2026-12-21）對上文的修訂**

- **`survey_response` 算可用真人證據，`public_post` 不算**（使用者 2026-12-21）；函式定義與適用範圍以第 19.1 點為準（1→100 的 Judgment、Issue 也適用）。
- **0→1 外部來源的 `round_ref`**：不另立輪次。`public_post` 指向匯入當下該 0→1 專案最新的 Round；`survey_response` 指向其 `Survey.round_ref`（問卷發布時固定）。`question_or_task_ref` 一律指向該專案的 KickoffSetup。
- **名稱對照**（回應 AI科學家規格的「A.12 未列」）：「待驗證假設」＝第 8 點 `Hypothesis`；「視覺提案」＝第 2 點 `PrototypeVersion`（`stage`=visual_candidate，以 `candidate_group` 分組）；「遮蔽建議」＝第 15 點 `RedactionReview`；「報告段落」＝第 16 點 `ReportSection`。
- **AccessLink（第 3 點）**：PM 可停用分享連結（使用者決定 e）＝以人工操作寫入 `revoked_at`、`revoked_by`；平台不代寄問卷 Email（決定 c），只產生連結。
- **SyntheticPersona（第 5 點）**：AI 人設不計入真人有效樣本（決定 e）——任何「人數」「樣本數」的計算只數 `Evidence` 中可用證據函式通過者。

**12. Survey（問卷，F05／F06，ADR-014）**——版本化；題目草稿由 AI 產生，人確認後**發布**為新版本，發布後不可再改（要改就發新問卷）

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| `round_ref` | 所屬 0→1 輪次 | ref<Round> | 是 | 一般 |
| `questions` | 題目 `{question_id, text, type, options, hypothesis_ref?}`；`type` ∈ {scale_5, single, multi, open} | list<object>（≤15，**假設**） | 是 | 一般（AI 草稿或人改） |
| `skipped` | 「證據充足不問」的假設 `{hypothesis_ref, reason, cited_ids}` | list<object> | 否 | 一般 |
| `origin` | 第一版的來源 | enum Origin{human, ai_draft} | 是 | 第一版決定，跨版本沿用 |
| `published_at`、`published_by` | 發布時間與發布的人；有值即已發布 | ts、id | 否 | 人工操作（新版本） |
| `stats` | 分數分布、排序、回覆數 | object | 否 | **計算結果**（依 `survey_response` 算） |

- 已發布的版本才能建立 AccessLink（`purpose`=survey_response）。開放題的分群是 AI 推測，存在 `OpenAnswerCluster`（第 19.4 點）。
- AI 可提議修改的對象：只限未發布版本（ADR-010 §6.3）。

**13. ConceptBook（產品概念書，F07）**——版本化；整份是 AI 草稿，由人審核

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| `sections` | 7 段 `{key, body, unverified[]}`；`key` ∈ {w5h1, persona_card, value_prop, feasibility, tradeoffs, mvp_scope, human_ai}，各恰一次 | list<object> | 是 | 一般（AI 草稿或人改） |
| `source_refs` | 產生時依據的 KickoffSetup、PainPointCluster、Hypothesis、Evidence 版本 | list<ref> | 是 | 一般；構成任務層 `input_refs` |
| `origin` | 第一版來源 | enum Origin{human, ai_draft} | 是 | 第一版決定 |
| `review_status` | 未審核／已審核 | enum{unreviewed, reviewed} | 是 | 人工操作（新版本） |
| `similarity_report` | AI 人設與真人相似度：彙整 SyntheticPersona 的人工抽查 | object | 否 | **計算結果** |

- `feasibility` 段的三向固定為市場、技術、策略／商業（使用者決定 e）。
- 段落中 `[ev:<ID>@<版本>]` 只能引用 `Evidence`；人物卡不能引用 SyntheticPersona 當證據。
- AI 可提議修改：只限 `review_status`=unreviewed（ADR-010 §6.3）。

**14. Project 與 Run 的新增欄位**

| 物件 | 欄位 | 意義 | 型別 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| Project | `guide_input_sensitivity` | AI 面板使用者輸入的分級（ADR-010 §6.4） | enum{exportable, sensitive, unknown}（預設 sensitive，使用者 2026-12-21） | 資料負責人；demo 為任一專案成員，寫人工紀錄（第 19.2 點） |
| Run | `heartbeat_at` | 最後一次心跳（ADR-006 §6.2） | ts | 系統 |
| Run | `attempt` | 第幾次執行（停住重排即 +1） | int（從 1 起） | 系統 |
| Run | `queue` | 所在佇列 | enum{local_gpu, cloud} | 系統（依路由與 `task_type`，ADR-006 §6.1） |
| Run | `route_override` | 人按「改用地端重試」時為 onprem；列入任務層冪等鍵 | enum{onprem}（可空） | 由人觸發的建立請求 |
| Run | `created_by` | 發起者（通知收件人之一，另含專案其他成員，ADR-006 §6.3） | text | 系統 |

- `Run.status` 不新增值；`Run.error_code` 列舉加 `stalled`（停住超過重試上限）。
- **A.7 `TaskType` 補新值**（已由第 19.8 點的合併清單取代）：`generate_prototype`、`debate_round`、`synthetic_test`、`media_transcribe`、`survey_draft`、`pain_cluster`、`concept_book`、`report_narrative`、`redaction_suggest`。佇列歸屬見 ADR-006 §6.1。

**15. RedactionReview（遮蔽審核，F12，ADR-008）**——版本化；每份逐字稿一份，研究員逐筆處理即寫新版本

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| `transcript_ref` | 被審核的逐字稿（LiveSession 或匯入的影音） | ref | 是 | 一般 |
| `items` | 建議與處理 `{item_id, paragraph, offset, length, kind, source, decision}`；`source` ∈ {rule, ai}，`decision` ∈ {pending, accepted, edited, rejected, manual_added} | list<object> | 是 | 系統產生建議；`decision` 只由人改 |
| （`complete`） | **不存**：所有 `items` 都不是 pending 才為真，才可按「送分析」 | bool | — | 推算 |

- **不存 `span` 原文**：只存段落位置、位移、長度與類別；原文是受限制內容，只在逐字稿本體權限內（ADR-008）。
- 模型層失敗時只產生規則層建議，不自動放行。
- `sensitivity` 固定 sensitive。

**16. ReportSection（報告段落，F13／F14）**——**已由第 20.1 點 `ReportNarrative` 取代**（下表留作歷史）。版本化；AI 草稿，一個發現一段

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| `finding_ref` | 對應的發現（Issue 或 SyntheticTestRun 的 `finding_id`） | ref 或 id | 是 | 一般 |
| `subject` | 真人發現／AI 受測者發現（不混列） | enum{human, ai_tester} | 是 | 系統 |
| `narrative` | 說明（≤120 字，含 `[ev:<ID>@<版本>]`） | text | 是 | 一般（AI 草稿或人改） |
| `key_moments` | `{clip_id, label, note}`；`label` ∈ {say_do_gap, abandoned, other} | list<object> | 否 | 一般 |
| `origin` | 來源 | enum Origin{human, ai_draft} | 是 | 第一版決定 |

- 數字（卡住人數、完成率、複測新增指標）由程式算、在讀取時附上，不存在本物件；複測新增指標（時間、求助次數、感受分數）**只作參考**，不影響 CMPR 達標判定（使用者決定 e）。
- `clip_id` 只能指向已遮蔽片段。

**17. PainPointCluster（痛點群，F03，ADR-011）**——版本化；整份是 AI 整理，由人選要解決的痛點

| 欄位 | 業務意義 | 型別 | 必填 | 寫入 |
| :--- | :--- | :--- | :--- | :--- |
| `source_kind` | 來源 | enum{public_post, competitor_review} | 是 | 系統 |
| `clusters` | `{cluster_id, title, summary, evidence_refs[], quotes[{evidence_ref, quote}], who[]}`；群數 ≤8、每群引述 ≤3 | list<object> | 是 | 系統（AI 整理） |
| `unclustered_refs` | 沒歸到任何一群的貼文 | list<ref<Evidence>> | 是（可空） | 系統 |
| `counts` | 每群「N 則貼文／M 個來源」 | list<object> | 是 | **計算結果**（由 `evidence_refs` 算，模型不寫數字） |

- `quotes[].quote` 必須是對應 Evidence 原文的連續子字串（寫入檢查）。
- **痛點群不是證據**：不能出現在任何 `evidence_ids`；可被 SyntheticPersona `grounding_refs`、Hypothesis `source_refs`、ConceptBook `source_refs` 引用。
- 「型別上不能當證據的物件」清單（第 8 點之後）加入 `PainPointCluster`、`ConceptBook`、`ReportSection`、`RedactionReview`。

**18. Notification（通知，ADR-006 §6.3）**——非版本化，只新增；已讀以 `read_at` 更新

| 欄位 | 業務意義 | 型別 | 必填 |
| :--- | :--- | :--- | :--- |
| `notification_id`、`project_id`、`recipient_id` | 通知、專案、收件人 | id | 是 |
| `kind` | run_failed／run_partial／run_blocked_budget（T108；原 budget_blocked 改名） | enum | 是 |
| `run_ref`、`error_code` | 對應 run 與錯誤碼 | id、enum | 是 |
| `created_at`、`read_at` | 建立、已讀時間 | ts | 是／否 |

- 不存研究內容與錯誤訊息全文（ADR-008）。外部管道（Email 等）待確認。

**19. 第三輪收斂（T99c，2026-12-21：使用者與 PM 決定、T100／T102 回報）**

**19.1 可用真人證據（使用者決定，修訂 A.4、A.11 第 7 點與本節第 1、11 點）**

- 「可用證據」共用函式：`kind` ∈ {human_observation, survey_response}、`usable`=true、`retracted`=false。**0→1 與 1→100 一律適用**，包含 TRIA 的 `Judgment.evidence_ids`（判支持的依據）與 `Issue.evidence_ids`。`public_post` 不算，只能支持「補證」與 Hypothesis 驗證。
- 人數、樣本數：只數可用證據函式通過者；AI 人設不計入（決定 e）。

**19.2 資料負責人（PM 決定，demo）**：demo 不分角色，任一專案成員可擔任資料負責人、可改分級（含 `Project.guide_input_sensitivity` 與任何物件的 `sensitivity`）；每次改標寫人工紀錄（AuditRecord，記操作者、時間、物件、前後分級，不記內容）。真案前補角色（A.9 第 4 點）。

**19.3 專案草稿與信封（T102 a）**：對話式建立專案時，**第一則訊息就建立 Project v1（`status`=drafting，新增列舉值）**，之後的 `ProjectDraft` 帶正常 `project_id`，A.1 信封不放寬。drafting 專案只有建立者是成員、只有本人看得到；確認後 `status` 轉入既有流程（0→1 轉 KICK、1→100 轉 PLAN）。放棄的草稿專案由建立者刪除（軟刪），首頁不列。

**19.4 新物件（T102 b；名稱以本表為準，欄位細節以 T102 SRS／API 草案為準，T101 收斂時併入本附錄）**

| 物件 | 性質 | 寫入者 | 能否當證據 | 說明 |
| :--- | :--- | :--- | :--- | :--- |
| `ProjectDraft` | 版本化 | 人＋`module:intk` | 否 | 研究設定七項草稿，每項 `field_sources`∈{user, ai_inferred, empty}（系統欄位） |
| `SourceMaterial` | 版本化 | 人上傳；`summary` 由模組 | 本身否；分析結果另存 Evidence 才可 | 附件（文件、錄音、圖片、網址）；`sensitivity` 預設 unknown |
| `PainSelection` | 版本化，人工紀錄 | **只由人** | 否 | 人選定要解決的痛點與理由。**取代**第 17 點 `PainPointCluster.selected_cluster_ids`（該欄刪除）——AI 物件與人工選擇分開存，同 ADR-004 人工決策獨立紀錄原則 |
| `PersonaSpotCheck` | 版本化，人工紀錄 | **只由人** | 否 | 「像不像真人」抽查；第 5 點 `SyntheticPersona.spot_checks` 改為指向它 |
| `GapAnalysis` | 版本化，AI 草稿 | `module:surv` | 否 | 競品功能矩陣、評價抱怨、機會點（F05） |
| `OpenAnswerCluster` | 版本化，AI 整理、人可調 | 模組＋人 | 否 | 問卷開放題分群。**取代**第 12、17 點的 `PainPointCluster`（`source_kind`=survey_open）——該列舉值刪除，痛點群只收貼文與評價 |
| ~~`ResearchAdoption`~~ | — | — | — | **已併入 Decision**（`decision_type=research_adoption`，第 20.2 點） |

- `KickoffSetup` 加系統欄位 `ai_inferred_fields`（list<text>，由 INTK 依 `ProjectDraft.field_sources` 計算，經 `computed` 寫入），讓「AI 推測」標示在轉入 KICK 後不消失。
- `Survey`、`ConceptBook` 名稱照第 12、13 點；T102 草案的 `concept_generate` 是任務種類，不是物件名。

**19.5 原型選定流程（T102 c，修訂第 2 點「由人選定一個提案」）**

1. 人按「選定」（二次確認）＝**人發起** Run（`task_type`=generate_prototype、`created_by`＝人、`input_refs` 含被選的 candidate 與概念書）。選定者由 `Run.created_by` 讀出，不另存。
2. Run 產生的 interactive 版本 `created_by`=`module:prot`、`based_on_ref`＝被選 candidate、`bundle_ref` 此時才有（系統欄位）。
3. 人確認登錄（二次確認）＝由人寫新版本，帶 `confirmed_by`、`confirmed_at`（由 API 依操作者填入，走 `computed`，請求不得自帶）。原型階段完成＝存在 `confirmed_at` 非空的 interactive 版本。
4. 「被選」仍由「同一 `candidate_group` 中被 `based_on_ref` 引用者」推算，不存。

**19.6 二次確認做成 CORE 共用檢查（T102 d，對應 ADR-010 §6.1）**

- 所有**決策級端點**（人工把關、核可、決策、採納、送出、寄出問卷、開始內測、選定原型、確認登錄；**含 1→100 既有端點**：Judgment、核可、DIRC 決策、採納改版等）請求必帶 `confirmation`：`{acknowledged: true, shown_evidence_refs: [ref], unverified_count: int}`。
- CORE 提供單一檢查：缺少或 `acknowledged`≠true → 422 `confirmation_required`；伺服端依目前資料重算「依據」與「未驗證數」，與請求不符（期間資料變了）→ 409 `confirmation_mismatch`，畫面重新顯示確認框。
- 理由：面板按鈕與頁面按鈕呼叫同一支 API（ADR-010 §6.1），確認只能放在 API 才擋得住兩種入口。既有端點加必填欄位是破壞性變更，程式期一次改齊（列入 T101 清單）。
- `confirmation` 不存成獨立欄位；寫入的人工紀錄照舊記 `created_by`／時間，`shown_evidence_refs` 以該紀錄自身的證據欄位保存。

**19.7 改用地端重試與恢復參數（T102 e）**

- 統一為 CORE 通用端點 `POST /api/v1/runs/{run_id}/retry-onprem`：只有 `error_code`=cloud_model_unavailable 的 ERROR run 可用，否則 409 `invalid_state`；建立新 Run（`route_override`=onprem、`created_by`＝操作者）。各模組（含 INTK）不另設專屬路徑。
- `resume_run` 加 `resume_payload`：Run 新增 `awaiting_kind` enum{decision_gate, human_input}（AWAITING_HUMAN 時必填）。
  - `decision_gate`：照 A.7，必帶 `decision_ref`，並檢查放行的是不是當時那一版（NFR-02）。
  - `human_input`（例：「再辯一輪」「改題目」「回答反問」）：帶 `resume_payload`（模組定義的結構）與 `expected_prev_version`，不需 `decision_ref`；不是把關決策，不產生 Decision。
  - 節點層冪等鍵照舊（`run_id`＋節點＋輪次），重送同一 payload 不重複寫。

**19.8 TaskType 合併（T102 f，取代第 14 點清單）**

A.7 `TaskType` 完整列舉（既有＋新增，去重後）：

| 類 | 值 |
| :--- | :--- |
| 既有 | `precheck`、`onprem_analysis`、`generate_deliverables`、`direction_classify` |
| 0→1 建立與補齊 | `intake_organize`、`material_analyze`、`clarify` |
| 痛點、人設、辯論 | `pain_cluster`、`persona_generate`、`debate_round`、`debate_converge` |
| 競品與問卷 | `gap_analyze`、`survey_draft`、`survey_cluster` |
| 概念書、原型 | `concept_generate`、`prototype_proposals`（3 個視覺提案）、`generate_prototype`（可互動版） |
| 1→100 擴充 | `synthetic_test`、`media_transcribe`、`redaction_suggest`、`report_narrative` |

- 去重：第 14 點的 `concept_book` 改名 `concept_generate`（照 T102）；`survey_draft_graph` 是 SURV 內部圖名，不是任務種類。
- 佇列不由 `task_type` 決定：照 ADR-006 §6.1 依路由進 `local_gpu` 或 `cloud`（`media_transcribe` 固定 `local_gpu`）。T102 草案的 `light`／`heavy` 改用這兩個名稱。

**20. 第三輪收斂（T101，2026-12-21：工程開發2 T103、工程開發1 T102b、使用者與 PM 決定）**

> 本點與第 1～19 點衝突時以本點為準。欄位細節未列出者，以各 SRS／API 草案為準，程式期併回各節。

**20.1 1→100 真人測試與影音物件（T103）**

| 物件 | 性質 | 寫入者 | 能否當證據 | 說明 |
| :--- | :--- | :--- | :--- | :--- |
| `TestSession`（場次紀錄） | 版本化；歸屬 TRIA | **只由人**（研究員登錄） | 本身否；據此登錄的 `Evidence` 才是 | 一位受測者做一次核心任務：`round_ref`、`participant_label`（代號）、`task_ref`、`valid`、`completed`、`duration_s`、`help_count`、`feeling_score`、`events`（過大改放受控儲存只存參照）、`stuck_marks`、`stuck_issue_refs`、`key_moments`、`media_ref`、`transcript_ref`、`live_session_ref`。F13（RPRT）與 F14（CMPR）**共用**，`Comparison.RoundResult` 的人數改由它計算（計算結果）。`sensitivity` 取自媒體與逐字稿 |
| `ObservationTable`（觀察表） | 版本化；歸屬 PLAN | **只由人** | 否 | `test_plan_ref`、`items{issue_ref, source∈{ai_synthetic, ai_precheck, human}, added_by, added_at, confidence}`。研究員「勾選候選納入真人測試」＝寫一個新版本，**解掉 PREC D4**（勾選端點） |
| `MediaAsset`（媒體資產） | 版本化；歸屬 CLIP（影音管線） | 人匯入；狀態由模組 | 否 | 種類、受控儲存位置（不存內容）、長度、`consent_scope`、場次參照、`privacy_status` |
| `Transcript`（逐字稿） | 版本化；歸屬 CLIP | 模組產生；遮蔽確認後由人觸發新版本 | 本身否；分析後的 `Evidence` 才是 | 段落 `{seq, start_ms, end_ms, speaker, text}`、`transcript_source`、`privacy_status`。**raw 版本的段落內容只存在受控地端儲存**，資料庫只存參照；sanitized 版本可存段落。即時訪談結束時，`LiveSession` 產生一份 `Transcript`（第 4 點的 `raw_transcript_uri` 由此取代） |
| `RedactionReview`（遮蔽審核） | 照第 15 點 | — | 否 | T103 的 `RedactionSuggestion` ＝ `RedactionReview.items` 的一筆，**不另立物件**。`transcript_ref` 指向 `Transcript` raw 版本 |
| `Clip`（片段） | 版本化；歸屬 CLIP | 模組建議；人調整 | 否（被引用的是其來源 `Evidence`） | `media_asset_ref`、`start_ms`、`end_ms`、`stage∈{suggested, adjusted}`、`origin`、`privacy_status`。核可走 `Decision(decision_type=approval, target_ref=Clip 版本)` |
| `InterviewGuide`（訪綱） | 版本化；歸屬 INTV，**0→1 與 1→100 共用** | 人或 AI 草稿（人確認） | 否 | `questions{question_id, section, text, hypothesis_ref?}`、`source_refs`、`origin`。`LiveSession` 加 `interview_guide_ref`，`guide_progress` 的 `question_id` 指向它；`Hypothesis.validation_plan=interview_guide` 時由人把假設排進某版訪綱 |
| `ReportNarrative`（報告說明） | 版本化；歸屬 RPRT | 模組（AI 草稿），人可改 | 否 | **取代第 16 點 `ReportSection`**：一輪一份，`round_ref`、`narratives{finding_id, subject∈{human, ai_tester}, text, cited_ids, key_moments[]}`、`input_refs`（判斷是否過期）、`origin`=ai_draft。數字照舊由程式讀取時算、不存 |

- **遮蔽確認**：`RedactionReview` 全部處理完（`complete` 推算為真）後，人按「確認並送出」（決策級，二次確認）＝寫 `Decision(decision_type=approval, target_ref=Transcript raw 版本)`；據此由模組寫出 sanitized 新版本，才可分析與引用。
- **人數不足（使用者 2026-12-21）**：有效樣本不足 5 位時，CMPR 與 RPRT 的判定結果顯示「**無法判定（人數不足）**」，`result_reasons` 帶碼 `insufficient_sample`。
- **初測達標（使用者 2026-12-21）**：初測門檻＝複測門檻——`completions×10 > valid_attempts×7`（完成比例嚴格大於 70%），**且有效嘗試至少 5 位**；兩者都以 `TestSession`（`valid`=true）計。CMPR 既有規則同樣補上「至少 5 位」。

**20.2 Decision（T103、T99d）**

- **加 `options_considered`**（F15 凍結卡）：list<{label, ref?}>，**系統欄位**，由擁有模組在建立 Decision 時從對象帶入當下的選項（例：REDS 的各方案版本、CMPR 的兩輪、DIRC 的四種方向），經 `computed` 寫入。理由：之後可能再新增方案，事後推算會得到「現在」的選項，不是當時的；Decision 寫入即固定，存一份快照才凍結得住。T103 草案採的 (C)「不存」改為此案。
- **`ResearchAdoption` 併入 Decision**：`decision_type=research_adoption`，`outcome` enum{adopted}；`evidence_ids` 必填且至少 1 筆通過可用證據函式（含 `survey_response`）；二次確認照第 19.6 點。理由：F15 的決策紀錄、二次確認、可用證據檢查都已建在 Decision 上，另立物件要重做一次。0→1 的方向決策詞（推進／轉向／補證／停止）不受影響。第 19.4 點的 `ResearchAdoption` 列刪除。

**20.3 TaskType、AccessLink、persona_generate**

- TaskType 補 `suggest_clip`、`clip_render`。**不加 `media_face_blur`**：demo 人臉模糊只放示範圖，沒有任務；正式做人臉模糊時再加（避免列舉裡有沒有實作的值）。
- `AccessLink` 歸 **core**（`core/links`），問卷填答、原型受測、交付唯讀分享三種用途共用；各模組只呼叫 core 的建立、撤銷、驗證。
- `persona_generate` 0→1（辯論人設）與 1→100（受測人設）共用，以 `SyntheticPersona.purpose` 區分。

**20.4 AI 人設「已校準」統一定義（T103 分歧）**

- **已校準**＝`grounding_refs` 中**至少 1 筆通過可用證據函式**（真人證據，含 `survey_response`）；否則為**未校準**。由程式推算、不存。這是 BDD 21 與畫面規格的定義；AI 規格的 `grounded_on` 非空、且只能填真人證據 ID，兩者一致。
- **「像不像真人」抽查**（`PersonaSpotCheck`）**不屬校準**，只用於概念書的相似度報告（F07）。第 5 點「`spot_checks` 達門檻為 calibrated」的寫法刪除。
- `grounding_refs` 改為**必填但可為空**（第 5 點原寫 ≥1）：沒有真人資料仍可建立人設，畫面標「未校準（沒有真人資料）」。可引用痛點群等非證據來源，但它們不讓人設變成已校準。

**20.5 人工提供的原型沒有畫面與可點處（T103）**

- AI 內測（`synthetic_test`）需要 `screens` 與 `hotspots`。缺少時建立 run 回 422 `prototype_not_testable`，畫面請研究員**手動標註畫面與可點處**（寫成該 PrototypeVersion 的新版本，`origin` 不變）。demo 種子原型（proto-subscribe）預先附標註。
- AI 預檢（`precheck`）不需要標註，照舊。

**20.6 T102b 留下的欄位與規則**

- `PainPointCluster`：照 PAIN API 草案的欄位；`unclustered_refs` 改名 `unclustered_post_refs`。
- `Evidence` 加 `author_type`（text，匯入時由種子標註或人填，**不由模型猜**；只用於 `public_post`）與 `import_batch_id`（id，系統欄位，同一次匯入的批次，供整批改標）。
- `PrototypeVersion` 加 `proposal`（`{name, layout, palette[], components[], tradeoff}`；`stage`=visual_candidate 時必填）。
- 錯誤碼 `prototype_not_confirmed`（422）：建立測試計畫、送去測試時，`origin`=ai_draft 的版本必須已登錄（`confirmed_at` 非空）。人工提供的原型不受此限。
- **retry-onprem 的冪等鍵**：任務層鍵改為 `hash(project_id, task_type, sorted input_refs, route_override, retry_of)`，`retry_of`＝被重試的原 run（Run 新欄位）。原 run 兩者皆空，所以不同；連按兩次同一個重試回傳同一個新 run；對失敗的重試 run 再按一次，`retry_of` 不同，可再開一個。
- **INTK 的 confirm、finish 不是決策級端點**（照 INTK 草案）：建立專案與結束反問不記錄判定、核可或決策，不要求 `confirmation`。
- **`GET /projects` 預設排除 `drafting`**（含 KICK 的專案列表）；建立者看自己的草稿用 `?include=drafting`（只回本人建立的）。

**20.7 使用者與 PM 決定的對應**

- 主訪者畫面預設遮蔽版、「看原文」要留紀錄：見 ADR-013（本附錄第 4 點 `interviewer_id` 改為「可按看原文的人」；每次查看寫 AuditRecord，不記內容）。
- 分享連結因未遮蔽片段暫停、遮蔽確認後**自動恢復**：照第 3 點（`active` 推算，不存）與 ADR-014，已一致。
- ASR 字錯率與延遲只記錄；斷網可轉錄、對外連線 0 為硬條件：見 ADR-013。

**20.8 第三輪小題與錯誤碼（T101 第二段；決定理由見 [05 §9.7](../05_architecture_and_design_document.md)）**

- `SyntheticPersona.test_plan_ref`（ref<TestPlan>）：正式欄位，`purpose`=usability_test 時必填。
- `Issue.same_as_ref`（ref<Issue>，人工欄位，以新版本寫入）：兩輪其實是同一問題時，後者指向前者；CMPR 對照時視為同一題。
- `Round` 加系統欄位 `previous_round_ref`、`trigger_ref`（HNDF 開下一輪；走 `computed`）。沒有前一輪時可建立第 1 輪，不回 409。
- 決策紀錄清單只列 `Decision`。
- **推進前送去測試（使用者 2026-12-22 已決）**：未推進時「送去測試」在同一交易內先寫 `Decision(direction, proceed)` 再交接，任一步失敗整筆回滾；重送靠建立層冪等與「最新方向決策已是 proceed」判斷，不會重複推進；一個 `confirmation` 涵蓋兩件事。細節見 05 §9.7。
- CORE 錯誤碼（新增）：`confirmation_required`(422)、`confirmation_mismatch`(409)、`concept_book_missing`(422)、`prototype_not_testable`(422)、`prototype_not_confirmed`(422)、`redaction_pending`(409)、`approval_required`(409)；另收 `immutable_object`(409)；`deliverable_not_approved` 併入 `approval_required`；`model_layer_unavailable` 是 `Run.partial_reasons` 的值，不是錯誤碼（T101b）。說明見 05 §9.6。

**9. 本節待確認**

1. ~~`survey_response`、`public_post` 是否計入可用真人證據~~：已決（使用者 2026-12-21：前者計入、後者不計入），見第 19.1 點。
2. ~~0→1 外部來源的 `round_ref` 填法~~：已定，見第 11 點（沿用既有輪次）。
3. ~~尚未定義的物件~~：已補，見第 12、13、15～17 點。
4. ~~新 TaskType 與 300 秒衝突~~：見第 14 點；300 秒由 ADR-006 §6.2 心跳取代。
5. ~~`SyntheticPersona.calibration` 門檻~~（已定，第 20.4 點）、`SyntheticTestRun` 信心門檻、`max_rounds` 預設值（AI科學家 T95）。
6. `LiveSession` 受訪者同意的記錄形式。
7. 命名：AI科學家 T95 規格用的暫名（PainCluster、Persona、DebateRound、PrototypeArtifact、AITestSession）以本節為準，對照為 Persona→`SyntheticPersona`、DebateRound→`DebateSession.turns`（一輪一版本）、PrototypeArtifact→`PrototypeVersion`（`origin`=ai_draft）、AITestSession→`SyntheticTestRun`；PainCluster 依 ADR-011 命名為 `PainPointCluster`，下一輪補。

---

| 日期 | 審核人 | 備註 |
| :--- | :--- | :--- |
| 2026-12-17 | 待確認 | 初稿，狀態 Proposed，尚未審核 |
| 2026-12-21 | 待確認 | 新增附錄 A demo 欄位清單草案（T01），狀態仍 Proposed |
| 2026-12-21 | 待確認 | 新增附錄 A.12 範圍擴大新物件契約（T97），提議中（D-005 擴充） |
| 2026-12-21 | 待確認 | A.12 第二輪（T99）：Survey、ConceptBook、RedactionReview、ReportSection、PainPointCluster、Notification；survey_response 計入可用證據 |
| 2026-12-21 | 待確認 | A.12 第 19 點（T99c）：可用證據含 survey_response（含 1→100）、drafting 專案、T102 新物件、原型選定、二次確認、retry-onprem、resume_payload、TaskType 合併 |
| 2026-12-21 | 待確認 | A.12 第 20 點（T101）：TestSession、ObservationTable、MediaAsset、Transcript、Clip、InterviewGuide、ReportNarrative；Decision.options_considered、research_adoption；校準定義；T102b 欄位 |
