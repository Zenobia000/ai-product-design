# 部署與展示機設定 - InsightDock（demo）

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿（文件規劃期）
>
> 範圍：**怎麼裝、怎麼設定、怎麼重設與回滾**。展示當天的操作步驟（開場、示範路徑、出狀況時怎麼辦）在 [`docs/demo/runbook.md`](./demo/runbook.md)（AI科學家 T77），本文不重複。
> 依據：[ADR-009 demo 技術棧](./04_adr/ADR-009-demo-tech-stack.md)、[08 專案結構](./08_project_structure_guide.md)、`docker-compose.yml`、`configs/`、`.env.example`、[本機模型實測](./ai/local-model-recommendation.md)。範本：`VibeCoding_Workflow_Templates/14_deployment_and_operations_guide.md`，只取部署架構、檢查清單、回滾；CI/CD、監控告警在 demo 不做。
> 語域：L3。環境變數與指令以程式與設定檔為準，本文若與它們不一致，以它們為準並回報修正。

---

## 1. 部署形態

單台展示機、`docker compose` 一次起全部服務；地端模型（Ollama）裝在展示機本機，不放容器。不上雲（ADR-009 §2.9）。

| 服務 | 來源 | 作用 | 對外埠 |
| :--- | :--- | :--- | :--- |
| `db` | `postgres:16` | 資料庫；資料存在 volume `pgdata`，重啟不會掉（NFR-02） | 5432 |
| `migrate` | `backend/Dockerfile` | 一次性：`alembic upgrade head` 建資料表，成功後才起 api、worker | — |
| `api` | `backend/Dockerfile` | FastAPI；**每次啟動會自動載入種子（冪等）** | 8000 |
| `worker` | `backend/Dockerfile` | 單一 Worker：輪詢任務表，執行預檢、地端分析等長任務 | — |
| `web` | `node:20` | 前端開發伺服器（Vite） | 5173 |
| Ollama（本機，非容器） | 展示機安裝 | 地端模型；容器以 `host.docker.internal:11434` 連線 | 11434 |

## 2. 展示機需求

展示機**尚未定案**。下表以目前開發機的實測為參考（T45），換機器時照 `evals/README.md` §3 重跑實測。

| 項目 | 參考值（實測機器） | 最低要求（推估，待確認） |
| :--- | :--- | :--- |
| GPU | AMD RX 5700 XT 8 GB，Ollama 以 Vulkan 執行，模型 100% 跑在 GPU | 8 GB VRAM，Ollama 支援的 GPU；12B 模型放不下 8 GB |
| 記憶體 | 32 GB | 16 GB 以上（Docker＋PostgreSQL＋瀏覽器＋模型） |
| 磁碟 | 模型放 D 槽（`OLLAMA_MODELS` 指向 D 槽） | 模型約 6 GB＋映像與資料庫數 GB；建議模型放系統碟以外 |
| 作業系統 | Windows 11 | 能跑 Docker Desktop 與 Ollama 的 Windows／macOS／Linux |
| 效能參考 | PREC＋DIRC＋DLVR 一輪約 31 秒；AI 管家暖機後最長 19 秒、冷啟動多 30～40 秒 | — |

## 3. 安裝順序（第一次）

1. **Docker Desktop**：安裝後確認 `docker compose version` 可執行（Windows 需 WSL2）。
2. **Node.js**：本機開發前端用（容器版 `web` 不需要本機 Node）。開發機為 v26；`web` 服務用 `node:20` 映像。
3. **Ollama**：安裝後先設定環境變數 `OLLAMA_MODELS`（模型存放目錄，例如 D 槽某資料夾），再重新啟動 Ollama，讓模型下載到該處。
4. **下載模型**：`ollama pull qwen3-vl:8b-instruct`。
   - 必須是 **`8b-instruct`**。預設標籤 `qwen3-vl:8b` 是 Thinking 版，思考 token 會吃光 4096 context，PREC／DLVR 回空白，不要用（`docs/ai/local-model-recommendation.md`）。
   - 確認：`ollama list` 看得到；`ollama run qwen3-vl:8b-instruct "你好"` 有回應。
