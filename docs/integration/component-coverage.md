# 元件盤點與需求覆蓋對照（demo 18 個切片）

> **版本:** v0.1 | **更新:** 2026-12-21 | **基準:** 整合版 `royee/adr-work` 1aa4bd5；另以唯讀方式查看 `feat/guide-backend`（6f5265f）、`feat/dlvr-1`（b7d3222，WIP）、`feat/frontend-guide-shell`（136351e，WIP）
>
> **怎麼算的**：FR 清單取自各 SRS §3.4 中屬於本輪 demo 18 個切片的列（共 82 條）；切片狀態以各 SRS 檔頭「切片進度」為準（KICK-1 例外，見 §4）；程式與測試位置以 `git grep` 檢索 FR 編號，**測試沒寫 FR 編號時檢索不到，不代表沒有測試**。測試數以 `pytest --collect-only` 實際收集（1aa4bd5）。本文沒有跑測試，通過與否以各切片的驗收紀錄為準。
> **語域**：§0 給 PM（業務語言）；§1 以後是工程對照。

---

## 0. 結論（給 PM）

**18 個切片目前的狀態**

| 狀態 | 切片數 | 哪些 |
| :--- | :---: | :--- |
| 已有程式並整合、切片已驗收 | 9 | CORE-1、CORE-2、CORE-4、PLAN-1、KICK-1、TRIA-1、PREC-1、REDS-1、CMPR-1 |
| 已有程式、切片還沒驗收 | 1 | CORE-3（失敗重試、地端不可用、預算閘、PARTIAL 狀態；程式有，驗收紀錄沒有） |
| 只在功能分支、還沒整合 | 2 | GUIDE-1（`feat/guide-backend`）、DLVR-1（`feat/dlvr-1`，暫停中的 WIP） |
| 只有文件（規格與 API 草案），還沒寫程式 | 6 | DIRC-1、ONPR-1、HNDF-1、GUIDE-2、GUIDE-3、GUIDE-4 |

**用需求條數看（82 條 FR）**：已實作並整合 44 條；有程式未驗收 4 條；只在分支 10 條；只有文件 24 條。

**白話結論**
- 1→100 路徑：計畫 → 預檢 → 證據判定 → 改版核可 → 複測對照都已經做完；最後一步「交付與匯出」在分支上做到一半、暫停中。
- 0→1 路徑：研究設定和證據判定做完了；**方向決策、地端分析、交接三步都還只有文件**，是 0→1 走不完整的主因。
- AI 管家：後端第一個切片在分支上，前端外殼在分支上（有 1 個端到端測試失敗）；其餘三個切片只有文件。
- BDD 情境：53 個中有 22 個已綁成自動測試，31 個還沒綁（§3.2）。
- 程式與文件不一致的地方有 10 項（§4），多數是文件規劃期已定案、程式還沒跟上的契約，要等「開始開發程式碼」後一起改。

---

## 1. 元件對照

### 1.1 後端 `backend/src/insightdock/`

