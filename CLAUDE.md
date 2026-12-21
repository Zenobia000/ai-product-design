# Royee's Backend — InsightDock Alpha

> Agent Development & Integration Guide
>
> 此文件提供 Claude Code、Codex 及其他 AI Coding Agent 專案理解、開發維護與跨分支整合所需的技術指引。

## 1. 專案定位（Project Context）

| 項目 | 說明 |
|---|---|
| 專案 | InsightDock Alpha |
| 來源 | Zenobia000/ai-product-design |
| 分支 | `royee/backend` |
| 後端負責人 | Royee (@royee0503) |
| 主要責任 | #0 Orchestrator、後端架構及 API 整合 |
| 目前狀態 | Alpha / Integration Candidate |
| 程式碼目錄 | `insightdock-backend/` |

本分支保留 Royee 先前開發的 InsightDock Alpha 後端程式碼、調度流程、API 契約與自動化測試，供 AIPE05 第四組技術參考及後續整合。

小組目前已有可運行的版本，因此：

- 本分支不是小組正式交付版本。
- 本分支不宣稱取代其他組員的實作。
- 本分支提供可供評估與重用的技術成果。
- 是否採用本分支的架構或功能，由小組共同決定。

**在重新開發相同或相似功能之前，應先檢查本分支是否已有可重用的實作，並評估與目標系統的相容性。**

不得僅因功能存在於本分支，就認定其優於其他版本或必須予以採用。

## 2. Agent 工作原則

接手本分支時：

1. 先確認工作範圍、目前分支及工作樹狀態。
2. 閱讀現有 README、程式碼、API 契約及測試。
3. 區分已實作功能、Mock 功能及未完成事項。
4. 若目標為跨分支整合，先分析來源與目標架構。
5. 優先重用符合需求的既有模組，避免不必要的重複開發。
6. 採用最小必要變更，保護其他組員的開發成果。
7. 重大架構決策、破壞性操作與正式整合，必須經真人確認。
8. 不得將未執行的測試描述為已通過。

本分支仍保留原 Claude Code Godzilla 開發配置。請遵循現有工程規則及適用的 Skills：

- [.claude/CLAUDE.md](.claude/CLAUDE.md)
- [.claude/rules/golden-rules.md](.claude/rules/golden-rules.md)
- [.claude/rules/git-workflow.md](.claude/rules/git-workflow.md)
- [.claude/skills/INDEX.md](.claude/skills/INDEX.md)
- [.claude/PLAYBOOK.md](.claude/PLAYBOOK.md)

原始模板與授權應予以保留。使用者明確限制操作範圍時，以該限制為準，不自動擴大為提交、推送、開 PR 或合併。

## 3. 文件閱讀順序（Context Loading）

不需要在每次工作時讀取全部文件，應依任務範圍載入相關內容。

| 任務 | 優先閱讀 |
|---|---|
| 理解專案定位 | [README.md](README.md) |
| 啟動與維護後端 | [後端 README](insightdock-backend/README.md) |
| 整合 #0 Orchestrator | [Orchestrator README](insightdock-backend/app/agents/agent_00_orchestrator/README.md) |
| 前端串接 | [API Contract](insightdock-backend/notebooks/API_CONTRACT.md) |
| API 規格 | [OpenAPI](insightdock-backend/docs/openapi.json) |
| 路由責任 | [Router README](insightdock-backend/app/routers/README.md) |
| LLM 串接 | [LLM README](insightdock-backend/llm/README.md) |
| 自動化測試 | [Tests README](insightdock-backend/tests/README.md) |
| OpenDesign 整合 | [OpenDesign 指南](insightdock-backend/docs/open_design_integration.md) |
| 資料庫設計 | [Supabase README](insightdock-backend/supabase/README.md) |
| Demo | [Demo Notebook](insightdock-backend/notebooks/demo.ipynb) |

若文件與實際程式碼不一致，應指出差異。不得以過時文件或 AI 推論取代已確認的需求與技術決策。

## 4. 後端架構（Backend Architecture）

主要技術：Python 3.11+（建議 Python 3.12）、FastAPI、Pydantic v2、Uvicorn、LangGraph、HTTPX、Pytest。

