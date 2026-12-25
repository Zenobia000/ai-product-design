# MVP 融合契約（草案 v2）

> 狀態：**草案**。公開 API 的欄位以 `contracts/openapi.json`（由骨架匯出）為準，本檔寫規則與理由。範圍與決策見 `feat/mvp-merge` 的計畫（使用者 2026-12-25 核准，同日補充「所有步驟原則上都能循環到滿意為止」）；ADR-017 於 P3 補。
> 語域：L2／L3。名詞對照：內測＝testing、改版＝iteration、執行器＝tester、方案＝proposal、過期＝stale、輪＝run、一次嘗試＝attempt（一位人設 × 一個任務）。
> 標「待 C 線」「待 D 線」「待 E 線」的是規則已定、程式還沒做的部分；骨架目前只回假資料。

> **資料前提：MVP 只用虛構資料。** 0→1 不詢問能否送雲端，想法、附件與逐字稿直接送 Claude（使用者 2026-12-25 決定）；只有上傳專案要確認 `external_ok`。正式環境使用真實資料前必須重新評估，D-006「機敏資料不外送」仍有效。

## 1. 誰擁有什麼資料

| 資料 | 唯一權威 | 其他服務怎麼拿 |
|---|---|---|
| 專案、人設、測試計畫、問題清單、方案、結案 PRD | backend（SQLite） | 前端走公開 API；tester 只在開始一輪時收到一份快照 |
| 一輪的狀態與花費 | backend | tester 回報執行狀態，backend 轉成公開狀態 |
| 原型版本（0→1） | backend 的 `versions/<專案>/v<N>` | `/preview/<專案>/v<N>/` |
| 上傳的檔案與其修改版 | backend 的 `uploads/<專案>/v<N>` | 每版一個來源的根路徑（見 §3.4） |
| 一輪測試的操作、截圖、可見文字 | tester 的資料夾 | backend 以內部 API 讀取 |
| 操作 agent 的對話歷史 | backend（SQLite＋截圖檔） | 不給任何服務 |
| Claude 金鑰、模型、花費 | backend `agents/common/llm.py` | 沒有其他服務持有 |

tester 不再有自己的專案、人設、任務、分析、設定與金鑰功能。MVP 不支援測試帳號登入：`credentialRef` 一律 `null`。

**每輪測的是固定版本。** 開始時把版本寫進快照，網址用帶版本的那一個。固定網址 `/live/<專案>/` 只給人看，不給 tester：它會在改版時換內容，一輪測到一半會變成兩個版本。原本「換網址要重新確認人設」的限制，在專案資料移到 backend 後已不存在；任務只存相對的 `start_path`。

## 2. 公開 API（前端 ↔ backend）

前綴 `/api/projects/{pid}`，JSON。

**公開 API 的欄位一律 snake_case，包含報告與點擊圖。** tester 的 camelCase 由 backend 在 `app/testing` 的 client 層轉換，前端不會看到。**只轉欄位名，不轉資料值**：人設 id、列舉值、以 id 或檔案路徑當鍵的物件都保持原樣。作法是用有明確欄位的 Pydantic 模型加別名，不可寫「遞迴改掉所有鍵」的函式。

**錯誤**：新端點一律 `{"detail": {"code", "message", ...}}`，與既有的 `replay_mode` 同形。既有 0→1 端點仍可能回字串。`422` 是欄位格式錯誤，沿用 FastAPI 的清單格式。回放模式下，所有寫入端點回 `403 replay_mode`。

### 2.1 專案與流程

| 方法 | 路徑 | 說明 |
|---|---|---|
| POST | `/api/projects` | 既有：0→1 開新專案 |
| POST | `/api/projects/upload` | 201；1→100：`name`、`description`、`external_ok`、`file {name, data}`（`.html` 或 `.zip`，base64） |
| GET | `/api/upload-limits` | 檔案大小上限與可收的副檔名；畫面不要寫死 |
| GET | `/versions` | 可以看、可以測的版本，附預覽與下載網址；`null` 表示還不能用 |
| POST | `/uploads` | 201；上傳專案換一份新檔，成為下一版 |
| GET | `/api/projects`、`/api/projects/{pid}` | 既有；加 `phase` 與 `paused`，`mode` 多一個值 `1to100` |
| GET | `/flow` | 目前階段、進行中的一輪、擋住下一步的原因、可做的動作、可回去的步驟、`last_event_id` |
| GET | `/impact?step=` | 重做某一步之前的預覽：哪些內容會過期；退回把關點時另附會重跑的階段與預估花費 |
| POST | `/budget` | 調高 0→1 與改版用的專案上限；若正因上限暫停，就從停下的步驟繼續 |

