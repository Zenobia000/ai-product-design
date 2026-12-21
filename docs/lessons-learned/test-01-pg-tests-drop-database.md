# PG 測試會 DROP insightdock_test，必須用獨立容器

> 日期：2026-12-21｜類別：test｜提供：工程開發1

## 症狀（看到什麼）

跑 PostgreSQL 契約測試後，別人（或自己稍早）在同一個資料庫伺服器上的 `insightdock_test` 資料不見了；或兩個 session 同時跑，互相把對方的測試資料庫砍掉，出現難以重現的失敗。

## 根因

`backend/tests/conftest.py` 的 `pg_url` fixture 每個測試 session 都執行 `DROP DATABASE IF EXISTS insightdock_test WITH (FORCE)` 再重建（為了讓 migrations 從頭跑一遍）。`WITH (FORCE)` 會踢掉連線中的使用者。指到共用伺服器就會砍到別人。

## 怎麼修

自己的 PG 測試一律用**獨立、不撞埠的暫時容器**（例如 55433、55434），用完 `docker rm -f`。容器的密碼用環境變數，不寫進 repo。不要指到 compose 的共用 `db`（5432）。

## 學到什麼

- 會 DROP 的測試只能對**自己擁有**的資料庫伺服器跑。
- 多個 session 共用一台機器時，埠與容器名稱要避開別人。
- 這個行為是故意的，不要為了「方便」改成不重建，那會讓 migrations 不再被驗證。

## 給 AI 的處理步驟

1. 跑 PG 測試前：`docker ps` 確認沒有要共用的容器；啟動自己的容器（隨機高埠、密碼來自環境變數）。
2. `TEST_DATABASE_URL` 指向自己的容器（要含資料庫名，見 test-02）。
3. 跑完 `docker rm -f` 自己的容器，並確認 `docker ps` 沒有殘留。
4. 不確定伺服器是誰的，就不要跑。
