# 前端架構 - InsightDock（demo）

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿；骨架、PLAN-1（S1、S2、S5、S6）、TRIA-1（T1~T3）、REDS-1（R1~R3）已實作（T41、T50）
>
> 依據：[ADR-009](./04_adr/ADR-009-demo-tech-stack.md)（已接受）、[08 專案結構](./08_project_structure_guide.md)、畫面規格 `docs/design/*-screens-spec.md`、互動原型 `design/prototypes/*.html`、[ADR-004 附錄 A](./04_adr/ADR-004-data-contract-and-evidence-lineage.md)、CORE 介面草案 `docs/06_api/CORE-interface-draft.md`。
> 範本：`VibeCoding_Workflow_Templates/12_frontend_architecture_specification.md`，只取路由、狀態、設計系統、無障礙、測試、前後端協作六部分；效能量化、i18n、監控在 demo 不做。
> 語域：L3。本文新引入的前端套件已全部由 PM 核准（2026-12-21）。

---

## 1. 技術組成

| 層 | 選用 | 狀態 |
| :--- | :--- | :--- |
| 建置 | Vite 5 + React 18 + TypeScript 5（`frontend/package.json` 已有） | ADR-009 已接受 |
| 路由 | React Router 6（data router） | 已核准（PM 2026-12-21） |
| 伺服器狀態 | TanStack Query 5 | 已核准（PM 2026-12-21） |
| API 型別 | openapi-typescript（由 FastAPI `/openapi.json` 產生） | PM 已核准 |
| API 呼叫 | openapi-fetch（以產生的型別約束路徑與 body） | 已核准（PM 2026-12-21） |
| 樣式 | CSS Modules ＋ 全域 `tokens.css`（直接沿用原型的 CSS 變數，不引入 UI 套件） | 已核准（PM 2026-12-21） |
| 單元／元件測試 | Vitest ＋ Testing Library ＋ MSW | 已核准（PM 2026-12-21） |
| E2E | Playwright ＋ @axe-core/playwright | 已核准（PM 2026-12-21） |

**不採用：** 全域狀態庫（Redux、Zustand）——demo 除「目前帳號」外沒有跨頁的用戶端狀態，伺服器資料交給 TanStack Query；UI 元件庫——原型已定義全部樣式，套元件庫反而要覆寫。

---

## 2. 路由

所有頁面在 `/projects/:pid` 底下，`:pid` 是專案 ID。專案的路徑（0→1／1→100）決定側邊導覽顯示哪一組；直接開啟另一條路徑的網址時導回該專案首頁。

### 2.1 共用

| 路由 | 畫面 | 功能目錄 | 規格 |
| :--- | :--- | :--- | :--- |
| `/` | 導向 `/projects` | — | — |
| `/projects` | S1 專案清單；S2 建立專案為對話框 | `project` | entry §3 |
| `/projects/:pid/evidence` | T1 證據判定總覽；T2 登錄真人證據為對話框 | `tria` | tria-prec §4 |
| `/projects/:pid/evidence/issues/:issueId` | T3 判定面板 | `tria` | tria-prec §4 |
| `/projects/:pid/onprem` | O1 機敏資料與路徑指定 | `onpr` | onpr-hndf §5 |
| `/projects/:pid/onprem/runs/:runId` | O2 分析進度與結果 | `onpr` | onpr-hndf §5 |
| `/projects/:pid/review-queue` | O3 審核佇列 | `onpr` | onpr-hndf §5 |

### 2.2 0→1 路徑（KICK → TRIA → DIRC → HNDF）

| 路由 | 畫面 | 功能目錄 |
| :--- | :--- | :--- |
| `/projects/:pid/kickoff` | S3 研究設定表單 | `kick` |
| `/projects/:pid/kickoff/summary` | S4 研究設定總覽 | `kick` |
| `/projects/:pid/direction` | D1 方向決策 | `dirc` |
| `/projects/:pid/direction/decisions` | D2 決策紀錄 | `dirc` |
| `/projects/:pid/handoff` | H1 已核可方向（開啟 1→100 新輪次） | `hndf` |
| `/projects/:newPid/rounds/:roundId` | H2 新輪次（帶入項與來源版本） | `hndf` |

### 2.3 1→100 路徑（PLAN → PREC → TRIA → REDS → CMPR → DLVR）

