# ADR-009: Demo 技術棧（期末展示範圍）

> **狀態:** 已接受（Accepted） | **日期:** 2026-12-21 | **決策者:** 使用者（2026-12-21 核准，全部照推薦）；架構師提案
>
> **核准附註:** demo 不做登入畫面，改以切換種子帳號示範（回答 §5 第 3 項）。本機模型暫定 Qwen3-VL 8B（**假設**，展示機未定）。
>
> **修訂（2026-12-21，使用者 D1、D2）:** 流程編排改 LangGraph、任務佇列改 Celery＋Redis，demo 不再簡化這兩層，見 §7。§2.3、§2.5 的推薦 B 以 §7 為準。
>
> **修訂（2026-12-21，使用者 D-006）:** 模型接入由「只有地端」改為「非機敏走 Claude 雲端、機敏與未知只走地端」，見 §6。§2.6、§3 中「單一路由」「只有地端」的字句以 §6 為準。

> **語域:** L2 橋接。每項先寫業務影響，工程名詞附在選項內。

---

> **ADR 閘門檢查（三條件）**
>
> 1. **難以逆轉**：語言、框架與資料庫一旦 4 人同時開工，約 4 週內換掉等於重做。
> 2. **沒有背景會讓人困惑**：ADR-001~008 是正式版架構，本檔在 demo 刻意簡化其中幾項，讀者需要知道哪些是「延後」而不是「推翻」。
> 3. **真實取捨**：每一層都有兩個以上可行選項（見 §2）。

---

## 1. 背景與問題

- **上下文**：PRD D-003 把本輪定為期末展示 demo：種子資料（去識別化）、4 人以上、約 4 週、14 個切片（[SRS README §3.1](../18_srs/README.md)）、單一模型路由、「地端」以本機小模型示範（假設）。ADR-001~008 描述的是正式版形態，全部仍為 Proposed。
- **問題**：demo 要用哪一組技術，才能在 4 週內讓兩條路徑各走完第一個切片，同時不把日後走向正式版的路堵死？
- **約束**：
  - 資料契約與不可變版本規則照 [ADR-004](./ADR-004-data-contract-and-evidence-lineage.md) 附錄 A（分支 `docs/adr-004-data-contract`），不因 demo 放寬。
  - 機敏與未知資料不外送（NFR-01、[ADR-003](./ADR-003-model-routing-and-data-boundary.md)）——demo 只有地端路由，外部路由不設定（**已由 §6 修訂**：可外送資料可走 Claude）。
  - 重複送出只一份、舊版核可被擋、服務重啟後紀錄可查（NFR-02）必須在 demo 示範得出來。
  - 人力與時程取自 D-003；團隊技能分布**未知（假設熟 Python 與 React）**。

## 2. 逐層選項與推薦

「與既有 ADR」：**一致**＝照該 ADR；**demo 簡化**＝本輪先不做、介面保留，正式版回到該 ADR。

### 2.1 前端

| 選項 | 取捨 |
| :--- | :--- |
| **A. React + TypeScript（Vite 單頁）** | 與 05 容器圖一致；生態大、元件庫多。需自備路由與 API client |
| B. Next.js | 內建路由與伺服端渲染；但多一層 Node 伺服器，與 FastAPI 職責重疊 |
| C. 伺服端模板（Jinja2＋HTMX） | 前端工作最少；但判定、核可、比較等互動畫面較難做 |

**推薦 A。** 與既有 ADR：一致（05 §1.1.6）。

### 2.2 後端

| 選項 | 取捨 |
| :--- | :--- |
| **A. Python FastAPI + Pydantic v2，模組化單體** | 與 ADR-001、ADR-004 一致；Pydantic 直接承載附錄 A 契約；LiteLLM、Playwright 都是 Python 生態 |
| B. Node（NestJS）+ Zod | 前後端同語言；但 ADR-004 契約與 AI 工具鏈要重寫 |

**推薦 A。** 與既有 ADR：一致（ADR-001、ADR-004）。

### 2.3 流程編排（人工把關的暫停與恢復）

| 選項 | 取捨 |
| :--- | :--- |
| A. LangGraph（照 ADR-002） | 正式版方向；但 demo 的把關點都是「停在待核可、人按核可再往下」，checkpointer 與學習成本在 4 週內不划算 |
| **B. 應用層狀態機：run 狀態存資料庫，把關點即 `AWAITING_HUMAN`** | 依賴最少、好測；代價是日後換 LangGraph 要改編排層（契約與資料不動） |

**推薦 B。** 與既有 ADR：**demo 簡化**（ADR-002 延後，以編排介面隔開）。

### 2.4 資料庫與 demo 儲存層

