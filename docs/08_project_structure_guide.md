# 專案結構指南 - InsightDock

> **版本:** v0.1 | **更新:** 2026-12-17 | **狀態:** 規劃草稿，結構尚未建立
>
> 依據：[05 架構與設計文件](./05_architecture_and_design_document.md) §1.2–1.4（限界上下文、分層、技術選型）、[ADR 索引](./04_adr/README.md)、[PRD](./02_project_brief_and_prd.md)。
> 語域：L3 工程語言。技術選型全為「提議中」，ADR 轉「已接受」後本文同步；來源沒有結論的項目標「待確認」。
>
> **本輪 demo 範圍（2026-12-19，PRD D-003）：** 本文標「MVP」的目錄在本輪只建 demo 需要的部分。**`infra/media/` 與 CLIP（影音片段）本輪延後**，首版只匯入文字逐字稿；「地端」以開發者本機小模型示範。目錄結構不重畫，仍為規劃草稿。來源：[srs-open-decisions](./archive/srs-open-decisions.md)。

---

## 設計原則

- **按功能組織**：以 05 §1.2.1 的限界上下文分目錄，不按「所有 router 放一起」分。
- **依賴單向**：`domain` ← `app` ← `infra`。`domain/` 不 import 資料庫、Celery、LangGraph、模型 SDK（05 §1.3）。
- **明確職責**：每個目錄單一職責。機敏資料邊界以目錄與進入點（entrypoint）落實，不靠口頭約定（ADR-003、ADR-008）。
- **一致命名**：目錄 `kebab-case`（前端、部署）；Python 套件與檔案 `snake_case`；測試 `test_` 開頭。
- **配置外部化**：模型路由、資料標籤規則、沙箱白名單放 `configs/`，不寫死在程式。
- **根目錄簡潔**：後端 `src/insightdock/`，前端 `web/`，根目錄只放專案級檔案。

> 與範本的差異：分層目錄名沿用 05 已寫的 `domain/`、`app/`、`infra/`（範本為 `domains/`、`application/`、`infrastructure/`），避免 05 與本文各一套名稱。文件目錄沿用現有編號（`04_adr/`、`03_bdd/`），不改成範本的 `adrs/`、`design/`。

---

## 頂層結構

標 ◆ 者為目前 repo 已存在；其餘為待建立。

```plaintext
insightdock/                      # repo 根目錄
├── .claude/ ◆                    # Claude Code 開發配置（非產品）
├── VibeCoding_Workflow_Templates/ ◆   # 文件範本（非產品）
├── .github/                      # CI/CD（內容待確認，見下方「CI/CD」）
├── configs/                      # 環境與路由配置
├── deploy/                       # Dockerfile、Compose
├── docs/ ◆                       # 需求、BDD、ADR、架構、本文
├── migrations/                   # 資料庫結構與 RLS 政策（工具待確認）
├── scripts/                      # 開發／運維腳本
├── src/insightdock/              # 後端原始碼
├── tests/                        # 測試
├── web/                          # 前端（React + TypeScript）
├── .gitignore ◆
├── CLAUDE.md ◆
├── pyproject.toml                # 後端依賴與工具設定（套件管理工具待確認）
└── README.md ◆
```

`.venv/` 不入版控（已在未追蹤清單）。`assets/`、`MCP_SETUP_GUIDE.md`、`PROJECT_STRUCTURE.md` 屬 harness，不在本文管轄內。

---

## 後端原始碼結構（Clean Architecture）

### 一個程式碼庫，三種執行形態

ADR-001 決定「模組化單體 + 獨立 Worker」：同一個套件 `insightdock`，由三個進入點啟動不同角色。三者部署位置不同（05 §5.1.1），**地端 AI Worker 的重依賴與原始影音存取不得出現在其他兩者的 import 路徑上**。

| 進入點 | 執行位置 | 載入的 infra |
| :--- | :--- | :--- |
| `main.py`（FastAPI） | 應用主機 | web、persistence、queue（只派送）、model_client |
| `workers/general_worker.py`（Celery） | 應用主機 | queue、sandbox、model_client、persistence、media 的「衍生物」讀取 |
| `workers/local_ai_worker.py`（Celery） | 受控地端環境 | queue、media、storage（raw 與 sanitized）、地端 LLM |

### 目錄

