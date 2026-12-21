# 專案結構指南 - InsightDock

> **版本:** v0.3 | **更新:** 2026-12-21 | **狀態:** demo 結構定案草稿；骨架與 CORE-1 已落地（T23），其餘模組仍為空殼
>
> 依據：[ADR-009 demo 技術棧](./04_adr/ADR-009-demo-tech-stack.md)（使用者 2026-12-21 核准）、[ADR-004 附錄 A 欄位清單](./04_adr/ADR-004-data-contract-and-evidence-lineage.md)、[SRS 索引](./18_srs/README.md)（模組代號與上下游）、[05 架構](./05_architecture_and_design_document.md)。
> 語域：L3 工程語言。
>
> **範圍：** 本文是**本輪 demo**（PRD D-003，14 個切片）的程式碼結構。v0.1 的正式版結構（LangGraph、Celery、地端 AI Worker、媒體管線、三份 Compose）依 ADR-009 延後，回到正式版時以 ADR-002、005~008 為準重新校準本文。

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

標 ◆ 者已存在；其餘待建立。

```plaintext
ai-product-design/
├── .claude/ ◆                       # Claude Code 開發配置（非產品）
├── VibeCoding_Workflow_Templates/ ◆ # 文件範本（非產品）
├── docs/ ◆                          # 需求、BDD、ADR、架構、本文
├── backend/                         # FastAPI 模組化單體＋Worker（同一套件）
├── frontend/                        # React + TypeScript（Vite）
├── evals/                           # AI 評估素材與檢查器（由 docs/ai 搬入，見下）
├── configs/                         # 模型路由、沙箱白名單、demo 帳號（不放秘密）
├── docker-compose.yml               # db、api、worker、web
├── .env.example                     # 環境變數範本（無真值）
├── .gitignore ◆
├── CLAUDE.md ◆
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
├── pyproject.toml                   # 依賴與工具設定（uv 管理，PM 2026-12-21 核准）
├── alembic.ini
├── migrations/                      # Alembic 遷移；(id, version) 唯一約束、冪等鍵唯一約束在此落地
├── seed/                            # demo 種子資料（去識別化），由 scripts/load_seed.py 載入
│   ├── zero_to_one/                 # 0→1 路徑一組完整資料
│   └── one_to_hundred/              # 1→100 路徑一組完整資料
├── scripts/
│   └── load_seed.py
├── src/insightdock/
│   ├── main.py                      # API 進入點：掛 router、組裝依賴
│   ├── worker.py                    # Worker 進入點
│   ├── settings.py                  # 讀環境變數與 configs/
│   │
│   ├── core/                        # CORE：共用能力（SRS 00-CORE）
│   │   ├── contracts/               # Pydantic 契約，一類物件一檔，對應 ADR-004 附錄 A
│   │   │   ├── envelope.py          #   共同信封 A.1、Ref 型別 {"id","version"}
│   │   │   ├── project.py           #   Project、ProjectMember、Round
│   │   │   ├── plan.py              #   TestPlan、KickoffSetup、PrototypeVersion
│   │   │   ├── evidence.py          #   Evidence、Issue、Judgment、EvidenceStance
│   │   │   ├── decision.py          #   Decision、RedesignProposal、RedesignDraft、Comparison
│   │   │   ├── delivery.py          #   Deliverable、RequirementItem、ExportRecord
│   │   │   └── ops.py               #   Run、ModelCallRecord、RetractionRecord、DataRoutingAssignment
│   │   ├── versioning.py            # 不可變寫入、預期前版檢查、舊版核可阻擋（FR-CORE-05、07）
│   │   ├── idempotency.py           # 四層冪等鍵的計算（ADR-004 規則 6）
│   │   ├── lineage.py               # 需求回查鏈走查（FR-CORE-04）
│   │   ├── runs.py                  # Run 狀態機：RUNNING／AWAITING_HUMAN／DONE／PARTIAL／ERROR／BLOCKED_BUDGET（ADR-009 §2.3）
│   │   ├── decisions.py             # record_decision（FR-CORE-06、14）
│   │   ├── retraction.py            # 撤回與待複核（FR-CORE-15）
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
│   │   └── hndf/                    # 05-HNDF 0→1 交接 1→100
│   │       # 每個模組內固定四檔（不需要的可省略）：
│   │       #   service.py   用例；模組對外唯一可被呼叫的介面
│   │       #   rules.py     純邏輯（判定、比較、驗證），不做 I/O
│   │       #   api.py       FastAPI router
│   │       #   jobs.py      Worker 任務（只有 prec、onpr、dirc、reds、dlvr 有 AI 任務）
│   │       #   prompts/     提示詞模板（有 AI 任務的模組）
│   │
│   └── platform/                    # 外部實作（ports 的具體類別）
│       ├── db/                      # SQLAlchemy 模型、Repository 實作（PostgreSQL）
│       ├── memory/                  # 記憶體版 Repository／JobQueue／模型替身，給單元測試與無 Docker 環境
│       ├── jobs/                    # 資料庫任務表的派送與輪詢
│       ├── llm/                     # LiteLLM SDK 客戶端（只被 core/model_gateway.py 使用）
│       └── browser/                 # Playwright 驅動＋網域白名單檢查（ADR-007 白名單照做）
│
└── tests/                           # 見「測試結構」
```

`CLIP` 本輪延後，不建目錄。

### 相依規則（可以 import 什麼）

