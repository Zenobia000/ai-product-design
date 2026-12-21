# InsightDock — Backend Integration Work Log

> 更新日期：2026-12-21  
> 負責方向：Backend / Agent #0 Orchestrator  
> 個人版本：2.0（Alpha）｜小組目前開發階段：Beta 1.0（依目前討論稱呼）  
> 狀態：等待架構協調與整合確認

## 1. 工作背景

個人 InsightDock 2.0 已完成階段性後端開發與測試。小組近期改採新的模組化後端架構，現階段應以共同契約為準，評估既有功能的移植方式，而非直接覆蓋新版後端。

本文件為個人工作紀錄與整合提案，並非小組正式核准的 ADR 或派工決議。

## 2. 三方專案比較

| 項目 | 個人 2.0 | 小組共編 | Luke — Idea → POC |
|---|---|---|---|
| 核心方向 | 訪談研究、Agent 調度 | 研究證據、決策與版本管理 | 想法轉可操作原型 |
| 後端 | FastAPI | FastAPI 模組化單體 + Worker | FastAPI |
| 調度 | LangGraph，假 Agent 為主 | CORE RunService | LangGraph + SQLite checkpoint |
| 儲存 | 記憶體；規劃 Supabase | PostgreSQL／記憶體 | SQLite |
| 模型 | 抽象介面；目前 fake | ModelGateway／LiteLLM | LiteLLM／Gemini |
| 測試 | 文件記載 143 個案例 | Unit、Contract、Integration、BDD | pytest、Playwright、真實模型批次 |
| 主要限制 | 正式模型與持久化尚待串接 | 功能分支仍在整合 | 真實模型驗收仍有失敗 |