5. **取得程式碼**：clone repo，切到展示用的分支或標籤（見 §7）。
6. **建立 `.env`**：複製 `.env.example` 為 `.env`，依 §4 填值。`.env` 不提交。
7. **啟動**：在 repo 根目錄 `docker compose up -d --build`；等 `docker compose ps` 顯示 api 為 healthy。
8. **確認**：
   - `http://localhost:8000/docs` 看得到 API；`http://localhost:8000/demo/accounts` 回帳號清單。
   - `http://localhost:5173` 看得到前端，頁首可切換帳號。
   - 種子已載入：前端專案清單看得到 demo 專案。

## 4. 環境變數

以 `.env.example` 與程式（`backend/src/insightdock/settings.py`、`docker-compose.yml`）為準；下表為對照說明。

| 變數 | 設在哪 | 用途 | demo 值／預設 |
| :--- | :--- | :--- | :--- |
| `POSTGRES_PASSWORD` | `.env` | 資料庫密碼；compose 未設定會直接報錯 | 自訂，不提交 |
| `DATABASE_URL` | compose 自動組 | api、worker、migrate 連線；**沒設定時後端改用記憶體版**（資料不保存） | compose 內為 `postgresql://insightdock:<密碼>@db:5432/insightdock` |
| `INSIGHTDOCK_MODEL_CLIENT` | `.env` 或 compose | 模型客戶端：`fake`＝固定回應替身；`litellm`＝經 LiteLLM 呼叫本機 Ollama | 設定檔預設 `fake`；**展示真模型時設 `litellm`** |
| `OLLAMA_BASE_URL` | compose | 容器連本機 Ollama | `http://host.docker.internal:11434` |
| `OLLAMA_MODELS` | 展示機系統環境變數（給 Ollama，不給本專案） | 模型存放目錄 | 例：D 槽資料夾 |
| `INSIGHTDOCK_STALL_SECONDS` | `.env` 或 compose | 卡在 RUNNING 的 run 多久沒更新就重新排入（ADR-006 demo 恢復規則） | 300（5 分鐘，待確認） |
| `INSIGHTDOCK_CONFIGS` | 選填 | 設定檔目錄 | repo 的 `configs/` |
| `INSIGHTDOCK_SEED` | 選填 | 種子目錄 | `backend/seed` |
| `TEST_DATABASE_URL` | 只在跑測試時 | PostgreSQL 契約測試連線（指向伺服器即可，測試自建 `insightdock_test`） | 不設定時跳過 PG 測試 |

設定檔（`configs/`）：

| 檔案 | 內容 | 展示前要確認 |
| :--- | :--- | :--- |
| `model-routing.yaml` | 路由（demo 全部走地端）、預算上限（未定，null）、模型名稱與逾時 | `model` 為 `ollama_chat/qwen3-vl:8b-instruct`；sensitive／unknown 設成 external 時應用會拒絕啟動 |
| `demo-accounts.yaml` | demo 帳號與專案成員（切換帳號，不做登入） | 帳號與種子專案對得上 |
| `browser-allowlist.yaml` | AI 預檢可連線的網域 | 只含 demo 種子原型 |

## 5. 資料庫遷移與種子

- **遷移**：`migrate` 服務在每次 `docker compose up` 時執行 `alembic upgrade head`；已是最新就什麼都不做。
- **種子**：`api` 啟動時自動載入（冪等，重複載入不會多建）。只想重載種子：`docker compose exec api python scripts/load_seed.py`，會列出各帳號看得到的專案。
- 種子內容是虛構、去識別化資料（`backend/seed/`），真人證據與判定刻意不預建，留給現場示範。

## 6. 備份與重設

| 情境 | 指令 | 結果 |
| :--- | :--- | :--- |
| 示範前備份 | `docker compose exec db pg_dump -U insightdock insightdock > backup-<日期>.sql` | 存下目前所有資料 |
| 從備份還原 | `docker compose exec -T db psql -U insightdock insightdock < backup-<日期>.sql`（先清空，見下一列） | 回到備份當時 |
| **重設回乾淨種子** | `docker compose down -v` 然後 `docker compose up -d` | **刪除所有資料**（含現場示範新增的證據、判定、決策），重建資料表並重新載入種子 |
| 只重啟服務 | `docker compose restart api worker` | 資料保留；用來示範「服務重啟後紀錄可查」 |

