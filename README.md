# Royee's Backend — InsightDock Alpha

**InsightDock 訪談研究工作台｜個人開發成果、後端架構與技術整合參考**

![Status](https://img.shields.io/badge/status-Alpha-orange)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB)
![FastAPI](https://img.shields.io/badge/FastAPI-backend-009688)
![Tests](https://img.shields.io/badge/tests-143%20cases-blue)
[![Template License](https://img.shields.io/badge/template%20license-MIT-green)](LICENSE)

> **專案定位：** 此 Repository 為 Royee 先前開發的 InsightDock  後端Alpha 版本，保留既有程式、API 設計、調度流程、測試及整合文件，供 AIPE05 第四組成員技術參考與未來功能擴充使用。小組已有可運行的版本；本倉庫不是小組正式版，也不代表小組目前的交付版本。若要整合其中的功能，則待小組討論。

## 目錄

- [專案簡介](#專案簡介)
- [系統架構](#系統架構)
- [功能與實作狀態](#功能與實作狀態)
- [快速開始](#快速開始)
- [API 與整合入口](#api-與整合入口)
- [自動化測試](#自動化測試)
- [專案結構](#專案結構)
- [已知限制與後續擴充](#已知限制與後續擴充)
- [授權與來源](#授權與來源)

## 專案簡介

- **訪談資料處理**：上傳錄影／音訊、背景處理、轉錄、說話者分離、個資遮蔽、摘要與話題分類。
- **研究成果審核**：每條分析結果保留逐字稿段落 ID，由研究員採納、修改或駁回；報告優先使用核准的草稿。
- **三模型輔助**：模擬受訪者、AI 訪談主持、附來源的研究報告草稿。
- **#0 Orchestrator（Royee 負責的調度模組）**：以 LangGraph 管理研究任務、派工、資料分級、模型路由、預算與真人把關點。
- **整合契約**：FastAPI OpenAPI 規格、Notebook、Supabase SQL 草稿及 OpenDesign client。

技術基礎：Python 3.11+（建議 3.12）、FastAPI、Pydantic v2、Uvicorn、LangGraph、HTTPX、Pytest。預設不需要外部模型金鑰、GPU 或資料庫；資料存在記憶體，錄影／音訊檔儲存在本機。

## 系統架構

以下為目前程式的主要模組與資料流。虛線表示選用的外部整合或尚未接線的目標，不代表已完成正式部署。

```mermaid
flowchart TD
    UI["前端／串接方／Swagger UI"] --> API["FastAPI · app/main.py"]
    API --> AUTH["角色驗證 · auth.py"]
    API --> IV["訪談與隱私 API"]
    API --> AI["三模型 API"]
    API --> ORCH["#0 Orchestrator API"]

    subgraph Interview["訪談批次處理"]
        IV --> BG["上傳檔案／BackgroundTasks"]
        BG --> TR["轉錄 · 預設 Mock"]
        TR --> DI["語者分離 · 預設 Mock"]
        DI --> RED["規則遮蔽個資"]
        RED --> ANA["分析與引用 ID 檢查"]
        ANA --> REV["研究員確認 Findings"]
        REV --> REPORT["客戶報告"]
        IV --> COV["訪綱漏問檢核"]
    end

    subgraph Assist["三模型服務"]
        AI --> M1["#1 模擬受訪者"]
        AI --> M2["#2 AI 訪談主持"]
        AI --> M3["#3 報告草稿"]
        REV --> M3
        M3 --> HR["研究員審核草稿"]
        HR --> REPORT
    end

    ANA --> LLM["LLM Provider · 預設 Fake"]
    COV --> LLM
    M1 --> LLM
    M2 --> LLM
    M3 --> LLM
    LLM -.-> REAL["OpenAI 相容模型（尚未啟用）"]

    subgraph Workflow["獨立的 #0 調度流程"]
        ORCH --> LG["LangGraph／真人把關"]
        LG --> DISP["資料分級、派工、預算、用量"]
        DISP --> REG["AGENT_HANDLERS · 多數 Mock"]
        DISP --> GW["ModelGateway · 回傳 None"]
        GW -.-> MODELS["地端／雲端模型（待接線）"]
    end

    IV --> MEM["訪談 MemoryStore"]
    AI --> MS["模型會話／草稿 MemoryStore"]
    LG --> CP["InMemorySaver／研究任務記憶體狀態"]
    BG --> DISK["本機 storage/"]
    MEM -.-> DB["Supabase／Storage（待整合）"]
    MS -.-> DB
    CP -.-> DB

    REG -.-> OD["獨立 OpenDesign Client（待正式工作流接線）"]
    OD -.-> DAEMON["OpenDesign 外部服務"]
```

**注意：** #0 調度套件目前不直接匯入或呼叫三模型的正式業務模組；其下屬任務以註冊表替換。三模型 API 是另一條已掛載至 FastAPI 的功能路徑，兩者不可視為已完成端到端 Agent 整合。

### #0 研究流程

```mermaid
flowchart TD
    S["開案：新構想／既有產品"] --> E{"起始類型"}
    E -->|新構想| D["0 → 1：任務拆解、痛點、情境、競品、問卷"]
    D --> Q["真人：專家問卷"]
    Q --> C["概念、Roadmap、證據矩陣"]
    C --> R{"真人：Roadmap 決策"}
    R -->|轉向／補證| D
    R -->|停止| END["結案"]
    R -->|推進| H["跨階段交接"]
    E -->|既有產品| H
    H --> T["1 → 100：Demo、內測、測試計畫與版本"]
    T --> U["真人：易用性測試"]
    U --> A["分析報告、多版方案、難度評估"]
    A --> P["真人：選定方案"]
    P --> I["介面改版、HTML 原型、同條件複測"]
    I --> AD{"真人：採用決策"}
    AD -->|退回改版| A
    AD -->|不採用| DEC["決策報告"]
    AD -->|採用| F["結案報告與 PRD"]
    F --> O["真人：登錄上線成效"]
    O --> END
    DEC --> END
```

流程節點、暫停／續跑及審核條件已實作；節點產出的研究內容多為示範資料，複測節點也不能取代真人實測。

## 功能與實作狀態

下表的「已實作」指 Alpha 中確有執行邏輯，不等同正式環境已上線或實際模型效能已驗證。

| 模組 | Alpha 當前行為 | 正式整合／替換方向 |
| --- | --- | --- |
| API、輸入驗證、CORS | 已實作 FastAPI 路由與 Pydantic 資料格式 | 與小組正式前端、API 合約對齊 |
| 檔案上傳及工作進度 | 已實作本機儲存與 BackgroundTasks；回傳 job ID，供前端輪詢 | Supabase Storage、持久化工作佇列 |
| 轉錄／說話者分離 | **Mock**：讀取虛構的 `sample_transcript.json`，而非辨識上傳內容 | 已有 faster-whisper、pyannote 可選實作，需安裝、設定及實測 |
| 個資遮蔽 | **規則版實際運作**：姓名（已知姓名）、手機、市話、身分證／居留證、Email 等；CKIP NER、FFmpeg 靜音為選用 | 補強地址、機構、口語個資等辨識，評估召回率 |
| 摘要、話題分類、漏問檢核 | **規則版**：關鍵字分類、bigram 比對；保留來源 ID | 已有 LLM 介面，但目前總開關關閉 |
| Findings 與客戶報告 | 已實作採納／修改／駁回、僅分享已確認結論及遮蔽後引用；可優先顯示核准草稿 | 補強語意證據驗證、版本及稽核 |
| #1 模擬受訪者 | API 已實作；預設規則／示範回覆，需合成角色 persona | 驗證真模型回覆品質 |
| #2 AI 訪談主持 | API 已實作；預設依 outline 逐題問 | 驗證真模型追問能力 |
| #3 報告草稿 | API 已實作；預設由核准 Findings 排版、限制引用並標示生成來源 | 驗證真模型生成品質及證據支持程度 |
| #0 調度 Agent | **流程控制已實作**：真人閘門、路由選擇、預算帳本、逾時、重試、人工補結果及重複提交防護；下屬多數 handler 為 **Mock** | 註冊正式 Agent handler，接回 ModelGateway 並驗證真模型與費用行為 |
| OpenDesign | 獨立 Python client 已實作提交、輪詢、下載及檔案檢查；預設禁止提交，測試用 Mock HTTP | 確認審核觸發點、背景工作儲存及 daemon 接線 |
| 登入與資料存取 | 角色檢查及 Supabase HS256 JWT 驗證路徑已實作；預設開發模式不驗證登入 | 啟用真正登入、落實資料所有權及 RLS |
| 資料保存 | 訪談、工作、對話、草稿及研究任務狀態主要存記憶體；錄影／音訊存本機。保存期限清理 API 已實作 | Supabase SQL／RLS 設計待落地，清理需外部排程 |

### 關於生成來源與隱私

- `Finding.generator`、`CoverageResponse.generator`、模型訊息及草稿的 `generator` 可區分 `rule` 與 `llm`；分析降級原因可從 `Job.warnings` 讀取。#0 的派工紀錄另含 `generator`（例如 `mock`、`manual`）、路由與估算成本。
- 訪談後批次管線先遮蔽再分析，`_validated_findings()` 只保留存在於該場訪談的段落 ID；沒有有效引用的結果會被捨棄。**ID 有效不代表引文語意確實支持結論**，不能宣稱已完成引用品質評估。
- 報告草稿只取已核准 Findings 所引用的段落；若核准後引用的 Finding 被撤回，客戶報告會退回顯示仍已確認的結論，而非繼續展示該草稿。
- 遮蔽與角色限制屬 Alpha 安全機制，不是完整的隱私保證。例如漏問檢核若收前端傳入的即時逐字稿，沒有在該路由再次遮蔽；正式接 LLM 前應先處理此輸入及其他可含個資的欄位。開發環境只使用虛構或充分去識別化的測試資料。

## 快速開始

### 1. 取得程式碼

```bash
git clone https://github.com/royee0503/AIPE05-Group4-InsightDock.git
cd AIPE05-Group4-InsightDock/insightdock-backend
python --version
```

後端套件需要 **Python 3.11 以上**（建議 3.12，包含 `httpx2` 的版本要求）。Python 3.10 不適用於整套後端環境。

### 2. 建立虛擬環境並啟動

Windows PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

若 PowerShell 無法執行啟用腳本，可直接使用虛擬環境的 Python，不需變更系統執行原則：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

macOS／Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

首次安裝依賴需要網路。啟動後：

| 入口 | 用途 |
| --- | --- |
| [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) | Swagger UI：互動式 API 測試 |
| [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health) | 健康檢查：服務及部分模型、驗證設定 |
| [http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json) | 即時 OpenAPI 規格 |

`/health` 的 `llm_provider` 只是環境設定值；仍需查看 `llm/registry.py` 的 `LLM_CONNECTED` 與 #0 的 ModelGateway，才能確定是否真正呼叫模型。

### 3. 開發模式設定（選用）

不建立 `.env` 也可啟動。需要調整設定時，於 `insightdock-backend/` 建立：

```powershell
# Windows PowerShell；已有 .env 時請勿覆蓋
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

```bash
# macOS／Linux；已有 .env 時請勿覆蓋
[ -f .env ] || cp .env.example .env
```

主要預設：

| 設定 | 預設／注意事項 |
| --- | --- |
| `USE_FAKE_TRANSCRIBE`、`USE_FAKE_DIARIZE` | `true`：使用示範逐字稿和說話者 |
| `USE_CKIP_NER` | `false`：規則遮蔽仍會執行 |
| `LLM_PROVIDER` | `fake`；程式內 `LLM_CONNECTED=False` 優先阻止真模型 |
| `AUTH_DISABLED` | `true`：僅開發；`X-Dev-Role` 未指定時為 researcher |
| `STORAGE_DIR`、`RETENTION_DAYS` | `storage`、90 天 |
| `MUTE_AUDIO` | `false`：不產生個資片段靜音版本 |
| `ORCH_BUDGET_USD`、`ORCH_TASK_TIMEOUT` | 5 美元預設預算、120 秒任務逾時 |
| `ORCH_BACKGROUND_JOBS` | `false`：#0 預設等待工作完成或暫停；設為 true 可輪詢進度 |
| `CORS_ORIGINS` | 無環境設定時為 `*`；範例檔設定 localhost:5173、localhost:3000 |

這裡的「無外部模型」是乾淨環境下的預設設定；若環境已有相關變數，需先確認實際值。勿將 `.env`、Access Token、錄影或機敏資料提交到 Git。

### 4. 示範訪談主流程

使用 Swagger UI（`X-Dev-Role: researcher`）：

1. 呼叫 `POST /api/interviews`；例如 body 使用 `{"title":"購物車訪談 Demo","outline":["結帳有什麼困難？"],"participant_names":[]}`。
2. 將回傳的訪談 ID 帶入 `POST /api/interviews/{interview_id}/recording`，以 multipart 欄位 `file` 上傳測試檔案（如 `.wav`／`.mp4`）。
3. 用 `GET /api/jobs/{job_id}` 查詢，待 `status=done` 後讀取逐字稿及 Findings。
4. 使用 `PATCH /api/findings/{finding_id}`，body 為 `{"action":"accept"}`，或依需求修改／駁回。
5. 可建立並審核報告草稿，再切換 `X-Dev-Role: client` 呼叫客戶報告 API，確認核准結果及引用。

Mock 模式下輸出是內建範例內容，不代表測試錄影已經過真實語音辨識。也可在後端資料夾用：

```bash
# #0 全流程示範：假資料，不呼叫模型
python -m app.agents.agent_00_orchestrator
```

更多流程請參考 [Demo Notebook](insightdock-backend/notebooks/demo.ipynb) 與 [後端詳細說明](insightdock-backend/README.md)。

## API 與整合入口

### 訪談、資料處理與隱私

| Method / Endpoint | 功能與角色 |
| --- | --- |
| `POST /api/interviews` | 建立訪談（researcher） |
| `GET /api/interviews/{interview_id}` | 訪談資料（researcher、team） |
| `POST /api/interviews/{interview_id}/recording` | 上傳錄影／音訊（researcher，HTTP 202） |
| `GET /api/jobs/{job_id}` | 工作進度（researcher、team） |
| `GET /api/interviews/{interview_id}/transcript` | 研究員看原文、團隊看遮蔽後逐字稿 |
| `GET /api/interviews/{interview_id}/findings` | 待確認與已確認的分析結果（researcher、team） |
| `PATCH /api/findings/{finding_id}` | accept／edit／reject（researcher） |
| `GET /api/interviews/{interview_id}/report` | 客戶版核准結論與遮蔽後引用（三種角色） |
| `POST /api/interviews/{interview_id}/coverage-check` | 漏問檢核（researcher、team） |
| `POST /api/redact` | 個資遮蔽（researcher） |
| `POST /api/admin/retention/run` | 手動觸發到期訪談清理（researcher；目前沒有自動排程） |

### 三模型：會話與報告草稿

| Method / Endpoint | 功能與角色 |
| --- | --- |
| `POST /api/model-sessions` | 建立 `respondent`（需 persona）或 `interviewer`（需 outline）會話（researcher、team） |
| `GET /api/model-sessions/{session_id}` | 取得會話與訊息（建立者） |
| `POST /api/model-sessions/{session_id}/turns` | 傳送一回合訊息（建立者） |
| `POST /api/model-sessions/{session_id}/close` | 結束會話，之後唯讀（建立者） |
| `POST /api/interviews/{interview_id}/report-drafts` | 以已核准 Findings 產生草稿（researcher） |
| `GET /api/report-drafts/{report_id}` | 讀取草稿（建立者） |
| `PATCH /api/report-drafts/{report_id}` | edit／approve／reject 草稿（建立者） |

### #0 調度 Agent

以下 11 支 API 皆限 researcher；研究任務由建立者操作。路徑以 `/api/research-runs` 為前綴。

| Method / 相對路徑 | 功能 |
| --- | --- |
| `POST /api/research-runs` | 建立研究任務 |
| `GET /{run_id}` | 查詢狀態、目前節點、等待中的真人把關點及用量 |
| `POST /{run_id}/questionnaire` | 專家問卷 |
| `POST /{run_id}/roadmap-decision` | Roadmap 決策 |
| `POST /{run_id}/usability-test` | 真人易用性測試結果 |
| `POST /{run_id}/plan-selection` | 選定改版方案 |
| `POST /{run_id}/adoption-decision` | 採用決策 |
| `POST /{run_id}/outcome` | 上線成效 |
| `POST /{run_id}/retry` | 重試失敗節點 |
| `POST /{run_id}/manual-result` | 人工補上結果 |
| `PUT /{run_id}/budget` | 調整預算 |

完整路徑、欄位與錯誤碼以 [API 規格](insightdock-backend/docs/openapi.json) 及 [路由說明](insightdock-backend/app/routers/README.md) 為準。

### 前端／API 合約

- [OpenAPI JSON](insightdock-backend/docs/openapi.json)：可匯入 Postman 或產生 TypeScript 型別。
- [API Contract](insightdock-backend/notebooks/API_CONTRACT.md)：前端串接說明與變更紀錄。
- [整合架構 Notebook](insightdock-backend/notebooks/InsightDock_整合架構.ipynb)：架構提案與交接。
- [三模型實作說明](insightdock-backend/notebooks/THREE_AGENT_IMPLEMENTATION.md)：三模型構想與規格討論參考。

修改 schemas 或 routers 後，於後端資料夾執行下列指令；刻意變更 API 合約時需同步測試與通知串接方：

```bash
python course_utils/export_openapi.py --check
python course_utils/export_openapi.py
```

### 其他 Agent 接入 #0

入口：[Orchestrator 模組說明](insightdock-backend/app/agents/agent_00_orchestrator/README.md)、
[任務註冊表 registry.py](insightdock-backend/app/agents/agent_00_orchestrator/registry.py)、
[任務與資料規格 schemas.py](insightdock-backend/app/agents/agent_00_orchestrator/schemas.py)。

在自己的模組提供 `(ctx: AgentContext) -> dict` 的 handler，回傳欄位須符合對應 Mock 的契約。例如：

```python
from app.agents.agent_00_orchestrator import AgentContext

def my_pain_points(ctx: AgentContext) -> dict:
    result = ctx.ask("整理研究痛點", {"question": ctx.state["question"]})
    if result is None:
        return {"summary": "示範資料", "items": [], "evidence_type": "market_data"}
    return {
        "summary": result.get("summary", ""),
        "items": result.get("items", []),
        "evidence_type": "market_data",
    }
```

與 #0 負責人確認再於 `AGENT_HANDLERS` 將對應任務（例如 `pain_points`）替換為自有 handler。只讀取 `ctx.state`，不要直接修改狀態；模型呼叫應透過 `ctx.ask()`，以保留調度管控設計。

目前 `ctx.ask()` 一律回傳 `None`。將一般 LLM provider 的 `LLM_CONNECTED` 改為 `True` **不會自動接通 #0**；必須另外依 Orchestrator README 接回 ModelGateway 與例外處理，並替換業務 Mock。公開／內部資料的雲端路由及機敏資料的地端路由、預算控制均需再以真實整合環境驗證。

### 換接真模型（選用、非預設）

需要時才安裝較重的模型依賴，並依實際平台與 GPU／模型版本確認相容性：

```bash
python -m pip install -r requirements-ml.txt
```

| 模組 | 整合入口與設定 |
| --- | --- |
| Whisper | `app/pipeline/transcribe.py`；`USE_FAKE_TRANSCRIBE=false`、`WHISPER_MODEL`、`WHISPER_DEVICE` |
| pyannote | `app/pipeline/diarize.py`；`USE_FAKE_DIARIZE=false`、`HF_TOKEN`，先接受所需 Hugging Face 模型條款 |
| CKIP、音訊靜音 | `USE_CKIP_NER=true`；安裝 ffmpeg 並設 `MUTE_AUDIO=true` |
| 一般 LLM | [llm/README.md](insightdock-backend/llm/README.md)；需在本機開發版本將 `LLM_CONNECTED=True`，再設 `LLM_PROVIDER=openai_compatible` 和 `CLOUD_BASE_URL`、`CLOUD_MODEL`、`CLOUD_API_KEY`（舊 `LLM_*` 名稱亦可且優先） |
| #0 模型 | 依 #0 README 接回 ModelGateway；地端可設定 `LOCAL_BASE_URL`、`LOCAL_MODEL` 等，不可把機敏工作退回雲端 |
| 登入及資料庫 | [Supabase 說明](insightdock-backend/supabase/README.md)；`AUTH_DISABLED=false`、`SUPABASE_JWT_SECRET`，前端傳 `Authorization: Bearer <access_token>`；資料持久化需另外實作 |

真正語者分離回傳的名稱如 `SPEAKER_00`，需要研究員映射為主訪／副訪／受訪者；現行漏問及分類規則依角色名稱判斷。開啟模型前應先審查資料是否適合送至外部服務，並使用去識別化測試資料。

### OpenDesign 原型生成

[OpenDesign client](insightdock-backend/app/agents/open_design_client.py) 已實作獨立 HTTP client；詳細接線方式見 [OpenDesign 整合文件](insightdock-backend/docs/open_design_integration.md)。

- `OpenDesignClient(OpenDesignConfig.from_env())`：載入 daemon 設定。
- `submit_report(report_text, client_request_id=...)`：提交去識別化報告，取得 run ID。
- `get_run(run_id)`、`wait_for_prototype(run_id)`：續查、輪詢、下載並驗證 HTML。
- `OD_ALLOW_SUBMISSION` 預設為 `0`，即使已設定憑證也不會提交。正式接線並獲授權後才設為 `1`，另需依文件設定專案、Agent 及 daemon 權限。

目前沒有掛載專用的 OpenDesign API，也未由 #0 或 #3 正式報告審核流程自動觸發。Mock 測試不代表已驗證外部 daemon 真實產出。

## 自動化測試

依 [測試說明](insightdock-backend/tests/README.md)，現有共 **143 項測試案例**（含參數化案例），預設使用 Fake／Stub LLM、測試用 HTTP 回覆及開發角色，不需要真模型、資料庫或 API 金鑰。

在 `insightdock-backend/`、啟用虛擬環境後執行：

```bash
python -m pytest
python -m pytest -v
python -m pytest tests/test_agent_0.py
python -m pytest tests/test_openapi.py
python -m pytest -k budget
```

Windows 亦可直接執行 `.\.venv\Scripts\python.exe -m pytest`。

**目前文件記載的預期結果（不是本次重跑紀錄）：**

```text
141 passed, 2 skipped
```

兩個預期跳過的測試在 `test_agent_0.py`，以 `LLM_CONNECTED=False` 為 skip 條件：

- `test_local_failure_never_falls_back_to_cloud`
- `test_cloud_planner_uses_llm_and_records_estimated_cost`

待 #0 真正接回模型 gateway 並開啟 LLM 後，應恢復執行、確認其行為，而非僅修改開關就宣稱通過。

| 測試檔案 | 案例數 | 驗證重點 |
| --- | ---: | --- |
| `test_agent_0.py` | 27 | 調度流程、真人把關、路由、預算、狀態與防呆 |
| `test_ai_models.py` | 20 | 三模型會話、草稿、來源引用與審核 |
| `test_analyze.py` | 4 | 引用 ID 檢查、LLM 失敗降級 |
| `test_api.py` | 6 | 訪談 Demo 主流程 |
| `test_llm_provider.py` | 17 | JSON 解析、錯誤處理、重試與相容介面 |
| `test_open_design_client.py` | 53 | OpenDesign 提交、輪詢、下載、安全條件（Mock HTTP） |
| `test_openapi.py` | 3 | 程式與 OpenAPI 合約一致性 |
| `test_permissions.py` | 8 | 角色權限與審核閘門 |
| `test_redact.py` | 5 | 個資遮蔽規則 |
| **合計** | **143** | |

請保留測試及 `conftest.py`。若 API 有意更動，更新合約及測試；若個資或權限測試失敗，應優先處理。這些測試主要驗證程式行為與整合契約，不能替代真模型效果、引文語意或正式部署安全驗證。

## 專案結構

```text
AIPE05-Group4-InsightDock/
├── README.md                         # 專案入口
├── LICENSE                           # 原模板授權及 attribution
├── .claude/                          # Claude Code 開發配置
├── VibeCoding_Workflow_Templates/      # 工程文件模板
├── docs/                             # 專案相關文件
└── insightdock-backend/
    ├── .env.example                  # 環境設定範例
    ├── requirements.txt              # 基本套件
    ├── requirements-ml.txt           # 選用模型依賴
    ├── app/
    │   ├── main.py                   # FastAPI 入口
    │   ├── config.py                 # 環境設定
    │   ├── auth.py、schemas.py、store.py
    │   ├── routers/                  # 訪談、隱私、三模型、#0
    │   ├── pipeline/                 # 轉錄、語者、遮蔽、分析、漏問
    │   └── agents/
    │       ├── agent_00_orchestrator/ # #0 調度、派工、真人把關
    │       ├── agent_1_role_play.py
    │       ├── agent_2_interview_host.py
    │       ├── agent_3_report_generator.py
    │       └── open_design_client.py
    ├── llm/                          # 可替換 LLM Provider
    ├── supabase/                     # SQL schema 與 RLS 設計草稿
    ├── docs/                         # OpenAPI、OpenDesign 整合
    ├── course_utils/                  # OpenAPI 匯出與合約檢查
    ├── notebooks/                    # Demo／整合設計／API Contract
    ├── sample_data/                  # 虛構訪談資料
    └── tests/                        # 143 項測試案例
```

## 已知限制與後續擴充

此 Alpha 適合作為技術參考及本機開發驗證，不宜直接對外部署或處理真實受訪者資料。後續如需採用，可與小組確認下列事項，而非重複開發已完成的正式功能：

- [ ] 將訪談、會話、報告、研究任務及流程 checkpoint 持久化，對接正式資料庫與 Storage，驗證 RLS／資料所有權。
- [ ] 引入持久化工作佇列、重啟恢復、監控、進度推播與定期清理；目前到期清理依記憶體訪談索引執行，不能保證重啟後的本機檔案皆可追蹤刪除。
- [ ] 接上正式模型與各下屬 Agent，實測雲端／地端資料分級路由、成本、錯誤與逾時行為。
- [ ] 評估語音轉錄字錯率、遮蔽召回率、分析引用語意支持度、真人複測及報告重審機制；不得把目標指標寫成已達成。
- [ ] 確認 OpenDesign 的任務觸發、持久化、權限及隔離預覽。
- [ ] 完成正式部署前的安全審查（登入、CORS、上傳檔案大小／格式、個資、租戶隔離與資料生命週期）。

預測遊戲、測試關卡與即時 Web Speech API 等前端功能不經此 Alpha 後端；本倉不宣稱包含小組完整產品。

## 授權與來源

本 Repository 保留原有 **Claude Code Godzilla（v6.1-poc）** 開發配置模板及 **MIT License**。原授權檔中的著作權標示為：

> Copyright (c) 2024 Claude Code Universal Template

原模板包含 VibeCoding Workflow Templates、Claude Code Subagent System，以及受 Linus Torvalds 開發哲學啟發的工程原則。保留 [LICENSE](LICENSE) 內的原有著作權、授權與 attribution；使用、修改或再散布時仍應保留相應授權聲明，其他第三方元件依其個別授權辦理。

- [本倉原始模板 README（改寫前快照）](https://github.com/royee0503/AIPE05-Group4-InsightDock/blob/84668e08c8f4866d59e70bd2da3d7434e1adff5d/README.md)
- [課程相關來源：Zenobia000/ai-product-design](https://github.com/Zenobia000/ai-product-design)
- [原模板配置與使用說明](.claude/README.md)
- [OpenDesign 上游專案](https://github.com/nexu-io/open-design)

模板來源與授權保留不表示模板作者或課程方對本 Alpha 提供背書。InsightDock Alpha 的定位為 Royee 的個人後端開發成果及小組參考版本。

---

**文件校對基準：** [`main` @ `84668e0`](https://github.com/royee0503/AIPE05-Group4-InsightDock/commit/84668e08c8f4866d59e70bd2da3d7434e1adff5d)（2026-12-21）。功能狀態依該快照的程式碼、後端說明及測試文件整理；143 項測試為靜態案例計數，預期通過／跳過數依測試文件，並非新執行結果。