- 上傳用 JSON＋base64，不用 multipart：既有附件都這樣傳，而且環境沒有 `python-multipart`。
- `external_ok` 不是 `true` 就回 `409 external_not_allowed`：不建專案、不存檔、不呼叫模型。
- 上傳的錯誤碼：`upload_too_large`（413）、`upload_bad_format`、`upload_no_entry_html`、`upload_unsafe_path`、`upload_too_many_files`（422）。
- zip 檢查（待 C 線）：路徑穿越、符號連結、檔案數、單檔與總解壓大小、必須找得到一個入口 HTML。

**`phase` 由資料推算，不另存。** 由上往下，第一個成立的為準：

| 條件 | `phase` |
|---|---|
| 已結案，或 0→1 專案 `delivered` | `closed` |
| 有改版還沒結束（執行中、等使用者決定、失敗待重試、因上限暫停） | `iteration` |
| 0→1 專案，而且沒有停在 `trial` 關卡 | `discovery` |
| 最後做的步驟屬於改版（產生方案、改版完成） | `iteration` |
| 上傳專案，或 0→1 專案已開始準備內測 | `testing` |
| 其他 | `discovery` |

上傳專案沒有 LangGraph 流程：`mode=1to100`、`stage=null`、`stages=[]`，不可套用 0→1 的五階段。

### 2.2 循環與過期

**每一步都能重做，不設次數上限。** 每次產生或儲存都是新版本，舊版保留。

- **文件狀態只有 `none`／`draft`／`confirmed`。** 原草案的 `needs_review` 刪除，改用所有文件共用的 `stale` 與 `stale_reasons`。
- **過期只標示，不自動重跑、不刪除、不擋閱讀。** 唯一會擋的是「開始一輪」：人設或計畫過期時回 `409 personas_stale`／`plan_stale`。使用者可以改內容，也可以對同一版再按一次確認，表示看過、仍適用。
- **過期是比對出來的，不是存旗標。** 每份文件記 `based_on`，上游變了就過期：

| 文件 | `based_on` | 何時過期 |
|---|---|---|
| 人設 | `confirm_brief`、`debate_decide` 兩個決定 | 該決定被撤回 |
| 計畫 | 人設版本、`select_mvp` 決定 | 人設有新版，或範圍重新選過 |
| 一輪與報告 | 受測版本 | 目前版本已不同，或該版本被撤回 |
| 方案 | 依據的那一輪 | 有更新的一輪 |
| 結案 PRD | 結案時的版本與那一輪 | 重新打開結案 |

> **不可用 `idea_brief` 的版本號判斷。** 每次改版，`_fix_acs` 都會把回饋寫成驗收條件並讓 `idea_brief` 升版；用版本號會讓每次改版後人設都過期，就不能直接再測。
> 既有 `reopen_cascade` 會把之後產生的 `artifacts` 全部標 `stale`。內測文件不讀這個旗標，否則再確認一次也清不掉。

### 2.3 內測 `/testing`

| 方法 | 路徑 | 說明 |
|---|---|---|
| GET | `/testing/personas`、`/testing/plan` | 內容、版本、狀態、過期原因、產生工作的狀態；`?version=` 看舊版 |
| POST | `/testing/personas/generate`、`/testing/plan/generate` | 202；可帶 `note`。產生中再按，回同一個工作 |
| PUT | `/testing/personas`、`/testing/plan` | 整份儲存，帶 `base_version`，成為新的草稿；版本舊了回 `409 version_conflict` |
| POST | `/testing/personas/confirm`、`/testing/plan/confirm` | 帶 `version`，避免確認到沒看過的版本 |
| POST | `/testing/runs` | 202；帶 `persona_version`、`plan_version`，選填 `target_version`、`budget_usd` |
| GET | `/testing/runs`、`/testing/runs/{rid}` | 清單與單輪狀態 |
| POST | `/testing/runs/{rid}/stop` | 202；重複呼叫結果相同 |
| POST | `/testing/runs/{rid}/resume` | 202；調高上限並繼續，`budget_usd` 必須高於已花費 |
| POST | `/testing/runs/{rid}/analysis` | 202；只重做問題整理，不重測 |
| GET | `/testing/runs/{rid}/report` | 每位人設的結果、問題、點擊圖、`completeness` |
| GET | `/testing/runs/{rid}/evidence/{eid}.png` | 截圖 |

