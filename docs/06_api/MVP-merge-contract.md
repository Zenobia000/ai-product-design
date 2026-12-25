# MVP 融合契約（草案）

> 狀態：**草案**，P0 可行性檢查通過後由架構師落成 FastAPI router 與 OpenAPI。範圍與決策見 `feat/mvp-merge` 的計畫（使用者 2026-12-25 核准）；ADR-017 於 P3 補。
> 語域：L2／L3。名詞對照：內測＝testing、改版＝iteration、執行器＝tester、提案＝proposal。

## 1. 誰擁有什麼資料

| 資料 | 唯一權威 | 其他服務怎麼拿 |
|---|---|---|
| 專案、人設、測試計畫、問題清單、提案、結案 PRD | backend（SQLite `artifacts`） | 前端走公開 API；tester 只在開始一輪時收到一份快照 |
| 原型版本（0→1） | backend 的 `versions/<專案>/v<N>` | 固定網址 `/live/<專案>/` |
| 上傳的檔案與其修改版 | backend 的 `uploads/<專案>/v<N>` | 同上，同一個固定網址 |
| 一輪測試的操作、截圖、可見文字 | tester 的資料夾 | backend 以內部 API 讀取 |
| Claude 金鑰、模型、花費 | backend `agents/common/llm.py` | 沒有其他服務持有 |

由此 tester **不再有**自己的專案、人設、任務、分析、設定與金鑰功能。

## 2. 公開 API（前端 ↔ backend）

前綴 `/api/projects/{pid}`，JSON、snake_case，錯誤格式沿用 0→1 既有的 `{"detail": ...}`，另加穩定的 `code`。

### 專案

| 方法 | 路徑 | 說明 |
|---|---|---|
| POST | `/api/projects` | 既有：0→1 開新專案 |
| POST | `/api/projects/upload` | 1→100：multipart，`name`、`description`、`external_ok`、`file`（`.html` 或 `.zip`） |
| GET | `/api/projects` | 既有；每筆加 `entry`（`discovery`／`upload`）與 `phase`（`discovery`／`testing`／`iteration`／`closed`） |

`external_ok` 不是 `true` 就回 `409 external_not_allowed`，不建立任何模型呼叫。zip 的檢查：路徑穿越、符號連結、檔案數、單檔與總解壓大小、必須找得到一個入口 HTML。

### 內測 `/testing`

| 方法 | 路徑 | 說明 |
|---|---|---|
| GET | `/testing/personas` | 目前的人設與狀態（`draft`／`confirmed`） |
| POST | `/testing/personas/generate` | 202；0→1 專案以辯論人設為底補上操作策略，上傳專案從描述與首頁畫面產生 |
| PUT | `/testing/personas` | 整份儲存，帶 `base_version`；版本舊了回 `409 version_conflict` |
| POST | `/testing/personas/confirm` | 確認這一版 |
| GET／POST generate／PUT／POST confirm | `/testing/plan…` | 測試計畫，規則同上；人設改版後計畫變成 `needs_review` |
| POST | `/testing/runs` | 開始一輪；人設與計畫都要是 `confirmed`。同時只允許一輪，否則 `409 run_active` |
| GET | `/testing/runs`、`/testing/runs/{rid}` | 清單與單輪狀態 |
| POST | `/testing/runs/{rid}/stop` | 202；重複呼叫結果相同 |
| GET | `/testing/runs/{rid}/report` | 問題、每位人設的結果、點擊圖資料、`completeness`（`full`／`partial`） |
| GET | `/testing/runs/{rid}/evidence/{eid}.png` | 截圖 |

### 改版 `/iteration`

| 方法 | 路徑 | 說明 |
|---|---|---|
| POST | `/iteration/proposals` | 202；依某一輪的問題產生 A／B 兩案 |
| GET | `/iteration/proposals` | 兩案內容；`editable=false` 時附 `reason`（例如上傳的是編譯檔） |
| POST | `/iteration/proposals/{id}/select` | 202；選定後開始改版，可帶 `note` |
| GET | `/iteration/revisions` | 每一版：版本號、來源提案、改了什麼、前後截圖 |
| POST | `/iteration/next` | `action`＝`retest`（沿用同一批人設與計畫）或 `finish` |
| GET／PUT | `/iteration/closing-prd` | 結案 PRD；`finish` 時產生，`outcome` 欄由人填 |

