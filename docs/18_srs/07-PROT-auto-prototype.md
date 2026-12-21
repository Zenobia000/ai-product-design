# SRS：PROT 自動產生可互動原型

> **模組邊界：提議**（T102；代碼與邊界由架構師 T101 收斂，收斂後本檔改名或合併）。
>
> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿
>
> **用途**：一個功能模組一份。目的是讓模組的**切片**可以被追蹤和推進：每條需求都屬於一個切片，每個切片都有排程、完成條件與狀態。細節放在連結的完整規格或 ADR，本檔只留推進時要看的東西。
>
> **語域**：L2／L3 橋接。業務詞與工程詞並列；欄位名以 [ADR-004 附錄 A.12](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)（提議中）第 2 點為準。
>
> **T107 對齊（依 A.12 第 20 點）**：①`PrototypeVersion.proposal`（`stage=visual_candidate` 必填）與 `prototype_not_confirmed`（422，建立測試計畫與送去測試時 AI 草稿版本須已登錄；人工原型不受限）改為已決（20.6）；②`retry-onprem` 任務層冪等鍵加 `route_override`、`retry_of`（20.6）；③人工提供原型沒有畫面／可點處時 AI 內測回 422 `prototype_not_testable`（20.5，屬 1→100 內測，本模組只產生有畫面與可點處的 AI 草稿版本）。
> **T102b 對齊（依 T99c 定案，ADR-004 A.12 第 19.1～19.8、ADR-006 §6）**：佇列改為 `local_gpu`／`cloud` 兩條（依路由，不依 task_type）；選定＝人發起的 `generate_prototype` Run、確認登錄由人寫新版本（`confirmed_by`／`confirmed_at` 走 `computed`，A.12 19.5）；二次確認引用 CORE 共用檢查（19.6）；改用地端重試引用 CORE `POST /api/v1/runs/{run_id}/retry-onprem`；`design_review` 屬 `awaiting_kind=human_input`、不產生 Decision（19.7）；TaskType 照 19.8（`prototype_proposals`、`generate_prototype`）。
>
> **範圍變更**：範圍擴大 D-005（F08，PRD v0.8 US-020；原 PRD §4.4 列為範圍外，已移進首版）、D-006（概念書與設計提案若為「可外送」可走雲端）與使用者第二輪決定（2026-12-21：LangGraph、Celery＋Redis、雲端失敗改用地端重試、AI 面板決策按鈕二次確認）。本檔所有切片都是**新增**。

---

## 0. 文件資訊

| 欄位 | 內容 |
| --- | --- |
| 模組 | PROT 自動產生可互動原型（Auto Prototype）；程式位置待 T101 收斂（暫定 `modules/prot`） |
| 里程碑／週次 | 本輪 demo；週次待排（Q-006） |
| 負責人 | 功能：待 PM 指派（Q-006）／模型：AI科學家（T95 規格、H1～H5 檢查器） |
| 關聯 | 上游 [CORE](./00-CORE-core-shared-capabilities.md)（Run、模型閘道、版本寫入、AccessLink）；輸入：[CNPT](./07-CNPT-concept-brief.md)（概念書 MVP 功能清單）（有概念書即可產原型，使用者 2026-12-21 T107 決定；不需方向決策）；下游：[HNDF](./05-HNDF-zero-to-hundred-handoff.md)（人開 1→100 新專案）、[PLAN](./01-PLAN-project-and-test-plan.md)（測試計畫選用原型版本，US-001）；相鄰：REDS 管「改版方案的原型版本」，本模組只產生 AI 草稿版本；階段軌：[GUIDE](./06-GUIDE-ai-guide-stage-rail.md)。完整規格：[API 草案](../06_api/PROT-api-draft.md)、[AI 規格 F08](../ai/scope-expansion-ai-specs.md)、[畫面規格 N7、N8](../design/zero-to-one-expansion-screens-spec.md) |
| 來源 | PRD v0.8 [§3.2 US-020](../02_project_brief_and_prd.md)、§3.3（F08）、§4.2；BDD [`20-auto-prototype.feature`](../03_bdd/features/20-auto-prototype.feature)；[ADR-007](../04_adr/ADR-007-prototype-sandbox-and-ai-operation.md)、[ADR-012](../04_adr/ADR-012-generated-prototype-storage-and-isolation.md)、[ADR-014](../04_adr/ADR-014-external-participants-and-tokenized-links.md)、[ADR-002](../04_adr/ADR-002-langgraph-workflow-orchestration.md)、[ADR-006](../04_adr/ADR-006-async-task-queue.md) |
| **切片進度** | 0／7（PROT-1：未開始） |

---

## 1. 範疇

### 1.1 目的

設計師手上有確認過的概念書，要做一個能點的原型給真人測試，卻得從零畫起；AI 若直接產出程式碼，又怕它碰到平台的登入狀態與資料。本模組依概念書先產出 **3 個視覺提案**並排比較，由設計師選定一個，再產出**可在瀏覽器操作的單檔互動原型**，附畫面清單、可點擊處、示範資料標示與概念書功能覆蓋對照，標示為 AI 產生。設計師可修改（循環到滿意），確認後登錄為原型版本，並由人送去 1→100 測試。模型寫的 HTML 屬不可信程式碼：先過靜態檢查，再放在獨立來源的沙箱裡執行（ADR-012）。

### 1.2 適用範圍（ODD）

| 維度 | 保證範圍 | 已知失效／未驗證 |
| --- | --- | --- |
| 資料來源 | 概念書最新版的 `mvp_scope.features[]`（`feature_id`）、選定的視覺提案；設計 token（若有）。畫面上的文字一律是示範資料，**不得放入真人證據原文** | 沒有概念書時：設計師可手動輸入功能清單（待確認，§6.2 #3） |
| 前置條件 | 0→1 專案；專案已有概念書（`ConceptBook`，任一版本；**不需**方向決策為推進，使用者 2026-12-21 決定，取代設計稿 N7 的「推進才開放」）；操作者為專案成員 | feature 20 的 Background 寫「已有確認過的概念書」，使用者只要求「有概念書」；是否要求已確認見 §6.2 #2 |
| 模型 | 視覺提案與 HTML 原型用 `claude-opus-5-5`（概念書分級為 `exportable` 時走雲端；否則只走地端）；預算待確認 | 地端 8B 產 HTML 品質**未實測**；demo 機敏分支以錄製回放示範（T95） |
| 執行環境 | 原型只在獨立來源提供，`iframe sandbox="allow-scripts"`（不給 `allow-same-origin`）＋ CSP；平台後端不執行產生的程式碼（ADR-012） | 正式版網域與存放位置待確認（Q-011） |
| 規模 | 單案、單檔 HTML（含內嵌 CSS／JS／示範圖片）；畫面數與檔案大小上限待確認 | 需要後端 API 或外部資源（字型、地圖）的原型不支援（ADR-012 重評觸發） |

