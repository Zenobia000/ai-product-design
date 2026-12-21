# InsightDock｜BDD 行為驅動情境指南

> **版本:** v0.7 | **更新:** 2026-12-21 | **狀態:** 規劃草稿，happy path 為主
>
> 對應文件：[PRD](./02_project_brief_and_prd.md)（US-001～US-029、NFR-01～03）、[BRD](./01_business_requirements.md)（BR-01～BR-08）。
> 語域：本文屬 L2 橋接語言。場景以業務語言書寫，不寫畫面元素與實作細節；欄位、介面等工程細節留給 06 之後的文件。

---

## 1. 使用說明

### 1.1 Gherkin 語法速查

| 關鍵字 | 用途 |
| :--- | :--- |
| `Feature` | 高層次功能，對應 PRD 的一則使用者故事（US） |
| `Scenario` | 具體業務場景／驗收案例 |
| `Given` / `When` / `Then` / `And` / `But` | 前置狀態／使用者操作／預期結果／連接步驟 |
| `Background` | 同一 Feature 內所有 Scenario 共用的前置步驟 |
| `Scenario Outline` + `Examples` | 參數化多組資料 |

### 1.2 標籤約定

| 標籤 | 意義 |
| :--- | :--- |
| `@happy-path` | 正常流程（雛形期優先驗收） |
| `@sad-path` | 少量必要的失敗路徑（如地端不可用、人數不足） |
| `@edge-case` | 邊界情況 |
| `@smoke-test` | 最小冒煙驗收，每次部署後優先跑的核心正常流程 |
| `@US-xxx` `@BR-xx` `@NFR-xx` | 追溯編號，供回查 PRD／BRD。`@US`、`@BR` 標在 Feature 層；`@NFR` 標在實際驗證該營運要求的 Scenario 層 |

### 1.3 角色對照（業務詞 → 本文用語）

| 角色 | 職責（取自 PRD §1） |
| :--- | :--- |
| 研究員 | UX 研究員，登錄與判讀證據 |
| 設計師 | 準備初版或改版原型 |
| PM | 核可方向、版本、驗收條件及交付 |
| 資料負責人 | 設定資料使用、保存與交付權限 |
| 團隊成員 | 上列任一專案角色，用於不分角色的操作（如建立專案、回看決策） |
| 專家（外部填答者） | 系統外的人，以研究員自行轉交的免註冊連結填專家問卷（平台不代寄 Email）；回覆算可用真人證據；身分與資料保存待確認（PRD Q-010） |
| 旁聽者 | 旁聽真人訪談的人，只看得到遮蔽後的逐字稿（US-023） |
| 持有分享連結的人 | 以唯讀連結檢視結案交付的人，只能看、不能改（US-028） |

### 1.4 Feature 總覽與追溯

