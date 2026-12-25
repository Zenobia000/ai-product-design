# MVP 頁面清單與共用元件規格

> **版本:** v0.2 | **更新:** 2026-12-25 | **狀態:** 草稿，供 P1／P2 前端開發使用
>
> **語域:** L3（畫面文案為 L1）。
>
> **依據:** MVP 融合計畫（使用者 2026-12-25 核准，含「循環原則」）、[MVP 融合契約](../06_api/MVP-merge-contract.md)（草案 v2，commit `5805ee1`，下稱「契約」）、新版設計稿（下稱 pen）。畫面代號如 `S9bD7` 是 pen 的節點 ID，可在 `origin/HONG_UI_design_test` 分支的 `HONG_UI_design_test/app/src/generated/index.ts` 對到畫面檔。
>
> **來源縮寫:** `N/`＝`_import/idea2poc/frontend/src/next/`；`I/`＝`_import/idea2poc/frontend/src/`；`H/`＝`_import/product_hatcher/src/web/`；`R/`＝`_import/product_hatcher/src/report/`。
>
> **設計稿只取介面。** 示範專案、人名、數字與品牌字樣都不帶入；本檔例句的 `{…}` 是要填入的資料。

## 0. 先讀這裡

- 共 **19 頁**：開始 3、0→1 8、內測 4、改版與結案 4；另有 1 個共用的「找不到／尚未開放」頁，不計入。
- 開工順序：§3 共用元件 → 線 A 做 P04～P11，線 B 做 P12～P19；P01～P03 跟外殼一起做。
- 契約缺口的處理結果在 §6，以 `G1`…標示。**契約沒有的端點不要做假按鈕**。
- 標「**pen 未提供**」的狀態，用 §3 的元件組合，不另外設計新樣式。

### 0.1 全站規則

1. AI 產出一律標「AI 推測」或「AI 觀察・待真人確認」。AI 不代替人做決定，等待決定時不倒數、不自動選。
2. **每一步都能回頭重做，不設次數上限**（§2）。畫面不出現「剩餘次數」「第 n 次／共 m 次」這類文案。AI 自己修正的輪數也不顯示成使用者的額度。
3. 花費到上限是「已暫停」，不是失敗（§2.4）。
4. 真人測試、複測對照、決策紀錄只留停用入口，寫「尚未開放」。
5. 沒有資料就不畫該區塊，不補預設數字。**不顯示預估剩餘時間**：pen 有畫「大約還要」，契約沒有這個值。
6. 所有文字用台灣繁體中文；AI 角色名是「研究大師（AI）」「設計大師（AI）」「開發大師（AI）」。
7. 產品名放在單一常數（`shared/ui/brand.ts`），用 InsightDock，不散落在各元件（§7）。

## 1. 頁面清單

路由用 React Router；`:pid` 是專案 ID。資料夾在 `frontend/src/` 底下。端點省略前綴 `/api/projects/{pid}`；以 `/api` 開頭的是完整路徑。專案內每頁都另外用到 `GET /api/projects/{pid}`、`GET /flow` 與 `GET /events`，表中不重複。先讀 `/flow` 的 `last_event_id` 再連 `/events`，避免從第一筆重播。

### 1.1 總表

| # | 頁面 | 路由 | pen | 資料夾 | 左欄項目 | 階段列 |
|---|---|---|---|---|---|---|
| P01 | 首頁：說出想法 | `/` | `APp94`、`mkKri` | `features/start/home` | （首頁側欄） | 無 |
| P02 | 全部專案 | `/projects` | pen 未提供（只有入口文字） | `features/start/projects` | （首頁側欄） | 無 |
| P03 | 專案總覽 | `/projects/:pid` | pen 未提供（只有導覽項） | `features/start/overview` | 專案總覽 | 目前階段 |
| P04 | 反問補齊需求 | `/projects/:pid/discovery/intake` | `S9bD7` | `features/discovery/intake` | 產品需求 | 需求 |
| P05 | 痛點收集 | `…/discovery/pains` | `JRes7` | `features/discovery/pains` | 研究中心 | 研究 |
| P06 | 人設辯論 | `…/discovery/debate` | `A2wRq`、`d6Eexs` | `features/discovery/debate` | 研究中心 | 研究 |
| P07 | 競品缺口與專家問卷 | `…/discovery/gap` | `NmTxF` | `features/discovery/gap` | 研究中心 | 研究 |
| P08 | 真人證據 | `…/discovery/evidence` | `yXwb9`、`nmV0k` | `features/discovery/evidence` | 研究中心 | 研究 |
| P09 | 概念書與方向 | `…/discovery/concept` | `OtEI0`、`uFY6n` | `features/discovery/concept` | 產品需求 | 研究 |
| P10 | 選視覺提案 | `…/discovery/style` | `TfxGa` | `features/discovery/style` | 設計方案 | 設計 |
| P11 | 可互動原型 | `…/discovery/prototype` | `NWiju` | `features/discovery/prototype` | 開發原型 | 開發 |
| P12 | 上傳產品介面 | `/upload` | `ZQ8ze` | `features/testing/upload` | 開發原型 | 開發 |
| P13 | 受測人設與測試計畫 | `/projects/:pid/testing/personas` | `m4ONLF`、`Vkjs1` | `features/testing/personas` | 開發原型 | 開發 |
| P14 | 內測執行中 | `…/testing/runs/:rid` | `j0oNS` | `features/testing/run` | 開發原型 | 開發 |
| P15 | 內測報告（手機／網頁／點擊圖） | `…/testing/runs/:rid/report` | `rpj4O`、`krey3`、`D4eok` | `features/testing/report` | 開發原型 | 開發 |
| P16 | 改版方案比較 | `…/iteration/proposals` | `sC1WU` | `features/iteration/proposals` | 設計方案 | 設計 |
| P17 | AI 修改介面中 | `…/iteration/revising` | `llf6a` | `features/iteration/revising` | 設計方案 | 設計 |
| P18 | 改版完成 | `…/iteration/revisions/:v` | `X9dTv4` | `features/iteration/done` | 設計方案 | 設計 |
| P19 | 結案 PRD 與上線成效 | `…/iteration/closing-prd` | `DzUbI` | `features/iteration/closing-prd` | 交付文件 | 全部完成 |

- 左欄與階段列的對應照 pen：**AI 內測屬於「開發原型」**，「測試驗證」專指真人測試，所以停用。
- pen 的 P09 左欄亮「產品需求」、階段列亮「研究」，照做。
- P06、P08、P09 的第二層是彈窗，網址加 `?view=report`；重新整理後彈窗仍開著，返回鍵可關閉。
- P15 的圖表用 `?view=stuck`（卡點圖，預設）或 `?view=clicks`（點擊圖）；每一輪內測只用一種裝置：網頁（1280×800，預設）或**手機尺寸**（390×844），舞台依這一輪的裝置換版面。畫面一律寫「手機尺寸」，不寫「手機測試」：這是用瀏覽器開成手機大小，不是用真手機測。
- 停用入口（無頁面）：左欄「測試驗證」「決策紀錄」；P18 選項「交給真人測試」；P15 的「拿去給真人測」。直接輸入舊網址時顯示共用頁：「這個功能尚未開放」＋「回專案總覽」。

### 1.2 開始

共通狀態寫在 §1.6，以下只列該頁特有的。

**P01 首頁**

| 項目 | 內容 |
|---|---|
| 沿用 | `N/StartPage.tsx`、`N/Sidebar.tsx`、`I/components/MicButton.tsx`、`ImageAttach.tsx`、`DocAttach.tsx` |
| 端點 | `GET /api/projects`、`POST /api/projects` |
| 內容 | 大標、大輸入框（附件、麥克風）、兩個入口「0→1 找方向」「1→100 做測試」、右上「繼續『{專案}』」、可收合側欄 |
| 動作 | 送出 → P04；「1→100 做測試」→ P12；「全部專案」→ P02 |
| 空 | 沒有專案：側欄寫「還沒有專案，說出你的第一個想法吧」，不顯示「繼續」 |
| 錯誤 | 建立失敗：文字與附件保留，顯示「建立失敗，請再試一次」。附件不合格時指出是哪一個檔案與原因 |
| 提示 | 輸入框下方一行小字：「示範版請勿輸入真實個資」。只是提醒，不擋流程（pen 未提供） |
| 停用 | 沒有輸入時送出鈕停用；錄音檔附件停用並寫原因；瀏覽器不支援語音時不顯示麥克風 |

P01 主視覺（照 `APp94`；側欄展開時照 `mkKri`）。色票都已在 `tokens.css`，不新增色碼。

