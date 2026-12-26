# 專案結構指南 - InsightDock

> **版本:** v0.5 | **更新:** 2026-12-26 | **狀態:** demo 結構定案草稿（v0.4：範圍擴大後 22 個模組、LangGraph＋Celery、通知、core/links、ASR；標 ○ 者為規劃，程式未實作）；骨架、CORE-1~2、PostgreSQL 版持久層與種子載入已落地（T23、T29、T39），其餘模組見各自切片
>
> 依據：[ADR-009 demo 技術棧](./04_adr/ADR-009-demo-tech-stack.md)（使用者 2026-12-21 核准）、[ADR-004 附錄 A 欄位清單](./04_adr/ADR-004-data-contract-and-evidence-lineage.md)、[SRS 索引](./18_srs/README.md)（模組代號與上下游）、[05 架構](./05_architecture_and_design_document.md)。
> 語域：L3 工程語言。
>
> **範圍：** 本文是**本輪 demo** 的程式碼結構，模組依 [SRS 索引](./18_srs/README.md) 的 22 個模組（D-005 範圍擴大）；模組邊界以 [05 §9.1](./05_architecture_and_design_document.md) 為準（已收斂）。LangGraph 與 Celery＋Redis 已在 demo 採用（ADR-002、006 已接受，ADR-009 §7）；Supabase 與容器沙箱仍延後。

---

## MVP 融合後的結構（2026-12-26）

依據 [ADR-017](./04_adr/ADR-017-mvp-merge-architecture.md)。**先看「現況」**：「目標」是計畫中的搬移，尚未執行。

### 現況（實際目錄）

```plaintext
repo/
├── frontend/                    # 唯一前端（React、Vite、TypeScript）
│   ├── src/app/                 #   路由、外殼
│   ├── src/features/            #   start、discovery（0→1）、testing（內測）、iteration（改版、結案）
│   ├── src/shared/、src/mocks/  #   共用元件與 API client；開發用假回應
│   └── e2e/、e2e-real/          #   瀏覽器測試
├── _import/                     # 匯入的兩個專案，仍是原來的目錄結構
│   ├── idea2poc/
│   │   ├── backend/app/         #   唯一對外 API（含 testing/、iteration/、routers/）
│   │   ├── backend/agents/      #   全部 AI：common pm research persona testing uiux dev
│   │   ├── backend/tests/
│   │   ├── poc-runtime/         #   原型模板、建置、預覽
│   │   ├── shared/              #   共用 schema
│   │   └── frontend/            #   匯入時帶入的舊畫面；新前端不使用（去留待確認）
│   └── product_hatcher/         #   執行器（Node）
│       ├── src/server/          #   瀏覽器操作、次數與時間上限、測試證據
│       ├── contracts/           #   後端與執行器之間的 JSON Schema
│       ├── tests/
│       └── Dockerfile
├── contracts/openapi.json       # 公開 API（由後端匯出）
├── configs/、evals/、design/、docs/
└── THIRD-PARTY-NOTICES.md       # 匯入程式的來源與授權
```

- 原本的 `backend/`、根目錄的舊 `frontend/` 與 `docker-compose.yml` 已移除，封存在 tag `archive/insightdock-demo-2026-12-25`。
- 容器組合（compose）部署在另一個分支，尚未併入。
- 後端讀取執行器的契約檔（`_import/product_hatcher/contracts/`），打包部署時兩邊要一起帶。

### 目標（計畫，尚未搬移）

```plaintext
repo/
├── frontend/
├── backend/
│   ├── app/{routers,flow,testing,iteration,storage}/
│   ├── agents/{common,pm,research,persona,testing,revision,uiux,dev}/
│   └── tests/
├── services/
│   ├── tester/                  # 執行器：無 AI
│   └── prototype-runtime/       # 原型模板、建置、預覽
├── contracts/                   # openapi.json、執行器的 JSON Schema、共用 schema
├── docs/、design/、evals/、configs/
└── docker-compose.yml           # frontend、backend、tester
```

搬移完成後本節要再更新一次。

---

