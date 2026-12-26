# SIT 整合測試紀錄

> **版本:** v0.3 | **更新:** 2026-12-21 | **狀態:** 補登 1～11 次整合；§4 起逐次新增（已有第 12～14 次）
>
> **用途**：每次整合到 royee/adr-work 時，記錄「在哪個版本、什麼環境、跑了什麼、結果是多少、證據在哪」。閘門定義見 [測試策略 §5](../test-strategy.md)。MVP 的使用者驗收見 [UAT 計畫](mvp-uat-plan.md)。融合前的手動測試案例另放 `docs/sit/manual-cases/`（工程開發2，T88），欄位與本檔 §1 一致。
>
> **讀者**：PM、全體成員、使用者。

---

## 1. 記錄範本

### 1.1 每次整合的必填欄位

| 欄位 | 填法 |
| --- | --- |
| 整合版 commit | **完整 SHA**（40 字元） |
| 日期 | YYYY-MM-DD |
| 操作人 | 執行檢查的 session 或人（例如 PM、疑難排解） |
| 合併的分支 | 依 merge commit 列出（任務編號＋一句內容） |
| 環境 | OS、Python、Node、Docker、PostgreSQL 版本；資料庫是記憶體版或 PG |
| 模型 | 替身（FakeModelClient）／本機模型（寫模型標籤，例如 `qwen3-vl:8b-instruct`）／回放 |
| 方式 | 自動（指令執行）／手動（人操作畫面或 API） |
| 證據強度 | **強**：有指令輸出、可重現的腳本或測試紀錄，且由操作人以外的人獨立重跑過；**中**：操作人自己跑、有指令與數字，未經他人重跑；**弱：只有 PM 回報**（沒有留下輸出或腳本） |

### 1.2 每個案例

| 欄位 | 填法 |
| --- | --- |
| 案例 | 閘門編號（G1～G12）或重現案例（例如 H1-a） |
| 預期 | 通過條件（照測試策略 §5） |
| 實際 | 實際數字或行為（passed／skipped／failed、狀態碼） |
| 狀態 | 通過／失敗／待定（「待定」要在證據欄寫原因：**阻擋**＝前置條件沒有成立、**略過**＝刻意不跑，例如真模型測試） |
| 證據 | 指令與輸出位置、腳本、測試名稱、截圖位置、commit |
| 模型標籤與耗時 | 只有真模型步驟填（例如 `qwen3-vl:8b-instruct`、12 秒）；替身與回放寫「—」 |
| 失敗時的處理 | 不推送；誰修、在哪個分支、對到哪個缺陷或待辦；修完要重跑哪些案例 |

### 1.3 空白範本（複製使用）

```markdown
### 第 N 次整合

| 欄位 | 內容 |
| --- | --- |
| 整合版 commit | |
| 日期 | |
| 操作人 | |
| 合併的分支 | |
| 環境 | |
| 模型 | |
| 方式 | |
| 證據強度 | |

| 案例 | 預期 | 實際 | 狀態 | 證據 | 失敗時的處理 |
| --- | --- | --- | --- | --- | --- |
| G1 衝突標記 | 0 | | | | |
| G2 後端（記憶體版） | 0 failed | | | | |
| G3 後端（PG，獨立容器） | 0 failed | | | | |
| G4 lint-imports | 0 broken | | | | |
| G5 ruff check | 無錯誤 | | | | |
| G6 AI 檢查器 | 全過 | | | | |
| G7 前端建置 | 0 錯誤 | | | | |
| G8 Vitest 連跑 3 次 | 全過 | | | | |
| G9 Playwright＋axe | 0 failed | | | | |
| G10 文件一致性 | 0 問題 | | | | |
| G11 H1／H2 回歸 | 與預期相同 | | | | |
| G12 數字回報 | 已列 | | | | |
```

---

## 2. 補登：第 1～11 次整合（2026-12-21）

> **資料來源**：合併的分支取自 `git log --merges --first-parent` 的 merge commit 訊息；數字由 PM 提供。標「強」或「中」的列，是疑難排解在當時另外獨立跑過、有指令與輸出的（見 §3）；其餘都是**弱：只有 PM 回報**。
>
> **環境（共通，補登時依當時紀錄）**：Windows 11 Pro 10.0.26200、Python 3.12.10、Node v26.15.1（前端）、Docker 29.10.2（第 5 次起有 PG）、PostgreSQL 16（`postgres:16`）。模型：自動測試一律用替身；真模型測試（`RUN_LOCAL_MODEL=1`）預設略過。逐次的 Docker／Node 版本當時沒有記錄，**待確認**。