| 項目 | 規格 |
|---|---|
| 底色 | 整頁 `--pv-grad-daybreak` |
| 裝飾層 | 光暈、太陽、地面三個元素，疊在主區最底層。`aria-hidden="true"`、`pointer-events: none`，不放任何文字；超出主區的部分裁掉，不可產生捲軸 |
| 太陽 | 正圓，`--pv-grad-sun`＋`--pv-shadow-sun`，水平置中於主區（不是整個視窗）；下半部被地面蓋住 |
| 光暈 | 1520×700 橢圓，`--pv-grad-horizon-glow`，圓心對齊太陽 |
| 地面 | 2840×560 橢圓，`--pv-grad-horizon-ground`，圓心水平置中，疊在太陽前面，頂點就是地平線 |
| 定位 | 錨在主區底部，主區最小高度 100vh。內容底部留白至少「太陽露出的高度＋地面高度＋24」，任何高度都不可蓋到文字或按鈕 |
| 圓形麥克風鈕 | 正圓，底 `--pv-grad-mic`、陰影 `--pv-shadow-mic`、白色麥克風圖示 26。放在輸入框右下角。焦點框用 `--pv-focus-ring`，要疊加在陰影外、不可被蓋掉。只有首頁用圓形；0→1 各頁輸入框維持一般「語音輸入」鈕 |
| 附件鈕 | 44 圓形「＋」，底 `--pv-start-attach-bg`、框 `--pv-start-stroke-strong`，放在輸入框左下角；讀屏名稱「加入附件」，按下出現「附加檔案」「附網址」 |
| 送出 | 沒有內容時不顯示「送出」，只顯示提示與麥克風；有文字或附件時，麥克風左邊出現深色「送出」鈕。Enter 仍可送出。瀏覽器不支援語音時不顯示麥克風，「送出」固定在右下角，沒有內容時停用 |
| 兩個入口 | 高 52 的膠囊，底 `--pv-start-glass-strong`、框 `--pv-start-stroke`。文案「0→1　找方向　我有一個想法」「1→100　做測試　我已經有原型或產品」；數字用 `--pv-start-brand` |

| 寬度（主區） | 太陽直徑／露出 | 地面高度 | 大標 | 麥克風 |
|---|---|---|---|---|
| ≥1280 | 232／112 | 94 | 44 | 64 |
| 768～1279 | 184／88 | 76 | 38 | 64 |
| <768 | 140／66 | 56 | 30 | 56；兩個入口上下排、占滿寬度 |

視窗高度小於 720 時不畫太陽，只留光暈與地面。

| 麥克風狀態 | 畫面 | 鈕旁文字（`role="status"`） | 讀屏名稱 |
|---|---|---|---|
| 可用 | 麥克風圖示 | 「按一下開始說」；輸入框有內容時不顯示 | 開始語音輸入 |
| 正在聽 | 圖示換成停止方塊，外圈放大再縮回，1.6 秒一次 | 「正在聽…再按一下停止」 | 停止語音輸入 |
| 權限被拒 | 回到可用 | 「麥克風權限被拒絕，可以改用打字」 | 開始語音輸入 |
| 沒聽到或出錯 | 回到可用 | 「沒有聽清楚，請再試一次」 | 開始語音輸入 |
| 建立中 | 停用 | 不顯示 | 開始語音輸入 |

- 辨識結果接在原文字後面，不自動送出。正在聽時按「送出」：先停止聽，再送出已有的文字。
- 動畫只有兩個：進頁時太陽由下往上移 24、600 毫秒，只播一次；正在聽時的外圈。`prefers-reduced-motion` 時兩個都不播：太陽直接在定位，正在聽改用固定的加粗外圈。
- 用輸入框本身的提示字「文件、圖片、網址，有什麼丟什麼」。不寫錄音檔，因為 MVP 不收。

**P02 全部專案**（pen 未提供，用 §3 元件組合）

| 項目 | 內容 |
|---|---|
| 沿用 | `H/pages/projects.tsx` 的清單結構、`N/util.ts` 的 `ago()` |
| 端點 | `GET /api/projects`（用 `mode`、`phase`、`paused`；`mode=1to100` 是上傳專案） |
| 內容 | 每列：專案名、「0→1」或「1→100」、一句狀態、更新時間。等你決定的排最前面 |
| 空 | 「還沒有專案」＋「新增專案」 |

**P03 專案總覽**（pen 未提供）

| 項目 | 內容 |
|---|---|
| 沿用 | `N/Sections.tsx` 的 `Overview`、`H/pages/overview.tsx` |
| 端點 | `GET /flow`、`GET /testing/runs`、`GET /iteration/revisions`、`GET /versions`、`GET /usage` |
| 內容 | (1)「接下來」卡：連到等你決定的頁；(2) 各步驟狀態：完成／進行中／等你／**依舊版產生**，每列可點；(3) 每輪內測與每個版本的清單；(4) 花費：專案上限與每輪內測上限**分開列**，不加總 |
| 錯誤 | 三個區塊各自讀取、各自失敗，不讓一塊壞掉整頁 |

### 1.3 0→1 找方向

0→1 的決定都送 `POST /checkpoints/{cid}/decision`；反問的回答送 `POST /messages`。重做用 `GET /checkpoints/{cid}/reopen-preview` 與 `POST /checkpoints/{cid}/reopen`（§2.1）。下表「關卡」是後端的 `kind`。

| 頁 | 沿用 | 其他端點 | 主要內容 | 決定卡（關卡） | 特有狀態 |
|---|---|---|---|---|---|
| P04 | `N/Requirements.tsx`、`N/AnswerCard.tsx` | `POST /messages` | 需求草稿表（每列標使用者說的／AI 推測／還沒說）、已分析檔案 | 一次一題，可略過；答完為「就照這樣開始」（`confirm_brief`） | 空：第一題產生中顯示骨架。停用：還有必要項目沒說時，「就照這樣開始」旁寫缺哪幾項。略過的題標 AI 推測 |
| P05 | `N/PainStep.tsx`、`N/PainCard.tsx`、`N/pain.ts` | `GET /artifacts/research_report` | 左：痛點群清單；右：原文引用與來源連結。不做「誰在抱怨」：研究報告沒有發文者資料 | 勾選要解決的痛點（`select_pain`） | 空：「找不到相關的公開貼文」＋「補充關鍵字再找」。部分來源讀不到：頁首 `Notice` 列出是哪些。停用：一個都沒勾時不能送出 |
| P06 | `N/PersonaStep.tsx`、`N/Report.tsx` | `GET /artifacts/persona_debate` | 第一層：報告入口卡；第二層：辯題、正反兩方、立場變化、還沒驗證的假設 | 先服務誰、哪些假設要驗證；「直接產出產品計畫」或「用問卷驗證假設」（`debate_decide`） | 固定說明「模擬辯論只能提出假設，不能當成真人證據」 |
| P07 | `N/GapStep.tsx`、`N/Competitors.tsx` | `GET /artifacts/gap_questionnaire`、`GET /questionnaire.md` | 競品比較表、機會點、缺口對應題目、問卷手機預覽 | 「下載問卷」或「直接進行訪談」（`expert_decide`） | pen 的「寄出問卷」改成「下載問卷」：平台不寄信。空：沒有缺口時寫「目前的資料已足夠，不需要問卷」 |
| P08 | `N/EvidenceStep.tsx`、`N/InterviewStep.tsx` | `/real-evidence…`、`/interview…` | 第一層：報告入口、已上傳檔案、上傳；第二層：結論與證言逐則核可 | 「採納結論」或「略過」（`evidence`） | 空：「你可以上傳逐字稿，或略過；概念書會標明尚未用真人驗證」。停用：沒有已核可的證言時不能採納，寫出原因。擷取中／擷取失敗可重試。上傳前要填同意範圍 |
| P09 | `N/ConceptView.tsx` | `GET /concept` | 第一層：概念書入口與重點；第二層：7 段概念書，每段標證據來源 | 「開始設計介面」（`select_mvp`），需再次確認（§3.4） | 沒有真人證據時，入口卡與決定卡都標「尚未用真人驗證」 |
| P10 | `N/steps/Step8Styles.tsx`、`N/StyleCard.tsx` | `GET /artifacts/design_spec` | 3 個提案並排，各 3 張關鍵畫面與字級、對比、步數 | 選一個做成原型，可加一句調整（`select_style`） | 某案截圖失敗：該格寫「預覽圖沒有產生」，仍可選。數值沒有就不列 |
| P11 | `N/steps/Step9Prototype.tsx`、`N/TrialCard.tsx` | `GET /poc/controls`、`GET /poc.html`、`GET /deliverable.zip` | 檔案列（複製連結、下載 HTML）、畫面清單、可操作的預覽、可點的地方、MVP 功能對照、驗收報告入口 | 「送去測試」→ P13；「修改」送 `revise` 並附意見（`trial`） | 建置中顯示進度卡。驗收有沒過或無法判定的條件：原型**上方**放一行「驗收：N 條沒過、M 條無法判定（仍可送去測試）」，預設收合，展開看條目。「可以點的地方（N 個）」去重複、預設收合。預覽打不開：「重新載入」 |

