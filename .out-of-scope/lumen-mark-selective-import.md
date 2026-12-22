# 整包搬 lumen-mark 的 harness

把 [Zenobia000/lumen-mark](https://github.com/Zenobia000/lumen-mark) 的 `.claude/` 整份覆蓋進本專案。

## 為什麼不做

lumen-mark 是同一套 harness 的下游，已長出**產品專屬**內容；本 repo 是規劃文件庫，沒有 `extension/`、`backend/`、SRS 功能代號。只取通用部分，下列項目不引入：

| 項目 | 拒絕理由 |
|---|---|
| `git-conventions.md` 的「本專案慣例」段 | squash 預設、`type/<SRS-ID>-<issue>` 分支名與本專案 `rules/git-workflow.md` 的 `<type>/<short-description>` 衝突 |
| `.githooks/`、`scripts/check*.sh` | 本 repo 尚無對應腳本骨架；需要時再單獨提案 |

> `community-caveman` 原列於此，2026-12-18 經使用者決定引入（只在 `/community-caveman` 叫用時生效，且與 `plain-language-answers.md`「何時不可以白話」衝突時以該規則為準），已移出拒絕清單。

> 三個職能 agent（`fullstack-developer`、`ai-algorithm-engineer`、`uiux-designer`）原列於此，2026-12-19 經使用者決定以**與技術棧無關**的版本引入，綁 InsightDock 規劃文件庫情境（輸入為 SRS／BDD／ADR，產出規格）；不含 `extension/`、`backend/`、M1 切片等 lumen-mark 專屬內容。`architect` 以擴充現有檔案的方式補上跨角色交接契約，INDEX 的「職能 Agent」表也已建立。

## 先例

2026-12-18 的選擇性引入：5 個 skill＋caveman、兩支 guard、模板 18（見 `ABLATION.md`）。

## 替代出口

有程式碼後，在三個職能 agent 補上實際技術棧細節（框架、測試指令、目錄結構），不另開新 agent。
