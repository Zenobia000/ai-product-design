# 前端資訊架構 - InsightDock（demo）

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿（T75，文件規劃期：只寫文件，不動 `frontend/`）
>
> **語域:** L2 橋接（頁面、路由、導覽是工程詞；每頁的目的與人工把關點用業務詞）。
>
> **範本:** `VibeCoding_Workflow_Templates/17_frontend_information_architecture_template.md`，取用 §3 總覽、§4 旅程、§5 導航、§6 頁面規格、§7 路由、§8 跨頁資料、§9 檢查清單。視覺與元件細節不在本檔（見 [12 前端架構](./12_frontend_architecture.md)、[pen-alignment](./design/pen-alignment.md)）。
>
> **依據（權威順序）：** PRD US-001～012 → SRS（`docs/18_srs/`）→ 畫面規格（`docs/design/*-screens-spec.md`、[ai-guide-spec](./design/ai-guide-spec.md)）→ [ADR-010](./04_adr/ADR-010-ai-guide-assistant.md) → API 草案（`docs/06_api/`；GUIDE 草案在 `feat/guide-backend` 1b04b03，尚未整合）。本檔與上游衝突時以上游為準，並在 §10 登記。
>
> **實作現況:** 已實作 S1、S2、S5、S6、T1～T3、R1～R3（整合版）；外框、階段軌、AI 管家為 T66 WIP（`feat/frontend-guide-shell` 136351e，暫停、不整合）。其餘頁面只有規格與原型。

---

## 1. 目的與範圍

- **目的**：讓前端、後端、設計對「有哪些頁面、怎麼到達、每頁 AI 管家說什麼、哪些東西可以請 AI 修改」有同一份地圖。
- **範圍**：本輪 demo 的全部頁面（兩條路徑＋共用）、頁首階段軌、專案導覽、AI 管家面板、帳號切換與他案處理。
- **不在範圍**：CLIP（本輪延後）、PLAN-2 以後的版本操作頁、正式登入與權限管理（demo 不分角色）。

---

## 2. 設計原則

1. **兩條路徑分開**：0→1 與 1→100 的階段、決策詞、導覽項目都不混用（entry-screens-spec §4）。
2. **人工把關點只在主內容**：判定、核可、決策、匯出、開新輪次的按鈕只出現在主內容的決策區（`.decision`）；AI 管家只給「前往」（ADR-010 §2.4、§2.8）。
3. **每個決策區有固定錨點**：讓 AI 管家、階段軌、通知能把使用者「精準」帶到要做決定的地方（§7.3）。
4. **AI 只改三種草稿**：0→1 研究設定、測試計畫、未審核的交付物（ADR-010 U2）。其他頁面的 AI 管家只回答與引導。
5. **他案即不存在**：他案網址一律顯示「找不到或無權限」，不顯示外框中的專案資訊（§5.5）。

---

## 3. 資訊架構總覽

### 3.1 層次

```plaintext
InsightDock
├── 專案清單 /projects ……………………… S1（＋S2 建立專案對話框）
└── 專案 /projects/:pid（外框：頁首階段軌＋左側專案導覽＋右側 AI 管家）
    ├── 0→1 路徑
    │   ├── 研究設定 ……… /kickoff（S3）→ /kickoff/summary（S4）
    │   ├── 證據判定 ……… /evidence（T1）→ /evidence/issues/:issueId（T3）
    │   ├── 方向決策 ……… /direction（D1）→ /direction/decisions（D2）
    │   └── 交接 ………… /handoff（H1）→ /projects/:newPid/rounds/:roundId（H2）
    ├── 1→100 路徑
    │   ├── 測試計畫 ……… /plan（S5）、/plan/view（S6）
    │   ├── AI 預檢 ……… /precheck（P1）→ /precheck/runs/:runId（P2＋P3）
    │   ├── 證據判定 ……… /evidence（T1）→ /evidence/issues/:issueId（T3）
    │   ├── 改版方案 ……… /redesign（R1）→ /redesign/new?issue=（R2）→ /redesign/:proposalId（R3）
    │   ├── 複測對照 ……… /compare（C1）→ /compare/decisions（C2）
    │   └── 交付 ………… /delivery（X1）→ /delivery/drafts（X2）→ /delivery/exports（X3）
    └── 共用（兩條路徑都有入口）
        ├── 證據判定（同上）
        ├── 地端機敏分析 ……… /onprem（O1）→ /onprem/runs/:runId（O2）
        └── 審核佇列 ……… /review-queue（O3）
```

