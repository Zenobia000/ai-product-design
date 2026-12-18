# 整包搬 lumen-mark 的 harness

把 [Zenobia000/lumen-mark](https://github.com/Zenobia000/lumen-mark) 的 `.claude/` 整份覆蓋進本專案。

## 為什麼不做

lumen-mark 是同一套 harness 的下游，已長出**產品專屬**內容；本 repo 是規劃文件庫，沒有 `extension/`、`backend/`、SRS 功能代號。只取通用部分，下列項目不引入：

| 項目 | 拒絕理由 |
|---|---|
| `fullstack-developer`、`ai-algorithm-engineer`、`uiux-designer` 三個 agent | 綁 lumen-mark 的 M1 切片、`extension/`、三卡面板；本 repo 無程式碼可寫 |
| `architect.md` 的跨角色契約段與 INDEX「職能 Agent」表 | 指向上述不存在的 agent |
| `git-conventions.md` 的「本專案慣例」段 | squash 預設、`type/<SRS-ID>-<issue>` 分支名與本專案 `rules/git-workflow.md` 的 `<type>/<short-description>` 衝突 |
| `.githooks/`、`scripts/check*.sh` | 本 repo 尚無對應腳本骨架；需要時再單獨提案 |

> `community-caveman` 原列於此，2026-12-18 經使用者決定引入（只在 `/community-caveman` 叫用時生效，且與 `plain-language-answers.md`「何時不可以白話」衝突時以該規則為準），已移出拒絕清單。

## 先例

2026-12-18 的選擇性引入：5 個 skill＋caveman、兩支 guard、模板 18（見 `ABLATION.md`）。

## 替代出口

真長出程式碼後，再依實際技術棧另開職能 agent。
