# #0 管理大師 Agent（agent_00_orchestrator）

#0 是 InsightDock 的主管 Agent：拆解研究問題、派工給 #1／#2／#3、彙整結果，遇到真人把關點就暫停等人回覆。

這個資料夾是原本 1500 行單檔 `agent-00-orchestrator.py` 拆出來的套件，**行為、API、Prompt 都沒有改**，只是把程式碼依職責分到不同檔案。

> ⚠️ **目前尚未串接大語言模型。** #0 暫時不呼叫任何模型：`ModelGateway` 一律回傳 `None`（fake 模式），整條流程跑 `mock_agents.py` 的示範資料。之後怎麼接回去，見下方「串接大語言模型（待辦）」。

---

## 負責範圍

| 項目 | 負責人 |
|---|---|
| 這個資料夾 `agent_00_orchestrator/` 的全部檔案（調度流程、路由、預算、真人把關點） | Royee |

- #0 只負責**調度**：決定什麼時候派什麼任務、交給哪個模型、花多少預算、在哪裡停下來等真人。**#0 目前尚未實作 #1／#2／#3 的業務邏輯。**
- `mock_agents.py` 裡的 `mock_*` 只是佔位的假資料，讓 #0 的流程能先從頭跑到尾，**不是 #1／#2／#3 的正式實作**。
- 這個資料夾可以先不要動，如果覺得 #0 這邊需要改（例如流程順序、回傳欄位、新增任務），請可以再跟 #0 負責人討論。

---

## 如何把你的 Agent 接到 #0

1. **在你自己的檔案裡**寫一個函式，簽章是 `(ctx: AgentContext) -> dict`。
2. 回傳的欄位對照 `mock_agents.py` 裡同一個任務的示範資料（#0 後面的流程會讀這些欄位）。
3. 寫好後告訴 Royee 函式放在哪裡、對應哪個任務名稱，由 Royee 在 `registry.py` 把對應的 `mock_*` 換成你的函式。

範例（放在你自己的檔案，不是這個資料夾）：

```python
from app.agents.agent_00_orchestrator import AgentContext

def my_pain_points(ctx: AgentContext) -> dict:
    # ctx.state：目前流程的資料（唯讀，不要直接改）
    # ctx.ask(system, payload)：呼叫模型；#0 會自動決定走地端或雲端、選模型、記錄用量
    reply = ctx.ask("你的 system prompt", {"question": ctx.state["question"]})
    if reply is None:          # fake 模式會回 None（目前尚未串接 LLM，一律是這個情況），請回傳示範資料
        return {"summary": "示範資料", "items": [], "evidence_type": "market_data"}
    return {"summary": reply.get("summary", ""), "items": reply.get("items", []),
            "evidence_type": "market_data"}
```

Royee 接上時，會在 `registry.py` 改成：

```python
"pain_points": my_pain_points,   # 原本是 mock_agents.mock_pain_points
```

規則：

- 函式一定要回傳 dict。
- **呼叫模型請用 `ctx.ask`**，不要自己建 LLM client，否則 #0 的資料分級路由、預算控管、用量紀錄都會失效。
- 可以接上的任務名稱見 `schemas.py` 的 `TASKS`（`pain_points`、`scenario_simulation`、`competitor_analysis`、`questionnaire`、`concept`、`demo`、`internal_test`、`test_plan`、`analysis_report`、`plans`、`difficulty`、`revise_ui`、`html_prototype`、`retest`、`final_report`、`decision_report`）。

---

## 檔案之間的依賴

由上往下，每個檔案只 import 比自己下層的檔案，沒有循環匯入。新增程式碼時請維持這個方向。

```text
app/routers/orchestrator.py、tests/test_agent_0.py
        ↓
__init__.py
        ↓
agent.py
        ↓
dispatcher.py
        ↓
registry.py
        ↓
planner.py、mock_agents.py
        ↓
router.py、workflows/
        ↓
budget.py、approval.py、aggregator.py
        ↓
exceptions.py、model_selector.py、state.py
        ↓
schemas.py、prompts.py、config.py
```

---

## 每個檔案在做什麼

### 核心

| 檔案 | 做什麼 | 什麼時候需要打開它 |
|---|---|---|
| `__init__.py` | 對外介面：把各檔案的公開名稱集中匯出；另有一段相容層，讓舊寫法 `agent_0.TASK_TIMEOUT_S = ...` 仍然有效 | 想知道 #0 對外提供了哪些東西 |
| `agent.py` | 核心調度 `ResearchWorkflow`：開案 `start`、查詢 `get`、回覆把關點 `submit`、重試 `retry`、人工補上 `submit_manual`、調預算 `set_budget`；管理背景工作與同一筆任務不重複執行。檔尾的 `research_workflow` 是 API 用的全域實例 | 要改 API 背後的操作邏輯 |
| `__main__.py` | 示範用：用假資料從 0→1 一路跑到上線後，印出每一步狀態 | 想看整條流程怎麼跑 |