| 選項 | 取捨 |
| :--- | :--- |
| A. Supabase（Auth＋PostgreSQL＋RLS，照 ADR-005） | 正式版方向；但要雲端專案、帳號與資料所在地確認（ADR-005 待確認），demo 用不到 |
| **B. 本機 PostgreSQL（Docker Compose）＋ Repository 介面；單元測試用記憶體替身** | 唯一約束、交易行為與正式版相同，不可變與冪等可真實示範；多一個容器 |
| C. SQLite ＋ Repository 介面 | 零安裝；但並行寫入與約束行為和 PostgreSQL 不同，「重複送出只一份」驗的不是正式行為 |

**推薦 B。** 與既有 ADR：**demo 簡化**（Supabase 延後；同為 PostgreSQL，遷移成本低）。帳號採種子帳號＋簡易登入，專案隔離在應用層授權檢查做（ADR-005 本就要求 RLS 不是唯一防線）。

### 2.5 非同步任務

| 選項 | 取捨 |
| :--- | :--- |
| A. Redis + Celery（照 ADR-006） | 正式版方向；多兩個服務，demo 只有預檢與地端分析兩種長任務 |
| **B. 資料庫任務表＋單一 Worker 程序輪詢** | 不加 Redis；冪等本來就靠鍵不靠佇列（ADR-006），行為一致。吞吐低，demo 規模（2 人、20 筆）應夠用，未量測 |
| C. FastAPI BackgroundTasks（同程序） | 最簡單；但 API 重啟就丟任務，示範不了 NFR-02 的重啟情境 |

**推薦 B。** 與既有 ADR：**demo 簡化**（ADR-006 延後，Worker 介面保留）。

### 2.6 模型接入

| 選項 | 取捨 |
| :--- | :--- |
| **A. 應用內模型閘道模組，以 LiteLLM SDK 呼叫本機小模型（Ollama，假設）** | 所有呼叫經同一模組並寫 ModelCallRecord，符合 ADR-003「不得直連供應商」；不必另跑 Proxy |
| B. LiteLLM Proxy（獨立服務） | 正式版形態；demo 單一路由用不到多路由能力，多一個服務 |
| C. 直接呼叫模型 SDK | 最快；但違反 ADR-003，FR-CORE-11 (d) 驗不過 |

**推薦 A。** 與既有 ADR：一致（ADR-003 demo 範圍）。§6 修訂後同一閘道多一條雲端路由，選項 A 不變。模型暫定 Qwen3-VL 8B（**假設**，展示機未定；見 `docs/ai/local-model-recommendation.md`）。

### 2.7 原型操作（AI 預檢）

| 選項 | 取捨 |
| :--- | :--- |
| A. Playwright 於容器沙箱（照 ADR-007） | 正式版隔離；demo 要多做映像與生命週期管理 |
| **B. Playwright 在 Worker 內執行，保留網域白名單，不做容器隔離** | 4 週做得完；FR-PREC-06 授權範圍仍可示範。代價：無程序級隔離，只能操作 demo 自有的種子原型 |

**推薦 B。** 與既有 ADR：**demo 簡化**（容器隔離延後，白名單照做）。

### 2.8 測試工具

| 選項 | 取捨 |
| :--- | :--- |
| **A. pytest ＋ pytest-bdd（直接跑 `03_bdd/features/*.feature`）＋ Playwright E2E ＋ Vitest** | BDD Scenario 即驗收，符合 SRS「Scenario 跑過才算完成」 |
| B. pytest 單元／整合，BDD 只當文件 | 少一層膠水；但完成定義要人工對照 |

**推薦 A。**

### 2.9 部署形態

**推薦**：單一 `docker compose up` 起 PostgreSQL、API、Worker、前端；Ollama 裝在展示機本機（假設）。不做雲端部署。（服務清單已由 §7 更新。）

**Demo 展示機（使用者 2026-12-21 確認）**：NVIDIA RTX 5060 Ti **16GB**（CUDA），兼作錄影機。執行地端模型與地端 ASR（**推薦**：主選 Breeze-ASR-25＋faster-whisper（CUDA），備案 Whisper large-v3-turbo；依 `docs/ai/local-asr-selection.md`，**待展示機 S0～S8 驗證後確認**），F11、F12 現場跑，錄製回放作備援（使用者 2026-12-21 選 C）。`local_gpu` 同時 1 件的假設先不改，等 AI科學家實測（ADR-006 §6.1）。

## 3. 決策