**一輪的狀態**

```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> running
  running --> paused_budget: 花費到上限
  paused_budget --> running: resume
  running --> stopping: stop
  stopping --> stopped
  paused_budget --> stopped: stop
  running --> completed
  running --> failed
```

- `completed` 只表示跑完，不表示任務成功；`failed` 要看 `reason_code`。
- **整台機器同時只跑一輪**，因為 tester 只有一個瀏覽器執行序。別的專案在跑也回 `409 run_active`，並附那一輪的專案與編號。`paused_budget` 不佔用瀏覽器，不擋其他專案；同一專案要先繼續或停止它，否則回 `409 run_paused`。
- **測完不等於報告好了。** 問題整理是獨立狀態 `analysis.status`。它失敗或因上限暫停時，測試結果仍可看，可以只重做整理。
- **點擊圖**：`chart` 的欄位同 `chart.schema.json`，每一步在 `actions`，點擊座標在 `actions[].click`，用 `click_action_ids` 對應。`chart` 回全部人設，篩選由前端做。問題在畫面上的位置是 `issues[].markers`；對不到位置時為空陣列。
- **操作理由**：`actions[].model_reason` 與 `run_progress` 的 `last_reason` 是 AI 自述，不是證據。
- 停止或失敗的一輪仍可看已完成的部分，`completeness=partial`。還在跑或暫停時，報告回 `409 run_not_finished`。
- 0→1 專案必須停在 `trial` 關卡才能開始，否則 `409 prototype_not_ready`。

### 2.4 改版 `/iteration`

| 方法 | 路徑 | 說明 |
|---|---|---|
| POST | `/iteration/proposals` | 202；依 `run_id` 產生 A／B 兩案，選填 `base_version`、`note`；可重複產生 |
| GET | `/iteration/proposals` | 最新一組，`?version=` 看舊的；`editable=false` 時方案照常回傳，另附 `reason_code` 與 `reason`，`select` 回 `409 not_editable` |
| POST | `/iteration/proposals/{id}/select` | 202；選填 `base_version`、`note`。改版後可再選另一案，舊組的方案也可選 |
| GET | `/iteration/revisions` | 每次改版：從哪一版、到哪一版、來源方案、改了什麼、前後截圖、狀態 |
| POST | `/iteration/next` | 202；`action` 見下 |
| POST | `/iteration/reopen` | 202；重新打開結案 |
| GET／PUT | `/iteration/closing-prd` | 結案 PRD；PUT 只存人填的 `outcome` |

`next` 的四種動作：

| `action` | 參數 | 效果 |
|---|---|---|
| `retest` | 選填 `target_version` | 沿用目前確認的人設與計畫開新的一輪，規則同 `POST /testing/runs` |
| `revise` | `run_id`，選填 `base_version`、`note` | 同 `POST /iteration/proposals` |
| `back` | `step`；`step=checkpoint` 時另帶 `checkpoint_id` 與 `acknowledge_cost=true` | 回到人設、計畫、方案，或 0→1 的任一把關點 |
| `finish` | 無 | 產生結案 PRD，成功後才結案 |

**改版的狀態**：`running`、`needs_decision`、`completed`、`no_change`、`paused_budget`、`failed`。後五種來自 0→1 的實際行為：

- `needs_decision`：分流把方案判成新功能時，流程會停在 `select_mvp`、`select_style`。附 `checkpoint_id`，前端用既有的決定端點作答。
- `no_change`：分流判定做不到，直接回到 `trial`，沒有新版本。
- 自動驗收三輪沒過也會回到 `trial`：狀態是 `completed`，`acceptance_verdict=fail`，畫面要說明。
- 一次改版可能產生好幾個 `poc_build` 版本，`to_version` 取回到 `trial` 時的那一版。

`stage`（`editing`／`checking`／`capturing`）只在 `running` 時有值。沒有逐項進度：兩種改法都是一次送出全部修改，無法誠實地說「正在改第 3 項」。

**與 `trial` 關卡的關係**