> `down -v` 會刪除 volume，不可逆。展示當天要重設前，先確定不需要保留現場資料（或先備份）。何時重設、怎麼現場示範，見 runbook。

## 7. 版本與回滾

- 展示用的版本以 **git 標籤** 固定（例如 `demo-<日期>`），標籤打在已驗證的整合版 commit；不要在展示機上直接跑開發分支。
- **升級**：`git fetch` → `git checkout <新標籤>` → `docker compose up -d --build`（遷移會自動跑）。
- **回滾**：`git checkout <前一個標籤>` → `docker compose up -d --build`。若新版本的遷移改過資料表、舊版本無法讀，改用「重設回乾淨種子」（§6），或還原該版本對應的備份。demo 目前只有 `0001` 一版遷移，回滾不涉及資料表降級。
- 模型版本：`configs/model-routing.yaml` 的 `model` 標籤即版本；換模型前先照 `evals/README.md` 重跑實測。

## 8. 部署檢查清單（展示前一天）

- [ ] `ollama list` 有 `qwen3-vl:8b-instruct`，模型在 GPU 上跑（Ollama 日誌或工作管理員確認）
- [ ] `.env` 已設 `POSTGRES_PASSWORD`；要用真模型時 `INSIGHTDOCK_MODEL_CLIENT=litellm`
- [ ] `docker compose up -d --build` 後 `docker compose ps` 全部 healthy／已完成
- [ ] 前端可開、可切換帳號、看得到種子專案
- [ ] 跑一次 AI 預檢與 AI 管家，確認走地端、有回應（第一次是冷啟動，會多 30～40 秒）
- [ ] 關掉 Ollama 再試一次，確認畫面顯示「地端不可用」且沒有改走外部
- [ ] 做好備份（§6），並確認重設指令可用
- [ ] 版本已打標籤，記下 commit

## 9. demo 簡化與真案對照

demo 證明的是業務行為，不是正式版基礎設施（ADR-009 §4）。真案部署時要換回：

| 面向 | demo（本文） | 真案（對應 ADR，皆仍為提議中） |
| :--- | :--- | :--- |
| 資料庫與帳號 | 本機 PostgreSQL＋種子帳號、切換帳號 | Supabase（Auth、PostgreSQL、RLS），資料所在地待確認（ADR-005） |
| 任務佇列 | 資料庫任務表＋單一 Worker，啟動時重新排入卡住的 run | Redis＋Celery（ADR-006） |
| 流程編排 | 應用層狀態機（run 狀態存資料庫） | LangGraph＋checkpointer（ADR-002） |
| AI 預檢原型操作 | Playwright 在 Worker 內、網域白名單 | 容器沙箱、任務結束即銷毀（ADR-007） |
| 模型 | 展示機本機 Ollama，單一地端路由 | 客戶核准的地端環境＋LiteLLM 閘道，依資料分級路由（ADR-003、Q-004） |
| 影音 | 不處理，只匯入文字逐字稿 | 地端轉錄與遮蔽管線（ADR-008） |
| 受限制內容 | 結構上不寫入紀錄＋測試時 8 字比對 | 加上日誌遮蔽與抽樣稽核（ADR-008） |
| 部署 | 單機 `docker compose`、手動檢查清單 | CI/CD、監控告警、正式回滾流程（待設計） |
| 前端 | Vite 開發伺服器 | 建置後的靜態檔＋反向代理（待設計） |

## 10. 待確認

| 項目 | 說明 |
| :--- | :--- |
| 展示機規格 | 尚未定案；§2 最低要求為推估 |
| `INSIGHTDOCK_STALL_SECONDS` | 300 秒為暫定（ADR-006） |
| 預算上限 | `per_project_cost` 未定（Q-005） |
| `web` 服務的 Node 版本 | 映像為 `node:20`，開發機為 v26；前端相容性未驗證 |
| runbook 路徑 | `docs/demo/runbook.md` 由 AI科學家 T77 建立，本文連結以其實際路徑為準 |