| # | 整合版（完整 SHA） | 合併的分支 | 檢查與數字 | 證據強度 |
| --- | --- | --- | --- | --- |
| 1 | `12ee4399628310782f40dd5e83f2ce0a39b48ba6` | 12 個：T01／T13（ADR-004 欄位、冪等層）、T03（ADR-009 提案）、T02（CORE 介面草案）、T12、T08、T16（KICK、PLAN、TRIA 端點草案）、T10／T14（PRD 範圍、BDD NFR 標籤、SRS 同步）、T04、T11、T17（AI 規格）、T05、T15（畫面規格與原型） | evals：合格資料結束碼 0、錯誤資料 1；無衝突標記 | 弱：只有 PM 回報 |
| 2 | `5fbd8cfff73cac68ec21f7599437ddf456873b9c` | 7 個：T19（專案結構、ADR-009 接受）、T23（後端骨架、CORE-1）、T18／T28（SRS 與 ADR-004 同步）、T27、T22、T25、T21／T24／T26 | pytest 64 passed；lint-imports 6 kept／0 broken；ruff 通過；evals 合格 0、錯誤 1 | 弱：只有 PM 回報（疑難排解 T32 在此版只做唯讀程式稽核，沒有重跑測試） |
| 3 | `6c3a08472230ba9461ddea5c1d191d9f17045058` → `dd1d192bcc43c204f79ae1d3b685efee83725891` | 6 個：T29／T29b／T30／T35（CORE-2、PLAN-1、TRIA-1、稽核修正）、T38、T34（前端架構）、T32、T33（evals 搬移）、T31／T36 | pytest 244 passed；lint-imports 7／0；evals 17／17；前端建置通過；Vitest 18 | **中**（後端與 evals）：疑難排解 T42 在 dd1d192 獨立重跑，數字相同（§3.1）；前端建置與 Vitest：弱 |
| 4 | `5fb575f2349fbd9063409af921b48457c3708f22` | 4 個：T40／T47（PLAN／TRIA 對齊、REDS-1）、T41（前端骨架、PLAN-1 畫面）、T42／T42b、T46 | pytest 296；Vitest 18 | 弱：只有 PM 回報 |
| 5 | `8aebf22daefe661fc4dc0434b3075a21ce5ada11` | 2 個：T39／T39c（PostgreSQL 儲存、migrations、種子載入、H1／H2 修正）、T51 | PG 368 passed；非 PG 350 passed＋18 skipped；Vitest 曾不穩，後確認是 T41 原有的問題 | **中**（後端）：疑難排解 T54 在此版以獨立 PG 容器重跑，數字相同（§3.2）；Vitest：弱 |
| 6 | `5676f8cce3efc28db9bffe8258c38e0d44e85f5d` | 4 個：T49（CMPR-1）、T54／T56（SRS、Q-002 與首案用詞）、T55、T50（TRIA、REDS 畫面） | PG 442；非 PG 424＋18 skipped；Vitest 33，連跑 5 次 | 弱：只有 PM 回報 |
| 7 | `0a7182e95f30705c2b004529eefb7ef67020f7f5` | 3 個：T52／T53／T57（CORE-3、LiteLLM、KICK-1）、T45（本機 GPU 模型、`qwen3-vl:8b-instruct` 預設）、T58（前端對齊 .pen） | PG 550；非 PG 532＋19 skipped；evals 18；Vitest 33，連跑 3 次 | 弱：只有 PM 回報 |
| 8 | `f19153668742e79d93289050f607b6d8b964d510` | 3 個：T59（US-012 PRD／BDD）、T60（ADR-010 接受）、T61（AI 管家規格與原型）；只有文件 | pytest 532；evals 18 | 弱：只有 PM 回報 |
| 9 | `f1e3e71ce3a1574d1e328b1d782c46e64e72ea6f` | 4 個：T62（AI 管家輸出規格與備援）、T63（PREC-1）、T64（CORE-4）、T65（GUIDE SRS） | PG 662；非 PG 638＋26 skipped；evals 28；Vitest 33 | **中**（後端）：疑難排解 T70 在此版以獨立 PG 容器重跑，數字相同（§3.3）；evals、Vitest：弱 |
| 10 | `c2861462771457495cee876ad458bfd036d79d43` | 3 個：T67、T70、T71；只有文件 | evals 34；pytest 638；推送時被使用者中斷，但推送已完成 | 弱：只有 PM 回報 |
| 11 | `1aa4bd505c5529d57aa552caf6eabb225f4d3cc8` | 12 個：T78、T81（ADR-004 核定為 demo 版、A.11）、T79（部署指南）、T77、T84、T73、T74（API 草案）、T75（前端 IA）、T80（demo 腳本 v2）、T72（待決總表）、T82（WBS）、T83（測試策略）；另有一個文件 commit（GUIDE API 草案）；只有文件 | 0 斷連結；evals 34 | 弱：只有 PM 回報 |

