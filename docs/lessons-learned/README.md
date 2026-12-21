# 除錯經驗庫（Lessons Learned）

踩過的坑與處理方式。目的：下一個人（或 AI）遇到同樣症狀時，不必重新推導。每一份都是**親身遇過**的事，不是通則。

## 檔名規則

`<類別>-<序號>-<主題>.md`：類別小寫英文，序號兩位數（同類別內遞增），主題用英文單字加連字號。例：`security-01-export-idempotency-leak.md`。新增時只往後加號，不改既有編號（索引與其他文件會引用）。

## 類別

| 類別 | 範圍 |
| --- | --- |
| `security` | 權限、洩漏、憑證與 hook |
| `api` | 請求驗證、錯誤碼、端點行為 |
| `data` | 契約、版本、冪等、資料狀態 |
| `test` | 測試環境、測試資料庫、被跳過的測試 |
| `env` | 本機環境、路徑、編碼、容器 |
| `git` | 分支、worktree、提交流程 |
| `integration` | 整合、推送、跨 session 協作 |
| `ai` | 模型輸出、提示詞、本機模型環境（由 AI科學家維護） |

## 每份檔案的結構

症狀（看到什麼）→ 根因 → 怎麼修 → 學到什麼 → 給 AI 的處理步驟。

## 索引

| 檔案 | 症狀 | 一句話根因 | 日期 |
| --- | --- | --- | --- |
| [security-01](./security-01-export-idempotency-leak.md) | 非成員用同一把冪等鍵匯出，拿到別人的匯出紀錄 | 先查冪等、後驗成員，且鍵的作用域沒有操作者（H1） | 2026-12-21 |
| [security-02](./security-02-guard-secrets-false-positive.md) | commit 被 guard-secrets 擋下，內容只是測試字串 | 變數名 `secret` 命中樣式；改名而不繞過 hook | 2026-12-21 |
| [api-01](./api-01-reserved-field-names-500.md) | 建立物件時 body 帶 `project_id` 等鍵回 500 | 使用者欄位用 `**` 展開進函式，與參數同名（H2） | 2026-12-21 |
| [data-01](./data-01-decided-at-in-idempotency-hash.md) | 同鍵同內容重送回 409 `version_conflict` | `decided_at` 等系統時間被算進冪等內容比對 | 2026-12-21 |
| [data-02](./data-02-retraction-judgment-author.md) | 撤回被 Judgment 引用的證據失敗 | 狀態版本署名 `module:core`，違反「判定須由人」（54e40b3） | 2026-12-21 |
| [data-03](./data-03-stalled-running-run.md) | run 永遠 RUNNING，重送也只回同一個 | worker 中斷後無人重排，任務層冪等又回舊 run | 2026-12-21 |
| [test-01](./test-01-pg-tests-drop-database.md) | 跑 PG 測試後 `insightdock_test` 資料消失或互相踩 | fixture 每次 `DROP DATABASE … WITH (FORCE)`，要用獨立容器 | 2026-12-21 |
| [test-02](./test-02-test-database-url-missing-dbname.md) | pytest 幾乎全 skipped，沒有 failed | `TEST_DATABASE_URL` 沒帶資料庫名，整批 PG 測試被跳過 | 2026-12-21 |
| [env-01](./env-01-stage-py-written-to-main-repo.md) | 新檔出現在主 repo 根目錄，worktree 裡沒有 | `cd` 失敗後用相對路徑寫檔，工作目錄每次被重置 | 2026-12-21 |
| [env-02](./env-02-console-cp950-encoding.md) | 印中文或讀 `alembic.ini` 報編碼錯誤 | Windows 預設 cp950；用 `PYTHONIOENCODING=utf-8`／`python -X utf8` | 2026-12-21 |
| [integration-01](./integration-01-push-without-exit-code-check.md) | vitest 顯示 Failed Tests 2，推送仍繼續 | 指令鏈把 vitest 輸出接給 grep，結束碼被吞掉；測試本身是 T41 起的不穩定測試（第 5 次整合 8aebf22） | 2026-12-21 |
| [ai-01](./ai-01-thinking-model-empty-output.md) | PREC／DLVR 回傳空白，token 數剛好 4096 | qwen3-vl:8b 是 Thinking 版，思考 token 吃光上下文且關不掉 | 2026-12-21 |
| [ai-02](./ai-02-array-infinite-repeat.md) | DLVR 的 JSON 在第 457 行斷掉，`evidence_ids` 一直重複 `ev-12` | 陣列 schema 只限制值、沒限制數量（缺 `maxItems`） | 2026-12-21 |
| [ai-03](./ai-03-retracted-evidence-leak.md) | 草稿引用了已撤回的 `ev-15` | 提示詞的問題清單沒過濾撤回的證據 ID，模型照抄 | 2026-12-21 |
| [ai-04](./ai-04-citation-format-drift.md) | 內文引用寫成 `[ev-21]` 或 `[ev:1]` | 內文引用是自由文字，schema 管不到，小模型格式不穩 | 2026-12-21 |
| [ai-05](./ai-05-simplified-chinese-leak.md) | 輸出出現簡體「犹」，警告沒響 | Qwen 以簡體為主，簡體字清單是啟發式、漏收 | 2026-12-21 |
| [ai-06](./ai-06-small-model-fabricated-numbers.md) | 「樣本數僅 7 人」，檢查器卻全過 | 模型把受訪者代號 P1～P7 當人數；L10 只查數字有沒有出現在輸入 | 2026-12-21 |
| [ai-07](./ai-07-refusal-with-next-actions.md) | AI 管家拒絕時同時附上下一步 | schema 表達不了「拒絕時下一步必須為空」的跨欄位規則 | 2026-12-21 |
| [ai-08](./ai-08-ollama-models-env-not-picked-up.md) | 設了 `OLLAMA_MODELS`，伺服器仍用 C 槽 | 安裝程式啟動的伺服器沿用安裝當下的環境，沒讀到新變數 | 2026-12-21 |
| [ai-09](./ai-09-wmi-vram-4gb-cap.md) | WMI 回報 RX 5700 XT 只有 4 GB VRAM | `AdapterRAM` 是 32 位元欄位，上限約 4 GB | 2026-12-21 |
| [ai-10](./ai-10-8-char-match-misses-paraphrase.md) | 連續 8 字比對抓不到模型改寫過的外洩內容 | N=8 太長；實測改 6 字，主要手段改為「結構上不放」 | 2026-12-21 |

> `ai-*` 十份由 AI科學家在 T90（分支 `docs/lessons-learned-ai`）撰寫，檔名與症狀、根因取自他提供的清單；整合前連結會暫時失效，整合後才指到檔案。

## 怎麼新增

1. 先查索引，確認不是已有的坑。
2. 取同類別下一個序號，照五段結構寫；根因要寫到「改哪個檔、哪個函式」的程度，並附 commit 或測試路徑。
3. 在上表加一列（症狀、一句話根因、日期）。
4. 不寫還沒查證的推測；不確定的地方明說「待確認」。
