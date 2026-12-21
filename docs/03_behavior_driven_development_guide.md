# InsightDock｜BDD 行為驅動情境指南

> **版本:** v0.3 | **更新:** 2026-12-21 | **狀態:** 規劃草稿，happy path 為主
>
> 對應文件：[PRD](./02_project_brief_and_prd.md)（US-001～US-012、NFR-01～03）、[BRD](./01_business_requirements.md)（BR-01～BR-08）。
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
| `@sad-path` | 少量必要的失敗路徑（如地端不可用、樣本不足） |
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
| 10 | [證言與影片精華片段](./03_bdd/features/10-highlight-clip-delivery.feature)（**本輪 demo 延後**） | US-010 | BR-01、BR-04、BR-07 | NFR-01 |
| 11 | [0→1 接 1→100 與上線後迭代](./03_bdd/features/11-zero-to-hundred-handoff.feature) | US-011 | BR-02、BR-03、BR-06、BR-08 | NFR-02 |
| 12 | [AI 管家與階段軌](./03_bdd/features/12-ai-guide.feature)（範圍變更，PRD D-004） | US-012 | BR-01、BR-03、BR-04、BR-06 | NFR-01、NFR-02 |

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

## 5. 蘇格拉底檢核

- 場景語句是否都是業務語言，唸給非工程人員聽得懂？
- `Then` 是否皆可觀測、可重現？
- 失敗路徑只保留必要者（地端不可用、樣本不足、未授權、缺時間資料），其餘待進入 production 階段再補。