主要目錄：

```text
insightdock-backend/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── auth.py
│   ├── schemas.py
│   ├── store.py
│   ├── routers/
│   ├── pipeline/
│   └── agents/
│       ├── agent_00_orchestrator/
│       ├── agent_1_role_play.py
│       ├── agent_2_interview_host.py
│       ├── agent_3_report_generator.py
│       └── open_design_client.py
├── llm/
├── supabase/
├── docs/
├── course_utils/
├── notebooks/
├── sample_data/
├── tests/
├── requirements.txt
└── requirements-ml.txt
```

系統入口為 `app/main.py`，目前已掛載 `interviews.router`、`privacy.router`、`ai_models.router`、`orchestrator.router`。

## 5. #0 Orchestrator

`app/agents/agent_00_orchestrator/` 是本分支的主要調度模組。

#0 的主要責任：

- 研究問題拆解與任務規劃。
- 下屬 Agent 註冊與派工。
- 0→1 研究流程、1→100 測試與改版流程。
- 成果交付與上線成效紀錄。
- Human-in-the-loop 真人把關。
- 資料分級與模型路由選擇。
- 預算控管與用量紀錄。
- 任務失敗、重試及人工補上結果。
- 任務狀態與重複提交防護。

#0 負責調度，不應取代其他 Agent 的正式業務邏輯。

### 核心模組

| 檔案 | 責任 |
|---|---|
| `agent.py` | ResearchWorkflow、任務生命週期 |
| `dispatcher.py` | 任務派發、逾時及失敗處理 |
| `registry.py` | Agent handler 註冊表 |
| `router.py` | 資料分級、ModelGateway、AgentContext |
| `planner.py` | 研究任務拆解 |
| `model_selector.py` | 模型與成本選擇 |
| `budget.py` | 預算、成本估算及用量帳本 |
| `approval.py` | 真人把關、回覆驗證 |
| `aggregator.py` | 任務結果彙整 |
| `state.py` | 流程狀態與任務資料 |
| `schemas.py` | 任務規格與 API 資料契約 |
| `mock_agents.py` | 下屬 Agent 示範資料 |
| `workflows/` | LangGraph 流程定義 |

### 流程架構

```mermaid
flowchart TD
    API[Research Run API] --> ORCH[ResearchWorkflow]
    ORCH --> GRAPH[LangGraph Workflows]
    GRAPH --> DISPATCH[TaskDispatcher]
    DISPATCH --> ROUTER[Data Classification]
    ROUTER --> MODEL[Model Selection]
    MODEL --> BUDGET[Budget Check]
    BUDGET --> REGISTRY[Agent Handler Registry]
    REGISTRY --> HANDLER[Registered Agent Handler]
    HANDLER --> AGG[Result Aggregation]
    GRAPH --> HUMAN[Human Approval Gate]
    HUMAN --> GRAPH
```

目前 ModelGateway 尚未接通實際 LLM。此架構不可視為已完成正式模型調度或正式部署的證據。

## 6. 其他 Agent 整合契約

其他 Agent 不需要直接修改 #0 的核心調度邏輯。應透過 `registry.py` 的 `AGENT_HANDLERS` 註冊對應的業務函式。

函式簽章：`(ctx: AgentContext) -> dict`

整合範例：

```python
from app.agents.agent_00_orchestrator import AgentContext


def my_pain_points(ctx: AgentContext) -> dict:
    result = ctx.ask(
        "整理研究問題中的使用者痛點",
        {"question": ctx.state["question"]},
    )

    if result is None:
        return {
            "summary": "示範資料",
            "items": [],
            "evidence_type": "market_data",
        }

    return {
        "summary": result.get("summary", ""),
        "items": result.get("items", []),
        "evidence_type": "market_data",
    }
```

經模組負責人確認後，可替換對應 handler：

```python
AGENT_HANDLERS["pain_points"] = my_pain_points
```

### 整合規則

