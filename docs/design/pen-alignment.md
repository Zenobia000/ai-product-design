# 前端視覺對齊 .pen 設計檔（T58）

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 已套用到 PLAN-1、TRIA-1、REDS-1 畫面
>
> **來源**：使用者提供的 `prodvigator-daybreak_v2.pen`（Pencil v2.28），放在主目錄 `docs/archive/`，**未加入 git**（檔案含 fileToken）。本次只唯讀讀取，沒有複製進 repo。
>
> **原則**：只參考介面（色票、字級、間距、圓角、陰影、版面模式）；文案、流程、資料一律照我們的規格（`docs/design/*-screens-spec.md`）。`.pen` 的示範內容（專案名、證言、品牌名 ProdVigator）都不採用。
>
> **範圍**：`frontend/src/styles/`、外框（`AppShell`）、共用元件樣式。`design/prototypes/` 的原型不改。

---

## 1. 版本選擇

| page | 內容 | 判斷 |
| --- | --- | --- |
| 页面 1 | 01 開始～08 交付文件，一個階段一個畫面；元件最齊、最精簡 | **主要參考** |
| 競品超越版 | 页面 1 的擴充：依「0→1 找方向／1→100 做測試／1→100 做迭代」切分，外框相同，但多數步驟是 MVP 範圍外的功能（社群痛點、Persona 辯論、AI 內測受測人設、自動產原型、相似度報告），且附「對標某競品」註記 | 只在页面 1 沒有的畫面時參考（例：之後 CMPR 的「複測對照」） |
| 航儀版 UI | 只有 2 個 rectangle（嵌入圖），沒有可用結構 | 不採用 |
| 5W1H 方案探索 | KICK 反問式需求的三個探索稿，不是應用畫面 | KICK-1 畫面時再參考 |

四個 page 共用同一套 26 個 token 與同一個應用外框，差別在內容範圍，不是視覺系統，因此不需請使用者選（PM 2026-12-21 同意）。

---

## 2. Token 對照

### 2.1 色彩

| .pen token | .pen 原值 | 前端（`tokens.css`） | 用途 |
| --- | --- | --- | --- |
| text-primary | #18171C | `--text-primary` 同值 | 內文、標題 |
| text-secondary | #55545E | 同值 | 次要文字 |
| text-muted | #62616B | 同值 | 說明、表頭 |
| text-nav | #6A6973 | 同值 | 導覽項目 |
| text-tertiary | #72717B | **#6D6C76（調整）** | 導覽小標、路徑標籤 |
| text-brand | #A55F25 | **#A05C24（調整）** | 連結、目前導覽項、決策卡標題、AI 標籤文字 |
| brand-primary | #E28F40 | 同值，**只作裝飾** | 品牌點、目前導覽色條、決策卡邊框 |
| bg-page／surface／muted／well／selected | #FBFAFB／#FFF／#F0F0EC／#F4F4F2／#FDF6ED | 同值 | 頁面、卡片、標籤底、凹槽、選取與決策卡底 |
| border-default | #18171C14 | 同值（rgba） | 表格列分隔、外框分隔線（裝飾） |
| border-card | #E2E2DE | 同值 | 卡片外框（裝飾） |
| border-strong | #18171C33 | **#85848E（調整）** | 按鈕、輸入框邊框 |
| action-primary | #29262F | 同值 | 主要按鈕底 |
| evidence-human | #45444C | 同值 | 真人證據實線框、「● 真人證據」chip 底 |
| success／warning／error（＋-bg） | 見 .pen | 同值 | 狀態標籤、橫幅 |
| — | — | **`--ai-line` #C57C38（新增）** | AI 觀察的虛線框 |
| start-* | — | 未使用 | 只用在 01 開始頁，我們沒有對應畫面 |

舊的語意變數（`--bg`、`--surface`、`--accent`、`--ok-*`、`--ai-*`…）保留為別名，指向上面的 .pen 色票，既有元件不用改名。

### 2.2 字型、字級、圓角、陰影、間距

| 項目 | .pen | 前端 |
| --- | --- | --- |
| 字型 | Noto Sans TC（內文）、Manrope（拉丁字、數字） | `"Manrope", "Noto Sans TC", system-ui, "Microsoft JhengHei"…`。**不載入網路字型**（demo 不對外連線）；沒安裝時退回系統字型 |
| 字級 | 內文 14、小字 12／13、卡片標題 18／20、頁標題 26/800 | `--fs-*`：12、13、14（內文）、16、18、20、26 |
| 圓角 | 卡片 24、按鈕與標籤 999、小元件 12、凹槽 16 | `--radius-lg` 24、`--radius-pill` 999、`--radius-sm` 12、`--radius-md` 16 |
| 陰影 | 卡片 0 2 8 #18171C0D；對話框 0 24 64 #18171C4D | `--shadow-card`、`--shadow-dialog` |
| 間距 | 4、8、12、16、20、24、28（Artifact Area padding 28、區塊 gap 20） | `--space-1`～`--space-7` |

### 2.3 版面模式

