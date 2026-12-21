# ADR 索引

> 所有 ADR 目前皆為「提議中（Proposed）」，日期 2026-12-17，決策者待確認。尚未經團隊簽核，每份檔內的「待確認」項確認後才轉「已接受」。
>
> 設計落地見 [05 架構與設計文件](../05_architecture_and_design_document.md)。
>
> 2026-12-19 起，ADR-003、004、005、008 各增一節「Demo 範圍決定」，記錄期末展示 demo 採用的內容與仍待確認項；狀態仍為提議中。來源：[srs-open-decisions](../archive/srs-open-decisions.md)。

| 編號 | 標題 | 狀態 | 一句決策 |
| :--- | :--- | :--- | :--- |
| [ADR-001](./ADR-001-modular-monolith-vs-microservices.md) | 模組化單體 + 獨立 Worker，而非微服務 | 提議中 | 九個模組先當邏輯模組，以 FastAPI 單體加獨立 Celery Worker 部署，不拆微服務。 |
| [ADR-002](./ADR-002-langgraph-workflow-orchestration.md) | LangGraph 工作流與人工審核狀態 | 提議中 | LangGraph 持有流程與人工審核狀態，Celery 只執行耗時任務；有副作用節點須冪等。 |
| [ADR-003](./ADR-003-model-routing-and-data-boundary.md) | LiteLLM 模型路由與地端／外部資料邊界 | 提議中 | 經 LiteLLM 閘道依資料標籤路由，機敏與未知資料只走地端，應用程式不得直連模型供應商。Demo 範圍（2026-12-19）：三級分級、未知視同機敏，失敗一律不自動改走外部，本機小模型視為地端。 |
| [ADR-004](./ADR-004-data-contract-and-evidence-lineage.md) | Pydantic 資料契約與證據血緣 | **已接受（demo 版**，使用者 2026-12-21；真案前再審） | 模組間以 Pydantic schema + ID 引用傳遞，寫入即不可變、改動產生新版本，正式需求必附證據與決策紀錄。Demo 範圍：撤回採新增狀態版本（原紀錄不動），冪等鍵不動，欄位清單仍待核定。 |
| [ADR-005](./ADR-005-database-and-storage.md) | 資料庫與物件儲存（Supabase 有條件採用） | 提議中 | 以 Supabase 提供 Auth、PostgreSQL、RLS，原始影音放受控儲存，pgvector 延後。Demo 範圍：沿用 Supabase；機敏截圖與 DOM 存受控儲存、資料庫只存參照。 |
| [ADR-006](./ADR-006-async-task-queue.md) | 非同步任務佇列 | 提議中 | 採 Redis + Celery，重複送出靠冪等鍵而非佇列本身保證，地端任務失敗不自動改走外部（「可外送」資料可否改走外部待確認，確認前一律不自動；demo 範圍已答：一律不自動）。 |
| [ADR-007](./ADR-007-prototype-sandbox-and-ai-operation.md) | 原型操作沙箱與 Playwright 執行隔離 | 提議中 | Playwright 在容器沙箱執行，僅允許專案核可的網域，任務結束即銷毀。 |
| [ADR-008](./ADR-008-privacy-pipeline-and-media-processing.md) | 訪談影音與去識別化管線 | 提議中 | 原始影音在受控地端以 Whisper、pyannote、Presidio＋CKIP、FFmpeg 處理，經人工遮蔽審核的衍生物才進共用儲存。Demo 範圍：影音管線本輪延後，首版只匯入文字逐字稿。 |
| [ADR-009](./ADR-009-demo-tech-stack.md) | Demo 技術棧（期末展示範圍） | **已接受**（使用者 2026-12-21） | React+TS／FastAPI 模組化單體／本機 PostgreSQL；LangGraph、Celery、Supabase、沙箱容器在 demo 延後，換同介面輕量替代，行為規則不簡化。 |
| [ADR-010](./ADR-010-ai-guide-assistant.md) | AI 管家（對話面板）與階段軌 | **已接受**（使用者 2026-12-21） | AI 只產生建議（EditProposal），人按套用後由擁有模組寫新版本；判定、核可、決策不經 AI；階段與下一步由規則推算、不靠模型；經 core 閘道只走地端，地端不可用不外送。 |

## 依賴關係

ADR-001（整體形態）是前提；ADR-002、ADR-006 分管流程狀態與任務執行；ADR-003、ADR-008 共同守住資料邊界；ADR-004、ADR-005 決定資料如何定義與存放；ADR-007 隔離原型操作。

## 維護

- 新增 ADR：沿用下一個編號，並在本表加一列。
- 改變決定：新增一份取代舊檔的 ADR，不直接改寫歷史；舊檔標「已取代」並更新本表。