| 元件 | 職責 | 對應 SRS | 整合版狀態 |
| :--- | :--- | :--- | :--- |
| `core/contracts/` | 資料契約（ADR-004 附錄 A）：信封、專案、計畫、證據、決策、比較、交付、預檢報告、紀錄 | 全部 | 有 |
| `core/versioning.py` | 不可變版本、建立層冪等、計算結果入口 `computed`、系統寫入 | CORE（FR-CORE-05、08） | 有 |
| `core/access.py`、`projects.py` | 專案隔離、建立專案與成員 | CORE（FR-CORE-01） | 有 |
| `core/runs.py` | 非同步任務狀態機、把關點暫停與恢復、卡住重排 | CORE（FR-CORE-09、10、14、16） | 有 |
| `core/decisions.py` | 決策紀錄、舊版核可阻擋、核可狀態推算 | CORE（FR-CORE-06、07） | 有 |
| `core/rounds.py` | 輪次 | CORE | 有 |
| `core/requirements.py` | 需求回查鏈、標為正式 | CORE（FR-CORE-04） | 有 |
| `core/retraction.py`、`exports.py`、`audit.py` | 證據撤回與待複核、匯出閘、稽核紀錄 | CORE（FR-CORE-02、15；NFR-02） | 有 |
| `core/model_gateway.py` | 唯一的模型入口：依資料標籤路由、用量紀錄、預算閘 | CORE（FR-CORE-11～13） | 有 |
| `core/api.py` | CORE 的 HTTP 端點 | CORE | 有 |
| `modules/plan` | 測試計畫 | PLAN | 有 |
| `modules/kick` | 0→1 研究設定 | KICK | 有 |
| `modules/tria` | 真人證據與判定 | TRIA | 有 |
| `modules/prec` | AI 預檢（Worker 任務、操作紀錄、檢查器） | PREC | 有 |
| `modules/reds` | 改版方案與核可 | REDS | 有 |
| `modules/cmpr` | v1／v2 對照與採用決策 | CMPR | 有 |
| `modules/dlvr` | 交付草稿與匯出 | DLVR | 空殼（實作在 `feat/dlvr-1`） |
| `modules/guide` | AI 管家、階段軌 | GUIDE | 不存在（實作在 `feat/guide-backend`） |
| `modules/dirc`、`onpr`、`hndf` | 方向決策、地端分析、交接 | DIRC、ONPR、HNDF | 空殼 |
| `platform/memory`、`db`、`jobs`、`llm` | 記憶體替身、PostgreSQL、任務表、LiteLLM | （基礎設施） | 有 |
| `main.py`、`worker.py`、`seed_loader.py` | 組裝、Worker、種子載入 | — | 有 |

### 1.2 前端 `frontend/src/`

| 元件 | 職責 | 對應 SRS | 狀態 |
| :--- | :--- | :--- | :--- |
| `features/project` | 專案清單、建立、切換帳號 | CORE | 整合版有 |
| `features/plan` | 測試計畫表單與查閱 | PLAN | 整合版有 |
| `features/tria` | 證據登錄與判定 | TRIA | 整合版有 |
| `features/reds` | 改版方案與核可 | REDS | 整合版有 |
| `features/guide` | AI 管家面板、階段軌、「AI 建議、某人確認」標示 | GUIDE | 只在 `feat/frontend-guide-shell`（WIP） |
| `shared/` | 共用元件、冪等鍵、文案 | — | 整合版有 |
| `e2e/` | 端到端：plan-1、one-to-hundred、zero-to-one-evidence（共 4 個測試）；分支另有 guide.spec（7 個，1 個失敗） | — | 整合版 4 個 |

整合版前端沒有 KICK、PREC、CMPR、DIRC、ONPR、HNDF、DLVR 的畫面。

### 1.3 AI 評估 `evals/`

| 元件 | 職責 | 對應 |
| :--- | :--- | :--- |
| `checks/*` | 各模組 AI 輸出檢查器：PREC、CORE、DIRC、DLVR、GUIDE、ONPR、REDS | 各 SRS §4 的 AI 指標 |
| `data/`、`recordings/` | 評估資料、好／壞輸出、錄製的模型輸出 | — |
| `run_eval.py`、`classify_eval.py`、`test_checks.py` | 執行評估、管家拒絕分類評估、檢查器自我測試 | GUIDE、全部 |

### 1.4 測試數量（`pytest --collect-only`，1aa4bd5）

| 層 | 數量 |
| :--- | ---: |
| unit | 342 |
| integration | 223 |
| contract（含 PostgreSQL 契約） | 56 |
| bdd | 26 |
| nfr | 6 |
| **合計** | **653** |

PostgreSQL 契約測試需要 `TEST_DATABASE_URL`，沒設定時略過（整合驗證紀錄：PG 662 passed、非 PG 638 passed／26 skipped，見 PM 整合紀錄）。前端 Vitest 檔 5 個、E2E 4 個測試。

---

## 2. 覆蓋總表（82 條 FR）

圖例：✅ 已實作並整合／🟡 有程式、切片未驗收／🔵 只在分支／⬜ 只有文件。路徑中 `t/`＝`backend/tests/`、`fe/`＝`frontend/`。

