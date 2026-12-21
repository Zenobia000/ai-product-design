# 已實作畫面的狀態稽核（PLAN、TRIA、REDS、外框、AI 管家 WIP）

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿（T89）
>
> **範圍:** 整合版 `1aa4bd5` 的 `frontend/src`（外框、S1／S2、S5、S6、T1、T2 登錄對話框、T3、R1～R3、`shared/`、`styles/`），以及 AI 管家 WIP `feat/frontend-guide-shell` `136351e`（以 `git show` 唯讀查看，未 checkout）。
>
> **方法:** 只讀程式碼，**沒有執行**（沒起 dev server、沒跑測試）。鍵盤與焦點行為是從程式推論，未在瀏覽器實測；推論不確定的標「未確認」。行號以 `1aa4bd5` 為準，WIP 的行號標 `@136351e`。
>
> **對照的規格:** T75 分支 `docs/frontend-ia-and-screen-specs`（0588217）的 [17 前端資訊架構](../17_frontend_information_architecture.md)、entry-screens-spec v0.2、tria-prec-screens-spec v0.2、dirc-reds-screens-spec v0.4、ai-guide-spec v0.3；以及 [pen-alignment](./pen-alignment.md)、[a11y-report](./a11y-report.md)。demo 步驟編號依 demo-script v0.2（`docs/demo-script-v2` 分支）。
>
> **嚴重度:**
> - **高**：demo 步驟走不下去，或違反「AI 不代替人做判定／核可／決策」等把關原則，或不符 WCAG 2.1 AA。
> - **中**：與規格不符，但仍可展示。
> - **低**：文案或細節。

---

## 1. 逐畫面

### 1.1 外框（AppShell、ProjectNav、AccountSwitcher、RequirePath、Feedback、Dialog）

**已實作**
- 頂部常駐說明列「demo 原型環境：資料存在記憶體，後端重啟就會清空。」（`frontend/src/app/AppShell.tsx:48-50`）。
- 頁首：品牌連結、示範帳號選單（`AppShell.tsx:51-57`）。選單標籤是「示範帳號（不是正式登入）」（sr-only），帳號清單載入失敗時顯示「帳號清單載入失敗」（`app/AccountSwitcher.tsx:27-44`）。
- 左側專案導覽：只要網址有 `:pid` 就顯示（`AppShell.tsx:43,59`）。項目方面，1→100 有測試計畫、證據判定、改版方案；0→1 只有證據判定（`shared/components/ProjectNav.tsx:9-14`）。
- 路徑不符時導回 `/projects`，並帶 flash 說明（`shared/components/RequirePath.tsx:12-13`；文案在 `shared/copy.ts:9-12`）。
- 無權限：`NoAccess` 顯示「找不到這個專案，或你不是這個專案的成員。」，附回專案清單連結（`shared/components/Feedback.tsx:6-15`）。
- 載入失敗：顯示原因並提供重試（`Feedback.tsx:18-31`）。
- 找不到頁面：有 h1 和回清單連結（`app/routes.tsx:21-30`）。

**鍵盤與焦點**
- 換頁時焦點移到 `main h1`，並同步更新 `document.title`；第一次載入不搶焦點（`AppShell.tsx:17-32`）。網址帶 `#hash` 時**不會**捲動或聚焦到錨點（整合版沒有這段邏輯）。
- 全站 live region 為 `role="status" aria-live="polite"`；先清空再寫入，所以重複的訊息也會再播報（`AppShell.tsx:36-40,63-65`）。
- 導覽的目前項目用 `aria-current="page"`，加粗體和色條，不只靠顏色（`ProjectNav.tsx:37-41`）。
- 對話框（`shared/components/Dialog.tsx:22-55`）：
  - 開啟時聚焦指定的欄位；Tab 只在框內循環；Esc 關閉；關閉後焦點回到觸發元素。
  - 背景 `#app-shell` 設成 `inert`。
  - `role="dialog" aria-modal="true" aria-labelledby`。