- 停在 `trial` 時，專案是 `waiting`；內測不改專案狀態，所以**不會互鎖**。
- 一輪正在跑時，`checkpoints/{cid}/decision` 與 `reopen` 回 `409 run_active`（待 C 線）。`stop` 永遠可用，所以一定解得開。
- `select` 與 `finish` 用既有的 `claim_checkpoint` 搶佔 `trial`；別處已先作答就回 `409 trial_not_waiting`。
- **`finish` 對 `trial` 送 `accept` 時，`text` 必須是空字串**：帶文字會被 `_apply_trial` 當成 `revise`。
- **每個方案最多 3 項修改**：`_fix_acs` 只會把前 3 項寫成驗收條件，第 4 項起不會被驗收。
- 先產生結案 PRD 再送 `accept`。PRD 失敗時仍停在 `trial`，可以重試，不會出現「已結案但沒有 PRD」。

**`base_version` 從舊版出發**

- 上傳專案：任何一版都可以。
- 0→1：只有曾經停在 `trial` 的版本，清單在 `selectable_base_versions`；其他回 `409 base_version_unavailable`。做法是用該次 `trial` 的 LangGraph 快照分叉，再以方案回覆。
- 既有 `reopen` 會拒絕已作廢的把關點，因此 v3→v4、退回 v3→v5 之後，就回不了 v4。快照其實還在；C 線要為改版另寫一條內部路徑放寬這項檢查。**這是「可任選舊版」成立的前提，還沒驗證。**

**改版途中退回概念書或選風格（0→1）**

走 `next {action: back, step: checkpoint}`，內部呼叫既有的 `reopen`。改版還在跑時回 `409 revision_running`，要等它停下。退回後：

| 資料 | 標示 |
|---|---|
| 原型舊版、每一輪、報告、截圖、方案、改版紀錄 | 全部保留可看，標過期，原因 `upstream_reopened` |
| 人設、計畫 | 只有它依據的決定被撤回才過期；例如退回選風格，兩者都不過期 |
| `phase` | 回到 `discovery`，再次停在 `trial` 後可繼續內測 |

**重新打開結案**：0→1 撤回最後一次 `accept`，回到 `trial`；上傳專案只改狀態。PRD 保留並標過期，下次結案產生新版，人填的 `outcome` 帶到新版。未重新打開前，寫入端點回 `409 project_closed`。

### 2.5 花費上限＝暫停

有兩個互相獨立的上限，**必須分開計算**：

| 上限 | 管什麼 | 調高並繼續 |
|---|---|---|
| 專案 | 0→1 各步與改版 | `POST /budget` |
| 每一輪 | 一輪內測與它的問題整理 | `POST /testing/runs/{rid}/resume`；整理用 `/analysis` |

- 現在 `budget.spent(pid)` 會加總專案的全部用量。內測若記在同一本帳，測一輪就可能用完專案上限，接著改版直接失敗。`llm_usage` 要加 `run_id`，專案上限只算 `run_id` 為空的（待 C、E 線）。
- 0→1 超過上限時，資料庫狀態仍是 `failed`＋`kind=budget`，不改 `graph.py`。快照另給 `paused={reason, limit_usd, spent_usd}`，前端看到它就顯示暫停，不顯示失敗。
- **只在 `decide` 之前檢查上限**，`judge` 一律放行：操作都做完了，只差判定，此時停下會整段白做。因此可能略微超過上限。

**一輪的續跑以「一位人設」為單位。** 瀏覽器的頁面、登入與輸入內容無法跨暫停保存，同一位人設的任務又可能共用同一個瀏覽器。所以：

- 已跑完的人設：結果保留，不重跑。
- 停下時正在跑的人設：**從第一個任務重跑，會再花一次這位人設的錢**。舊嘗試保留供回查，標 `superseded`，不列入報告。
- 還沒跑的人設：照原順序。

### 2.6 進度

沿用既有 `GET /api/projects/{pid}/events`（SSE），不另開連線。

| 事件 | 內容 |
|---|---|
| `testing_updated` | 人設或計畫的版本、狀態、是否過期、產生工作的狀態 |
| `run_progress` | 整輪狀態、階段、每位人設的狀態、已用操作數、目前花費 |
| `run_paused` | `run_id`、`reason_code=budget_exceeded`、上限、已花費 |
| `run_finished` | `run_id`、結果（`completed`／`stopped`／`failed`）、`reason_code` |
| `iteration_updated` | 方案、改版或結案的狀態 |