### 1.3 不做

* **方向決策**：屬 DIRC；本模組**不讀、不依賴**方向決策（使用者 2026-12-21：有概念書即可產原型）。送去測試時，若尚未有「推進」決策，由送測流程**同時**記錄（使用者 2026-12-21 T107c 決定，見 FR-PROT-14、19）；HNDF 交接仍要求有推進決策，這個決策可以在送測時一起產生。
* **AI 自己送去測試**：選定提案、產出原型、送去測試都由人按（FR-PROT-03、18），AI 不代按。
* **AI 操作原型做內測**：屬 1→100 的 AI 受測人設與 AI 內測（F09、F10，T103）；本模組只提供原型版本與來源網址，並把該來源列入專案白名單（ADR-012 §3.6）。
* **後端程式碼生成**：PRD 範圍外；本模組只產靜態前端原型。
* **原型版本的核可**：改版方案的原型版本核可屬 REDS；AI 草稿版本的「確認」是設計師的登錄動作（FR-PROT-13），不等於 REDS 的 PM 核可。
* **真人受測者的測試執行與錄影**：屬 1→100；本模組只發原型連結（FR-PROT-15）。

### 1.4 名詞

* **視覺提案**：`PrototypeVersion`（`origin=ai_draft`、`stage=visual_candidate`），同一次請求產出 3 個，共用 `candidate_group`。
* **互動原型**：`PrototypeVersion`（`stage=interactive`），有 `bundle_ref`（`{path, sha256}`）、`screens`、`hotspots`、`demo_data_marked`、`coverage`。
* **覆蓋對照（`coverage`）**：概念書每個 `feature_id` 對應的畫面與狀態（點得動／只有畫面／沒有對應畫面），**系統欄位（計算結果）**；未涵蓋者必須列出（H5）。
* **靜態檢查 H1～H5**：產生後、進沙箱前的程式檢查（見 §3.2）。
* **選定**：設計師對一個視覺提案按「選這個」並確認；記錄者是人。本檔的銜接提議見 §2.4（「選定」＝人發起的 Run）。
* **登錄（確認）**：設計師修改後按確認，寫成帶 `confirmed_by`／`confirmed_at` 的新版本；PLAN 的測試計畫只能選已登錄的 AI 草稿版本（提議，§6.2 #4）。
* **送去測試**：人按下後開 1→100 新專案（HNDF B 案：獨立 1→100 專案），原型版本帶入。
* **prototype_session 連結**：`AccessLink`（`purpose=prototype_session`），只開某一個原型版本，可到期、可撤銷（ADR-014）。

### 1.5 切片追蹤

> 狀態：`未開始`／`進行中`／`已完成`／`延後`／`受阻`。完成＝DoD 示範通過，且列出的 BDD 情境都跑過。
>
> **依賴順序**：PROT-1、PROT-3 可並行起步（PROT-3 是純函式檢查器，不依賴模型）→ PROT-2 → PROT-4 → PROT-5、PROT-6 可並行 → PROT-7。每張卡可獨立合併、可示範。

| 切片 | 內容 | 需求 | 依賴 | 佇列 | DoD（可示範的行為） | BDD 情境 | 狀態 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **PROT-1** | 最薄 happy path：有概念書時，依概念書產出 3 個視覺提案並排顯示 | FR-PROT-01、02 | CORE；CNPT-1（或手動功能清單，§6.2 #3） | `task_type=prototype_proposals`；依路由：`cloud`（可外送）／`local_gpu`（機敏、未知、改用地端重試） | 在有概念書的種子專案按「產生視覺提案」，得到 3 個並排提案（名稱、版面、色票、取捨），標「AI 產生」；沒有概念書時顯示阻擋並導向概念書頁；重複按得到同一組 | 「先比較 3 個視覺提案再選定」（前半：When／Then「並排顯示 3 個」） | 未開始 |
| **PROT-2** | 選定一個提案（二次確認，記錄者是人）並受理產出原型 | FR-PROT-03、04、18 | PROT-1 | 無（同步 API；受理後建立人發起的 `generate_prototype` Run，進 PROT-4 的依路由佇列） | 設計師在 3 個提案中按「選這個」→ 二次確認（CORE 共用檢查）→ 系統建立**由設計師發起**的 `generate_prototype` Run（選定者＝`Run.created_by`，不另存）；他人無法代選；重複送出只一份 | 「先比較 3 個視覺提案再選定」（後半：When／Then「記錄選定的提案與選定者」） | 未開始 |
| **PROT-3** | 靜態檢查器 H1～H5（純函式，可獨立合併） | FR-PROT-09 | 無 | 無 | 餵入合格與不合格的 HTML 樣本：H1～H4 任一不過回 `model_output_invalid` 與原因，H5 回覆蓋報告；單元測試涵蓋每條規則的正反例 | 缺口（§6.2 #1；以單元測試驗） | 未開始 |
| **PROT-4** | `prototype_graph` 產出互動 HTML：產生→檢查→存放 bundle→寫入 `PrototypeVersion`（`stage=interactive`）；自動重試；續跑；改用地端重試 | FR-PROT-05、06、07、08、16、17 | PROT-2、PROT-3 | `task_type=generate_prototype`；依路由：`cloud`（可外送）／`local_gpu`（機敏、未知、改用地端重試）（改用地端重試的新 run 進 `local_gpu`） | 選定後 run 顯示進度，完成得到可讀取的原型版本：附畫面清單、可點處、示範資料標示、覆蓋對照、標「AI 產生」；模擬檢查不過：自動重產至上限後 run 轉 `ERROR` 並通知；模擬服務重啟：從已完成節點續跑，不重複呼叫模型 | 「產出可在瀏覽器操作的互動原型」（三個 Then／And） | 未開始 |
| **PROT-5** | 獨立來源的原型靜態服務與沙箱 iframe 預覽；可點處文字清單；覆蓋對照畫面 | FR-PROT-10、11 | PROT-4 | 無 | 在原型檢視頁用沙箱 iframe 開啟原型，能點可點處、切手機／平板；原型內讀 `document.cookie`、`localStorage` 取不到平台資料、對外 `fetch` 被 CSP 擋下；右側列出可點處與目的地（鍵盤可用） | 缺口（§6.2 #1；以沙箱契約測試驗） | 未開始 |
| **PROT-6** | 設計師修改與確認：人審修改循環（每次新版本）、確認登錄為原型版本 | FR-PROT-12、13、18 | PROT-4 | 再產一輪：同 PROT-4 的依路由佇列；確認登錄為同步 API（無佇列） | 設計師對原型下「首頁按鈕放大」→ `resume_run`（`awaiting_kind=human_input`，`resume_payload` 帶指示）→ 新一輪只改該版，結果存新版本、舊版保留；按確認 → 二次確認（CORE 共用檢查）→ **由人寫新版本**（`confirmed_by`、`confirmed_at` 走 `computed`，請求不得自帶）；測試計畫可選用該版本，未登錄的 AI 草稿版本選不到 | 「確認後登錄為原型版本並送去測試」（Given／And 前半） | 未開始 |
| **PROT-7** | 送去測試：人按「送去測試」；尚未推進時先跳方向決策確認框（證據、理由，規則同 DIRC）、確認後**同一交易**記錄「推進」並交接開 1→100 新專案帶入原型版本；已推進則直接送測；可發真人受測連結。**依賴**：PROT-6；HNDF-1（含 §3.10 合併寫入端點）；PLAN-1；DIRC-1（推進規則）；**佇列**：無（同步 API） | FR-PROT-14、15、19 | PROT-6；HNDF-1；PLAN-1；DIRC-1 | 無 | 在已登錄的原型版本、**尚未推進**的專案按「送去測試」→ 跳出方向決策確認框，列可用真人證據與理由；確認後專案多一筆 `proceed` 方向決策並開出 1→100 新專案；缺證據或理由時整件不寫入；**已推進**的專案按則直接送測、不再跳框；另可建立只開此版本的受測連結，撤銷後打不開 | 「確認後登錄為原型版本並送去測試」（When／Then）；同時記錄推進為缺口（§6.2 #9） | 未開始 |

