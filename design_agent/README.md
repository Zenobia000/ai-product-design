# 設計大師（Design Master Agent）

設計大師接收研究大師整理好的研究資料，整理成共同規格，送管理大師做第一道審核。通過後，由 LLM 自主設計三個實質不同的產品方案，再送第二道審核。兩道審核都通過後，交給使用者挑選。選定後，設計大師產生可在瀏覽器點擊的**單檔 HTML 互動原型**，設計師檢視、修改到滿意後確認登錄，再送交給開發大師。

2026-12-22 起依 `ai-product-design/docs` 對齊（SRS v2.0-TEMP）：資料分級決定模型路由（只有可外送資料才走雲端，雲端失敗不自動改走地端）、每次模型工作有 Run 紀錄與心跳、選定／登錄原型／送交三個人工把關點都要二次確認。名稱仍沿用設計大師原名，對照表見 `ai-product-design/設計大師的說明/設計大師與docs名稱對照表.md`。

> 本專案只實作設計大師。研究大師、管理大師、開發大師都只預留介面：
> - 研究輸入與設計輸出暫時用資料夾交換。
> - 管理審核暫時由使用者在指令列「人工暫代」（HONG 於 2026-12-20 決定）。
> - 這三個暫時端點都可以各自拆掉、換掉，核心程式不用改。

功能規格見 `Design_Master_SRS_暫時替代版_HONG製作_2026-12-20_1417.md`（原始 SRS 缺失，這是暫時替代版）；暫時整合規格見 `Temporary_Integration.md`。

---

## 1. 安裝