- 每則都是**目前全貌**，不是差異；畫面狀態以 GET 為準。
- 既有端點在沒有 `Last-Event-ID` 時會從第一筆重播。前端先讀 `/flow` 的 `last_event_id`，再以 `?last_event_id=` 連線。`run_progress` 最多每 2 秒一筆。
- 既有的 `budget_exceeded` 事件只代表專案上限，一輪的上限用 `run_paused`。

## 3. 內部 API（backend ↔ tester）

tester 只在 compose 內部網路，不對外開埠。backend 的 `/internal/*` 與公開 API 同一個程序，所以**一定要驗 `X-Internal-Token`**，環境變數沒設就拒絕啟動，也不列入公開 OpenAPI。欄位沿用 1→100 專案的 JSON Schema（camelCase），放在 `contracts/tester/`。

欄位以 `contracts/schemas/internal.schema.json`（目前在 `_import/product_hatcher/` 底下）為準，下表的「格式」是其中的 `$defs` 名稱；範例在 `examples/valid/internal/`。本節文字與 schema 不同時，以 schema 為準並回報架構師。

| 端點 | 請求 | 回應 |
|---|---|---|
| `POST /internal/runs` | `createRunRequest` | `runView` |
| `GET /internal/runs/{runId}`、`…/stop`、`…/resume` | 無 | `runView` |
| `…/events` | 無 | `run-event.schema.json` |
| `…/result` | 無 | `runResult` |
| `…/evidence/{evidenceId}` | 無 | `evidence.schema.json`；`…/image` 回 PNG |
| `/internal/observe` | `observeRequest` | `observeResponse` |
| `/internal/files/inspect`、`/internal/files/apply` | `inspectRequest`、`applyRequest` | `inspectResponse`、`applyResponse` |
| `/internal/agent-steps/decide`、`…/judge` | `decideRequest`、`judgeRequest` | `decideResponse`、`judgeResponse` |

- 錯誤一律用 `error`。HTTP 狀態：`unauthorized` 401、`validation_failed` 422、`not_found` 404；`run_conflict`、`run_already_active`、`run_not_active`、`run_not_finished`、`turn_conflict`、`turn_out_of_order` 409；`budget_exceeded` 402；`site_unreachable`、`browser_crashed` 與各種 `model_*` 502；`source_unsupported` 422；其餘 500。**呼叫端看 `code`，不看狀態碼。**
- `decide`、`judge` 的 `input` 欄位名稱是提示詞的正式輸入名稱（`persona_profile` 等），保持 snake_case。
- `toolCall.input` 要另外用 `tools.v1.json` 同名工具的 `input_schema` 驗證；`internal.schema.json` 只檢查它是物件。
- MVP 不支援測試帳號：不收 `logged_in` 的任務，`credentialRef` 一律為 `null`。

### 3.1 backend → tester

| 方法 | 路徑 | 說明 |
|---|---|---|
| POST | `/internal/runs` | 完整快照：`runId`、`target`（起始網址、允許的來源與路徑前綴）、`personas`、`tasks`、`limits`；同一 `runId` 重送回同一輪 |
| GET | `/internal/runs/{runId}` | 狀態與每次嘗試的結果 |
| GET | `/internal/runs/{runId}/result` | 報告要用的操作、證據與點擊圖；暫停或結束後可取，backend 不必從事件拼 |
| GET | `/internal/runs/{runId}/events?after=` | SSE；backend 轉成 §2.6 的事件 |
| POST | `/internal/runs/{runId}/stop`、`…/resume` | 停止；依 §2.5 續跑 |
| GET | `/internal/runs/{runId}/evidence/{evidenceId}`、`…/image` | 可見文字、截圖 |
| POST | `/internal/observe` | 開一次起始頁，回截圖與可見文字；產生人設與計畫時用 |
| POST | `/internal/files/inspect` | 上傳後判斷能否自動改（`bundled_output`、`framework_source` 等） |
| POST | `/internal/files/apply` | 把修改套在副本、做靜態檢查並截前後圖；zip 進、zip 出，由 backend 保存 |

### 3.2 tester → backend