**與規格的差距**
- **沒有階段軌，也沒有 AI 管家面板和開關**（17 §5.1、§5.2；ai-guide-spec §1～§3）。這兩項只在 WIP 有（`AppShell.tsx@136351e`、`features/guide/`）。
- 專案導覽在他案網址也會顯示（`AppShell.tsx:59` 只看有沒有 `pid`）。17 §5.5 要求他案時連外框都不顯示專案資訊。不過 `ProjectNav` 拿不到專案時不會列出專案名稱（`ProjectNav.tsx:28-33`），所以沒有洩漏名稱，實際外洩的只有功能項目清單。WIP 改成只在 `inProject` 時才顯示，可以確認。
- 錨點 hash 聚焦（17 §7.3）只在 WIP 的 `useRouteFocus` 有。
- 頂部說明列的「後端重啟就會清空」和 demo-script v0.2 §0.1 對不上：§0.1 寫的是「資料全是虛構種子」，而且用 compose 時資料存在 PostgreSQL，重啟不會清空。

### 1.2 S1 專案清單／S2 建立專案

**已實作**
- 狀態：載入中用骨架（`LoadingRows`），錯誤時可重試，沒有資料時顯示空狀態卡（`features/project/pages/S1ProjectListPage.tsx:43-49`）。
- 清單每列有專案名稱和路徑標籤。1→100 的列連到「開啟測試計畫」，0→1 的列連到「開啟證據判定」；連結的可及名稱以可見文字開頭，後面接專案名稱（`S1ProjectListPage.tsx:52-67`）。
- 建立 0→1 專案後留在清單，顯示 `zeroToOneNotYet` 並播報（`S1ProjectListPage.tsx:22-27`）；建立 1→100 專案後導到 `/plan`。
- S2：名稱和路徑都有值之前「建立」停用；送出中也停用；失敗時用 `role="alert"` 顯示錯誤，輸入保留；冪等鍵在開啟對話框時產生（`features/project/components/CreateProjectDialog.tsx:22,35-44,70-72`）。

**鍵盤與焦點**
- 對話框開啟時焦點在名稱欄（`CreateProjectDialog.tsx:38`）；路徑選項是原生 radio，放在 fieldset／legend 裡（`:49-68`）。
- flash 橫幅有 `role="status"`（`S1ProjectListPage.tsx:39`）。

**與規格的差距**
- 0→1 專案建立後沒有研究設定頁可去（KICK-1 未實作；entry-screens v0.2 §8）。demo 1-1 原本就用原型，不受影響。
- 「建立」在條件沒滿足時是停用的，而 a11y-report 的建議做法是「不停用、送出時指出缺什麼」。這一點未確認，`a11y-report` 沒有針對 S2 的條目。

### 1.3 S5 測試計畫表單

**已實作**
- 七個欄位；核心任務是可新增、可刪除的清單；右側「完成度」即時顯示已填或缺漏；缺項時仍可存成草稿（`features/plan/pages/S5PlanFormPage.tsx:141-252`）。
- 原型版本：可選既有版本，或登錄新版本；登錄新版本時只填一半會被擋，訊息「登錄新的原型版本時，名稱與連結都要填。」（`S5PlanFormPage.tsx:95-99,194-198`；文案在 `features/plan/copy.ts:30`）。
- 儲存成功時播報並導到 S6，帶 flash：「已儲存。測試計畫完整…」或「已存為草稿。還有 n 個欄位缺漏。」（`S5PlanFormPage.tsx:119-121`；`copy.ts:44-45`）。
- 儲存失敗時，錯誤以 `role="alert"` 顯示並取得焦點，輸入保留（`S5PlanFormPage.tsx:122-124,136-140`）。
- 他案時顯示 `NoAccess`（`S5PlanFormPage.tsx:67-74`）；0→1 專案會被 `RequirePath` 導回。
- 複測門檻的提示文字是「例：複測輪完成率大於 70%」，符合 Q-002（`copy.ts:21`）。

**鍵盤與焦點**
- 新增任務後，焦點移到新的那一筆；刪除後移到前一筆（`S5PlanFormPage.tsx:82-90`）。
- 每個欄位都有 `label` 和 `aria-describedby` 指向提示；API 回報欄位錯誤時加上 `aria-invalid`（`:258-285`）。
- 任務輸入框用 `aria-label`「核心任務 第 n 項」，刪除按鈕用「刪除第 n 項任務」（`:213-218`）。

**與規格的差距**
- 可以請 AI 修改測試計畫（ai-guide-spec §3.7），但整合版沒有入口，只在 WIP 的 S6 有登記（見 1.4）。
- 頁面沒有讀取中的狀態：`project` 還沒回來時標題顯示「…」，表單照樣可以操作（`S5PlanFormPage.tsx:65`）。影響小。