**從內測回到原型（只限 0→1 專案）**：進入內測後，左欄「開發原型」照舊到 P13。在 P13 和 P18 的頁首右側各放一個連結「看目前的原型」→ P11。P12、P14～P17、P19 不放；上傳專案沒有 P11，不顯示。P11 顯示最新一版；要看舊版用 P18 的版本選單。已結案時仍可看。

**P11 決定卡的「需要修改」**：

| 情況 | 次要按鈕 |
|---|---|
| 還沒有內測報告 | 「需要修改」，照 §3.1 展開說明欄，送 `revise` |
| 已有內測報告（和左欄「設計方案」改指 P16 同一個條件） | 換成「依內測報告修改」→ P16。想改的內容寫在 P16 的意見欄，這樣 P18 才有改了什麼的紀錄。P11 不再直接送 `revise` |

**P06、P08、P09 入口卡**：依序是標題、一句話、數字、右下「開啟報告」。一句話只用後端已有的欄位組成，不請 AI 另外寫，也不自己推論原因；欄位沒有值就不顯示那一句。

| 頁 | 一句話 | 數字 |
|---|---|---|
| P06 | 「{辯題}{N} 位模擬人設中，{a} 位選「{pro_label}」、{b} 位選「{con_label}」、{c} 位中立」。以每位人設**最後一則發言**的 `stance` 計算；N 只算有發言的人設；0 位的不寫。超過一題時寫第 1 題，後面加「另有 {n} 題」 | 維持現況（人設、題、則發言、全部是 AI 模擬） |
| P08 | 取 `findings` 中 `status` 為 `verified`、`respondent_count` 最多的一條（同數取前面的）：「{statement}」（{支持／反駁／兩面}・真人 {respondent_count} 位）。有結論但都沒驗證時寫「{n} 條結論都還沒驗證」；沒有結論就不顯示 | 維持現況（份資料、則證言、則待複核） |
| P09 | `one_liner` 段第一項的文字 | 三個重點數字：「有研究依據 {stats.research}／{stats.items} 項」「真人確認 {stats.human_verified} 項」「還沒驗證 {unverified 的筆數} 處」。0 也要寫，這是使用者決定前要知道的事。摘要行只留版本與「幾段有內容」，不重複 |

P06 報告的「立場變化」也用發言的 `stance`：比較每位人設第一則與最後一則，和正反方分組同一個算法。不用 `stance_before`／`stance_after` 的分數另外換算，否則同一人會列在正方、又寫成移到中立。

補充：

- **P08 的真人證據不是真人測試**，照常開放。
- **P11「送去測試」不回覆 `trial` 關卡**，只換頁；0→1 停在 `trial`，等 P18 選「結案」才回 `accept`（計畫「兩段怎麼接」）。
- 左欄「測試驗證」停用後，原本放在那裡的驗收報告改由 P11 內開啟（`I/components/Reports.tsx`）。

### 1.4 1→100 做測試

**P12 上傳產品介面**

| 項目 | 內容 |
|---|---|
| 沿用 | 版面照 pen 新寫；檔案選取與拖放參考 `N/StartPage.tsx`。`H/pages/site.tsx` 是填網址，只取表單錯誤處理 |
| 端點 | `POST /api/projects/upload`（`name`、`description`、`external_ok`、`file`）、`GET /api/upload-limits`（大小與副檔名） |
| 內容 | 卡 1 產品介面（上傳 `.html`／`.zip`；Figma 連結停用，寫「尚未開放」）；卡 2 產品描述（多行，附「可以寫這些」提示）；專案名稱與資料能否外送（pen 未提供） |
| 資料能否外送 | 單選，**沒有預設值**：「可以送到雲端 AI」／「含機敏資料，或不確定」。選後者時主要按鈕停用，寫「這一版沒有接地端模型，含機敏資料的介面還不能測」 |
| 決定卡 | 「等你填寫」→ 三項都填好後變成「建立測試計畫」→ P13。pen 的「暫存」不做：專案要送出後才建立 |
| 上傳中 | 主要按鈕顯示「上傳中」，欄位鎖定 |
| 錯誤 | 指在上傳區下方並說明：找不到首頁 HTML、檔案太大、壓縮檔含不安全路徑、格式不對。描述保留。大小上限與副檔名取自 `/api/upload-limits`，不寫死。代碼對應見契約 §2.1 |
| 注意 | pen 的「檔案只在你們的環境裡處理」**不可照用**：內容會送到 Claude |

**P13 受測人設與測試計畫**

| 項目 | 內容 |
|---|---|
| 沿用 | `H/pages/personas.tsx`（卡片、編輯、衝突處理）、`tasks.tsx`、`task-edit.tsx`、`task-form.ts`、`H/components/generation.tsx` |
| 端點 | `/testing/personas`（GET、generate、PUT、confirm）、`/testing/plan`（同）、`POST /testing/runs` |
| 內容 | 上：人設卡（兩欄），每張有稱呼、年齡、角色、熟悉程度、做事方式、依據；「新增人設」。下：測試計畫卡（任務、成功條件、上限），「改」開編輯彈窗 |
| 決定卡 | 依序只出現一張：① 「用這 {n} 位人設？」→ 確認後產生計畫；② 「用這份計畫開始內測？」→ 確認並開始 → P14。②寫明本輪花費上限（後端回傳值），並可選裝置 |
| 裝置 | 決定卡②內的單選「用哪種畫面測」：「網頁（1280×800）」（預設）、「手機尺寸（390×844）」，說明「手機尺寸是把瀏覽器開成手機大小，不是用真手機」。一輪一種；兩種都要看就跑兩輪。欄位名稱待契約改版 |
| 新增人設彈窗 | 「手動輸入」可用；「匯入自己的資料庫」停用，寫「尚未開放」。欄位見下方 |
| 人數與任務 | 人設 1～8、任務 1～5。到上限時「新增」停用並寫「最多 8 位」；剩 1 位時不能刪 |
| 重新產生 | 人設與計畫隨時都能「重新產生」，不限過期時；可附意見（`note`），舊版保留 |
| 產生中 | `ProgressCard` 不定長度；可離開頁面 |
| 產生時到上限 | `job.status=paused_budget`：用 `BudgetPausedCard`（專案上限） |
| 錯誤 | 產生失敗：原因＋「再試一次」，舊的人設保留。`409 version_conflict`：「這份人設在其他地方改過了」＋「載入最新內容」。`409 run_active`：「已有一輪內測在跑」＋「查看進度」 |
| 過期 | 看 `stale` 與 `stale_reasons`，人設與計畫都可能過期。卡片標「依舊版產生」並列出 `message`，提供「內容仍適用，再確認一次」（對同一版 `confirm`）與「重新產生」 |
| 過期時開始內測 | 人設過期：先出現人設的確認卡。計畫過期：主要按鈕改成「沿用這份計畫並開始內測」，卡內寫明計畫是依舊版人設寫的，按下才確認同一版並開始。仍收到 `409 personas_stale`／`plan_stale` 時重新讀取並顯示同一句 |
| 不能開始的其他原因 | `409 run_paused`：「上一輪暫停中，先繼續或停止它」＋「查看」。`409 prototype_not_ready`：「原型還沒完成」。`run_active` 可能是別的專案：寫出是哪個專案 |

人設彈窗欄位（pen → 契約）：

| pen 欄位 | 契約欄位 | 處理 |
|---|---|---|
| 稱呼、年齡 | `name`、`age` | 照 pen；年齡選填 |
| 性別 | 無 | 不放 |
| 生活情境、平常怎麼做 | `background` | 合成一個多行欄位 |
| 科技熟悉度 | `operation_experience` | 低／中／高 |
| （無） | `goal`、`product_familiarity`、`exploration_patience`、`strategy`、`strategy_summary` | 沿用 `H/pages/personas.tsx` 的欄位；`strategy` 收在「做事方式」展開區，預設收合 |