### 3.2 頁面總覽

| 代號 | 頁面 | 路徑 | 實作 | 規格 |
| --- | --- | --- | --- | --- |
| S1 | 專案清單 | 共用 | ✅ | entry §3 S1 |
| S2 | 建立專案（對話框） | 共用 | ✅ | entry §3 S2 |
| S3／S4 | 研究設定表單／總覽 | 0→1 | 規格 | entry §3 S3、S4；§8 |
| S5／S6 | 測試計畫表單／查閱 | 1→100 | ✅ | entry §3 S5、S6 |
| P1～P3 | AI 預檢準備、進度、候選清單 | 1→100 | 規格 | tria-prec §4；§9 |
| T1～T3 | 證據判定總覽、登錄、判定 | 共用 | ✅ | tria-prec §4 |
| D1／D2 | 方向決策、決策紀錄 | 0→1 | 規格 | dirc-reds §4；§9 |
| R1～R3 | 改版方案入口、提交、詳情與核可 | 1→100 | ✅ | dirc-reds §5 |
| C1／C2 | v1／v2 對照、決策紀錄 | 1→100 | 規格 | cmpr-dlvr §4；§9 |
| X1～X3 | 產生交付物、草稿、匯出 | 1→100 | 規格 | cmpr-dlvr §5；§9 |
| O1～O3 | 地端機敏分析、進度與結果、審核佇列 | 共用 | 規格 | onpr-hndf §5；§10 |
| H1／H2 | 已核可方向、新輪次 | 0→1 → 1→100 | 規格 | onpr-hndf §6；§10 |

---

## 4. 核心旅程

| 旅程 | 起點 | 經過的頁面 | 人工把關點（主內容的決策區） | demo 腳本 |
| --- | --- | --- | --- | --- |
| 0→1：從構想到帶進改版 | S1 | S2 → S3 → S4 → T1 → T3 → D1 → D2 → H1 → H2 | S3 確認判定條件、T3 判定、D1 方向決策、H1 開新輪次 | demo-script §1 |
| 1→100：從計畫到交付 | S1 | S2 → S5 → S6 → P1 → P3 → T1 → T3 → R2 → R3 → C1 → C2 → X1 → X2 → X3 | T3 判定、R3 核可、C1 採用決策、X2 匯出 | demo-script §2 |
| 機敏資料走地端 | 任一專案頁 | O1 → O2 → O3 | O1 指定走地端、O2 人工研判 | demo-script §2-7 |
| 請 AI 修改草稿 | S4／S6／X2 | 面板 → 差異預覽 → 套用 → 回到草稿頁 | 套用（人按） | ai-guide-spec §3.3 |
| 他案被擋 | 任一 URL | 無權限頁 | — | demo-script §2-1、§2-7 |

---

## 5. 導航結構

### 5.1 外框

| 區 | 內容 | 出現條件 |
| --- | --- | --- |
| 頁首 | 品牌（→ /projects）、**階段軌**、示範帳號選單、「AI 引導」開關 | 階段軌與開關只在「本專案成員」的專案頁 |
| 左側專案導覽 | 目前專案、← 所有專案、專案名與路徑、功能項目（§5.3） | 同上 |
| 主內容 | 各頁 | 一律 |
| 右側 AI 管家 | 引導卡、對話、輸入框（§6） | 同上；可收合（狀態存 sessionStorage）；窄螢幕改覆蓋 |

### 5.2 階段軌各段 → 頁面

階段與狀態由後端規則推算（ADR-010 §2.4；GUIDE 草案 §2.1）。後端回「頁面詞」（`route`），前端照下表轉成網址；`available=false` 或前端還沒有該頁時，標「尚未開放」且不是連結。

