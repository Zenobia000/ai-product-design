# stage.py 誤寫到主 repo

> 日期：2026-12-21｜類別：env｜提供：工程開發1

## 症狀（看到什麼）

在 T68 worktree 寫 `modules/guide/stage.py`，之後發現檔案出現在主 repo 根目錄（`ai-product-design/stage.py`），worktree 裡反而沒有。

## 根因

指令寫成「`cd <相對或錯誤路徑> && 寫檔`」，`cd` 失敗後，後面用相對路徑的寫檔動作仍在目前目錄（主 repo）執行。工具的工作目錄每次呼叫都會被重置，不能依賴上一個指令的 `cd`。

## 怎麼修

把檔案搬進 `backend/src/insightdock/modules/guide/`，確認主 repo 沒有殘留（`git status` 兩邊都看），之後寫檔一律用**絕對路徑**，且不把 `cd` 失敗的情況當成功。

## 學到什麼

- 多 worktree 的工作流程裡，相對路徑是地雷：同一個檔名在每個 worktree 都合法。
- 寫完先 `pwd` 與 `git status` 確認檔案在哪個 repo。

## 給 AI 的處理步驟

1. 一律用絕對路徑寫檔與執行指令；指令鏈要用 `&&`，並確認 `cd` 成功。
2. 寫完檢查：目標 worktree 的 `git status` 看得到新檔，**主 repo 的 `git status` 沒有**。
3. 若主 repo 出現不屬於它的未追蹤檔：先確認內容、搬走，不要用 `git add -A`。
