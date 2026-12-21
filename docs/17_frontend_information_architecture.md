# 前端資訊架構 - InsightDock（demo）

> **版本:** v0.2 | **更新:** 2026-12-21 | **狀態:** 草稿（T75 → T96，文件規劃期：只寫文件，不動 `frontend/`）
>
> **v0.2 改動（T96，D-005 範圍擴大）**：使用者決定「競品超越版」設計稿全部功能進首版。新增 §3.3「畫面 → F 對照」；§3.1、§3.2、§7.2 加入 F01～F17 的新畫面（0→1 九步、1→100 測試四步、迭代四步）；§5.2 新增 §5.2.1 擴充後的階段軌（提議）；§5.3 導覽擴充；§6、§7.3 補新畫面的引導卡與錨點；§10 新增待確認 #6～#10。F 編號為暫用，待 T93 對應成 US。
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
2. **人工把關點由人按**：判定、核可、決策、匯出、開新輪次的按鈕在主內容的決策區（`.decision`）；AI 面板也可放同一按鈕，按下後二次確認、記錄者是按的人（Q-007；ai-guide-spec §3.9）。AI 管家只給「前往」（ADR-010 §2.4、§2.8）。
3. **每個決策區有固定錨點**：讓 AI 管家、階段軌、通知能把使用者「精準」帶到要做決定的地方（§7.3）。
4. **AI 只改五種草稿**：0→1 研究設定、測試計畫、未審核的交付物（ADR-010 U2），加上問卷題目與概念書草稿（使用者決定 b）。其他頁面的 AI 管家只回答與引導。
5. **他案即不存在**：他案網址一律顯示「找不到或無權限」，不顯示外框中的專案資訊（§5.5）。

---

## 3. 資訊架構總覽

### 3.1 層次