| # | Feature | 對應 US | 對應 BR | 相關 NFR |
| :--- | :--- | :--- | :--- | :--- |
| 01 | [建立原型與測試計畫](./03_bdd/features/01-project-and-test-plan.feature) | US-001 | BR-01、BR-02 | NFR-02 |
| 02 | [AI 預檢候選問題](./03_bdd/features/02-ai-precheck.feature) | US-002 | BR-01、BR-02 | NFR-02、NFR-03 |
| 03 | [整理真人觀察與證據判定](./03_bdd/features/03-human-evidence-triage.feature) | US-003 | BR-02、BR-04、BR-06 | NFR-01 |
| 04 | [改版方案提交與 PM 核可](./03_bdd/features/04-redesign-proposal-approval.feature) | US-004 | BR-02、BR-03 | NFR-02 |
| 05 | [v1/v2 對照與採用判定](./03_bdd/features/05-v1-v2-comparison-decision.feature) | US-005 | BR-02 | NFR-02 |
| 06 | [交付物與匯出](./03_bdd/features/06-deliverables-export.feature) | US-006 | BR-01、BR-02、BR-03、BR-07 | NFR-01、NFR-02 |
| 07 | [機敏資料地端分析](./03_bdd/features/07-onprem-sensitive-analysis.feature) | US-007 | BR-01、BR-04 | NFR-01、NFR-03 |
| 08 | [0→1 啟動](./03_bdd/features/08-zero-to-one-kickoff.feature) | US-008 | BR-01、BR-06 | — |
| 09 | [方向核可與首個原型](./03_bdd/features/09-direction-approval-first-prototype.feature) | US-009 | BR-03、BR-06 | NFR-02 |
| 10 | [證言與影片精華片段](./03_bdd/features/10-highlight-clip-delivery.feature)（2026-12-21 改排進本輪，PRD D-005；原 D-003 延後） | US-010 | BR-01、BR-04、BR-07 | NFR-01、NFR-02 |
| 11 | [0→1 接 1→100 與上線後迭代](./03_bdd/features/11-zero-to-hundred-handoff.feature) | US-011 | BR-02、BR-03、BR-06、BR-08 | NFR-02 |
| 12 | [AI 管家與階段軌](./03_bdd/features/12-ai-guide.feature)（範圍變更，PRD D-004） | US-012 | BR-01、BR-03、BR-04、BR-06 | NFR-01、NFR-02 |
| 13 | [對話式建立專案](./03_bdd/features/13-conversational-project-setup.feature)（範圍擴大，PRD D-005） | US-013 | BR-01、BR-06 | NFR-01、NFR-02 |
| 14 | [AI 一次一題反問補齊需求草稿](./03_bdd/features/14-ai-guided-requirement-draft.feature)（範圍擴大，PRD D-005） | US-014 | BR-01、BR-06 | NFR-01、NFR-02 |
| 15 | [社群痛點收集與分群](./03_bdd/features/15-community-pain-points.feature)（範圍擴大，PRD D-005） | US-015 | BR-01、BR-06 | NFR-01、NFR-02 |
| 16 | [AI 人設正反辯論](./03_bdd/features/16-persona-debate.feature)（範圍擴大，PRD D-005） | US-016 | BR-06 | NFR-02 |
| 17 | [競品缺口與專家問卷](./03_bdd/features/17-competitor-gap-expert-survey.feature)（範圍擴大，PRD D-005） | US-017 | BR-01、BR-06 | NFR-01、NFR-02 |
| 18 | [專家問卷結果統計與證言回查](./03_bdd/features/18-expert-survey-results.feature)（範圍擴大，PRD D-005） | US-018 | BR-01、BR-06 | NFR-02 |
| 19 | [產品概念書](./03_bdd/features/19-product-concept-brief.feature)（範圍擴大，PRD D-005） | US-019 | BR-03、BR-06 | NFR-02、NFR-03 |
| 20 | [自動產生可互動原型](./03_bdd/features/20-auto-prototype.feature)（範圍擴大，PRD D-005） | US-020 | BR-03 | NFR-02、NFR-03 |
| 21 | [AI 受測人設](./03_bdd/features/21-ai-test-personas.feature)（範圍擴大，PRD D-005） | US-021 | BR-02 | NFR-01 |
| 22 | [AI 內測視覺化](./03_bdd/features/22-ai-pretest-visualization.feature)（範圍擴大，PRD D-005） | US-022 | BR-02 | NFR-02 |
| 23 | [真人主訪的 AI 副手](./03_bdd/features/23-interview-ai-copilot.feature)（範圍擴大，PRD D-005） | US-023 | BR-04、BR-07 | NFR-01、NFR-02 |
| 24 | [轉錄與去識別化](./03_bdd/features/24-transcription-deidentification.feature)（範圍擴大，PRD D-005） | US-024 | BR-04、BR-07 | NFR-01、NFR-03 |
| 25 | [初測報告](./03_bdd/features/25-first-test-report.feature)（範圍擴大，PRD D-005） | US-025 | BR-02、BR-07 | — |
| 26 | [複測對照擴充](./03_bdd/features/26-retest-comparison-extended.feature)（範圍擴大，PRD D-005） | US-026 | BR-02 | NFR-02 |
| 27 | [決策紀錄回看](./03_bdd/features/27-decision-record-review.feature)（範圍擴大，PRD D-005） | US-027 | BR-02、BR-03、BR-06 | NFR-02 |
| 28 | [結案交付分享與上線成效](./03_bdd/features/28-closeout-share-link.feature)（範圍擴大，PRD D-005） | US-028 | BR-03、BR-07、BR-08 | NFR-01 |
| 29 | [頁面外框、儲存狀態與版本紀錄](./03_bdd/features/29-app-shell-save-and-versions.feature)（範圍擴大，PRD D-005） | US-029 | BR-01、BR-03 | NFR-02 |