| FR | 切片 | 程式位置（整合版，依 FR 編號檢索） | 測試（依 FR 編號檢索） | 狀態 |
| :--- | :--- | :--- | :--- | :--- |
| FR-CORE-01 | CORE-1 | `core/access.py` | 分支： | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-CORE-02 | CORE-1 | `core/access.py`、`core/contracts/delivery.py`、`core/exports.py` | 分支： | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-CORE-03 | CORE-1 | `core/versioning.py`、`modules/tria/rules.py` | 分支： | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-CORE-04 | CORE-2 | `core/contracts/delivery.py`、`core/requirements.py` | 分支： | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-CORE-05 | CORE-2 | `core/contracts/project.py`、`core/versioning.py` | `t/bdd/steps/test_01_core_rounds_and_versions.py` | ✅ 已實作並整合 |
| FR-CORE-06 | CORE-2 | `core/decisions.py` | `t/bdd/steps/test_04_redesign_proposal_approval.py` | ✅ 已實作並整合 |
| FR-CORE-07 | CORE-2 | — | — | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-CORE-08 | CORE-1 | `core/runs.py` | 分支： | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-CORE-09 | CORE-1 | — | — | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-CORE-10 | CORE-3 | `core/runs.py` | `t/unit/test_core3.py` | 🟡 有程式、切片未驗收 |
| FR-CORE-11 | CORE-1 | `core/model_gateway.py` | 分支： | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-CORE-12 | CORE-3 | `core/model_gateway.py` | `t/unit/test_core3.py` | 🟡 有程式、切片未驗收 |
| FR-CORE-13 | CORE-3 | `core/errors.py`、`core/model_gateway.py` | `t/unit/test_core3.py` | 🟡 有程式、切片未驗收 |
| FR-CORE-14 | CORE-2 | `core/runs.py` | `t/unit/test_run_gate.py` | ✅ 已實作並整合 |
| FR-CORE-15 | CORE-4 | `core/api.py`、`core/errors.py`、`core/exports.py`… | `t/unit/test_retraction.py` | ✅ 已實作並整合 |
| FR-CORE-16 | CORE-3 | `core/runs.py` | `t/unit/test_core3.py` | 🟡 有程式、切片未驗收 |
| FR-KICK-01 | KICK-1 | `modules/kick/__init__.py` | `t/integration/test_kick_api.py` | ✅ 已實作並整合 |
| FR-KICK-02 | KICK-1 | — | — | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-KICK-03 | KICK-1 | — | — | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-KICK-04 | KICK-1 | — | — | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-KICK-05 | KICK-1 | `modules/kick/rules.py`、`modules/kick/service.py` | `t/integration/test_kick_api.py` | ✅ 已實作並整合 |
| FR-PLAN-01 | PLAN-1 | `modules/plan/__init__.py`、`modules/plan/service.py`、`fe/src/features/plan/pages/S5PlanFormPage.tsx` | `t/integration/test_plan_api.py` | ✅ 已實作並整合 |
| FR-PLAN-02 | PLAN-1 | `fe/src/features/plan/pages/S6PlanViewPage.tsx`、`fe/src/features/plan/plan.test.tsx` | `t/integration/test_plan_api.py`、`fe/src/features/plan/plan.test.tsx` | ✅ 已實作並整合 |
| FR-PLAN-03 | PLAN-1、PLAN-2 | `modules/plan/rules.py` | `t/integration/test_plan_api.py`、`t/unit/test_plan_rules.py` | ✅ 已實作並整合 |
| FR-PREC-01 | PREC-1 | `modules/prec/__init__.py`、`modules/prec/service.py` | `t/integration/test_prec_api.py` | ✅ 已實作並整合 |
| FR-PREC-02 | PREC-1 | — | — | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-PREC-03 | PREC-1 | `modules/prec/api.py` | `t/integration/test_prec_api.py` | ✅ 已實作並整合 |
| FR-PREC-04 | PREC-1 | — | — | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-PREC-05 | PREC-1 | — | — | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-PREC-06 | PREC-1 | `modules/prec/trace.py` | `t/integration/test_prec_api.py`、`t/unit/test_prec_trace.py` | ✅ 已實作並整合 |
| FR-TRIA-01 | TRIA-1 | `modules/tria/__init__.py`、`modules/tria/service.py`、`fe/src/features/tria/components/RegisterEvidenceDialog.tsx`… | `t/bdd/steps/test_03_human_evidence_triage.py`、`t/integration/test_tria_api.py`、`fe/src/features/tria/tria.test.tsx` | ✅ 已實作並整合 |
| FR-TRIA-02 | TRIA-1 | — | — | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-TRIA-03 | TRIA-1 | — | — | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-TRIA-04 | TRIA-1 | `fe/src/features/tria/components/RegisterEvidenceDialog.tsx` | 分支： | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-TRIA-05 | TRIA-1 | `modules/tria/service.py`、`fe/src/features/tria/pages/T1EvidencePage.tsx`、`fe/src/features/tria/pages/T3JudgmentPage.tsx`… | `t/bdd/steps/test_03_human_evidence_triage.py`、`t/integration/test_tria_api.py`、`fe/src/features/tria/tria.test.tsx` | ✅ 已實作並整合 |
| FR-TRIA-06 | TRIA-1 | — | — | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-TRIA-07 | TRIA-1 | `core/contracts/evidence.py`、`fe/src/api/schema.gen.ts` | `t/bdd/steps/test_03_human_evidence_triage.py`、`t/integration/test_tria_api.py`、`t/unit/test_tria_service.py` | ✅ 已實作並整合 |
| FR-DIRC-01 | DIRC-1 | — | — | ⬜ 只有文件 |
| FR-DIRC-02 | DIRC-1 | — | — | ⬜ 只有文件 |
| FR-DIRC-03 | DIRC-1 | — | — | ⬜ 只有文件 |
| FR-ONPR-01 | ONPR-1 | — | — | ⬜ 只有文件 |
| FR-ONPR-02 | ONPR-1 | — | — | ⬜ 只有文件 |
| FR-ONPR-03 | ONPR-1 | — | — | ⬜ 只有文件 |
| FR-ONPR-04 | ONPR-1 | — | — | ⬜ 只有文件 |
| FR-REDS-01 | REDS-1 | `modules/reds/__init__.py`、`modules/reds/errors.py`、`modules/reds/rules.py`… | `t/integration/test_reds_api.py`、`fe/src/features/reds/reds.test.tsx` | ✅ 已實作並整合 |
| FR-REDS-02 | REDS-1 | `modules/reds/service.py`、`fe/src/features/reds/reds.test.tsx` | `fe/src/features/reds/reds.test.tsx` | ✅ 已實作並整合 |
| FR-REDS-03 | REDS-1 | `modules/cmpr/errors.py`、`modules/cmpr/service.py`、`fe/src/features/reds/pages/R3ProposalPage.tsx` | `t/bdd/steps/test_04_reds_proposal_approval.py`、`t/integration/test_cmpr_api.py` | ✅ 已實作並整合 |
| FR-REDS-04 | REDS-1 | 分支： | `t/integration/test_reds_api.py` | ✅ 已實作並整合 |
| FR-REDS-05 | REDS-1 | `modules/reds/api.py`、`fe/src/api/schema.gen.ts` | 分支： | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-CMPR-01 | CMPR-1 | `modules/cmpr/__init__.py` | `t/integration/test_cmpr_api.py` | ✅ 已實作並整合 |
| FR-CMPR-02 | CMPR-1 | — | — | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-CMPR-03 | CMPR-1 | — | — | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-CMPR-04 | CMPR-1 | — | — | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-CMPR-05 | CMPR-1 | 分支： | `t/integration/test_cmpr_api.py` | ✅ 已實作並整合 |
| FR-CMPR-11 | CMPR-1 | `modules/cmpr/service.py` | 分支： | ✅ 已實作並整合（測試未標 FR 編號，以切片驗收為據） |
| FR-DLVR-01 | DLVR-1 | 分支：`modules/dlvr/__init__.py`、`modules/dlvr/checks.py` | 分支：`t/integration/test_dlvr_api.py` | 🔵 只在分支：feat/dlvr-1（WIP，整個 DLVR-1 切片在分支上實作中） |
| FR-DLVR-02 | DLVR-1 | — | — | 🔵 只在分支：feat/dlvr-1（WIP，整個 DLVR-1 切片在分支上實作中） |
| FR-DLVR-03 | DLVR-1 | — | — | 🔵 只在分支：feat/dlvr-1（WIP，整個 DLVR-1 切片在分支上實作中） |
| FR-DLVR-04 | DLVR-1 | 分支：`modules/dlvr/checks.py`、`modules/dlvr/service.py` | 分支：`t/integration/test_dlvr_api.py` | 🔵 只在分支：feat/dlvr-1（WIP，整個 DLVR-1 切片在分支上實作中） |
| FR-DLVR-05 | DLVR-1 | 分支：`modules/dlvr/service.py` | 分支：`t/bdd/steps/test_06_deliverables_draft.py`、`t/integration/test_dlvr_api.py` | 🔵 只在分支：feat/dlvr-1（WIP，整個 DLVR-1 切片在分支上實作中） |
| FR-DLVR-06 | DLVR-1 | — | — | 🔵 只在分支：feat/dlvr-1（WIP，整個 DLVR-1 切片在分支上實作中） |
| FR-HNDF-01 | HNDF-1 | — | — | ⬜ 只有文件 |
| FR-HNDF-02 | HNDF-1 | — | — | ⬜ 只有文件 |
| FR-HNDF-03 | HNDF-1 | — | — | ⬜ 只有文件 |
| FR-GUIDE-01 | GUIDE-1 | 分支：`modules/guide/stage.py` | 分支：`t/guide/test_stage_api.py`、`t/guide/test_stage_rules.py` | 🔵 只在分支：feat/guide-backend（GUIDE-1 切片在分支上） |
| FR-GUIDE-02 | GUIDE-1 | 分支：`modules/guide/api.py` | 分支： | 🔵 只在分支：feat/guide-backend（GUIDE-1 切片在分支上） |
| FR-GUIDE-03 | GUIDE-1 | — | — | 🔵 只在分支：feat/guide-backend（GUIDE-1 切片在分支上） |
| FR-GUIDE-04 | GUIDE-1 | 分支： | 分支：`t/guide/test_stage_api.py` | 🔵 只在分支：feat/guide-backend（GUIDE-1 切片在分支上） |
| FR-GUIDE-05 | GUIDE-2 | — | — | ⬜ 只有文件 |
| FR-GUIDE-06 | GUIDE-2 | — | — | ⬜ 只有文件 |
| FR-GUIDE-07 | GUIDE-2 | — | — | ⬜ 只有文件 |
| FR-GUIDE-08 | GUIDE-2 | — | — | ⬜ 只有文件 |
| FR-GUIDE-09 | GUIDE-2 | — | — | ⬜ 只有文件 |
| FR-GUIDE-10 | GUIDE-2 | — | — | ⬜ 只有文件 |
| FR-GUIDE-11 | GUIDE-3 | — | — | ⬜ 只有文件 |
| FR-GUIDE-12 | GUIDE-3 | — | — | ⬜ 只有文件 |
| FR-GUIDE-13 | GUIDE-3 | — | — | ⬜ 只有文件 |
| FR-GUIDE-14 | GUIDE-4 | — | — | ⬜ 只有文件 |
| FR-GUIDE-15 | GUIDE-4 | — | — | ⬜ 只有文件 |
| FR-GUIDE-16 | GUIDE-4 | — | — | ⬜ 只有文件 |
| FR-GUIDE-17 | GUIDE-4 | — | — | ⬜ 只有文件 |
| FR-GUIDE-18 | GUIDE-4 | — | — | ⬜ 只有文件 |

