# routers：API 路由（前端呼叫的入口）

這個資料夾定義後端對外提供的所有 API：**前端打哪個網址、用哪個 HTTP 方法、誰有權限、收到什麼、回傳什麼**。

router 本身只做「接收請求 → 檢查權限與參數 → 呼叫對應的模組 → 回傳結果」，真正的處理邏輯放在其他地方：

```text
前端
 ↓ HTTP 請求
app/routers/（這裡：檢查權限、參數，轉交給下面的模組）
 ↓
app/pipeline/（轉錄、遮蔽、分析、漏問檢核）
app/agents/（三個模型、#0 調度 Agent）
app/store.py、app/agents/store.py（資料存取，目前存在記憶體）
```

四個 router 都在 `app/main.py` 註冊，網址前面統一加 `/api`。`/health`（系統狀態）不在這裡，寫在 `app/main.py`。

---

## 每個檔案在做什麼

| 檔案 | 分類標籤 | 做什麼 |
|---|---|---|
| `interviews.py` | 訪談 | 訪談主流程：建立訪談、上傳錄影、查處理進度、看逐字稿、確認 AI 分析結果、客戶報告、漏問檢核 |
| `privacy.py` | 隱私 | 個資遮蔽（單獨測試用）、執行資料保存期限（刪除到期資料） |
| `ai_models.py` | AI 模型 | 三個模型（模擬受訪者、AI 訪談主持、報告草稿） |
| `orchestrator.py` | #0 調度 Agent | #0 調度 Agent 的研究任務；只依賴 #0 自己的套件，和三個模型互不影響 |
| `__init__.py` | — | 空檔案，讓 Python 把這個資料夾當成套件 |

---

## 角色與權限

每支 API 都會檢查呼叫者的角色（`app/auth.py`），角色不符會被拒絕：

| 角色 | 是誰 | 能看什麼 |
|---|---|---|
| `researcher` | 研究員 | 全部，包含原文逐字稿；只有研究員能確認 AI 結果、核准報告 |
| `team` | 團隊成員 | 遮蔽後的逐字稿與分析結果，不能確認或核准 |
| `client` | 客戶／決策者 | 只能看客戶報告（只有研究員確認過的結論，引用一律遮蔽） |

開發時（`AUTH_DISABLED=true`）不用登入，用 header `X-Dev-Role: researcher` 切換角色；正式版改用 Supabase 登入的 JWT。

---

## API 一覽

### `interviews.py`：訪談主流程

| 方法 | 路徑 | 誰可以用 | 做什麼 |
|---|---|---|---|
| POST | `/api/interviews` | 研究員 | 建立一場訪談（正式版可由前端直接寫 Supabase，這支主要給測試與示範） |
| GET | `/api/interviews/{interview_id}` | 研究員、團隊 | 查看訪談資料 |
| POST | `/api/interviews/{interview_id}/recording` | 研究員 | 上傳錄影檔（mp4、webm、mov、m4a、mp3、wav），立刻回傳工作編號，轉錄與分析在背景進行（回 202） |
| GET | `/api/jobs/{job_id}` | 研究員、團隊 | 查背景處理進度，前端每幾秒問一次 |
| GET | `/api/interviews/{interview_id}/transcript` | 研究員、團隊 | 逐字稿：研究員看原文和個資位置，團隊只看遮蔽後的文字 |
| GET | `/api/interviews/{interview_id}/findings` | 研究員、團隊 | AI 分析結果（含待確認的），每條都能連回逐字稿出處 |
| PATCH | `/api/findings/{finding_id}` | 研究員 | 研究員採納（accept）、修改（edit）或駁回（reject）一條 AI 結果；確認後才會進報告 |
| GET | `/api/interviews/{interview_id}/report` | 所有登入角色 | 客戶報告：只放研究員確認過的結論，引用一律遮蔽；有核准的報告草稿就優先顯示，但如果草稿引用的結論後來被撤回，會退回只顯示確認過的結論 |
| POST | `/api/interviews/{interview_id}/coverage-check` | 研究員、團隊 | 漏問檢核：列出訪談大綱裡還沒問到的題目。訪談中傳入即時逐字稿，訪談後不傳、改用處理好的逐字稿 |

### `privacy.py`：隱私

| 方法 | 路徑 | 誰可以用 | 做什麼 |
|---|---|---|---|
| POST | `/api/redact` | 研究員 | 把一段文字的個資遮蔽，回傳遮蔽後文字和個資位置；用來算遮蔽召回率或讓受測者預覽 |
| POST | `/api/admin/retention/run` | 研究員 | 刪除超過保存期限的訪談錄影、逐字稿、分析結果和報告草稿；正式版改成每天自動排程執行 |

