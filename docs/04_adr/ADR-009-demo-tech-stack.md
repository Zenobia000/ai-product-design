# ADR-009: Demo 技術棧（期末展示範圍）

> **狀態:** 已接受（Accepted） | **日期:** 2026-12-21 | **決策者:** 使用者（2026-12-21 核准，全部照推薦）；架構師提案
>
> **核准附註:** demo 不做登入畫面，改以切換種子帳號示範（回答 §5 第 3 項）。本機模型暫定 Qwen3-VL 8B（**假設**，展示機未定）。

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
  - 機敏與未知資料不外送（NFR-01、[ADR-003](./ADR-003-model-routing-and-data-boundary.md)）——demo 只有地端路由，外部路由不設定。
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

**推薦 A。** 與既有 ADR：一致（ADR-003 demo 範圍）。模型暫定 Qwen3-VL 8B（**假設**，展示機未定；見 `docs/ai/local-model-recommendation.md`）。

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

**推薦**：單一 `docker compose up` 起 PostgreSQL、API、Worker、前端；Ollama 裝在展示機本機（假設）。不做雲端部署。

## 3. 決策

**選擇（使用者 2026-12-21 核准）**：React+TS（Vite）／FastAPI+Pydantic 模組化單體／應用層狀態機／本機 PostgreSQL＋Repository／資料庫任務表＋單一 Worker／應用內閘道＋LiteLLM SDK＋本機小模型／Playwright 在 Worker 內＋白名單／pytest-bdd＋Playwright＋Vitest／docker compose。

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
2. 本機小模型型號與展示機硬體（AI科學家；Q-004 demo 部分）。
3. ~~demo 要真的登入畫面~~：使用者決定不做，以切換種子帳號示範。

---

| 日期 | 審核人 | 備註 |
| :--- | :--- | :--- |
| 2026-12-21 | 待確認 | 初稿（T03），狀態 Proposed |
| 2026-12-21 | 使用者 | 核准，轉 Accepted（T19） |
