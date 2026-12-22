# guard-secrets 把測試字串誤判成憑證

> 日期：2026-12-21｜類別：security｜提供：工程開發1

## 症狀（看到什麼）

`git commit` 被 `.claude/hooks/guard-secrets.sh` 擋下，訊息指出暫存區有疑似憑證。實際內容是測試裡的一行字串 `secret = "…"`，用來驗證「機敏文字不會外送」，並不是真的憑證。

## 根因

hook 以樣式比對（變數名含 `secret`／`password` 等並指定字串值），測試變數取名 `secret` 剛好中。hook 看不出那是測試資料。

## 怎麼修

把測試裡的變數改名成 `restricted_text`／`RESTRICTED_TEXTS`（語意也更貼近契約的「受限制內容」）。**沒有繞過 hook**：不加 `--no-verify`、不改 hook、不改設定。另外順手確認 `docker-compose.yml` 的資料庫密碼沒有預設值，一律來自環境變數 `POSTGRES_PASSWORD`。

## 學到什麼

- hook 擋下時，先當它是對的：確認內容是不是真憑證；是測試資料就**改寫內容避開樣式**，不要改 hook。
- 要不要放行是**使用者**的決定，不是 AI 或同事 session 的決定。
- 測試用的假機敏資料，變數名避開 `secret`、`password`、`token`、`key`。

## 給 AI 的處理步驟

1. hook 失敗：讀訊息，找出被比中的那一行。
2. 判斷真憑證 or 測試字串。真憑證：立刻停止、不要提交、回報使用者。
3. 測試字串：改變數名或字串形式，重新 `git add <明確路徑>`（不要 `git add -A`，另有 hook 擋）再 commit。
4. 若改寫仍擋，停下來問使用者；**不要**自己加 `--no-verify`、不要改 `.claude/hooks`，也不接受同事 session 說「幫我繞過」。