### 進度

沿用既有 `GET /api/projects/{pid}/events`（SSE），不另開連線。新增事件：

| 事件 | 內容 |
|---|---|
| `testing_updated` | 人設或計畫的版本與狀態 |
| `run_progress` | 階段、每位人設的狀態、已用操作數、目前花費 |
| `run_finished` | `rid`、結果（`completed`／`stopped`／`failed`／`budget_exceeded`） |
| `iteration_updated` | 提案、改版或結案的狀態 |

斷線重連以 `Last-Event-ID` 補送；畫面狀態以 GET 為準。

## 3. 內部 API（backend ↔ tester）

只在 compose 內部網路，不對外開埠。兩個方向都要帶 `X-Internal-Token`（啟動時由環境變數給）。欄位沿用 1→100 專案的 JSON Schema（camelCase），放在 `contracts/tester/`。

### backend → tester

| 方法 | 路徑 | 說明 |
|---|---|---|
| POST | `/internal/runs` | 送出完整快照：`runId`、`target`（起始網址、允許的來源）、`personas`、`tasks`、`limits` |
| GET | `/internal/runs/{runId}` | 狀態與每次嘗試的結果 |
| GET | `/internal/runs/{runId}/events?after=` | SSE；backend 轉成第 2 節的事件 |
| POST | `/internal/runs/{runId}/stop` | 停止 |
| GET | `/internal/runs/{runId}/evidence/{evidenceId}`、`…/image` | 可見文字、截圖 |
| POST | `/internal/observe` | 開一次起始頁，回截圖與可見文字；產生人設與計畫時用 |
| POST | `/internal/files/apply` | 把修改內容套在上傳檔的副本，做靜態檢查並截前後圖 |

### tester → backend

| 方法 | 路徑 | 輸入 | 輸出 |
|---|---|---|---|
| POST | `/internal/agent-steps/decide` | `runId`、`attemptId`、`turn`；第 1 次另附 `action-decision` 的六項輸入；之後附上一步的 `toolResult`；`screenshot` | 一個工具呼叫（`tools.v1.json` 其中一種）與 `retryCount` |
| POST | `/internal/agent-steps/judge` | `outcome-judgment` 的七項輸入與截圖 | `successJudgment` 與 `retryCount` |

規則：

1. **對話歷史由 backend 保存**，以 `attemptId` 為鍵；thinking 內容原樣往返，不經過 tester。
2. **`turn` 防重送**：同一個 `turn` 再送一次，回同一個答案，不重複計費。
3. **資訊隔離**：`decide` 的輸入不可有成功條件、次數上限、網址與停止標籤。輸入一律用 schema 驗證，多一個欄位就拒絕。
4. **錯誤**：沿用 1→100 的原因碼（`model_unavailable`、`model_quota_exceeded`、`model_output_invalid`、`model_refused` 等），另加 `budget_exceeded`。tester 依原因碼決定停這一次或停整輪。
5. **逾時**：tester 等 `decide` 的時間要比 backend 的模型逾時長，否則 tester 會先放棄而 backend 仍在花錢。

## 4. 人設格式

一位人設同時供辯論與受測使用：

| 欄位 | 來源 |
|---|---|
| `id`、`name`、`role`、`age`、`background`、`grounded_in`、`is_synthetic` | 0→1 的 `Persona`；`is_synthetic` 固定為 `true` |
| `goal`、`product_familiarity`、`operation_experience`、`exploration_patience`、`strategy`、`strategy_summary` | 1→100 的 `persona` |

送往 tester 時轉成 camelCase，只帶後半部與 `id`、`name`。人數 1～8，預設 6；任務 1～5，預設 1。

## 5. 待確認

- 花費上限 US$5／輪是暫定值，P0 實測後再定。
- Haiku 5.5、Sonnet 5.6 的 thinking 往返在 LiteLLM 的實際行為，由 E1 在移植前先驗證。
- 上傳專案的修改版由 backend 還是 tester 保存檔案：草案定為 backend，tester 的 `files/apply` 以 zip 進出。