---

## 3. 缺口

### 3.1 需求有、程式沒做

| 範圍 | 缺什麼 | 影響 |
| :--- | :--- | :--- |
| DIRC-1 | 方向決策頁、AI 分類、記錄決策 | 0→1 走不到「推進／轉向」 |
| ONPR-1 | 指定走地端、地端分析、人工研判 | 機敏資料的示範情境無法操作 |
| HNDF-1 | 交接開新 1→100 專案（HandoffRecord） | 0→1 接不到 1→100 |
| DLVR-1 | 只在 WIP 分支（PG 測試未跑、第 3 個反向驗證未完成） | 1→100 最後一步不完整 |
| GUIDE-1～4 | GUIDE-1 只在分支、未綁 BDD；GUIDE-2～4 只有文件 | AI 管家只能部分示範 |
| CORE-3 | 程式有，切片驗收紀錄沒有 | 失敗與預算情境尚未正式驗收 |
| 前端 | KICK、PREC、CMPR、DIRC、ONPR、HNDF、DLVR 沒有畫面 | 示範要靠 API 或尚未存在的畫面 |

### 3.2 沒有綁成自動測試的 BDD Scenario（31／53）

| feature | 未綁的 Scenario |
| :--- | :--- |
| 01 計畫 | 資料不完整時先存草稿 |
| 03 證據判定 | 新增 AI 未找到的問題 |
| 04 改版方案 | 設計師編輯 AI 草擬的建議 |
| 05 對照 | 無法判定時記錄補測；未改善時決策報告保留結果與限制；v2 出現新問題時決策報告一併記錄 |
| 06 交付 | 產生可編輯的交付草稿（只在 `feat/dlvr-1` 綁）；正式改版 PRD 的需求可逐項回查；匯出 Markdown 與 CSV；未達標時只能匯出決策報告 |
| 08 0→1 啟動 | 加入具來源的資料 |
| 09 方向決策 | 全部 4 個 |
| 10 影音片段 | 全部 4 個（CLIP 本輪延後，預期如此） |
| 11 交接 | 全部 4 個 |
| 12 AI 管家 | 全部 8 個（`feat/guide-backend` 也沒有綁） |