### 派工與下屬 Agent

| 檔案 | 做什麼 | 什麼時候需要打開它 |
|---|---|---|
| `registry.py` | 下屬 Agent 註冊表 `AGENT_HANDLERS`：任務名稱 → 實作函式。#1／#2／#3 的正式實作完成後，由 #0 負責人在這裡接上 | 想確認你的 Agent 是否已經接上 |
| `mock_agents.py` | #1／#2／#3 的佔位假資料（不呼叫模型），只為了讓 #0 的流程先跑通；不是正式實作 | 想知道你的 Agent 該回傳哪些欄位 |
| `planner.py` | #0 自己的任務：拆解這一輪 0→1 要做哪些研究（痛點／情境推演／競品） | 要調整研究任務的拆解方式 |
| `dispatcher.py` | 派工：每次派工依序經過「資料分級路由 → 選模型 → 預算檢查 → 執行（含逾時）→ 記錄用量」；失敗時丟 `AgentTaskError` 讓流程停下等重試或人工處理 | 派工共用關卡有問題 |

### 路由、模型、預算

| 檔案 | 做什麼 | 什麼時候需要打開它 |
|---|---|---|
| `router.py` | 資料分級（`classify`、`data_level_for`）：分級不明或含個資一律當機敏；`ModelGateway` 依路由呼叫模型（**目前尚未串接，一律回 fake 模式**；串接後機敏資料只走地端，地端失敗絕不改送雲端）；`AgentContext` 是交給各 Agent 的上下文 | 改資料分級規則、地端／雲端呼叫方式 |
| `model_selector.py` | 依成本選模型：機敏走地端、其他走雲端；簡單任務用便宜模型、難的用強模型。模型名稱表 `MODELS` 在這裡 | 換模型 |
| `budget.py` | Token 與成本估算（`PRICES` 價格表）、專案預算控管與用量帳本 `UsageLedger` | 調價格表或預算邏輯 |
| `config.py` | 執行期設定（環境變數）：`ORCH_BUDGET_USD`、`ORCH_TASK_TIMEOUT`、`ORCH_LOCAL_BASE_URL`、`ORCH_LOCAL_API_KEY`（沒填時改讀課程 `.env` 的 `LOCAL_BASE_URL`、`LOCAL_API_KEY`） | 查有哪些環境變數 |

### 流程、狀態、真人把關

| 檔案 | 做什麼 | 什麼時候需要打開它 |
|---|---|---|
| `workflows/__init__.py` | 把三個階段組成一張完整的 LangGraph 流程圖（`build_graph`） | 改整體流程 |
| `workflows/discovery.py` | 第一階段 0→1 找方向：拆解 → 痛點 → 情境 → 競品 → 問卷 → ⏸ 專家問卷 → 概念＋roadmap → ⏸ 決定推進／轉向／補證／停止 | 改 0→1 的步驟或順序 |
| `workflows/testing.py` | 第二階段 1→100：跨階段交接 → Demo → AI 內測 → 規劃測試 → ⏸ 真人易用性測試 → 分析報告 → 多版方案 → 標難度 → ⏸ 選方案 → 改介面 → HTML 原型 → 複測 → ⏸ 採用決策 | 改測試／改版的步驟 |
| `workflows/delivery.py` | 第三階段成果交付：採用 → 結案報告＋PRD → ⏸ 登錄上線成效；不採用 → 決策報告；0→1 決定停止 → 結案 | 改交付與結案 |
| `workflows/base.py` | 三個階段共用的小工具（把節點串起來）與跨階段節點名稱 | 通常不用動 |
| `approval.py` | Human-in-the-loop 真人把關點：在哪裡暫停、要給前端看什麼提示與選項、回覆內容的檢查、把答案寫回流程 | 改真人把關點的提示文字或檢查規則 |
| `aggregator.py` | 結果彙整：每個 Agent 的輸出怎麼寫回流程資料（`apply_*`）；人工補上的結果怎麼整理；組出 API 回傳的 `ResearchRun` | 改結果寫回或對外顯示的內容 |
| `state.py` | 流程資料結構（`RunState`）、每筆任務的執行狀態（`RunMeta`），以及對外狀態（queued／running／waiting_for_human／failed…）的判斷 | 改任務狀態判斷 |

### 定義