| 方法 | 路徑 | 輸入 | 輸出 |
|---|---|---|---|
| POST | `/internal/agent-steps/decide` | `runId`、`attemptId`、`turn`；第 1 次只附 `action-decision` 的六項輸入，**不附畫面**；之後只附 `toolResult` 與 `screenshot`（可為 `null`） | 一個工具呼叫、`modelTurns`（這次用掉幾個模型回合）、`retryCount` |
| POST | `/internal/agent-steps/judge` | `runId`、`attemptId`、`round`；第 1 次附 `outcome-judgment` 的七項輸入與截圖；第 2 次只附程式核對出的 `problems` | `successJudgment` 與 `retryCount` |

1. **第一次不附畫面**：原設計要模型先要求觀察，網頁內容才只會出現在工具結果裡，降低被網頁文字操控的風險。
2. **壞回覆由 backend 重問。** 原程式是 tester 丟掉壞回覆再送一次；有了防重送，重送會拿到同一個壞答案，永遠卡住。改為 backend 驗證工具名稱與參數，不合就自己重問，最多 `maxInvalidModelOutputs` 次，才回 `model_output_invalid`。`modelTurns` 把這些次數算進去，tester 才能照舊限制總回合數。
3. **引用核對分兩回合**：引用是否屬實由 tester 用證據核對，不符就以 `round=2` 要求更正一次。
4. **資訊隔離**：`decide` 的輸入不可有成功條件、次數上限、網址與停止標籤。輸入一律用 schema 驗證，多一個欄位就拒絕。

### 3.3 防重送、重啟與停止

以 `(attemptId, turn)` 為鍵存在 SQLite；`judge` 用 `(attemptId, round)`。

| 情況 | 回應 |
|---|---|
| 同鍵、內容相同、已有答案 | 回存好的答案，不再計費 |
| 同鍵、內容相同、還在等模型 | 等同一個結果，不發第二次請求 |
| 同鍵、內容不同 | `409 turn_conflict` |
| 跳號 | `409 turn_out_of_order` |
| 上次失敗（逾時、模型無法使用） | **不存失敗**，重新呼叫 |
| 這一輪已停止或暫停 | `409 run_not_active`，不呼叫模型 |

- **對話歷史必須落地，不能只放記憶體。** 每一回合在回覆 tester **之前**先寫入：助理訊息原文（含 thinking 與簽章）、工具結果、截圖檔路徑。寫入失敗就回錯誤。不寫進 `llm_raw`；一次嘗試判定完後刪除 thinking 與截圖副本，只留答案與用量。
- **backend 重啟**：tester 以同一個 `turn` 重試，最多等 60 秒；backend 從 SQLite 重建歷史後接續。模型已回、還沒寫入就中斷的那一次會重問，最多多付一次。
- **tester 重啟**：瀏覽器沒了，不能接續。該輪標 `failed`＋`app_interrupted`，已完成的保留，可看部分報告。
- backend 啟動時逐一向 tester 核對未結束的輪；tester 查無此輪就標 `failed`＋`app_interrupted`。
- **停止**：tester 中斷 `decide` 連線，backend 同時取消模型請求。
- **逾時**：backend 一次 `decide` 或 `judge` 的總時限 300 秒，含重試與重問；tester 等 330 秒。原本單次 120 秒 × 重試 3 次 × 重問 3 次可達 18 分鐘，所以要設總時限。

錯誤碼沿用 1→100 的原因碼，另加 `budget_exceeded`。它**不屬於** `executionErrorReason`：tester 收到時把正在跑的人設標 `interrupted`、整輪標 `paused`，關閉瀏覽器並保留進度，不計入連續錯誤次數，也不判任務失敗。

### 3.4 網址與隔離（待 C、D 線）

- 既有 `preview_url` 寫死 `127.0.0.1:4173`，在 tester 容器裡會連到自己。送出快照時要換成內部主機名稱。
- **上傳的網站必須放在來源的根路徑。** 許多網站與 Vite 預設編譯檔用 `/assets/...`，放在 `/preview/<專案>/` 底下會整頁空白。建議每版一個主機名稱（`<專案>-v<N>.localhost`），P0 先驗證 tester 開得到。
- 0→1 的原型共用同一個來源，只限制來源的話，人設可能走到別的專案。tester 要加路徑前綴限制。

