# API 與進度事件

端點清單：[endpoints.v1.json](../../contracts/api/endpoints.v1.json)；格式：[api](../../contracts/schemas/api.schema.json)、[run-event](../../contracts/schemas/run-event.schema.json)、[error](../../contracts/schemas/error.schema.json)。

## 共通規則

- 前綴 `/api/v1`，JSON、UTF-8；時間為 UTC。`{名稱}` 為路徑參數。
- 請求與回應都用同一份 schema 驗證；不認得的欄位直接拒絕。
- 每個請求檢查 `Host` 必須是 `127.0.0.1:4310` 或 `localhost:4310`。會改變資料的請求另須有相同來源的 `Origin` 與標頭 `X-UXT-Request: 1`；不開放 CORS。不符即 `request_not_allowed`。
- 給其他容器連線時，設定 `UXT_HOST`（例如 `0.0.0.0`）與 `UXT_ALLOWED_HOSTS`（例如 `tester`，或 `名稱:埠`，用逗號分開）。只設前者會拒絕啟動。`Host` 與 `Origin` 檢查照舊，只是可接受的名稱變多；呼叫端要送 `Origin: http://tester:4310`。受測網頁從容器自己的網路位址也連不回本產品的埠。修改預覽（4311、4312）不受影響，仍只聽 `127.0.0.1`。
- **每個請求都要帶 `X-Internal-Token`**，值是 `UXT_INTERNAL_TOKEN`；不合格一律 401 `unauthorized`，先於讀取內容與路由。唯一例外是 `GET /health`，只回 `{"ok":true}`（`Host` 仍要正確）。`/internal/*` 另外拒絕任何帶 `Origin` 的請求。瀏覽器直接開的舊操作介面不會帶 token，所以打不開；`/api/v1` 移除時一併處理。
- `UXT_INTERNAL_TOKEN`（別人呼叫本服務）與 `UXT_BACKEND_TOKEN`（本服務呼叫 backend）都必須設定：至少 32 個字元、不含空白、兩個不同，否則拒絕啟動。兩者都不進日誌與錯誤訊息，也不傳給 Chromium。
- 和 backend 對接：`UXT_BACKEND_URL`（只提供 `/internal/agent-steps/*` 的 `http://主機:埠`，預設 `http://127.0.0.1:8001`）、`UXT_BLOCKED_HOSTS`（不可受測的產品服務，逗號分隔的「主機」或「主機:埠」；`UXT_BACKEND_URL` 與本服務自動會擋；沒有設定時擋 `127.0.0.1:8000`；`localhost`、`*.localhost`、`127.x`、`0.0.0.0`、`::1` 視為同一台）、`UXT_TARGET_HOSTS`（可以受測的預覽主機，寫法相同；本機名稱與 `*.localhost` 不必列）。`/internal` 不測其他主機，包含所有外部網址。兩份清單都只比對名稱，同時列在兩邊時以封鎖為準。
- 受測網頁的連線設定：`UXT_PUBLIC_ASSETS`（預設 `1`；設 `0` 就完全不連公開網路）、`UXT_PREVIEW_UPSTREAM`（例如 `preview:4174`，受測版本的 `*.localhost` 實際在哪一台主機）。規則見[連線限制](tester-isolation-design.md#b-只允許連受測版本)。
- 錯誤一律為 `{ "error": { code, message, retryable, requestId, details } }`。多個入口頁時另有 `entryCandidates`。前端依 `code` 判斷，直接顯示 `message`；文案一律用「人設」等白話，`npm run validate` 會擋下內部用詞；對應表見 [error-codes](../../contracts/catalog/error-codes.v1.json)。
- 生成 Persona、任務、修改計畫是同步請求，可能要數分鐘，前端顯示等待狀態、不設短逾時。結果先存檔才回應，重新整理後用 GET 取回。同一專案重複送出時，沿用進行中的那一次。
- 分析與產生修改副本回 202，之後用 GET 查詢狀態。`getReport` 的 `analysis.status` 就是分析狀態。
- 無法存取的網站：`access-check` 回 200，結果寫在 `accessCheck.status`，因為檢查本身是成功的。

- 圖片有三個端點：`getEvidenceImage`、`getAccessScreenshot`（專案最近一次網址檢查）、`getRevisionCapture`（修改前後）。沒有圖片回 `not_found`，前端顯示原因，不放替代圖。
- `listRuns` 每列附上各種結果的數量、完整或部分、測試對象與是否為重測，算法是 `derive.mjs` 的 `runSummary`。`issueCount` 為 null 代表還沒分析，不可顯示成 0。
- `createRun` 的 `target` 只能是專案網址，或某個修改版的 `revisionId`；見[靜態修改](static-change.md#測試修改版)。
- 第一版沒有刪除專案、測試紀錄、計畫或修改版的端點。

## 編輯與確認

`GET`、`PUT` 回傳內容與 `contentSha256` → 使用者檢視 → `POST …/confirm` 送回版本與雜湊。`PUT` 帶 `baseVersion`，已有較新版本時回 `version_conflict`。

儲存時 Persona 沿用原 `personaId`；任務沿用原 `taskId`，新任務由前端產生符合格式的 ID。

## 進度事件（SSE）

`GET /api/v1/runs/{runId}/events`

```text
id: 3
event: action.recorded
data: {RunEvent JSON，單行}
```

| 事件 | 何時送出 |
|---|---|
| `run.status_changed` | 整輪狀態改變，含停止中、已停止、失敗 |
| `attempt.status_changed` | 任務狀態或結果改變，帶完整 TaskAttempt |
| `action.recorded` | 操作有最終結果，帶完整 ActionEvent |
| `progress.updated` | 階段、操作數或各狀態數量改變 |
| `analysis.status_changed` | 分析狀態改變 |

- 先寫入檔案，才送出事件。`eventSeq` 從 1 連續遞增。
- 前端流程：先 `GET /runs/{runId}`，再以 `?after=<lastEventSeq>` 連線；斷線時瀏覽器自動帶 `Last-Event-ID`，後端從下一筆補送，標頭優先於 `after`。
- 重複的序號忽略；發現跳號就重新 GET。畫面狀態以 GET 為準，事件只是更新。
- 每 15 秒送一次註解行維持連線。Run 結束後連線保留，以便接收分析狀態；前端離開頁面時關閉。

## 停止

`POST /runs/{runId}/stop` 立即回 202 與 `stopping`；重複呼叫結果相同。真正停下以 `run.status_changed` 的 `stopped` 為準，前端在那之前顯示「停止中」。

已結束的 Run 回 `run_not_active`。停止後 `getReport`、匯出照常可用，`completeness` 為 `partial`。