需求：Windows / macOS / Linux、Python 3.11 以上、本機 [Ollama](https://ollama.com)（或任何 OpenAI 相容 API）。

```powershell
cd "C:\AIPE design agent\design_agent"
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
ollama pull qwen3.5:9b            # 預設模型
.venv\Scripts\python main.py check-llm
```

設定都有預設值，不建 `.env` 也能跑。要改設定時，把 `.env.example` 複製成 `.env` 再修改。

## 2. 專案結構

```text
design_agent/
├── main.py                         # 執行入口
├── config/adapters.json            # 各端點「模式 → 實作類別」對照表
├── design_master/
│   ├── bootstrap.py                # 組裝入口：唯一知道 Adapter 類別的地方（依設定動態載入）
│   ├── config.py                   # 設定（預設值 ← .env ← 環境變數）
│   ├── cli.py                      # 指令列
│   ├── ports/                      # 穩定交換契約（contracts.py）與抽象介面
│   ├── core/                       # 核心：模型、狀態機、規格化、生成、驗證、工作流、持久化
│   ├── renderers/                  # Markdown / PDF / 線框圖 / 流程圖（同一份 Canonical Spec）
│   ├── prompts/                    # LLM 提示詞模板（不含任何路徑或傳輸資訊）
│   └── adapters/
│       ├── temporary/folder_input.py    # 暫時研究輸入（可獨立刪除）
│       ├── temporary/folder_output.py   # 暫時設計輸出（可獨立刪除）
│       ├── review/human_proxy.py        # 人工暫代管理大師審核
│       ├── formal/not_ready.py          # 正式 Agent 佔位（未就緒時明確回報）
│       ├── disabled.py                  # 停用模式
│       └── llm/providers.py             # Ollama 原生 / OpenAI 相容
├── storage/                        # 任務、版本、審核、選定方案暫存、Log（與交換目錄無關）
└── tests/                          # 單元、整合、拆卸驗收、真實 LLM（選用）
```

核心（`core/`、`ports/`、`renderers/`、`prompts/`）完全不 import `adapters/`，也不含交換目錄名稱。這兩點由 `tests/test_architecture.py` 檢查。

## 3. 使用流程

```text
放入研究資料 → run → 第一道審核（review） → run → 自動生成三方案、送第二道審核
→ review → run → 使用者挑選（select，二次確認）→ 自動產生互動原型（H1～H5 檢查）
→ 設計師檢視（prototype-revise 可循環）→ 確認登錄（prototype-confirm，二次確認）
→ 送交（handoff，二次確認）→ 產生 Approved_Design.md＋原型 → 待開發大師接收
```

**二次確認的用法**：先不加 `--confirm` 執行一次，畫面會列出引用的證據、還沒驗證的項目與數量，以及確認碼（例如 `CF-1A2B3C4D`）；確認無誤後，在同一指令加上 `--confirm CF-1A2B3C4D`。期間內容有變，確認碼就不符，需要重看一次。

```text
```

### 3.1 放入研究大師的資料（`../fake_researcher_agent/`）

每份研究包是一個資料夾（或直接放在根目錄），裡面要有 `research_manifest.json`：

```json
{
  "schema_version": "1.0",
  "project_id": "insightdock",
  "task_id": "DM-2026-001",
  "research_version": "R1",
  "produced_by": "research_master",
  "sensitivity": "unknown",
  "sources": [
    {"source_id": "SRC-001", "file": "01_business_requirements.md", "title": "商業需求文件", "kind": "BRD"},
    {"source_id": "SRC-002", "file": "02_project_brief_and_prd.md", "title": "產品需求文件", "kind": "PRD"}
  ],
  "structured_file": "research_package.json"
}
```

- `sources`：研究大師提供的文件，支援 `.md`、`.txt`、`.json`、`.csv`（UTF-8）。PDF、Word 請先轉成文字。
- `structured_file`：選填。研究大師若已整理好結構化欄位，就放這個檔，格式見 `design_master/ports/contracts.py` 的 `StructuredResearch`。沒提供時，設計大師會用 LLM 從文件**抽取**，抽出的內容標成 INFERRED 並附來源 ID，一樣要經第一道審核確認。
- `sensitivity`：選填，資料分級。`exportable`（可外送，才可能走雲端模型）／`sensitive`（機敏）／`unknown`（未知，沒寫就是這個）。機敏與未知只走地端模型。
- 補件：把補充資料放成**新的資料夾**，`research_version` 遞增（例如 R2）。舊版本請保留。
- 設計大師**只讀**這個資料夾，絕不改寫，也不會自己產生研究內容。

### 3.2 指令

| 指令 | 用途 |
|---|---|
| `python main.py status` | 看目前使用的端點與任務狀態 |
| `python main.py -v run [--task ID]` | 推進任務：接收研究 → 送審 → 生成 → 發布（`-v` 顯示進度） |
| `python main.py reviews` | 列出待人工審核的請求，以及審閱資料位置 |
| `python main.py review --request REV-… --decision approve` | 第一道審核通過 |
| `python main.py review --request REV-… --decision reject --supplement "補充預算資料"` | 退回並要求研究大師補件 |
| `python main.py review --request REV-… --decision approve --score 90` | 第二道審核（門檻 85 分；`--critical` 填重大缺失時一律不通過） |
| `python main.py review … --decision reject --score 70 --revise "流程太長"` | 第二道退回並給修正指示 |
| `python main.py select --proposal B` → `select --proposal B --confirm CF-…` | 選定方案（二次確認），隨即產生互動原型 |
| `python main.py prototype-revise --instruction "首頁按鈕放大"` | 要求修改原型（寫新版本，可循環） |
| `python main.py prototype-revise --html 修改後.html` | 提供設計師手動修改的 HTML（一樣要過 H1～H4） |
| `python main.py prototype-confirm` → `prototype-confirm --confirm CF-…` | 確認登錄原型（二次確認） |
| `python main.py handoff` → `handoff --confirm CF-…` | 把已登錄原型與核定設計送交開發大師（二次確認） |
| `python main.py prototype-retry [--onprem]` | 原型產生失敗後重試（雲端不可用時才可加 `--onprem`） |
| `python main.py back-to-selection` | 換提案：回到三方案選擇 |
| `python main.py revise --proposal B --instruction "…"` | 修改某方案（產生新版本，需重審） |
| `python main.py mix --base B --with A --instruction "採用 A 的上傳流程"` | 混合方案，產生 M1（需重審） |
| `python main.py redo --instruction "…"` / `reject-all --reason "…"` | 重做三方案／拒絕全部 |
| `python main.py request-research --item "…"` | 要求研究大師補資料 |
| `python main.py retry-generation [--onprem]` / `resume` / `cancel --reason "…"` | 生成失敗重試（只完成部分方案時只重跑其餘；雲端不可用才可加 `--onprem`）／恢復暫停／取消 |
| `python main.py handoff-status` | 查詢交接狀態 |
| `python main.py check-llm` / `config` | 測試 LLM 連線／顯示生效設定（Key 已遮蔽） |

### 3.3 輸出（`../temporary_output_place/`）

```text
temporary_output_place/<task_id>/
├── set_v1/01_internal_draft/   Product_Design_Proposals.pdf / .md / STATUS.json   ← 內部草案，不得給使用者選
├── set_v1/02_for_selection/    Product_Design_Proposals.pdf / .md / STATUS.json   ← 兩道審核通過後才出現
├── set_v1/03_prototype/        PROTO-…_v1.html / _v1_preview.html / _v1.json …    ← 選定後的互動原型（每版一檔）
└── approved/<selection_id>/    Approved_Design.md / .pdf / prototype.html / prototype_preview.html / handoff.json   ← 只含選定方案與已登錄原型
```

- PDF 給人看：中文排版、線框圖、流程圖、色票、比較表、每案的視覺提案摘要（名稱、版面、色票、元件、取捨）與「AI 產生」標示。
- 互動原型：用瀏覽器開 `_preview.html`（沙箱 iframe＋可點處清單＋靜態檢查＋覆蓋對照），或直接開 `.html`。頁面標示「AI 產生的原型（示範資料）」，不會對外連線。
- Markdown 給 AI 和管理大師看：文末附完整 JSON（`<!-- canonical-spec -->`），並保留可供 Figma 重建介面的版面結構資料。
- 兩者由同一份 Canonical Specification 產生，ID、數值、版本、審核狀態都一致。
- 測試任務的輸出資料夾會加上 `TEST_` 前綴，文件也會標示「測試產物」。
- 文件上的審核者會寫「人工暫代管理大師審核」，不會寫成「管理大師已審核」。
- 暫時模式沒有開發大師的接收確認，所以交接一律停在「待交接」，不會謊稱已交付。

## 4. 規則與保證

- 第一道審核沒通過，**不會**生成三方案；第二道審核沒通過，**不會**交給使用者挑選。兩道審核都要綁定版本：研究或共同規格一改，兩道審核都失效；方案一改，第二道審核和舊的選擇都失效。
- 退稿沒有次數上限。只有技術性重試（模型輸出無效、連線失敗）有上限，超過就停下來回報，絕不自動通過。
- 三個方案的策略由 LLM 每次依研究內容自主決定，程式沒有寫死任何產品內容。不合格就修正或回報失敗，**不會**退回固定範本。
- 驗證全部由一般程式做，不採信 LLM 自評，包括：必要需求覆蓋、禁止功能、硬限制、ID 唯一性、`REQ → FR → UI/CMP → AC` 追溯、四種畫面狀態、線框圖、估算狀態、三方案差異度。
- 每次狀態轉換都會記錄時間、原因與版本。中斷後重跑會從已完成的階段繼續，有效成果不會重新生成。
- 若有 API Key，只放在 `.env`，Log 和產出文件裡會被遮蔽。
- 資料分級：`sensitive`／`unknown` 的研究包一律走地端模型，送雲端次數為 0。雲端模型失敗時不會自動改走地端，要由人執行 `--onprem` 重試。
- 互動原型進預覽前必須通過 H1～H4（每個畫面都有、每個可點處都有效、沒有對外連線、看得到「示範資料」）；不合格的 HTML 不會寫入輸出位置。H5 覆蓋對照只出報告。
- 選定、原型登錄、送交的記錄者必須是人；系統身分（`module:*`）會被拒絕。
- `status` 會顯示 Run 狀態（RUNNING／AWAITING_HUMAN／DONE／PARTIAL／ERROR）、路由與心跳；心跳超過 45 秒沒更新會顯示「卡住」。

## 5. 暫時端點的停用與替換

每個端點在 `.env` 各自選擇模式，切換其中一端不需要動另一端：

| 端點 | 設定 | 模式 |
|---|---|---|
| 研究輸入 | `RESEARCH_INPUT_MODE` | `temporary`（資料夾）／`formal`／`disabled` |
| 設計輸出 | `DESIGN_OUTPUT_MODE` | `temporary`（資料夾）／`formal`／`disabled` |
| 管理審核 | `REVIEW_MODE` | `human_proxy`（人工暫代）／`formal`／`disabled` |

**換成正式 Agent 的步驟：**

1. 寫一個類別，實作 `design_master/ports/__init__.py` 中對應的抽象介面（`ResearchInputPort`、`ReviewPort` 或 `DesignOutputPort`），只使用 `ports/contracts.py` 的契約。
2. 在 `config/adapters.json` 把該端點的 `formal` 指向新類別，例如 `"formal": "my_pkg.research:ResearchMasterAdapter"`。
3. 在 `.env` 設 `RESEARCH_INPUT_MODE=formal`（或其他端點）。
4. 執行 `python main.py status` 確認，再執行 `run`。

**正式端點未就緒時**（目前 `formal` 都是佔位）：系統會暫停並回報「未就緒」，不會改讀暫時資料夾、不會捏造資料，也不會跳過審核。

**拆掉暫時 Adapter**：先把模式改成其他值，再刪除 `adapters/temporary/` 或 `adapters/review/human_proxy.py`。被刪除的模組不會被載入；若設定仍指向它，啟動時會出現明確的設定錯誤。

**資料保留與回復**：拆卸只是停用程式銜接層。`fake_researcher_agent/`、`temporary_output_place/`、`storage/` 都不會被刪除。要切回暫時模式，把設定改回 `temporary` 即可，任務、版本、審核、選擇與待交接狀態都保留。待交接的任務換上新的輸出端後，執行 `handoff-status` 會用同一個選擇重送，不會重複交接。

## 6. 測試

```powershell
.venv\Scripts\python -m pytest -q                     # 全部隔離測試（Mock LLM＋測試替身）
$env:DM_LIVE_LLM="1"; .venv\Scripts\python -m pytest tests/test_live_ollama.py -s   # 選用：真實 Ollama
```

| 檔案 | 涵蓋 |
|---|---|
| `test_architecture.py` | 核心不依賴 Adapter、暫時 Adapter 互不依賴、所有實作都在 design_agent/（TMP-01） |
| `test_research_and_validation.py` | 缺失／矛盾／格式錯誤、抽取、ID 與追溯、必要需求、禁止功能、硬限制、差異度（AT-01、07、08、12） |
| `test_workflow.py` | 兩道閘門、退稿循環、補件、規格變更回第一道、中斷恢復、狀態機、混合、版本失效、暫存、交接（AT-02～06、15～20） |
| `test_llm_and_security.py` | 無效輸出、技術重試上限、Token 預算、Key 不外洩、提示注入防護（AT-09、13、14） |
| `test_rendering.py` | PDF/MD 一致、中文可抽取、線框圖與流程圖、草案標示、人工暫代標示（AT-10、11） |
| `test_temporary_integration.py` | TMP-02～TMP-12：唯讀輸入、空目錄等待、獨立替換、模組移除、停用不存取、切換後狀態保留 |
| `test_docs_alignment.py` | v2.0 依 docs 新增：分級路由、雲端失敗不自動改走、PARTIAL、心跳、二次確認、原型 H1～H5、覆蓋、修改循環、換提案、登錄與送交（AT-21～29） |
| `test_live_ollama.py` | 選用：真實模型能否依協議產出合格三方案（格式測試資料，非正式成果） |

測試都在 pytest 的暫存目錄裡執行。唯一碰到真實交換目錄的是 TMP-03 的唯讀檢查：確認 `fake_researcher_agent/` 沒被寫入。

## 7. 已知限制

- 研究大師、管理大師、開發大師的正式介面都還沒實作（`formal` 為佔位）。
- 來源文件只支援文字格式（Markdown、TXT、JSON、CSV）。
- 9B 本地模型產生完整長篇規格的能力有限，可能需要多次修正或生成失敗，程式會明確回報。必要時可在 `.env` 換成更大的模型或雲端模型。
- 三方案差異度用功能、畫面、流程、架構、策略文字的雙字詞（bigram）重疊度估算，門檻可以調整，但不等於人工判斷。
- 成本與工期沒有預算、期限資料時，只會給範圍並標成 INFERRED 或 UNKNOWN。
- 互動原型預設由程式依選定方案的畫面設計排版（`PROTOTYPE_GENERATOR=template`）；改成 `llm` 會由模型直接寫 HTML，地端 9B 模型的品質未驗證。
- 雲端模型路徑（Anthropic）只以測試替身驗證，沒有用真實金鑰呼叫過。
- 與 docs 的其他偏離（原型不架獨立伺服器、不做免註冊分享連結、不寫方向決策、心跳逾時不自動轉 ERROR）列在 SRS §10。