**誰可以呼叫 API（已實作，`backend/app/origin.py`）。** 本工具沒有登入，來源檢查是唯一的一道門。不合格一律回 403 `request_not_allowed`，而且在讀內容之前就拒絕。

| 請求 | 處理 |
|---|---|
| `Host` 不是本機，也不在 `IDEA2POC_ALLOWED_HOSTS` | 拒絕，防 DNS rebinding。健康檢查也一樣 |
| 帶 `Origin`，但不在 `IDEA2POC_ALLOWED_ORIGINS` | **讀取也拒絕**：前端開發伺服器會代轉 `/api`，只靠 CORS 標頭擋不住 |
| 會改資料，沒有 `Origin`，但有 `Sec-Fetch-Site` | 拒絕：是瀏覽器送的，卻說不出來源 |
| 沒有 `Origin` 也沒有 `Sec-Fetch-Site` | 放行：curl、tester、健康檢查、預覽伺服器的 `/_fill`／`/_ask` 代轉。網頁程式無法讓瀏覽器不送這些標頭 |
| `/internal/*` 帶任何 `Origin` | 拒絕；另外仍要驗 `X-Internal-Token` |

- `IDEA2POC_ALLOWED_ORIGINS`：逗號分隔的完整來源，設定後取代預設的 `http://127.0.0.1:5173,http://localhost:5173`。不支援 `*`。
- `IDEA2POC_ALLOWED_HOSTS`：額外的主機名稱，不含埠。compose 內要設 `backend`，預覽伺服器另加自己的服務名稱；本機名稱永遠可用。
- `POST /api/projects/import` 只收 `application/zip`，其餘回 415。
- 存下來的截圖與附件以 `Content-Security-Policy: sandbox` 與 `nosniff` 回應：匯入的專案包可能夾帶 HTML，直接打開時不可執行。
- `/docs` 頁面的「Try it out」因此不能送出寫入請求，除非把後端自己的來源加進清單。

**原型的預覽伺服器（已實作）。** 與 API 不同來源（埠不同）。每個回應都帶 `connect-src 'self' data: blob:; form-action 'self'; base-uri 'self'; object-src 'none'`。`Host` 只收本機、`*.localhost` 與設定的名稱；POST 只收自己的來源與 `null`；任何網站都能送出 `null`，所以 `/_fill`、`/_ask` 另外要求帶一個真實存在的專案編號，沒有就不轉給後端（前端把原型放在 sandbox iframe 裡）。殘餘風險：別的網站也能用 sandbox iframe 送出 `null`，所以仍能消耗 `/_fill`、`/_ask` 的額度，由既有的每日上限擋住；它們不能改專案資料。

**上傳網站的預覽（還沒做，實作時必須符合）：**

1. 每版一個主機名稱 `<專案>-v<N>.localhost`，用另一個埠，不與原型、前端、API 共用來源。只提供 GET 與 HEAD，**沒有** `/_fill`、`/_ask`、`/_tts`。
2. 每個回應都帶上一段的標頭，另加 `frame-ancestors <前端來源>` 與 `X-Content-Type-Options: nosniff`，不送 `Access-Control-Allow-Origin`。
3. 網址只解碼一次，解碼後再確認仍在該版本的資料夾內；`entry` 放進網址前要編碼。
4. 前端用 `sandbox="allow-scripts allow-forms allow-same-origin"` 的 iframe 顯示：來源與前端不同，所以 `allow-same-origin` 只讓網站用自己的儲存空間，碰不到前端。不給 `allow-top-navigation` 與 `allow-popups`。
5. CSP 擋不住圖片與頁面導向送出的 GET。這些請求讀不到內容，寫入則由上表擋下，所以 **GET 端點不可改資料**。

**開放預覽上傳網站的放行條件：全部完成之前，`/versions` 對上傳專案的 `preview_url` 一律回 `null`，前端不顯示預覽。**