| 路徑 | 階段 key | 名稱 | 頁面詞 | 前往的網址 | 完成判準（後端） |
| --- | --- | --- | --- | --- | --- |
| 0→1 | kickoff | 研究設定 | kickoff | `/kickoff/summary`（無設定時 `/kickoff`） | 研究設定齊備且判定條件已確認 |
| 0→1 | triage | 證據判定 | evidence | `/evidence` | 至少一題有判定 |
| 0→1 | direction | 方向決策 | direction | `/direction` | 有方向決策 |
| 0→1 | handoff | 交接 | handoff | `/handoff` | 已開新輪次 |
| 1→100 | plan | 測試計畫 | plan | `/plan/view`（無計畫時顯示空狀態與「建立」） | 有完整的測試計畫 |
| 1→100 | precheck | AI 預檢 | precheck | `/precheck` | 有預檢 run 或報告 |
| 1→100 | triage | 證據判定 | evidence | `/evidence` | 至少一題有判定 |
| 1→100 | redesign | 改版方案 | redesign | `/redesign` | 有核可的方案 |
| 1→100 | compare | 複測對照 | compare | `/compare` | 有對照且有採用決策 |
| 1→100 | deliver | 交付 | deliverables | `/delivery/drafts`（尚未產生時 `/delivery`） | 有成功的匯出紀錄 |

其他頁面詞：`adoption` → `/compare#decide-area`（C1 決策區）；O1～O3 不在階段軌上（共用功能，從左側導覽進入）。

### 5.3 左側專案導覽

| 路徑 | 項目（依序） |
| --- | --- |
| 0→1 | 研究設定、證據判定、方向決策、交接、地端機敏分析 |
| 1→100 | 測試計畫、AI 預檢、證據判定、改版方案、複測對照、交付、地端機敏分析 |

- 目前項目：`aria-current="page"`＋粗體＋色條（不只靠顏色）；子頁（例如 `/evidence/issues/:id`）也算在所屬項目。
- 尚未實作的頁面：本輪只列出已實作者；新頁上線時補入。階段軌則一律列全段，未開放者標示。

### 5.4 帳號切換

- 頁首示範帳號選單（`GET /demo/accounts`），旁邊固定「示範帳號」字樣。
- 切換：寫入 sessionStorage、清空查詢快取、導回 `/projects`、AI 面板跟著關閉重開（對話串依帳號不同）。

### 5.5 他案與路徑不符

| 情況 | 行為 |
| --- | --- |
| 開他案或不存在的專案網址 | 主內容顯示「找不到這個專案，或你不是這個專案的成員」＋回專案清單；**不顯示**階段軌、專案導覽、AI 管家（避免洩漏專案名或狀態） |
| 開另一條路徑專屬的網址（例：0→1 專案開 `/plan`） | 導回 `/projects`，橫幅說明「『專案甲』是 0→1 專案，沒有測試計畫與改版方案」（T50 `RequirePath`）。0→1 研究設定頁上線後，改導回該專案的研究設定 |
| 多個查詢同時回 404 | 整頁只顯示一個無權限訊息（T66 修正的競態，`isNoAccess`） |

---

## 6. AI 管家：每頁的引導卡與可修改對象

面板頂部的**引導卡**由階段推算（不用模型）：「等 {who}：{what}」＋摘要＋「前往」按鈕（GUIDE 草案 `waiting_for`、`summary`、`next_actions`）。「可修改對象」是該頁登記給面板的草稿；有登記時，輸入框上方出現「問問題／請 AI 修改：{名稱}」切換（`mode` 由前端決定，GUIDE 草案 §7 #1）。

