# 架構與設計文件 - InsightDock（AI 產品領航員）

> **版本:** v0.1 | **更新:** 2026-12-17 | **狀態:** 草稿（所有關聯 ADR 仍為「提議中」，本文隨之為待審）
>
> **語域:** L2 橋接。業務詞與工程詞並列；來源無法確認處標「假設」「待確認」。雛形期走 happy path，不窮舉法規、權限與邊界案。
>
> **來源:** [BRD](./01_business_requirements.md)、[PRD](./02_project_brief_and_prd.md)、[BDD 指南](./03_behavior_driven_development_guide.md)、[ADR 索引](./04_adr/README.md)、[prodcut_thinking.md](./prodcut_thinking.md) §5–6、[remand.md](./remand.md)。

---

> **2026-12-21 範圍擴大（T101）：** 現行 demo 架構見 [第 9 部分](#第-9-部分範圍擴大後的-demo-架構2026-12-21已收斂)（22 個模組邊界已收斂、LangGraph＋Celery＋Redis、雲端／地端路由、地端 ASR、原型靜態服務、外部權杖頁、通知中心）。第 1～8 部分與它衝突處以第 9 部分為準。

## 0. 本文範圍與讀法

| 項目 | 說明 |
| :--- | :--- |
| 主體 | 1→100（原型內測、真人驗證、改版、交付）：模組 M04–M09，即 PRD 首版主體 |
| 入口 | 0→1（從問題到第一個驗證方案）：只收**精簡版**入口，見 §3.5；完整 34 節點 Agent Graph 屬後續版本 |
| 後續 | M01–M03（市場蒐集、痛點分析、角色與競品）屬第二階段擴充；MiroFish、pgvector 延後 |
| 設計約束 | 與 [ADR-001](./04_adr/ADR-001-modular-monolith-vs-microservices.md) 至 [ADR-008](./04_adr/ADR-008-privacy-pipeline-and-media-processing.md) 一致；ADR 若改決定，本文同步改 |

> **假設（全文共通）：** 團隊規模、地端 GPU、客戶核准的地端環境（PRD Q-004）、Supabase 資料所在地皆未確認；下文凡依賴這些處皆標「假設」。
>
> **本輪 demo 範圍（2026-12-19，PRD D-003）：** 下文標「MVP」的範圍在本輪只做約 14 個切片（見 [SRS 總覽](./18_srs/README.md) §3.1）。**CLIP 與影音處理管線（Whisper、pyannote、Presidio＋CKIP、FFmpeg、遮蔽審核、`infra/media/`）本輪延後**，首版只匯入文字逐字稿；「地端」以開發者本機小模型示範。架構與圖維持完整設計不重畫，仍為「提議中」。來源：[srs-open-decisions](./archive/srs-open-decisions.md)。

---

## 第 1 部分：架構總覽

### 1.1 C4 模型

#### 1.1.0 命名防呆

| 術語 | 本文中指什麼 | 勿混淆 |
| :--- | :--- | :--- |
| **C4 System Context / Container / Component** | 架構圖縮放層級 | 不等於 M01–M09 |
| **M01–M09** | 九個**邏輯模組**（業務能力切分），皆在同一個 API 程序或 Worker 內 | 不是 C4 Container，不是獨立部署服務（ADR-001） |
| **Phase A / Phase B** | remand.md 的 0→1 研究階段 / 1→100 產品驗證階段 | 與 C4 層級無關 |
| **Gate（閘門）** | 工作流中的人工核可點 | 與 API Gateway、LiteLLM 閘道不同 |

> 本文 C4 一律寫全稱 `System Context` / `Container` / `Component`，不裸寫 L1–L4。

#### 1.1.1 外部系統清單

| 類別 | 外部系統 | 狀態 |
| :--- | :--- | :--- |
| 資料源 | 客戶提供的原型 URL、已授權錄音／錄影／逐字稿（人工匯入） | MVP |
| 資料源 | 市場、社群、競品搜尋 API（M01） | 後續（第二階段） |
| 模型 | 外部 LLM／VLM 供應商（僅限「可外送」資料） | MVP，受 ADR-003 邊界約束 |
| 模型 | 地端模型（LLM、Whisper、pyannote） | MVP，**假設**客戶核准環境可用（本輪 demo：以本機小模型視為地端，Whisper、pyannote 隨影音管線延後） |
| 推送 | 無（首版不做通知推送） | 待確認 |
| 備份 | 資料庫與物件儲存備份 | 待確認（見 §5.1） |
| 雲端 IaaS／託管 | Supabase（Auth、PostgreSQL）；受控物件儲存 | 有條件（ADR-005） |

#### 1.1.2 Container 清單

> **已由 [§9.2](#92-容器demo) 取代 demo 欄**：下表「demo（ADR-009）」欄的「LangGraph 改應用層狀態機」「不起 Redis」「單一 Worker」「單一地端路由」「影音不起」皆已過時。

> **Demo 形態（[ADR-009](./04_adr/ADR-009-demo-tech-stack.md)，已接受）:** 本輪只起四個容器——Web UI、API、單一 Worker、PostgreSQL；模型為展示機本機 Ollama（Qwen3-VL 8B，假設）。下表「demo」欄註明各 Container 在本輪的替代；正式版仍依表內技術。

| Container | 類型 | 技術 | 何時啟用 | Component 圖 | demo（ADR-009） |
| :--- | :--- | :--- | :---: | :---: | :--- |
| Web UI | 瀏覽器 SPA | React + TypeScript | MVP | 略（前端規格另見後續 L3 文件） | 同；Vite，無登入畫面（切換種子帳號） |
| API 應用（模組化單體） | 程序 | FastAPI、Pydantic、LangGraph | MVP | 有（§1.1 Component） | FastAPI＋Pydantic；LangGraph 改應用層狀態機 |
| 任務佇列 | 服務 | Redis | MVP | 略（第三方元件，依其規範） | 不起；改 PostgreSQL 任務表 |
| 通用 Worker | 程序 | Celery | MVP | 表代圖（執行 M05、M07、M08、M09 的長任務；編排在 API 應用，長任務經 Task Dispatcher 派送） | 單一 Worker 輪詢任務表 |
| 地端 AI Worker | 程序（受控環境） | Celery、Whisper、pyannote、Presidio＋CKIP、FFmpeg | MVP（影音管線本輪 demo 延後） | 表代圖（M06 處理管線，見 §4.4） | 不起（影音延後）；地端分析由單一 Worker 經本機模型執行 |
| 原型沙箱 | 容器（任務結束即銷毀） | Playwright、Chromium | MVP | 略（依 ADR-007 規則） | 不起容器；Playwright 在 Worker 內＋網域白名單 |
| 模型閘道 | 程序 | LiteLLM（含 Privacy Gateway 前置檢查） | MVP | 略 | 應用內模組（`core/model_gateway.py`）＋LiteLLM SDK，單一地端路由 |
| 資料庫 | DB | PostgreSQL（Supabase，含 RLS） | MVP | 表代圖（§4.1 ER） | 本機 PostgreSQL 16（Docker），隔離在應用層 |
| 物件儲存 | 儲存 | Private Raw Storage、Sanitized Storage（分區） | MVP | 略（無內部元件） | 不起；demo 只有文字逐字稿，存資料庫 |
| 市場研究 Worker 群 | 程序 | LangGraph 子圖（M01–M03、34 節點） | 後續 | 略（後續版本） | 不做 |

#### 1.1.3 System Context

```mermaid
flowchart TB
    researcher["UX 研究員<br/>(Person)"]
    designer["設計師<br/>(Person)"]
    pm["PM／專案負責人<br/>(Person)"]
    dataowner["資料負責人<br/>(Person)"]

    subgraph boundary["InsightDock 軟體系統"]
        sys["InsightDock<br/>產品決策驗證平台"]
    end

    prototype["客戶原型／上線站台<br/>(被測對象)"]
    extllm["外部 LLM／VLM 供應商"]
    locallm["地端模型<br/>(客戶核准環境)"]
    supa["Supabase<br/>Auth + PostgreSQL"]
    backup["備份服務 (待確認)"]
    market["市場／社群搜尋 API"]

    researcher -->|"HTTPS: 登錄證據、判讀、核可片段"| sys
    designer -->|"HTTPS: 提交改版與原型版本"| sys
    pm -->|"HTTPS: 核可方向、版本與交付"| sys
    dataowner -->|"HTTPS: 設定資料分級與保存範圍"| sys
    sys -->|"HTTPS: 授權範圍內操作原型"| prototype
    sys -->|"HTTPS: 僅『可外送』資料的推論"| extllm
    sys -->|"HTTP (內網): 機敏資料推論"| locallm
    sys -->|"HTTPS/SQL: 認證與資料存取"| supa
    sys -.->|"備份 (待確認)"| backup
    sys -.->|"HTTPS: 蒐集市場證據 (後續)"| market
```

**備註：** 虛線為待確認或後續。開發工具（GitHub、CI）不屬於 System Context。

#### 1.1.4 Container（現況：MVP）

```mermaid
flowchart TB
    user["使用者<br/>研究員／設計師／PM／資料負責人"]

    subgraph boundary["InsightDock"]
        web["《container》Web UI<br/>React + TypeScript"]
        api["《container》API 應用（模組化單體）<br/>FastAPI + LangGraph + Pydantic<br/>M04–M09 邏輯模組"]
        redis[("《queue》Redis<br/>Job Queue")]
        worker["《container》通用 Worker<br/>Celery"]
        aiworker["《container》地端 AI Worker<br/>Celery + Whisper + pyannote<br/>+ Presidio/CKIP + FFmpeg"]
        sandbox["《container》原型沙箱<br/>Playwright + Chromium"]
        llmgw["《container》模型閘道<br/>LiteLLM + Privacy Gateway"]
        db[("《database》PostgreSQL<br/>Supabase + RLS")]
        raw[("《storage》Private Raw Storage<br/>原始影音")]
        san[("《storage》Sanitized Storage<br/>去識別化衍生物")]
    end

    proto["客戶原型"]
    ext["外部 LLM／VLM"]
    local["地端模型"]

    user -->|"HTTPS"| web
    web -->|"HTTPS REST + WebSocket"| api
    api -->|"SQL"| db
    api -->|"Redis protocol: 派送任務"| redis
    redis -->|"Redis protocol: 取任務"| worker
    redis -->|"Redis protocol: 取任務 (地端佇列)"| aiworker
    worker -->|"SQL"| db
    worker -->|"CDP over 內部網路: 驅動瀏覽器"| sandbox
    sandbox -->|"HTTPS: 僅白名單網域"| proto
    api -->|"HTTP: 模型請求"| llmgw
    worker -->|"HTTP: 模型請求"| llmgw
    aiworker -->|"HTTP (內網): 地端推論"| llmgw
    llmgw -->|"HTTPS: 可外送資料"| ext
    llmgw -->|"HTTP (內網): 機敏/未知資料"| local
    aiworker -->|"file I/O: 寫入 raw"| raw
    aiworker -->|"file I/O: 審核後寫入"| san
    api -->|"file I/O: 讀取 sanitized"| san
```

**Container 檢查：**
- 與 §1.1.2 清單雙向核對；市場研究 Worker 群屬後續，畫於下方 Target 圖。
- Clean Architecture 分層不畫在此圖（見 §1.3）。
- 為何地端 AI Worker 與通用 Worker 分開：ADR-001 待確認項已標出此邊界未定；本文採來源 §6.2 拓撲的畫法（分開），**待確認**。

#### 1.1.5 Container（Target / Future State）

全部實線，呈現第二階段與 0→1 完整能力上線後的視野。

```mermaid
flowchart TB
    user["使用者"]

    subgraph boundary["InsightDock（目標狀態）"]
        web["Web UI"]
        api["API 應用（模組化單體）<br/>M01–M09 + 0→1 Graph"]
        redis[("Redis")]
        worker["通用 Worker"]
        research["研究 Worker 群<br/>M01 市場蒐集 / M02 痛點分析 / M03 角色與競品<br/>LangGraph 子圖"]
        aiworker["地端 AI Worker"]
        sandbox["原型沙箱"]
        llmgw["模型閘道"]
        db[("PostgreSQL + pgvector")]
        raw[("Private Raw Storage")]
        san[("Sanitized Storage")]
    end

    market["市場／社群／競品 API"]
    ext["外部 LLM／VLM"]
    local["地端模型"]
    proto["客戶原型"]

    user -->|"HTTPS"| web
    web -->|"REST + WebSocket"| api
    api -->|"SQL"| db
    api -->|"Redis"| redis
    redis -->|"Redis"| worker
    redis -->|"Redis"| research
    redis -->|"Redis"| aiworker
    research -->|"HTTPS: 蒐集證據"| market
    research -->|"HTTP"| llmgw
    worker -->|"CDP"| sandbox
    sandbox -->|"HTTPS: 白名單"| proto
    worker -->|"HTTP"| llmgw
    aiworker -->|"HTTP 內網"| llmgw
    llmgw -->|"HTTPS"| ext
    llmgw -->|"HTTP 內網"| local
    aiworker -->|"file I/O"| raw
    aiworker -->|"file I/O"| san
```

#### 1.1.6 Component（zoom: API 應用）

只展開「API 應用（模組化單體）」一個 Container。箭頭語意：**call**（同程序函式呼叫）；模組間唯一合法介面是 Pydantic 資料契約（[ADR-004](./04_adr/ADR-004-data-contract-and-evidence-lineage.md)）。

```mermaid
flowchart TD
    subgraph container["Container: API 應用（模組化單體，FastAPI）"]
        subgraph iface["介面層"]
            rest["REST 路由<br/>/api/v1/..."]
            ws["WebSocket 路由<br/>runs/events、sessions/live"]
        end
        subgraph app["應用層（工作流與用例）"]
            wf["工作流編排<br/>LangGraph + Checkpointer"]
            m04["M04 研究規劃"]
            m05["M05 AI 內測（派送）"]
            m06["M06 真人測試（登錄／派送）"]
            m07["M07 證據分析"]
            m08["M08 改版設計"]
            m09["M09 結案交付"]
            m00["0→1 入口（精簡版，§3.5）"]
            m10["M10 AI 管家（ADR-010，提議中）<br/>階段推算、對話、修改建議"]
        end
        subgraph domain["領域層"]
            contract["資料契約<br/>Pydantic 物件與版本規則"]
            rules["不變量<br/>不可變版本、證據必附、舊版核可阻擋"]
        end
        subgraph infra["基礎設施層"]
            repo["Repository（PostgreSQL）"]
            queue["Task Dispatcher（Celery client）"]
            llmclient["模型 Client（呼叫模型閘道）"]
            store["Storage Adapter"]
        end
    end

    rest -->|call| wf
    ws -->|call| wf
    wf -->|call| m04
    wf -->|call| m05
    wf -->|call| m06
    wf -->|call| m07
    wf -->|call| m08
    wf -->|call| m09
    wf -->|call| m00
    m04 -->|import| contract
    m05 -->|import| contract
    m06 -->|import| contract
    m07 -->|import| contract
    m08 -->|import| contract
    m09 -->|import| contract
    contract -->|import| rules
    m05 -->|call| queue
    m06 -->|call| queue
    m07 -->|call| llmclient
    m08 -->|call| llmclient
    m09 -->|call| llmclient
    m07 -->|call| queue
    m08 -->|call| queue
    m09 -->|call| queue
    rest -->|call| m10
    m10 -->|讀取狀態、套用建議| m04
    m10 -->|讀取狀態、套用建議| m09
    m10 -->|import| contract
    m10 -->|call，只走地端| llmclient
    wf -->|call| repo
    m06 -->|call| store
```

**檢查：** 領域層無箭頭指向基礎設施層；依賴方向由應用層向下（應用層呼叫基礎設施的抽象介面，實作位於基礎設施層）。

#### 1.1.7 Container 揭露狀態與 C4 審查

| 項目 | 狀態 |
| :--- | :--- |
| System Context、Container（現況與 Target）、API 應用 Component 各一張 | 完成 |
| 其他 Container 的 Component 圖 | 依 §1.1.2 表所列理由略或表代圖 |
| Sequence Diagram | 見 §3.4（三張） |
| Deployment Diagram | 見 §5.1 |
| DDD 戰術元素對應 | 見 §1.2.3 |

---

### 1.2 DDD 戰略與戰術設計

> DDD **限界上下文** 不等於 C4 System Context。

#### 1.2.1 限界上下文與 Container 對應

| 限界上下文 | 主要落在 | 涵蓋模組 | 業務意義 |
| :--- | :--- | :--- | :--- |
| 研究規劃（Research Planning） | API 應用 | M04、0→1 入口 | 定義問題、假設、測試條件 |
| AI 預檢（Prototype Pre-check） | 通用 Worker + 原型沙箱 | M05 | 預檢候選問題，不當最終依據 |
| 真人證據（Human Evidence） | 地端 AI Worker + 儲存 | M06 | 取得可回查、已去識別化的真人證據 |
| 證據分析與決策（Analysis & Decision） | API 應用 + 通用 Worker | M07、M08 | 把證據變成問題、改版方案與核可 |
| 交付（Delivery） | API 應用 + 通用 Worker | M09 | 產出可回查的 PRD、報告與片段 |
| 隱私與模型邊界（Privacy & Model Boundary） | 模型閘道、地端 AI Worker | Privacy Gateway | 機敏資料不外送 |

#### 1.2.2 通用語言

| 術語 | 定義 |
| :--- | :--- |
| 證據（Evidence） | 有來源、版本與同意範圍、可被引用的一筆研究材料 |
| 真人驗證 | 由研究員判讀的真人觀察；AI 觀察不等於真人驗證（PRD §4.2「真人與 AI 證據」；BRD BR-02、BR-06） |
| 去識別化狀態（`privacy_status`） | `raw`（原始）／`sanitized`（遮蔽並經人工審核）；外送外部模型與對外交付只能用 `sanitized`，核准地端環境內的分析可用 `raw`（ADR-008；demo 匯入預設 `sanitized`，待確認） |
| 驗證狀態（`validation_status`） | 區分 AI 推測、AI 觀察、真人確認（PRD §4.2；BRD BR-02、BR-06） |
| 問題（Issue） | 由證據支持的產品問題，帶嚴重度、證據 ID 與驗收條件 |
| 閘門（Gate） | 需人工核可才繼續的工作流節點 |
| 資料標籤 | 機敏／未知／可外送；未知視同機敏（ADR-003） |
| 輪次（Round） | 一次初測或複測；改版產生新版本，不覆寫舊結果 |

#### 1.2.3 Strategic Context Map

箭頭為 DDD Strategic Relationship，不是 data flow。

```mermaid
graph LR
    subgraph privacy["隱私與模型邊界"]
        PG[Privacy Gateway / LiteLLM]
    end
    subgraph planning["研究規劃"]
        PL[M04 / 0→1 入口]
    end
    subgraph precheck["AI 預檢"]
        AI[M05]
    end
    subgraph human["真人證據"]
        HU[M06]
    end
    subgraph analysis["證據分析與決策"]
        AN[M07 / M08]
    end
    subgraph delivery["交付"]
        DE[M09]
    end

    PL ==>|"PL: 測試計畫契約"| AI
    PL ==>|"PL: 測試計畫契約"| HU
    AI ==>|"CS: 預檢結果供分析"| AN
    HU ==>|"CS: 去識別化證據供分析"| AN
    AN ==>|"CS: 核准方案供交付"| DE
    PG -.->|"OHS: 統一模型入口"| AI
    PG -.->|"OHS: 統一模型入口"| AN
    PG -.->|"OHS: 統一模型入口"| DE
    HU -.->|"ACL: 隔離原始影音與衍生物"| AN
```

縮寫：PL＝Published Language、CS＝Customer-Supplier、OHS＝Open Host Service、ACL＝Anti-Corruption Layer。

#### 1.2.4 DDD 戰術元素對應

| DDD 元素 | 程式碼位置（建議，待實作時校準） | 說明 |
| :--- | :--- | :--- |
| Entity | `domain/`：Project、Prototype、Run | 有身分且會變化（狀態） |
| Value Object | `domain/`：Evidence 版本快照、AcceptanceCriteria | 寫入即不可變，改動產生新版本（ADR-004） |
| Aggregate Root | Project（專案隔離邊界）；Issue（含證據引用） | 一致性邊界：證據缺失則不得標正式 |
| Domain Service | 證據比較（AI 與真人）、複測判定 | 不屬單一 Entity 的純邏輯 |
| Domain Event | `RunCreated`、`EvidenceSanitized`、`DecisionRecorded` | 描述「已發生」的事 |
| Repository | `infra/persistence/`（目錄結構見 [08](./08_project_structure_guide.md)） | Aggregate 的持久化抽象 |
| Anti-Corruption Layer | `infra/model_client/`、`infra/design_adapter/` | 隔離模型供應商與設計工具差異 |
| Specification | 「可標為正式需求」「樣本足以判定」規則 | 集中業務判斷（PRD US-005、US-006） |

---

### 1.3 分層架構（Clean Architecture）

| 層 | 程式碼位置（建議） | 職責 |
| :--- | :--- | :--- |
| Domain | `domain/` | 資料契約、不變量、領域事件；不含資料庫與框架程式碼 |
| Application | `app/` | 用例、LangGraph 工作流、M04–M09 的編排 |
| Infrastructure | `infra/` | PostgreSQL、Celery、模型 Client、Storage Adapter、Playwright 驅動 |

Clean Architecture 是邏輯分層；C4 Container 是物理 runtime，兩者不混畫。

### 1.4 技術選型

> **Demo 形態:** 本輪實際使用的技術棧見 [ADR-009](./04_adr/ADR-009-demo-tech-stack.md)（已接受）；下表為正式版選型，狀態欄維持各 ADR 的狀態。demo 對照：工作流→應用層狀態機、資料庫→本機 PostgreSQL、佇列→資料庫任務表、原型操作→Worker 內 Playwright＋白名單、模型路由→應用內閘道＋LiteLLM SDK＋本機 Qwen3-VL 8B（假設）、前端→React＋TS（Vite）。

| 分類 | 選用技術 | 選擇理由 | 備選方案 | ADR | 狀態 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 整體形態 | 模組化單體 + 獨立 Worker | 九模組先當邏輯模組，不拆微服務 | 微服務、純單體 | [ADR-001](./04_adr/ADR-001-modular-monolith-vs-microservices.md) | 提議中 |
| 工作流 | LangGraph | 內建暫停恢復與人工審核 | 自寫狀態機、純 Celery chain | [ADR-002](./04_adr/ADR-002-langgraph-workflow-orchestration.md) | 提議中 |
| 模型路由 | LiteLLM + Privacy Gateway | 程式層強制資料邊界 | 直連供應商、全地端 | [ADR-003](./04_adr/ADR-003-model-routing-and-data-boundary.md) | 提議中 |
| 資料契約 | Pydantic + ID 引用 + 不可變版本 | 可驗證、可回溯 | 自由文字、事件溯源 | [ADR-004](./04_adr/ADR-004-data-contract-and-evidence-lineage.md) | 提議中 |
| 資料庫與儲存 | Supabase（Auth、PostgreSQL、RLS）+ 受控儲存 | 開發速度，原始影音留在受控環境 | 自管 PostgreSQL、MinIO | [ADR-005](./04_adr/ADR-005-database-and-storage.md) | 提議中 |
| 非同步佇列 | Redis + Celery | 與拓撲一致，重試逾時現成 | LangGraph 內建背景、Postgres 佇列 | [ADR-006](./04_adr/ADR-006-async-task-queue.md) | 提議中 |
| 原型操作 | Playwright + 容器沙箱 + 網域白名單 | 最小必要隔離 | 與 Worker 同程序 | [ADR-007](./04_adr/ADR-007-prototype-sandbox-and-ai-operation.md) | 提議中 |
| 影音與去識別化 | Whisper、pyannote、Presidio＋CKIP、FFmpeg，地端處理 | 機敏不外送，遮蔽審核後才交付 | 先外送再遮蔽 | [ADR-008](./04_adr/ADR-008-privacy-pipeline-and-media-processing.md) | 提議中 |
| 前端 | React + TypeScript | 來源「保留」；demo 用 Vite | 待確認 | [ADR-009](./04_adr/ADR-009-demo-tech-stack.md) | 已接受（demo） |
| 向量檢索 | pgvector | 延後（跨專案語意檢索非 MVP） | 無 | 無 | 延後 |
| 可觀測性、CI/CD | 待確認 | 來源未載明 | 無 | 無 | 待確認 |

> **來源標注的未驗證項：** Open Design、diagram-design 尚無確切 Repository 與版本，API 與相容性未驗證；MiroFish 為 AGPL-3.0，商業整合前需評估授權義務（prodcut_thinking §6.1），皆不納入 MVP。

---

## 第 2 部分：需求摘要

### 2.1 功能性需求（對應 PRD 使用者故事）

| FR | 功能 | 對應 US／BR | 承載模組 |
| :--- | :--- | :--- | :--- |
| FR-1 | 建立原型與測試計畫（目標族群、版本、任務、成功條件、複測門檻） | US-001、BR-01、BR-02 | M04 |
| FR-2 | AI 預檢候選問題，顯示進度、失敗原因，可重試 | US-002、BR-01、BR-02 | M05 |
| FR-3 | 登錄真人證據，可回查來源、同意範圍與審核人 | US-003、BR-02、BR-04、BR-06 | M06 |
| FR-4 | 提交與問題相連的改版方案，PM 核可複測版本 | US-004、BR-02、BR-03 | M08 |
| FR-5 | v1／v2 對照，按事前標準判定，樣本不足顯示「無法判定」 | US-005、BR-02 | M07 |
| FR-6 | 產出主管摘要、決策報告、需求草稿；正式 PRD 須達標複測與逐項審核 | US-006、BR-01、BR-02、BR-03、BR-07 | M09 |
| FR-7 | 機敏資料走地端模型，沿用同一套審查流程 | US-007、BR-01、BR-04 | 模型閘道 |
| FR-8 | 從產品構想啟動 0→1 研究 | US-008、BR-01、BR-06 | 0→1 入口（§3.5） |
| FR-9 | PM 依證據核可方向（推進／轉向／補證／停止） | US-009、BR-03、BR-06 | 0→1 入口 |
| FR-10 | 由發現定位證言與原始影片，核可片段後匯出 | US-010、BR-01、BR-04、BR-07 | M06、M09 |
| FR-11 | 核可的 0→1 方向接入 1→100，上線後開下一輪 | US-011、BR-02、BR-03、BR-06、BR-08 | 工作流 + 資料契約 |

> BR 編號以 BRD（docs/01）與 PRD §3.2「對應 BRD」欄為準（`prodcut_thinking.md` 的 BR 編號不同，不得混用）。追溯確認以 PRD 與 [BDD 指南](./03_behavior_driven_development_guide.md) 為準；本表為摘要，若與 PRD 衝突以 PRD 為準。

### 2.2 非功能性需求

| 分類 | 需求描述（PRD） | 目標值 | 設計策略 |
| :--- | :--- | :--- | :--- |
| NFR-01 | 專案隔離與地端資料邊界 | 未授權讀寫匯出成功 0 次；機敏內容送外部 0 次 | RLS + 後端授權檢查；模型閘道依資料標籤強制路由（ADR-003、ADR-005） |
| NFR-02 | 研究紀錄與決策一致性 | 重複送出只一份；舊版核可被擋；決策可查操作者、時間、版本 | 不可變版本 + 冪等鍵 + 核可時比對版本（ADR-002、ADR-004、ADR-006） |
| NFR-03 | 可用性與成本 | 桌面 Chrome／Edge；2 人同時、單案 20 筆證據；查詢與啟動預檢 P95 暫 2 秒 | 長任務一律非同步；顯示狀態與逾時原因；記錄模型用量。數值為暫定（PRD 4.5） |

---

## 第 3 部分：系統設計

### 3.1 架構模式

- **模式：** 模組化單體（FastAPI）+ 獨立 Worker + LangGraph 工作流。
- **理由：** M01–M09 的輸入輸出已契約化，邊界現成；MVP 力氣放在證據鏈與改版閉環，而非基礎建設（ADR-001）。日後要拆服務，沿資料契約邊界切。

### 3.2 系統元件圖

引用 §1.1.4 與 §1.1.6，不重複貼。

### 3.3 元件（模組）職責

> **模組邊界以 [§9.1](#91-模組邊界已收斂) 的 22 個模組為準**；下表 M01～M10 是來源評估稿的切法，保留作對照（M01～M03、M05、M08 的內容已由 PAIN、PERS、SURV、SYNT、PROT 等模組承接）。

來源 prodcut_thinking §5.3 的 IPO。

| 模組 | Input | 核心處理／工具 | Output | 階段 | 主要執行位置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| M01 市場蒐集 | 研究題目、關鍵字 | 搜尋 API、擷取、去重 | Evidence[] | 後續 | 研究 Worker |
| M02 痛點分析 | Evidence[] | Embedding、分群、LLM | PainPoint[] | 後續 | 研究 Worker |
| M03 角色與競品 | 痛點、客群、競品 | LiteLLM、選配 MiroFish | Persona[]、Hypothesis[] | 後續 | 研究 Worker |
| **M04 研究規劃** | 假設、專家回答、原型 | LLM、人工確認 | ResearchPlan、TestPlan | MVP | API 應用 |
| **M05 AI 內測** | 原型 URL、Persona、測試計畫 | Playwright + VLM + LLM | SyntheticObservation[] | MVP | 通用 Worker + 沙箱 |
| **M06 真人測試** | 測試任務、影音、操作事件 | WebSocket、Whisper、pyannote、Privacy Service | SanitizedEvidence[] | MVP（影音轉錄與遮蔽本輪 demo 延後，首版匯入文字逐字稿） | API + 地端 AI Worker |
| **M07 證據分析** | AI 與真人觀察 | LLM、規則、統計 | Finding[]、Issue[] | MVP | API 應用編排；長任務派給通用 Worker |
| **M08 改版設計** | Issue[]、原型版本、設計限制 | LLM 草擬建議；登錄改版方案與版本（程式碼生成、Design Adapter 為後續） | RedesignProposal（登錄版本與 AI 草擬建議）；PrototypeCandidate[] 為後續 | MVP 為登錄與草擬；生成原型後續 | API 應用編排；AI 草擬走通用 Worker |
| **M09 結案交付** | 核准方案、複測結果 | LLM、報告與圖表 | PRD、Report、Clips | MVP（Clips 影音片段本輪 demo 延後） | API 應用編排；長任務派給通用 Worker + FFmpeg |

| **M10 AI 管家**（ADR-010，提議中；demo 代號 `guide`） | 專案狀態、使用者輸入、目前頁面 | 規則推算階段與下一步；地端 LLM 撰寫說明與修改建議 | GuideMessage、EditProposal；套用後由擁有模組寫入的新版本 | MVP（使用者 2026-12-21 納入） | API 應用（同步呼叫地端模型，不經 Worker） |

> **M10 的界線：** AI 只產生建議；套用由人按、由擁有模組（M04 的 plan、kick，M09 的 dlvr）寫成新版本。判定、核可、決策不經 M10。階段軌不依賴模型，地端不可用時仍可顯示。詳見 [ADR-010](./04_adr/ADR-010-ai-guide-assistant.md)。

> **與 PRD 的關係（待確認）：** PRD §4.4 將「自動生成可操作原型」排為後續，首版由設計師以既有工具製作原型。M08 在 MVP 的實際範圍因此是「登錄改版方案與版本、AI 草擬建議」，程式碼生成屬後續或選配。此處以 PRD 為準（上表 M08 列已按 MVP 範圍填寫）。

### 3.4 關鍵使用者旅程（Sequence）

#### 3.4.0 AI 管家：修改建議與套用（US-012，ADR-010 提議中）

```mermaid
sequenceDiagram
    actor U as 使用者
    participant W as Web UI（右側面板）
    participant G as M10 AI 管家（guide）
    participant C as core（ObjectService、model_gateway）
    participant L as 地端模型
    participant M as 擁有模組（plan／kick／dlvr）

    U->>W: 輸入「把樣本條件改成 6 人」
    W->>G: POST 訊息（目前頁面、target_ref）
    G->>C: 以使用者身分讀本專案相關物件最新版
    G->>C: 呼叫模型（標籤 unknown → 只走地端）
    C->>L: 推論
    alt 地端不可用
        C-->>G: LocalModelUnavailable
        G-->>W: GuideMessage(error)：「AI 管家暫時無法使用」，不改走外部
    else 成功
        L-->>C: 回覆
        C-->>G: 回覆＋ModelCallRecord
        G->>G: 剔除不在上下文的引用、不可改欄位、決策類鍵
        G->>C: 寫 EditProposal(v1, origin=ai_draft) 與 GuideMessage
        G-->>W: 說明＋逐欄 before／after
        U->>W: 按「套用」
        W->>G: 套用（expected_prev_version）
        G->>M: 套用 edits
        M->>C: new_version（created_by=使用者，source_proposal_ref）
        C-->>W: 新版本；建議狀態推算為 applied
    end
```

階段軌與「下一步」清單由 M10 的規則從專案狀態推算（`GET …/guide/stage`），不呼叫模型。


#### 3.4.1 AI 預檢（US-002，同步請求 + 非同步執行）

```mermaid
sequenceDiagram
    actor R as 研究員
    participant W as Web UI
    participant A as API 應用
    participant Q as Redis
    participant K as 通用 Worker
    participant S as 原型沙箱
    participant G as 模型閘道
    participant P as 客戶原型

    R->>W: 啟動 AI 預檢
    W->>A: POST /api/v1/runs (HTTPS)
    A->>A: 以冪等鍵檢查是否已有同輸入的 run
    A->>Q: 派送任務（非同步）
    A-->>W: 202 + run_id
    W->>A: WS /runs/{id}/events（訂閱進度）
    Q->>K: 取任務
    K->>S: 建立沙箱（白名單網域）
    S->>P: HTTPS 操作授權範圍內頁面
    P-->>S: 頁面與回應
    K->>G: 畫面／紀錄送模型判讀
    G-->>K: 候選問題
    K->>A: 寫入 SyntheticObservation（不可變版本）
    A-->>W: 進度事件：完成
    alt 沙箱或模型失敗
        K-->>A: 失敗原因
        A-->>W: 顯示失敗原因，可重試或改走人工測試
    end
```

#### 3.4.2 真人影音處理與去識別化（US-007、US-010）

> Private Raw Storage 與 Sanitized Storage 只由受控環境內的地端 AI Worker 寫入，API 只簽發指令、讀取已審核衍生物，與 §1.1.4 Container 圖、§5.1.1 部署圖一致（ADR-008）；API 是否需要直接寫入待確認。

```mermaid
sequenceDiagram
    actor R as 研究員
    participant A as API 應用
    participant Q as Redis
    participant L as 地端 AI Worker
    participant Raw as Private Raw Storage
    participant San as Sanitized Storage
    participant DB as PostgreSQL

    R->>A: 匯入已授權影音（HTTPS）；API 只簽發上傳授權並記錄中繼資料
    A->>Q: 派送「接收並處理」任務（只帶 ID 與授權，不帶原始檔）
    Q->>L: 取任務（地端佇列）
    L->>Raw: 地端 AI Worker 接收並寫入原始檔（privacy_status=raw）
    L->>L: Whisper 轉錄 + pyannote 說話者分離
    L->>L: Presidio+CKIP 標記個資；FFmpeg 遮蔽
    L->>DB: 寫入待審遮蔽結果（含時間碼）
    R->>A: 人工遮蔽審核（必經閘門）
    alt 通過
        A->>DB: 記錄審核人、時間、版本
        A->>Q: 派送「發佈衍生物」指令
        Q->>L: 取任務
        L->>San: 地端 AI Worker 寫入衍生物（privacy_status=sanitized）
    else 不通過
        A->>L: 退回重新遮蔽
    end
```

#### 3.4.3 改版決策與複測交付（US-004、US-005、US-006）

```mermaid
sequenceDiagram
    actor D as 設計師
    actor P as PM
    participant A as API 應用
    participant WF as LangGraph 工作流
    participant DB as PostgreSQL

    D->>A: 提交改版方案（對應 Issue 與證據）
    A->>DB: 寫入 PrototypeCandidate 新版本
    A->>WF: 進入核可閘門 interrupt()
    P->>A: POST /runs/{id}/approve（HTTPS）
    A->>DB: 比對版本，寫入決策紀錄
    alt 核可對象已被新版取代
        A-->>P: 阻擋，要求對新版重新核可
    else 版本有效
        A->>WF: 恢復執行：安排複測
    end
    A->>A: M07 對照 v1/v2，依事前標準判定
    alt 樣本不足或條件不可比
        A-->>P: 顯示「無法判定」與原因
    else 達標且證據完整
        A-->>P: M09 產出決策報告與需求草稿
    end
```

### 3.5 0→1 入口（精簡版）

來源 remand.md 的 Phase A 為六階段、34 節點、四個決策閘門（Scope／Evidence／Validation／Decision）的完整 Agent Graph；PRD 首版對 0→1 只要求「登錄問題與假設 → 匯入資料 → 比較支持／反對／缺口 → 核可方向 → 登錄第一個方案並記錄真人驗證」（US-008、US-009）。因此分兩層：

| 層 | 內容 | 狀態 |
| :--- | :--- | :--- |
| **MVP 精簡版** | 以資料契約登錄 ResearchQuestion、Hypothesis、人工匯入的 Evidence；同一個 LangGraph 工作流提供「補證／推進／轉向／停止」人工閘門；方向核可後產生 ApprovedConcept，帶入 1→100（US-011） | 納入首版 |
| **後續（V0）** | 研究問題定義、社群／競品／市場平行研究（M01）、證據驗證、去重、痛點分群（M02） | 後續 |
| **後續（V1）** | Persona、JTBD、機會識別與評分、假設生成與方案比較（M03） | 後續 |
| **後續（V2）** | Synthetic Persona 與反證 Agent、Evidence Gate／Validation Gate 完整規則、市場實驗 | 後續 |
| **後續（V3）** | 自動生成產品概念、MVP Scope、BRD／Roadmap | 後續 |

```mermaid
flowchart LR
    q["登錄研究問題<br/>與假設 (人)"] --> imp["匯入市場／競品／訪談證據 (人)"]
    imp --> cmp["比較支持／反對／缺口<br/>(AI 輔助，M07 邏輯)"]
    cmp --> g{"方向閘門 (人)<br/>推進／轉向／補證／停止"}
    g -->|補證| imp
    g -->|推進| first["登錄第一個方案<br/>與真人驗證結果"]
    first --> ac["ApprovedConcept"]
    ac --> p2["進入 1→100：M04–M09"]
    g -.->|停止或轉向| stop["決策報告（缺口與限制）"]
```

> **後續工作的優先順序（來源建議，未驗證）：** remand.md 建議 POC 先做 N04、N06、N07、N12、N14、N15、N18 七個節點，屬 V0–V1，與本版 MVP 主體（M04–M09）是**不同的切法**。兩者的先後須由 PM 決定（待確認，見 §7.1）。

---

## 第 4 部分：資料架構

### 4.1 資料模型

資料契約規則（[ADR-004](./04_adr/ADR-004-data-contract-and-evidence-lineage.md)，提議中）：每個物件含 `schema_version`、`project_id`、物件 ID、`version`、建立者與時間；引用只用 ID；寫入即不可變，修改產生新版本；人工決策為獨立紀錄；正式需求必須帶 `evidence_ids` 與決策紀錄 ID。

```mermaid
erDiagram
    PROJECT ||--o{ PROTOTYPE_VERSION : has
    PROJECT ||--o{ RUN : runs
    PROJECT ||--o{ EVIDENCE : collects
    PROTOTYPE_VERSION ||--o{ RUN : tested_by
    RUN ||--o{ OBSERVATION : produces
    EVIDENCE ||--o{ OBSERVATION : supports
    OBSERVATION }o--o{ ISSUE : groups_into
    EVIDENCE }o--o{ ISSUE : evidence_ids
    ISSUE ||--o{ PROTOTYPE_CANDIDATE : addressed_by
    PROTOTYPE_CANDIDATE ||--o| PROTOTYPE_VERSION : becomes
    ISSUE ||--o{ DECISION_RECORD : decided_by
    PROTOTYPE_CANDIDATE ||--o{ DECISION_RECORD : approved_by
    ISSUE ||--o{ REQUIREMENT_ITEM : derives
    DECISION_RECORD ||--o{ REQUIREMENT_ITEM : authorizes
    EVIDENCE }o--|| MEDIA_ASSET : references

    EVIDENCE {
        string evidence_id
        int version
        string evidence_type "ai_observation | human_observation | imported"
        string validation_status "ai_inferred | human_confirmed ..."
        string privacy_status "raw | sanitized"
        string consent_scope
    }
    ISSUE {
        string issue_id
        int version
        string severity
        string acceptance_metric
        float acceptance_target
    }
    DECISION_RECORD {
        string decision_id
        string target_version
        string decided_by
        string decision_type "direction | adoption | approval | deliverable_review"
        string outcome "依 decision_type：見下方對照"
    }
    MEDIA_ASSET {
        string asset_id
        string storage_zone "raw | sanitized"
        string timecode_ref
    }
```

> **決策結果詞彙對照：** 兩條路徑用不同列舉，由 `decision_type` 區分，不共用值。0→1（US-009，`direction`）推進／轉向／補證／停止＝`proceed`／`pivot`／`need_evidence`／`stop`；1→100（BRD BR-02、PRD §3.1，`adoption`）採用／調整／暫緩／結束＝`adopt`／`adjust`／`defer`／`end`，「不採用」一律記為 `defer`（使用者 2026-12-21）。欄位權威見 [ADR-004 附錄 A](./04_adr/ADR-004-data-contract-and-evidence-lineage.md)。

> **待確認（ADR-004）：** 完整物件清單與欄位表、版本號規則、撤回證據時「標記待複核」是新增版本或狀態欄位，皆尚無結論；上圖欄位為草案，以 prodcut_thinking §5.5 的 Issue 範例為骨架，其餘為本文推論。0→1 物件（ResearchQuestion、Hypothesis、ApprovedConcept）沿用同一規則，欄位待補。

### 4.2 一致性策略

- **強一致：** 決策紀錄與版本比對（核可時檢查對象版本未被取代）；冪等鍵的唯一約束。
- **最終一致：** 進度事件推送、報告與圖表生成、Celery 結果回寫與 LangGraph 狀態的同步（以誰為準：建議 LangGraph 管流程、Celery 管單任務，假設，見 ADR-006）。
- **冪等：** 冪等鍵分四層（ADR-004 規則 6，分層說明以該處為準）：流程節點層 `run_id` + 節點 ID + 輪次（ADR-002）；任務層 `project_id` + 任務種類 + 排序後輸入版本取雜湊，受理前可算出、不含 `run_id`（ADR-006）；建立層 用戶端 `Idempotency-Key`（建立新物件 v1）；寫入層 物件 ID + 版本唯一約束。

### 4.3 資料分類與合規

| 資料 | 標籤（暫定） | 路徑 | 依據 |
| :--- | :--- | :--- | :--- |
| 原始影音、未去識別化逐字稿 | 機敏 | 僅地端、Private Raw Storage | ADR-005、ADR-008 |
| 去識別化並經人工審核的衍生物 | 依專案政策 | Sanitized Storage；是否可外送依原專案政策，不因去識別化自動放行 | ADR-003 |
| 機敏的未公開原型文字、操作紀錄、截圖／DOM | 機敏（暫定） | 受控儲存，或資料庫只存參照；存放位置**待確認**（Q-004、ADR-005、ADR-007） | PRD §4.2、ADR-005 |
| 分級未知 | 視同機敏 | 僅地端 | ADR-003 |
| 核准外送的材料 | 可外送 | 外部或地端 | ADR-003 |

- Presidio＋CKIP 只是風險緩解，不保證辨識所有個資；影音遮蔽加人工審核為必經閘門（prodcut_thinking §5.4、ADR-008）。
- 即時追問（`WS /sessions/{id}/live`）機敏場次只走地端，不得早於遮蔽閘門外送原文。
- 保存、刪除與撤回政策：待確認（PRD Q-005）。

### 4.4 API 設計（摘要）

詳細規格另見 `06_api_design_specification`。來源端點如下，皆為**草案**。

| Endpoint | 用途 | 同步性 |
| :--- | :--- | :--- |
| `POST /api/v1/projects` | 建立研究專案 | 同步 |
| `POST /api/v1/prototypes` | 上傳原型並建立版本 | 同步 |
| `POST /api/v1/runs` | 建立非同步研究任務（冪等） | 202 非同步 |
| `GET /api/v1/runs/{id}` | 查詢執行狀態 | 同步 |
| `POST /api/v1/runs/{id}/approve` | 人工審核並恢復執行 | 同步 |
| `WS /api/v1/runs/{id}/events` | 即時任務進度 | 推送 |
| `WS /api/v1/sessions/{id}/live` | 逐字稿與訪談追問 | 推送 |
| `GET /api/v1/projects/{id}/artifacts` | 查詢研究交付物 | 同步 |

> **缺口：** 0→1 的方向核可、證據匯入、片段核可匯出尚無端點；run 對外狀態（Created…Cancelled）與 Graph 狀態的對應待確認（ADR-002）。

---

## 第 5 部分：部署與基礎設施

### 5.1 部署視圖

#### 5.1.1 目前環境（MVP，Docker Compose）

> **demo 服務清單已更新**：見 [§9.2](#92-容器demo) 與 [14 §1](./14_deployment_and_operations.md)。

來源 §6.1 以 Docker Compose 作初期部署；主機規格、地端環境位置皆**待確認**。

```mermaid
flowchart TB
    subgraph app_node["Node: 應用主機（假設單機）<br/>Linux / 規格待確認 / 1 instance"]
        web["《instance》Web UI<br/>port 443 / 80"]
        api["《instance》API 應用<br/>FastAPI :8000"]
        worker["《instance》通用 Worker x N（待確認）"]
        redis[("《instance》Redis :6379")]
        llmgw["《instance》LiteLLM :4000"]
    end

    subgraph sandbox_node["Node: 沙箱主機／容器網路（隔離）<br/>無內網路由，僅白名單出口"]
        sb["《instance》Playwright 沙箱<br/>任務結束即銷毀"]
    end

    subgraph controlled["Node: 受控地端環境（客戶核准，假設）<br/>GPU 規格待確認"]
        ai["《instance》地端 AI Worker<br/>Whisper / pyannote / Presidio+CKIP / FFmpeg"]
        raw[("Private Raw Storage")]
        san[("Sanitized Storage")]
        local["《instance》地端 LLM（待確認）"]
    end

    supa[("Supabase<br/>PostgreSQL + Auth")]
    ext["外部 LLM／VLM"]

    web -->|"HTTPS"| api
    api -->|"SQL / TLS"| supa
    api -->|"Redis"| redis
    redis -->|"Redis（跨區需連線設定，待確認）"| ai
    worker -->|"CDP"| sb
    api -->|"HTTP"| llmgw
    llmgw -->|"HTTPS"| ext
    llmgw -->|"HTTP 內網"| local
    ai -->|"file I/O"| raw
    ai -->|"file I/O"| san
```

| 屬性 | 值 |
| :--- | :--- |
| Deployment 模式 | Docker Compose（初期） |
| 高可用 | 無（雛形期不做；單點風險已接受） |
| Backup | 待確認 |
| 監控 | 待確認（見 §6.1） |
| 資料庫位置 | 託管 Supabase，資料所在地與合約待確認（ADR-005）。若不被接受，退回自管 PostgreSQL |

#### 5.1.2 目標環境

對應 §1.1.5。第二階段新增研究 Worker 群與 pgvector；若 ADR-001 重評觸發（團隊、負載或部署需求改變），再沿資料契約邊界拆服務。目標環境的規格與擴充策略**待確認**，不在雛形期定案。

#### 5.1.3 環境策略

| 環境 | Deployment | 用途 |
| :--- | :--- | :--- |
| Dev | Docker Compose，使用假資料與可外送測試資料 | 開發與單元測試 |
| Staging | 待確認 | 以 PoC 規模試測 NFR-03 |
| Production | 待確認（取決於客戶核准的地端環境） | 真案 |

### 5.2 CI/CD

來源未載明，**待確認**。雛形期建議最小集合（假設）：Build（容器映像）→ Test（Pydantic 契約測試與 BDD 場景）→ Deploy（Compose）。

### 5.3 成本估算

不編造數字。待客戶確認地端 GPU 預算與模型用量後補（NFR-03 要求記錄地端與外部路徑用量，作為估算依據）。

---

## 第 6 部分：跨領域考量

### 6.1 可觀測性

| 維度 | 工具 | 狀態 |
| :--- | :--- | :--- |
| 日誌 | 待確認 | 要求：處理紀錄不得含受限制內容（NFR-01） |
| 指標 | 模型用量、任務逾時、失敗原因 | 待確認工具；NFR-03 要求顯示狀態與逾時原因 |
| 追蹤 | `run_id` 貫穿 API、佇列與 Worker | 設計意圖；工具待確認 |
| 告警 | 待確認 | 雛形期不做 |

### 6.2 安全性

| 面向 | 設計 | 依據 |
| :--- | :--- | :--- |
| 專案與租戶隔離 | Supabase RLS；後端高權限角色另做授權檢查（RLS 不是唯一防線） | ADR-005、NFR-01 |
| 模型資料邊界 | 應用程式不得直連模型供應商，一律經模型閘道；標籤決定路徑 | ADR-003 |
| 原型操作 | 容器沙箱、專案核可網域白名單，其他一律拒絕並記錄；任務結束即銷毀 | ADR-007 |
| 影音 | 原始影音留受控環境，審核後衍生物才進共用儲存 | ADR-008 |
| 機密管理、威脅模型 | 待確認；雛形期只要求不入版控 | 無 |

### 6.3 NFR 實現對照

見 §2.2。

---

## 第 7 部分：風險與演進

### 7.1 風險登記

| 風險 | 可能性 | 影響 | 緩解策略 |
| :--- | :--- | :--- | :--- |
| 地端 GPU 或客戶核准環境不足，支撐不了 Whisper＋pyannote 與地端模型 | 待確認 | 高 | 先以小樣本 PoC 驗證；地端失敗時退回人工研判（PRD D-002） |
| CKIP 對繁中訪談語料效果不如預期 | 待確認 | 中 | 人工遮蔽審核為必經閘門，不依賴自動結果 |
| LangGraph 重跑節點造成重複寫入或重複計費 | 中 | 高 | 冪等鍵與副作用置於 `interrupt()` 之後（ADR-002） |
| 資料契約未定案即開工，欄位後期大改 | 中 | 高 | 先完成 ADR-004 待確認項，再進 Sprint 1 |
| Supabase 資料所在地不被客戶接受 | 待確認 | 中 | 退回自管 PostgreSQL（ADR-005 選項） |
| 原型沙箱隔離強度不足（雛形期僅最小隔離） | 低 | 中 | 進 production 路徑前升級（ADR-007 重評觸發） |
| 範圍過大：同時做 0→1 與 1→100 | 高 | 高 | 0→1 MVP 只做精簡版（§3.5），完整 Agent Graph 後續 |
| 第三方元件未驗證（Open Design、diagram-design）、MiroFish AGPL | 中 | 低 | 不納入 MVP |
| 所有 ADR 仍為「提議中」，尚無人簽核 | 高 | 中 | 先約簽核會議，逐條確認「待確認」項 |

### 7.2 演進路線

| Phase | 範圍與目標 |
| :--- | :--- |
| Phase 1（MVP） | M04–M09 主體 + 0→1 精簡入口（本輪 demo 只取約 14 個切片，影音與 CLIP 延後）。來源建議 Sprint：S1 核心資料與專案管理；S2 AI 原型內測；S3 真人測試（錄影、轉錄、去識別化、AI 與真人比較）；S4 改版與交付閉環 |
| Phase 2 | M01–M03 市場蒐集、痛點分析、角色與競品；0→1 Graph V0、V1；pgvector |
| Phase 3 | 0→1 Graph V2、V3（驗證閘門完整規則、自動產出產品決策包）；平台串接外部工具；自動生成可操作原型 |

### 7.3 重評觸發

- 地端環境無法支撐 ADR-003／ADR-008 假設。
- 任務量與逾時超出 Celery 設定可承受範圍（ADR-006）。
- 團隊或部署單位增加，需要獨立擴縮模組（ADR-001）。
- 客戶要求稽核級追溯（升級至 Pilot／企業級路線，不在 POC 內）。

---

## 第 8 部分：模組詳細設計

詳見 `07_module_specification_and_tests.md`（尚未建立）。

---

## 第 9 部分：範圍擴大後的 demo 架構（2026-12-21，**已收斂**）

> 依據：PRD v0.11（D-005 範圍擴大、D-006 雲端路由）、[SRS 索引](./18_srs/README.md) v0.3 的 22 個模組、[ADR-002](./04_adr/ADR-002-langgraph-workflow-orchestration.md)／[ADR-006](./04_adr/ADR-006-async-task-queue.md)（已接受）、[ADR-009](./04_adr/ADR-009-demo-tech-stack.md) §6～7、[ADR-010](./04_adr/ADR-010-ai-guide-assistant.md) §6、[ADR-011](./04_adr/ADR-011-external-community-data-acquisition.md)～[ADR-015](./04_adr/ADR-015-synthetic-persona-and-debate-contract.md)、[ADR-004](./04_adr/ADR-004-data-contract-and-evidence-lineage.md) 附錄 A.12（第 19、20 點）。**本部分與第 1～8 部分衝突時，以本部分為準**；第 1～8 部分的 M01～M10 切法與「demo 延後 LangGraph／Celery／影音」等敘述保留為歷史。
>
> 語域：L2／L3。程式尚未依本部分實作（文件規劃期）。

### 9.1 模組邊界（已收斂）

22 個模組＝SRS 的 22 份；程式目錄一模組一個（`backend/src/insightdock/modules/<代號小寫>/`，CORE 為 `core/`），見 [08](./08_project_structure_guide.md)。**物件歸屬**＝唯一能寫該物件的模組（ADR-004「擁有模組」）；其他模組只能讀或經擁有模組的 service 寫。

| 代號 | 擁有的物件（寫入者） | 長流程（LangGraph 圖） | 主要 TaskType | 上游（可呼叫其 service） |
| :--- | :--- | :--- | :--- | :--- |
| CORE | Project、ProjectMember、Round、Decision（含 `research_adoption`、`options_considered`）、Run、ModelCallRecord、RetractionRecord、AuditRecord、ExportRecord、**AccessLink**（`core/links`）、**Notification** | 執行層（`core/orchestration`），不定義業務圖 | — | 無 |
| PLAN | TestPlan、PrototypeVersion（人工提供者）、**ObservationTable** | — | — | — |
| KICK | KickoffSetup（含 `ai_inferred_fields`） | — | — | — |
| TRIA | Evidence（人工）、Issue、Judgment、**TestSession** | — | — | PLAN |
| PREC | PrecheckReport、Issue（AI 觀察經 TRIA 契約） | 預檢 | `precheck` | PLAN |
| DIRC | EvidenceStance；方向決策經 CORE | — | `direction_classify` | KICK、TRIA |
| REDS | RedesignDraft、RedesignProposal | — | — | TRIA |
| ONPR | DataRoutingAssignment；地端分析的 Evidence | 地端分析 | `onprem_analysis` | TRIA |
| CMPR | Comparison（擴充指標由 TestSession 計算） | — | — | REDS、TRIA |
| CLIP | **MediaAsset、Transcript、RedactionReview、Clip** | 轉錄與遮蔽、片段 | `media_transcribe`、`redaction_suggest`、`suggest_clip`、`clip_render` | TRIA |
| DLVR | Deliverable、RequirementItem | 產生交付 | `generate_deliverables` | CMPR、DIRC、CLIP |
| HNDF | HandoffRecord、OutcomeRecord；下一輪 Round 經 CORE | — | — | DIRC、PLAN、DLVR |
| GUIDE | GuideMessage、EditProposal | —（同步） | — | 唯讀全部；寫入只經 KICK、PLAN、DLVR、SURV、CNPT 的套用方法 |
| INTK | **ProjectDraft、SourceMaterial**（drafting 專案） | 反問補齊 | `intake_organize`、`material_analyze`、`clarify` | KICK、PLAN |
| PAIN | **PainPointCluster、PainSelection**；`public_post` Evidence 經來源匯入器 | — | `pain_cluster` | KICK、INTK |
| PERS | SyntheticPersona（`purpose`=debate）、DebateSession、**PersonaSpotCheck**、Hypothesis | 辯論（每輪 human_input） | `persona_generate`、`debate_round`、`debate_converge` | PAIN |
| SURV | **GapAnalysis**、Survey、**OpenAnswerCluster**；`survey_response` Evidence | 問卷草擬（human_input） | `gap_analyze`、`survey_draft`、`survey_cluster` | KICK、PAIN、PERS |
| CNPT | ConceptBook | 產生概念書 | `concept_generate` | KICK、PAIN、PERS、SURV、TRIA（皆可略過） |
| PROT | PrototypeVersion（`origin`=ai_draft） | 提案→選定→產生 | `prototype_proposals`、`generate_prototype` | CNPT |
| SYNT | SyntheticPersona（`purpose`=usability_test，帶 `test_plan_ref`）、SyntheticTestRun | AI 內測 | `persona_generate`、`synthetic_test` | PLAN、TRIA、PREC |
| INTV | **LiveSession、InterviewGuide**（0→1、1→100 共用） | —（即時，不走圖與佇列） | — | PLAN、SYNT、ONPR |
| RPRT | **ReportNarrative** | 報告說明 | `report_narrative` | PLAN、TRIA、CLIP、INTV、SYNT |

收斂時定的邊界規則：

1. **GUIDE 是最下游**：任何模組都不 import guide。INTK 首頁「最近專案的階段」改由 GUIDE 的端點提供，前端直接呼叫，INTK 不讀 GUIDE（SRS 的「讀 GUIDE 階段推算」以此解讀）。GUIDE 提供**批次端點** `GET /api/v1/guide/stages?project_ids=…`（一次最多 50 個；只回呼叫者是成員的專案，其餘略過不報錯），首頁一次呼叫取得全部階段。
2. **`persona_generate` 兩個模組共用任務種類，不共用程式**：PERS 與 SYNT 各自建立自己用途的 SyntheticPersona（`purpose` 不同），校準規則同一份（A.12 第 20.4 點，放 `core/contracts`）。
3. **Decision 只由 CORE 寫**：各模組呼叫 `record_decision`；二次確認（9.4）也在 CORE。
4. **AccessLink 只在 CORE**：SURV（填答）、PROT／PLAN（原型受測）、DLVR（唯讀分享）只呼叫 `core.links`。
5. **ASR 只經 `platform/asr/`**，由進入點注入給 INTV（串流）與 CLIP（批次）。

### 9.2 容器（demo）

```mermaid
flowchart LR
  user[研究員／PM 瀏覽器] -->|HTTP/WS| api
  ext[系統外的人<br/>免註冊連結] -->|/l/:token| web
  user --> web[web<br/>React]
  web --> api[api<br/>FastAPI＋WebSocket]
  web -.iframe sandbox.-> proto[prototype<br/>原型靜態服務]
  api --> db[(db<br/>PostgreSQL<br/>契約＋Run＋checkpoint)]
  api --> redis[(redis<br/>AOF)]
  redis --> wg[worker-gpu<br/>local_gpu ×1]
  redis --> wc[worker-cloud<br/>cloud ×4]
  beat[beat<br/>心跳掃描] --> db
  beat --> redis
  wg --> db
  wc --> db
  api -->|內部網路| asr[asr<br/>地端 ASR<br/>對外 0]
  wg -->|內部網路| asr
  wg --> ollama[Ollama 主機<br/>8B 地端]
  api --> ollama
  wc -->|exportable 才可| claude[Anthropic Claude]
  api -->|exportable 才可| claude
```

服務、埠、volume、環境變數見 [14 §1、§4](./14_deployment_and_operations.md)。地端 ASR 與 8B 共用一張 16GB 卡：ASR 常駐並預留固定 VRAM，`local_gpu` 的同時數量在扣掉預留後計算；即時訪談進行中 `local_gpu` 不開始新任務（ADR-013）。

### 9.3 流程編排、佇列、心跳與通知

```mermaid
sequenceDiagram
  participant U as 使用者
  participant A as api
  participant R as redis
  participant W as worker（gpu／cloud）
  participant G as core.orchestration（LangGraph）
  participant D as db
  U->>A: 開始（Idempotency-Key）
  A->>D: 任務層冪等鍵查重；建立 Run（queue 依路由）
  A->>R: 排入 run_task(run_id)
  R->>W: 取出（acks_late）
  loop 每 15 秒
    W->>D: Run.heartbeat_at
  end
  W->>G: 推進圖（thread_id=run_id）
  G->>D: checkpoint；節點產出寫版本化物件（call_key 去重）
  G-->>W: interrupt（awaiting_kind）或結束
  W->>D: Run 狀態（AWAITING_HUMAN／DONE／ERROR…）
  alt ERROR／PARTIAL／BLOCKED_BUDGET
    W->>D: Notification（發起人＋專案成員）
  end
  U->>A: 恢復（decision_gate：decision_ref／human_input：resume_payload）
  A->>R: 排入 resume
  Note over A,D: beat：連續 3 次沒心跳 → 重排（attempt+1，上限 3）→ 超過改 ERROR stalled 並通知
```

- 佇列依**路由**切（ADR-006 §6.1）：機敏或未知 → `local_gpu`；可外送 → `cloud`；`media_transcribe` 固定 `local_gpu`。
- 不讓任務遺失：Redis AOF＋以資料庫 `Run` 為準的掃描補排（ADR-006 §6.4）；四層冪等鍵擋重複（§6.5）。
- 通知中心：平台內（頁首鈴鐺＋清單），不做 Email／Slack；內容只有 run 種類、錯誤碼與連結。

### 9.4 CORE 共用能力（範圍擴大新增）

| 能力 | 規則 | 權威 |
| :--- | :--- | :--- |
| drafting 專案 | 對話建案第一則訊息即建立 `Project`（`status`=drafting）；只有建立者看得到；`GET /projects` 預設排除，`?include=drafting` 只回本人的 | A.12 第 19.3、20.6 點 |
| 二次確認 | 決策級端點必帶 `confirmation{acknowledged, shown_evidence_refs, unverified_count}`；缺 → 422 `confirmation_required`；伺服端重算不符 → 409 `confirmation_mismatch`；含 1→100 既有端點；INTK 的 confirm／finish 不屬決策級 | A.12 第 19.6 點 |
| 改用地端重試 | `POST /api/v1/runs/{run_id}/retry-onprem`，只限 `cloud_model_unavailable`；新 Run 帶 `route_override`=onprem、`retry_of`；任務層鍵含兩者 | A.12 第 19.7、20.6 點；ADR-009 §7 |
| 恢復 | `awaiting_kind`：`decision_gate`（`decision_ref`＋舊版檢查）／`human_input`（`resume_payload`＋`expected_prev_version`，不產生 Decision） | A.12 第 19.7 點 |
| 外部權杖頁 | `core/links`：權杖綁一個用途×一個標的版本，可到期、可撤銷；分享連結遇未遮蔽片段自動暫停、遮蔽確認後自動恢復 | ADR-014；A.12 第 3、20.3 點 |
| 決策紀錄 | 清單只列 `Decision`（direction、approval、adoption、deliverable_review、research_adoption）；PainSelection、Hypothesis、PersonaSpotCheck 等人工紀錄不列入，從血緣回查 | 本部分 9.7 |
| 錯誤碼 | 見 9.6 | A.12 第 20.8 點 |

### 9.5 模型路由、即時通道與原型服務

```mermaid
flowchart TB
  req[呼叫請求<br/>輸入物件＋使用者輸入] --> gw{core/model_gateway<br/>組 prompt 後取最嚴分級 R2}
  gw -->|exportable| cloud[Claude 雲端]
  gw -->|sensitive／unknown／缺標籤| local[Ollama 地端]
  cloud -->|失敗| err1[ERROR cloud_model_unavailable<br/>人可按「改用地端重試」]
  local -->|失敗| err2[ERROR local_model_unavailable<br/>不改走雲端]
  gw --> rec[ModelCallRecord<br/>route、model、call_key]
```

- AI 產出的分級沿用來源最嚴一級（R3）；AI 管家的使用者輸入取專案的面板輸入分級（預設 sensitive）。
- **即時通道**（INTV）：瀏覽器 → api `WS /api/v1/sessions/{id}/live` → `asr`（內部網路）→ 遮蔽 → 主訪者（預設遮蔽版，「看原文」留紀錄）與旁聽者（只有遮蔽版）。不走佇列、中斷不續跑。
- **原型靜態服務**（PROT）：產生的 HTML 先過 H1～H5 靜態檢查，存為靜態檔組；由 `prototype` 獨立來源提供，平台以 `iframe sandbox="allow-scripts"`（無 `allow-same-origin`）嵌入，CSP 禁止對外連線（ADR-012）。

### 9.6 CORE 錯誤碼（新增，統一列表）

| 碼 | HTTP | 何時 | 來源 |
| :--- | :--- | :--- | :--- |
| `confirmation_required` | 422 | 決策級端點缺 `confirmation` 或未確認 | A.12 第 19.6 點 |
| `confirmation_mismatch` | 409 | 確認時顯示的依據或未驗證數與伺服端重算不符 | 同上 |
| `concept_book_missing` | 422 | 產生原型時沒有可用的概念書版本 | PROT |
| `prototype_not_testable` | 422 | AI 內測的原型缺畫面或可點處標註 | A.12 第 20.5 點 |
| `prototype_not_confirmed` | 422 | 建立測試計畫或送去測試時，AI 草稿原型未登錄 | A.12 第 20.6 點 |
| `redaction_pending` | 409 | 遮蔽審核尚有未處理項，卻要送分析或核可片段 | CLIP、ADR-008 |
| `approval_required` | 409 | 需要的核可 Decision 不存在（例：未核可的片段要匯出） | CLIP、DLVR |
| `cloud_model_unavailable`、`stalled` | （Run.error_code） | 雲端失敗；心跳停住超過重排上限 | A.12 第 10、14 點 |
| `immutable_object` | 409 | 對寫入後固定的物件（Decision、Judgment、EditProposal 等 `allow_new_version`=false）送修改 | 工程開發2；收入（T101b） |

不另立的碼（T101b）：
- `deliverable_not_approved`：**不收**，改用 `approval_required`（409），`details.target_kind`=deliverable。理由：意思相同（缺核可），一種情況一個碼，前端只要處理一次。
- `model_layer_unavailable`：**不是錯誤碼**。遮蔽建議模型層失敗時 Run 以 `PARTIAL` 結束（只有規則層建議），寫進 `partial_reasons`（值 `model_layer_unavailable`），不改 `error_code`、不自動放行（ADR-008）。

### 9.7 本輪收斂的小題

| 題目 | 決定 | 理由 |
| :--- | :--- | :--- |
| `SyntheticPersona.test_plan_ref` | **列為正式欄位**：`purpose`=usability_test 時必填（F09 依測試計畫的目標族群建立） | 沒有它無法回查人設是為哪份計畫建的；debate 用途不填 |
| CMPR 兩輪「同一個問題」 | 研究員在第二輪標卡住時**選用同一個 `Issue`**（Issue 跨輪沿用、以版本累加）；若事後發現兩個 Issue 其實相同，由人寫 `Issue.same_as_ref`（新版本，人工欄位）把後者指向前者，對照時視為同一題；不合併、不刪除 | 不改寫歷史紀錄，對照可回查 |
| HNDF「下一輪」（D14） | **同一個 1→100 專案新增 `Round`**，`Round` 加系統欄位 `previous_round_ref`、`trigger_ref`（指向觸發的 OutcomeRecord，走 `computed`）；測試條件由人另存新版 TestPlan 帶入，**不複製**前一輪帶入項。FR-HNDF-02、03 的帶入規則只用於 0→1→1→100 交接 | 輪次內的帶入已由 TestPlan 版本表達，另立帶入清單是重複 |
| 沒有前一輪就開下一輪（D18） | **不回 409**：沒有前一輪時建立第 1 輪，`previous_round_ref` 為空、`trigger_ref` 照填 | 既有產品首次上線成效可能發生在平台尚未記輪次時（HNDF-2 開案）；擋下沒有保護到任何規則 |
| 決策紀錄清單是否含人工紀錄（CORE-8） | **只列 `Decision`** | 決策卡有統一的結果詞與凍結選項；PainSelection 等沒有結果詞，硬塞會混淆；可從決策的依據與血緣回查 |
| 方向決策「推進」之前能否「送去測試」 | **已決（使用者 2026-12-22）**：第 9 頁按「送去測試」時，若尚無「推進」，先跳方向決策確認框（證據、理由，規則同 DIRC），確認後**同時**記錄推進並交接送測；已推進過就直接送測。寫入規則見下方「送去測試的合併寫入」 | 使用者定案 |

**送去測試的合併寫入（T101c）**

- **端點**：一支 `POST …/send-to-test`（PROT 頁呼叫，後端由 HNDF 執行），請求帶 `Idempotency-Key`、`prototype_version_ref`、`confirmation`；尚未推進時另帶 `direction{evidence_ids, reason}`。
- **判斷**：伺服端取本專案最新一筆 `Decision(direction)`。是 proceed → 忽略 `direction`，直接交接。不是（或沒有）→ 必須帶 `direction`，否則 409 `direction_not_approved`（前端據此跳確認框）；`direction` 照 DIRC 規則檢查（至少 1 筆可用真人證據、理由必填），不符回 422。
- **順序**：同一個資料庫交易內，**先寫 `Decision(decision_type=direction, outcome=proceed)`**（`created_by`＝按的人、`options_considered` 照常帶入），**再做 HNDF 交接**（建立 1→100 專案與 HandoffRecord，`source_decision_ref` 指向剛寫的決策）。
- **失敗**：任一步失敗整筆回滾，推進與交接都不留；回應錯誤，人可重送。不會出現「推進了但沒交接」或「交接了但沒推進」。模型呼叫不在這個交易內（兩步都是資料寫入）。
- **重送不重複推進**：
  1. 同一個 `Idempotency-Key` 重送 → 建立層冪等直接回傳第一次的結果（決策與新專案），不再寫。
  2. 換了鍵重送（例如重新整理後再按）→ 這時最新方向決策已是 proceed，走「直接送測」分支，不會再寫第二筆推進；是否再開一個 1→100 專案依 A.11 P1（同一決策可否開多個專案）處理，預覽畫面列出已由此決策開過的專案。
  3. 兩個人同時按 → 寫入層的預期前版檢查讓第二筆失敗（409 `stale_version`），重送後走分支 2。
- **二次確認**：一個確認框涵蓋兩件事，走 CORE `confirmation`（A.12 第 19.6 點）：`shown_evidence_refs`＝方向決策的證據（已推進時為原決策的證據）、`unverified_count` 照常重算；不符回 409 `confirmation_mismatch`。

---

## 變更紀錄

| 版本 | 日期 | 變更 |
| :--- | :--- | :--- |
| v0.x（T101） | 2026-12-21 | 架構師：新增第 9 部分：範圍擴大後 22 個模組邊界（已收斂）、容器、編排與佇列、CORE 共用能力、路由與即時通道、錯誤碼、小題決定 |
| v0.1 | 2026-12-17 | 初版：依 PRD v0.4、ADR-001–008、prodcut_thinking §5–6 與 remand.md 撰寫 |

---

## 附錄：蘇格拉底檢核（送審前自問，不代填）

- 「機敏不外送」與「AI 預檢品質」若衝突，誰優先？（目前設計偏向前者，需 PM 與資料負責人確認。）
- 若地端模型不可用，系統最小價值是什麼？（PRD 說改人工研判，人工流程是否真的走得通？）
- 哪些假設被推翻會讓設計重構？（地端能力、Supabase 可用性、資料契約欄位。）
- Aggregate 的唯一交易邊界是 Project 嗎？Issue 跨 Run 引用證據時，一致性由誰保證？
- 撤回證據與「寫入即不可變」如何並存？

## 附錄：跨文件一致性

| 異動類型 | 應同步更新 |
| :--- | :--- |
| 變更 ADR 決定 | 本文 §1.4、對應章節與 [ADR 索引](./04_adr/README.md) |
| 新增或變更 US／NFR | [PRD](./02_project_brief_and_prd.md)、本文 §2、[BDD 指南](./03_behavior_driven_development_guide.md) |
| 新增 Container 或模組 | 本文 §1.1.2、§1.1.4–1.1.6、§5.1 |
| API 端點異動 | 本文 §4.4 與 `06_api_design_specification` |
