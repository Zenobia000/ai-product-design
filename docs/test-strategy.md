# 測試策略（B3）

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿（docs-only 規劃期；使用者說「開始開發程式碼」後生效）
>
> **基準:** royee/adr-work c286146。數字取自最近一次實際執行（T70，f1e3e71；T54、T42b），程式變動後要重量。
>
> **讀者:** PM 與全體成員。正文用 PM 的語言寫「每一層測什麼、不測什麼、什麼時候一定要過」；指令都放在附錄。

---

## 1. 原則（四句話）

1. **說「完成」要附證據**：哪一層測試、在哪個版本、跑出什麼數字。沒跑過的寫「未驗」，不寫「應該可以」。
2. **說清楚驗到哪一層**：「記憶體版通過」和「PostgreSQL 上通過」是兩件事；「儲存層在 PG 上通過」也不等於「整個 API 在 PG 上通過」。
3. **測試要能抓到錯**：新測試必須先證明它會在程式被改壞時失敗（§4 反向驗證）。
4. **PG 測試永遠用自己的容器**：測試夾具會刪掉並重建測試資料庫，不能指向別人正在用的資料庫（§6）。

---

## 2. 目前的測試分層

| 層 | 測什麼 | 不測什麼（限制） | 何時一定要跑 | 最近一次結果 |
| --- | --- | --- | --- | --- |
| **單元**（`backend/tests/unit`） | 規則、資料契約、冪等、權限、版本、撤回等單一模組邏輯 | 不經 HTTP、不經資料庫 | 每次改後端 | 含在下方全套數字內 |
| **BDD**（`backend/tests/bdd`，綁 `docs/03_bdd/features`） | 已綁定的 Scenario：用業務語句走一遍行為 | **只有已綁定的 Scenario 算「BDD 跑過」**；`.feature` 只放在 docs，不複製 | 每次改後端；切片要標「已完成」前 | 已綁 12 則以上（T42 時 12 則，之後 PREC、CMPR、REDS 再增） |
| **整合（記憶體版）**（`backend/tests/integration`） | 經 FastAPI 的 API 行為：狀態碼、錯誤格式、跨專案隔離、冪等 | **只跑記憶體儲存**；不是 PG 上的端到端 | 每次改後端 | 同上 |
| **PG 儲存層契約**（`tests/contract/test_repository_contract.py`） | 同一組儲存層測試，記憶體與 PostgreSQL 各跑一次：版本、唯一約束、並行建立、run、匯出、佇列 | 只測儲存層，不經 API | 整合時；改儲存層或 migrations 時 | f1e3e71：全套 662 passed、2 skipped（獨立 PG 容器） |
| **NFR**（`backend/tests/nfr`） | 專案隔離、地端邊界、紀錄衛生、重送、重啟、效能、狀態透明 | **進程內量測**（不經網路、瀏覽器）；**模型是替身**；規模為暫定值 | 整合時 | 見 [CORE NFR 量測紀錄](./06_api/CORE-nfr-measurements.md) |
| **前端元件**（Vitest＋Testing Library＋MSW） | 畫面元件與狀態，API 用 MSW 模擬 | 不連真後端 | 每次改前端 | pen-alignment 時 33／33，連跑 3 次 |
| **瀏覽器端到端**（Playwright＋axe，`frontend/e2e`） | 真瀏覽器走流程，加無障礙檢查（axe） | 後端是**全新的記憶體版**，前端是 **Vite 開發伺服器**（不是正式建置）；用本機安裝的 Chrome | 改前端或 API 介面時；整合時 | 3 個 spec（PLAN、0→1 證據、1→100） |
| **AI 檢查器**（`evals/test_checks.py`） | AI 輸出的結構與規則：每個檢查器各跑一份合格、一份錯誤資料；評估管線乾跑；錄製檔回歸；拒絕分類 | 不呼叫真模型；檢查器抓不到語意錯誤（見人工核對流程） | 改 AI 提示詞、契約、錄製檔時；整合時 | c286146 的 README 列 34 項 |
| **真模型**（`RUN_LOCAL_MODEL=1`，標記 `local_model`） | 真的本機模型接得上、結構化輸出有效 | **預設略過**；不是品質評估（品質在 evals） | 換模型或改閘道時；展示前 | 預設 2 項略過 |

---

## 3. 缺口