> **以下是融合前（v0.4，2026-12-21）的 demo 結構**，描述的是已封存的程式，保留供查閱；目錄、相依規則與 CI 都不適用於現在的程式。

---

## 設計原則

- **一個模組一個目錄**：後端以 SRS 模組代號分目錄（`core`、`plan`、`kick`、`tria`、`prec`、`dirc`、`reds`、`onpr`、`cmpr`、`dlvr`、`hndf`），一個切片的改動盡量落在一個目錄內，4 人可平行開工。
- **契約集中、欄位唯一**：所有資料契約在 `core/contracts/`，欄位名稱以 ADR-004 附錄 A 為權威，模組不自定同名物件。
- **依賴單向**：模組 → `core` → `platform`（介面）；具體實作在進入點組裝（見「相依規則」）。
- **行為規則不因 demo 簡化**：不可變版本、冪等鍵、地端邊界、舊版核可阻擋都在 `core/` 落實並有測試（ADR-009 §3）。
- **命名**：Python 套件與檔案 `snake_case`；前端目錄 `kebab-case`、元件 `PascalCase.tsx`；測試 `test_*.py`／`*.test.ts`。
- **配置外部化、秘密不進版控**：模型路由與沙箱白名單放 `configs/`；連線字串走環境變數，`.env*` 排除於 `.gitignore`。

---

## 頂層結構

標 ◆ 者已存在於 `royee/adr-work`（dd1d192，2026-12-21 對照實際目錄）；標 ○ 者為**規劃中（尚未建立）**；標 △ 者存在於未整合的功能分支。

```plaintext
ai-product-design/
├── .claude/ ◆                       # Claude Code 開發配置（非產品）
├── VibeCoding_Workflow_Templates/ ◆ # 文件範本（非產品）
├── docs/ ◆                          # 需求、BDD、ADR、架構、本文
├── design/prototypes/ ◆             # UIUX 可互動 HTML 原型
├── backend/ ◆                       # FastAPI 模組化單體＋Worker（同一套件）
├── frontend/ ◆                      # React + TypeScript（Vite）；目前只有設定檔
├── evals/ ◆                         # AI 評估素材與檢查器（搬遷已完成，見下）
├── configs/ ◆                       # 模型路由、沙箱白名單、demo 帳號（不放秘密）
├── docker-compose.yml ◆             # db、migrate、api、worker 已實跑（T39）；web 待前端（T41）
├── .env.example ◆                   # 環境變數範本（無真值）
├── .gitignore ◆
├── CLAUDE.md ◆
├── PROJECT_STRUCTURE.md ◆           # harness 說明（非產品，本文不管轄）
└── README.md ◆
```

---

## 後端（`backend/`）

### 一個套件，兩個進入點

| 進入點 | 角色 | 啟動 |
| :--- | :--- | :--- |
| `insightdock/main.py` | FastAPI API | `uvicorn insightdock.main:app` |
| `insightdock/worker.py` | 單一 Worker：輪詢資料庫任務表，執行預檢、地端分析等長任務（ADR-009 §2.5） | `python -m insightdock.worker` |

兩者共用同一套模組；只在進入點組裝不同的 `platform` 實作。

### 目錄