```plaintext
InsightDock
├── 專案清單 /projects ……………………… S1（＋S2 建立專案對話框）
└── 專案 /projects/:pid（外框：頁首階段軌＋左側專案導覽＋右側 AI 管家）
    ├── 0→1 路徑（D-005 擴充後依設計稿九步：N0～N8 ＋ 既有 S3／S4、T、D、H）
    │   ├── 對話式建立 …… /projects（N0，F01）
    │   ├── 反問補齊 …… /kickoff/clarify（N1，F02）
    │   ├── 痛點分群 …… /pains（N2，F03）
    │   ├── 辯論報告 …… /debate（N3，F04；第二層 ?report=1）
    │   ├── 缺口與問卷 …… /gaps（N4，F05；外部填答 /s/:token）
    │   ├── 問卷統計與證言 …… /research（N5，F06；第二層 ?report=1）
    │   ├── 概念書 …… /concept（N6，F07；第二層 ?book=1）
    │   ├── 視覺提案 …… /prototype/proposals（N7，F08）
    │   ├── HTML 原型 …… /prototype/:versionId（N8，F08）
    │   ├── 研究設定 ……… /kickoff（S3）→ /kickoff/summary（S4）
    │   ├── 證據判定 ……… /evidence（T1）→ /evidence/issues/:issueId（T3）
    │   ├── 方向決策 ……… /direction（D1）→ /direction/decisions（D2）
    │   └── 交接 ………… /handoff（H1）→ /projects/:newPid/rounds/:roundId（H2）
    ├── 1→100 路徑（D-005 擴充：測試四步 A1／A2、I1、M1、Q1；迭代四步 R、C1＋、L1、X4）
    │   ├── AI 受測人設 …… /precheck/personas（A1，F09）
    │   ├── AI 內測結果 …… /precheck/runs/:runId（A2，F10；擴充 P2／P3）
    │   ├── 主訪副手 …… /sessions/:sessionId/live（I1，F11）
    │   ├── 轉錄遮蔽 …… /sessions/:sessionId/redaction（M1，F12）
    │   ├── 初測報告 …… /rounds/:roundId/report（Q1，F13）
    │   ├── 分享連結與上線成效 …… /delivery/share、/delivery/outcomes（X4，F16；外部 /share/:token）
    │   ├── 測試計畫 ……… /plan（S5）、/plan/view（S6）
    │   ├── AI 預檢 ……… /precheck（P1）→ /precheck/runs/:runId（P2＋P3）
    │   ├── 證據判定 ……… /evidence（T1）→ /evidence/issues/:issueId（T3）
    │   ├── 改版方案 ……… /redesign（R1）→ /redesign/new?issue=（R2）→ /redesign/:proposalId（R3）
    │   ├── 複測對照 ……… /compare（C1）→ /compare/decisions（C2）
    │   └── 交付 ………… /delivery（X1）→ /delivery/drafts（X2）→ /delivery/exports（X3）
    └── 共用（兩條路徑都有入口）
        ├── 證據判定（同上）
        ├── 地端機敏分析 ……… /onprem（O1）→ /onprem/runs/:runId（O2）
        ├── 審核佇列 ……… /review-queue（O3）
        ├── 決策紀錄 ……… /decisions（L1，F15）
        └── 版本紀錄 ……… 任一草稿頁 ?versions=1（V1，F17）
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
| N0～N8 | 對話式建立、反問補齊、痛點分群、辯論報告、缺口與問卷、問卷統計與證言、概念書、視覺提案、HTML 原型 | 0→1（N0 共用） | 規格（D-005） | [zero-to-one-expansion](./design/zero-to-one-expansion-screens-spec.md) |
| A1／A2 | AI 受測人設、AI 內測結果（熱點圖、點擊圖、路徑重播） | 1→100 | 規格（D-005） | [one-to-hundred-expansion](./design/one-to-hundred-expansion-screens-spec.md) |
| I1／M1／Q1 | 主訪副手、轉錄遮蔽、初測報告 | 1→100 | 規格（D-005） | 同上 |
| C1＋／L1／X4 | 複測擴充、決策紀錄凍結卡、分享連結與上線成效 | 1→100（L1 共用） | 規格（D-005） | 同上 |
| V1 | 已儲存與版本紀錄（外框） | 共用 | 規格（D-005） | [shell-expansion](./design/shell-expansion-spec.md) |

### 3.3 畫面 → F 對照（D-005）

F 編號來自範圍擴大簡報（暫用，T93 會在 PRD 對應成 US）。每個 F 至少對到一個畫面規格。

| F | 功能 | 畫面 | 規格 |
| --- | --- | --- | --- |
| F01 | 對話式建立專案 | N0（S2 表單保留為替代） | zero-to-one-expansion N0 |
| F02 | 一次一題反問補齊 | N1（接 S3／S4 判定條件確認） | zero-to-one-expansion N1 |
| F03 | 社群痛點收集與分群 | N2 | zero-to-one-expansion N2 |
| F04 | Persona 辯論（兩層） | N3 | zero-to-one-expansion N3 |
| F05 | 競品缺口與專家問卷（含手機預覽） | N4、外部填答頁 | zero-to-one-expansion N4 |
| F06 | 問卷統計與證言回查（兩層） | N5 | zero-to-one-expansion N5 |
| F07 | 概念書（兩層）＋相似度報告 | N6（方向決策仍在 D1） | zero-to-one-expansion N6 |
| F08 | 自動產原型 | N7 視覺提案、N8 HTML 原型 | zero-to-one-expansion N7、N8 |
| F09 | AI 受測人設 | A1 | one-to-hundred-expansion A1 |
| F10 | AI 內測視覺化（熱點圖、點擊圖、路徑重播） | A2 | one-to-hundred-expansion A2 |
| F11 | 真人主訪 AI 副手 | I1 | one-to-hundred-expansion I1 |
| F12 | 轉錄與去識別化（含影片） | M1 | one-to-hundred-expansion M1 |
| F13 | 初測報告 | Q1 | one-to-hundred-expansion Q1 |
| F14 | 複測對照擴充 | C1＋（C1 v2 增量） | one-to-hundred-expansion C1 |
| F15 | 決策紀錄凍結卡 | L1 | one-to-hundred-expansion L1 |
| F16 | 唯讀分享連結、上線成效 | X4 | one-to-hundred-expansion X4 |
| F17 | 外框：已儲存、版本紀錄、AI 面板角色 | V1、頂列狀態 | [shell-expansion](./design/shell-expansion-spec.md) |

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

#### 5.2.1 D-005 擴充後的階段軌（提議，待 T93 對齊 PRD US-012、架構師對齊 ADR-010 §2.4）

設計稿是「0→1 找方向 9 步、1→100 做測試 4 步、做迭代 4 步」。階段軌一段可以包含多個畫面，避免軌太長（每段 1 個詞）。

| 路徑 | 段 | 包含的畫面 | 預設前往 |
| --- | --- | --- | --- |
| 0→1 | 說出想法 | N0、N1、S3／S4 | `/kickoff/clarify` |
| 0→1 | 痛點與辯論 | N2、N3 | `/pains` |
| 0→1 | 缺口與問卷 | N4、N5、T1～T3 | `/gaps`（回收後 `/research`） |
| 0→1 | 概念與方向 | N6、D1／D2 | `/concept` |
| 0→1 | 產出原型 | N7、N8、H1 | `/prototype/proposals` |
| 1→100 | 測試計畫 | S5／S6 | `/plan/view` |
| 1→100 | AI 內測 | A1、A2（原 P1～P3） | `/precheck/personas` |
| 1→100 | 真人測試 | I1、M1、T1～T3 | `/sessions` 最新一場 |
| 1→100 | 初測報告 | Q1 | `/rounds/:roundId/report` |
| 1→100 | 改版方案 | R1～R3 | `/redesign` |
| 1→100 | 複測對照 | C1＋、C2 | `/compare` |
| 1→100 | 交付 | X1～X4 | `/delivery/drafts` |

決策紀錄 L1、地端分析 O1～O3、版本紀錄 V1 不在階段軌上。

### 5.3 左側專案導覽

| 路徑 | 項目（依序） |
| --- | --- |
| 0→1 | 研究設定、痛點、辯論、缺口與問卷、研究報告、概念書、方向決策、原型、交接、決策紀錄、地端機敏分析 |
| 1→100 | 測試計畫、AI 內測、真人測試、證據判定、初測報告、改版方案、複測對照、交付、決策紀錄、地端機敏分析 |

> D-005 後項目變多：導覽依階段分組（組名＝§5.2.1 的段名），組內列畫面；目前組預設展開，其他組收合（`<details>`／按鈕＋`aria-expanded`）。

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
| N1 反問補齊 | 等 研究員：回答第 n 題 | `/kickoff/clarify#question` | ✅ 需求草稿（同 KickoffSetup） |
| N2 痛點分群 | 等 PM：選要往下做的痛點 | `/pains#pick-pains` | — |
| N3 辯論報告 | 等 PM：回答報告裡 n 題 | `/debate?report=1#debate-questions` | — |
| N4 缺口與問卷 | 等 研究員：確認題目並產生填答連結 | `/gaps#send-survey` | ✅ 問卷題目草稿（使用者決定 b） |
| N5 問卷統計 | 等 研究員：複核證言／採納結論 | `/research?report=1#adopt-research` | — |
| N6 概念書 | 等 PM：到方向決策頁決定 | `/direction#decide-area` | ✅ 概念書草稿（使用者決定 b） |
| N7／N8 原型 | 等 設計者：選視覺提案／確認原型 | `/prototype/proposals#pick-proposal` | — |
| A1／A2 AI 內測 | 等 研究員：確認受測人設／把問題轉觀察表 | `/precheck/personas#start-run`、`/precheck/runs/:runId#issues` | — |
| I1 主訪 | 等 主訪者：進行第 n 場 | `/sessions/:sessionId/live` | — |
| M1 轉錄遮蔽 | 等 研究員：確認 n 處遮蔽 | `/sessions/:sessionId/redaction#redaction-list` | — |
| Q1 初測報告 | 等 設計師：依報告提改版方案 | `/redesign` | — |
| X4 分享與成效 | 等 PM：錄入上線數值 | `/delivery/outcomes#outcome-form` | — |