**選擇（使用者 2026-12-21 核准；編排與佇列兩層已由 §7 修訂為 LangGraph、Celery＋Redis）**：React+TS（Vite）／FastAPI+Pydantic 模組化單體／~~應用層狀態機~~／本機 PostgreSQL＋Repository／~~資料庫任務表＋單一 Worker~~／應用內閘道＋LiteLLM SDK＋本機小模型／Playwright 在 Worker 內＋白名單／pytest-bdd＋Playwright＋Vitest／docker compose。

**理由**：ADR-001、003、004 照做；ADR-002、005、006、007 的基礎設施在 demo 延後，換成同介面的輕量替代，外部服務只剩 PostgreSQL 與本機模型。資料契約、不可變版本、冪等鍵、地端邊界等**行為規則不簡化**——正式版只換基礎設施，不改業務規則。

## 4. 後果

- **正面**：一條指令起環境；BDD feature 直接成為驗收測試；回到正式版時資料與契約不需遷移。
- **負面**：
  - demo 證明的是業務行為，不是正式基礎設施（LangGraph 恢復、Celery 重投、Supabase RLS、容器隔離都未驗證），展示時須明說。
  - 換回正式元件需一次替換工作，工作量未估。
- **後續影響（需另派，本 ADR 不改）**：
  - `docs/05` 容器表與技術選型表：加註 demo 形態。
  - ADR-002、005、006、007：各加一行「demo 由 ADR-009 簡化，本 ADR 決定不變」。
  - `docs/08` 專案結構：依本棧落目錄（`backend/`、`frontend/`、`docker-compose.yml`）。
  - SRS 測試段：註明 pytest-bdd 為 BDD 執行器。
- **重新評估觸發**：demo 結束轉真案；使用規模超出 NFR-03 試測；需要真實地端環境（Q-004）；團隊技能與假設不符。

## 5. 待確認

1. 團隊對 Python／React 的熟悉度（假設）。
2. 本機小模型型號與展示機硬體（AI科學家；Q-004 demo 部分）。展示機已確認：RTX 5060 Ti 16GB（§2.9）；模型型號與同時數量待實測。
3. ~~demo 要真的登入畫面~~：使用者決定不做，以切換種子帳號示範。

## 6. 修訂：demo 模型路由改為「非機敏雲端、機敏地端」（2026-12-21，使用者 D-006）

> 來源：使用者 2026-12-21 決定 D-006。本節修訂 §1 約束第 2 點、§2.6 與 §3 的「單一地端路由」；其餘決策不變，本 ADR 狀態維持已接受。

**為什麼改**：D-005 把社群痛點、辯論、概念書、自動產原型等納入首版，本機 8B 模型的能力撐不起這些產出品質（**假設**，AI科學家 T95 評估）。非機敏資料改用雲端模型，機敏資料的邊界不動，NFR-01「機敏外送 0 次」照常示範。

| 項目 | 規則 |
| :--- | :--- |
| 路由 | 資料標籤 `exportable`（可外送）→ Claude（Anthropic）；`sensitive`、`unknown` → 地端（本機 Ollama）。未知照機敏處理 |
| 取最嚴（R2） | 一次呼叫只要含一筆機敏或未知內容，整次走地端。由閘道在**組好 prompt 之後**依所有輸入物件與使用者輸入判斷，不由呼叫端宣告 |
| 產出繼承（R3） | AI 產出的 `sensitivity` 取其來源中最嚴的一級，並隨引用往下游傳遞；人不可把 AI 產出調得比來源寬（改標只能針對來源資料，由資料負責人做） |
| 唯一出口 | 仍只經 `core/model_gateway.py`＋LiteLLM SDK；**不直連 Anthropic SDK**，閘道外的程式碼不得出現供應商名稱或金鑰（FR-CORE-11 (d)） |
| 外送前檢查 | 閘道在送出前再驗一次標籤；任何輸入缺標籤即視為 `unknown` 改走地端。每次呼叫照常寫 ModelCallRecord，記實際路由（地端／外部） |
| 失敗（雙向不自動改走） | 地端失敗不改走雲端；雲端失敗也不改走地端。Run 以 `error_code`=local_model_unavailable 或 cloud_model_unavailable 結束，由人重試。理由：邊界之外還要路由可預期、結果可重現。「改用地端重試」按鈕：**已決（使用者 d）**，見 §7 |
| 金鑰 | Anthropic API 金鑰只放本機 `.env`（變數名稱由 docs/14 下一輪定），不進 repo、不進記錄檔、不進 ModelCallRecord |
| 預算 | 每案與 demo 總額上限：**待使用者決定**；超過即 `blocked_budget`，不改走地端 |
| 紀錄 | ModelCallRecord 記 `route` 與完整模型 ID `model`（ADR-004 A.12 第 10 點），成本依模型核算 |
| 不適用 | 即時訪談副手（ADR-013）、影音轉錄與遮蔽（ADR-008）全程地端，不看標籤；AI 管家的使用者輸入取專案的面板輸入分級（預設 sensitive，ADR-010 §6.4），所以預設走地端 |
| 模型 | 型號已決（使用者 2026-12-21，照建議混用）：F07 概念書、F08 HTML 原型用 `claude-opus-5-5`，其餘用 `claude-sonnet-5-5`，GUIDE 拒絕分類用 `claude-haiku-5-5`（`docs/ai/model-routing-plan.md`）；地端是 Qwen3-VL 8B instruct |