- Handler 必須回傳 `dict`，欄位符合對應任務契約。
- 參考 `schemas.py`、`mock_agents.py` 與 `aggregator.py`。
- `ctx.state` 應視為唯讀，不得修改其內容，包含巢狀資料。
- #0 管理的模型呼叫應統一透過 `ctx.ask()`。
- 不得自行繞過模型路由、預算控管或真人審核。
- 避免在各 Agent 間建立循環依賴。
- 不得將 Mock handler 宣稱為正式業務實作。
- 變更任務契約前，應與相關模組負責人確認。

注意：目前 `ctx.ask()` 會因 ModelGateway 尚未接線而回傳 `None`。

## 7. 已實作與未完成事項

| 模組 | 目前狀態 |
|---|---|
| FastAPI 路由 | 已實作 |
| LangGraph 調度流程 | 已實作，可使用示範資料執行 |
| 真人把關機制 | 已實作 |
| 任務註冊表 | 已實作 |
| 資料分級與模型選擇 | 已實作相關規則 |
| 預算帳本 | 已實作估算與控管邏輯 |
| #0 ModelGateway | 尚未接通實際模型 |
| 下屬 Agent handlers | 多數為 Mock |
| 模擬受訪者、訪談主持、報告草稿 | 已有 API 與規則版實作 |
| 訪談轉錄 | 預設 Mock，可選用 Whisper |
| 說話者分離 | 預設 Mock，可選用 pyannote |
| 個資遮蔽 | 已有規則版實作 |
| 引用段落 ID 驗證 | 已實作 |
| 引用語意支持度驗證 | 尚未完成 |
| OpenDesign Client | 已實作獨立 Client，尚未正式接入流程 |
| 資料庫持久化 | 尚未完成 |
| Supabase Schema / RLS | 設計草稿，待正式落地 |
| 正式部署與安全驗證 | 尚未完成 |

特別注意：

1. `llm/registry.py` 的 `LLM_CONNECTED=False` 是一般 LLM provider 的總開關。
2. #0 的 `ModelGateway.chat_json()` 目前直接回傳 `None`。
3. 將 `LLM_CONNECTED` 改成 `True` 不會自動完成 #0 模型整合。
4. 訪談資料、會話、報告草稿及研究任務主要存在記憶體。
5. LangGraph 預設使用 `InMemorySaver`。
6. 後端重新啟動後，記憶體資料與流程狀態不會自動恢復。
7. OpenDesign 預設禁止正式提交，且尚未自動接入報告核准或 #0 流程。

不得將設計目標或尚未驗證的行為描述成已完成的正式功能。

## 8. API 契約與前端整合

API 標準入口：`GET /health`、`GET /docs`、`GET /openapi.json`。

| API 資源 | 用途 |
|---|---|
| `/api/interviews` | 訪談資料 |
| `/api/jobs/{job_id}` | 背景處理進度 |
| `/api/findings/{finding_id}` | 研究結果審核 |
| `/api/model-sessions` | AI 模型會話 |
| `/api/report-drafts/{report_id}` | 報告草稿審核 |
| `/api/research-runs` | #0 研究任務及真人把關 |
| `/api/redact` | 個資遮蔽 |

完整端點、Request Body、Response Schema 與錯誤碼應以實際 router、Pydantic schemas 及 OpenAPI 契約為準。

修改 `schemas.py` 或 `routers/` 後，在後端目錄執行：

```bash
python course_utils/export_openapi.py --check
```

若 API 契約確實需要更動：

```bash
python course_utils/export_openapi.py
python -m pytest tests/test_openapi.py
```

必須同步更新相關整合文件，並通知前端或其他 API 消費者。不得為了讓測試通過而直接刪除契約檢查。

## 9. 資料安全與研究品質

### 資料分級

- 未公開原型及受測者資料視為機敏資料。
- 分級不明時，採用機敏等級。
- 機敏任務應使用地端模型。
- 地端模型失敗時，不得改送雲端。
- 模型正式接線前，應驗證實際資料流與路由行為。

### 研究證據

`app/pipeline/analyze.py` 的 `_validated_findings()` 目前主要驗證：

- 引用的段落 ID 是否存在。
- 每條 Finding 是否至少存在一個有效引用。
- 分析結果是否具有文字內容。