---

## 2. 系統設計

### 2.1 邏輯元件

| 元件 | 職責 |
| --- | --- |
| 視覺提案與原型畫面（Web UI，N7、N8） | 3 欄並排提案、選定；原型檢視（沙箱 iframe、畫面清單、可點處清單、覆蓋對照）；修改與確認；「送去測試」導向 |
| 原型服務（API，模組化單體內） | 受理 run、讀寫 `PrototypeVersion`、算覆蓋對照、確認登錄、簽發 prototype_session 連結 |
| `prototype_graph`（LangGraph，Worker 內） | 見 §2.4 |
| 靜態檢查器（純函式） | H1～H5 |
| 原型存放區與靜態服務（獨立來源） | demo：另一個埠的靜態檔服務，路徑由 `bundle_ref` 組出；回應帶 CSP；docker compose 多一個服務（**下一輪 docs/05、08、14 再落**，ADR-012） |
| 模型閘道（CORE） | 依輸入分級路由；記 `ModelCallRecord` |

### 2.2 狀態

> Run 狀態沿用 CORE。原型版本的「登錄」是推算（有 `confirmed_at` 的版本），不另存狀態。

| 狀態 | 條件 | 讀者看到 |
| --- | --- | --- |
| 沒有概念書（阻擋） | 專案沒有任何 `ConceptBook` 版本 | 「先產生概念書，才能產原型」＋前往概念書頁（CNPT） |
| Run `RUNNING` | 產提案或產原型中 | 「產生提案中（1／3）」、「原型產生中…」 |
| Run `AWAITING_HUMAN` | `design_review` 等設計師：修改、確認或再產 | 「原型已產生，請檢視」 |
| Run `PARTIAL` | 只產出 2 個提案（只用於 PROT-1：提案不足 3 個）；原型階段不使用 | 「這次只產出 2 個提案，可先比較或重試第 3 個」（設計稿 N7） |
| Run `ERROR` | 檢查未過達重試上限、逾時、雲端不可用、`model_output_invalid` | 「原型產生失敗，提案選擇已保留」＋重試／改用地端重試／改走人工 |
| 版本已登錄（推算） | `confirmed_at` 非空 | 「已登錄為原型版本 v{n}」 |

### 2.3 輸入／輸出

* **輸入**：概念書最新版（`mvp_scope.features[]`）、選定的視覺提案（`PrototypeVersion` Ref，`stage=visual_candidate`）、設計 token（若有）。`source_refs` 構成任務層 `input_refs`。
* **輸出**：`PrototypeVersion`（`stage=visual_candidate` ×3，或 `stage=interactive` 一版）；interactive 版：`bundle_ref`、`url`（系統依 `bundle_ref` 組出）、`screens`、`hotspots`、`demo_data_marked`、`coverage`（系統欄位）、`source_refs`。`sensitivity` 為計算結果（取輸入最嚴）。

### 2.4 長流程：`prototype_graph`（LangGraph）

> 規則：Graph State 只放 ID／版本／計數；`thread_id`＝`run_id`；checkpointer 後端假設 PostgreSQL（ADR-002 待確認）；`interrupt()` 前的程式可能重跑，副作用（寫 bundle、寫版本）放 `interrupt()` 之後或有冪等鍵保護。節點層冪等鍵＝`run_id`＋節點＋輪次。
>
> **兩個進入點、兩個 run**（本檔對 A.12 §2 的銜接提議，見 §2.5）：Run 1 `task_type=prototype_proposals`（A.12 19.8）從 `collect_inputs` 走到 `persist_candidates` 結束（`DONE`／`PARTIAL`），產出 3 個視覺提案；**人選定＝人發起 Run 2** `task_type=generate_prototype`（A.12 19.5、19.8；`created_by`＝人、`input_refs` 含被選 candidate 與概念書），從 `gen_html` 起跑。

