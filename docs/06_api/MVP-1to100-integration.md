# 1→100 前端接真後端清單（P13～P19）

對照 [MVP 融合契約](MVP-merge-contract.md) 與後端 `mvp/api-skeleton`（8635540）。前端型別與該版 `openapi.json` 產出的型別比對過，除註解外沒有差異。

前端沒有「假資料開關」要改：不設 `VITE_API_MOCK` 就是打真後端。下面是後端換成真的之後**要逐項確認或要改**的地方。

## 1. 目前後端的狀態

| 範圍 | 狀態 |
|---|---|
| 上傳、換新版、版本清單、`paused`、`POST /budget`、重新打開 | 真的（上傳與換版已用 `frontend/e2e/upload/` 驗過；其餘沒驗） |
| `/testing/*`、`/iteration/*`（重新打開除外）、`/flow` 與 `/impact` 的內測部分 | 固定假資料：寫入不保存，GET 不跟著變 |

## 2. 各頁用到的端點與事件

所有頁面外殼另讀 `GET /projects/{pid}`、`GET /flow`，開一條 `GET /events`。收到任何事件就重讀該專案的全部查詢，畫面以 GET 為準。

| 頁 | 讀 | 寫 | 靠哪些事件更新 |
|---|---|---|---|
| P13 人設與計畫 | `/testing/personas`、`/testing/plan`、`/testing/runs`（取上一輪裝置）、`/flow`（花費上限） | 兩份文件的 `generate`、`PUT`、`confirm`；`POST /testing/runs`（含 `device`） | `testing_updated` |
| P14 執行中 | `/testing/runs/{rid}` | `stop`、`resume`、`analysis` | `run_progress`、`run_paused`、`run_finished` |
| P15 報告 | `/testing/runs`、`/testing/runs/{rid}/report`、`evidence/{eid}.png`、`/testing/plan` | `POST /iteration/next` | `run_finished` |
| P16 方案 | `/iteration/proposals`（含 `?version=`）、`/testing/runs`、該輪 `report`、`/checkpoints` | `POST /iteration/proposals`、`.../{id}/select`、`/iteration/next`（`finish`）、`POST /uploads` | `iteration_updated` |
| P17 改版中 | `/iteration/revisions`、`/iteration/proposals`、`/checkpoints` | `.../select`（重試）、`POST /budget` | `iteration_updated`、`budget_exceeded` |
| P18 改版完成 | `/iteration/revisions`、`/iteration/proposals`、`/versions`、`/testing/personas`、`/testing/plan`、`/testing/runs`、`/flow`（`back_targets`）、`/impact` | `/iteration/next`（`retest`／`revise`／`back`／`finish`）、`.../select` | `iteration_updated` |
| P19 結案 | `/iteration/closing-prd`、`/iteration/revisions`、`/testing/runs` | `PUT closing-prd`、`/iteration/reopen`、`/iteration/next`（`finish`） | `iteration_updated` |

## 3. 假資料和契約／真後端的差異

| # | 差異 | 影響 | 後端完成後要做什麼 |
|---|---|---|---|
| 1 | 上傳專案的 `preview_url`、`download_url` 是 `null`（契約 §3.4 放行條件完成前） | 已處理：P18 寫出「這一版還不能預覽」，假資料也改成 `null` | 開放預覽後確認 iframe 載得到 |
| 2 | 改版前後圖：後端會給 `/api` 同源的 PNG 網址（架構師 2026-12-25） | 可直接放進 `<img>` | 換真的後看一次 |
| 3 | `/flow` 的 `actions`、`blockers` 前端沒有讀；按鈕能不能按是從各文件狀態推的 | 後端擋下時，使用者按了才看到錯誤 | 可接受。若兩邊規則不一致再改用 `actions` |
| 4 | `/flow` 的 `history`（結案與重新打開的時間）沒有顯示 | 無功能影響 | 設計稿沒有這一塊，不做 |
| 5 | 前端只替一部分錯誤碼寫了自己的話（上傳、`version_conflict`、`run_active`、過期、結案、重新打開），其餘顯示後端的 `message` | `run_paused`、`prototype_not_ready`、`no_issues`、`not_editable`、`revision_running`、`trial_not_waiting`、`base_version_unavailable`、`budget_too_low` 走後端文字 | 逐一在畫面上看一次後端文字是否讀得懂、是否指出下一步 |
| 6 | `login_not_supported`：產生計畫時放在 `job.error.code`，確認或開始時回 409 | 前端顯示後端的 `message`，沒有專屬說明 | 用 `?_stub=login` 或真案例看畫面 |
| 7 | `409 run_active` 會附專案編號、名稱與執行編號（C3 提供） | 前端已做連結，讀 `project_id`、`run_id`、`project_title`（名稱已由架構師確認），缺了只顯示文字 | C3 接上後看真的值 |
| 8 | `run_progress` 最多每 2 秒一筆 | 已處理：只重讀那一輪，其他事件才全部重讀 | 長輪次實測一次 |
| 9 | 前端示範模式（MSW）沒有 `next`、`reopen`、`uploads`、`budget`、`impact` 的處理 | 只影響示範模式按這些按鈕；單元測試各自補 | 接真後端後不需要。若還要用示範模式展示再補 |
| 10 | 後端假資料只認 `base_version=1`、固定的 `run_demo-*` 編號 | 用假後端走不完多輪 | 後端換真的後，跑 `frontend/e2e/loops/` 的同一套情境對真後端 |
| 11 | 花費帳本路徑不跟著 `IDEA2POC_DB`（唯讀掛載時啟動印「額度帳本建立失敗」） | 測試環境的帳可能寫到原始碼目錄 | 後端確認 |

## 4. 換上真後端時的檢查順序

1. P12 → P13：上傳後人設與計畫從 `none` 走到 `confirmed`，產生中、失敗、因上限暫停各看一次。
2. P14：停止、暫停後調高上限、重新整理問題、斷線重連。
3. P15：網頁與手機各一輪；截圖、問題圈位置、模型名稱。
4. P16～P18：兩個方案、不能自動改、改版失敗、需要決定（0→1）、沒有變更。
5. P19：結案、重新打開、匯入專案不能重新打開。