| 路由 | 畫面 | 功能目錄 |
| :--- | :--- | :--- |
| `/projects/:pid/plan` | S5 測試計畫表單 | `plan` |
| `/projects/:pid/plan/view` | S6 測試計畫查閱 | `plan` |
| `/projects/:pid/precheck` | P1 預檢準備 | `prec` |
| `/projects/:pid/precheck/runs/:runId` | P2 進度 → 完成後同頁顯示 P3 候選問題清單 | `prec` |
| `/projects/:pid/redesign` | R1 判定結果（方案入口） | `reds` |
| `/projects/:pid/redesign/new?issue=:issueId` | R2 提交改版方案 | `reds` |
| `/projects/:pid/redesign/:proposalId` | R3 方案詳情與核可 | `reds` |
| `/projects/:pid/compare` | C1 v1／v2 對照 | `cmpr` |
| `/projects/:pid/compare/decisions` | C2 決策紀錄 | `cmpr` |
| `/projects/:pid/delivery` | X1 產生交付物 | `dlvr` |
| `/projects/:pid/delivery/drafts` | X2 三份草稿 | `dlvr` |
| `/projects/:pid/delivery/exports` | X3 匯出結果與紀錄 | `dlvr` |

路由表集中在 `src/app/routes.tsx`；每個功能目錄匯出自己的 route 物件，`routes.tsx` 只負責組合。路由以 `lazy` 載入功能目錄。

---

## 3. 狀態管理與 API client

### 3.1 三種狀態，各有固定位置

| 狀態 | 放哪裡 | 例 |
| :--- | :--- | :--- |
| 伺服器資料 | TanStack Query 快取 | 專案、證據、Run、決策 |
| 目前帳號 | React Context（`AccountProvider`），存 `sessionStorage` | `alice` |
| 表單與畫面暫態 | 元件內 `useState`／`useReducer` | 未送出的表單、對話框開關 |

**規則：** 伺服器資料不得複製進 `useState` 再修改；畫面上看到的版本一律來自查詢結果，送出寫入後以 `invalidateQueries` 重抓，不做樂觀更新（不可變版本下，畫面必須顯示伺服器實際寫入的版本號）。

### 3.2 型別產生

```plaintext
npm run gen:api   # openapi-typescript http://127.0.0.1:8000/openapi.json -o src/api/schema.gen.ts
```

- `schema.gen.ts` 進版控、不手改；後端改了 API，同一個 PR 重新產生。
- 在 Node 與後端都能跑之前，功能目錄可先手寫型別放 `src/api/manual.ts`，每個型別標 `// TODO(gen)`；產生器可用後刪除該檔。
- 欄位名稱與附錄 A 一致（產生器會直接帶出），前端不另取別名。

### 3.3 API client（`src/api/client.ts`）

一個 openapi-fetch 實例，`baseUrl` 為空字串（同源），所有路徑以 `/api/v1` 開頭，開發時由 Vite proxy 轉給後端（見 §9.3），因此後端不需開 CORS。掛三個中介層：

1. **帳號**：每個請求加 `X-Demo-User: <目前帳號>`（後端 `core/api.py` 已實作）。
2. **建立層冪等鍵**：建立新物件（v1）的 POST 帶 `Idempotency-Key`。鍵在**表單開啟時產生、存在表單狀態裡**，重試與重複點擊沿用同一把；表單關閉或送出成功後丟棄（ADR-004 規則 6 建立層）。
3. **錯誤正規化**：把 `{code, message}`（CORE 草案 §4.2）轉成 `ApiError`；409 版本衝突、他案存取各有固定處理（重抓最新版／顯示無權限頁）。**他案存取後端回 404 `not_found`**（與「不存在」相同，不洩漏存在性；PLAN 草案 A9），前端把 404 一律當成「找不到或無權限」處理。

寫新版本（v2 起）的請求帶「預期前版」（附錄 A 寫入層），由呼叫端從目前查詢結果取得，不另帶冪等鍵。

### 3.4 長任務（預檢、地端分析）

送出後取得 `run_id`，導向 `/runs/:runId` 頁；以 TanStack Query `refetchInterval` 每 2 秒輪詢 `GET /api/v1/runs/{run_id}`，狀態離開 `RUNNING` 即停止。demo 不用 WebSocket（ADR-009 單一 Worker）。`progress` 是步驟名稱文字，直接顯示，不畫百分比條。