| .pen 元件 | 前端套用 |
| --- | --- |
| Top Bar（白底、底線、高 65） | `AppShell` 頁首：品牌點＋InsightDock、右側示範帳號選單 |
| Project Nav（左側，「目前專案」、返回、專案名＋路徑、項目） | `ProjectNav` 改為左側欄，專案內頁面由 `AppShell` 統一顯示；目前項目＝text-brand 粗體＋淺底＋左色條＋`aria-current` |
| Artifact Area（bg-page、padding 28） | `main` |
| 卡片（白底、24 圓角、border-card、淺陰影） | `.card` |
| Evidence Table（白底大圓角容器、表頭 12/700 muted、列分隔線） | `table.data` |
| Status Tag（膠囊、12/700、狀態色底） | `.tag`、`.tag.ok`、`.tag.warn` |
| Human Chip（evidence-human 底、白字） | 「● 真人證據」標籤 |
| AI Draft Tag（虛線框 4/3、品牌色文字） | 「◇ AI 觀察・不是證據」標籤與 AI 卡片虛線框 |
| Decision Card（bg-selected 底、brand-primary 框、「等你決定」） | R3 核可區（「等 PM 決定：核可這個版本嗎？」）、T3 判定區（「等研究員判定：這個問題成立嗎？」） |
| 按鈕三級（主要＝action-primary 實心膠囊、次要＝白底框線膠囊、文字） | `button.primary`、`button` |

---

## 3. 對比度調整（WCAG 2.1 AA）

以相對亮度公式逐一計算 .pen 原值；半透明邊框以疊在白底後的顏色計算。

| token | .pen 原值 | 問題 | 調整後 | 結果 |
| --- | --- | --- | --- | --- |
| text-tertiary | #72717B | bg-muted 4.21、bg-well 4.37、bg-selected 4.49（< 4.5） | #6D6C76 | 4.53～5.18 |
| text-brand | #A55F25 | bg-muted 4.31、bg-well 4.47（< 4.5） | #A05C24 | 4.54～5.18 |
| border-strong | #18171C33（≈#D1D1D2） | 按鈕與輸入框邊框 1.53（< 3:1） | #85848E（.pen 自己使用的灰） | 白底 3.69、bg-page 3.55 |
| brand-primary | #E28F40 | 文字 2.55、邊框 2.55 | **不改值，改用途**：只作裝飾；AI 虛線框另用 `--ai-line` | — |
| AI 虛線框 | brand-primary | 2.55（< 3:1） | `--ai-line` #C57C38 | 白底 3.33、bg-selected 3.10 |
| 橫幅內連結 | text-brand | error-bg 上不足 4.5 | 連結沿用橫幅文字色＋底線 | error／warning／success 在各自底色上 5.59／5.28／4.69 |
| 焦點框 | （.pen 無） | — | `--focus` #18171C＋2px 白色光暈（沿用 T36 原則） | 17.12 |

`border-card`（1.30）與 `border-default`（1.17）不調整：只用在卡片、表格列的**裝飾性**外框與分隔線，元件靠底色、陰影與文字辨識，不靠框線（WCAG 1.4.11 只要求辨識元件所需的視覺資訊）。

`.pen` 的字級以 14px 為內文。WCAG 沒有最小字級規定，維持 14px；行高 1.6。

---

## 4. 刻意不照 .pen 的地方

| .pen 有 | 我們的做法 | 理由 |
| --- | --- | --- |
| 右側 Steward Panel（AI 管家聊天） | 不做 | MVP 沒有此功能；容易讓人以為 AI 在替人做決定，與「AI 只提供參考、決定由人做」衝突（PM 同意） |
| 頂列單線階段軌（需求→研究→設計→開發→測試） | 不做 | 我們是兩條路徑，且沒有「目前在哪一階段」的資料；導覽由左側依路徑顯示的專案導覽負責，避免兩套導覽（PM 同意） |
| 左側導覽項目（專案總覽、產品需求、研究中心、設計方案…） | 用我們的模組名稱（測試計畫、證據判定、改版方案），依專案路徑顯示 | 名稱與項目跟 SRS／規格走；0→1 專案目前只顯示證據判定 |
| 品牌名 ProdVigator、日出 Logo | InsightDock＋品牌色圓點 | 示範內容不採用 |
| 「真人 N 位」chip | 「● 真人證據」 | 我們的卡片是一筆證據一張，不聚合人數；文案依 tria-prec 規格 |
| AI 標籤的 sparkles 圖示 | 「◇」符號＋文字 | 不引入圖示套件；文字本身已區分 |
| 篩選膠囊（全部／真人／AI 推測／待複核）、證言媒體片段 | 本輪不做 | 不在 TRIA-1／REDS-1 範圍（CLIP 延後） |
| brand-primary 作為文字色 | 不用；文字用 text-brand | 對比不足 |

---

## 5. 驗證

| 項目 | 結果 |
| --- | --- |
| `npm run build` | 通過 |
| Vitest | 33／33 通過（3 次連跑） |
| Playwright＋axe | 4／4 通過；每個有資料的畫面（S1、S5、S6、T1、T2、T3、R1、R2、R3、無權限、導回後清單、0→1 證據判定）axe 違規 0；PLAN-1 旅程每個 Tab 停留點焦點框可見 |
| 修正過的問題 | ① 登錄證據對話框加大間距後超出視窗、儲存按鈕點不到 → 對話框改為框內捲動（max-height 90vh）。② 無權限橫幅中的連結對比不足（axe）→ 連結沿用橫幅文字色。③ 程式移焦點到 h1 時出現白色光暈 → h1 不套光暈 |
| 對照截圖 | before／after 各 8 張（S1、S5、S6、T1、T2、T3、R1、R3），存在本機暫存區，未提交 |

**未驗證**：真實螢幕報讀器、Edge、200% 縮放與窄螢幕重排；Manrope 的實際字面（本機只裝了 Noto Sans TC，截圖的中文是 Noto Sans TC，拉丁字與數字退回系統字型）。