- pen 的「已校準／未校準」改成「有依據 {n} 則」（`grounded_in` 有內容）與「沒有依據」。公開貼文不算真人資料，不可寫「已用真人資料校準」。
- 彈窗保留提醒：「不要寫按鈕位置或正確步驟，否則測不出真正的障礙」。

**P14 內測執行中**

| 項目 | 內容 |
|---|---|
| 沿用 | `H/pages/run.tsx`、`H/components/run-progress.tsx`、`run-text.ts`、`H/api/run-events.ts` 的補讀規則 |
| 端點 | `GET /testing/runs/{rid}`、`POST …/stop`、`POST …/resume`、`POST …/analysis`、`GET …/evidence/{eid}.png`；事件 `run_progress`、`run_paused`、`run_finished` |
| 內容 | 這一輪的裝置（「網頁 1280×800」或「手機尺寸 390×844」，只顯示、不能改）、進度卡（已執行時間、分段進度、停止）、目前這位人設在做什麼、人設清單與狀態、目前花費 |
| 狀態 | 準備中、執行中、停止中、已停止、已完成、**已暫停（到花費上限）**、失敗。「整理報告中」另看 `analysis.status`，不是整輪狀態 |
| 暫停後繼續 | 用 `BudgetPausedCard`，加一句「已跑完的人設不會重跑；停下時的那位會從第一個任務重來，會再花一次這位的費用」 |
| 整理失敗或暫停 | 測試結果照常可看，提供「只重做問題整理」，不必重測 |
| 停止 | 先開確認彈窗：「已完成的紀錄會保留，停下後可看部分報告」。按下後按鈕變「停止中」 |
| 完成 | 使用者停在這頁時自動前往 P15；之後再開這頁不自動跳走 |
| 斷線 | 「進度暫時無法更新，正在重新連線」，保留最後畫面 |
| 右欄 | 說明卡：「離開這頁也會繼續跑，結果會留在這裡」。不寫「會通知你」 |
| 不照 pen | 「大約還要」不顯示；「放聲思考」改用 `last_reason`，標「AI 自述的理由」，不當成證據；沒有值時整行不畫 |

**P15 內測報告**

| 項目 | 內容 |
|---|---|
| 沿用 | `H/pages/report.tsx`；`R/charts.tsx`（點擊圖）、`R/detail.tsx`（問題與單次紀錄）、`R/parts.tsx`（截圖、標記） |
| 端點 | `GET /testing/runs`、`GET /testing/runs/{rid}/report`、`…/evidence/{eid}.png` |
| 內容 | 標題旁標「AI 觀察・待真人確認」；輪次選單（每輪寫出裝置）；人設篩選；舞台（圖表切換、換頁縮圖）；問題清單；測試計畫摘要；單一人設的操作步驟 |
| 第一屏 | 1440×900 不捲動就要看到「有幾個問題、先看哪個」。由上到下：①標題與「AI 觀察・待真人確認」同一行；②摘要一句：「找到 {n} 個問題：{a} 個阻斷、{b} 個重大阻礙、{c} 個輕微困擾」（0 個的不寫），下一行小字「第 {r} 輪・{裝置}・{完成}／{總數} 位人設跑完」；③「建議先看」；④一列篩選：輪次、人設並排，不各占整行；⑤舞台。摘要一律算全部人設，不隨篩選改變 |
| 建議先看 | 最多 3 個問題，每個一行：編號、標題、嚴重度、「{n}／{總數} 位人設」。超過 3 個加「看全部 {n} 個問題」，跳到問題清單。點一行就切到那個畫面並標出圈。小字寫「依嚴重度與卡住的人設數排列」。手機尺寸版面的問題清單就在舞台旁，不另放這一塊 |
| 排序與編號 | 先比嚴重度，同級比卡住的人設數（多的在前），再同則維持原順序。編號在「建議先看」、舞台、清單一致 |
| 舞台：網頁 | 瀏覽器外框占滿寬度，問題清單與計畫在下方並排（照 `krey3`）；中欄不足 720 px 時改上下排 |
| 舞台：手機尺寸 | 左邊直立手機外框，高度最多 640 px、維持 390:844；右邊依序是問題清單、測試計畫（照 `rpj4O`）。中欄不足 640 px 時改上下排，先清單後舞台 |
| 操作步驟 | `actions[].model_reason` 標「AI 自述的理由」。契約沒有輸入內容、按鍵、捲動方向，只寫「在「{項目}」輸入文字」「按下鍵盤按鍵」「捲動畫面」。結果寫「有進展／沒有進展／無法確認是否有進展」。不寫「連續 N 次」 |
| 篩選 | `chart` 回全部人設，由前端篩選；`issues[].markers` 為空時只列在清單，寫「這個問題沒有對應的畫面位置」，不放假圈 |
| 舊版 | `stale` 時用 `StaleBanner`，但主要動作是「測目前版本」；這一輪對當時版本仍是有效紀錄 |
| 卡點圖 | 圈的大小＝卡住的人設數，圈內是問題編號；點圈或點清單會互相對應 |
| 點擊圖 | 每個 × 是一次實際送出的點擊；圖下說明「不代表真人會看哪裡」 |
| 問題卡 | 標題、哪一頁哪一步、「{n}／{總數} 位人設」、嚴重度標籤（阻斷／重大阻礙／輕微困擾）。pen 的「信心高／低」沒有資料來源，不使用（§7） |
| 決定卡 | 主要：「依這份報告改介面」→ P16。次要：「調整人設或計畫後再測」→ P13。另列停用項「拿去給真人測」＋「尚未開放」 |
| 部分結果 | `completeness=partial`：頁首 `Notice`「這是部分結果：{完成}／{總數} 位跑完」，仍可往下 |
| 空 | 沒找到問題：「這一輪沒有發現明顯卡點」，不寫「沒有問題」。決定卡主要動作改為「調整後再測」，次要為「結案」 |
| 錯誤 | 單張截圖讀不到：該格寫「這張畫面讀不到」，其他照常 |
| 不照 pen | 頁籤「洞察／逐字稿／旅程」、路徑重播播放列：沒有資料來源，不做。改用操作步驟清單 |

### 1.5 1→100 做迭代

**P16 改版方案比較**

| 項目 | 內容 |
|---|---|
| 沿用 | 版面照 pen 新寫；`H/pages/change-parts.tsx` 的 `IssueLinks`、`NotPlanned` |
| 端點 | `POST /iteration/proposals`、`GET /iteration/proposals`、`POST /iteration/proposals/{id}/select` |
| 內容 | 兩張方案卡：名稱、取捨一句話、對應的問題（可點回報告）、還沒驗證的事；「從 v{n} 改起」選單（預設最新版；選項只列 `selectable_base_versions`）。每案最多 3 項修改。可切換看舊組的方案，也能選 |
| 決定卡 | 選 A 或 B，可加註意見（`note`）→ 再次確認（§3.4）→ P17。次要：「重新產生方案」，可附意見 |
| 產生中 | 兩張卡用骨架，說明「正在依內測問題整理方案」 |
| 空 | 還沒有報告：「先完成一輪內測，才有依據產生方案」＋「前往內測」 |
| 不能自動改 | `editable=false`：方案照常顯示，`Notice` 寫出 `reason`，例如「你上傳的是編譯後的檔案，AI 不能直接改；可以依方案自行修改後重新上傳」。主要按鈕停用，提供「上傳新版」（`POST /uploads`，同樣要選資料能否外送）與「結案」。上傳後回 P13，用同一批人設再測 |
| 不照 pen | 「比較細節」鈕、難度標籤：沒有資料，不做。左側「選這個」與右側選項是同一個狀態 |

**P17 AI 修改介面中**

| 項目 | 內容 |
|---|---|
| 沿用 | 與 P14 共用 `ProgressCard`；`H/pages/revision.tsx` 的 `Progress`、`FailedRevision` |
| 端點 | `GET /iteration/revisions`；事件 `iteration_updated`；0→1 專案另看 `agent_progress` |
| 內容 | 已執行時間、「照方案 {名稱}・從 v{n} 改起」、這次要改的項目（純清單，不標進度）。不預告新版號：一次改版可能產生好幾個版本 |
| 進度 | 只有 `running` 有 `stage`：「正在修改」「正在檢查」「正在拍前後畫面」。不寫「正在改第 3 項」，也不傳 `steps` |
| 停止 | MVP 不能停止，**不放「停止修改」鈕**。右欄寫「這一步不能中途停止。離開這頁也會繼續改，v{n} 不受影響」 |

