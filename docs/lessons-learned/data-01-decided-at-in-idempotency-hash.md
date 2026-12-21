# `decided_at` 被算進冪等比對，正當重送變成 409

> 日期：2026-12-21｜類別：data｜提供：工程開發1

## 症狀（看到什麼）

同一個 `Idempotency-Key`、同樣的決策內容重送，第二次回 `version_conflict`（409），而不是回既有決策。DIRC、CMPR、核可流程都會中。

## 根因

建立層冪等用「內容雜湊」判斷同鍵是否同內容。`Decision.decided_at`（以及 `KickoffSetup.criteria_confirmed_at`）是**系統當下時間**，每次重送都不同，被算進雜湊，就永遠「內容不同」。

## 怎麼修

在契約上宣告 `idempotency_exclude`（`Decision` 排除 `decided_at`；`KickoffSetup` 排除 `criteria_confirmed_at`），雜湊只算使用者能決定的內容。commit `82c7056` 一併處理；測試 `backend/tests/unit/test_idempotency.py`、`test_decisions.py`。

## 學到什麼

- 冪等比對的內容只能包含**使用者送出的欄位**，凡是系統填的時間、ID、操作者都要排除。
- 新增物件契約時，順手問：「哪些欄位是系統每次重送都會變的？」

## 給 AI 的處理步驟

1. 新增或修改帶系統時間欄位的契約時，檢查 `idempotency_exclude`。
2. 測試：同鍵同內容連送兩次，第二次必須 200 且物件數為 1。
3. 若看到無法解釋的 `version_conflict`，先印出兩次的雜湊輸入，比對差在哪個欄位。
