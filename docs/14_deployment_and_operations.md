# 部署與展示機設定 - InsightDock（demo）

> **版本:** v0.2 | **更新:** 2026-12-21 | **狀態:** 草稿（文件規劃期）
>
> **v0.2（T101）**：依 ADR-002／006（LangGraph、Celery＋Redis 已接受）、ADR-009 §6～7（雲端路由、編排與佇列不再簡化）、ADR-012（原型靜態服務）、ADR-013（地端 ASR）與使用者確認的展示機（RTX 5060 Ti 16GB）改寫 §1、§2、§4、§8～10。**標「規劃」的服務與變數程式尚未實作**（文件規劃期），實作後以 `docker-compose.yml`、`.env.example` 為準。
>
> 範圍：**怎麼裝、怎麼設定、怎麼重設與回滾**。展示當天的操作步驟（開場、示範路徑、出狀況時怎麼辦）在 [`docs/demo/runbook.md`](./demo/runbook.md)（AI科學家 T77），本文不重複。
> 依據：[ADR-009 demo 技術棧](./04_adr/ADR-009-demo-tech-stack.md)、[08 專案結構](./08_project_structure_guide.md)、`docker-compose.yml`、`configs/`、`.env.example`、[本機模型實測](./ai/local-model-recommendation.md)。範本：`VibeCoding_Workflow_Templates/14_deployment_and_operations_guide.md`，只取部署架構、檢查清單、回滾；CI/CD、監控告警在 demo 不做。
> 語域：L3。環境變數與指令以程式與設定檔為準，本文若與它們不一致，以它們為準並回報修正。

---

## 1. 部署形態

單台展示機、`docker compose` 一次起全部服務；地端模型（Ollama）裝在展示機本機，不放容器。不上雲端部署（ADR-009 §2.9）；非機敏資料的模型呼叫會連到 Anthropic（D-006，ADR-009 §6）。

| 服務 | 來源 | 作用 | 對外埠 | 狀態 |
| :--- | :--- | :--- | :--- | :--- |
| `db` | `postgres:16` | 資料庫；研究物件、`Run`、LangGraph checkpoint（獨立 schema `orchestration`，ADR-002 §6）都在這裡；volume `pgdata` | 5432 | 現有 |
| `redis` | `redis:7` | Celery 佇列；開 AOF（`--appendonly yes --appendfsync everysec`），資料目錄掛 volume `redisdata`（ADR-006 §6.4） | 不對外 | 規劃 |
| `migrate` | `backend/Dockerfile` | 一次性：`alembic upgrade head`（含 checkpoint schema），成功後才起其他後端服務 | — | 現有 |
| `api` | `backend/Dockerfile` | FastAPI；啟動時載入種子（冪等）；即時訪談 WebSocket 也在這裡 | 8000 | 現有 |
| `worker-gpu` | `backend/Dockerfile` | Celery Worker，消費 `local_gpu` 佇列，同時 1 件（假設）；地端模型任務與批次轉錄 | — | 規劃（取代 `worker`） |
| `worker-cloud` | `backend/Dockerfile` | Celery Worker，消費 `cloud` 佇列，同時 4 件（假設） | — | 規劃 |
| `beat` | `backend/Dockerfile` | Celery beat：每 15 秒心跳掃描、checkpoint 清理（ADR-006 §6.2、ADR-002 §6） | — | 規劃 |
| `web` | `node:20` | 前端（Vite） | 5173 | 現有 |
| `prototype` | 靜態檔伺服器（如 `nginx`） | 自動產生的原型，**獨立來源**；帶 CSP、禁止對外連線（ADR-012） | 8100（假設） | 規劃 |
| `asr` | 地端 ASR 映像（**推薦** Breeze-ASR-25＋faster-whisper，備案 Whisper large-v3-turbo；`docs/ai/local-asr-selection.md`，待 S0～S8 驗證） | 常駐串流語音辨識，開機預留固定 VRAM；**只接內部網路 `asr_internal`（`internal: true`），對外連線 0**；模型檔事先放 volume `asrmodels`，執行時不下載，關遙測（ADR-013） | 不對外 | 規劃 |
| Ollama（本機，非容器） | 展示機安裝 | 地端模型；容器以 `host.docker.internal:11434` 連線 | 11434 | 現有 |

- 網路：`api`、`worker-gpu` 同時接預設網路與 `asr_internal`；`asr` 只接 `asr_internal`。`worker-cloud` 才需要對外連到 Anthropic。
- GPU：`asr` 以 compose `deploy.resources.reservations.devices`（NVIDIA）取用 GPU，需 NVIDIA Container Toolkit（Windows 為 Docker Desktop＋WSL2 GPU 支援）。Ollama 在主機上直接用 CUDA。

