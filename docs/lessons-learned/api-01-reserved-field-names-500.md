# H2：使用者欄位與函式參數同名造成 500

> 日期：2026-12-21｜類別：api｜提供：工程開發1

## 症狀（看到什麼）

`POST /projects/{id}/objects` 的 body 裡 `fields` 帶了 `project_id`、`idempotency_key` 之類的鍵，伺服器回 **500**（不是 422）：`TypeError: got multiple values for argument`。

## 根因

通用建立端點把 `**body.fields` 直接展開傳進 `create_v1(user, model, project_id, idempotency_key, **fields)`。使用者給的鍵若和函式參數同名，Python 在呼叫時就炸掉，根本沒走到驗證。

## 怎麼修

1. 先用白名單 Pydantic 模型 `PrototypeFields`（`extra=forbid`）驗 `fields`，不在名單內的鍵一律 422 `validation_failed`、`param` 列出欄位名。
2. 再用**明確的鍵值**呼叫，不再 `**` 展開使用者資料。
3. 順手補 `test_module_boundaries`。commit `ab6469d`；測試 `backend/tests/integration/test_api_memory.py`。

## 學到什麼

- 使用者輸入永遠不要用 `**` 展開進函式呼叫；先驗、再逐一傳。
- 「保留欄位」不只是信封欄位（`id`、`version`…），還包括函式的參數名。
- 驗證失敗要是 4xx；500 代表驗證根本沒有發生。

## 給 AI 的處理步驟

1. 看到 `**something_from_request`，改成白名單模型＋明確傳參。
2. 測試至少送：信封欄位名、函式參數名（`project_id`、`user_id`、`idempotency_key`）、未知欄位，預期全部 422。
3. 看到任何 500，先找「驗證前就炸」的路徑，而不是加 try/except 吞掉。