```plaintext
backend/
├── pyproject.toml ◆                 # 依賴、pytest、ruff、import-linter 設定（uv 管理，PM 2026-12-21 核准）
├── README.md ◆                      # 本機安裝、測試、PostgreSQL（compose）指令
├── Dockerfile ◆                     # migrate、api、worker 共用映像（build context 是 repo 根目錄，T39 已實跑）
├── alembic.ini ◆                    # 連線字串走環境變數 DATABASE_URL，不放帳密
├── migrations/ ◆                    # Alembic（純 SQL）：0001 建表與四條唯一約束（objects (id,version)、creations scope＋hash、uq_round_no、uq_runs_task_key）＋exports scope
├── seed/ ◆                          # demo 種子資料（虛構、去識別化）；由 insightdock/seed_loader.py 載入，冪等
│   ├── zero_to_one/                 # 0→1 路徑一組完整資料
│   └── one_to_hundred/              # 1→100 路徑一組完整資料
├── scripts/ ◆（空）
│   └── load_seed.py ◆               # 手動重載種子並印出各帳號的專案 id（api 啟動時本來就會載一次）
├── src/insightdock/
│   ├── main.py ◆                    # API 進入點：掛 router、組裝依賴。有 `DATABASE_URL` 用 PostgreSQL、否則記憶體；種子由 `seed_loader.py` 載入（帳號與專案定義在 configs/demo-accounts.yaml）
│   ├── seed_loader.py ◆             # 種子載入：專案、成員、種子內容，全經 core service；AI 產出以 module:seed 寫入
│   ├── worker.py ◆→○                # Worker 進入點：現為輪詢任務表；規劃改為 Celery app 進入點（組裝後交給 tasks/），以 `-Q local_gpu` 或 `-Q cloud` 啟動
│   ├── tasks/ ○                     # Celery 層（ADR-006 §6）：進入點層級，只做組裝與派送
│   │   ├── celery_app.py            #   Celery 設定：acks_late、reject_on_worker_lost、prefetch=1、不用結果儲存
│   │   ├── routing.py               #   依 run 路由（ADR-003 R2）與 task_type 決定 local_gpu／cloud
│   │   ├── run_task.py              #   通用任務：取 run → core.orchestration 推進一段 → 遇 interrupt 或結束即退出
│   │   ├── heartbeat.py             #   執行中定時更新 Run.heartbeat_at（獨立計時器）
│   │   └── beat.py                  #   排程：心跳掃描與重排、checkpoint 清理
│   ├── settings.py ◆                # 讀環境變數與 configs/
│   │
│   ├── core/                        # CORE：共用能力（SRS 00-CORE）
│   │   ├── contracts/               # Pydantic 契約，一類物件一檔，對應 ADR-004 附錄 A
│   │   │   ├── envelope.py ◆        #   共同信封 A.1、Ref 型別 {"id","version"}
│   │   │   ├── project.py ◆         #   Project、ProjectMember、Round
│   │   │   ├── plan.py ◆            #   TestPlan、KickoffSetup、PrototypeVersion
│   │   │   ├── evidence.py ◆        #   Evidence、Issue、Judgment、EvidenceStance
│   │   │   ├── decision.py ◆        #   Decision、RedesignProposal、RedesignDraft、Comparison
│   │   │   ├── delivery.py ◆        #   Deliverable、RequirementItem、ExportRecord
│   │   │   └── ops.py ◆             #   Run、ModelCallRecord、RetractionRecord、DataRoutingAssignment
│   │   ├── versioning.py            # 不可變寫入、預期前版檢查、舊版核可阻擋（FR-CORE-05、07）
│   │   ├── idempotency.py           # 四層冪等鍵的計算（ADR-004 規則 6）
│   │   ├── requirements.py ◆        # 需求回查鏈走查與標為正式（FR-CORE-04；原規劃名 lineage.py）
│   │   ├── rounds.py ◆              # 輪次（CORE 草案 §3.13）
│   │   ├── runs.py                  # Run 對外狀態：RUNNING／AWAITING_HUMAN／DONE／PARTIAL／ERROR／BLOCKED_BUDGET；awaiting_kind、retry_of、retry-onprem（A.12 第 19.7、20.6 點）
│   │   ├── orchestration/ ○         # LangGraph 執行層（ADR-002 §6）：runner.py（以 run_id 為 thread_id 推進圖）、registry.py（task_type→圖，由進入點註冊）、resume.py（decision_gate／human_input）、call_key.py
│   │   ├── notifications.py ○       # Notification 建立與已讀（ADR-006 §6.3；收件人＝發起人＋專案成員）
│   │   ├── links.py ○               # AccessLink：建立、撤銷、驗證權杖（ADR-014；A.12 第 20.3 點）
│   │   ├── confirmation.py ○        # 決策級端點的二次確認檢查（A.12 第 19.6 點）
│   │   ├── decision_log.py ○        # 決策紀錄清單與凍結卡唯讀上下文（FR-CORE-23、26；只列 Decision）
│   │   ├── decisions.py ◆           # record_decision（FR-CORE-06、14）
│   │   ├── retraction.py ○          # 撤回與待複核（FR-CORE-15）
│   │   ├── access.py                # 專案隔離與匯出授權（FR-CORE-01、02；demo 不分角色）
│   │   ├── model_gateway.py         # 唯一的模型呼叫入口：依 sensitivity 路由、寫 ModelCallRecord、預算閘（FR-CORE-11~13）
│   │   ├── errors.py                # 領域錯誤與 code（CORE 草案 §4.2）
│   │   ├── projects.py              # 建立專案、專案清單（CORE 正式範圍，CORE 草案 §3.13）
│   │   ├── container.py             # CoreServices：進入點把 port 實作傳進來組裝
│   │   ├── ports.py                 # Protocol：Repository、JobQueue、ModelClient（Browser 待 PREC-1）
│   │   └── api.py                   # CORE 的 router：專案、原型版本、輪次、run 狀態（T02 介面）
│   │
│   ├── modules/                     # 業務模組，一個 SRS 模組一個目錄
│   │   ├── plan/                    # 01-PLAN 測試計畫
│   │   ├── kick/                    # 01-KICK 0→1 研究啟動
│   │   ├── tria/                    # 02-TRIA 真人證據與判定
│   │   ├── prec/                    # 02-PREC AI 預檢
│   │   ├── dirc/                    # 03-DIRC 方向核可
│   │   ├── reds/                    # 03-REDS 改版方案與核可
│   │   ├── onpr/                    # 03-ONPR 地端機敏分析
│   │   ├── cmpr/                    # 04-CMPR v1／v2 比較
│   │   ├── dlvr/                    # 05-DLVR 交付與匯出
│   │   ├── hndf/                    # 05-HNDF 0→1 交接 1→100；同專案開下一輪
│   │   ├── clip/ ○                  # 04-CLIP 媒體、逐字稿、遮蔽審核、片段（MediaAsset、Transcript、RedactionReview、Clip）
│   │   ├── intk/ ○                  # 07-INTK 對話式建立專案（ProjectDraft、SourceMaterial；drafting 專案）
│   │   ├── pain/ ○                  # 07-PAIN 社群痛點（source_importer、PainPointCluster、PainSelection）
│   │   ├── pers/ ○                  # 07-PERS 人設與辯論（SyntheticPersona 0→1 用途、DebateSession、PersonaSpotCheck、Hypothesis）
│   │   ├── surv/ ○                  # 07-SURV 競品缺口與問卷（GapAnalysis、Survey、OpenAnswerCluster；外部填答頁的後端）
│   │   ├── cnpt/ ○                  # 07-CNPT 概念書（ConceptBook）
│   │   ├── prot/ ○                  # 07-PROT 自動產生原型（PrototypeVersion 的 ai_draft 版本、靜態檔組寫入原型存放區）
│   │   ├── synt/ ○                  # 02-SYNT AI 受測人設與內測（SyntheticPersona 測試用途、SyntheticTestRun）
│   │   ├── intv/ ○                  # 02-INTV 即時訪談副手（LiveSession、InterviewGuide；WebSocket 與 asr 客戶端在此）
│   │   ├── rprt/ ○                  # 03-RPRT 初測報告（ReportNarrative；讀 TestSession 與統計）
│   │   └── guide/ ○                 # 06-GUIDE AI 管家（ADR-010 已接受）：stage.py、context.py、service.py、api.py、prompts/
│   │       # 每個模組內固定四檔（不需要的可省略）：
│   │       #   service.py   用例；模組對外唯一可被呼叫的介面
│   │       #   rules.py     純邏輯（判定、比較、驗證），不做 I/O
│   │       #   api.py       FastAPI router
│   │       #   graphs.py    LangGraph 圖定義（有長流程的模組）；節點只呼叫自己的 service 與上游 service
│   │       #   jobs.py      單步任務（不需要圖的 AI 任務）
│   │       #   prompts/     提示詞模板（有 AI 任務的模組）
│   │
│   └── platform/                    # 外部實作（ports 的具體類別）
│       ├── db/ ◆                    # PostgreSQL 版 Repository（psycopg 3＋連線池，介面與 memory 相同；唯一性由資料庫約束保證）。不用 SQLAlchemy 模型：Repository 介面很薄，物件以 jsonb 存契約
│       ├── memory/ ◆                # 記憶體版 Repository／JobQueue／模型替身；沒有 DATABASE_URL 時（單元測試、無 Docker 的本機）main.py 組裝的就是這一組
│       ├── jobs/ ◆→○                 # JobQueue port 的 Celery 實作（取代 db/jobs.py 的任務表）
│       ├── checkpoint/ ○            # LangGraph Postgres checkpointer 的組裝（schema `orchestration`）
│       ├── asr/ ○                   # 地端 ASR 客戶端（串流與批次），只連內部網路的 `asr` 服務（ADR-013）
│       ├── prototype_store/ ○       # 原型靜態檔組寫入與雜湊（ADR-012；`prototype` 服務讀同一個 volume）
│       ├── llm/ ◆                   # LiteLLM SDK 客戶端（litellm_client.py；只由進入點依 configs/model-routing.yaml 的 model.client 組裝，fake 為預設）
│       └── browser/ ◆（空殼）        # Playwright 驅動＋網域白名單檢查（ADR-007 白名單照做）
│
└── tests/                           # 見「測試結構」
```