依改版狀態 `status`：

| 狀態 | 畫面 |
|---|---|
| `running` | 進度卡。這時回到前面步驟的入口停用，寫「改完後才能回到前面的步驟」（`409 revision_running`） |
| `needs_decision` | 進度卡收起。目的頁要用 `checkpoint_id` 到 `GET /checkpoints` 查 `kind` 決定，不可從編號猜（編號是亂數）。決定卡「這次修改需要你先決定」，說明「AI 判斷這是新功能，要先重新確認範圍或風格」，按「前往決定」。依 `checkpoint_id` 的關卡到 P09（`select_mvp`）或 P10（`select_style`），送出後回到這頁 |
| `no_change` | 提示（一般色，不是錯誤）：「這次沒有改動」＋`error.message`（有才顯示）＋「目前仍是 v{n}」。動作：「加註意見再改」「換另一案」 |
| `paused_budget` | `BudgetPausedCard`，用**專案**上限（`POST /budget`） |
| `failed` | 「修改沒有完成」＋原因＋「v{n} 沒有被改動」。動作：「再試一次」「回方案比較」 |
| `completed` | 停在這頁時自動前往 P18 |

**P18 改版完成**

| 項目 | 內容 |
|---|---|
| 沿用 | `H/pages/revision.tsx` 的 `Result`、`Comparisons`；預覽外框沿用 P11 |
| 端點 | `GET /iteration/revisions`、`GET /versions`（預覽與下載網址，`null` 就不放該按鈕）、`POST /iteration/next` |
| 開啟條件 | 路由的 `:v` 是 `to_version`。只有 `completed` 有這一頁；其他狀態都留在 P17 |
| 驗收沒過 | `acceptance_verdict=fail`：警告提示「已改好，但自動驗收沒有全部通過」，仍可選下面任一項。`null` 時不顯示驗收結果 |
| 內容 | 檔案列（複製連結、下載 HTML）；預覽或前後截圖；「這次改了 {n} 項」，每項連回問題；「還沒驗證」黃色提示；版本選單 |
| 決定卡「接下來要做什麼？」 | 單選＋「確認」，見下表。pen 只畫了兩個選項，其餘 **pen 未提供** |
| 錯誤 | 前後截圖缺圖：「{n} 頁沒有拍到前後畫面，修改本身已完成」 |

| 選項 | 展開內容 | 送出 |
|---|---|---|
| 再測一輪（預設） | 「用同一批人設、任務與裝置測 v{n}」；連結「先調整人設或計畫」→ P13 | `next: retest`，用回傳的 `run.id` 前往 P14。人設或計畫過期時停用並連到 P13 |
| 再改一次 | 三選一：加註意見再改／換另一案／從舊版改起（只列 `selectable_base_versions`） | `next: revise` → P16；換另一案用 `select` → P17 |
| 回到前面的步驟 | 步驟清單取自 `/flow` 的 `back_targets`，選了開 `ReopenDialog`（§3.8） | `next: back`；回 0→1 關卡時帶 `acknowledge_cost=true` |
| 結案 | 「產生結案 PRD。之後仍可重新打開」 | 再次確認 → `next: finish` → P19 |
| 交給真人測試 | 停用，「尚未開放」 | 無 |

**P19 結案 PRD 與上線成效**

| 項目 | 內容 |
|---|---|
| 沿用 | 新寫；版面參考 pen 與 `N/ConceptView.tsx` 的分段樣式 |
| 端點 | `GET`／`PUT /iteration/closing-prd`（PUT 帶 `base_version`，只存 `outcome`）、`POST /iteration/reopen` |
| 內容 | 需求清單，每項附來源標籤、驗收條件、可回查的版本與輪次；右側「上線後成效」與匯出 |
| 上線成效 | 由人填：指標、觀察期間、上線前、上線後（`outcome`）。空值顯示「還沒填」。說明「內測結果不當成上線數字」 |
| 來源標籤 | 只有 AI 內測時標「AI 觀察」；只有 P08 已核可的證言可標「真人」 |
| 右欄 | 「重新打開專案」（pen 未提供）→ `POST /iteration/reopen` → 回 P18，PRD 保留並標「依舊版產生」，已填的成效帶到下一版。重新打開前，P04～P18 的寫入動作都不顯示（決定卡、產生、編輯、重做、重跑、輸入框），右欄改放「專案已結案，重新打開後才能修改」＋連到 P19 的連結；內容與報告照常可看。從沒改過版就結案的專案，重新打開後回最近一輪報告（P15） |
| 產生中／失敗 | 看 `job`。骨架；失敗可「再試一次」，此時專案還沒結案 |
| 編輯衝突 | 同 P13 的處理 |
| 不照 pen | 「主管摘要／決策報告／證據索引」頁籤與唯讀分享連結不做；「看那次決策」不做 |

### 1.6 每頁都要有的狀態

| 狀態 | 做法 |
|---|---|
| 載入 | 首次讀取用骨架，外殼先出現；超過骨架仍在等的 AI 工作用 `ProgressCard` |
| 空 | `EmptyState`：一句原因＋一個下一步 |
| 讀取錯誤 | `Notice` 警示＋「再試一次」；404 顯示共用頁 |
| 送出失敗 | 留在原處，輸入保留；不確定是否成功時寫「沒有收到結果，請先重新讀取」 |
| 停用 | 按鈕旁寫原因，不只用淺色或滑鼠提示 |
| 尚未開放 | `ComingSoon` 標籤；不可點，但讀屏軟體讀得到 |
| 依舊版產生 | `StaleBanner`（§2.3） |
| 已暫停 | `BudgetPausedCard`（§2.4） |

## 2. 循環：回頭、過期、重跑、暫停

使用者 2026-12-25：「原則上希望所有步驟都是可以循環 直到滿意為止」。本節全部 **pen 未提供**。

### 2.1 回頭重做的入口

- **階段列**：已完成的階段可點，前往該階段最後一頁。只是查看，不會重跑。
- **頁首**：每一頁在已經決定過之後，標題列右側有「重做這一步」。
- **P18**：「回到前面的步驟」。`step=checkpoint` 時同樣查 `kind` 決定去哪一頁：`confirm_brief` P04、`select_pain` P05、`debate_decide` P06、`expert_decide` P07、`evidence` P08、`select_mvp` P09、`select_style` P10、`trial` P11。
- 按「重做」一律先開 `ReopenDialog`，說明影響與花費，確認後才生效。
- AI 正在執行時「重做」停用，寫「{角色} 正在{工作}，完成或停止後才能重做」。

| 步驟 | 重做後會標成「依舊版產生」的結果 | 影響與花費來源 |
|---|---|---|
| P04～P11 | 該步之後的 0→1 結果，以及內測、方案、改版、結案 PRD | `GET /impact?step=checkpoint`；還沒進內測時用 `GET /checkpoints/{cid}/reopen-preview` |
| P13 人設 | 測試計畫 | `GET /impact?step=personas` |
| P13 計畫 | 以預覽回傳為準 | `GET /impact?step=plan` |
| P15 再測 | 不影響舊報告；新增一輪 | 本輪花費上限 |
| P16 重新產生或改選 | 新增版本，舊版保留 | `GET /impact?step=proposals` |
| P19 重新打開 | 結案 PRD，按下就過期 | 不花費 |

已跑過的內測報告保留**當時的**人設與計畫快照，仍是有效紀錄。目前版本變了時會標過期，文案說「這一輪測的是 v{n}」，不說結果錯誤。

上表是說明用；畫面列的項目一律以預覽回傳的 `will_stale`、`reruns` 為準，不在前端寫死。

### 2.2 重做後誰先跑

重做只會執行使用者剛確認的那一步。後面的結果**不自動重跑**，由使用者到該頁按「重跑」。0→1 既有流程在重新決定後會接著跑到下一個關卡；`ReopenDialog` 要列出這一段會跑哪些工作（`rerun_stages`）。

### 2.3 依舊版產生

`StaleBanner` 放在標題下方，舊結果照常可讀、可下載：

> **這份結果依舊版產生**
> {`stale_reasons[].message`，逐條列出}
> 你可以先看舊結果，或依新內容重跑。
> 〔依新版重跑〕〔看改了什麼〕

- 「依新版重跑」先顯示預估花費；沒有預估時寫「沒有過去的花費可以參考」，不寫 0。
- 契約沒有變更時間，不顯示時間。
- 「看改了什麼」在有版本差異資料時才顯示。
- 依舊版的頁面，決定卡的主要按鈕改為「依新版重跑」，原決定降為次要「仍用這份往下」。
- 左欄與階段列對應項目加「舊版」小標；階段列不退回未完成。