> 本文暫不涵蓋 BR-05（採購意願，屬商業驗證，非產品行為）。
> 各 Feature 的 `.feature` 檔位於 [`03_bdd/features/<slug>.feature`](./03_bdd/features/)，每個 Feature 一個檔。

---

## 2. 共用前置（各 Feature 的 Background 引用）

- 專案已建立，成員依職責（研究員、設計師、PM、資料負責人）加入。
- 測試環境為桌面 Chrome／Edge、繁體中文（NFR-03）。

---

## 3. Feature 場景

場景拆為每個 Feature 一個檔，見上方總覽表連結，或直接瀏覽 [`03_bdd/features/`](./03_bdd/features/)。

---

## 4. 待確認事項

| 項目 | 說明 | 狀態 |
| :--- | :--- | :--- |
| `.feature` 拆檔 | 已拆為 `03_bdd/features/*.feature`；是否接 Cucumber／pytest-bdd 等執行器待定 | 已拆檔，執行器待確認 |
| 數值門檻 | NFR-03 的 2 秒 P95、20 筆證據、2 人同時操作為暫定規模（PRD §4.5），本文場景不寫死數字 | 待確認 |
| 預檢失敗的重試上限 | 來源未規定次數 | 待確認 |
| 進入 1→100 需要哪些 0→1 項目為必帶 | PRD 只列範例 | 待確認 |
| AI 面板內的決策按鈕 | 可以放；按下後須二次確認，記錄者是按下的人（PRD Q-007）。場景見 Feature 12、17、29 | 已決（使用者 2026-12-21） |
| AI 角色名 | 照設計稿採用研究大師、設計大師、開發大師，名稱後加「（AI）」（PRD Q-008）。場景見 Feature 29 | 已決（使用者 2026-12-21） |
| 可用真人證據的範圍 | 專家問卷回覆算、公開社群貼文不算（PRD D-007、§4.2）。1→100 的真人判定也適用（使用者 2026-12-21）。場景見 Feature 03、09、15、17、18；Feature 03 新增的情境尚未綁定自動測試（已綁的三則未改動） | 已決（使用者 2026-12-21） |
| 第三輪決定（PRD D-008） | 原型只需概念書（20）、未推進時送測先跳方向決策確認框，確認後同時記錄推進並交接（20、11）、AI 預擬判定條件須確認（14）、採納研究結論不阻擋（19）、主訪者看原文留紀錄（23）、初測門檻＝複測門檻，不足 5 位顯示「無法判定（人數不足）」（05、25；05 已綁定的情境因測試比對程式字串，暫留「樣本不足」）、缺採用決策時擋正式 PRD（放在 05，因 06 的 Background 已假設有採用決策）、斷網可轉錄（24）、分享自動恢復（28）。另依 SRS §6.2 補失敗與邊界情境於 05、06、10、22～26、28；05、06 已綁自動測試的情境未改，新增者尚未綁定 | 已決（使用者／PM 2026-12-21） |
| 社群貼文取得 | 正式取得方式、服務條款與個資（PRD Q-009）；Feature 15 以已匯入的貼文為前提 | 待確認 |
| 外部填答者 | 身分與資料保存（PRD Q-010）；Feature 17 只驗連結範圍 | 待確認 |
| 自動產生原型的存放與執行隔離 | PRD Q-011、ADR-007；Feature 20 不寫存放與執行環境 | 待確認 |

## 5. 蘇格拉底檢核

- 場景語句是否都是業務語言，唸給非工程人員聽得懂？
- `Then` 是否皆可觀測、可重現？
- 失敗路徑只保留必要者（地端不可用、人數不足、未授權、缺時間資料），其餘待進入 production 階段再補。