| 缺口 | 影響 | 建議做法 | WBS |
| --- | --- | --- | --- |
| **PG 上沒有 API 端到端測試** | 目前所有 API 測試都跑記憶體版；PG 上只驗了儲存層。PREC 有一次手動 PG＋真模型端到端（T63 回報），但沒有自動化、無法重現 | 新增可切換到 PG 的 API 測試夾具，先覆蓋 demo 路線的關鍵端點：建立、判定、核可、對照、匯出、預檢。在完成前，所有狀態一律寫「API 端到端只驗記憶體版」 | 5.1 |
| **前端沒在 node:20 建置過** | 開發機是 Node v26，容器映像用 node:20；版本差可能讓建置失敗 | 在 node:20 容器內跑一次安裝、型別檢查、建置 | 5.2 |
| **前端剩下 7 個畫面沒測試** | KICK、PREC、CMPR、DLVR、DIRC、ONPR、HNDF 畫面尚未實作 | 每個畫面完成時：Vitest 元件測試＋至少一條 Playwright 主流程＋axe | 3.x |
| **AI 管家外框的 e2e 失敗 1 個**（修改建議） | 暫停中的 WIP（`feat/frontend-guide-shell`） | 恢復時先修，再接後端 | 3.1 |
| **回放模式沒有測試** | 展示備援；壞掉時現場才會發現 | 回放與真模型走同一組檢查器；另測「回放呼叫在紀錄上標示為回放」 | 2.4.2 |
| **Playwright 用開發伺服器，不是正式建置** | 正式建置特有的錯誤抓不到 | 展示前至少一次用正式建置跑 e2e | 5.3 |
| **部分 Scenario 沒有綁定**（例如撤回、需求可回查、不可用、預算已達） | 這些行為由單元或契約測試覆蓋，但不能說「BDD 跑過」 | 維持 SRS 的照實註記；需要時補 `.feature` | 6.1 |

---

## 4. 反向驗證規範（固定規則）

**為什麼要有**：H1（跨專案匯出外洩）之所以漏掉，是因為測試裡每個人用的鍵都不一樣，測試從來沒有機會失敗。一個不會失敗的測試，等於沒有測試。

**規則**：

1. **新測試或修 bug 的回歸測試，提交前都要做一次反向驗證**：故意把受測的程式改壞（例如拿掉成員檢查、把 `>` 改成 `>=`、跳過冪等查詢），確認這個測試會失敗，再改回來。
2. **回報裡寫清楚三件事**：改壞了哪一行、哪個測試失敗、失敗訊息摘要。沒寫的，視為沒做。
3. **改壞的內容不得 commit**；反向驗證做完要確認工作樹乾淨。
4. **AI 檢查器的反向驗證**用「錯誤資料」代替改程式：每個檢查器都要有一份錯誤資料，確認會回非 0 結束碼（目前 `evals/test_checks.py` 已照此做）。
5. **安全與隔離類測試**（跨專案、機敏不外送、權限）至少要有一個「攻擊者用合法格式的請求」的案例，例如他案成員重用別人的鍵、在欄位裡塞系統欄位。
6. **複查時重跑重現腳本**：曾經重現過的嚴重問題（H1、H2），每次整合都要用當初的重現步驟再打一次，結果寫進整合回報。

---

## 5. 整合閘門（全部通過才推送）

整合到 royee/adr-work 後、推送前，在**整合後的那個版本**上依序跑；任一項失敗就不推送，回報失敗項與輸出。

| # | 閘門 | 通過條件 |
| --- | --- | --- |
| G1 | 沒有衝突標記 | 全 repo 找不到 `<<<<<<<`、`>>>>>>>` |
| G2 | 後端全套（記憶體版） | 0 failed；略過的只能是 PG 與真模型測試 |
| G3 | 後端全套（PG，獨立容器） | 0 failed；略過的只能是真模型測試；跑完移除容器 |
| G4 | 相依規則（lint-imports） | 0 broken |
| G5 | 程式風格（ruff check） | 無錯誤（`ruff format` 目前不強制，另行統一排） |
| G6 | AI 檢查器（`evals/test_checks.py`） | 全部通過 |
| G7 | 前端安裝、型別檢查、建置 | 0 錯誤；node:20 驗證完成後，改在 node:20 容器內跑 |
| G8 | 前端元件測試（Vitest） | **連跑 3 次都全過**；任一次失敗就視為不穩定，不推送 |
| G9 | 瀏覽器端到端＋axe（Playwright） | 0 failed，axe 無嚴重違規 |
| G10 | 文件一致性 | SRS 表格欄數正確、相對連結都存在、`.feature` 能被解析、BDD 標籤與檔頭與指南三方一致 |
| G11 | 回歸重現 | H1、H2 的重現步驟結果與預期相同（§4 第 6 條） |
| G12 | 數字回報 | 整合回報列出各閘門的實際數字（passed／skipped／failed）與執行的 commit |

> **docs-only 規劃期**：只有文件時，跑 G1、G10、G12 即可；仍須使用者同意才推送。

---

## 6. 測試資料與種子

| 資料 | 放哪裡 | 規則 |
| --- | --- | --- |
| demo 種子（展示用的專案、證據、計畫） | `backend/seed/`（0→1、1→100 兩組），由 `backend/scripts/load_seed.py` 載入 | 只用虛構或已去識別化的內容；1→100 首案＝購物網站的訂閱流程（proto-subscribe） |
| AI 評估資料 | `evals/data/`（各模組輸入、合格輸出、錯誤輸出、人工標註） | 每個檢查器至少一份合格、一份錯誤；結帳流程（proto-checkout）那組只當額外評估素材 |
| 錄製檔（回放與回歸） | `evals/recordings/` | 契約改動時，錄製檔、檢查器、種子**同一張單一起改** |
| 測試內的資料 | 測試自己建立（`tests/support.py` 等） | 不依賴 demo 種子；不讀真實客戶資料 |