部分 Scenario 屬於非 demo 切片（如 01 的草稿屬 PLAN-2、05 後兩個屬 CMPR-2 以後），未綁是範圍內的正常狀態；**demo 切片內仍未綁的是 09、11、12 全部與 06 的前兩個**。

---

## 4. 衝突（程式與 ADR、SRS、草案不一致）

| # | 不一致 | 程式現況 | 文件要求 | 處理 |
| :--- | :--- | :--- | :--- | :--- |
| 1 | KICK-1 狀態 | 程式已整合（bff3997，FR-KICK-01～05、08、09） | SRS 檔頭寫「KICK-1：未開始」 | 疑難排解更新 SRS 進度（需附驗收證據） |
| 2 | HNDF 帶入項位置 | `Round.carried_items`、`Project.source_project_ref` 是一般欄位（`core/contracts/project.py`） | ADR-004 A.11：改放 HandoffRecord，`source_project_ref` 為系統欄位 | 開發期改 |
| 3 | 通用決策端點 | `POST /projects/{id}/decisions` 仍可寫入（`core/api.py:315`） | A.11：通用端點只讀 | 開發期改 |
| 4 | Evidence 系統欄位 | `system_fields`={usable, retracted}；`retracted` 可經 `computed` 寫入 | A.1：`retracted` 只能經撤回流程；修正在 `feat/guide-backend`（3775a1a），整合版未含 | 整合 guide-backend 時解決 |
| 5 | Evidence 來源 | 沒有 `derived_from`；`analysis_mode`、`analysis_source` 是一般欄位 | A.11：新增 `derived_from`，三者皆為系統欄位 | 開發期改 |
| 6 | Run 失敗原因 | 只有文字 `error_reason` | A.11：加機器可讀 `error_code` | 開發期改 |
| 7 | TaskType | 只有 `precheck`、`onprem_analysis` | A.7／A.11：加 `generate_deliverables`（在 `feat/dlvr-1`）、`direction_classify` | 開發期改 |
| 8 | `source_proposal_ref` | 契約沒有（只在 ADR） | A.10：KickoffSetup、TestPlan、Deliverable 的系統欄位 | 開發期改（隨 GUIDE 套用） |
| 9 | 受限制內容比對 | `evals/checks/ONPR-check_output.py` 用連續 8 字 | ADR-008：改 6 字、共用模組 | 開發期改 |
| 10 | 對話刪除 | `feat/guide-backend` 草案已對齊（6f5265f），程式未確認 | ADR-010 U1 修訂：本人可刪、軟刪清內容 | 審查 guide-backend 時確認 |

> 註：第 2～9 項的 ADR 修改多在本機分支（T78、T81），尚未整合；整合後本表以整合版為準重算。