| 誰 | 可以 import | 不可以 import |
| :--- | :--- | :--- |
| `core/contracts/` | 標準庫、`pydantic` | 其他任何本專案程式 |
| `core/`（其餘） | `core/contracts/`、`core/ports.py` | `modules/`、`platform/`、`litellm`、`playwright`、`sqlalchemy` |
| `modules/<m>/rules.py` | `core/contracts/` | I/O、框架、其他模組 |
| `modules/<m>/service.py`、`jobs.py` | `core/`（含 `model_gateway`、`ports`）、**上游模組的 `service.py`**（見下表） | 其他模組的 `rules.py`／`api.py`／`jobs.py`；`platform/`；`litellm` |
| `modules/<m>/api.py` | 自己的 `service.py`、`core/` | 其他模組 |
| `platform/` | `core/contracts/`、`core/ports.py`、第三方套件 | `modules/` |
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

硬性規則：

1. **只有 `core/model_gateway.py` 能呼叫模型**：它透過 `ModelClient` port 呼叫，`platform/llm/`（LiteLLM 實作）只被 `main.py`／`worker.py` 組裝，`core/`、`modules/` 不得 import `platform.llm` 或 `litellm`（FR-CORE-11 (d) 以 import-linter 檢查證明；T23 已實測規則會在違規時失敗）。
2. 模組之間不得形成循環；新增上游關係須先改上表與 SRS。
3. 跨模組只傳 `core/contracts` 物件或 Ref，不傳 ORM 物件。
4. 規則 1~3 以 **import-linter** 在 CI 檢查（PM 2026-12-21 核准）。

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
│   │   └── reds/  onpr/  cmpr/  dlvr/  hndf/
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
├── conftest.py                      # 記憶體與 PostgreSQL 兩種 fixture
├── unit/                            # core 與各模組 rules.py，用 platform/memory
├── contract/                        # 契約：附錄 A 必填、不可變、Ref 形狀、冪等鍵
├── integration/                     # PostgreSQL 唯一約束、任務表重啟、模型閘道路由、白名單
└── bdd/
    ├── conftest.py                  # 共用步驟（登入身分、建立專案、種子載入）
    └── steps/
        └── test_<NN>_<feature>.py   # 一個 .feature 一檔，以 scenarios("<NN>-....feature") 綁定
```

- **pytest-bdd 接法**：`backend/pyproject.toml` 設 `bdd_features_base_dir = "../docs/03_bdd/features"`。`.feature` 只存在 `docs/03_bdd/features/`，不複製。步驟檔名沿用 feature 編號（如 `test_02_ai_precheck.py`）。
- 本輪只綁 14 個切片列出的 Scenario；未實作的 Scenario 不綁，避免假失敗。
- 模型測試預設用固定回應替身；接本機模型的測試標 `@pytest.mark.local_model`，不進預設 CI。
- 前端：Vitest 放元件旁（`*.test.tsx`）；E2E 在 `frontend/e2e/`，對 `docker compose` 起的環境跑。

---

## AI 評估素材（`evals/`）

**決定：`docs/ai/seed/` 與 `docs/ai/checks/` 搬到頂層 `evals/`**，規格文件（`docs/ai/*-ai-output-spec.md`、`local-model-recommendation.md`）留在 `docs/ai/`。

理由：seed 裡是「好／壞輸出」與研究員標註，用途是評估與檢查器測試，不是 demo 種子；檢查器是可執行程式，應進 CI，放在 `docs/` 不會被執行。demo 用的種子資料另放 `backend/seed/`，兩者不混用。

```plaintext
evals/
├── data/                            # 原 docs/ai/seed/*.json
├── checks/                          # 原 docs/ai/checks/*.py
└── test_checks.py                   # 以 good／bad 資料驗證檢查器本身
```

搬遷在骨架建立時由 AI科學家執行（同一個 PR 更新 `docs/ai/*` 內的路徑連結）；在那之前路徑不變。

---

## 配置與部署

```plaintext
configs/
├── model-routing.yaml               # demo 只有一條：任何 sensitivity → 地端本機模型；外部路由不設定（ADR-003）
├── browser-allowlist.yaml           # 預檢可連線網域，只含 demo 種子原型
└── demo-accounts.yaml               # demo 帳號與專案成員（切換帳號示範，不做登入畫面；X-Demo-User 標頭）

docker-compose.yml
  db       postgres:16，volume 保存資料（服務重啟後紀錄可查，NFR-02）
  api      backend，uvicorn
  worker   backend，python -m insightdock.worker（內含 Playwright Chromium）
  web      frontend，vite dev
  # Ollama 跑在展示機本機，容器以 host.docker.internal 連線（ADR-009 §2.9）
```

本機模型：Qwen3-VL 8B（**假設**，展示機未定；見 `docs/ai/local-model-recommendation.md`）。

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
| 前端型別產生 | **已定 openapi-typescript**（PM 2026-12-21 核准），輸出 `src/api/schema.gen.ts`；Node 裝好前以 `src/api/manual.ts` 暫代並標 `TODO(gen)`（見 12 §3.2）。剩餘待確認：12 §1 標「提議」的前端套件 |
| 本機模型 | Qwen3-VL 8B 為假設，展示機硬體未定 |
| `evals/` 搬遷時機 | 骨架建立時，由 AI科學家執行 |
| CI 平台 | GitHub Actions 為假設，未確認 |

## 演進原則

- 目錄在第一個切片（CORE-1）落地時校準；改動頂層結構或相依規則須同步本文與 ADR-009。
- 回到正式版時：`core/runs.py` 換 LangGraph（ADR-002）、`platform/jobs/` 換 Celery（ADR-006）、`platform/db/` 換 Supabase（ADR-005）、`platform/browser/` 放進容器沙箱（ADR-007）；模組與契約不動。
