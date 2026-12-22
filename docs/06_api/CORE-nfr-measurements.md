# CORE NFR 量測紀錄（demo）

> **版本:** v0.1 | **量測日:** 2026-12-21 | **狀態:** 草稿（T64）| **語域:** L3
>
> 對應 [SRS 00-CORE](../18_srs/00-CORE-core-shared-capabilities.md) §5（NFR-CORE-01~07）與 §6.1 G4。紀錄位置原為「待確認」（SRS §6.2 #9），本檔先放在 API 草案旁；PM 若要換位置，搬檔即可。
>
> **怎麼重跑**：`pytest tests/nfr -s`（`backend/` 下）。PostgreSQL 的項目需要 `TEST_DATABASE_URL`（見 backend/README）。數字會隨機器浮動，門檻判定才是通過條件。

## 環境與限制（先講清楚）

* Windows 11、Python 3.12.10、PostgreSQL 16（docker）、FastAPI TestClient。
* **進程內量測**：請求不經網路與瀏覽器，量的是後端處理時間；瀏覽器端與前端渲染沒量。
* 規模是暫定：**2 位成員同時操作、單案 20 筆證據、P95 ≤ 2 秒**（PRD §4.5 標「待確認」，數值沒有來源，不編造）。
* 「啟動預檢」的回應：PREC 還沒實作，量的是「啟動任務（create_run）受理」這一段，不是預檢本身。
* 模型是替身，沒有量真的模型延遲（真的 Ollama 首次呼叫約 9 秒，見 T52 回報；那是模型推論時間，不在 P95 一般查詢範圍）。

## 結果

| ID | 量什麼 | 通過條件（SRS §5） | 實測 | 結果 | 測試 |
| --- | --- | --- | --- | --- | --- |
| NFR-CORE-01 | 專案隔離 | 他案成員的讀取、修改、匯出成功次數 0；本專案成員可完成 | 他案成員對專案丙發 16 個操作（10 讀、5 修、1 匯出）**成功 0 次**；本專案成員讀 10／修 4（1 個修改因設計被擋：撤回不存在的對象）／匯出 1 次成功 | 通過 | `test_nfr01_outsider_has_zero_successes_and_members_can_work` |
| NFR-CORE-02 | 地端資料邊界 | 地端執行、失敗、重試情境，機敏內容送外部 0 次 | 注入測試（外部路徑真的開著）＋地端停機＋重試：外部呼叫 0；AI-CORE-01 檢查器 exit 0，反向驗證 exit 1 | 通過（T52） | `tests/unit/test_core3.py` |
| NFR-CORE-03 | 處理紀錄衛生 | 日誌與用量紀錄不含受限制內容 | 3 段受限制內容經分析、失敗、重試流程後，檢查呼叫紀錄 3 筆、run 3 筆、操作紀錄、匯出、撤回與日誌：**出現 0 次**。抽查樣本數沒有來源，這裡是「全量檢查這次產生的紀錄」 | 通過 | `test_nfr03_no_restricted_content_in_any_record`、`test_audit.py` |
| NFR-CORE-04 | 重複送出 | 只產生一份結果 | 建立層、任務層、寫入層、匯出、撤回都有並行測試，記憶體與 PostgreSQL 各一組（8 執行緒） | 通過 | `tests/contract/test_repository_contract.py`、`test_runs.py` |
| NFR-CORE-05 | 舊版核可與服務重啟 | 舊版核可被擋；重啟後紀錄可查；決策與匯出可查操作者、時間、版本、結果 | 重啟（關連線池、換新服務實例、同一個 PostgreSQL）後查回：專案、成員、物件、決策（bob／approved／對象版本）、匯出、被拒紀錄、未完成的 run。舊版核可被擋見 FR-CORE-07 測試 | 通過 | `test_nfr05_records_survive_a_restart`、`test_decisions.py` |
| NFR-CORE-06 | 效能 | 一般查詢與啟動任務 P95 ≤ 2 秒（暫定） | 記憶體：查詢 n=80 P95 15 ms、受理 n=10 P95 12 ms。PostgreSQL：查詢 n=80 中位數 20 ms、**P95 25 ms**、最大 28 ms；受理 n=10 P95 23 ms | 通過（門檻暫定） | `test_nfr06_*` |
| NFR-CORE-07 | 狀態透明與成本控制 | 顯示狀態與逾時原因；記錄用量、耗時、成本；達預算停止新增計費、人工流程可繼續 | 三個任務：DONE、DONE、BLOCKED_BUDGET（原因寫在 progress：本案模型用量已達預算上限）；每次呼叫有路徑、用量、耗時、成本；人工流程照常（BDD 07） | 通過 | `test_nfr07_*`、`test_core3.py` |

## 沒有量到的

* 瀏覽器（桌面 Chrome／Edge）與繁體中文畫面：前端另量。
* 多案件、行動裝置：PRD §4.4 不驗收。
* 真的預檢（PREC）的回應時間：PREC 實作後補。
* 預算數值（Q-005）、逾時值與重試上限（ADR-006）仍待確認；測試用的是測試門檻。