> 第 3 次整合 PM 記為「6c3a084 → dd1d192」：6c3a084 是該輪中途的整合點，最後推送的是 dd1d192。
>
> 第 8 次整合「只有文件」，但仍列了 pytest 532；與第 7 次的非 PG 數字相同，代表當時跑的是記憶體版全套。

---

## 3. 獨立驗證紀錄（疑難排解）

> 這一節的每一項都由疑難排解在自己的 worktree、自己建的 venv 中執行，有指令與輸出（輸出保存在當時的 session 回報裡）。PG 一律用獨立容器（127.0.0.1:55433、一次性密碼、跑完移除）。

### 3.1 T42：在第 3 次整合版複查（dd1d192）

| 案例 | 預期 | 實際 | 狀態 | 證據 | 失敗時的處理 |
| --- | --- | --- | --- | --- | --- |
| 後端全套（記憶體版） | 0 failed | 244 passed | 通過 | `pytest -q`，`.venv-t42` | — |
| lint-imports | 0 broken | 7 kept／0 broken | 通過 | `lint-imports` | — |
| ruff check | 無錯誤 | 通過 | 通過 | `ruff check .` | — |
| evals | 全過 | 17／17 | 通過 | `python evals/test_checks.py` | — |
| ruff format --check | （不強制） | 39 個檔會被重排 | 待定 | `ruff format --check .` | 之後統一排一次（PM 決定） |
| **H1** 他案成員重用本案成員的 `Idempotency-Key` 匯出 | 404，且留下 denied 紀錄 | **200**，回傳本案成員的匯出紀錄；沒有 denied 紀錄 | **失敗** | scratchpad 腳本（用專案 fixture 打 API） | 不改 CORE-1 狀態；交工程開發1 修（T39 最優先） |
| **H2** `POST /objects` 的 fields 帶 `project_id` | `validation_failed` | **500** 純文字 | **失敗** | 同上 | 交工程開發1（T39） |

模型：替身。方式：自動＋重現腳本。證據強度：中（疑難排解自跑）。

### 3.2 T42b：H1 修正驗證（feat/postgres-and-seed `054cb039879236598e0b0b02dc874bf63cbf496f`）

| 案例 | 預期 | 實際 | 狀態 | 證據 | 失敗時的處理 |
| --- | --- | --- | --- | --- | --- |
| H1-a 他案成員重用本案成員的鍵匯出 | 404，留 denied 紀錄 | 404 `not_found`；紀錄為本案成員 success＋他案成員 denied（reason=`not_member`） | 通過 | scratchpad 腳本 | — |
| H1-b 同成員同鍵、內容不同 | `version_conflict` | 409 `version_conflict` | 通過 | 同上 | — |
| H1-c 同成員同鍵、內容相同 | 回原紀錄 | 200，回原紀錄 | 通過 | 同上 | — |
| 建立入口先驗成員（objects、decisions、rounds） | 他案成員 404 | 三者皆 404 | 通過 | 同上 | — |
| 建立專案同鍵 | 不回傳別人的專案 | 他案成員得到自己的新專案 | 通過 | 同上 | — |
| 回歸測試 | 全過 | 9 passed | 通過 | `tests/unit/test_exports_and_key_sharing.py` 等 | — |
| 後端全套（記憶體版） | 0 failed | 278 passed、16 skipped | 通過 | `pytest -q`，`.venv-t42v` | — |
| 後端全套（PG） | — | 未跑 | 待定 | 當時唯一的 PG 是工程開發1 正在用的容器；測試夾具會強制刪除重建測試資料庫，故不跑 | 以工程開發1 回報的 294 passed 為準（弱） |