### 1.4 S6 測試計畫查閱

**已實作**
- 指定 `?plan=` 時顯示那一份，否則顯示最新的一份（`features/plan/pages/S6PlanViewPage.tsx:17-21`）。標題旁有「完整」或「草稿」標籤（`:63-66`）。
- 缺漏的欄位顯示「缺漏」標籤（`:74`）；版本列顯示「版本 n｜建立者｜時間」（`:96`）。
- 沒有計畫時顯示「這個專案還沒有測試計畫。」，附「建立測試計畫」連結（`:47-52`）。
- 「開始第一輪」停用，旁邊說明屬於 PLAN-3（`:108-115`）；修改要另存新版，屬於 PLAN-2（`:107`）。

**鍵盤與焦點**
- 停用按鈕用 `aria-describedby="round-hint"` 指向說明（`:109`）。
- flash 橫幅沒有 role（`:43`）。上一頁在導頁前已經用 `announce` 播報過（`S5PlanFormPage.tsx:120`），所以讀屏使用者仍聽得到。

**與規格的差距**
- **他案時會出現兩個 alert**：`list.error` 和 `plan.error` 都回 404 時，各自顯示一個 `QueryError`，畫成兩個 `NoAccess`（`:45-46`）。提早 return 的條件只看 `project`（`:25`），專案查詢還沒回來時就可能出現這個競態。WIP 用 `isNoAccess` 修好了（`S6PlanViewPage.tsx:29@136351e`）。
- 沒有 `#plan-detail` 錨點（17 §7.3），只在 WIP 有（`:107@136351e`）。
- 沒有「◇ AI 建議、某人確認」標籤（ai-guide-spec §3.3；ADR-010 U3），只在 WIP 有（`:104@136351e`）。

### 1.5 T1 證據判定總覽

**已實作**
- 待判定和已判定的數量（`features/tria/pages/T1EvidencePage.tsx:45`）。
- 整輪都判完時顯示 `role="status"` 橫幅：如果有「證據不足」，顯示「流程跑完但未達標（PARTIAL）…」，否則顯示完成（`:46-50`）。
- 問題表格的欄位：問題、來源（真人發現／AI 預檢）、真人證據數、AI 觀察數、狀態（判定、理由、判定人、時間）、「判定」連結（`:62-108`）。
- 真人證據卡顯示五項可回查欄位，以及連結到哪些問題（`:111-124`；`shared/components/Evidence.tsx:12-46`）。
- 空狀態：「沒有問題」「沒有證據」（`:56-60,113`）。

**鍵盤與焦點**
- 表頭用 `scope="col"`；動作欄的表頭只有 sr-only 文字（`:65-72`）。
- 「判定」連結的可及名稱是「判定：{問題}」（`:100`）。
- 登錄成功後顯示 flash，並呼叫 `announce`（`:131-135`）。這個 flash 橫幅沒有 role（`:51`），已經靠 announce 播報。

**與規格的差距**
- **他案時可能出現兩個 alert**：判斷無權限用的是 `useProjectName` 的 `missing`（`:16,23`）；如果 `issues.error` 和 `evidence.error` 先回來，會各自顯示一個 `QueryError`（`:55,112`）。WIP 已修（`isNoAccess`）。
- 真人證據卡沒有 `id="evidence-{id}"`（17 §7.3；引用回查的落點），只在 WIP 有（`Evidence.tsx@136351e`）。

### 1.6 T2 登錄真人觀察（對話框）

**已實作**
- 必填五項：內容、研究問題或任務、輪次、同意範圍、審核人；原型版本選填；可勾選要連結的問題（`features/tria/components/RegisterEvidenceDialog.tsx:12-27,228-263`）。
- 必填缺漏時，頂部用 `role="alert"` 列出缺哪些，欄位旁也有文字，並設 `aria-invalid`（`:93-95,136-140,151-152`）。
- API 錯誤用 `role="alert"` 顯示（`:142-143`）；附隱私提示（`:264`）；送出中停用（`:266`）。

**鍵盤與焦點**
- 開啟時焦點在內容欄（`:134`）；缺漏時焦點移到第一個出錯的欄位（`:84-86`）。
- 沿用 Dialog 的焦點鎖、Esc 和 inert。