**有效的段落 ID 不代表該段落在語意上支持研究結論。**

不得將引用 ID 驗證宣稱為已完成引用品質或事實正確性驗證。

### 真人審核

應保留以下既有行為：

- 研究員確認、修改或駁回 Findings。
- 報告草稿使用已核准的 Findings。
- 未核准結果不得冒充正式研究結論。
- 已核准草稿所引用的 Finding 被撤回時，不得繼續顯示該失效草稿。

### 開發環境

- `AUTH_DISABLED=true` 僅供本機開發及測試。
- 不得提交 `.env`、API Key、Token 或真實受訪者資料。
- 測試優先使用合成或充分去識別化的資料。
- 正式模型接線前須審查輸入的個資處理，包括漏問檢核傳入的即時逐字稿。
- 不得假設 Alpha 已具備完整的資料所有權、租戶隔離及 RLS。
- 不得未經授權啟用付費模型或外部服務。

## 10. 啟動與驗證

從 Repository 根目錄進入後端：

```bash
cd insightdock-backend
python -m venv .venv
```

Windows PowerShell：

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux / macOS：

```bash
source .venv/bin/activate
```

安裝核心依賴並啟動：

```bash
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Swagger UI：<http://127.0.0.1:8000/docs>

預設 Mock 環境不需要 GPU、外部 LLM API Key 或正式資料庫。

執行 #0 Demo：

```bash
python -m app.agents.agent_00_orchestrator
```

此 Demo 使用示範資料，不代表已接通正式模型。

## 11. 測試規則（Testing）

目前測試文件記載共 143 項測試案例，包含參數化測試。

文件預期結果：

```text
141 passed, 2 skipped
```

此數字為參考基準，不是每次執行的保證。

| 測試檔案 | 案例數 |
|---|---:|
| `test_agent_0.py` | 27 |
| `test_ai_models.py` | 20 |
| `test_analyze.py` | 4 |
| `test_api.py` | 6 |
| `test_llm_provider.py` | 17 |
| `test_open_design_client.py` | 53 |
| `test_openapi.py` | 3 |
| `test_permissions.py` | 8 |
| `test_redact.py` | 5 |
| 合計 | 143 |

在後端目錄執行全部測試或指定模組：

```bash
python -m pytest
python -m pytest tests/test_agent_0.py
python -m pytest tests/test_openapi.py
python -m pytest tests/test_permissions.py
python -m pytest tests/test_redact.py
```

目前預期跳過的測試：

- `test_local_failure_never_falls_back_to_cloud`
- `test_cloud_planner_uses_llm_and_records_estimated_cost`

這兩項測試需待 #0 ModelGateway 正式接線後再驗證。

### 測試維護規則

- 保留 `conftest.py` 與既有測試。
- 使用 StubLLM、Mock HTTP 或合成資料。
- 不得隱藏測試失敗。
- 不得藉由刪除測試或放寬驗證條件宣告完成。
- 修改行為時，應同步更新相關測試及文件。
- 規格發生變更時，先確認新舊規格及修改原因。
- 回報實際執行的測試指令和結果。
- 若無法執行測試，明確標示為未驗證。

自動化測試通過不等於真實模型品質、隱私安全或正式部署已獲驗證。

## 12. 跨分支整合（Cross-Branch Integration）

本分支為整合候選版本，不是共享分支的唯一權威來源。

### 整合前檢查

Agent 應先確認：

```bash
git branch --show-current
git status
git remote -v
git log --oneline -5
git branch -a
```

如需確認與目標分支的共同祖先：

```bash
git merge-base <target-ref> <source-ref>
```

截至本文件校對基準，GitHub 比對 `main` 與 `royee/backend` 時，回報兩者沒有共同祖先。

整合前應重新驗證最新 Git 歷史。不得因此直接使用 `git merge --allow-unrelated-histories`，也不得自行 force push、rebase、reset 或覆蓋其他組員的程式碼。

### 整合評估流程

```mermaid
flowchart TD
    A[確認來源與目標分支] --> B[閱讀現有程式與需求]
    B --> C[比較功能、API、資料模型]
    C --> D[確認依賴與測試]
    D --> E[提出整合方案]
    E --> F{Human Approval}
    F -->|核准| G[在指定整合分支實作]
    F -->|退回| E
    G --> H[回歸測試與契約驗證]
    H --> I[提交審查]
