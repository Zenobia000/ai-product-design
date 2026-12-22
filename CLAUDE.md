# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 這個 repo 現在是什麼

InsightDock（AI 產品決策驗證平台）的規劃文件與 demo 程式碼：`backend/`（FastAPI＋PostgreSQL）、`frontend/`（React）、`evals/`（AI 輸出檢查與評估）。2026-12-21 起處於**文件規劃期**：等使用者說開始開發，才動程式碼。build、test 指令不在本檔展開，見 [docs/test-strategy.md](docs/test-strategy.md) 附錄與 [docs/14_deployment_and_operations.md](docs/14_deployment_and_operations.md)。`.venv*/` 為本機環境，未追蹤，不要提交。

產品一句話：協助團隊從 0→1 探索產品方向、在 1→100 以真人研究持續改版；每項需求都能回查證據。首版兩條路徑（0→1、1→100）都要能獨立走完。

同一個 repo 裡還有 Claude Code 開發配置（`.claude/`、`VibeCoding_Workflow_Templates/`），這是工具，不是產品。改它之前先讀 [.claude/CLAUDE.md](.claude/CLAUDE.md) 的維護契約。

## 文件地圖（`docs/`）

依序是**需求 → 行為 → 決策 → 架構**，下游引用上游編號：

| 檔案 | 角色 |
|---|---|
| `01_business_requirements.md` | BRD。`BR-01~08` 的權威來源 |
| `02_project_brief_and_prd.md` | PRD。`US-001~029`、`NFR-01~03`、待辦 `Q-*`／決策 `D-*` |
| `03_behavior_driven_development_guide.md` + `03_bdd/features/` | 指南是索引與標籤約定；29 個 `.feature` 各對應一則 US |
| `04_adr/` | 每個架構決策一個檔（ADR-001~016），`README.md` 是索引與狀態 |
| `05_architecture_and_design_document.md` | 架構設計，引用 ADR；圖用 mermaid |
| `06_api/` | 各模組 API 草案與 CORE 介面、NFR 量測紀錄 |
| `08_project_structure_guide.md` | 目錄結構與相依規則 |
| `12_frontend_architecture.md`、`17_frontend_information_architecture.md` | 前端架構；前端資訊架構與畫面清單 |
| `14_deployment_and_operations.md` | 部署與 demo 機器設定 |
| `16_wbs_development_plan.md` | 剩餘工作的 WBS（不含日期） |
| `18_srs/` | 各模組 SRS（切片、FR、狀態），`README.md` 是總表 |
| `ai/`、`design/`、`demo/` | AI 輸出規格與提示詞；畫面規格與原型；demo 腳本與現場手冊 |
| `pending-decisions.md` | 待使用者決定事項總表 |
| `test-strategy.md`、`sit/` | 測試策略；整合測試紀錄與手動測試案例（`sit/manual-cases/`） |
| `lessons-learned/`、`integration/`、`mvp-overview.md` | 除錯經驗庫；元件與需求覆蓋對照；MVP 一頁總覽 |
| `prodcut_thinking.md`、`remand.md` | 原始評估稿（檔名拼字即如此，勿改名）。**唯讀的來源材料**，不是現行規格 |

這些文件由 `VibeCoding_Workflow_Templates/` 的對應範本產出，改結構時回頭對照範本。

## 跨文件的陷阱

- **BR 編號只認 BRD/PRD。** `prodcut_thinking.md` 內有另一套 BR-01~08，語意不同（例如它的 BR-08 是去識別化，BRD 的 BR-08 是上線成效追蹤）。引用時以 `docs/01` 為準，不要從評估稿抄編號。
- **ADR 狀態以 `04_adr/README.md` 為準：** ADR-002、ADR-004（demo 版）、ADR-006、ADR-009、ADR-010、ADR-016 已接受，其餘仍是「Proposed」。來源沒有結論的項目（真實地端環境、正式資料所在地等）標「待確認」，不要寫成既成事實。`Q-004` 是這批待確認的主要出口。
- **MVP 邊界以 PRD §4 為準。** 評估稿的 M01–M09、34 節點 Agent Graph、「七個 POC 節點」是不同切法；D-005（2026-12-21）起，M01–M03 與自動生成原型已納入首版；程式碼生成不在 PRD 範圍內。
- 改動 US／NFR／BR 時，PRD、03、05 與相關 ADR 要一起改（同一個變更）。
- 0→1 與 1→100 的決策詞不同（推進／轉向／補證／停止 vs 採用／調整／暫緩／結束），不要混成單一列舉而不加對照。

## 寫作規範

- 繁體中文。語域依 [.claude/rules/language-register.md](.claude/rules/language-register.md)：PRD 的問題／使用者／目標段是業務語言，BDD 與 ADR 是橋接，架構與模組是工程語言。
- 雛形期走 happy path，不前置窮舉法規與權限；無法由來源確認的內容標「假設」或「待確認」，不編造數字或日期（發布日期、具名負責人目前皆待定）。
- ADR 之間連結用 `04_adr/README.md` 表中的實際檔名。

## 工作流程

分支與 commit 規則見 [.claude/rules/git-workflow.md](.claude/rules/git-workflow.md)：先 `git branch --show-current` 與 `git status`，在 main 上不直接改。目前一個任務一個分支，整合分支是 `royee/adr-work`，之後以 PR 合到 `main`。