### `ai_models.py`：三個模型

| 方法 | 路徑 | 誰可以用 | 做什麼 |
|---|---|---|---|
| POST | `/api/model-sessions` | 研究員、團隊 | 開一個模型對話：模擬受訪者（需要角色描述 persona）或 AI 訪談主持（需要訪談大綱 outline）（回 201） |
| GET | `/api/model-sessions/{session_id}` | 建立者本人 | 查看對話與所有訊息 |
| POST | `/api/model-sessions/{session_id}/turns` | 建立者本人 | 送出一句話、取得模型回覆；輸入會先遮蔽個資，只儲存遮蔽後的內容 |
| POST | `/api/model-sessions/{session_id}/close` | 建立者本人 | 結束對話，之後只能讀、不能再送新訊息 |
| POST | `/api/interviews/{interview_id}/report-drafts` | 研究員 | 用研究員確認過的結論產生報告草稿（回 201） |
| GET | `/api/report-drafts/{report_id}` | 建立草稿的研究員 | 查看報告草稿 |
| PATCH | `/api/report-drafts/{report_id}` | 建立草稿的研究員 | 審核草稿：修改（edit，產生新版本）、核准（approve）或退回（reject） |

### `orchestrator.py`：#0 調度 Agent（研究任務）

全部只有研究員能用。實際邏輯在 `app/agents/agent_00_orchestrator/`，這裡只負責轉交和把錯誤轉成 HTTP 狀態碼。

| 方法 | 路徑 | 做什麼 |
|---|---|---|
| POST | `/api/research-runs` | 開案並派工（回 201）：0→1 會跑到專家問卷暫停；從既有產品開案會跑到真人易用性測試暫停 |
| GET | `/api/research-runs/{run_id}` | 查看進度、目前步驟、等待中的把關點、失敗原因、用量與預算 |
| POST | `/api/research-runs/{run_id}/questionnaire` | 真人把關點：回覆專家問卷 |
| POST | `/api/research-runs/{run_id}/roadmap-decision` | 真人把關點：決定 roadmap 推進／轉向／補證／停止 |
| POST | `/api/research-runs/{run_id}/usability-test` | 回填真人易用性測試結果 |
| POST | `/api/research-runs/{run_id}/plan-selection` | 真人把關點：選定改版方案 |
| POST | `/api/research-runs/{run_id}/adoption-decision` | 真人把關點：複測後決定採用／退回改版／不採用 |
| POST | `/api/research-runs/{run_id}/outcome` | 上線後登錄成效與回饋 |
| POST | `/api/research-runs/{run_id}/retry` | 從失敗的步驟重跑 |
| POST | `/api/research-runs/{run_id}/manual-result` | 研究員人工補上失敗那一步的結果，流程接著跑 |
| PUT | `/api/research-runs/{run_id}/budget` | 調整專案預算 |

#0 的錯誤對應：找不到任務 → 404、目前狀態不允許這個動作 → 409、送出內容和流程對不上 → 422。

---

## 依賴關係

| 檔案 | 依賴 |
|---|---|
| `interviews.py` | `app/auth.py`、`app/config.py`、`app/schemas.py`、`app/store.py`、`app/pipeline/coverage.py`、`app/pipeline/runner.py`、`app/agents/store.py` |
| `privacy.py` | `app/auth.py`、`app/config.py`、`app/schemas.py`、`app/store.py`、`app/pipeline/redact.py`、`app/agents/store.py` |
| `ai_models.py` | `app/auth.py`、`app/schemas.py`、`app/store.py`、`app/pipeline/redact.py`、`app/agents/`（`engines.py`、`schemas.py`、`store.py`） |
| `orchestrator.py` | `app/auth.py`、`app/schemas.py`、`app/agents/agent_00_orchestrator/` |

四個檔案彼此不互相 import，也沒有被其他程式 import，只有 `app/main.py` 會註冊它們。

---

## 要注意的地方

- **改 API 等於改和前端的約定。** 新增、刪除或改名路徑，或改了 Request／Response 的欄位，`tests/test_openapi.py` 會失敗提醒。確認是刻意的變動後，執行 `python course_utils/export_openapi.py` 重新匯出 `docs/openapi.json` 並通知前端（見 `course_utils/README.md`）。
- **資料目前存在記憶體**，後端重啟就會消失；正式版改存 Supabase（資料表由資料庫組員負責）。
- **目前先不串接大語言模型**，模型相關的 API 都會回傳規則版或示範資料（見 `llm/README.md`）。
- 新增 API 時請照現有慣例：每支都用 `require_roles(...)` 指定可用的角色；使用者輸入的文字先遮蔽個資再儲存或送出；找不到資料回 404，狀態不允許回 409。