```plaintext
src/insightdock/
├── main.py                          # API 進入點（FastAPI）
├── workers/
│   ├── general_worker.py            # 通用 Worker：預檢、分析、交付長任務
│   └── local_ai_worker.py           # 地端 AI Worker：轉錄、去識別化、剪輯
├── core/                            # 跨功能共享：設定載入、日誌、錯誤型別、冪等鍵工具
│
├── domain/                          # Domain Layer：不含框架與 I/O
│   ├── contracts/                   # Pydantic 資料契約（ADR-004），schema_version 在此管理
│   ├── shared/                      # Project、Prototype、Run、Evidence、Issue 等跨上下文實體
│   ├── research_planning/           # 測試計畫、0→1 假設與問題（M04）
│   ├── prototype_precheck/          # AI 觀察、候選問題（M05）
│   ├── human_evidence/              # 真人觀察、同意範圍、去識別化狀態（M06）
│   ├── analysis_decision/           # 證據比較、複測判定、決策紀錄、方向核可（M07、M08）
│   └── delivery/                    # PRD 草稿、決策報告、片段（M09）
│       # 每個上下文內：entities.py、aggregates.py、events.py、specifications.py、exceptions.py
│
├── app/                             # Application Layer：用例與編排
│   ├── workflows/                   # LangGraph 圖、閘門、checkpoint 設定（ADR-002）
│   ├── research_planning/           # use_cases.py、dtos.py、validators.py
│   ├── prototype_precheck/
│   ├── human_evidence/
│   ├── analysis_decision/
│   ├── delivery/
│   └── ports/                       # 介面（Protocol）：Repository、ModelClient、Storage、Sandbox
│
└── infra/                           # Infrastructure Layer：外部實作
    ├── web/                         # FastAPI routers、WebSocket、請求驗證（依上下文分檔）
    ├── persistence/                 # ORM 模型、Repository 實作
    ├── queue/                       # Celery app、任務註冊、冪等鍵落地（ADR-006）
    ├── model_client/                # LiteLLM client、資料標籤→路由（ADR-003）
    ├── sandbox/                     # Playwright 驅動與沙箱生命週期（ADR-007）
    ├── storage/                     # 受控儲存 adapter：raw／sanitized 兩條路徑（ADR-005、008）
    ├── media/                       # Whisper、pyannote、Presidio＋CKIP、FFmpeg（僅地端 Worker 載入；本輪 demo 延後）
    └── design_adapter/              # 設計工具 adapter（後續；MVP 不建立，見 05 §3.3 M08）
```

### 目錄與模組、ADR 對照

| 目錄 | 對應模組／上下文 | 主要 ADR | 階段 |
| :--- | :--- | :--- | :--- |
| `domain/contracts/` | 全部（資料契約） | ADR-004 | MVP |
| `app/workflows/` | 流程狀態與人工閘門 | ADR-002 | MVP |
| `*/research_planning/` | M04、0→1 入口 | ADR-004 | MVP |
| `*/prototype_precheck/` + `infra/sandbox/` | M05 | ADR-007 | MVP（預檢為選用步驟） |
| `*/human_evidence/` + `infra/media/` + `infra/storage/` | M06 | ADR-005、ADR-008 | MVP（`infra/media/` 本輪 demo 延後） |
| `*/analysis_decision/` | M07、M08（登錄與草擬） | ADR-004 | MVP |
| `*/delivery/` | M09 | ADR-004 | MVP |
| `infra/model_client/` | 隱私與模型邊界 | ADR-003 | MVP |
| `infra/queue/` | 非同步任務 | ADR-006 | MVP |
| M01–M03（市場蒐集、痛點、角色與競品） | 研究 Worker | — | **後續**，不預建目錄；需要時新增 `app/discovery/` 與對應 domain |
| `infra/design_adapter/` | M08 程式碼生成 | — | **後續** |
| pgvector 檢索 | 跨專案檢索 | ADR-005 | **後續** |

### 結構規則

1. `domain/` 不得 import `app/`、`infra/`、`fastapi`、`celery`、`langgraph`、`litellm`、`playwright`。以 import 規則檢查（工具待確認）。
2. `app/` 只依賴 `domain/` 與 `app/ports/`；不直接 import `infra/`。具體實作由進入點組裝（依賴注入）。
3. 應用程式碼**不得直連模型供應商**，一律走 `app/ports` 的 ModelClient，由 `infra/model_client/` 依資料標籤路由（ADR-003）。
4. `infra/media/` 與 `infra/storage/` 的 raw 路徑只被 `workers/local_ai_worker.py` 載入；API 與通用 Worker 不得 import（05 §3.4.2、ADR-008）。
5. LangGraph 節點有副作用時，必須套用 `core/` 的冪等鍵工具（ADR-004 規則 6 的分層表）。
6. 跨上下文引用只經 `domain/shared/` 與 `domain/contracts/`，不互相 import 對方的 entities。

---

## 前端結構（React + TypeScript）

PRD 驅動的畫面以兩條路徑分組。打包工具、狀態管理與元件庫**待確認**（05 §1.4 只標「保留」）。

```plaintext
web/
├── src/
│   ├── app/                  # 路由、全域 provider
│   ├── features/             # 依使用者任務分，一個資料夾一個功能
│   │   ├── project/          # 建案、成員、0→1／1→100 入口
│   │   ├── test-plan/        # 原型與測試計畫（US-001）
│   │   ├── precheck/         # AI 預檢進度與結果（US-002）
│   │   ├── evidence/         # 真人觀察、證言定位、片段核可（US-003、US-010）
│   │   ├── redesign/         # 改版方案與核可（US-004）
│   │   ├── comparison/       # v1／v2 對照與決策（US-005）
│   │   ├── direction/        # 0→1 方向核可與第一個方案（US-008、US-009、US-011）
│   │   └── delivery/         # 報告、PRD、匯出（US-006）
│   ├── shared/               # 共用元件、API client、WebSocket hook
│   └── types/                # 與後端契約對應的型別（產生方式待確認）
├── public/
└── package.json
```