**共通**：判定、核可、決策、匯出、開新輪次在引導卡上有「前往」，也可放由人按下的同名按鈕（二次確認，Q-007）；在對話裡請 AI 代做時回拒絕卡（ai-guide-spec §3.5）。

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
| `/projects`（上半部對話入口） | N0 | 共用 | 規格（D-005） |
| `/projects/:pid/kickoff/clarify` | N1 | 0→1 | 規格（D-005） |
| `/projects/:pid/pains` | N2 | 0→1 | 規格（D-005） |
| `/projects/:pid/debate`（`?report=1` 第二層） | N3 | 0→1 | 規格（D-005） |
| `/projects/:pid/gaps` | N4 | 0→1 | 規格（D-005） |
| `/s/:token` | 專家問卷填答（系統外的人；無外框、無 AI 面板） | — | 規格（D-005） |
| `/projects/:pid/research`（`?report=1` 第二層） | N5 | 0→1 | 規格（D-005） |
| `/projects/:pid/concept`（`?book=1` 第二層） | N6 | 0→1 | 規格（D-005） |
| `/projects/:pid/prototype/proposals` | N7 | 0→1 | 規格（D-005） |
| `/projects/:pid/prototype/:versionId` | N8 | 0→1（1→100 也可檢視） | 規格（D-005） |
| `/projects/:pid/precheck/personas` | A1 | 1→100 | 規格（D-005） |
| `/projects/:pid/precheck/runs/:runId`（分頁參數 `?tab=`） | A2（擴充 P2／P3） | 1→100 | 規格（D-005） |
| `/projects/:pid/sessions/:sessionId/live`（`?view=observer` 旁聽） | I1 | 1→100 | 規格（D-005） |
| `/projects/:pid/sessions/:sessionId/redaction` | M1 | 1→100 | 規格（D-005） |
| `/projects/:pid/rounds/:roundId/report` | Q1 | 1→100 | 規格（D-005） |
| `/projects/:pid/decisions`（`?id=` 展開凍結卡） | L1 | 共用 | 規格（D-005） |
| `/projects/:pid/delivery/share`、`/projects/:pid/delivery/outcomes` | X4 | 1→100 | 規格（D-005） |
| `/share/:token` | 唯讀分享頁（無外框、無 AI 面板） | — | 規格（D-005） |
| 任一草稿頁 `?versions=1` | V1 版本紀錄抽屜 | 共用 | 規格（D-005） |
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
| `#question` | N1 | 目前這一題 |
| `#pick-pains` | N2 | 選痛點與「採納」 |
| `#debate-questions` | N3 第二層 | 報告裡要人回答的題目 |
| `#send-survey` | N4 | 產生填答連結（平台不代寄 Email） |
| `#adopt-research` | N5 第二層 | 採納研究結論 |
| `#pick-proposal` | N7 | 選視覺提案 |
| `#start-run`、`#issues` | A1、A2 | 開始內測、問題清單 |
| `#redaction-list` | M1 | 遮蔽建議清單 |
| `#outcome-form` | X4 | 上線成效錄入 |
| `#decision-{id}` | L1 | 單筆決策的凍結卡 |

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
- [x] AI 可修改的對象只限五種草稿（§6；ADR-010 U2＋使用者決定 b）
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
| 6 | AI 面板內放決策按鈕 | **已決（Q-007）**：可放，二次確認、記錄者是按的人（ai-guide-spec §3.9） | — |
| 7 | AI 角色名 | **已決（Q-008）**：研究大師／設計大師／開發大師（shell-expansion §3.3 選項 C） | — |
| 8 | 擴充後的階段軌（§5.2.1）與 PRD US-012 的階段清單 | 提議；名稱與分段待 T93、ADR-010 §2.4 對齊 | T93、架構師 |
| 9 | 外部頁 `/s/:token`、`/share/:token` 的身分、保存與撤銷（簡報待決 #4、#5） | 畫面先做無外框、唯讀、可撤銷；規則待定 | 使用者、架構師 |
| 10 | AI 可修改對象是否擴到問卷題目、概念書（ADR-010 U2 目前只有三種） | **已決（決定 b）**：兩者都可請 AI 修改；ADR-010 U2 文字待架構師同步 | 架構師 |