結果：CORE-1、FR-CORE-01／02／08 改回已完成（a31c705）。

### 3.3 T54：在第 5 次整合版驗證 H2 與重跑（8aebf22）

| 案例 | 預期 | 實際 | 狀態 | 證據 | 失敗時的處理 |
| --- | --- | --- | --- | --- | --- |
| 後端全套（記憶體版） | 0 failed | 350 passed、18 skipped | 通過 | `pytest -q`，`.venv-t54` | — |
| 後端全套（PG，獨立容器） | 0 failed | 368 passed、0 skipped | 通過 | 容器 `t54-pg`，跑完移除 | — |
| **H2-d** fields 帶 `project_id`、`idempotency_key`、`user_id`、`model`、`id`、`created_by`，以及 `version`、`usable`、`review_flag`、`retracted`、`schema_version` | 每一個都回 `validation_failed` | 11 個全部 422 `validation_failed`，`param` 指出該欄位；不帶多餘欄位時 201 | 通過 | scratchpad 腳本 | — |
| CMPR-1 快照（feat/cmpr-1 f2fb51f） | 全過 | 361 passed；CMPR 子集 65 passed | 通過 | `git archive` 快照到 scratchpad 執行 | — |

### 3.4 T70：在第 9 次整合版重跑（f1e3e71）

| 案例 | 預期 | 實際 | 狀態 | 證據 | 失敗時的處理 |
| --- | --- | --- | --- | --- | --- |
| 後端全套（記憶體版） | 0 failed | 638 passed、26 skipped | 通過 | `pytest -q`，`.venv-t70` | — |
| 後端全套（PG，獨立容器） | 0 failed | 662 passed、2 skipped（真模型測試） | 通過 | 容器 `t70-pg`，跑完移除 | — |
| PREC 在 PG 上的 API 端到端 | — | **沒有這種自動測試**：PG 只用於儲存層契約與重啟測試；PREC 有一次手動 PG＋真模型端到端（T63 回報，無自動化） | 待定 | 測試檔頭與夾具檢查 | 列入測試策略缺口（WBS 5.1） |

---

## 4. 之後每次整合

複製 §1.3 範本，新增「第 N 次整合」一節；證據強度照 §1.1 判定。**沒有留下輸出或腳本的數字，一律標「弱：只有 PM 回報」**。

### 第 12 次整合

| 欄位 | 內容 |
| --- | --- |
| 整合版 commit | `633ce9b08fca681eca2a14e15b7d80d7e6c172ab` |
| 日期 | 2026-12-21 |
| 操作人 | PM（整合與推送）；疑難排解（T100，在該版的 `git archive` 快照上獨立重跑） |
| 合併的分支 | 7 個，只有文件：PM（根目錄 CLAUDE.md 現況、文件地圖、文件規劃期說明，含 ABLATION 列）、T85（SIT 範本與第 1～11 次補登）、T88（手動測試案例）、T86（元件與 FR 覆蓋對照、MVP 一頁總覽）、T87（工程除錯經驗與 API 總覽）、T90（AI 除錯經驗）、T89（已實作畫面稽核、WBS 依賴圖、demo 隔離步驟） |
| 環境 | Windows 11 Pro 10.0.26200、Python 3.12.10（疑難排解重跑用 `.venv-t70`，以 `PYTHONPATH` 指向快照的 `backend/src`，確認載入的是該版程式）；資料庫：記憶體版（PG 未跑） |
| 模型 | 替身（自動測試）；真模型測試預設略過 |
| 方式 | 自動 |
| 證據強度 | **中**：疑難排解在此版獨立重跑，有指令與數字（下表）；PM 的數字（只動文件、104 份 md 0 斷連結、evals 34／34）沒有留下輸出，為弱。兩邊數字相同 |

