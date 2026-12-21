# `TEST_DATABASE_URL` 沒帶資料庫名，PG 測試整批被跳過

> 日期：2026-12-21｜類別：test｜提供：工程開發1

## 症狀（看到什麼）

`pytest` 摘要幾乎全是 skipped、沒有任何 failed；跳過原因看起來像連線問題（主機名 `postgres` 解析不到），但容器明明在跑。

## 根因

`TEST_DATABASE_URL` 寫成 `postgresql://insightdock:<pw>@localhost:55439`（沒有 `/資料庫名`）。fixture 用 `dsn.rsplit("/", 1)[0]` 取伺服器部分，沒有 `/db` 時切出的是錯的字串，連線失敗後整批改為 skip，並回退到 compose 內的服務名 `postgres`。（工程開發2 在 PLAN／TRIA 時踩到，T87 由他提供症狀。）

## 怎麼修

URL 一定要含資料庫名：`postgresql://insightdock:<pw>@localhost:<port>/insightdock_test`。

## 學到什麼

- **看 skipped 數，不能只看沒有 failed。** PG 測試的合格標準是「PG 測試實際執行且通過」。
- 工具把設定錯誤變成 skip，是最容易被誤判成「全綠」的失敗。
- Windows 上 shell 的工作目錄每次會被重置，指令要寫絕對路徑。

## 給 AI 的處理步驟

1. 跑完 pytest 讀摘要：`skipped` 數是否符合預期（無 PG 時 26 左右，有 PG 時應只剩 1）。
2. 若 PG 測試被跳過，先檢查 `TEST_DATABASE_URL` 是否含 `/insightdock_test`、容器是否真的在聽那個埠。
3. 回報時寫明「PG 模式實際跑了幾個」，不要寫「測試通過」就算。
4. 建議之後把 fixture 改成：URL 缺資料庫名時明確報錯，不要靜默 skip。