| 頁面 | 典型引導卡 | 「前往」落點（錨點） | 可修改對象（請 AI 修改） |
| --- | --- | --- | --- |
| S3／S4 研究設定 | 等研究員：補齊資料缺口／確認判定條件 | `/kickoff#criteria-confirm` | ✅ KickoffSetup 最新版（套用後判定條件確認會清空，需重新確認） |
| S5／S6 測試計畫 | 等研究員：補齊計畫缺漏 | `/plan/view#plan-detail` | ✅ TestPlan 最新版 |
| P1～P3 AI 預檢 | 等研究員：授權並啟動預檢／檢視候選 | `/precheck#authorize`、`/precheck/runs/:runId#candidates` | — |
| T1／T3 證據判定 | 等研究員：判定「{問題}」 | `/evidence/issues/:issueId#judge-area` | — |
| D1 方向決策 | 等 PM：決定方向（推進／轉向／補證／停止） | `/direction#decide-area` | — |
| R1～R3 改版方案 | 等設計師：提交方案／等 PM：核可 v{n} | `/redesign/new?issue=:id`、`/redesign/:proposalId#approve-area` | — |
| C1 複測對照 | 等 PM：記錄採用決策（採用／調整／暫緩／結束） | `/compare#decide-area` | — |
| X2 交付草稿 | 等 PM：審閱草稿並匯出 | `/delivery/drafts#export-area` | ✅ 未審核的 Deliverable（DLVR-1 完成後接，GUIDE 草案 G7） |
| O1～O3 地端分析 | 等成員：指定走地端／人工研判 | `/onprem#route-settings`、`/onprem/runs/:runId#manual` | — |
| H1／H2 交接 | 等 PM：開啟 1→100 新輪次 | `/handoff#open-round` | — |

**共通**：判定、核可、決策、匯出、開新輪次都**只有「前往」**；請 AI 代做時回拒絕卡（ai-guide-spec §3.5）。

---

## 7. URL 結構與路由

### 7.1 命名規範

- 一律在 `/projects/:pid` 底下；功能用名詞（`plan`、`evidence`、`redesign`…），子物件用 `/:id`。
- 篩選與指定版本用查詢字串（`?plan=`、`?issue=`、`?version=`）；畫面內的位置用 hash 錨點（§7.3）。
- 路由表集中在 `src/app/routes.tsx`，各功能目錄匯出自己的 route（12 號文件 §2）。

### 7.2 路由表

| 路由 | 頁面 | 路徑限制 | 實作 |
| --- | --- | --- | --- |
| `/` | → `/projects` | — | ✅ |
| `/projects` | S1（S2 為對話框） | — | ✅ |
| `/projects/:pid/kickoff` | S3 | 0→1 | 規格 |
| `/projects/:pid/kickoff/summary` | S4 | 0→1 | 規格 |
| `/projects/:pid/plan` | S5 | 1→100 | ✅ |
| `/projects/:pid/plan/view` | S6（`?plan=`） | 1→100 | ✅ |
| `/projects/:pid/precheck` | P1 | 1→100 | 規格 |
| `/projects/:pid/precheck/runs/:runId` | P2＋P3 | 1→100 | 規格 |
| `/projects/:pid/evidence` | T1 | 共用 | ✅ |
| `/projects/:pid/evidence/issues/:issueId` | T3 | 共用 | ✅ |
| `/projects/:pid/direction` | D1 | 0→1 | 規格 |
| `/projects/:pid/direction/decisions` | D2 | 0→1 | 規格 |
| `/projects/:pid/redesign` | R1 | 1→100 | ✅ |
| `/projects/:pid/redesign/new` | R2（`?issue=`） | 1→100 | ✅ |
| `/projects/:pid/redesign/:proposalId` | R3 | 1→100 | ✅ |
| `/projects/:pid/compare` | C1 | 1→100 | 規格 |
| `/projects/:pid/compare/decisions` | C2 | 1→100 | 規格 |
| `/projects/:pid/delivery` | X1 | 1→100 | 規格 |
| `/projects/:pid/delivery/drafts` | X2 | 1→100 | 規格 |
| `/projects/:pid/delivery/exports` | X3 | 1→100 | 規格 |
| `/projects/:pid/onprem` | O1 | 共用 | 規格 |
| `/projects/:pid/onprem/runs/:runId` | O2 | 共用 | 規格 |
| `/projects/:pid/review-queue` | O3 | 共用 | 規格 |
| `/projects/:pid/handoff` | H1 | 0→1 | 規格 |
| `/projects/:newPid/rounds/:roundId` | H2 | 新的 1→100 專案 | 規格 |
| `*` | 找不到頁面 | — | ✅ |