**與規格的差距**
- 和 tria-prec §4 T2 對照，沒有發現程式層面的差距。登錄後要回到哪一頁、焦點落在哪裡，未確認（`T1EvidencePage.tsx:131-135` 只關閉對話框；焦點由 Dialog 還給觸發按鈕）。

### 1.7 T3 判定面板

**已實作**
- 判定依據只列真人證據，可以逐筆取消勾選（`features/tria/pages/T3JudgmentPage.tsx:105-131`）。AI 觀察折在 `<details>`「參考」區（`:132-137`）。
- 最新判定卡顯示判定、理由、判定人、時間（`:92-97`）。
- 擋法（`:51-65`）：
  - 沒選判定 → `needVerdict`，焦點移到第一個選項。
  - **選「支持」卻沒有真人證據 → `needHuman`**；後端回 `human_evidence_required` 也會顯示同一句（`:73`）。反駁和證據不足不受這條限制，符合使用者 2026-12-21 的決定。
  - 理由空白 → `needReason`，焦點移到理由欄。
- 成功時播報並導回 T1，帶 flash（`:69-71`）。

**鍵盤與焦點**
- 決策區是 `<section className="decision" aria-labelledby="judge-label">`（`:138`）；判定選項是 fieldset／legend 包原生 radio（`:142-150`）；理由欄錯誤時設 `aria-invalid`（`:156`）。
- `needHuman` 時**焦點不移動**（`:56-59`）。錯誤以 `role="alert"` 播報（`:100-104`），但這個 alert 在表單頂部，而焦點還停在送出鈕，視覺上離得很遠。

**與規格的差距**
- 沒有 `id="judge-area"` 錨點，也沒有在 hash 為 `#ai-{id}` 時自動展開參考區（17 §7.3；ai-guide-spec §7.2），兩者都只在 WIP 有（`T3JudgmentPage.tsx:134,139@136351e`）。
- 證據版本衝突（`STALE`）沒有專門處理：只有通用錯誤顯示（`:77`）。tria-prec 規格對 T3 是否要求 STALE 狀態，未確認。

### 1.8 R1 改版方案入口

**已實作**
- 表格欄位：問題、判定、理由、真人證據數、方案（`features/reds/pages/R1RedesignListPage.tsx:33-81`）。
- 「反駁」「證據不足」「待判定」的問題不給提交連結，只顯示原因（`:48-50`），符合 R7。「支持」的問題：已有方案時顯示狀態和「查看」，沒有方案時顯示「提交改版方案」（`:51-65`）。

**鍵盤與焦點**
- 連結的可及名稱帶問題名稱（`:55,62`）。

**與規格的差距**
- **他案時可能出現兩個 alert**：`issues.error` 和 `proposals.error` 各自顯示（`:29-30`）。WIP 已修。

### 1.9 R2 提交改版方案

**已實作**
- 顯示問題（含判定）和連結的真人證據；有三個必填欄位（新版原型的名稱和連結算兩欄）（`features/reds/pages/R2NewProposalPage.tsx:17-20,113-160`）。
- 缺漏時頂部用 `role="alert"` 摘要，欄位旁有錯誤文字並設 `aria-invalid`，焦點移到第一個錯誤欄（`:54-66,103-111,127-135`）。
- 成功時播報並導到 R3（`:78-80`）。
- `?issue=` 找不到時顯示 `NoAccess`（`:100`）。

**與規格的差距**
- **前端沒有檢查判定是不是「支持」**：用網址直接開判定為「反駁」的問題（`/redesign/new?issue=<反駁的 id>`），表單照樣出現（`:100-102`，只檢查問題存不存在）。R7 要求只有「支持」能提交。**後端已擋，前端缺**（PM 2026-12-21：REDS-1 後端回 409 `issue_not_supported`）；目前使用者要填完送出才會看到錯誤。
- 「找不到問題」也顯示成「找不到這個專案…」（`NoAccess`，`:100`），文案不精確。

### 1.10 R3 方案詳情與核可

**已實作**
- 方案卡：版本、問題、改動內容、預期改善、新版原型、可否複測（`features/reds/pages/R3ProposalPage.tsx:110-134`）。
- 核可前：決策區有「核可這個版本（v{n}）」和核可人提示（`:157-167`）。核可後：顯示核可紀錄（核可人、時間、對象、結果），以及「尚不代表問題已改善」（`:139-155`），符合 R8。
- 版本衝突（`stale_version`）：顯示 `role="alert"` 橫幅和「查看最新版本」，焦點移到該按鈕（`:65-67,87-102`）。