| 節點 | 做什麼 | 輸入→輸出（只放 ID／版本） | 模型／佇列 | 節點層冪等鍵 | 失敗行為 |
| --- | --- | --- | --- | --- | --- |
| `collect_inputs`（Run 1） | 讀概念書 `features[]`、算 `sensitivity`、定路由 | 專案→`input_refs`、`route` | 無（不呼叫模型） | `run:collect_inputs:r` | 無概念書且無手動清單→`validation_failed` |
| `gen_proposals`（Run 1） | 一次呼叫產 3 個提案 JSON（名稱、版面、色票、元件、取捨） | `input_refs`→提案暫存 ID | 依路由：雲端 opus（`cloud`）或地端（`local_gpu`） | `run:gen_proposals:r` | `model_output_invalid`／逾時→`ERROR` |
| `check_proposals`（Run 1） | 恰好 3 個、色票格式合法 | 暫存→通過／不足 | 純函式（與 run 同佇列） | `run:check_proposals:r` | 只有 2 個→`PARTIAL`，可重試第 3 個 |
| `persist_candidates`（Run 1） | 寫 3 個 `PrototypeVersion`（`visual_candidate`，同 `candidate_group`） | 暫存→3 個 Ref | 無 | `run:persist_candidates:r` | 寫入失敗可重試，不重複 |
| `gen_html`（Run 2，輪次 r） | 依選定提案與 `features[]` 產單檔 HTML＋`screens`、`hotspots`、`coverage` 草案；第 2 輪起附設計師指示與前一版 | 選定 Ref、概念書 Ref、（前一版 Ref）→html 暫存 ID | 依路由：雲端 opus（`cloud`）或地端（`local_gpu`） | `run:gen_html:r` | 逾時、`cloud_model_unavailable`→`ERROR` |
| `check_html`（Run 2） | 跑 H1～H5（§3.2） | html 暫存→通過／原因清單 | 純函式（與 run 同佇列） | `run:check_html:r` | H1～H4 不過：自動 `gen_html` r+1 至上限（**待確認**）；達上限→`ERROR`（`model_output_invalid`），不進沙箱 |
| `persist_interactive`（Run 2） | 寫 bundle 到原型存放區（`{path,sha256}`）、寫 `PrototypeVersion`（`interactive`，`origin=ai_draft`，`created_by=module:prot`，`based_on_ref`＝被選 candidate，`bundle_ref` 此時才有，系統欄位）、`coverage` 由系統算 | 暫存→`PrototypeVersion` Ref | 無 | `run:persist_interactive:r`（檔案路徑含 `sha256`，同內容覆寫為 no-op） | 寫入失敗可重試 |
| `design_review`（`interrupt()`，`awaiting_kind=human_input`） | 等設計師：要求再改（附指示）、手動修改後確認、或確認原樣 | — | — | — | — |
| `register`（人經同步 API 觸發，非模型節點） | **人確認登錄**（二次確認）＝由人寫入同內容的新版本，`confirmed_by`、`confirmed_at` 由 API 依操作者填入（`computed`）；順帶 `resume_run`（`resume_payload={action:"confirm"}`）讓 run `DONE` | Ref→新版本 Ref | 無 | `run:register:r` | `stale_version` 時請人重新檢視 |

**等人的點**：Run 1 結束後等人選（不在 run 內，選定是新 run）；Run 2 的 `design_review`，屬 `awaiting_kind=human_input`（A.12 19.7）：「再改」以 `resume_run` 帶 `resume_payload`（`{instruction}`）＋`expected_prev_version` 恢復，不需 `decision_ref`、**不產生 Decision**；確認登錄是人寫的新版本，也不是把關決策（`decision_gate`）。**中斷後從哪接著跑**：(a) 服務重啟或延遲：從最後完成的節點接續，已完成的 `gen_html` 因節點層鍵命中不重複呼叫模型；(b) `ERROR` 重試：從停住的節點接續（CORE `choose_fallback`＝`retry`；雲端失敗時另有 CORE `retry-onprem` 建新 run）；(c) `design_review` 選「再改」→ `gen_html` r+1（帶前一版與指示，`based_on_version` 指前一版）→ `check_html` → `persist_interactive`（新版本）→ 回 `design_review`，**可循環到滿意**；(d) 設計師要換提案 → 回到選定（新 Run 2，輸入不同 → 任務層鍵不同）；已選定的提案與前面版本保留；(e) 確認 → `register` → run `DONE`。

```mermaid
flowchart TD
  subgraph Run1[Run 1：prototype_proposals]
    A[collect_inputs] --> B[gen_proposals] --> C{check_proposals}
    C -- 3 個 --> D[persist_candidates] --> E([DONE：3 個視覺提案])
    C -- 不足 --> F([PARTIAL：可重試第 3 個])
  end
  E -. 人選定並二次確認＝新 run .-> G
  subgraph Run2[Run 2：generate_prototype]
    G[gen_html round r] --> H{check_html H1~H5}
    H -- H1~H4 不過、未達上限 --> G
    H -- H1~H4 不過、達上限 --> X([ERROR：model_output_invalid，不進沙箱])
    H -- 通過 --> I[persist_interactive：PrototypeVersion interactive]
    I --> J{{design_review interrupt}}
    J -- 再改（指示）round+1 --> G
    J -- 確認 --> K[register：confirmed 新版本] --> Z([DONE])
  end
```

### 2.5 「選定提案」流程（A.12 19.5 已定案，修訂 A.12 第 2 點）

A.12 第 2 點原寫「人選定後以本人名義建立 interactive 版本」，但 HTML 要產生後才有 `bundle_ref`。T99c 定案（19.5）：(1) 人按「選定」（二次確認）＝**人發起**的 `generate_prototype` Run（`created_by`＝人，`input_refs` 含被選 candidate 與概念書），選定者由 `Run.created_by` 讀出，不另存；(2) Run 產生的 interactive 版本 `created_by=module:prot`、`based_on_ref`＝被選 candidate、`bundle_ref` 此時才有（系統欄位）；(3) 人確認登錄（二次確認）＝由人寫新版本，帶 `confirmed_by`、`confirmed_at`（API 依操作者填入，走 `computed`，請求不得自帶）；原型階段完成＝存在 `confirmed_at` 非空的 interactive 版本；(4) 「被選」由同一 `candidate_group` 中被 `based_on_ref` 引用者推算，不存。