### 7.3 錨點（hash）

錨點元素一律 `tabindex="-1"`；網址帶 hash 時，外框在資料載入後把焦點移到該元素並捲動到可見處（T66 `useRouteFocus`，最多等 2 秒）。

| 錨點 | 所在頁面 | 用途 |
| --- | --- | --- |
| `#criteria-confirm` | S3 | 判定條件確認勾選 |
| `#plan-detail` | S6 | 測試計畫內容（套用 AI 修改後的落點） |
| `#authorize` | P1 | 授權範圍與啟動 |
| `#candidates` | P3 | 候選問題清單 |
| `#judge-area` | T3 | 判定區 |
| `#evidence-{evidenceId}` | T1、T3、R2、R3 | 單筆真人證據（引用回查） |
| `#ai-{issueId}` | T3 | AI 觀察（引用回查，折疊區自動展開） |
| `#decide-area` | D1、C1 | 方向決策／採用決策區 |
| `#approve-area` | R3 | 核可區 |
| `#export-area` | X2 | 匯出區 |
| `#route-settings`、`#manual` | O1、O2 | 地端指定、人工研判 |
| `#open-round` | H1 | 開啟新輪次 |

---

## 8. 跨頁資料

| 資料 | 載體 | 理由 |
| --- | --- | --- |
| 目前帳號 | React Context＋sessionStorage | 只有前端需要；重新整理保留 |
| 伺服器資料（專案、計畫、證據、方案…） | TanStack Query 快取，鍵以 `["projects", pid, …]` 開頭 | 切換帳號時整個清掉；套用 AI 修改後以專案為單位失效重抓 |
| 階段與下一步 | 查詢 `["projects", pid, "guide", "stage"]` | 送出訊息、套用、寫入決策後重抓 |
| 目前頁面的可修改草稿 | `GuideTargetContext`（頁面登記、離開自動取消） | 面板要知道能不能出現「請 AI 修改」 |
| AI 面板開合 | sessionStorage | 換頁保持 |
| 全站播報 | `AnnounceContext`＋live region | 存檔、套用、決策結果 |
| 一次性提示（flash） | 導頁時的 `location.state` | 存檔後到下一頁顯示結果 |

---

## 9. 檢查清單

- [x] 每個頁面都有路由、所屬路徑、規格出處（§3.2、§7.2）
- [x] 階段軌每一段都對到一個頁面或標明尚未開放（§5.2）
- [x] 每個人工把關點都有固定錨點，AI 管家只導向不代做（§6、§7.3）
- [x] AI 可修改的對象只限三種草稿（§6；ADR-010 U2）
- [x] 他案不顯示外框中的專案資訊（§5.5）
- [x] 對話只有自己看得到（已決）
- [ ] 「前往」精準落到決策區：需要後端回傳目標物件（§10 #1，交給工程開發1）
- [ ] 地端不可用時「套用」是否停用：待 PM／使用者確認（§10 #2）
- [ ] 0→1 研究設定上線後，「路徑不符」改導回研究設定（§5.5）

---

## 10. 待確認與對後端的需求

| # | 項目 | 建議 | 找誰 |
| --- | --- | --- | --- |
| 1 | 「前往」精準落點 | 見 [ai-guide-spec §7.1](./design/ai-guide-spec.md) 的需求清單（`next_actions[].target`、`redirect_target`） | 工程開發1 |
| 2 | 地端不可用時「套用」 | 建議**不停用**，加說明（ai-guide-spec §4.1） | PM → 使用者 |
| 3 | 對話串可見範圍 | **已決（使用者 2026-12-21）**：只有自己看得到，每人一串；切換帳號時換串（ai-guide-spec §3.8） | — |
| 4 | 階段軌名稱（1→100 第 4、5 段） | 依 PRD US-012：「改版方案」「複測對照」；ADR-010 §2.4 舊稱「改版核可」「比較與決策」 | 架構師 T67 |
| 5 | 地端分析（O1～O3）放在哪一段 | 不放階段軌，從左側導覽進入；若要放，需新增階段 | PM |