---

## 配置、部署與資料庫

```plaintext
configs/
├── model-routing.yaml        # 資料標籤 → 地端／外部模型（ADR-003）；未知標籤視同機敏
├── sandbox-allowlist.yaml    # 預檢可連線網域（ADR-007）；內容依專案核可
└── env/                      # dev／staging／prod 範例（不放秘密）

deploy/
├── docker-compose.yml        # 應用主機：web、api、worker、redis、litellm
├── docker-compose.sandbox.yml  # 隔離網路的 Playwright 沙箱
├── docker-compose.local-ai.yml # 受控地端：local-ai-worker、儲存掛載
└── docker/                   # 各映像 Dockerfile（api、worker、local-ai、web）

migrations/                   # 結構與 RLS 政策；遷移工具、Supabase CLI 與否待確認
```

- 秘密（模型金鑰、資料庫連線）只走環境變數或秘密管理，不放進 `configs/`（`.gitignore` 需排除 `.env*`）。
- `deploy/` 三個 Compose 檔對應 05 §5.1.1 的三個 Node；實際主機規格、地端 GPU 待確認。
- Supabase 資料所在地未確認（ADR-005）。若退回自管 PostgreSQL，只動 `infra/persistence/`、`migrations/` 與 `deploy/`。

---

## 測試結構

```plaintext
tests/
├── conftest.py               # 全域 fixtures
├── unit/                     # domain 與 app 純邏輯（不連資料庫、不呼叫模型）
│   ├── domain/
│   └── app/
├── contract/                 # Pydantic 契約：schema 版本、不可變性、證據引用必填（ADR-004）
├── integration/              # infra：Repository、Celery 冪等、LiteLLM 路由、沙箱白名單
└── features/                 # BDD 步驟定義，對應 docs/03_bdd/features/*.feature
    └── steps/
```

- `.feature` 檔本身維持在 `docs/03_bdd/features/`，不複製；步驟定義放 `tests/features/steps/`。BDD 執行器（pytest-bdd／behave 等）**待確認**。
- NFR-01 的「機敏內容送至外部模型次數為 0」以 `integration/` 的路由測試與處理紀錄檢查驗收，不靠人工巡視。
- 模型相關測試預設用固定回應的替身；真模型測試另標記，不進預設 CI。

---

## 文檔結構

沿用現有編號，不改名：

```plaintext
docs/
├── 01_business_requirements.md
├── 02_project_brief_and_prd.md
├── 03_behavior_driven_development_guide.md   # BDD 索引
├── 03_bdd/features/                          # 11 個 .feature
├── 04_adr/                                   # ADR-001~008 與索引
├── 05_architecture_and_design_document.md
├── 08_project_structure_guide.md             # 本文
├── prodcut_thinking.md、remand.md            # 原始評估稿（唯讀來源）
└── images/                                   # 文件圖片（有需要時建立）
```

---

## CI/CD

來源未載明，**待確認**。雛形期建議最小集合（假設，與 05 §5.2 一致）：

1. Lint 與 import 規則檢查（驗證結構規則 1–4）
2. `tests/unit` + `tests/contract`
3. 容器映像建置
4. `tests/integration`（需 Redis 與資料庫服務）與 `tests/features`

---

## 待確認事項

| 項目 | 說明 |
| :--- | :--- |
| 後端套件管理工具 | `pyproject.toml` 搭配 uv、Poetry 或 pip，來源未載明 |
| 前端打包與狀態管理 | 05 §1.4 僅「React + TypeScript 保留」 |
| 遷移工具 | Alembic、Supabase CLI 或其他，取決於 ADR-005 確認結果 |
| BDD 執行器 | 見 03 指南待確認事項 |
| 地端 AI Worker 的獨立依賴 | Whisper、pyannote 通常含大型依賴；是否獨立 `pyproject` 依賴群組或獨立映像，實作前確認 |
| 前後端契約型別產生 | 是否由 Pydantic 產出 OpenAPI／TypeScript 型別，待確認 |
| import 規則檢查工具 | 結構規則 1–4 的自動化方式 |
| 是否拆 monorepo 套件 | ADR-001 重評觸發前不拆；此處維持單一 Python 套件 |

## 演進原則

- 本結構是起點，目錄在第一個垂直切片（建議以 US-001 到 US-005 的 1→100 路徑）落地時校準。
- 頂層結構或分層目錄名變更需新增 ADR，並同步 05 §1.2.4、§1.3。
- 新增上下文時同步三處：`domain/<ctx>/`、`app/<ctx>/`、`infra/web/` 對應 router，以及本文對照表。