**PostgreSQL 測試的規則**：

1. **一律自己起一個獨立容器**，不要指向任何人正在用的資料庫。原因：測試夾具會執行「強制刪除並重建測試資料庫」，會打斷別人的連線。
2. **用不同的埠號，只綁本機**（例如 127.0.0.1:55433），不要用 5432。
3. **每次一組一次性密碼**，不寫進任何檔案。
4. **跑完就關掉並移除容器**，回報時確認容器已不存在。
5. 回報寫「PG 上通過」時，要寫清楚是儲存層契約、重啟測試，還是 API 端到端。

---

## 7. 恢復開發時的第一批必驗項目

依序做；前三項不需要等任何功能開發。

| # | 項目 | 為什麼先做 | WBS |
| --- | --- | --- | --- |
| 1 | 在 node:20 容器內建置前端 | 開發機與容器版本不同，越早知道越好 | 5.2 |
| 2 | 規劃期文件整合後，在整合版跑一次完整閘門（G1～G12） | 確認文件整合沒有動到程式，取得新的基準數字 | 1.2 |
| 3 | 用 H1、H2 的重現步驟打一次 | 確認之前修好的安全問題沒有退回 | — |
| 4 | 修好 AI 管家外框失敗的 e2e（修改建議） | 暫停前就是紅的 | 3.1 |
| 5 | DLVR-1 WIP：補完負向測試、跑 PG | 暫停前 PG 沒跑、有一個負向測試未完成 | 2.1.1 |
| 6 | GUIDE-1 分支在 PG 上跑一次 | 尚未整合 | 2.1.2 |
| 7 | 建好 PG 上的 API 端到端夾具，先跑一條 demo 路線 | 之後每個切片都能在 PG 上驗 | 5.1 |
| 8 | 對照部署文件的環境變數表與 `.env.example` | 需要使用者對照或開放讀取（A4 #29） | — |

---

## 8. 待確認

- 「axe 無嚴重違規」的等級門檻（critical／serious 是否都擋）待 UIUX 確認。
- G8 的「連跑 3 次」是依 pen-alignment 既有做法；若要提高次數，由 PM 決定。
- PG 上的 API 端到端要先覆蓋哪幾個端點，待 WBS 5.1 開工時與工程開發1 確認。

---

## 附錄 A：指令

> 以 repo 根目錄為起點；Windows Git Bash。`<venv>` 是你自己的虛擬環境（例如 `.venv-tXX`），不要提交。

**後端（記憶體版）**

```bash
python -m venv <venv> && <venv>/Scripts/python -m pip install -e "backend[dev]"
cd backend && ../<venv>/Scripts/python -m pytest -q
../<venv>/Scripts/lint-imports
../<venv>/Scripts/ruff check .
```

**後端（PostgreSQL，獨立容器）**

```bash
PW=$(python -c "import secrets;print(secrets.token_hex(8))")
docker run -d --rm --name <name>-pg -e POSTGRES_USER=insightdock -e POSTGRES_PASSWORD=$PW \
  -e POSTGRES_DB=insightdock -p 127.0.0.1:55433:5432 postgres:16
# 等 docker exec <name>-pg pg_isready -U insightdock 回 ready
cd backend && TEST_DATABASE_URL="postgresql://insightdock:$PW@127.0.0.1:55433/insightdock" \
  ../<venv>/Scripts/python -m pytest -q -rs
docker stop <name>-pg   # --rm 會自動移除；確認 docker ps -a 沒有殘留
```

**真模型（需要本機 Ollama）**

```bash
cd backend && RUN_LOCAL_MODEL=1 ../<venv>/Scripts/python -m pytest -q -m local_model
```

**AI 檢查器**

```bash
python evals/test_checks.py      # 0＝全過
```

**前端**

```bash
cd frontend && npm ci && npm run typecheck && npm run build
for i in 1 2 3; do npm test || break; done      # Vitest 連跑 3 次
npm run e2e                                      # Playwright＋axe（需先建好 backend 的 .venv，見 docs/12 §9.2）
```

**node:20 建置驗證**

```bash
# 唯讀掛載、在容器內複製一份再裝，避免 npm ci 用 Linux 版套件覆蓋本機的 node_modules
docker run --rm -v "$PWD/frontend:/src:ro" node:20 sh -c "cp -r /src /app && cd /app && rm -rf node_modules && npm ci && npm run typecheck && npm run build"
```

**文件一致性（G10）**：表格欄數與相對連結用簡單腳本檢查；`.feature` 用 pytest-bdd 的 `FeatureParser` 解析；BDD 三方一致性的檢查方式同 T10／T59 的回報。