| 案例 | 預期 | 實際 | 狀態 | 證據 | 失敗時的處理 |
| --- | --- | --- | --- | --- | --- |
| G1 衝突標記 | 0 | 0 | 通過 | `git grep -E '^(<<<<<<<\|>>>>>>>)( \|$)' 633ce9b` | — |
| G2 後端（記憶體版） | 0 failed | 638 passed、26 skipped | 通過 | 快照 `backend/` 下 `pytest -q` | — |
| G3 後端（PG，獨立容器） | 0 failed | 未跑 | 待定（略過：與第 11 次整合相比，backend、frontend、evals、configs 0 檔變更） | — | 下次有程式變更的整合再跑 |
| G4 lint-imports | 0 broken | 7 kept、0 broken | 通過 | 快照 `backend/` 下 `lint-imports` | — |
| G5 ruff check | 無錯誤 | All checks passed | 通過 | 快照 `backend/` 下 `ruff check .` | — |
| G6 AI 檢查器 | 全過 | 34 passed | 通過 | 快照根目錄 `pytest -q evals/test_checks.py` | — |
| G7 前端建置 | 0 錯誤 | 未跑 | 待定（略過：前端程式與第 9 次整合相同） | `git diff f1e3e71 633ce9b -- frontend` 為空 | — |
| G8 Vitest 連跑 3 次 | 全過 | 未跑 | 待定（略過：同上） | 同上 | — |
| G9 Playwright＋axe | 0 failed | 未跑 | 待定（略過：同上） | 同上 | — |
| G10 文件一致性 | 0 問題 | 相對連結 0 斷（含錨點）、表格欄數 0 不符 | 通過 | 疑難排解的連結與表格檢查腳本（T93 起使用，已用故意放壞的檔案反向驗證） | — |
| G11 H1／H2 回歸 | 與預期相同 | 包含在 G2 的 638 passed 內 | 通過 | 同 G2 | — |
| G12 數字回報 | 已列 | 已列 | 通過 | 本節 | — |

### 第 13 次整合

| 欄位 | 內容 |
| --- | --- |
| 整合版 commit | `33775c9fb0746d319bc568f26bb63b203a75cc63` |
| 日期 | 2026-12-21 |
| 操作人 | PM（整合與推送）；疑難排解（T100，在該版的 `git archive` 快照上獨立重跑） |
| 合併的分支 | 6 個，只有文件：T92（工單 DAG 頁連到 GitHub issues；PM 回報未列，first-parent 紀錄有）、T93（PRD v0.8、BRD v0.6、features 13～29）、T94＋T97（ADR-004 A.12、ADR-011～015）、T95＋T95b（docs/ai 路由與規格）、T96（docs/design 擴充規格、17 IA v0.2）、T98（CLAUDE.md 範圍擴大事實） |
| 環境 | Windows 11 Pro 10.0.26200、Python 3.12.10（疑難排解重跑用 `.venv-t70`，以 `PYTHONPATH` 指向快照的 `backend/src`，確認載入的是該版程式）；資料庫：記憶體版（PG 未跑） |
| 模型 | 替身（自動測試）；真模型測試預設略過 |
| 方式 | 自動 |
| 證據強度 | **中**：疑難排解在此版獨立重跑，有指令與數字（下表）；PM 的數字（docs 斷 0、後端 638 passed／26 skipped、evals 34 passed）沒有留下輸出，為弱。兩邊數字相同 |

| 案例 | 預期 | 實際 | 狀態 | 證據 | 失敗時的處理 |
| --- | --- | --- | --- | --- | --- |
| G1 衝突標記 | 0 | 0 | 通過 | `git grep -E '^(<<<<<<<\|>>>>>>>)( \|$)' 33775c9` | — |
| G2 後端（記憶體版） | 0 failed | 638 passed、26 skipped | 通過 | 快照 `backend/` 下 `pytest -q` | — |
| G3 後端（PG，獨立容器） | 0 failed | 未跑 | 待定（略過：與第 12 次整合相比，backend、frontend、evals、configs 0 檔變更） | — | 下次有程式變更的整合再跑 |
| G4 lint-imports | 0 broken | 7 kept、0 broken | 通過 | 快照 `backend/` 下 `lint-imports` | — |
| G5 ruff check | 無錯誤 | All checks passed | 通過 | 快照 `backend/` 下 `ruff check .` | — |
| G6 AI 檢查器 | 全過 | 34 passed | 通過 | 快照根目錄 `pytest -q evals/test_checks.py` | — |
| G7 前端建置 | 0 錯誤 | 未跑 | 待定（略過：前端程式與第 9 次整合相同） | `git diff f1e3e71 33775c9 -- frontend` 為空 | — |
| G8 Vitest 連跑 3 次 | 全過 | 未跑 | 待定（略過：同上） | 同上 | — |
| G9 Playwright＋axe | 0 failed | 未跑 | 待定（略過：同上） | 同上 | — |
| G10 文件一致性 | 0 問題 | 相對連結 0 斷（含錨點）、表格欄數 0 不符 | 通過 | 疑難排解的連結與表格檢查腳本（T93 起使用，已用故意放壞的檔案反向驗證） | — |
| G11 H1／H2 回歸 | 與預期相同 | 包含在 G2 的 638 passed 內 | 通過 | 同 G2 | — |
| G12 數字回報 | 已列 | 已列 | 通過 | 本節 | — |