```

建議優先評估：

| 候選模組 | 整合前須確認 |
|---|---|
| #0 Orchestrator | 工作流、狀態、任務契約 |
| Agent Registry | Handler 輸入與輸出 |
| Human Approval | 真人審核點與角色權限 |
| Model Routing | 資料分級與模型端點 |
| Budget Ledger | 模型成本及用量設計 |
| Interview Pipeline | 逐字稿、語者及 Findings 資料模型 |
| Report Approval | 報告版本與證據生命週期 |
| OpenDesign Client | 服務設定、授權及安全性 |
| OpenAPI Contract | 與正式前端及後端的相容性 |
| Automated Tests | 與目標版本需求及實際行為的一致性 |

每個模組可採用以下決策之一：

- 直接重用（Reuse）
- 保留部分實作並調整（Adapt）
- 新舊模組共同整合（Integrate）
- 僅保留測試或設計參考（Reference）
- 不採用（Do not adopt）
- 等待確認（Pending）

不得在尚未完成比較前預設整合結論。

## 13. Human-in-the-loop 整合決策

以下事項必須由真人或相關模組負責人確認：

- 選定正式後端架構、整合目標分支。
- 整套後端的替換或合併。
- 修改 #0 的主要工作流程。
- 修改其他組員的既有程式。
- 破壞性 API 契約變更。
- 正式資料庫遷移。
- 移除或取代既有功能。
- 正式模型及付費服務的啟用。
- 將機敏資料送往外部服務。
- 合併至共享或正式交付分支。

Agent 可主動執行唯讀分析、提出建議及製作整合計畫，但不得將技術建議視為小組已核准的決策。

與 #0 Orchestrator 相關的架構及 Handler 契約變更，應向 Royee 或指定整合負責人確認。

## 14. 整合報告格式

完成整合評估時，至少提供：

```text
Integration Review

Source Branch:
Source Commit:
Target Branch:
Target Commit:

1. Existing Implementation
2. Target System Comparison
3. Reusable Components
4. API / Schema Compatibility
5. Dependencies and Conflicts
6. Proposed Changes
7. Required Tests
8. Known Risks
9. Human Decisions Required
10. Recommendation
```

建議必須附上可追溯的檔案路徑、函式名稱、測試或 Commit。不得使用沒有程式碼證據的完成率或主觀分數代替實際技術審查。

## 15. Definition of Done

整合工作僅在符合以下條件時，才可描述為完成：

- [ ] 整合範圍已獲確認。
- [ ] 來源及目標版本已記錄。
- [ ] 既有功能與需求已完成比較。
- [ ] 未擅自覆蓋其他組員的工作。
- [ ] API 與資料模型相容性已驗證。
- [ ] 相關測試已實際執行。
- [ ] 測試結果與未驗證事項已記錄。
- [ ] Mock 與正式功能已清楚區分。
- [ ] 文件與實際程式碼同步。
- [ ] 重大決策已經真人核准。
- [ ] 已知風險與後續工作已交接。

## 16. 維護與來源

Backend Integration Contact: **Royee (@royee0503)**

- 本分支：https://github.com/Zenobia000/ai-product-design/tree/royee/backend
- 原始 Alpha Repository：https://github.com/royee0503/AIPE05-Group4-InsightDock
- 課程 Repository：https://github.com/Zenobia000/ai-product-design

保留原模板 MIT License、著作權聲明及第三方套件授權。

文件校對基準：

- Branch: `royee/backend`
- Commit: `992fdfc31eb584e80ca255dac7a63496da80fc56`
- Date: 2026-12-22
- Verification: Static source review（未重新執行測試）

本文件應隨實際架構、功能與測試狀態更新。

---

**Understand the existing implementation. Evaluate before replacing. Integrate with evidence. Respect human decisions.**

先理解既有實作，再評估是否取代；以證據進行整合，並尊重真人決策。