### 2.4 花費到上限：已暫停

`BudgetPausedCard` 取代當頁的決定卡：

> **已暫停：花費到上限了**
> 已花 US${已花}／上限 US${上限}。目前的結果都已保存。
> 新的上限 US$〔　　〕
> 〔先停在這裡看目前結果〕〔調高上限並繼續〕

- 用警告色，不用錯誤色，也不寫「失敗」。
- 兩個上限互相獨立，卡片標題下要寫是哪一個：
  - **專案上限**（0→1 與改版）：看快照的 `paused`，用 `POST /budget`，從停下的步驟繼續。
  - **這一輪內測的上限**：看 `status=paused_budget`，用 `POST /testing/runs/{rid}/resume`；問題整理用 `/analysis`。停下時的那位人設會重跑（P14）。
- `status=failed` 且有 `paused` 時，顯示暫停，不顯示失敗。
- 新上限必須大於已花金額，錯誤顯示在欄位下方。欄位預填目前上限，不自動代填更高的金額。
- 選「先停在這裡」後，頁首仍留一行「已暫停」與「調高上限並繼續」。
- 接近上限（事件 `budget_warning`）：頁首一行提示，不打斷操作。
- `I/components/Banners.tsx` 現在把到上限當成錯誤橫幅，不沿用；`N/FailureBanner.tsx` 的 `budget` 項移除。

## 3. 共用元件

放在 `frontend/src/shared/ui/`，外殼放在 `frontend/src/app/`。每個元件一個檔加一個 CSS Module，只用 `--pv-*`。型別是介面草案，資料型別以產生的 OpenAPI 型別為準。

### 3.1 `AppShell`（三欄外殼）

```ts
type AppShellProps = {
  project: ProjectHeader            // 名稱、一句狀態、mode、phase
  nav: NavItem[]                    // 由 buildNav(project) 產生，頁面不自己組
  stages: StageItem[]
  saved?: 'saved' | 'saving' | 'unsaved'
  aside: ReactNode                  // 決定卡、對話與輸入框
  children: ReactNode
}
type NavItem = { id: string; label: string; to?: string; state: 'open' | 'locked' | 'soon' | 'skipped'; reason?: string; waiting?: boolean; stale?: boolean }
```

| 項目 | 規格 |
|---|---|
| 尺寸 | 頂列 65、左欄 232、右欄 380（`--pv-topbar-h`、`--pv-project-nav-w`、`--pv-steward-w`） |
| 寬度 | ≥1280 三欄；768～1279 左欄收合；<768 直排，順序見下一列 |
| <768 的順序 | 內容 → 決定卡 → 對話與輸入框。DOM 順序與畫面順序一致，不可只用 CSS `order` 調換。**唯一例外是 P04**：決定卡 → 內容 → 對話與輸入框，因為回答問題就是這頁的主要工作，草稿表只是回答後的結果。暫停卡視同決定卡 |
| 跳轉連結 | <768 且決定卡在內容之後時，`h1` 下方放一行連結「等你決定：{決定卡標題}」，高度至少 44；到花費上限時寫「已暫停：花費到上限了」。按下捲到卡片並把焦點移到卡片標題。不固定在畫面上，沒有卡片時不顯示；P04 不需要 |
| 導覽狀態 | `open` 連結；`locked`「先完成 {步驟}」；`soon`「尚未開放」，其中「測試驗證」寫「真人測試，尚未開放」，避免誤以為 AI 內測也沒有；`skipped`「這個專案沒有這一步」 |
| 上傳專案 | 「產品需求」「研究中心」為 `skipped`；「設計方案」在有內測報告後開放，內容是 P16～P18 |
| 0→1 專案 | 「設計方案」第一輪連到 P10；有改版後連到最近的 P16～P18，頁內可切回 P10 |
| 鍵盤 | 第一個 Tab 是「跳到主要內容」；導覽是一般連結；收合鈕有 `aria-expanded`；換頁後焦點移到 `h1` |
| 讀屏 | `header`、`nav`、`main`、`aside` 各一；停用項用 `<span>` 加可見原因，不用 `href` |
| 沿用 | 尺寸、收合、手機排版取 `N/Workspace.tsx`、`N/TopBar.tsx`、`N/next.css`；導覽停用寫法與 `PageHead` 焦點處理取 `H/components/layout.tsx` |

右欄由上到下：對話、最多一張決定卡、輸入框、角色狀態列。1→100 的頁面沒有對話端點，P12～P19 **不放輸入框**（pen 有畫），避免打了沒有作用。

**0→1（P04～P11）不做自由插話。** 後端只在等回答時收訊息，其他時候送出一定失敗，所以：

| 情況 | 右欄在輸入框的位置顯示 |
|---|---|
| P04 正在等你回答（`awaiting_message`） | 輸入框 |
| 這頁有等你決定的卡，而且卡上能寫說明（`allow_text=true`：P04、P05、P06、P09、P10、P11） | 「想補充或修改，寫在上面的決定卡裡。」P05 以後再加「要改前面的步驟，到那一頁按「重做這一步」。」 |
| 這頁有等你決定的卡，但不收說明（P07、P08） | 只寫「要改前面的步驟，到那一頁按「重做這一步」。」 |
| AI 處理中、這步已決定、等的是別頁、已結案 | 不顯示這一句。這些情況已有進度文字、「重做這一步」、「下一步在另一頁」或結案說明 |

不可在等決定的頁面叫人按「重做這一步」改這一步：決定過才有這顆按鈕。

**決定卡的說明欄**：只看 `allow_text` 決定要不要放，沒作用的欄位不放。

| 頁 | 做法 |
|---|---|
| P04、P11 | 次要按鈕「需要修改」→ 展開「要改什麼？」（必填）→「送出修改」；「先不改」收回 |
| P05、P06、P09、P10 | 選填欄「補充說明（選填）」，跟著決定一起送出。它影響**後面**的步驟，不會重做這一步。P06 按「直接產出產品計畫」時後端不會用這段說明，所以欄位標籤寫「補充說明（選填，用問卷驗證時才會用到）」 |
| P07、P08 | 沒有說明欄（`allow_text=false`） |

### 3.2 `StageRail`（階段列）

```ts
type StageItem = { id: 'clarify' | 'research' | 'design' | 'develop' | 'verify'; state: 'done' | 'current' | 'waiting' | 'failed' | 'paused' | 'idle' | 'skipped'; stale?: boolean; to?: string }
```

- 名稱固定：需求、研究、設計、開發、測試。
- `done` 可點；`current` 加 `aria-current="step"`；`skipped` 用虛線空心圓。**上傳專案的前三階段是 `skipped`，不可打勾**（pen 畫成已完成，與事實不符）。
- 「測試」指真人測試，MVP 一律 `idle` 並標「尚未開放」。結案時前四站完成，「測試」不打勾。
- 每站的可讀名稱包含狀態，例如「設計：已完成，依舊版產生」。顏色之外一定有圖示或文字。
- 鍵盤：`ol` 內是連結或按鈕，Tab 逐一停；不可點的站不進 Tab 順序。
- 沿用 `N/TopBar.tsx` 的階段軌；同檔的「版本紀錄」選單改為可切換的一般選單鈕，沒有版本時不顯示。

### 3.3 `DecisionCard`（等你決定）

```ts
type DecisionCardProps = {
  kind: 'decide' | 'answer' | 'fill' | 'fix'     // 等你決定／等你回答／等你填寫／等你修正
  title: string
  children?: ReactNode                            // 依據、還沒驗證的事
  choice?: ChoiceProps
  note?: { label: string; value: string; onChange(v: string): void }
  primary: Action; secondary?: Action
  soon?: { label: string }[]                      // 停用選項，顯示「尚未開放」
  error?: string; busy?: boolean
}
type Action = { label: string; onClick(): void; blockedReason?: string }
type ChoiceProps = { legend: string; multi?: boolean; options: Option[]; value: string[]; onChange(v: string[]): void }
```

| 狀態 | 表現 |
|---|---|
| 一般 | `--pv-bg-selected` 底、品牌色框、圓點＋標籤 |
| 停用 | 原因顯示在按鈕上方，並以 `aria-describedby` 連結 |
| 送出中 | 按鈕寫「送出中」，用 `aria-disabled` 保留焦點 |
| 失敗 | 卡內 `role="alert"`，選擇與文字保留 |
| 已決定 | 卡片移除；0→1 在對話留下一行「你選了…」，並附「重做」 |
| 剛出現 | `role="status"` 念「等你決定：{標題}」，**不搶焦點** |

