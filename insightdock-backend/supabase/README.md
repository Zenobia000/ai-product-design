# supabase：資料庫設計草稿

這個資料夾放的是 InsightDock 2.0 在 Supabase 上的**資料表與權限（RLS）草稿**，給負責資料庫的組員接手用。
後端在啟動或測試時**不會讀這些檔案**，所以刪掉不會報錯，但正式串接 Supabase 時要靠它們建表，**請不要刪除**。

目前後端的資料都存在記憶體裡（`app/store.py`、`app/agents/store.py`），重開伺服器就會消失。
這裡的 SQL 是之後換成 Supabase 時的設計，**還沒正式套用到任何 Supabase 專案**，欄位和權限都歡迎依 1.0 現有的資料表調整。

---

## 檔案

| 檔案 | 內容 | 對應後端程式 |
|---|---|---|
| `schema.sql` | 主流程的資料表：專案成員與角色、訪談、逐字稿段落、AI 分析結果、處理進度；角色權限（RLS）、Realtime、保存期限 | `app/store.py`（`MemoryStore`） |
| `three_models.sql` | 三個模型用的資料表：模型對話、對話訊息、報告草稿；索引與 RLS | `app/agents/store.py`（`ModelWorkflowStore`） |

**執行順序：先 `schema.sql`，再 `three_models.sql`。** `three_models.sql` 會用到 `schema.sql` 建立的 `interviews` 資料表和 `my_role()` 函式，順序反了會失敗。

---

## 怎麼用

1. 打開 Supabase 專案的 **SQL Editor**。
2. 貼上 `schema.sql` 全部內容執行，再貼上 `three_models.sql` 執行。
3. 在 `insightdock-backend` 資料夾把 `.env.example` 複製成 `.env`，填入 Supabase 專案的設定（**不要上傳 GitHub**）：

| 環境變數 | 在 Supabase 哪裡找（介面位置可能隨版本調整） | 用途 |
|---|---|---|
| `SUPABASE_URL` | Project Settings → API → Project URL | 後端連線位址 |
| `SUPABASE_SERVICE_KEY` | Project Settings → API（或 API Keys）→ `service_role`／secret key | 後端寫入用，**權限最高、不受 RLS 限制，只能放在後端，絕對不能給前端** |
| `SUPABASE_JWT_SECRET` | Project Settings → API（或 JWT Keys）→ JWT Secret | 後端驗證前端送來的登入 token（`app/auth.py`） |

要關掉開發模式、改用真正的登入時，再把 `AUTH_DISABLED` 改成 `false`。

> 注意：這兩個檔案只能完整執行一次。`create table` 有 `if not exists`，但 `create policy` 和 `alter publication` 重跑會出現「already exists」錯誤；要重建時先刪掉舊的 policy，或只執行還沒跑過的部分。

---

## 資料表一覽

### `schema.sql`

| 資料表 | 存什麼 | 重點 |
|---|---|---|
| `project_members` | 誰在哪個專案、是什麼角色 | 角色只有 `researcher`（研究員）、`team`（團隊）、`client`（客戶）；同一個人在不同專案可以是不同角色 |
| `interviews` | 一場訪談：標題、訪談大綱、受測者姓名、錄影檔在 Storage 的路徑、狀態 | `expires_at` 預設 90 天後，到期整場訪談連同逐字稿、分析結果一起刪除 |
| `segments` | 逐字稿的每一段：時間、說話者、原文、遮蔽後文字、個資位置 | `text_raw` 原文只有研究員能看，團隊只能看 `text_redacted` |
| `findings` | AI 分析結果（摘要、話題），每條都連回逐字稿段落 | 狀態 `pending` → 研究員 `accepted`／`edited`／`rejected`；客戶只看得到確認過的 |
| `jobs` | 上傳錄影後的背景處理進度 | 開了 Realtime，前端可以即時收到狀態變化，不用一直輪詢 |

### `three_models.sql`

| 資料表 | 存什麼 | 重點 |
|---|---|---|
| `ai_model_sessions` | 模擬受訪者／AI 訪談主持的一次對話 | 只有建立者本人看得到；客戶完全看不到 |
| `ai_model_messages` | 對話裡的每一則訊息 | 只存遮蔽過個資的文字，`generator` 記錄是模型（`llm`）還是規則版（`rule`）產生 |
| `report_drafts` | AI 產生的報告草稿與審核狀態 | 每段都記錄引用了哪些逐字稿和分析結果；只有研究員能建立、審核 |

---

## 權限設計（RLS）

權限分**兩道防線**：

1. **後端**：每支 API 用 `require_roles(...)` 檢查角色（`app/auth.py`）。
2. **資料庫**：RLS 依 `project_members` 的角色決定每個人能讀哪些列，`my_role(project_id)` 函式負責查角色。

後端用 `service_role` key 寫入資料，不受 RLS 限制；RLS 主要是擋「前端直接連 Supabase 讀資料」的情況。

RLS 只能擋**整列**，擋不了某個欄位，所以團隊角色如果直接讀 `segments`，還是讀得到 `text_raw`。`schema.sql` 裡寫了兩種解法，需要組內決定：

- **做法一**：團隊與客戶一律透過後端 API 讀逐字稿，後端依角色決定給哪個欄位（目前後端就是這樣做）。
- **做法二**：另外建一個只有 `text_redacted` 的 view 給團隊讀。

---

## 接手前要先確認的地方

這份草稿和目前後端的程式有幾處**還對不上**，換成 Supabase 前需要先決定怎麼處理：

| 問題 | 草稿 | 目前後端 | 需要決定 |
|---|---|---|---|
| 訪談 ID 格式 | `interviews.id` 是 `uuid` | `new_id("iv")` 產生 `iv_` 開頭的字串（`app/store.py`） | 改成 uuid，或把欄位改成 `text` |
| 專案 | `interviews.project_id` 必填，但沒有 `projects` 資料表 | 後端的訪談沒有 `project_id` 欄位 | 要不要建 `projects` 表、前端從哪裡帶 `project_id` |
| 角色來源 | 每個專案各自的角色（`project_members`） | 登入 token 裡全域的 `app_metadata.role`（`app/auth.py`） | 統一成其中一種，否則前後端權限可能不一致 |
| #0 調度 Agent 的研究任務 | 沒有對應的資料表 | 存在記憶體（LangGraph 的 `InMemorySaver`） | 之後要和 #0 負責人討論要不要存進資料庫 |
| 錄影檔 | 只存路徑 `recording_path` | 存在本機 `storage/` 資料夾 | 建 Supabase Storage bucket 與存取權限 |
| 保存期限排程 | `pg_cron` 那行預設註解掉，且只刪資料表、不刪 Storage 的錄影檔 | `POST /api/admin/retention/run` 手動觸發 | 啟用 `pg_cron` 或改用 Edge Function；錄影檔要另外刪 |

---

## 換成 Supabase 的做法

後端的資料存取都集中在兩個檔案，router 只呼叫它們的方法：

- `app/store.py` 的 `MemoryStore`：訪談、逐字稿、分析結果、處理進度
- `app/agents/store.py` 的 `ModelWorkflowStore`：模型對話、報告草稿

建議另外寫 `SupabaseStore`、`SupabaseModelWorkflowStore`，**方法名稱和回傳格式維持不變**，這樣 router 和其他組員的程式都不用改。
寫完後跑一次 `pytest`（見 `tests/README.md`），全部通過再換上。