### 2.6 佇列、心跳與通知

* Run 1、Run 2 的佇列**依路由於受理時決定**（ADR-006 §6.1，不依 `task_type`）：輸入全為可外送→`cloud`（同時 4，**假設**）；任一輸入機敏或未知→`local_gpu`（同時 1，**假設**）；人按「改用地端重試」（`route_override=onprem`）→`local_gpu`。
* 節點執行中定時回報心跳（D2-1，取代固定 300 秒；ADR-006 §6.2 的心跳 15 秒×3、重排上限 3 次為使用者已接受的**假設**）；超過容忍時間判卡住，走 `recover_stalled` 後繼規則轉 `ERROR`。
* run 轉 `ERROR` 時由 CORE 通知能力發事件給發起人（D2-2，通道待確認）。CORE 目前無這兩項，登記缺口（§6.2 #5）。

### 2.7 階段完成判準（供 GUIDE 引用，建議）

「原型」階段完成＝專案存在 `confirmed_at` 非空的 interactive `PrototypeVersion`。「送去測試」是之後的人工動作，不計入。

---

## 3. 功能需求

### 3.1 流程

1. 專案有概念書後，設計師按「產生視覺提案」→ 3 個並排。
2. **人工把關點 1**：設計師選一個並二次確認（列出所選提案、依據與未驗證處）→ 受理產出原型。
3. 系統產出互動 HTML，過靜態檢查；通過後存放並顯示（沙箱 iframe）。
4. **人工把關點 2**：設計師檢視覆蓋對照與原型；可要求再改（循環）或確認登錄。
5. **人工把關點 3**：設計師按「送去測試」（二次確認）→ 人開 1→100 新專案；可另發真人受測連結。

### 3.2 規則與參數

| 規則／參數 | 值 | 來源或理由 |
| --- | --- | --- |
| 視覺提案數 | 恰好 3 | PRD US-020；T95 F08 |
| H1 | HTML 可解析；`screens` 每個 `screen_id` 在 HTML 有對應 `data-screen` 元素 | T95、ADR-012 |
| H2 | 每個 `hotspot` 在 HTML 有對應 `data-hotspot`，`goes_to` 指向存在的畫面 | 同上 |
| H3 | 無外部資源：不得有 `http(s)://` 的 `src`／`href`、`fetch`、`XMLHttpRequest`、`WebSocket`、`<form action>`、`eval` | 同上 |
| H4 | 頁面上有「示範資料」標示文字 | 同上 |
| H5 | `coverage` 涵蓋輸入每個 `feature_id`；`missing` 可有但必須列出 | 同上（報告，不擋） |
| 檢查未過 | H1～H4：`model_output_invalid`，不進沙箱；自動重產上限**待確認** | ADR-012 §3.3 |
| `coverage` 狀態 | 點得動／只有畫面／沒有對應畫面；系統欄位 | A.12 §2；畫面規格 N8 |
| 隔離 | 獨立來源；`sandbox="allow-scripts"`，不給 `allow-same-origin`；CSP 只允許自身來源、禁對外請求與表單外送 | ADR-012 §3.4 |
| 原型連結 | `AccessLink`（`purpose=prototype_session`）綁一個原型版本；預設到期 7 天（**假設**，ADR-014） | ADR-014 |
| 路由 | 取概念書與提案輸入最嚴分級；`exportable` 才可走雲端；失敗不自動改走 | ADR-003；D-006 |
| 模型、預算 | `claude-opus-5-5`；預算待確認 | 使用者第二輪決定 |

### 3.3 異常行為

| 情境 | 系統行為 | 狀態 |
| --- | --- | --- |
| 沒有概念書 | 422 `concept_book_missing`（A.12 20.8 定案為 422）（新，提議；錯誤碼待併入 CORE §4.2）；畫面導向概念書頁 | — |
| 只產出 2 個提案 | 保留 2 個，可重試第 3 個 | `PARTIAL` |
| H1～H4 不過達上限 | 不進沙箱；保留選定；可重試／改用地端重試／改走人工 | `ERROR` |
| 雲端不可用 | 顯示「改用地端重試」（人按，呼叫 CORE `POST /runs/{run_id}/retry-onprem`；任務層冪等鍵＝hash(project_id, task_type, sorted input_refs, route_override, retry_of)（A.12 20.6），`retry_of`＝被重試的原 run：連按同一個重試回傳同一個新 run，對失敗的重試 run 再按可再開一個）；不自動改走 | `ERROR` |
| iframe 無法載入 | 「原型無法在此預覽，可以下載 HTML 開啟」 | — |
| 覆蓋有 `missing` | 在覆蓋表標出，**不阻擋**送測 | — |
| 對舊版確認 | `stale_version` | — |
| 缺二次確認欄位／與重算不符 | CORE 共用檢查：422 `confirmation_required`／409 `confirmation_mismatch` | — |
| 他案成員 | 404 `not_found` | — |

### 3.4 需求與驗收

> BDD 欄以 `.feature` 檔名＋Scenario 標題引用。「20 feature」＝[`20-auto-prototype.feature`](../03_bdd/features/20-auto-prototype.feature)（三個 Scenario；Background：專案已有確認過的產品概念書）。