- 一頁最多一張；主要按鈕最多一個，放最右邊。
- 選項用原生 `radio`／`checkbox`：Tab 進入群組，方向鍵切換單選，空白鍵勾選。`N/AnswerCard.tsx` 的 `button role="radio"` 沒有方向鍵，不沿用。
- 選項預設不選；使用者只有在 P18 看到預選的「再測一輪」，因為它不會改動既有結果。
- 沿用：外觀與一次一題的流程取 `N/AnswerCard.tsx`；結構取 `H/components/decision.tsx`；選項取 `H/components/field.tsx` 的 `Choice`；停用原因取 `H/components/button.tsx`。`PainCard`、`StyleCard`、`TrialCard` 都改用這一個元件組成。

### 3.4 `ConfirmDecision`（再次確認）

用在三處：P09 採用概念書、P16 選方案開始修改、結案（不論從 P15、P16 或 P18 按）。延續既有決定（Q-007）：確認框列出**依據**、**還沒驗證的事**、**接下來會做什麼與花費上限**，再由人按下確認。MVP 沒有登入，無法記錄是誰按的，只記時間；畫面不寫人名。其他決定按一次就送出。

### 3.5 `Dialog` 與 `ReportDialog`

```ts
type DialogProps = { title: string; size?: 'sm' | 'md' | 'lg' | 'report'; busy?: boolean; onClose(): void; onSubmit?(): void; footer?: ReactNode; children: ReactNode }
type ReportDialogProps = { title: string; sub: string; onClose(): void; aside: ReactNode; children: ReactNode }
```

- 鍵盤：開啟時焦點到第一個欄位，沒有欄位就到「取消」；報告彈窗到標題。Tab 留在框內，Esc 關閉，關閉後回到觸發的按鈕。中文輸入法選字時的 Esc、Enter 不觸發。
- `busy` 時不能關閉。有未儲存內容時，Esc 或點外面先問「要放棄修改嗎？」。
- `ReportDialog`：寬最多 1208、左側報告捲動、右側是**同一份**決定卡狀態（關閉後選擇不遺失）。`<900` 改直排。
- 沿用 `H/components/dialog.tsx`（原生 `<dialog>`、處理了輸入法與送出中）。計畫原寫取用現行 `frontend/src/shared/components/Dialog.tsx`，它沒有 `busy`、表單送出與輸入法處理，建議改用前者。`N/Report.tsx` 的 `ReportModal` 只取外觀：它沒有鎖定焦點，也不會還原焦點。

### 3.6 `ProgressCard`（進度）

```ts
type ProgressCardProps = {
  title: string; startedAt?: string
  steps?: { id: string; label: string; detail?: string; state: 'done' | 'running' | 'waiting' | 'stopped' | 'failed' }[]
  current?: { title: string; detail?: string }
  spentUsd?: number
  connection: 'live' | 'reconnecting'
  stop?: { label: string; onConfirm(): Promise<void> }   // 沒有停止端點就不傳
}
```

- 有 `steps` 才畫分段與「已完成 2／6」；沒有就只轉圈，不假造百分比。
- 每秒跳動的時間不放在朗讀區。只在換步驟、停止、完成、失敗時用一個 `role="status"` 念一句。
- `prefers-reduced-motion` 時停止轉圈，改顯示靜態圖示。
- 所有狀態以 GET 為準；收到事件只更新或重新讀取。整個專案只開一條 SSE（`shared/api/useProjectEvents`），以 `Last-Event-ID` 續接。
- 沿用 `H/components/run-progress.tsx`、`H/api/run-events.ts`（重複忽略、跳號重讀）、`N/AgentStatus.tsx`。

### 3.7 `Notice`、`EmptyState`、`Skeleton`、`Tag`、`ComingSoon`

```ts
type NoticeProps = { tone: 'info' | 'ok' | 'warn' | 'bad'; title: string; live?: 'status' | 'alert'; actions?: ReactNode; children?: ReactNode }
type TagProps = { tone: 'ai' | 'human' | 'ok' | 'warn' | 'bad' | 'plain' | 'stale'; children: ReactNode }
type ComingSoonProps = { label: string }          // 顯示「{label}　尚未開放」
```

- 操作後才出現的提示要給 `live`；進頁就有的不給。提示**不自動消失**，MVP 不做浮動提示。
- 「已複製」這類短回饋直接換按鈕文字，並以 `role="status"` 念出。
- `Tag` 的 `ai` 用虛線框，`human` 用實心底，不只靠顏色區分。
- 沿用 `H/components/notice.tsx`、`states.tsx`、`tag.tsx`；失敗原因的說法取 `N/FailureBanner.tsx` 與 `H/components/generation.tsx`，合成一份 `reasonText(code)`。

### 3.8 循環用元件

```ts
type ReopenDialogProps = { step: string; current: string; preview: { rerun: { label: string; pastCostUsd?: number }[]; stale: string[]; estimatedUsd?: number; remainingUsd?: number; blockedReason?: string } | 'loading' | 'error'; onConfirm(reason?: string): Promise<void>; onClose(): void }
type StaleBannerProps = { reasons: string[]; rerunLabel?: string; estimatedUsd?: number; onRerun(): void; onDiff?(): void }
type BudgetPausedCardProps = { scope: 'project' | 'run'; note?: string; spentUsd: number; limitUsd: number; onRaise(limitUsd: number): Promise<void>; onStay(): void }
```

- `ReopenDialog` 沿用 `I/components/ReopenDialog.tsx` 的內容順序：目前的選擇 → 會標成舊版的結果 → 會重跑的工作 → 預估花費 → 原因（選填）。焦點先停在「先不要」。外框換成 §3.5。
- 影響讀不到時不能確認，提供「再試一次」。預估超過剩餘額度時，提醒「可能會在途中暫停」，不擋。
- `StaleBanner`、`BudgetPausedCard` 是新元件，內容見 §2.3、§2.4。

### 3.9 其他共用件

| 元件 | 用在 | 沿用 |
|---|---|---|
| `Button`、`LinkButton` | 全部 | `H/components/button.tsx` |
| `Field`（文字、多行、選單、單選） | P12、P13、P19 | `H/components/field.tsx` |
| `EntryCard` | P06、P08、P09 | `N/Report.tsx`；**整張卡不當按鈕**，只留「開啟報告」鈕，避免按鈕包按鈕 |
| `PrototypeFrame`（手機／平板／網頁外框、換頁） | P11、P15、P18 | `N/steps/Step9Prototype.tsx`；iframe 要有 `title` |
| `FileBar`（檔名、複製連結、下載） | P11、P18 | 同上 |
| `VersionSelect` | P15、P16、P18 | 原生 `<select>` |

## 4. 色票與對比

來源是 `_import/idea2poc/design/prodvigator_0to1/tokens.css`，移到 `frontend/src/shared/tokens/`。元件不寫死色碼；`H/styles.css` 的 `--ink`、`--accent` 等變數全部換成 `--pv-*`。

### 4.1 pen 有、色票沒有的值

盤點範圍：本檔 19 頁對應的畫面。示範產品畫面內的顏色（受測介面本身）不列，因為那是資料。

| pen 的值 | 用在 | 處理 |
|---|---|---|
| `#E4E3E9` | 換頁縮圖、方案縮圖的占位塊 | 用 `--pv-border-card` |
| `#F6DDC4` | 方案縮圖的強調塊 | 用 `--pv-pro-tint` |
| `#FFFFFF99` | 未選的選項底 | 用 `--pv-bg-surface` |
| `#E28F4066` | 概念書時程標記外圈 | 用 `--pv-waiting-ring` |
| `#18171C24` | 轉圈的底環 | 用 `--pv-connector` |
| `#EFEEF2`、`#F2F1F4`、`#D2D1D8`、`#8B8A93` | 瀏覽器外框與網址列 | 外框 `--pv-bg-muted`、按鈕點 `--pv-segment-light`、網址字 `--pv-text-tertiary` |
| `#3A3940` | 點擊圖舞台底 | **新增** `--pv-stage-dark` |
| `#18171C73` | 點擊圖蓋在截圖上的暗層 | **新增** `--pv-stage-veil`，值改為 `#18171CA6`（見下） |

卡點圈的 `#E28F4040` 與現有 `--pv-waiting-ring` 同值，直接使用。只需新增兩個變數。

pen 原始的 `#A55F25` 與 `#72717B` 已在色票內調成 `#9D5A23`、`#6B6A74`，一律用色票的值。