| # | 條件 | 誰做 |
|---|---|---|
| 1 | 前端移除 `vite.config.ts` 的 `/live` 代理。代理會讓原型和前端變成同一個來源，原型的程式就能讀寫所有專案 | 工程開發1、工程開發2 |
| 2 | 固定網址改為後端的 `GET /live/<專案>/`，只回 302 轉到目前版本的 `preview_url`，**本身不送任何網站內容**；沒有可看的版本回 404 | C 線 |
| 3 | 獨立預覽伺服器：另一個埠、每版一個主機名稱、只收 GET 與 HEAD、沒有 `/_fill`、`/_ask`、`/_tts`；`Host` 必須對應真實存在的版本，否則 404 | C 線 |
| 4 | 所有回應（含 404 與轉址）都帶 CSP、`frame-ancestors`、`nosniff`，不送 `Access-Control-Allow-Origin` | C 線 |
| 5 | 執行器只能連到受測版本 | D 線 |
| 6 | `/internal/*` 驗 `X-Internal-Token`；沒有設定 token 時 backend 與 tester 都拒絕啟動 | C、D 線 |
| 7 | 用真瀏覽器上傳一個惡意網站驗收：讀寫 API、呼叫 AI、跳出 iframe、讀別的版本，全部要失敗 | 稽核 |

前端取得網址的方式：iframe 與「開新分頁」都用 `/versions` 的 `preview_url`（完整網址，不同來源）；要給別人看的固定網址用 `http://127.0.0.1:8000/live/<專案>/`。不要自己組網址。

**內測時執行器放行的來源：** 只有 `target.allowedOrigins`（該版本自己的來源），再加 `pathPrefix`。API、前端、原型預覽與 tester 自己的位址**一律封鎖**，即使出現在 `allowedOrigins` 也一樣；沿用既有 `gate.ts` 在連線當下檢查的作法，封鎖對象要從本機的埠改成 compose 內的主機名稱與埠（待 D 線）。

### 3.5 要改的 tester schema（待 D 線）

| 位置 | 現在 | 改為 |
|---|---|---|
| `persona-set` 人數 | 6 | 1～8 |
| `task-specification` 任務數 | 3～5 | 1～5 |
| `task-attempt.order` 上限 | 30 | 不設上限（8×5＝40，續跑還會增加） |
| `chart.totals.personaCount` 上限 | 6 | 8 |
| `runStatus` | 六種 | 加 `paused` |
| `scheduleReason` | 三種 | 加 `budget_paused` |

## 4. 人設格式

一位人設同時供辯論與受測使用：

| 欄位 | 來源 |
|---|---|
| `id`、`source_persona_id` | `id` 是 `per_…`；辯論人設的 `P1` 不符合 tester 格式，另存在 `source_persona_id` |
| `name`、`role`、`age`、`background`、`grounded_in`、`is_synthetic` | 0→1 的 `Persona`；`is_synthetic` 固定為 `true` |
| `goal`、`product_familiarity`、`operation_experience`、`exploration_patience`、`strategy`、`strategy_summary` | 1→100 的 `persona` |

送往 tester 時轉成 camelCase，只帶後半部與 `id`、`name`。人數 1～8，預設 6；任務 1～5，預設 1。

## 5. 做不到或代價高的項目

| 項目 | 實際能做到的 |
|---|---|
| 一輪暫停後從同一步接續 | 做不到；重跑停下時的那位人設，會多花一位人設的費用 |
| tester 重啟後接續 | MVP 不做；看部分報告或再測一輪 |
| 0→1 從任一舊版出發 | 只限曾停在 `trial` 的版本；回到已作廢的版本要放寬既有檢查，待驗證 |
| 上傳的編譯檔自動改版 | 做不到；用 `POST /uploads` 換新檔，再測同一批人設 |
| 停止改版中的工作（G1） | MVP 不做。0→1 的步驟在背景執行緒跑，`graph.py` 沒有取消點；畫面不放停止鈕，舊版不受影響 |
| 改版逐項進度（G2） | 只給 `stage` |
| 分流途中碰到專案上限時原地暫停 | 現在做不到：`triage_feedback` 會吞掉例外，改走「新功能」。要改 `graph.py` |
| 退回 0→1 前段 | 會重跑下游並產生費用，因此要 `acknowledge_cost` |
| 匯出上傳專案、匯出內測證據 | 既有專案包不含這些；上傳專案匯出回 409，0→1 專案包不含內測資料 |
| 手機尺寸內測 | tester 固定 1280×800；畫面有手機版，不等於測過手機 |

## 6. 待確認

- 每輪上限 US$5、專案上限 US$3 是暫定值（程式現在的專案預設是 US$5），P0 實測後再定。
- Haiku 5.5、Sonnet 5.6 的 thinking 往返在 LiteLLM 的實際行為，由 E1 在移植前先驗證。
- 內測是否需要手機尺寸。