| 檔案 | 做什麼 | 什麼時候需要打開它 |
|---|---|---|
| `schemas.py` | 型別（Literal）、派工任務規格表 `TASKS`、所有 API Request／Response 格式（Pydantic） | 查欄位格式。**改這裡會改到 API 合約，先跟前端對齊** |
| `prompts.py` | #0 自己的 System Prompt（`PLAN_SYSTEM`） | 改 #0 的提示詞 |
| `exceptions.py` | 自訂例外。API 對應：`RunNotFound` → 404、`RunConflict` → 409、`InvalidSubmission` → 422 | 查錯誤類型 |

---

## 匯入方式

```python
from app.agents.agent_00_orchestrator import research_workflow, ResearchRunCreate
# 或
from app.agents import agent_00_orchestrator
```

#0 是獨立的套件：不 import #1／#2／#3 的模型（`engines.py`、`agent_1_*`、`agent_2_*`、`agent_3_*`），
對外只透過 `app/routers/orchestrator.py` 提供 API。下屬任務目前由 `mock_agents.py` 提供示範資料，
其他負責人要接上自己的實作時，請註冊到 `registry.py` 的 `AGENT_HANDLERS`，不要讓 #0 反過來 import 他們的檔案。

---

## 執行與測試

在 `insightdock-backend` 資料夾執行：

```bash
# 示範整條流程（假資料，不呼叫模型）
python -m app.agents.agent_00_orchestrator

# 測試（尚未串接 LLM 前，有 2 個需要呼叫模型的測試會失敗，見下方）
python -m pytest tests/test_agent_0.py
```

---

## 要注意的地方

- 執行紀錄目前存在記憶體，後端重啟就會消失；正式版會改接 Supabase。
- 個資遮蔽直接用 `app/pipeline/redact.py`（`approval.mask_pii`），#0 不依賴 `app/agents/_common.py`，也不依賴 `llm` 套件。
- 修改 `schemas.py` 的 API 格式後，`tests/test_openapi.py` 會失敗提醒，請確認是刻意的變動，再依該測試的說明重新匯出 `docs/openapi.json` 並通知前端。
- 測試要在執行期調整設定時，請改 `agent_00_orchestrator.TASK_TIMEOUT_S` 這類套件上的名稱或 `config.py`，兩者是同一份值。

---

## 串接大語言模型（待辦）

目前 #0 沒有 import `llm` 套件（位置在 `insightdock-backend/llm/`，用 `from llm import ...` 匯入）。改這兩個檔案就能接回去：

1. **`exceptions.py`**：`LocalModelUnavailable` 改回繼承 `llm` 的 `LLMError`。

   ```python
   from llm import LLMError

   class LocalModelUnavailable(LLMError):
       ...
   ```

2. **`router.py`**：`ModelGateway` 換回依路由呼叫模型的實作（和拆分前的單檔版本相同，可在 commit `8c96093` 的 `agent-00-orchestrator.py` 找到原文）：

   ```python
   from ...config import settings
   from llm import LLMError, LLMProvider, OpenAICompatibleProvider, get_llm
   from . import config
   from .exceptions import LocalModelUnavailable


   class ModelGateway:
       def chat_json(self, choice: ModelChoice, system: str, payload: dict) -> Optional[dict]:
           llm = self._provider(choice)
           if llm is None:
               return None
           result = llm.chat_json(system, json.dumps(payload, ensure_ascii=False))
           if not isinstance(result, dict):
               raise LLMError("模型回傳格式不符")
           return result

       def _provider(self, choice: ModelChoice) -> Optional[LLMProvider]:
           if choice.route == "local":
               if config.LOCAL_BASE_URL:
                   return OpenAICompatibleProvider(config.LOCAL_BASE_URL, config.LOCAL_API_KEY, choice.model,
                                                   timeout=settings.LLM_TIMEOUT,
                                                   max_attempts=settings.LLM_MAX_ATTEMPTS)
               if not get_llm().enabled:
                   return None
               raise LocalModelUnavailable(
                   "機敏資料只能送地端模型，但還沒設定 ORCH_LOCAL_BASE_URL；不會改送雲端")
           llm = get_llm()
           if not llm.enabled:
               return None
           if isinstance(llm, OpenAICompatibleProvider) and llm.model != choice.model:
               return OpenAICompatibleProvider(settings.LLM_BASE_URL, settings.LLM_API_KEY, choice.model,
                                               timeout=settings.LLM_TIMEOUT,
                                               max_attempts=settings.LLM_MAX_ATTEMPTS)
           return llm
   ```

接回去之前，`tests/test_agent_0.py` 的 `test_local_failure_never_falls_back_to_cloud`、`test_cloud_planner_uses_llm_and_records_estimated_cost` 會失敗，這是預期的，因為它們需要真的走到模型呼叫；接回去後全部測試應通過。
