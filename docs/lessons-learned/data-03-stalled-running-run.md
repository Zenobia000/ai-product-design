# 卡住的 RUNNING run（worker 被中斷後永遠不結束）

> 日期：2026-12-21｜類別：data｜提供：工程開發1

## 症狀（看到什麼）

Worker 被關掉或崩潰時，正在跑的 run 永遠停在 `RUNNING`。使用者重新送出同一個任務，回來的還是那個卡住的 run（`reused=true`），看起來「按了沒反應」。

## 根因

任務層冪等（`project_id＋task_type＋input_refs`）會命中既有的 RUNNING run；而沒有任何東西會把「更新時間很久以前的 RUNNING」重新排隊。

## 怎麼修

`RunService.recover_stalled(threshold)`：Worker 啟動時把 `updated_at` 超過門檻的 `RUNNING` run 重新排入佇列（門檻設定 `INSIGHTDOCK_STALL_SECONDS`，預設 300 秒）。處理器本來就用節點層鍵（`run_id＋node_id＋輪次`），重跑不會多出第二份結果，也不會重複呼叫模型。commit `2a7d7f3` 之後的 T39c；測試 `backend/tests/unit/test_recover_stalled.py`。

## 學到什麼

- 任何「受理即回傳、之後由背景程序完成」的流程，都要回答「背景程序死了怎麼辦」。
- 冪等回傳舊紀錄是對的，但舊紀錄必須有機會往前走。
- 重跑安全要靠**節點層冪等**，不是靠「希望只跑一次」。

## 給 AI 的處理步驟

1. 新增非同步任務處理器：確認每個寫入都有節點層鍵、模型呼叫前先查既有結果。
2. 驗證：手動把 run 的 `updated_at` 改舊、啟動 worker，確認被重新排入且結果數仍為 1。
3. 看到 run 卡在 RUNNING，先查 worker 是否在跑與 `INSIGHTDOCK_STALL_SECONDS`，不要手動改資料庫狀態。