## 2. 展示機需求

**展示機已確認**（使用者 2026-12-21）：NVIDIA **RTX 5060 Ti 16GB**（CUDA），兼作錄影機（錄製 F11、F12 的備援素材）。下表的效能數字仍來自開發機（T45），換到展示機後照 `evals/README.md` §3 重跑實測。

| 項目 | 展示機 | 開發機（參考，T45 實測） | 待實測 |
| :--- | :--- | :--- | :--- |
| GPU | RTX 5060 Ti 16GB，CUDA | AMD RX 5700 XT 8GB，Ollama 以 Vulkan 執行 | ASR 預留 VRAM＋8B 模型能否同時常駐；`local_gpu` 同時數量（先取 1） |
| 記憶體 | 待確認 | 32 GB | 建議 32 GB（Docker、PostgreSQL、Redis、瀏覽器、ASR、模型） |
| 磁碟 | 待確認 | 模型放 D 槽 | 8B 模型約 6 GB＋ASR 模型（選型後定）＋映像與資料庫 |
| 作業系統 | 待確認 | Windows 11 | Windows 需 WSL2 與 GPU 直通給容器（`asr` 用） |
| 效能參考 | 待實測 | PREC＋DIRC＋DLVR 一輪約 31 秒；AI 管家暖機後最長 19 秒、冷啟動多 30～40 秒 | ASR 字錯率與延遲只記錄（ADR-013） |

## 3. 安裝順序（第一次）

1. **Docker Desktop**：安裝後確認 `docker compose version` 可執行（Windows 需 WSL2）。
2. **Node.js**：本機開發前端用（容器版 `web` 不需要本機 Node）。開發機為 v26；`web` 服務用 `node:20` 映像。
3. **Ollama**：安裝後先設定環境變數 `OLLAMA_MODELS`（模型存放目錄，例如 D 槽某資料夾），再重新啟動 Ollama，讓模型下載到該處。
4. **下載模型**：`ollama pull qwen3-vl:8b-instruct`。
   - 必須是 **`8b-instruct`**。預設標籤 `qwen3-vl:8b` 是 Thinking 版，思考 token 會吃光 4096 context，PREC／DLVR 回空白，不要用（`docs/ai/local-model-recommendation.md`）。
   - 確認：`ollama list` 看得到；`ollama run qwen3-vl:8b-instruct "你好"` 有回應。
5. **取得程式碼**：clone repo，切到展示用的分支或標籤（見 §7）。
6. **建立 `.env`**：複製 `.env.example` 為 `.env`，依 §4 填值（含 `ANTHROPIC_API_KEY`）。`.env` 不提交。
6a. **ASR 模型（規劃）**：依 ASR 選型（T105d）把模型檔事先放進 `asrmodels` volume；`asr` 容器沒有對外網路，不能在執行時下載。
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
| ~~`INSIGHTDOCK_STALL_SECONDS`~~ | — | **廢止**：300 秒規則由心跳取代（ADR-006 §6.2） | — |
| `ANTHROPIC_API_KEY` | `.env`（規劃） | Claude 雲端路由的金鑰（LiteLLM 讀此標準變數名）；只給 `api`、`worker-cloud`；**不進 repo、不進記錄檔與 ModelCallRecord** | 自填，不提交 |
| `REDIS_URL` | compose（規劃） | Celery broker | `redis://redis:6379/0` |
| `INSIGHTDOCK_HEARTBEAT_SECONDS` | compose（規劃） | 任務心跳間隔 | 15（假設，使用者接受） |
| `INSIGHTDOCK_HEARTBEAT_MISSES` | compose（規劃） | 連續幾次沒心跳判停住 | 3（假設） |
| `INSIGHTDOCK_STALL_MAX_RETRIES` | compose（規劃） | 停住後重排上限，超過改 ERROR（stalled） | 3（假設） |
| `INSIGHTDOCK_CHECKPOINT_RETENTION_DAYS` | compose（規劃） | run 結束後 checkpoint 保留天數 | 30（假設） |
| `INSIGHTDOCK_ASR_URL` | compose（規劃） | `asr` 服務內部位址 | `http://asr:<埠，選型後定>` |
| `INSIGHTDOCK_PROTOTYPE_ORIGIN` | compose（規劃） | 原型靜態服務的來源，用於 iframe 與白名單（ADR-012） | `http://localhost:8100`（假設） |
| `INSIGHTDOCK_CONFIGS` | 選填 | 設定檔目錄 | repo 的 `configs/` |
| `INSIGHTDOCK_SEED` | 選填 | 種子目錄 | `backend/seed` |
| `TEST_DATABASE_URL` | 只在跑測試時 | PostgreSQL 契約測試連線（指向伺服器即可，測試自建 `insightdock_test`） | 不設定時跳過 PG 測試 |