`CLIP` 已改排進本輪（D-005），目錄規劃見上。`core/` 底下未標記的檔案皆 ◆；`plan/`、`tria/` 已實作並整合（`dd1d192`）；其餘八個模組目錄只有 `__init__.py`。另有 `core/exports.py`（匯出檢查與 ExportRecord）、`demo.py`（`GET /demo/accounts`）。

### 相依規則（可以 import 什麼）

| 誰 | 可以 import | 不可以 import |
| :--- | :--- | :--- |
| `core/contracts/` | 標準庫、`pydantic` | 其他任何本專案程式 |
| `core/`（其餘） | `core/contracts/`、`core/ports.py`、`core/errors.py`、`core/` 內其他服務 | `modules/`、`platform/`、`litellm`、`playwright`、`sqlalchemy` |
| `modules/<m>/rules.py` | `core/contracts/` | I/O、框架、其他模組 |
| `modules/<m>/service.py`、`jobs.py` | `core/`（含 `model_gateway`、`ports`）、**上游模組的 `service.py`**（見下表） | 其他模組的 `rules.py`／`api.py`／`jobs.py`；`platform/`；`litellm` |
| `modules/<m>/api.py` | 自己的 `service.py`、`core/` | 其他模組 |
| `platform/` | `core/contracts/`、`core/ports.py`、`core/errors.py`、第三方套件 | `modules/`；`core/` 其餘（服務層） |
| `modules/<m>/graphs.py` | 自己的 `service.py`、上游模組的 `service.py`、`core/`、`langgraph` | 其他模組的 `graphs.py`；`platform/`；`celery` |
| `core/orchestration/` | `core/` 其餘、`langgraph` | `modules/`（圖由進入點註冊進 registry）、`platform/`、`celery` |
| `tasks/` | `core/`、`core/orchestration/` | `modules/`（只經 registry）、`platform/`（由 `worker.py` 注入） |
| `main.py`、`worker.py` | 全部（只做組裝） | — |