**示範重點**：同一個畫面，可外送資料走雲端、機敏資料走地端，ModelCallRecord 能證明機敏與未知資料外送 0 次。

**已決**：Claude 型號（混用，見上表）；雲端失敗雙向不自動改走，由人按「改用地端重試」（§7）。

**仍待確認**：雲端**費用上限**（使用者：「成本之後決定」）；正式版改回能力足夠的地端模型（Q-004）。

## 7. 修訂：編排與佇列在 demo 不再簡化（2026-12-21，使用者 D1、D2）

> 來源：使用者 2026-12-21 決定 D1-1、D1-2、D2、D2-1～D2-3。本節修訂 §2.3（流程編排）與 §2.5（非同步任務）的推薦 B；其餘決策不變，本 ADR 狀態維持已接受。

| 層 | 原 demo 選擇（§2.3、§2.5） | 改為 | 依據 |
| :--- | :--- | :--- | :--- |
| 流程編排 | 應用層狀態機 | LangGraph，checkpoint 存同一個 PostgreSQL（獨立 schema），中斷後接著跑 | [ADR-002 §6](./ADR-002-langgraph-workflow-orchestration.md)（已接受） |
| 非同步任務 | 資料庫任務表＋單一 Worker；RUNNING 超過 300 秒重排 | Celery＋Redis；`local_gpu`／`cloud` 兩個佇列依資源分開限量；心跳判斷卡住；失敗主動通知 | [ADR-006 §6](./ADR-006-async-task-queue.md)（已接受） |

- **300 秒規則取消**：`INSIGHTDOCK_STALL_SECONDS` 與 ADR-006 檔頭的「demo 恢復規則」由心跳取代。
- **docker compose（只寫文件，本輪不改檔）**：服務改為 `db`、`redis`（AOF、掛 volume）、`migrate`、`api`、`worker-gpu`、`worker-cloud`、`beat`（心跳掃描與 checkpoint 清理排程）、`asr`（地端 ASR（**推薦**：主選 Breeze-ASR-25＋faster-whisper（CUDA），備案 Whisper large-v3-turbo；依 `docs/ai/local-asr-selection.md`，**待展示機 S0～S8 驗證後確認**））、`web`，加上 ADR-012 的原型靜態服務（暫名 `prototype`）。細節由 docs/14 下一輪落。
- **外部服務**：§3「外部服務只剩 PostgreSQL 與本機模型」改為 PostgreSQL、Redis、本機模型，以及 D-006 的 Claude（§6）。
- **§4 後果的修正**：「LangGraph 恢復、Celery 重投都未驗證」不再成立，這兩項改由 demo 實際示範；Supabase RLS 與容器隔離仍未驗證。
- **影音**：F11／F12 demo 現場跑（使用者 2026-12-21 選 C），錄製回放為備援；人臉模糊維持示範圖。
- **地端 ASR**：compose **另加一個服務 `asr`**（理由：要 GPU、要獨立的無對外網路設定、API 與 Worker 都要呼叫，放進 api 或 worker 會讓兩邊都綁 GPU 與音訊依賴）。只在內部網路、對外連線 0、關遙測，見 ADR-013 Demo 範圍。

### 雲端失敗時的「改用地端重試」（使用者決定 d）

§6「失敗（雙向不自動改走）」補一句：可外送資料的 run 因 `cloud_model_unavailable` 失敗時，畫面提供「**改用地端重試**」按鈕。**由人按下**，系統建立一個新 run（新的任務層冪等鍵，`input_refs` 相同但多一個路由覆寫 `route_override`=onprem），記錄者是按的人；原 run 保留 ERROR。系統仍然**不自動**改走。方向只有「雲端 → 地端」：分級更嚴的方向，不影響資料邊界；地端失敗**不**提供改走雲端的按鈕。

---

| 日期 | 審核人 | 備註 |
| :--- | :--- | :--- |
| 2026-12-21 | 待確認 | 初稿（T03），狀態 Proposed |
| 2026-12-21 | 使用者 | 核准，轉 Accepted（T19） |