- [個人 InsightDock](https://github.com/royee0503/AIPE05-Group4-InsightDock)
- [小組共同倉庫](https://github.com/Zenobia000/ai-product-design)
- [Luke Final-Project](https://github.com/Luke19990919/Final-Project)
- [Luke 真實批次測試紀錄](https://github.com/Luke19990919/Final-Project/blob/main/docs/真實批次測試紀錄.md)

Luke 第一批真實模型測試共 6 案，2 案 delivered、4 案 failed；其中僅 1 案記載驗收全部通過。可參考其持久化、回溯及自動驗收設計，但不直接搬用程式。

## 3. 個人 2.0 已有成果

- [x] Agent #0 調度架構：0→1、1→100、成果交付。
- [x] 任務拆解、派工、人工把關、重試、預算及資料分級規則。
- [x] 訪談處理 Pipeline：轉錄、語者分離、遮蔽、分析的程式介面。
- [x] 研究報告草稿、核准、撤回保護及引用 ID 檢查。
- [x] FastAPI API、OpenAPI 契約及測試案例。
- [x] Open Design client 與錯誤處理測試。
- [ ] 正式下屬 Agent 與真實 LLM 串接。
- [ ] 持久化儲存與正式環境驗證。

測試文件記載 143 個案例，預期 141 passed、2 skipped；本次比較未重新執行。轉錄、語者分離及模型相關測試使用替身，不代表真實模型品質已驗證。

## 4. 小組新版整合介面

目前參考 `feat/integrate-core3-kick-computed`，不代表該分支已被核准為最終整合基準。

| 個人功能 | 新版介面 | 整合原則 |
|---|---|---|
| Agent 派工與狀態 | `RunService` | 統一任務生命週期 |
| 模型與預算 | `ModelGateway.complete()` | 唯一模型呼叫入口 |
| 真人核准 | `DecisionService`、`RunService.resume_run()` | 統一決策與恢復流程 |
| 研究證據 | `TriaService` | 依契約轉換、登錄及連結 |
| 研究啟動 | `KickService` | 對齊專案與啟動設定 |
| 資料格式 | `core/contracts/` | 使用 Envelope、Ref 等正式契約 |
| 資料保存 | `ObjectService` | 不繞過服務層直接操作 Repository |
| 權限 | `AccessService` | 共用專案隔離與授權 |

已確認存在的方法包括 `RunService.create_run/get_run/resume_run/execute_next`、`DecisionService.record_decision/approval_state`、`TriaService.register_evidence/link_evidence/judge`。完整參數、權限及資料欄位仍需核對。

### 建議功能對照（待核准）

| 2.0 檔案 | 候選整合位置 | 處置 |
|---|---|---|
| `workflows/discovery.py`、`planner.py` | KICK／PLAN／DIRC | 保留研究規則，避免重複調度 |
| `workflows/testing.py` | PLAN／PREC／TRIA／REDS／CMPR | 依業務模組拆分 |
| `workflows/delivery.py` | DLVR／HNDF | 協調交付契約 |
| `approval.py` | CORE Decisions | 改接共用決策 |
| `dispatcher.py`、`state.py` | CORE Runs／Worker | 避免兩套狀態機 |
| `router.py`、`model_selector.py`、`budget.py` | CORE ModelGateway | 保留安全規則與測試，避免重複模型入口 |
| `pipeline/redact.py` | ONPR | 優先評估 |
| `pipeline/analyze.py` | ONPR／TRIA | 優先評估；需證據轉換層 |
| `pipeline/transcribe.py`、`diarize.py` | 後續媒體流程 | 延後 |
| `agent_3_report_generator.py` | DLVR | 與負責人協調 |
| `open_design_client.py` | 外部原型服務 | 待確認需求 |
| `tests/` | 新版對應測試目錄 | 改寫契約及回歸測試 |

## 5. 目前待討論事項（P0）

- [ ] 確認小組最新整合基準分支及合併時程。
- [ ] 確認 Agent #0 在 Demo 與正式版的責任邊界。
- [ ] 確認 TRIA、ONPR、DLVR 等模組負責人與可移植範圍。
- [ ] 確認個資遮蔽、引用檢查是否納入本輪 Demo。
- [ ] 確認 Evidence、Issue、Judgment 的資料映射及真人判定權限。
- [ ] 確認正式 LangGraph、媒體 Pipeline 的後續開發時程。
- [ ] 確認既有測試如何納入共同 CI，以及 PR 審查人員。

## 6. 接下來的工作清單

### P0 — 保全成果與介面協調

- [ ] 保留個人 2.0 原始碼及測試，視需要建立版本 Tag。
- [ ] 更新遠端分支資訊，不直接修改組員分支。
- [ ] 完成第 5 節討論，取得整合範圍共識。
- [ ] 建立獨立 `royee/integration-review` 分支（基準待確認）。

### P1 — 契約與最小整合驗證

- [ ] 比對 2.0 Pydantic schemas 與新版 `core/contracts/`。
- [ ] 建立逐字稿／研究發現至 Evidence、Issue 的欄位對照。
- [ ] 確認敏感資料只經允許的地端模型路由，不自動降級至雲端。
- [ ] 依核准範圍移植個資遮蔽與引用檢查。
- [ ] 使用合成資料與 fake model 建立最小整合測試。
- [ ] 驗證專案隔離、版本引用、核准、撤回及錯誤處理。
- [ ] 不將 AI 分析結果直接登錄為真人 Judgment。

### P2 — 測試與審查

- [ ] 將既有測試轉換為新版 unit／contract／integration／BDD 測試。
- [ ] 區分引用 ID 有效性與引用內容支持度；以人工標註合成案例評估。
- [ ] 執行新版既有測試與新增回歸測試，記錄實際結果。
- [ ] 執行 ruff、import-linter；確認模組相依規則。
- [ ] 檢查 diff，排除金鑰、個資、模型檔案及虛擬環境。
- [ ] 提出 Draft PR，附介面對照、測試結果與已知限制。
- [ ] 等待組員審查及核准，不自行合併 main。

### P3 — Demo 後再評估

依 12/21 架構規範，正式 LangGraph、Celery、地端 AI Worker、媒體處理流程延後；具體時程待小組確認。

- [ ] 完整 Agent #0 LangGraph 工作流程。
- [ ] 真實語音轉錄、語者分離及媒體 Pipeline。
- [ ] 正式持久化、背景任務與模型品質驗證。
- [ ] 參考 Luke 的 SQLite checkpoint、回溯及自動驗收經驗，評估適用性。

## 7. Git 操作原則

以下僅為預定操作，尚未執行。先確認工作目錄乾淨、origin 指向共同倉庫且基準分支已獲確認。

```bash
git status
git remote -v
git fetch origin --prune
# Replace CONFIRMED_BASE with the agreed branch name.
git switch -c royee/integration-review origin/CONFIRMED_BASE
```

完成審查用文件及核准的修改後：

```bash
git status
git diff
git add Work.md
# Stage only other reviewed integration files as needed.
git diff --cached
git commit -m "docs: record backend integration plan"
git push -u origin royee/integration-review
```

不使用 force push，不直接覆蓋 main，不整包複製舊後端，不提交 `.env`、`.venv`、真實訪談個資或金鑰。若分支已存在，先檢查並沿用，不重建覆蓋。

## 8. 整合完成條件

- 小組確認介面、責任及目標分支。
- 新功能遵守共同資料契約與模型入口。
- 不新增平行資料庫、API 主線或重複狀態機。
- 既有及新增測試結果有紀錄，未驗證項目清楚標示。
- Draft PR 經審查後，由小組決定是否合併。

## 9. 參考原始碼

- [小組架構規範](https://github.com/Zenobia000/ai-product-design/blob/feat/integrate-core3-kick-computed/docs/08_project_structure_guide.md)
- [CORE Runs](https://github.com/Zenobia000/ai-product-design/blob/feat/integrate-core3-kick-computed/backend/src/insightdock/core/runs.py)
- [Model Gateway](https://github.com/Zenobia000/ai-product-design/blob/feat/integrate-core3-kick-computed/backend/src/insightdock/core/model_gateway.py)
- [Decisions](https://github.com/Zenobia000/ai-product-design/blob/feat/integrate-core3-kick-computed/backend/src/insightdock/core/decisions.py)
- [TRIA Service](https://github.com/Zenobia000/ai-product-design/blob/feat/integrate-core3-kick-computed/backend/src/insightdock/modules/tria/service.py)
- [Evidence Contracts](https://github.com/Zenobia000/ai-product-design/blob/feat/integrate-core3-kick-computed/backend/src/insightdock/core/contracts/evidence.py)
- [個人 Agent #0](https://github.com/royee0503/AIPE05-Group4-InsightDock/tree/main/insightdock-backend/app/agents/agent_00_orchestrator)
- [個人測試說明](https://github.com/royee0503/AIPE05-Group4-InsightDock/blob/main/insightdock-backend/tests/README.md)
- [Luke Orchestrator](https://github.com/Luke19990919/Final-Project/blob/main/backend/app/orchestrator.py)

---

**目前結論：先協調介面，再移植功能。保留 2.0 成果，以小組共同核准的架構為整合主線。**

本紀錄根據目前對話與先前唯讀 GitHub 檢查整理，未重新執行三方程式或確認最新分支變動，未修改任何 GitHub 倉庫。