**鍵盤與焦點**
- 核可成功後，等資料重抓完再把焦點移到 `#approval-record`（`tabIndex=-1`）（`:33-38,140`），符合 a11y-report §6。
- flash 橫幅沒有 role（`:86`），但已經 `announce`（`:61`）。

**與規格的差距**
- 沒有 `id="approve-area"` 錨點（17 §7.3），只在 WIP 有（`:157@136351e`）。

### 1.11 AI 管家與階段軌（WIP `136351e`，未整合）

**已實作（只在 WIP）**
- 階段軌、右側面板、開關、引導卡、對話、引用 chip、修改建議（差異預覽、套用、放棄、409）、拒絕卡、不可用和預算已達、逾時和停止、修改模式切換（`features/guide/components/GuidePanel.tsx@136351e`，470 行）。
- 地端不可用時，輸入框、送出、模式切換都停用（`GuidePanel.tsx:150,154,168,178@136351e`）；套用**不**停用（`:454@136351e`），符合 ai-guide-spec v0.3 §4.1 的建議 A。

**與規格（v0.3）的差距**
- **刪除對話串（§3.8）沒有實作**：找不到「對話選項」選單和刪除流程（`GuidePanel.tsx@136351e` 搜尋「刪除」「對話選項」都沒有結果）。
- 「前往」只能到頁面，不能到決策區：草案 N1～N5 已寫進 GUIDE 草案（工程開發1 本機 f4c17d8），WIP 還沒接。
- 引用樣式依 `kind` 判斷；新版草案改用 `evidence_kind` 欄位決定 chip 樣式，而且 kind 不含 judgment（PM 通知 2026-12-21）。WIP 還沒改。
- 有 1 個 e2e 失敗：guide.spec「修改建議」找不到「請 AI 修改：測試計畫 v{n}」選項而逾時，原因還沒查（WIP commit 訊息）。

### 1.12 視覺（.pen 對齊）

- `styles/tokens.css` 的色票和圓角與 pen-alignment v0.2 一致：`--text-tertiary #6d6c76`、`--text-brand #a05c24`、`--border-strong #85848e`、`--ai-line #c57c38`、`--focus #18171c`、`--action-primary #29262f`、`--evidence-human #45444c`、`--radius-lg 24px`、`--radius-pill`（`frontend/src/styles/tokens.css:11-57`）。沒有看到差距。
- 真人證據和 AI 觀察用「文字＋符號＋實線或虛線框」區分，不只靠顏色（`Evidence.tsx:1-2`；`shared/copy.ts:17-22`）。

---

## 2. 缺口表（依嚴重度排序）