### 4.2 對比不足的組合

以 WCAG 公式計算；文字門檻 4.5:1，圖示與控制項邊界 3:1。

| 組合 | 出現在 | 對比 | 改成 | 新對比 |
|---|---|---|---|---|
| 白字／`--pv-brand-primary` | 「測試中」「修改中」標籤、卡點編號 | 2.55 | 字改 `--pv-text-primary` | 6.99 |
| `--pv-text-brand`／`#F6DDC4` | 若把文字放在該底色 | 4.10 | 底改 `--pv-pro-tint` | 4.60 |
| `--pv-done` 當文字／白 | 完成時間等小字 | 3.69 | `--pv-text-tertiary` | 5.33 |
| `--pv-disabled-text`／白 | 「尚未開放」、停用原因 | 2.22 | `--pv-text-tertiary` | 5.33 |
| `--pv-input-stroke`／白 | 輸入框外框 | 1.41 | `--pv-done` | 3.69 |
| `--pv-border-strong`／白 | 未選的單選、勾選框 | 1.53 | `--pv-done` | 3.69 |
| `--pv-brand-primary` 外框／白 | `next.css` 第 32 行的焦點框 | 2.55 | `--pv-focus-ring` | 5.36 |
| 白 ×／暗層下的白色截圖 | 點擊圖標記 | 2.94 | 暗層改 `#18171CA6`，× 加深色描邊 | 5.54 |

- 停用按鈕本身的淺色字不受規範限制，可保留；**說明原因的文字不能用淺色**。
- 進度條目前段用品牌色對底色只有 2.23，所以進度一定同時有文字，分段條設為 `aria-hidden`。
- 決定卡的品牌色外框對底色 2.38，只是裝飾；卡片靠標籤與標題辨識。選中的選項用 `--pv-text-primary` 外框。

## 5. 以 pen 為準，現成畫面要改什麼

### 5.1 0→1 現成畫面（`N/`）

| 現況 | 改成 |
|---|---|
| `#/next/…` 雜湊網址，研究 5 步共用一頁 | 每步一個路由（§1.1） |
| 首頁「1→100」停用 | 開放，連到 P12 |
| 五位大師（含管理、測試） | 三位並加「（AI）」：需求、研究、內測＝研究大師；方案＝設計大師；原型、驗收、修改、結案＝開發大師 |
| 左欄「決策紀錄」可看已決定項目 | 停用；已決定的內容仍在對話中，並可從該步重做 |
| 左欄「測試驗證」放驗收報告 | 停用，寫「真人測試，尚未開放」；報告移到 P11 |
| P11 決定卡「拿這個原型去找真人試用？」「確認，整理交付」 | 「送去測試」「修改」，下一步是 AI 內測 |
| P11 的結案交付 | 移到 P18／P19；ZIP 下載留在 P11「更多」 |
| 到花費上限顯示錯誤 | 「已暫停」（§2.4） |
| 過期標示只有 P11 有 | 每頁用 `StaleBanner` |

### 5.2 1→100 現成畫面（`H/`）

| 現況 | 改成 |
|---|---|
| 輸入網址並檢查能否開啟 | 上傳 HTML／ZIP（P12） |
| 六步階段列（網址、人設、任務…） | 五階段，與 0→1 相同 |
| 人設固定 6 位、任務 3～5 個，分兩頁 | 1～8 位、1～5 個，同一頁（P13） |
| Claude 金鑰設定頁、測試帳號與登入條件 | 移除；金鑰只在後端 |
| 執行頁是人設×任務表格 | pen 的人設清單；任務超過一個時，每列展開各任務結果 |
| 報告以表格為主，圖表另開分頁 | 圖在前，問題清單在旁；圖可切換 |
| 跑完要手動按「分析」 | 接著整理報告，顯示在 P14 |
| 單一修改計畫、要填本機原始碼路徑 | A／B 兩案，直接用已上傳的檔案 |
| 「到此結束」後沒有下一步 | P18 的循環選項與 P19 |
| 最小寬度 1240 | 三段寬度（§3.1） |

### 5.3 不照 pen 的地方

| pen | 原因 |
|---|---|
| 「大約還要 n 分鐘」、「信心高／低」、「放聲思考」、難度、路徑重播 | 沒有資料來源 |
| 「已校準」「真人 n 位」用在內測人設 | 公開貼文不是真人證據 |
| 「檔案只在你們的環境裡處理」 | 內容會送到雲端模型 |
| 上傳專案前三階段打勾 | 沒有做過那些步驟 |
| 複測門檻、真人觀察表、「看那次決策」 | 屬於尚未開放的功能 |
| P12～P19 右欄輸入框 | 1→100 沒有對話端點 |
| 選舊版、再改、重做、過期、暫停、重新打開 | pen 未提供；依循環原則新增 |

## 6. 契約缺口與處理結果

依契約 v2（`5805ee1`）逐項核對。「已補」指契約已有欄位或端點，**不代表後端已實作**；骨架目前只回假資料。

| # | 原缺口 | 狀態 | 結果 |
|---|---|---|---|
| G1 | 停止改版 | 不做 | MVP 沒有取消點，P17 不放停止鈕 |
| G2 | 改版逐項進度 | 不做 | 只有 `stage` 三個階段 |
| G3 | 各版本的預覽與下載 | 已補 | `GET /versions`；網址為 `null` 時不放按鈕 |
| G4 | 操作理由 | 已補 | `last_reason`、`model_reason`；標「AI 自述的理由」 |
| G5 | 再測與重新打開 | 已補 | `next: retest` 回傳 `run`；`POST /iteration/reopen` |
| G6 | 影響預覽與過期 | 已補 | `GET /impact`；各文件的 `stale`、`stale_reasons`、`based_on` |
| G7 | 加註意見、從舊版改起、上傳新版 | 已補 | `note`、`base_version`、`POST /uploads`。0→1 回到已作廢版本的做法，契約標「還沒驗證」 |
| G8 | 上傳錯誤碼與大小上限 | 已補 | 契約 §2.1、`GET /api/upload-limits` |
| G9 | 調高上限並繼續 | 已補 | `POST /budget`、`/resume`、`/analysis` |
| G10 | 上傳專案的專案資料 | 已補 | `mode=1to100`、`stage=null`、`stages=[]` |
| G11 | 點擊座標、畫面分組、問題位置 | 已補 | `actions[].click`、`chart.groups`、`issues[].markers` |
| G12 | 結案 PRD 的版本保護與產生狀態 | 已補 | `base_version`、`job` |
| G13 | 0→1 詢問資料能否外送 | 已撤回 | 使用者 2026-12-25：0→1 不詢問 |

## 7. 使用者決定

三項都由使用者於 2026-12-25 決定。

| # | 問題 | 決定 |
|---|---|---|
| 1 | 畫面上的產品名：文件是 InsightDock，pen 與兩份現成畫面用另一個名稱 | 使用者已確認 2026-12-25：InsightDock；做成單一常數 |
| 2 | 內測問題要不要標「信心高／低」：pen 有，AI 目前不產生這個值 | 使用者已確認 2026-12-25：改標嚴重度與「幾位人設卡住」 |
| 3 | 0→1 要不要也問「資料能不能送到雲端 AI」：計畫只在 1→100 上傳時問，但 0→1 的想法、附件與真人逐字稿同樣會送到 Claude | 不問，直接送雲端。使用者原話：「0-1不用問可以直接傳雲端 目前都是假資料 mvp」。前提是 MVP 只用假資料；要放真實資料前需重新決定。P12 的選項保留 |

## 8. 驗收

- 每頁在 1440、1024、390 三種寬度與 pen 並排比對；§5.3 列的差異不算錯。
- P15 用「網頁」與「手機尺寸」各一份假資料檢查；1440×900 不捲動就看得到問題數與第一個問題。
- 每個 §1.6 的狀態都有 MSW 假資料可切換，並各跑一次 axe，0 違規。
- 只用鍵盤走完：P01 → P11 → P13 → P15 → P18 → P19，再從 P19 重新打開。
- 畫面與假資料搜尋不到設計稿的示範專案與人名。
- 首頁在 1440×900、1024×768、390×844 與高度 700 各看一次：裝飾不蓋到文字、沒有多餘捲軸；開啟減少動態時沒有動畫。
- 用真後端的資料看過每一頁；1440×900 與 1024×768 時，主區的直接子元素不可被壓縮或裁掉（預覽框、比較表都發生過）。
- 搜尋不到「剩餘次數」「還可以改幾次」等文案。