上游模組（只列 demo 切片用到的；依 SRS README §2「上游」欄）：

| 模組 | 可呼叫的上游 `service.py` |
| :--- | :--- |
| plan、kick | 無（只依賴 core） |
| tria、prec | plan |
| dirc | kick、tria |
| reds、onpr | tria |
| cmpr | reds、tria |
| dlvr | cmpr、dirc |
| hndf | dirc、plan、dlvr |
| clip | tria |
| intk | kick、plan |
| pain | kick、intk |
| pers | pain |
| surv | kick、pain、pers |
| cnpt | kick、pain、pers、surv、tria（皆可略過） |
| prot | cnpt |
| synt | plan、tria、prec |
| intv | plan、synt、onpr |
| rprt | plan、tria、clip、intv、synt |
| guide（ADR-010，已接受） | **唯讀**：所有業務模組的查詢方法（推算階段與組上下文）；**寫入**：只經 plan、kick、dlvr 的套用方法。**任何模組都不得 import guide**（它是最下游的消費者）。import-linter 的 independence 允許清單需同步加入 `guide.* -> <m>.service` 各邊 |

硬性規則：

1. **只有 `core/model_gateway.py` 能呼叫模型**：它透過 `ModelClient` port 呼叫，`platform/llm/`（LiteLLM 實作）只被 `main.py`／`worker.py` 組裝，`core/`、`modules/` 不得 import `platform.llm` 或 `litellm`（FR-CORE-11 (d) 以 import-linter 檢查證明；T23 已實測規則會在違規時失敗）。
2. 模組之間不得形成循環；新增上游關係須先改上表與 SRS。
3. 跨模組只傳 `core/contracts` 物件或 Ref，不傳 ORM 物件。
4. **模組的建構子只收 core 的 service（如 `ObjectService`、`AccessService`、`DecisionService`），不收 `CoreServices`，也不收 `Repository`**：拿到 repo 就能繞過 `access` 的成員檢查，而 import-linter 看不出來（T37 #7）。由 `main.py`／`worker.py` 組裝時逐一傳入。
5. 規則 1~4 以 **import-linter** 在 CI 檢查（PM 2026-12-21 核准）；第 4 條 import-linter 無法表達，以測試檢查 `modules/*/service.py` 建構子的參數型別。
6. `platform/` 只能用 `core` 的 `contracts`、`ports`、`errors`（錯誤型別是共用的；2026-12-21 依 T32 M8 修訂），不得用 `core` 的服務層。
7. **`celery` 只出現在 `tasks/` 與 `platform/jobs/`**；**`langgraph` 只出現在 `core/orchestration/`、`modules/*/graphs.py`、`platform/checkpoint/`**。業務規則不得放進圖或任務：圖只決定順序與等人點，判斷寫在 `rules.py`、寫入走 `service.py`。
8. **ASR 只經 `platform/asr/`**，由進入點注入給 `intv`、`clip`；任何程式不得直接開對外連線到 ASR 以外的語音服務（ADR-013 對外連線 0）。
9. **AccessLink 權杖端點**（外部填答、原型受測、唯讀分享）集中在 `core/links.py` 驗證，另掛一組不需成員身分的 router；模組只透過 `core.links` 讀取綁定的單一標的（ADR-014）。