| ID | 需求 | 通過條件 | 驗收方式／BDD | 切片 | 狀態 |
| --- | --- | --- | --- | --- | --- |
| **FR-PROT-01** | 專案有概念書才開放產原型；沒有則阻擋並導向概念書頁。**不要求**方向決策為推進（使用者 2026-12-21） | 專案無任何 `ConceptBook` 版本時，產提案與產原型端點回 422 `concept_book_missing`（A.12 20.8 定案為 422），回應含導向概念書頁的 `next.route`；有概念書但方向決策為轉向、補證、停止或尚無決策，仍可產（測試 4 種情況都放行） | 缺口（feature 20 Background 要求「確認過的概念書」，§6.2 #2） | PROT-1 | 未開始 |
| **FR-PROT-02** | 依概念書產出 3 個視覺提案並排顯示 | run 完成後恰有 3 個 `PrototypeVersion`（`origin=ai_draft`、`stage=visual_candidate`、同 `candidate_group`）；各含名稱、版面、色票、取捨；畫面並排顯示；標「AI 產生」；不足 3 個時 run 為 `PARTIAL` | 20 feature／先比較 3 個視覺提案再選定（When 請系統產生視覺提案；Then 並排顯示 3 個） | PROT-1 | 未開始 |
| **FR-PROT-03**（人工把關） | 設計師選定其中一個提案，系統記錄選定的提案與選定者 | 選定請求建立 `generate_prototype` Run，`created_by`＝按的人、`input_refs` 含被選 candidate 與概念書（A.12 19.5）；`module:*` 不能選定；選定者可由 run 讀出；重送同一選定只得同一個 run | 20 feature／先比較 3 個視覺提案再選定（When 設計師選定其中一個；Then 記錄選定的提案與選定者） | PROT-2 | 未開始 |
| **FR-PROT-04** | 選定的銜接與冪等：選定與產出一致可追溯 | 產出的 interactive 版本 `created_by=module:prot`、`based_on_ref`＝被選 candidate、`source_refs` 含被選 candidate 與概念書、`bundle_ref` 於產出後才有；同一提案重複選定回傳原 run（`reused=true`）；「被選」由 `candidate_group` 推算，不另存 | 缺口（§6.2 #1；以契約測試驗） | PROT-2 | 未開始 |
| **FR-PROT-05** | 產出可在瀏覽器操作的互動原型 | Run 2 完成後有 `stage=interactive` 的 `PrototypeVersion`，`bundle_ref` 指向存在的 bundle；在原型檢視頁（沙箱 iframe）可從頭走一次並點到可點處；`url` 由系統組出 | 20 feature／產出可在瀏覽器操作的互動原型（When 系統產出互動原型） | PROT-4 | 未開始 |
| **FR-PROT-06** | 原型附畫面清單、可點擊處與示範資料標示 | `screens` 每項對應 HTML `data-screen`；`hotspots` 每項對應 `data-hotspot` 且 `goes_to` 有效；`demo_data_marked=true` 且頁面可見「示範資料」字樣 | 20 feature／產出可在瀏覽器操作的互動原型（Then 原型附畫面清單、可點擊處與示範資料標示） | PROT-4 | 未開始 |
| **FR-PROT-07** | 附與概念書功能的覆蓋對照，未涵蓋者列出 | `coverage` 涵蓋概念書 `mvp_scope.features[]` 的每個 `feature_id`；狀態為點得動／只有畫面／沒有對應畫面；系統欄位，不接受請求自帶；`missing` 項顯示但不擋送測 | 20 feature／產出可在瀏覽器操作的互動原型（And 附上與概念書功能的覆蓋對照） | PROT-4 | 未開始 |
| **FR-PROT-08** | 原型標示為 AI 產生 | `origin=ai_draft`；畫面顯示「AI 產生的原型（示範資料）」；設計師修改後的版本仍保留 `based_on_ref` 與 AI 來源標示，直到人確認登錄 | 20 feature／產出可在瀏覽器操作的互動原型（And 原型標示為 AI 產生） | PROT-4 | 未開始 |
| **FR-PROT-09** | 產生後進沙箱前跑靜態檢查 H1～H5；H1～H4 不過不進沙箱 | 對不合格樣本逐條回 `model_output_invalid` 與原因（指出哪一條）；H3 涵蓋 `http(s)://` 的 `src`／`href`、`fetch`、`XMLHttpRequest`、`WebSocket`、`<form action>`、`eval`；不過的 HTML 不寫入存放區的可服務路徑；H5 只出報告 | 缺口（§6.2 #1；單元測試） | PROT-3 | 未開始 |
| **FR-PROT-10** | 原型在獨立來源以沙箱執行 | 原型由與平台不同的來源提供；iframe `sandbox` 屬性不含 `allow-same-origin`；回應帶 CSP（只允許自身來源、禁對外請求）；測試用原型讀 `document.cookie`、`localStorage` 取不到平台值，對外請求被擋；平台後端不執行產生的程式碼 | 缺口（§6.2 #1；沙箱契約測試） | PROT-5 | 未開始 |
| **FR-PROT-11** | 提供不需在 iframe 內找的替代操作路徑 | 檢視頁列出本畫面可點處與目的地的文字清單，鍵盤可操作；iframe 有 `title`；iframe 載入失敗時提供下載 HTML | 缺口（§6.2 #1） | PROT-5 | 未開始 |
| **FR-PROT-12**（人工把關） | 設計師可修改原型，循環到滿意；每次修改寫新版本 | 設計師下修改指示（`resume_run`，`awaiting_kind=human_input`，`resume_payload`＋`expected_prev_version`，不需 `decision_ref`、不產生 Decision）→ 新一輪 `gen_html`（`round+1`，帶前一版）產生新版本，前一版內容不變；`based_on_version` 指前一版；可重複；同一請求重送不重複呼叫模型 | 20 feature／確認後登錄為原型版本並送去測試（Given 設計師已修改並確認互動原型，前半「修改」） | PROT-6 | 未開始 |
| **FR-PROT-13**（人工把關） | 確認後登錄為新的原型版本，可在測試計畫選用 | 確認＝**由人寫入**帶 `confirmed_by`、`confirmed_at`（`computed`，請求不得自帶）的新版本，且 run 轉 `DONE`；PLAN 建立測試計畫時，AI 草稿版本須有 `confirmed_at` 才可選（未登錄回 422）；`module:*` 不能確認；確認版本可由 `list_versions` 查 | 20 feature／確認後登錄為原型版本並送去測試（Then 原型登錄為新的原型版本；And 可在測試計畫中選用） | PROT-6 | 未開始 |
| **FR-PROT-14**（人工把關） | 設計師可把已登錄的原型送去測試：人開 1→100 新專案，原型版本帶入。**尚未有「推進」決策時，送測同時記錄推進**（使用者 2026-12-21 T107c）；已推進則直接送測 | 「送去測試」導向 HNDF 開新專案（人工開啟，`module:*` 不能開）；新專案的測試計畫可選用該原型版本；本模組不自行建專案；已有最新一筆 `proceed`→直接交接；沒有→見 FR-PROT-19 | 20 feature／確認後登錄為原型版本並送去測試（When 把原型送去測試） | PROT-7 | 未開始 |
| **FR-PROT-15** | 對真人受測者以免註冊連結分享原型，只開該版本、可撤銷、有到期 | `AccessLink`（`purpose=prototype_session`、`target_ref`＝該版本）；原權杖只在建立回應出現一次、庫內存雜湊；連結只能開該版本（打其他路徑被拒、讀到專案其他內容次數＝0）；撤銷或到期後打不開；建立者必須是人 | 缺口（§6.2 #1；沿用 17 feature 同型情境的做法） | PROT-7 | 未開始 |
| **FR-PROT-19**（T107c，人工把關） | 送測時尚未推進：同一支 send-to-test 請求帶 `direction{evidence_ids, reason}`，由 HNDF 在**同一資料庫交易內**先記錄「推進」（`Decision(direction, proceed)`，記錄者是按的人）再交接；一個確認框涵蓋推進與送測，走 CORE `confirmation`。DIRC 規則不放寬：推進至少 1 筆可用真人證據（`human_observation`＋`survey_response`）加理由 | 最新方向決策已是 `proceed`→`direction` 忽略、直接交接；沒有推進且沒帶 `direction`→409 `direction_not_approved`（前端據此跳方向決策確認框）；帶了但證據 0 筆或理由空白→422、不寫入；成功→專案多一筆 `proceed` 並建出 1→100 新專案，`source_decision_ref` 指向它；任一步失敗整筆回滾（不會有「推進了沒交接」）；同鍵重送回傳第一次結果、換鍵重送走直接送測不再寫推進、兩人同按第二筆 409 `stale_version` | 缺口（§6.2 #9；feature 20 只涵蓋已推進的送測） | PROT-7 | 未開始 |
| **FR-PROT-16** | 長流程失敗時從失敗處續跑；雲端失敗時由人按「改用地端重試」 | 服務重啟後 run 從 checkpoint 續跑；已完成節點不重複呼叫模型；`cloud_model_unavailable` 不自動改走地端；人按後呼叫 CORE `POST /runs/{run_id}/retry-onprem`（僅 `cloud_model_unavailable` 的 ERROR run，否則 409 `invalid_state`）建立新 run（`route_override=onprem`、`created_by`＝操作者、進 `local_gpu`），本模組不另設重試路徑；含 `sensitive`／`unknown` 輸入時外送呼叫數為 0 | 缺口（§6.2 #1；整合測試） | PROT-4 | 未開始 |
| **FR-PROT-17** | 長任務回報心跳，失敗時主動通知發起人 | 任務執行中心跳持續更新；停止回報超過容忍時間轉 `ERROR`；`ERROR` 時發出一則給發起人的通知事件（引用 CORE 缺口） | 缺口（§6.2 #5） | PROT-4 | 未開始 |
| **FR-PROT-18**（人工把關） | 選定提案、確認登錄、送去測試都要二次確認，記錄者是按的人 | 三個端點引用 CORE 共用二次確認檢查（A.12 19.6）：缺 `confirmation`（`acknowledged`、`shown_evidence_refs`、`unverified_count`）回 422 `confirmation_required`、與伺服端重算不符回 409 `confirmation_mismatch`；清單與計數由規則算（覆蓋 `missing` 數也列入「還沒驗證」）；從 AI 面板按鈕觸發與從畫面觸發走同一個端點 | 缺口（Q-007；§6.2 #6） | PROT-2、PROT-6、PROT-7 | 未開始 |