> 第 12 次整合 PM 記「104 份 md」，疑難排解在 `docs/` 下數到 103 份；差 1 份可能是計數範圍不同（例如含根目錄檔），不影響「0 斷」的結論，**待確認**。
>
> 兩次整合的後端程式都與第 9 次整合（f1e3e71）相同（`git diff f1e3e71 33775c9 -- backend` 為空）；evals 在第 10 次整合加入 ONPR 檢查，第 11 次只改說明文件，之後 0 檔變更。

### 第 14 次整合

| 欄位 | 內容 |
| --- | --- |
| 整合版 commit | `99c72f193c55832c72b3ad3eb334846894a5076d` |
| 日期 | 2026-12-21 |
| 操作人 | PM（整合與推送）；疑難排解（T106，在該版的 `git archive` 快照上獨立重跑） |
| 合併的分支 | 6 個，只有文件：T99（ADR 流程編排與佇列，docs/adr-orchestration-queue）、T100（含 T100b：PRD／BDD 決定同步、第 12～13 次 SIT，docs/prd-decisions-sync）、T102（0→1 擴大 SRS 與 API 草案）、T103（1→100 擴大 SRS）、T104（畫面決定與原型）、T105（AI 路由決定） |
| 環境 | Windows 11 Pro 10.0.26200、Python 3.12.10（`.venv-t70`，以 `PYTHONPATH` 指向快照的 `backend/src`）；資料庫：記憶體版（PG 未跑） |
| 模型 | 替身（自動測試）；真模型測試預設略過 |
| 方式 | 自動 |
| 證據強度 | **中**：疑難排解在此版獨立重跑，有指令與數字（下表）；PM 的數字（143 份 md 斷 0、後端 638 passed／26 skipped、evals 34、29 個 feature 共 160 個 scenario 可解析）沒有留下輸出，為弱。兩邊數字相同 |

| 案例 | 預期 | 實際 | 狀態 | 證據 | 失敗時的處理 |
| --- | --- | --- | --- | --- | --- |
| G1 衝突標記 | 0 | 0 | 通過 | `git grep -E '^(<<<<<<<\|>>>>>>>)( \|$)' 99c72f1` | — |
| G2 後端（記憶體版） | 0 failed | 638 passed、26 skipped | 通過 | 快照 `backend/` 下 `pytest -q` | — |
| G3 後端（PG，獨立容器） | 0 failed | 未跑 | 待定（略過：與第 13 次整合相比，backend、frontend、evals、configs 0 檔變更） | `git diff 33775c9 99c72f1 -- backend frontend evals configs` 為空 | 下次有程式變更的整合再跑 |
| G4 lint-imports | 0 broken | 7 kept、0 broken | 通過 | 快照 `backend/` 下 `lint-imports` | — |
| G5 ruff check | 無錯誤 | All checks passed | 通過 | 快照 `backend/` 下 `ruff check .` | — |
| G6 AI 檢查器 | 全過 | 34 passed | 通過 | 快照根目錄 `pytest -q evals/test_checks.py` | — |
| G7 前端建置 | 0 錯誤 | 未跑 | 待定（略過：前端程式與第 9 次整合相同） | 同 G3 | — |
| G8 Vitest 連跑 3 次 | 全過 | 未跑 | 待定（略過：同上） | 同上 | — |
| G9 Playwright＋axe | 0 failed | 未跑 | 待定（略過：同上） | 同上 | — |
| G10 文件一致性 | 0 問題 | 相對連結 1278 條 0 斷（含錨點）、表格欄數 0 不符；`docs/` 下 143 份 md；29 個 feature 以 pytest-bdd 解析共 160 個 scenario、0 失敗 | 通過 | 疑難排解的連結與表格檢查腳本；pytest-bdd `FeatureParser` | — |
| G11 H1／H2 回歸 | 與預期相同 | 包含在 G2 的 638 passed 內 | 通過 | 同 G2 | — |
| G12 數字回報 | 已列 | 已列 | 通過 | 本節 | — |