---

## 4. demo 切換帳號（不做登入）

- 頁首右側一個帳號選單（`AccountSwitcher`），列出 demo 帳號；選取即切換，無密碼。
- 帳號清單來源：**後端提供 `GET /demo/accounts`**（讀 `configs/demo-accounts.yaml`），前端不重複維護。此端點已實作（`backend/src/insightdock/demo.py`，不需身分）。
- 切換時：寫入 `sessionStorage`、清空 TanStack Query 快取、導回 `/projects`——避免他案資料殘留在畫面上。
- 選單旁固定顯示「示範帳號」字樣，避免展示時被誤認為正式登入。
- 「未授權」示範：切到 `carol`（只屬專案乙）開專案甲網址，畫面顯示無權限頁（後端回 404 `not_found`）。

---

## 5. 元件與原型對應

### 5.1 設計令牌

五份原型的 `:root` 變數名稱與值一致（`entry-screens.html` 沒有 AI／真人四個變數，因為入口畫面不需要）。前端以 **`src/styles/tokens.css` 為唯一來源**，內容逐字取自 `design/prototypes/dirc-reds.html` 的 `:root`：

| 用途 | 變數 |
| :--- | :--- |
| 版面 | `--bg` `--surface` `--text` `--muted` `--line` `--radius` `--font` |
| 主要動作 | `--accent` `--accent-text` |
| 狀態 | `--ok-bg/--ok-text`、`--warn-bg/--warn-text`、`--err-bg/--err-text` |
| AI 與真人區分 | `--ai-bg` `--ai-line` `--ai-text` `--human-line` |

規則：元件 CSS 只能用變數，不寫色碼；原型的全域樣式（`body`、`button`、`:focus-visible`、`.card`、`.row`）搬進 `src/styles/base.css`。UIUX 改色只改 `tokens.css` 一處。

### 5.2 共用元件（`src/shared/components/`）

由原型中重複出現的區塊抽出；畫面專屬的部分留在各功能目錄。

| 元件 | 原型中的對應 | 職責與規則 |
| :--- | :--- | :--- |
| `AppShell` | `header`、`nav`、`main` | 頁首（品牌、帳號選單）、依路徑切換的導覽、主內容區 |
| `SourceBadge` | AI 觀察／真人／地端／AI 草稿標籤 | 依 `origin`、`kind`、`analysis_mode` 顯示；**文字＋框線，不只靠顏色** |
| `StatusBadge` | 待核可、已核可、已退回、待複核、未審核、PARTIAL | 依附錄 A 列舉顯示中文；未知值顯示原值並在開發模式警告 |
| `VersionTag` | 「v3」標記 | 顯示 `version`；非最新版加「已被新版取代」 |
| `EvidenceRef` | 證據引用連結 | 吃 Ref `{id, version}`，連到證據並顯示版本 |
| `RunProgress` | P2、O2 進度區 | 輪詢、`aria-live` 播報步驟、ERROR 時顯示原因與「重試／改走人工」 |
| `DecisionForm` | D1、C2 決策表單 | **依 `decision_type` 只顯示該路徑的選項**（0→1：推進／轉向／補證／停止；1→100：採用／調整／暫緩／結束），兩組不得同時出現 |
| `Dialog` | S2、T2 對話框 | 焦點鎖定、Esc 關閉、關閉後焦點回到觸發按鈕 |
| `FormField`、`FieldError` | 各表單欄位 | label 綁定、錯誤以 `aria-describedby` 連結 |
| `EmptyState`、`GapNotice` | 空清單、資料缺口提示 | 缺口不靜默略過（FR-KICK-09、FR-HNDF-02） |

文案取自各規格的「文案表」，放 `src/features/<m>/copy.ts`；共用詞（決策詞、狀態詞）放 `src/shared/copy.ts`，不散落在元件內。

### 5.3 功能目錄內部

```plaintext
src/features/<m>/
├── routes.tsx        # 本模組的 route 物件
├── pages/            # 一個畫面一個檔，名稱用規格編號（如 T3JudgmentPage.tsx）
├── components/       # 只給本模組用的元件
├── queries.ts        # 本模組的 TanStack Query hooks（唯一呼叫 api client 的地方）
├── copy.ts           # 文案
└── *.test.tsx
```

功能目錄之間不得互相 import；兩個以上模組要用的元件上移到 `shared/`。

---