設定檔（`configs/`）：

| 檔案 | 內容 | 展示前要確認 |
| :--- | :--- | :--- |
| `model-routing.yaml` | 路由（`exportable`→Claude、`sensitive`／`unknown`→地端，ADR-009 §6；**規劃，現行檔仍是全地端**）、預算上限（待確認）、模型名稱與逾時 | 地端 `model` 為 `ollama_chat/qwen3-vl:8b-instruct`；雲端型號依 `docs/ai/model-routing-plan.md`；sensitive／unknown 設成 external 時應用拒絕啟動 |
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
| 只重啟服務 | `docker compose restart api worker-gpu worker-cloud` | 資料保留；用來示範「服務重啟後紀錄可查」與「中斷後接著跑」（ADR-002 §6） |
| Redis 也要保留 | `down -v` 會連 `redisdata` 一起刪；只想清 Redis：`docker compose exec redis redis-cli FLUSHALL` | 排隊中的任務會由心跳掃描依資料庫補排（ADR-006 §6.4） |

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
- [ ] 跑一次 AI 預檢與 AI 管家，確認路由符合分級、有回應（第一次是冷啟動，會多 30～40 秒）
- [ ] 關掉 Ollama 再試一次，確認畫面顯示「地端不可用」且沒有改走外部
- [ ] 機敏資料跑一次，ModelCallRecord 外部呼叫數為 0
- [ ] 拔網路線（或關閉對外網路）跑一次即時轉錄，`asr` 仍能轉錄；`asr` 容器對外連線 0（ADR-013 硬條件）
- [ ] `docker compose restart worker-gpu` 中斷一個長任務，確認接著跑、沒有重複結果，失敗時通知中心有通知
- [ ] 錄製備援素材已放好，切換方式依 runbook
- [ ] 做好備份（§6），並確認重設指令可用
- [ ] 版本已打標籤，記下 commit

## 9. demo 與真案對照

demo 證明的是業務行為（ADR-009 §4）。2026-12-21 起流程編排與佇列已在 demo 採正式元件（ADR-009 §7），剩下的差異：

| 面向 | demo（本文） | 真案（對應 ADR） |
| :--- | :--- | :--- |
| 資料庫與帳號 | 本機 PostgreSQL＋種子帳號、切換帳號 | Supabase（Auth、PostgreSQL、RLS），資料所在地待確認（ADR-005） |
| 任務佇列與編排 | Celery＋Redis、LangGraph（同真案，ADR-002／006 已接受） | 同；Worker 數與同時數量依實測 |
| AI 預檢原型操作 | Playwright 在 Worker 內、網域白名單 | 容器沙箱、任務結束即銷毀（ADR-007） |
| 模型 | 機敏與未知走本機 Ollama；可外送走 Claude（D-006） | 客戶核准的地端環境（Q-004）；雲端路由依專案政策 |
| 影音 | 地端 ASR 現場跑，錄製回放備援；人臉模糊只放示範圖 | 地端轉錄、說話者分離、人臉模糊完整管線（ADR-008） |
| 原型 | 本機 `prototype` 靜態服務（獨立埠） | 獨立網域（ADR-012） |
| 受限制內容 | 結構上不寫入紀錄＋測試時比對 | 加上日誌遮蔽與抽樣稽核（ADR-008） |
| 部署 | 單機 `docker compose`、手動檢查清單 | CI/CD、監控告警、正式回滾流程（待設計） |
| 前端 | Vite 開發伺服器 | 建置後的靜態檔＋反向代理（待設計） |

## 10. 待確認

| 項目 | 說明 |
| :--- | :--- |
| 展示機記憶體、磁碟、作業系統 | GPU 已確認（RTX 5060 Ti 16GB），其餘待確認 |
| ASR 確認與埠 | 推薦 Breeze-ASR-25＋faster-whisper（T105d），待 S0～S8 驗證；埠與預留 VRAM 量待實測 |
| `local_gpu` 同時數量 | 先取 1，16GB 實測後調整 |
| 預算上限 | 雲端費用上限待使用者決定 |
| 同一台機器跑兩個後端 | 不可共用同一個資料庫檔，否則進行中的請求會多記一次費用 |
| `prototype` 埠 | 8100 為假設 |
| `web` 服務的 Node 版本 | 映像為 `node:20`，開發機為 v26；前端相容性未驗證 |