---

## 前端（`frontend/`）

```plaintext
frontend/
├── package.json                     # Vite + React + TypeScript；Vitest
├── src/
│   ├── app/                         # routes.tsx（組合各功能的 route）、AccountProvider、AppShell
│   ├── api/
│   │   ├── client.ts                # openapi-fetch 實例：X-Demo-User、建立層 Idempotency-Key、錯誤正規化
│   │   ├── schema.gen.ts            # 由後端 OpenAPI 產生，不手改（openapi-typescript，PM 2026-12-21 核准）
│   │   └── manual.ts                # 產生器可用前的暫代型別，標 TODO(gen)，之後刪除
│   ├── styles/
│   │   ├── tokens.css               # 設計令牌，唯一來源，取自 design/prototypes 的 :root
│   │   └── base.css                 # 原型的全域樣式（focus-visible、button、card）
│   ├── features/                    # 與後端模組同名，一個模組一個資料夾
│   │   ├── project/                 # 建案、專案清單（core）
│   │   ├── plan/  kick/  tria/  prec/  dirc/
│   │   ├── reds/  onpr/  cmpr/  dlvr/  hndf/  clip/
│   │   ├── intk/  pain/  pers/  surv/  cnpt/  prot/ ○
│   │   ├── synt/  intv/  rprt/  guide/ ○
│   │   ├── notifications/ ○         # 通知中心：頁首鈴鐺、通知清單（ADR-006 §6.3）
│   │   └── decisions/ ○             # 決策紀錄清單與凍結卡（FR-CORE-23）
│   ├── external/ ○                  # 外部權杖頁（問卷填答、原型受測、唯讀分享）：獨立 route `/l/:token`，**不掛 AppShell、無專案導覽、不帶 X-Demo-User**
│   │       # 每個內部：routes.tsx、pages/（以規格畫面編號命名）、components/、queries.ts、copy.ts
│   └── shared/
│       ├── components/              # SourceBadge、StatusBadge、DecisionForm、RunProgress、Dialog…
│       └── copy.ts                  # 決策詞、狀態詞等共用文案
└── e2e/                             # Playwright＋axe：zero-to-one、one-to-hundred、access 三條旅程
```