### 3.5 US-020 允收條件 → FR 對照

| US-020 允收條件（逐句） | FR |
| --- | --- |
| 系統先產出 3 個視覺提案並排比較，由設計師選定一個 | FR-PROT-02、03、04（前提 FR-PROT-01） |
| 再產出可在瀏覽器操作的互動原型 | FR-PROT-05、09、10、11 |
| 附畫面清單、可點擊處、示範資料標示 | FR-PROT-06 |
| 附與概念書功能的覆蓋對照 | FR-PROT-07 |
| 原型標示為 AI 產生 | FR-PROT-08 |
| 設計師可修改 | FR-PROT-12 |
| 確認後登錄為原型版本 | FR-PROT-13 |
| 送入 1→100 的測試計畫（US-001）；送測時尚未推進則同時記錄推進（T107c） | FR-PROT-14、15、19 |
| 原型的存放、分享與執行隔離方式待確認（Q-011） | FR-PROT-10、15（demo 採 ADR-012 B 案；正式版 §6.2 #7） |
| （第二輪決定／共通）失敗續跑、改用地端重試、心跳通知、二次確認 | FR-PROT-16、17、18 |

---

## 4. AI／演算法驗收

> 門檻引用 [AI 規格 F08](../ai/scope-expansion-ai-specs.md) 的 demo 門檻；本輪沒有任何一項實測過，production 門檻待確認。

| ID | 指標 | 門檻 | 計算方式 | 切片 |
| --- | --- | --- | --- | --- |
| **AI-PROT-01** | 提案齊全率 | demo：每次 3 個提案齊全 | 恰有 3 個提案的 run 數 ÷ 提案 run 總數 | PROT-1 |
| **AI-PROT-02** | H1～H4 通過率（自動重試前／後各記） | demo：進沙箱的原型 H1～H4 100% 通過；首次通過率只記錄 | 通過 H1～H4 的產生次數 ÷ 產生總次數（首次與重試後分開記） | PROT-3、PROT-4 |
| **AI-PROT-03** | 覆蓋表涵蓋率（H5） | 只記錄；覆蓋表必須涵蓋輸入每個 `feature_id`（結構保證，未涵蓋者列出） | 被 `coverage` 列出的 `feature_id` 數 ÷ 輸入 `feature_id` 數 | PROT-4 |
| **AI-PROT-04** | 點得動比率 | 只記錄（待確認） | `coverage` 為點得動的功能數 ÷ 概念書功能數 | PROT-4 |
| **AI-PROT-05** | 生成時間與逾時率、重試次數分佈 | 只記錄；逾時值待確認 | 同一批種子輸入的 run 耗時、逾時比例、重產次數 | PROT-4 |
| **AI-PROT-06** | 原型文字無真人證據原文 | demo：抽查 0 筆外洩（人工，C1～C8） | 人工抽查原型畫面文字中出現真人證據原文的句數 ÷ 抽查句數 | PROT-4 |