| # | 嚴重度 | 畫面 | 缺口 | 依據 | 影響 demo 哪一步 | 建議（不實作） |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 高 | 外框 | 整合版沒有階段軌和 AI 管家，只在 WIP（暫停、有 1 個 e2e 失敗） | 17 §5.1～§5.2、§6；ai-guide-spec §1～§3；US-012 | 2-8 全部（目前改用原型 `ai-guide.html`） | 依 WBS 3.1：先修 e2e、接 GUIDE-1，再整合 |
| 2 | 高 | R2 | 前端沒有擋「非支持」問題：用網址開反駁或證據不足的問題，表單照樣出現 | dirc-reds R7；FR-REDS-01 | 2-4 #1（照 demo 腳本點不會遇到，用網址直接開才會） | **後端已擋（409 `issue_not_supported`），前端缺**。程式期：R2 依判定擋下並顯示原因與返回連結；送出時也接住 409 顯示同一原因 |
| 3 | 高 | S6、T1、R1 | 他案網址可能出現兩個無權限 alert（競態）。讀屏會連續播兩次，畫面也重複 | 17 §5.5；WCAG 4.1.3（未確認是否構成違反） | **2-4a 他案示範（carol）**；2-1 #3、2-3、2-4 以他案帳號開時 | 合入 WIP 的 `isNoAccess`（T66 已修） |
| 4 | 中 | T3、R3、S6、T1 | 決策區和證據沒有錨點 id（`#judge-area`、`#approve-area`、`#plan-detail`、`#evidence-*`、`#ai-*`），也沒有 hash 聚焦，只在 WIP 有 | 17 §7.3；ai-guide-spec §7.2 | 2-8 #1～#3（「前往」與引用回查） | 隨 WIP 一起整合 |
| 5 | 中 | S6 | 沒有「◇ AI 建議、某人確認」標籤（只在 WIP） | ai-guide-spec §3.3；ADR-010 U3 | 2-8 #6 | 隨 WIP 一起整合 |
| 6 | 中 | AI 管家 WIP | 刪除對話串（§3.8）沒有實作 | ai-guide-spec v0.3 §3.8；使用者決定 2026-12-21 | 不示範（使用者決定 2026-12-21：功能要做、demo 不示範） | 列入 3.1 收尾 |
| 7 | 中 | AI 管家 WIP | 「前往」不能精準落到決策區；引用樣式還沒改用 `evidence_kind` | ai-guide-spec §7.1；GUIDE 草案 f4c17d8 | 2-8 #1、#3 | GUIDE 草案整合後一起接 |
| 8 | 中 | 外框 | 他案網址仍顯示左側導覽（不含專案名稱，只有功能項目） | 17 §5.5 | 同 #3 | 合入 WIP 的 `inProject` 條件 |
| 9 | 中 | T3 | 選「支持」卻沒有真人證據時焦點不移動；alert 在表單頂部，離送出鈕很遠 | a11y-report §6（錯誤要讓使用者找得到） | 2-3 #1（腳本刻意示範被擋） | 焦點移到錯誤訊息，或移到依據區 |
| 10 | 低 | 外框 | 頂部說明「資料存在記憶體，後端重啟就會清空」和 demo-script v0.2 §0.1 不一致（compose 用 PostgreSQL） | demo-script §0.1 | 開場 §0.1 | 程式期：改成和 demo-script §0.1 一致（PM 決定 2026-12-21） |
| 11 | 低 | R2 | 問題找不到時顯示「找不到這個專案…」 | entry-screens §5 文案 | — | 改成「找不到這個問題」 |
| 12 | 低 | S6、T1、R3 | 一次性 flash 橫幅沒有 role（已靠 `announce` 播報） | a11y-report | — | 可以不改；或統一加 `role="status"` 並拿掉 `announce`，避免重複播報 |
| 13 | 低 | S5 | 專案載入前標題顯示「…」，表單照樣可以操作 | entry-screens §3 S5 載入狀態 | — | 加載入狀態 |

統計：高 3、中 6、低 4。

---

## 3. PM 決定（2026-12-21）

| # | 事項 | 決定 |
| --- | --- | --- |
| 1 | WIP 整合時機 | **拆出來先合**：`isNoAccess`、錨點 id、hash 聚焦、AI 修改標籤先合（因為 demo 要示範他案帳號）；恢復開發時做，已註記在 WBS 3.1 |
| 2 | R2 擋法（#2） | **兩邊都擋**：後端已擋（409 `issue_not_supported`）；前端缺，程式期補上並顯示原因 |
| 3 | 頂部說明列（#10） | 改成與 demo-script §0.1 一致；程式期修正 |
| 4 | 刪除對話串（#6） | **使用者決定**：功能要做，demo 不示範 |
| 5 | 他案帳號示範 | **使用者決定**：demo 切到 carol 示範「看不到」；已加入 demo-script 2-4a，前提是 isNoAccess 修正（#3）已合入；建議 #8 一併合入 |

<details><summary>原始提問（保留）</summary>


1. **WIP 整合的時機**：缺口 #1、#3、#4、#5、#8 都已經在 `136351e` 修好或做好。要先把「與 AI 管家無關的修正」（`isNoAccess`、錨點 id、hash 聚焦、AI 修改標籤）拆出來先合，還是等 3.1 整包合入？
2. **R2 的擋法放在哪裡（缺口 #2）**：前端擋、後端擋，還是兩邊都擋？要先請工程開發2 確認後端目前會不會擋。
3. **頂部說明列的文案（缺口 #10）**：要和 demo-script §0.1 一致，還是依後端模式（記憶體或 PG）顯示不同文字？
4. **刪除對話串（缺口 #6）**：要不要排進 demo 範圍？目前 demo 腳本沒有這一步。
5. **以他案帳號示範**：demo 要不要實際切到他案帳號展示「看不到」？如果要，#3 和 #8 要在展示前合入。

</details>