細節（路由表、狀態管理、帳號切換、元件對應、無障礙、測試分工）見 [12 前端架構](./12_frontend_architecture.md)；畫面規格見 `docs/design/`。`features/<m>/` 不得 import 其他 feature，共用的上移到 `shared/`；只有 `queries.ts` 能呼叫 `api/client.ts`。

---

## 測試結構

```plaintext
backend/tests/
├── conftest.py ◆                    # 共用 fixture（目前只有記憶體版；PostgreSQL 版待 Docker）
├── support.py ◆                     # 測試輔助：組裝記憶體版 core、建立兩個專案與成員
├── unit/ ◆                          # core 與各模組 rules／service，用 platform/memory；test_audit_fixes.py 是 T37 審查項的回歸測試
├── contract/ ◆                      # 契約：附錄 A 必填、不可變、Ref 形狀、冪等鍵
├── integration/ ◆                   # 記憶體版經 HTTP：test_api_memory、test_plan_api、test_tria_api、test_demo_accounts；PostgreSQL 唯一約束、任務表重啟待 T39
└── bdd/ ◆
    ├── conftest.py                  # fixture：env（組裝好的 core）、two_projects、ctx（步驟間共享）
    └── steps/
        └── test_<NN>_<feature>.py   # 一個 .feature 一檔；FEATURE 常數＋逐條 @scenario(FEATURE, "<Scenario 標題>")
```

- **pytest-bdd 接法**：`backend/pyproject.toml` 設 `bdd_features_base_dir = "../docs/03_bdd/features"`。`.feature` 只存在 `docs/03_bdd/features/`，不複製。步驟檔名沿用 feature 編號（如 `test_02_ai_precheck.py`）。**逐條綁定**：每個要跑的 Scenario 寫一個 `@scenario(FEATURE, "<標題>")` 測試函式，不用 `scenarios()` 一次綁整份——這樣未實作的 Scenario 自然不會被收進來；檔頭 docstring 註明哪些 Scenario 未綁及原因。
- 本輪只綁 14 個切片列出的 Scenario；未實作的 Scenario 不綁，避免假失敗。
- 模型測試預設用固定回應替身；接本機模型的測試標 `@pytest.mark.local_model`，不進預設 CI。
- 前端：Vitest 放元件旁（`*.test.tsx`）；E2E 在 `frontend/e2e/`，對 `docker compose` 起的環境跑。

---

## AI 評估素材（`evals/`）

**搬遷已完成**（AI科學家，`chore/evals-migration` 99cdc12）：`docs/ai/seed/` → `evals/data/`、`docs/ai/checks/` → `evals/checks/`，原 `docs/ai/eval/` 的執行器與錄製資料也搬進 `evals/`。留在 `docs/` 的是規格與提示詞：`docs/ai/*-ai-output-spec.md`、`local-model-recommendation.md`、`docs/ai/prompts/`。

理由：seed 裡是「好／壞輸出」與研究員標註，用途是評估與檢查器測試，不是 demo 種子；檢查器是可執行程式，應進 CI，放在 `docs/` 不會被執行。demo 用的種子資料另放 `backend/seed/`，兩者不混用。

```plaintext
evals/
├── README.md                        # 怎麼跑評估、各檢查器對應的 AI 指標
├── data/                            # 評估輸入、好／壞輸出、研究員標註（原 docs/ai/seed/）
├── checks/                          # 各模組輸出檢查器（原 docs/ai/checks/）
├── recordings/                      # 錄下的模型輸出：good／bad／subscribe-good
├── run_eval.py                      # 評估執行器（原 docs/ai/eval/）
└── test_checks.py                   # 以 good／bad 資料驗證檢查器本身（單一測試入口）
```

