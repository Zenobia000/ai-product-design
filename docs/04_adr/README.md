# ADR 索引

> ADR-002、ADR-004（demo 版）、ADR-006、ADR-009、ADR-010、ADR-016、ADR-017（只限 MVP）已接受；其餘皆為「提議中（Proposed）」，決策者待確認（ADR-001～008 日期 2026-12-17，ADR-011～015 日期 2026-12-21）。尚未經團隊簽核，每份檔內的「待確認」項確認後才轉「已接受」。
>
> 設計落地見 [05 架構與設計文件](../05_architecture_and_design_document.md)。
>
> 2026-12-19 起，ADR-003、004、005、008 各增一節「Demo 範圍決定」，記錄期末展示 demo 採用的內容與仍待確認項；狀態仍為提議中。來源：[srs-open-decisions](../archive/srs-open-decisions.md)。

| 編號 | 標題 | 狀態 | 一句決策 |
| :--- | :--- | :--- | :--- |
| [ADR-001](./ADR-001-modular-monolith-vs-microservices.md) | 模組化單體 + 獨立 Worker，而非微服務 | 提議中 | 九個模組先當邏輯模組，以 FastAPI 單體加獨立 Celery Worker 部署，不拆微服務。 |
| [ADR-002](./ADR-002-langgraph-workflow-orchestration.md) | LangGraph 工作流與人工審核狀態 | **已接受**（使用者 2026-12-21，D1） | LangGraph 持有流程與人工審核狀態，Celery 只執行耗時任務；有副作用節點須冪等。 2026-12-21：demo 也用 LangGraph，checkpoint 存同一 PostgreSQL 獨立 schema，中斷後接著跑（§6）。 |
| [ADR-003](./ADR-003-model-routing-and-data-boundary.md) | LiteLLM 模型路由與地端／外部資料邊界 | 提議中 | 經 LiteLLM 閘道依資料標籤路由，機敏與未知資料只走地端，應用程式不得直連模型供應商。Demo 範圍（2026-12-19）：三級分級、未知視同機敏，失敗一律不自動改走外部，本機小模型視為地端。Demo 更新（2026-12-21，D-006）：可外送走 Claude、機敏與未知走地端。 |
| [ADR-004](./ADR-004-data-contract-and-evidence-lineage.md) | Pydantic 資料契約與證據血緣 | **已接受（demo 版**，使用者 2026-12-21；真案前再審） | 模組間以 Pydantic schema + ID 引用傳遞，寫入即不可變、改動產生新版本，正式需求必附證據與決策紀錄。Demo 範圍：撤回採新增狀態版本（原紀錄不動），冪等鍵不動，欄位清單仍待核定。 |
| [ADR-005](./ADR-005-database-and-storage.md) | 資料庫與物件儲存（Supabase 有條件採用） | 提議中 | 以 Supabase 提供 Auth、PostgreSQL、RLS，原始影音放受控儲存，pgvector 延後。Demo 範圍：沿用 Supabase；機敏截圖與 DOM 存受控儲存、資料庫只存參照。 |
| [ADR-006](./ADR-006-async-task-queue.md) | 非同步任務佇列 | **已接受**（使用者 2026-12-21，D2） | 採 Redis + Celery，重複送出靠冪等鍵而非佇列本身保證，地端任務失敗不自動改走外部（「可外送」資料可否改走外部待確認，確認前一律不自動；demo 範圍已答：一律不自動）。 2026-12-21：demo 也用；心跳判斷卡住取代 300 秒、失敗以平台內通知發起人與專案成員、local_gpu／cloud 依資源分開限量、Redis AOF＋以資料庫為準補排（§6）。 |
| [ADR-007](./ADR-007-prototype-sandbox-and-ai-operation.md) | 原型操作沙箱與 Playwright 執行隔離 | 提議中 | Playwright 在容器沙箱執行，僅允許專案核可的網域，任務結束即銷毀。 |
| [ADR-008](./ADR-008-privacy-pipeline-and-media-processing.md) | 訪談影音與去識別化管線 | 提議中 | 原始影音在受控地端以 Whisper、pyannote、Presidio＋CKIP、FFmpeg 處理，經人工遮蔽審核的衍生物才進共用儲存。Demo 範圍：~~影音管線本輪延後~~ 2026-12-21（D-005）改為本輪實作，全程地端、遮蔽逐筆人工確認。 |
| [ADR-009](./ADR-009-demo-tech-stack.md) | Demo 技術棧（期末展示範圍） | **已接受**（使用者 2026-12-21） | React+TS／FastAPI 模組化單體／本機 PostgreSQL；Supabase、沙箱容器在 demo 延後（LangGraph、Celery 原也延後，§7 起 demo 採用），換同介面輕量替代，行為規則不簡化。§6（D-006，2026-12-21）：可外送資料經閘道走 Claude 雲端，機敏與未知只走地端。 §7（D1、D2）：編排與佇列不再簡化；雲端失敗可由人按「改用地端重試」。 |
| [ADR-010](./ADR-010-ai-guide-assistant.md) | AI 管家（對話面板）與階段軌 | **已接受**（使用者 2026-12-21） | AI 只產生建議（EditProposal），人按套用後由擁有模組寫新版本；判定、核可、決策不經 AI；階段與下一步由規則推算、不靠模型；經 core 閘道只走地端，地端不可用不外送。 第二輪（§6）：面板可放決策按鈕（二次確認、人記錄）；角色名研究／設計／開發大師（AI）；可提議修改加問卷與概念書；非機敏可走雲端。 |
| [ADR-011](./ADR-011-external-community-data-acquisition.md) | 外部社群與商店評價資料的取得 | 提議中 | Demo 用去識別化種子貼文經同一個來源匯入介面進來；貼文是證據、痛點群是 AI 推測；預設未知分級只走地端；正式取得方式待條款與個資確認。 |
| [ADR-012](./ADR-012-generated-prototype-storage-and-isolation.md) | 自動產生原型（HTML）的存放、分享與執行隔離 | 提議中 | 原型是版本化靜態檔，在獨立來源以無同源權限的沙箱 iframe 執行、禁止對外連線；分享走免註冊連結；AI 操作照 ADR-007。 |
| [ADR-013](./ADR-013-live-interview-copilot.md) | 真人主訪的即時 AI 副手 | 提議中 | 即時轉錄、遮蔽、建議全程地端；旁聽者與 AI 只讀遮蔽版；即時產物是草稿，結束後仍走 ADR-008 人工審核閘門。 |
| [ADR-014](./ADR-014-external-participants-and-tokenized-links.md) | 系統外的人與免註冊連結 | 提議中 | 問卷填答、原型受測、唯讀分享共用一種單一用途權杖連結：綁一個標的版本、可到期可撤銷、不產生帳號。 |
| [ADR-015](./ADR-015-synthetic-persona-and-debate-contract.md) | 合成人設、辯論與 AI 內測的資料契約 | 提議中 | AI 人設、辯論、AI 內測存為獨立物件，只能當線索被引用，型別上不能進決策或核可的證據欄；沒談攏的點由人勾選成待驗證假設。 |
| [ADR-016](./ADR-016-development-governance.md) | 開發治理：審查分級、Codex 定位、模型分派與工作追蹤 | **已接受**（使用者 2026-12-21／22） | 審查分 R0／R1／R2，碰 R2 路徑自動升級、R2 須使用者核准；Codex 校準漏抓 H1，R2 不能只靠它；跨模組與資安卡給成員、單一模組卡由子代理逐卡指定模型；GitHub issue 為進度單一來源。 |
| [ADR-017](./ADR-017-mvp-merge-architecture.md) | MVP 融合架構 | **已接受**（使用者 2026-12-25，只限 MVP） | 以 0→1 後端為底、AI 全在 Python、執行器只開瀏覽器且沒有金鑰、SQLite、全 Claude（不用 Opus）、內測專用預覽埠與啟動檢查；MVP 範圍內取代 ADR-009 的 PostgreSQL 與 Celery，正式版不受影響。 |

## 依賴關係

ADR-001（整體形態）是前提；ADR-002、ADR-006 分管流程狀態與任務執行；ADR-003、ADR-008 共同守住資料邊界；ADR-004、ADR-005 決定資料如何定義與存放；ADR-007 隔離原型操作。2026-12-21 範圍擴大（D-005）新增：ADR-011 外部資料取得、ADR-014 系統外的人（依 ADR-003、004）；ADR-012 產生原型（依 ADR-007）；ADR-013 即時副手（依 ADR-008）；ADR-015 合成物件（依 ADR-004）。

ADR-017 是 MVP 期間的融合架構（依 ADR-002、ADR-009），只在 MVP 範圍內取代其中的資料庫與佇列選擇。

## 維護

- 新增 ADR：沿用下一個編號，並在本表加一列。
- 改變決定：新增一份取代舊檔的 ADR，不直接改寫歷史；舊檔標「已取代」並更新本表。