## 6. 可存取性（WCAG 2.1 AA）

各畫面規格 §7 已列出逐畫面要求；本節是全站共通做法，實作時兩者都要滿足。

| 要求 | 做法 | 驗證 |
| :--- | :--- | :--- |
| 鍵盤可達、焦點可見 | 全用原生 `button`／`a`／表單元素；沿用原型的 `:focus-visible`：3px `var(--focus)`（`#1d1d1b`）外框加 2px 白色光暈（T36 修正；`#f0a500` 對背景只有 1.93:1，不合格） | E2E 以 Tab 走完主旅程 |
| 換頁焦點 | 路由切換後焦點移到該頁 `h1`（`tabIndex={-1}`），`document.title` 同步更新 | Vitest＋E2E |
| 動態內容播報 | Run 進度、送出結果、錯誤用 `aria-live="polite"`；阻擋性錯誤用 `role="alert"` | Vitest |
| 對話框 | 見 `Dialog`；開啟時背景 `inert` | Vitest |
| 不只靠顏色 | AI／真人／地端、狀態都有文字；圖示一律附文字 | 檢查表 |
| 對比 | 文字與背景對比 ≥ 4.5:1、大字與 UI 元件 ≥ 3:1；改 `tokens.css` 時重新驗 | axe（E2E）；UIUX 改色時人工複核 |
| 表單 | 每個欄位有 `label`；必填同時用文字標示；錯誤訊息說明如何修正 | Vitest |
| 減少動態 | 沿用原型的 `prefers-reduced-motion` 規則 | 檢查表 |
| 語言 | `<html lang="zh-Hant-TW">` | 靜態 |

自動化檢查（axe）只抓得到部分問題；每個切片完成時由 UIUX 依該畫面規格 §7 手動走一次，結果記在 PR。

---

## 7. 前端測試

| 層 | 工具 | 覆蓋什麼 | 不覆蓋什麼 |
| :--- | :--- | :--- | :--- |
| 元件與規則 | Vitest＋Testing Library；API 以 MSW 依產生的型別模擬 | `DecisionForm` 只出現該路徑選項；`SourceBadge`／`StatusBadge` 對每個列舉值的文字；冪等鍵在重試時沿用；表單必填與錯誤顯示；換頁焦點；`aria-live` 內容 | 後端規則（不可變、舊版核可阻擋）——那是後端 pytest／BDD 的責任 |
| 端到端 | Playwright，對 `docker compose` 起的完整環境，種子資料載入後執行 | 兩條主旅程各一條：0→1（S1→S3→S4→T1→T3→D1→H1→H2）、1→100（S1→S5→P1→P3→T3→R2→R3→C1→X2→X3）；他案帳號被擋；重複點擊送出只產生一筆；每個畫面跑 axe 無嚴重違規 | 逐欄位驗證（交給 Vitest）；模型輸出品質（交給 `evals/`） |

- E2E 使用固定回應的模型替身（後端 `platform/memory` 模型替身），不依賴本機模型，結果可重現。
- 實作備註（T50）：1→100 專屬頁（測試計畫、改版方案）以 `RequirePath` 包住，開到 0→1 專案時導回 `/projects` 並說明；證據判定是共用頁，不擋路徑。S5 原型版本下拉列出每個原型物件的所有版本（可選舊版）並保留「登錄新的原型版本」。
- 實作備註（T41）：openapi-fetch 的 `fetch` 於呼叫時才取 `globalThis.fetch`，MSW 才攔得到；jsdom 的 `AbortSignal` 與 Node 的 `Request` 不相容，`src/test/setup.ts` 只在測試中拿掉 signal。Playwright 用本機 Chrome（`channel: "chrome"`），每次起全新的記憶體版後端（8010）與 dev server（5174）。
- 測試檔位置：Vitest 放在元件旁；Playwright 在 `frontend/e2e/`，一條旅程一檔（`zero-to-one.spec.ts`、`one-to-hundred.spec.ts`、`access.spec.ts`）。
- CI：Vitest 每次都跑；E2E 需要完整環境，合併前手動或夜間跑（08 §CI）。

---

## 9. 開工手冊（UIUX 照做即可）

> 對象：實作前端骨架與第一個畫面（PLAN-1：S5 測試計畫表單、S6 查閱）的人。指令以 Windows 的 Git Bash 為準。

### 9.1 前置