`docs/ai/*` 內的路徑連結已在同一個 commit 更新。

---

## 配置與部署

```plaintext
configs/
├── model-routing.yaml               # 現行：全地端。規劃（ADR-009 §6）：exportable→Claude、sensitive／unknown→地端
├── browser-allowlist.yaml           # 預檢可連線網域，只含 demo 種子原型
└── demo-accounts.yaml               # demo 帳號與專案成員（切換帳號示範，不做登入畫面；X-Demo-User 標頭）

docker-compose.yml（○ 為規劃；細節見 14 §1）
  db            postgres:16，volume pgdata；含 LangGraph checkpoint schema
  redis ○       redis:7，AOF，volume redisdata
  migrate       alembic upgrade head
  api           backend，uvicorn；WebSocket 即時通道
  worker-gpu ○  celery -Q local_gpu -c 1（取代 worker；內含 Playwright Chromium）
  worker-cloud ○ celery -Q cloud -c 4
  beat ○        celery beat（心跳掃描、checkpoint 清理）
  web           frontend，vite dev
  prototype ○   原型靜態服務（獨立來源，ADR-012）
  asr ○         地端 ASR（推薦 Breeze-ASR-25＋faster-whisper，待展示機驗證），只接內部網路，對外連線 0（ADR-013）
  # Ollama 跑在展示機本機，容器以 host.docker.internal 連線（ADR-009 §2.9）
```

本機模型：Qwen3-VL 8B instruct；展示機 RTX 5060 Ti 16GB（使用者 2026-12-21 確認），見 14 §2。

---

## 文檔結構

```plaintext
docs/
├── 01_business_requirements.md
├── 02_project_brief_and_prd.md
├── 03_behavior_driven_development_guide.md
├── 03_bdd/features/                 # .feature，BDD 測試直接讀這裡
├── 04_adr/                          # ADR-001~009 與索引
├── 05_architecture_and_design_document.md
├── 06_api/                          # 各模組 API 草案（CORE、PLAN、KICK、TRIA…）
├── 08_project_structure_guide.md    # 本文
├── 12_frontend_architecture.md     # 前端架構
├── 18_srs/                          # 各模組 SRS
├── ai/                              # AI 輸出規格（評估素材搬到 evals/ 後只留規格）
├── design/                          # 畫面規格
├── archive/                         # 決策來源紀錄（唯讀）
└── prodcut_thinking.md、remand.md   # 原始評估稿（唯讀，檔名勿改）
```

---

## CI（GitHub Actions，PM 2026-12-21 核准）

1. `ruff` ＋ `import-linter`（相依規則 1~3）
2. `pytest backend/tests/unit backend/tests/contract`、`pytest evals`
3. `pytest backend/tests/integration backend/tests/bdd`（起 PostgreSQL 服務）
4. `vitest`；E2E 只在合併前手動或夜間跑

---

## 待確認事項

| 項目 | 說明 |
| :--- | :--- |
| 套件管理 | **已定 uv**（PM 2026-12-21 核准）。開發機裝好 uv 前沿用 venv＋pip（`pip install -e ".[dev]"`，T23），pyproject 與 uv 相容，不需改檔；剩餘待確認的只有安裝時程 |
| 前端型別產生 | **已定 openapi-typescript**（PM 2026-12-21 核准），輸出 `src/api/schema.gen.ts`；Node 裝好前以 `src/api/manual.ts` 暫代並標 `TODO(gen)`（見 12 §3.2）；其餘前端套件亦已核准（見 12 §1） |
| 本機模型 | 展示機已確認（16GB）；ASR 選型（T105d）與 VRAM 預留待實測 |
| CI 平台 | GitHub Actions 為假設，未確認 |

## 演進原則

- 目錄在第一個切片（CORE-1）落地時校準；改動頂層結構或相依規則須同步本文與 ADR-009。
- LangGraph 與 Celery 已在 demo 採用（ADR-009 §7）。回到正式版時剩下：`platform/db/` 換 Supabase（ADR-005）、`platform/browser/` 放進容器沙箱（ADR-007）；模組與契約不動。