> 靜態檢查與沙箱隔離是結構保證，以單元／契約測試驗，不列為 AI 指標。

---

## 5. 非功能需求

| ID | 維度 | 通過條件 | 切片 |
| --- | --- | --- | --- |
| **NFR-PROT-01** | 執行隔離（ADR-012） | 驗收期間產生的原型在沙箱內取得平台 cookie／localStorage 的次數＝0、對外網路請求成功次數＝0 | PROT-5 |
| **NFR-PROT-02** | 地端邊界（展開 NFR-01） | 輸入含 `sensitive`／`unknown` 的原型 run，外送呼叫數＝0；雲端失敗後自動改走地端次數＝0 | PROT-4 |
| 引用 | NFR-01 專案隔離 | 見 [CORE](./00-CORE-core-shared-capabilities.md)：他案成員讀不到原型、不能選定或確認；外部連結只開該版本 | — |
| 引用 | NFR-02 研究紀錄一致性 | 見 CORE：重複選定／產生只得同一 run；登錄版本可查確認者、時間、版本；舊版不變 | PROT-2、PROT-6 |
| 引用 | NFR-03 可用性與成本 | 見 CORE：模型工作顯示進度與逾時原因；記錄用量；預算達上限停止 AI，人工流程照常（設計師可手動上傳自己的原型，不走本模組）。一般讀取 P95 2 秒（待確認）不適用於產生耗時 | — |

---

## 6. 發布與待決

### 6.1 Gate

| Gate | 通過條件 | 對應切片 |
| --- | --- | --- |
| G1 單元 | H1～H5 每條正反例；`coverage` 計算；`confirmed_*` 為系統欄位；選定的冪等；`concept_book_missing` 檢查（有概念書即放行，與方向決策無關） | PROT-1～4、6 |
| G2 整合 | 20 feature 三個 Scenario 通過；缺口項（FR-PROT-01、04、09～11、15～18）的契約／整合／沙箱測試通過；續跑測試（重啟、檢查失敗重試）通過 | PROT-1～7 |
| G3 AI 驗收 | §4 指標已量測並記錄基線 | PROT-1、3、4 |
| G4 上線準備 | NFR-PROT-01、02 達標；阻擋缺陷 0；§6.2 #4、#5、#7 已決 | PROT-5～7 |

### 6.2 阻擋項與待決

| # | 項目 | 類型 | 卡住哪個切片 | 決策者／最晚 |
| --- | --- | --- | --- | --- |
| 1 | BDD 缺口：靜態檢查、沙箱隔離、替代操作路徑、真人受測連結、續跑與改用地端重試，20 feature 皆無 Scenario（本檔未改 .feature） | 待決（T100） | PROT-3、5、7 | SA、T100 |
| 2 | **前置條件**：使用者 2026-12-21 決定「只要有概念書就能產原型」，不需 DIRC 推進（已拿掉設計稿 N7 的推進前置）。feature 20 Background 寫「已有確認過的產品概念書」；本檔依使用者字面採「有任何概念書版本」，是否要求已確認（`confirmed_by` 非空）待 PM、T100 | 待決（確認要求）；推進前置已決 | PROT-1 | PM、T100 |
| 3 | 沒有概念書時（略過 CNPT）是否允許手動輸入功能清單；視覺提案縮圖的產生方式（T95 的提案輸出只有 JSON，設計稿要 3 張縮圖） | 待決 | PROT-1 | PM、UIUX、AI科學家 |
| 4 | 選定與確認登錄流程已由 A.12 19.5 定案（見 §2.5）；PLAN 與送去測試只能選已登錄（`confirmed_at` 非空）的 AI 草稿版本，否則 422 `prototype_not_confirmed`；人工提供原型不受此限（A.12 20.6）。`proposal` 欄位已入 A.12 20.6 | 已決（A.12 19.5、20.6） | PROT-6 | 架構師 |
| 5 | CORE 沒有心跳欄位與失敗主動通知（D2-1、D2-2）；容忍時間與通道待確認 | 阻擋（CORE 變更） | PROT-4 | 架構師、技術負責人 |
| 6 | 二次確認已定為 CORE 共用檢查（A.12 19.6）；仍缺 BDD 情境（Q-007） | 已決（機制）；BDD 待 T100b | PROT-2、6、7 | T100b |
| 7 | Q-011：正式版原型網域、存放與分享；原型可否載入外部資源（demo 不可）；產原型用哪個模型品質是否足夠 | 待確認 | PROT-5 | 技術負責人、AI科學家 |
| 8 | 自動重產上限、畫面數與檔案大小上限、逾時秒數、預算（opus）、地端 8B 能否產 HTML | 待確認（T95 未實測） | PROT-4 | AI科學家、PM |
| 9 | **已決（使用者 2026-12-22，T107c；形狀照架構師 T101c，05 §9.7）**：按「送去測試」時尚未推進→前端跳方向決策確認框（證據、理由，規則同 DIRC），確認後 send-to-test 帶 `direction`，**HNDF 在同一交易內先寫推進決策再交接**（任一步失敗整筆回滾）；已推進則直接送測。HNDF 交接仍要求有推進決策，只是它可以在送測時一起產生。仍待：HNDF 的六類帶入項能否指定「特定 PrototypeVersion」（目前帶入原型連結） | 已決（做法）；帶入項待決 | PROT-7 | HNDF、架構師 |
| 10 | 具名負責人、週次（Q-006） | 待決 | 全部 | PM |

---

## 附錄：定稿自檢

- [x] 每條 FR 都有切片和狀態；每個切片都有 DoD、依賴、佇列和 BDD 情境（缺口已登記 §6.2 #1、#2）
- [x] 第一個切片是端到端可示範的 happy path（PROT-1）
- [x] 「流程跑完」和「目標達成」分成不同狀態（run `DONE`／`PARTIAL`／`ERROR` 與版本「已登錄」推算狀態）
- [x] 計數單位用原始識別碼（FR-PROT-NN、切片 PROT-N、功能以 `feature_id` 計）
- [x] 沒有來源的數字一律寫「待確認」或「假設」
- [ ] 評估時沒有拿另一個模型的輸出當真值（評估集尚未建立，待 AI科學家；人工核對為真值）
- [x] 參數都有值或待決 ID
- [x] 人工把關點有需求、有驗收（FR-PROT-03、12、13、14、18）