```bash
export PATH="/c/Program Files/nodejs:$PATH"   # 已開著的 session 需要；新開的終端機不用
node -v    # 預期 v26.x
npm -v     # 預期 11.x
```

### 9.2 啟動後端（記憶體版，不需 Docker）

另開一個終端機，在 repo 根目錄：

```bash
cd backend
python -m venv .venv                               # 第一次才需要
.venv/Scripts/python -m pip install -e ".[dev]"    # 第一次或依賴變動時
.venv/Scripts/python -m uvicorn insightdock.main:app --port 8000
```

確認：瀏覽器開 `http://127.0.0.1:8000/docs` 看得到 `/api/v1/projects` 與 `/api/v1/projects/{project_id}/test-plans`。記憶體版重啟後資料會清空，屬正常。

### 9.3 安裝前端依賴與設定

```bash
cd frontend
npm install
npm install react-router-dom @tanstack/react-query openapi-fetch
npm install -D openapi-typescript @testing-library/react @testing-library/user-event @testing-library/jest-dom jsdom msw @playwright/test @axe-core/playwright
```

`frontend/package.json` 的 `scripts` 加：

```json
"gen:api": "openapi-typescript http://127.0.0.1:8000/openapi.json -o src/api/schema.gen.ts",
"e2e": "playwright test"
```

`frontend/vite.config.ts` 加 proxy 與測試環境：

```ts
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, proxy: { "/api": "http://127.0.0.1:8000" } },
  test: { environment: "jsdom", setupFiles: ["./src/test/setup.ts"] },
});
```

### 9.4 產生 API 型別

後端（§9.2）啟動中時：

```bash
npm run gen:api
```

產生 `src/api/schema.gen.ts`。後端 API 改了就重跑，並把新檔一起提交。用法：

```ts
import createClient from "openapi-fetch";
import type { paths } from "./schema.gen";
export const api = createClient<paths>({ baseUrl: "" });
```

### 9.5 建立骨架的順序

1. `src/styles/tokens.css`、`base.css`：從 `design/prototypes/dirc-reds.html` 的 `<style>` 複製 `:root` 與全域樣式（§5.1）。
2. `src/api/client.ts`：§3.3 的三個中介層。帳號從 `AccountProvider` 取得；`Idempotency-Key` 用 `crypto.randomUUID()`。
3. `src/app/AccountProvider.tsx`、`AccountSwitcher`：帳號清單取自 `GET /demo/accounts`。
4. `src/app/AppShell.tsx`、`routes.tsx`、`main.tsx`：先只掛 `/projects` 與 `/projects/:pid/plan`、`/plan/view`。
5. `src/features/project/`：S1 專案清單、S2 建立專案對話框（`POST /api/v1/projects`）。
6. `src/features/plan/`：S5、S6，依 `docs/design/entry-screens-spec.md` §3 與 `entry-screens.html`。API 細節見 `docs/06_api/PLAN-api-draft.md`。
7. 每完成一頁：`npm test`、用鍵盤從頭走一次、依規格 §6（無障礙）逐條檢查。

### 9.6 完成條件（PLAN-1 畫面）

- 用 `alice` 建專案、存一份七欄齊備的計畫，重開 S6 內容一致；缺欄位可存草稿並顯示缺哪幾欄。
- 切到 `bob`（同專案）看得到；切到 `carol` 看不到（顯示無權限）。
- 送出按鈕連點兩下只產生一份計畫。
- `npm test` 通過；PR 附上鍵盤走查結果，由工程師審 API 串接。

## 10. 待確認

| 項目 | 說明 | 找誰 |
| :--- | :--- | :--- |
| CORE 回應模型 | `GET …/rounds`、`…/prototype-versions`、`…/prototype-versions/{id}/versions` 與 POST `/projects`、`/objects` 的回應沒有 `response_model`，產生器只帶出 dict；前端在 `src/api/manual.ts` 手寫 Round、PrototypeVersion、Project（標 TODO(gen)）。補上後重產型別並刪除手寫定義 | 工程開發1 |
| CORE 以外各模組 API | 目前只有 CORE、PLAN、KICK、TRIA 草案；路由表的 API 對應隨其餘草案補齊 | 工程開發1、2 |
| 原型中的種子資料 | 原型裡寫死的示範內容是否等於 `backend/seed/` 的內容 | UIUX、AI科學家 |
