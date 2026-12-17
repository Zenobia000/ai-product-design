# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 這個 repo 現在是什麼

InsightDock（AI 產品決策驗證平台）的**規劃文件庫**，尚無應用程式碼：沒有 build、lint、test 指令，也沒有 `package.json` / `pyproject.toml`。目前的工作是寫文件，不是寫程式。`.venv/` 為本機環境，未追蹤，不要提交。

產品一句話：協助團隊從 0→1 探索產品方向、在 1→100 以真人研究持續改版；每項需求都能回查證據。首版兩條路徑（0→1、1→100）都要能獨立走完。

同一個 repo 裡還有 Claude Code 開發配置（`.claude/`、`VibeCoding_Workflow_Templates/`），這是工具，不是產品。改它之前先讀 [.claude/CLAUDE.md](.claude/CLAUDE.md) 的維護契約。

## 文件地圖（`docs/`）

依序是**需求 → 行為 → 決策 → 架構**，下游引用上游編號：

| 檔案 | 角色 |
|---|---|
| `01_business_requirements.md` | BRD。`BR-01~08` 的權威來源 |
| `02_project_brief_and_prd.md` | PRD。`US-001~011`、`NFR-01~03`、待辦 `Q-*`／決策 `D-*` |
| `03_behavior_driven_development_guide.md` + `03_bdd/features/` | 指南是索引與標籤約定；11 個 `.feature` 各對應一則 US |
| `04_adr/` | 每個架構決策一個檔（ADR-001~008），`README.md` 是索引與狀態 |
| `05_architecture_and_design_document.md` | 架構設計，引用 ADR；圖用 mermaid |
| `prodcut_thinking.md`、`remand.md` | 原始評估稿（檔名拼字即如此，勿改名）。**唯讀的來源材料**，不是現行規格 |

這些文件由 `VibeCoding_Workflow_Templates/02~05` 範本產出，改結構時回頭對照範本。

## 跨文件的陷阱

- **BR 編號只認 BRD/PRD。** `prodcut_thinking.md` 內有另一套 BR-01~08，語意不同（例如它的 BR-08 是去識別化，BRD 的 BR-08 是上線成效追蹤）。引用時以 `docs/01` 為準，不要從評估稿抄編號。
- **ADR 目前全是「Proposed」。** 來源沒有結論的項目（地端 GPU、Supabase 資料所在地、地端失敗是否可改走外部模型等）標「待確認」，不要寫成既成事實。`Q-004` 是這批待確認的主要出口。
- **MVP 邊界以 PRD §4 為準。** 評估稿的 M01–M09、34 節點 Agent Graph、「七個 POC 節點」是不同切法；M01–M03、自動生成原型、程式碼生成都屬後續。
- 改動 US／NFR／BR 時，PRD、03、05 與相關 ADR 要一起改（同一個變更）。
- 0→1 與 1→100 的決策詞不同（推進／轉向／補證／停止 vs 採用／調整／暫緩／結束），不要混成單一列舉而不加對照。

## 寫作規範

- 繁體中文。語域依 [.claude/rules/language-register.md](.claude/rules/language-register.md)：PRD 的問題／使用者／目標段是業務語言，BDD 與 ADR 是橋接，架構與模組是工程語言。
- 雛形期走 happy path，不前置窮舉法規與權限；無法由來源確認的內容標「假設」或「待確認」，不編造數字或日期（發布日期、具名負責人目前皆待定）。
- ADR 之間連結用 `04_adr/README.md` 表中的實際檔名。

## 工作流程

分支與 commit 規則見 [.claude/rules/git-workflow.md](.claude/rules/git-workflow.md)：先 `git branch --show-current` 與 `git status`，在 main 上不直接改。目前的文件分支是 `docs/insightdock-*` 系列，PR 目標為 `main`。
