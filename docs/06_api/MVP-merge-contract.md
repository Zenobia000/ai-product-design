# MVP 融合契約（草案 v2）

> 狀態：**草案**。公開 API 的欄位以 `contracts/openapi.json`（由骨架匯出）為準，本檔寫規則與理由。範圍與決策見 `feat/mvp-merge` 的計畫（使用者 2026-12-25 核准，同日補充「所有步驟原則上都能循環到滿意為止」）；ADR-017 於 P3 補。
> 語域：L2／L3。名詞對照：內測＝testing、改版＝iteration、執行器＝tester、方案＝proposal、過期＝stale、輪＝run、一次嘗試＝attempt（一位人設 × 一個任務）。
> 標「待 C 線」「待 D 線」「待 E 線」的是規則已定、程式還沒做的部分；骨架目前只回假資料。

> **資料前提：MVP 只用虛構資料。** 0→1 不詢問能否送雲端，想法、附件與逐字稿直接送 Claude（使用者 2026-12-25 決定）；只有上傳專案要確認 `external_ok`。結案 PRD 引用真人證言也不另外問：使用者核可過的原話就能送，`external_ok` 沒有值的舊資料也一樣；明確標 `false` 的不送，並在 PRD 說明有幾則沒納入（2026-12-26，取代前一日「沒標明就不傳」的例外）。這只在 `closing_text.may_send` 一處判斷，正式環境改回「標明同意才送」只改那裡。正式環境使用真實資料前必須重新評估，D-006「機敏資料不外送」仍有效。

## 1. 誰擁有什麼資料

| 資料 | 唯一權威 | 其他服務怎麼拿 |
|---|---|---|
| 專案、人設、測試計畫、問題清單、方案、結案 PRD | backend（SQLite） | 前端走公開 API；tester 只在開始一輪時收到一份快照 |
| 一輪的狀態與花費 | backend | tester 回報執行狀態，backend 轉成公開狀態 |
| 原型版本（0→1） | backend 的 `versions/<專案>/v<N>` | `/preview/<專案>/v<N>/` |
| 上傳的檔案與其修改版 | backend 的 `uploads/<專案>/v<N>` | 每版一個來源的根路徑（見 §3.4） |
| 一輪測試的操作、截圖、可見文字 | tester 的資料夾 | backend 以內部 API 讀取 |
| 操作 agent 的對話歷史 | backend（SQLite＋截圖檔） | 不給任何服務 |
| Claude 金鑰、模型、花費 | backend `agents/common/llm.py` | 沒有其他服務持有 |

tester 不再有自己的專案、人設、任務、分析、設定與金鑰功能。MVP 不支援測試帳號登入：`credentialRef` 一律 `null`。

**每輪測的是固定版本。** 開始時把版本寫進快照，網址用帶版本的那一個。固定網址 `/live/<專案>/` 只給人看，不給 tester：它會在改版時換內容，一輪測到一半會變成兩個版本。原本「換網址要重新確認人設」的限制，在專案資料移到 backend 後已不存在；任務只存相對的 `start_path`。

## 2. 公開 API（前端 ↔ backend）

前綴 `/api/projects/{pid}`，JSON。

**公開 API 的欄位一律 snake_case，包含報告與點擊圖。** tester 的 camelCase 由 backend 在 `app/testing` 的 client 層轉換，前端不會看到。**只轉欄位名，不轉資料值**：人設 id、列舉值、以 id 或檔案路徑當鍵的物件都保持原樣。作法是用有明確欄位的 Pydantic 模型加別名，不可寫「遞迴改掉所有鍵」的函式。

**錯誤**：新端點一律 `{"detail": {"code", "message", ...}}`，與既有的 `replay_mode` 同形。既有 0→1 端點仍可能回字串。`422` 是欄位格式錯誤，沿用 FastAPI 的清單格式。回放模式下，所有寫入端點回 `403 replay_mode`。

**0→1 既有端點的回應格式**寫在 `backend/app/discovery_schemas.py`，只供 `openapi.json` 與前端型別使用，不過濾也不補值，所以回傳內容不變。改了既有端點的回傳內容，要一起改這個檔；測試會拿真的回應比對，多一個或少一個鍵都會失敗。

### 2.1 專案與流程

| 方法 | 路徑 | 說明 |
|---|---|---|
| POST | `/api/projects` | 既有：0→1 開新專案 |
| POST | `/api/projects/upload` | 201；1→100：`name`、`description`、`external_ok`、`file {name, data}`（`.html` 或 `.zip`，base64） |
| GET | `/api/upload-limits` | 檔案大小上限與可收的副檔名；畫面不要寫死 |
| GET | `/versions` | 可以看、可以測的版本，附預覽與下載網址；`null` 表示還不能用 |
| POST | `/uploads` | 201；上傳專案換一份新檔，成為下一版 |
| GET | `/api/projects`、`/api/projects/{pid}` | 既有；加 `phase` 與 `paused`，`mode` 多一個值 `1to100` |
| GET | `/flow` | 目前階段、進行中的一輪、擋住下一步的原因、可做的動作、可回去的步驟、`last_event_id` |
| GET | `/impact?step=` | 重做某一步之前的預覽：哪些內容會過期；退回把關點時另附會重跑的階段與預估花費 |
| POST | `/budget` | 調高 0→1 與改版用的專案上限；若正因上限暫停，就從停下的步驟繼續 |

- 上傳用 JSON＋base64，不用 multipart：既有附件都這樣傳，而且環境沒有 `python-multipart`。
- `external_ok` 不是 `true` 就回 `409 external_not_allowed`：不建專案、不存檔、不呼叫模型。
- 上傳的錯誤碼：`upload_too_large`（413）、`upload_bad_format`、`upload_no_entry_html`、`upload_unsafe_path`、`upload_too_many_files`（422）。
- 檢查全部在記憶體完成，任何一項不合格就整包拒收；合格才寫檔，寫完才改名成 `v<N>`，不會出現寫到一半的版本。沒有 `Content-Length`，或帶了 `Transfer-Encoding`，回 411，超過上限在讀內容之前就回 413。
- 上限：上傳檔 20 MB、解開後單檔 25 MB、總量 100 MB、2000 個檔案、5000 個資料夾、路徑 32 層與 240 字元。以實際解出的量計算，不信任檔頭。同時最多處理 2 份，另外 4 份可以排隊，最多等 20 秒；超過回 `503 upload_busy`；磁碟剩不到 1 GB 時回 507 `storage_full`。
- `external_ok` 只收布林值：`false` 回 409 `external_not_allowed`；`"yes"`、`1` 等回 422（FastAPI 的欄位錯誤格式）。
- 首頁取最淺的 `index.html`；沒有時，只有一個 HTML 才採用它。整包只有一個外層資料夾時會去掉。
- 上傳的網站還不能預覽（`preview_url=null`）：要先做好 §3.4 的隔離與 CORS。`editable=null` 表示還沒判斷 AI 能不能改。

**`phase` 由資料推算，不另存。** 由上往下，第一個成立的為準：

| 條件 | `phase` |
|---|---|
| 已結案，或 0→1 專案 `delivered` | `closed` |
| 有改版還沒結束（執行中、等使用者決定、失敗待重試、因上限暫停） | `iteration` |
| 0→1 專案，而且沒有停在 `trial` 關卡 | `discovery` |
| 最後做的步驟屬於改版（產生方案、改版完成） | `iteration` |
| 上傳專案，或 0→1 專案已開始準備內測 | `testing` |
| 其他 | `discovery` |

上傳專案沒有 LangGraph 流程：`mode=1to100`、`stage=null`、`stages=[]`，不可套用 0→1 的五階段。

### 2.2 循環與過期

**每一步都能重做，不設次數上限。** 每次產生或儲存都是新版本，舊版保留。

- **文件狀態只有 `none`／`draft`／`confirmed`。** 原草案的 `needs_review` 刪除，改用所有文件共用的 `stale` 與 `stale_reasons`。
- **過期只標示，不自動重跑、不刪除、不擋閱讀。** 唯一會擋的是「開始一輪」：人設或計畫過期時回 `409 personas_stale`／`plan_stale`。使用者可以改內容，也可以對同一版再按一次確認，表示看過、仍適用。
- **過期是比對出來的，不是存旗標。** 每份文件記 `based_on`，上游變了就過期：

| 文件 | `based_on` | 何時過期 |
|---|---|---|
| 人設 | `confirm_brief`、`debate_decide` 兩個決定 | 該決定被撤回 |
| 計畫 | 人設版本、`select_mvp` 決定 | 人設有新版，或範圍重新選過 |
| 一輪與報告 | 受測版本 | 目前版本已不同，或該版本被撤回 |
| 方案 | 依據的那一輪 | 有更新的一輪 |
| 結案 PRD | 結案時的版本與那一輪 | 重新打開結案 |

> **不可用 `idea_brief` 的版本號判斷。** 每次改版，`_fix_acs` 都會把回饋寫成驗收條件並讓 `idea_brief` 升版；用版本號會讓每次改版後人設都過期，就不能直接再測。
> 既有 `reopen_cascade` 會把之後產生的 `artifacts` 全部標 `stale`。內測文件不讀這個旗標，否則再確認一次也清不掉。

### 2.3 內測 `/testing`

| 方法 | 路徑 | 說明 |
|---|---|---|
| GET | `/testing/personas`、`/testing/plan` | 內容、版本、狀態、過期原因、產生工作的狀態；`?version=` 看舊版 |
| POST | `/testing/personas/generate`、`/testing/plan/generate` | 202；可帶 `note`。產生中再按，回同一個工作 |
| PUT | `/testing/personas`、`/testing/plan` | 整份儲存，帶 `base_version`，成為新的草稿；版本舊了回 `409 version_conflict` |
| POST | `/testing/personas/confirm`、`/testing/plan/confirm` | 帶 `version`，避免確認到沒看過的版本 |
| POST | `/testing/runs` | 202；帶 `persona_version`、`plan_version`，選填 `target_version`、`device`、`budget_usd` |
| GET | `/testing/runs`、`/testing/runs/{rid}` | 清單與單輪狀態 |
| POST | `/testing/runs/{rid}/stop` | 202；重複呼叫結果相同 |
| POST | `/testing/runs/{rid}/resume` | 202；調高上限並繼續，`budget_usd` 必須高於已花費 |
| POST | `/testing/runs/{rid}/analysis` | 202；只重做問題整理，不重測 |
| GET | `/testing/runs/{rid}/report` | 每位人設的結果、問題、點擊圖、`completeness` |
| GET | `/testing/runs/{rid}/evidence/{eid}.png` | 截圖 |
| GET | `/testing/runs/{rid}/report.html` | 下載單一 HTML 的 AI 測試報告（標明「AI 模擬」、沒有指令碼與外連、含截圖，上限 30 MB，放不下的寫明張數；不含花費與內部編號）；沒跑完回 `409 run_not_finished`，結案後仍可下載 |

**一輪的狀態**

```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> running
  running --> paused_budget: 花費到上限
  paused_budget --> running: resume
  running --> stopping: stop
  stopping --> stopped
  paused_budget --> stopped: stop
  running --> completed
  running --> failed
```

- `completed` 只表示跑完，不表示任務成功；`failed` 要看 `reason_code`。
- **整台機器同時只跑一輪**，因為 tester 只有一個瀏覽器執行序。別的專案在跑也回 `409 run_active`，並附那一輪的專案與編號。`paused_budget` 不佔用瀏覽器，不擋其他專案；同一專案要先繼續或停止它，否則回 `409 run_paused`。
- **測完不等於報告好了。** 問題整理是獨立狀態 `analysis.status`。它失敗或因上限暫停時，測試結果仍可看，可以只重做整理。
- **點擊圖**：`chart` 的欄位同 `chart.schema.json`，每一步在 `actions`，點擊座標在 `actions[].click`，用 `click_action_ids` 對應。`chart` 回全部人設，篩選由前端做。問題在畫面上的位置是 `issues[].markers`；對不到位置時為空陣列。
- **裝置**：每一輪選一種。`desktop` 是 1280×800（預設），`mobile` 是 390×844，`deviceScaleFactor` 都是 1。**手機是「手機寬度的桌面瀏覽器」，不是真手機**，沒有觸控、手機系統鍵盤與手機瀏覽器的差異；畫面與報告要這樣寫。`Run`、`Report`、`chart.groups[]` 與 `actions[].click` 都帶實際 `viewport`，前端不寫死比例。兩種裝置的畫面不會混在同一組，因為 `stateKeySha256` 已含 viewport。
- **畫面分組的名稱**：0→1 原型每一頁的標題都相同，所以要同時顯示 `page_title` 與 `page_key`。`page_key` 保留網址中的 `#`。
- **產生人設或計畫**：沒有可測的版本時回 `409 prototype_not_ready`。內測執行器沒開時，工作以 `tester_unavailable` 失敗；使用假 AI 時不看畫面，所以不需要執行器。因專案上限停下的工作，`POST /budget` 調高後自動接著做；後端重啟會把沒做完的標成失敗，再按一次即可。
- **操作參數**：`actions[].input` 說明輸入的文字、按鍵、捲動方向與距離、選項、導覽目的地、對話框回應。`sensitive=true` 時不提供文字。
- **需要登入的版本**：MVP 不能測。產生計畫時發現起始頁要登入，計畫的 `job.error.code` 是 `login_not_supported`；確認計畫或開始一輪時回 409 同一個代碼。上傳當下還沒打開網站，所以無法在上傳時判斷。測到一半才遇到登入頁的任務，結果是 `blocked_precondition`＋`login_required`。
- **模型**：先用 Haiku 5.5，必要時升到 Sonnet 5.6，不用 Opus（使用者 2026-12-25）。由 backend 選擇，tester 不參與。每次嘗試實際用過的模型在 `results[].models_used`，操作（`decide`）與判定（`judge`）分開記；整理問題用的模型在報告的 `analysis.models_used`。
- **各步驟用哪個模型**（使用者 2026-12-25 同意）：
  - `decide`、`judge`：用 Haiku。`decide` 同一次嘗試不換模型：Haiku 過載時只重試 Haiku，仍失敗或連續給出無效輸出，就判執行錯誤，不升級也不重跑。
  - 問題整理（`analyze`）：固定用 Sonnet。Sonnet 不能用時，整理標成失敗、可以重做，**不會**自動改用 Haiku。
  - `judge`：只用 Haiku，不升級（PM 2026-12-25 確認）。格式或引用檢查不過就修正一次；仍不能用時，每項條件都判「無法確認」，不當成執行錯誤。
  - 人設、計畫、方案、改檔、結案 PRD：格式或引用檢查不過，先用 Haiku 修正一次，再不過才用 Sonnet 從原始請求重問一次。Haiku 過載且重試無效時，也改用 Sonnet。
  - 不升級：拒答、花費到上限、金鑰錯誤、使用者停止。
  - 任務沒完成、人設放棄、沒有進展、判定不符合，都是測試結果，不升級也不重跑。
- **操作理由**：`actions[].model_reason` 與 `run_progress` 的 `last_reason` 是 AI 自述，不是證據。
- 停止或失敗的一輪仍可看已完成的部分，`completeness=partial`。還在跑或暫停時，報告回 `409 run_not_finished`。
- 0→1 專案必須正停在 `trial` 關卡才能開始或續跑（`resume`），否則 `409 prototype_not_ready`。退回前面步驟、改從別的版本出發、改版途中都不能開始。
- 續跑後拿不到最後結果時，這一輪是 `failed`，報告仍是暫停前的那一份。

### 2.4 改版 `/iteration`

| 方法 | 路徑 | 說明 |
|---|---|---|
| POST | `/iteration/proposals` | 202；依 `run_id` 產生 A／B 兩案，選填 `base_version`、`note`；可重複產生 |
| GET | `/iteration/proposals` | 最新一組，`?version=` 看舊的；`editable=false` 時方案照常回傳，另附 `reason_code` 與 `reason`，`select` 回 `409 not_editable` |
| POST | `/iteration/proposals/{id}/select` | 202；選填 `base_version`、`note`。改版後可再選另一案，舊組的方案也可選 |
| GET | `/iteration/revisions` | 每次改版：從哪一版、到哪一版、來源方案、改了什麼、前後截圖、狀態 |
| POST | `/iteration/closing-prd/cancel` | 放棄因花費上限停下的結案；沒有停下的就只回目前內容 |
| POST | `/iteration/next` | 202；`action` 見下 |
| POST | `/iteration/reopen` | 202；重新打開結案 |
| GET／PUT | `/iteration/closing-prd` | 結案 PRD，`?version=` 看舊的（找不到回 `404 not_found`）；PUT 只存人填的 `outcome`，還沒有 PRD 時回 `404 not_found` |

`next` 的四種動作：

| `action` | 參數 | 效果 |
|---|---|---|
| `retest` | 選填 `target_version`、`device` | 沿用目前確認的人設與計畫開新的一輪，規則同 `POST /testing/runs` |
| `revise` | `run_id`，選填 `base_version`、`note` | 同 `POST /iteration/proposals` |
| `back` | `step`；`step=checkpoint` 時另帶 `checkpoint_id` 與 `acknowledge_cost=true` | 回到人設、計畫、方案，或 0→1 的任一把關點 |
| `finish` | 選填 `note` | 產生結案 PRD，成功後才結案；`note` 是使用者對這份文件的意見。一輪在跑回 `run_active`，問題還在整理回 `run_not_finished`，改版中回 `revision_running`；花費已到上限時照樣回 202，`job` 直接是 `paused_budget`，調高上限後接著做 |

**結案 PRD 的內容**（`app/iteration/closing.py`、`closing_text.py`）

- 只用這個專案的資料：概念書或上傳時填的說明、原型功能、每一輪內測報告、改版紀錄、已核可的真人證言（MVP 不另外問同意）。沒有的寫「沒有資料」。
- AI 只寫敘述。數字、每段最後一行的「來源：」、每項需求的 `basis`（哪一輪、哪一版、哪個問題）都由程式寫；AI 引用不存在的編號會被拿掉。內測結果固定寫明是 AI 模擬的使用者，不是真人。
- 引用真人證言的 `basis` 寫「N 位受訪者支持」（反駁、有保留、只是提到也照實分開寫），人數由程式數；不寫「真人確認」。
- `outcome` 由人填，不交給 AI，原樣帶到新版；`outcome_filled_at` 是填寫時間，`outcome_version` 是填的時候那份 PRD 寫的產品版本，帶到新版時兩個都不變。
- 重做：已結案要先 `POST /iteration/reopen`，再 `finish`。每次都是新的一份，舊的保留，列在 `editions`（`number`、`version`、`generated_at`）。存成效會多一個 `version`，但仍是同一份。
- 過期原因：`project_reopened`（重新打開了）、`upstream_changed`（之後又改版或再測過，或存好了但沒有結案）、`newer_version`（看的是較早的一份）。
- 產生期間專案有變動就不結案，`job.error.code=project_changed`。到上限是 `paused_budget`，調高上限後接著做完並結案；暫停之後又測過、改版、重新整理問題、做過人設／計畫／方案，或這些工作正在跑，就不接著結案（`job` 變成 `failed`，寫明原因）；也可以用 `cancel` 放棄。
- 按結案之前就因上限停著的人設、計畫、方案或改版，調高上限後不接續（標成 `failed`，寫明原因），只接續結案。暫停的結案已經不會接續時，讀取時 `job` 就是 `failed`。
- 「最終版本做了什麼」只算最終版本真的包含的改版（中間沒改到內容、但多了一版的那次會經過，不算做了什麼）：從最終版本沿 `to_version` → `base_version` 往回找。改選另一案、重新上傳或退回重做之前的改版仍列在改版紀錄，標「沒有包含在最終版本」。
- 內測結果、改版紀錄與真人證言送給 AI 的長度各有上限（`SEND_CHARS`），超過時只送最近的，並寫在「還沒驗證的事」；程式寫的段落仍列出全部。

**改版的狀態**：`running`、`needs_decision`、`completed`、`no_change`、`paused_budget`、`failed`。後五種來自 0→1 的實際行為：

- `needs_decision`：分流把方案判成新功能時，流程會停在 `select_mvp`、`select_style`。附 `checkpoint_id`，前端用既有的決定端點作答。
- `no_change`：沒有改到任何東西，`to_version` 是空的，原因在 `error`。`unsupported_capability`＝分流判定做不到，沒有新版本；`not_applied`＝流程產生了新的版本號，但兩版產生的原始碼完全相同；只改設計或配色也算有改到。
- 每一版的需求、設計與驗收報告取自該版 `trial` 的流程快照；從舊版改起時，內測、方案與下載不會拿到別版的規格。沒有快照的匯入專案用目前的一份。
- `completed` 但只做到一部分：沒做到的在 `not_done`（`{text, reason}[]`），`changes` 只列有做到的。
- 只改設計時，頁面會依新設計重新產生，先前對同一頁的程式修正可能沒有保留。這些列在 `lost_fixes`（`{text, version}[]`：當時的問題、修好它的那一版；舊版本沒有存問題時 `text` 是 null），不放進 `not_done`，因為不是這次要求的項目。只列這次改版才弄丟的；試用卡的 `trial_notes.lost_fixes` 列出這一版目前仍缺的全部。有內容時，標題不可以寫成全部完成，要建議重測。
- 0→1 改版 `failed` 後，`/flow` 會有 `select_proposal`：再選同一案且沒改說明與出發版，從中斷處接續，是同一筆改版；否則回到出發版的 `trial` 重新開始，是新的一筆。
- 產生方案時，問題還沒整理好或整理失敗回 `409 issues_not_ready`；`no_issues` 只表示整理完、沒有問題。
- 自動驗收三輪沒過也會回到 `trial`：狀態是 `completed`，`acceptance_verdict=fail`，畫面要說明。
- 一次改版可能產生好幾個 `poc_build` 版本，`to_version` 取回到 `trial` 時的那一版。

`stage`（`editing`／`checking`／`capturing`）只在 `running` 時有值。沒有逐項進度：兩種改法都是一次送出全部修改，無法誠實地說「正在改第 3 項」。

**與 `trial` 關卡的關係**

- 停在 `trial` 時，專案是 `waiting`；內測不改專案狀態，所以**不會互鎖**。
- 一輪正在跑時，`checkpoints/{cid}/decision`、`regenerate` 與 `reopen` 回 `409 run_active`；因上限暫停的一輪不擋。`stop` 永遠可用，所以一定解得開。
- `select` 與 `finish` 用 `claim_decision` 搶佔 `trial`；別處已先作答就回 `409 trial_not_waiting`。
- **`finish` 對 `trial` 送 `accept` 時，`text` 必須是空字串**：帶文字會被 `_apply_trial` 當成 `revise`。
- **專案花費已到上限時，`select` 與內測後的直接修改回 `409 budget_exceeded`，不開始。** 開始後才到上限的（包括判斷回饋那一步），記成 `paused_budget`，調高後從停下的地方接續。
- **上傳專案**：靜態網站可以自動修改，成功才存成新的一版（`versions` 的 `source=revision`），原本的版本不動。不能改時方案照常產生，`editable=false`，`reason_code` 為 `framework_source`、`bundled_output`，或 `not_checked`（執行器沒開、還沒判斷）。能不能改以選案時出發的那一版為準。
- 上傳專案改檔時，backend 自己核對三件事：只改方案內的檔案、錯誤訊息把 `planItemId` 換成項目名稱、執行器回來的檔案照上傳的規則重新檢查，而且必須等於「原檔加上核准的修改」。整個回應驗完才存檔。檢查沒過會請 AI 再改一次，仍不過就 `failed`，不產生新版本。後端重啟時改到一半的，記為失敗，要重新選案。改版進行中不能上傳新檔（`409 revision_running`）。
- 前後對照圖由 `comparisons[].before_url`、`after_url` 給，沒有圖就是 `null`。0→1 的改版目前沒有對照圖。
- 改版的狀態由流程實際停在哪裡推出來，所以重試、調高上限與後端重啟後都會自己對上。
- **每個方案最多 3 項修改**：`_fix_acs` 只會把前 3 項寫成驗收條件，第 4 項起不會被驗收。
- 先產生結案 PRD 再送 `accept`。PRD 失敗時仍停在 `trial`，可以重試，不會出現「已結案但沒有 PRD」。

**直接修改**（0→1，PM 2026-12-25 決定；C5 實作）

進入內測、但**還沒有報告**時，P11 的「修改」仍可直接回覆 `trial`（`option_ids: ["revise"]`＋`text`）。後端會把它也記成一筆改版，P18 才看得到：

| 欄位 | 方案改版 | 直接修改 |
|---|---|---|
| `source` | `proposal` | `direct` |
| `proposal_id` | 方案編號 | `null` |
| `note` | 選填的補充 | 使用者寫的說明 |
| `base_version`、`to_version`、`status`、`checkpoint_id`、`acceptance_verdict` | 相同 | 相同 |
| `changes` | 方案列的修改 | 空陣列：沒有事先列出的修改，畫面顯示 `note` |

已經有報告時，P11 的修改導去 P16（UIUX設計 定案），走方案改版。還沒開始內測（`phase=discovery`）時的修改不記，照舊只在版本清單。

**`base_version` 從舊版出發**

- 上傳專案：任何一版都可以。
- 0→1：只有曾經停在 `trial` 的版本，清單在 `selectable_base_versions`；其他回 `409 base_version_unavailable`。做法是用該次 `trial` 的 LangGraph 快照分叉，再以方案回覆。
- 既有 `reopen` 會拒絕已作廢的把關點，因此 v3→v4、退回 v3→v5 之後，就回不了 v4。快照還在，所以改版另走內部路徑（`app/iteration/fork.py`），不受這項檢查限制。**已用假 AI 驗證**：v1→v4、v3→v5、再從 v4→v6，每次的底稿都對；換起點不重跑 Agent、不花錢。真 AI 還沒跑過。

**改版途中退回概念書或選風格（0→1）**

走 `next {action: back, step: checkpoint}`，內部呼叫既有的 `reopen`。改版還在跑時回 `409 revision_running`，要等它停下。退回後：

| 資料 | 標示 |
|---|---|
| 原型舊版、每一輪、報告、截圖、方案、改版紀錄 | 全部保留可看，標過期，原因 `upstream_reopened` |
| 人設、計畫 | 只有它依據的決定被撤回才過期；例如退回選風格，兩者都不過期 |
| `phase` | 回到 `discovery`，再次停在 `trial` 後可繼續內測 |

**兩種 reopen 不要混淆**

| 動作 | 端點 | 做什麼 | 花費 | 結案後 |
|---|---|---|---|---|
| 撤回決定 | `POST /checkpoints/{cid}/reopen` | 回到 0→1 的某一步重做，之後的內容標過期 | 會重跑，先看 `reopen-preview` | 拒絕，回 `409 project_closed` |
| 重新打開專案 | `POST /iteration/reopen` | 只解除結案，回到結案前的階段 | 不呼叫模型 | 允許；沒結案時回 `409 project_not_closed` |

- **重新打開**：版本、報告、花費紀錄都不動。0→1 作廢最後一次 `accept`，在 `trial` 重新等使用者決定；上傳專案只改狀態。之後才能用「撤回決定」回到某一步。次數不限。
- **結案 PRD** 保留並標過期（`project_reopened`），下次結案產生新版，人填的 `outcome` 帶到新版。
- **時間紀錄**：每次結案與重新打開都列在 `/flow` 的 `history`。
- 用新編號匯入的專案沒有流程紀錄，不能重新打開，回 `409 reopen_unavailable`。
- 重新打開途中出錯時，專案恢復成已結案，回 `409 reopen_failed`，可以再試一次。
- 結案時還在擷取的真人資料不會存進去；重新打開後可以再擷取一次。
- 匯入時，同編號的專案正在執行或正在擷取真人資料，回 `409`。回放模式不能匯入，回 `403 replay_mode`。
- **結案後哪些寫入端點可用**，以 `backend/app/lifecycle.py` 的 `AFTER_CLOSE` 為準，測試會逐一走過；新增端點沒有列入，測試就失敗。結案後允許的只有：重新打開、填上線成效、停止一輪、重送同一個決定，以及原型裡的 AI 功能（不改專案資料，另有自己的上限）。其餘一律先回 `409 project_closed`，不檢查欄位。

### 2.5 花費上限＝暫停

有兩個互相獨立的上限，**必須分開計算**：

| 上限 | 管什麼 | 調高並繼續 |
|---|---|---|
| 專案 | 0→1 各步、改版、人設、測試計畫、方案、結案 PRD | `POST /budget` |
| 每一輪 | 一輪內測與它的問題整理 | `POST /testing/runs/{rid}/resume`；整理用 `/analysis` |

- 現在 `budget.spent(pid)` 會加總專案的全部用量。內測若記在同一本帳，測一輪就可能用完專案上限，接著改版直接失敗。`llm_usage` 要加 `run_id`，專案上限只算 `run_id` 為空的（待 C、E 線）。
- **判斷方式只有一條：`run_id` 為空的呼叫算專案上限，有 `run_id` 的算該輪上限。** 產生人設、計畫、方案與結案 PRD 沒有 `run_id`；操作決策、判定、問題整理有。
- 上傳專案也有專案上限。產生人設或計畫時到達上限，該文件的 `job.status` 是 `paused_budget`，專案快照的 `paused` 與 0→1 同格式。調高上限一樣用 `POST /budget`。
- 0→1 超過上限時，資料庫狀態仍是 `failed`＋`kind=budget`，不改 `graph.py`。快照另給 `paused={reason, limit_usd, spent_usd}`，前端看到它就顯示暫停，不顯示失敗。
- **`decide` 到這一輪的上限就停；`judge` 可以再多用上限的 20%**（`UXT_JUDGE_EXTRA`，PM 2026-12-26 暫定）：操作都做完了，只差判定，此時停下會整段白做。額外的也用完就暫停，並在 `message` 說明。每次呼叫前檢查，所以最多超過一次呼叫的費用。

**一輪的續跑以「一位人設」為單位。** 瀏覽器的頁面、登入與輸入內容無法跨暫停保存，同一位人設的任務又可能共用同一個瀏覽器。所以：

- 已跑完的人設：結果保留，不重跑。
- 停下時正在跑的人設：**從第一個任務重跑，會再花一次這位人設的錢**。舊嘗試保留供回查，標 `superseded`，不列入報告。
  - tester 為這位人設的**每個**任務各新增一筆嘗試，包含停下前已完成的任務，`order` 接著往下編。同一人設、同一任務以 `order` 最大的為準，其餘就是舊的；schema 不加欄位，`superseded` 由 backend 算出。`chart` 只算最新的。
- 還沒跑的人設：照原順序。

### 2.6 進度

沿用既有 `GET /api/projects/{pid}/events`（SSE），不另開連線。

| 事件 | 內容 |
|---|---|
| `testing_updated` | 人設或計畫的版本、狀態、是否過期、產生工作的狀態 |
| `run_progress` | 整輪狀態、階段、每位人設的狀態、已用操作數、目前花費 |
| `run_paused` | `run_id`、`reason_code=budget_exceeded`、上限、已花費 |
| `run_finished` | `run_id`、結果（`completed`／`stopped`／`failed`）、`reason_code` |
| `iteration_updated` | 方案、改版或結案的狀態 |

- 每則都是**目前全貌**，不是差異；畫面狀態以 GET 為準。
- 既有端點在沒有 `Last-Event-ID` 時會從第一筆重播。前端先讀 `/flow` 的 `last_event_id`，再以 `?last_event_id=` 連線。`run_progress` 最多每 2 秒一筆。
- 既有的 `budget_exceeded` 事件只代表專案上限，一輪的上限用 `run_paused`。

## 3. 內部 API（backend ↔ tester）

tester 只在 compose 內部網路，不對外開埠。backend 的 `/internal/*` 與公開 API 同一個程序，所以**一定要驗 `X-Internal-Token`**（§3.0），也不列入公開 OpenAPI。欄位沿用 1→100 專案的 JSON Schema（camelCase），放在 `contracts/tester/`。

欄位以 `contracts/schemas/internal.schema.json`（目前在 `_import/product_hatcher/` 底下）為準，下表的「格式」是其中的 `$defs` 名稱；範例在 `examples/valid/internal/`。本節文字與 schema 不同時，以 schema 為準並回報架構師。

| 端點 | 請求 | 回應 |
|---|---|---|
| `POST /internal/runs` | `createRunRequest` | `runView` |
| `GET /internal/runs/{runId}`、`…/stop`、`…/resume` | 無 | `runView` |
| `…/events` | 無 | `run-event.schema.json` |
| `…/result` | 無 | `runResult` |
| `…/evidence/{evidenceId}` | 無 | `evidence.schema.json`；`…/image` 回 PNG |
| `/internal/observe` | `observeRequest` | `observeResponse` |
| `/internal/files/inspect`、`/internal/files/apply` | `inspectRequest`、`applyRequest` | `inspectResponse`、`applyResponse` |
| `/internal/agent-steps/decide`、`…/judge` | `decideRequest`、`judgeRequest` | `decideResponse`、`judgeResponse` |

- 錯誤一律用 `error`。HTTP 狀態：`unauthorized` 401、`validation_failed` 422、`not_found` 404；`run_conflict`、`run_already_active`、`run_not_active`、`run_not_finished`、`turn_conflict`、`turn_out_of_order` 409；`budget_exceeded` 402；`site_unreachable`、`browser_crashed` 與各種 `model_*` 502；`source_unsupported`、`result_too_large` 422（後者是 `files/apply` 或 `runs/{rid}/result` 的回應超過 40,000,000 位元組，重試沒有用；`files/apply` 會先拿掉對照圖再量一次，拿掉時回應帶 `imagesOmitted: "too_large"`）；其餘 500。**呼叫端看 `code`，不看狀態碼。**
- `decide`、`judge` 的 `input` 欄位名稱是提示詞的正式輸入名稱（`persona_profile` 等），保持 snake_case。
- `toolCall.input` 要另外用 `tools.v1.json` 同名工具的 `input_schema` 驗證；`internal.schema.json` 只檢查它是物件。
- MVP 不支援測試帳號：不收 `logged_in` 的任務，`credentialRef` 一律為 `null`。

### 3.0 兩個方向各用一個 token

執行器會開別人寫的網頁，要假設它的 token 可能外流。所以兩個方向分開，外流的那一個不能動專案資料。

| 環境變數 | 誰送 → 誰驗 | 能用在 |
|---|---|---|
| `UXT_INTERNAL_TOKEN` | backend → tester | tester 的所有端點，`GET /health` 除外 |
| `UXT_BACKEND_TOKEN` | tester → backend | **只有** `/internal/agent-steps/decide`、`/internal/agent-steps/judge` |

- 兩個變數在兩邊用同一個名稱，標頭都是 `X-Internal-Token`。
- 任一個沒設、少於 32 個字元，或兩個相同，**backend 與 tester 都拒絕啟動**，本機開發也一樣。例外：backend 的內測執行方式是假資料（還沒接 tester）時不檢查；接上 D 線後移除這個例外。
- 用固定時間比對，先於讀取內容與路由；不合格一律 401 `unauthorized`。帶 `Origin` 的請求一律拒絕。
- `UXT_BACKEND_TOKEN` 用在其他路徑一律 401；公開 API 也不因為帶了它而多給權限。
- backend 還要核對請求的 `runId` 是執行中的一輪、`attemptId` 屬於這一輪，否則 `409 run_not_active` 或 `404 not_found`。這樣 token 外流時，最多只能花掉執行中那一輪的剩餘上限。
- 嘗試由 tester 編號，第一次 `decide` 可能比 `POST /internal/runs` 的回應先到。所以 backend 遇到不認得的 `attemptId`，先 `GET /internal/runs/{runId}` 更新一次；仍然沒有才回 404。
- 兩個 token 都不進日誌、錯誤訊息、事件、結果、資料庫與匯出檔；tester 啟動 Chromium 時只傳列出的環境變數。

**殘餘風險**：Chromium 沙箱（隔離設計 C2）完成前，被攻破的瀏覽器仍可能讀到 `UXT_BACKEND_TOKEN`，並直接連到 backend。沒有 `Origin` 的請求會被當成命令列放行，所以**公開 API 也連得到**，光靠 token 分開擋不住。因此 compose 要讓 tester 只連得到 backend 的 `/internal/agent-steps/*`：backend 對 control 網路另開一個只提供這兩個端點的埠，公開 API 的埠不接這個網路。

### 3.0.1 環境變數

| 變數 | 設在哪裡 | 用途 |
|---|---|---|
| `UXT_TESTER_URL` | backend | 執行器的位址。沒設時，假 AI 用程式裡的假執行器；真 AI 一律回 `503 tester_unavailable` |
| `UXT_RUN_BUDGET_USD` | backend | 每一輪內測的花費上限（美元）；預設 5。網頁開始前顯示並送出的就是這個值；請求另外帶 `budget_usd` 時以請求為準。設錯時不能開始內測 |
| `UXT_JUDGE_EXTRA` | backend | 判定可以超過這一輪上限的比例，0 到 1，預設 0.2；設錯時用預設值 |
| `UXT_STEPS_BIND`、`UXT_STEPS_PORT` | backend | agent-steps 另開的埠，預設 `127.0.0.1:8001`；只有設了 `UXT_TESTER_URL` 才開，token 沒設好 backend 不啟動 |
| `UXT_PREVIEW_URL` | backend | 執行器看到的預覽網址樣板，必須含 `{host}`，例如 `http://{host}.localhost:4173`；原型與上傳的網站共用 |
| `UXT_SITE_URL` | backend | 只在上傳的網站另外架時才設，格式同上 |
| `IDEA2POC_SITE_PREVIEW` | 預覽伺服器、backend | 設 `1` 才提供上傳的網站 |
| `UXT_FAKE_AI=scripted` | backend | 內測與改版改用劇本假 AI；必須同時設 `LLM_MOCK=1`，否則 backend 不啟動 |
| `UXT_BACKEND_URL` | tester | agent-steps 的位址，只收 `http://主機:埠`；一律自動列入封鎖 |
| `UXT_BLOCKED_HOSTS` | tester | 不能受測的產品服務：公開 API、前端等。沒設時擋本機 8000。`localhost`、`*.localhost`、`127.x`、`0.0.0.0`、`::1` 視為同一台，所以預覽不可以放在本機的 8000、8001、4310 埠 |
| `UXT_TARGET_HOSTS` | tester | `127.0.0.1`、`localhost`、`*.localhost` 以外可以受測的主機 |
| `UXT_PREVIEW_UPSTREAM` | tester | `*.localhost` 實際要連的 `主機:埠` |

現成環境：`_import/idea2poc/scripts/link/start.sh`（不呼叫模型、原型真的建置、只聽本機）；`scripts/link/run.py proto` 或 `upload` 會自己走完一圈。

**目標在內部或外部（backend 與 tester 必須同一批上線；只換一邊，內測就開始不了）：** `target` 加必填的 `network`，值為 `preview`（我們自己的預覽）或 `external`。首版 backend 一律送 `preview`；tester 收到 `external` 回 `422 validation_failed`。漏送也要擋，不可以猜。

### 3.1 backend → tester

| 方法 | 路徑 | 說明 |
|---|---|---|
| POST | `/internal/runs` | 完整快照：`runId`、`target`（`network`、起始網址、允許的來源與路徑前綴）、`personas`、`tasks`、`limits`；同一 `runId` 重送回同一輪 |
| GET | `/internal/runs/{runId}` | 狀態與每次嘗試的結果 |
| GET | `/internal/runs/{runId}/result` | 報告要用的操作、證據與點擊圖；暫停或結束後可取，backend 不必從事件拼 |
| GET | `/internal/runs/{runId}/events?after=` | SSE；backend 轉成 §2.6 的事件 |
| POST | `/internal/runs/{runId}/stop`、`…/resume` | 停止；依 §2.5 續跑 |
| GET | `/internal/runs/{runId}/evidence/{evidenceId}`、`…/image` | 可見文字、截圖 |
| POST | `/internal/observe` | 開一次起始頁，回截圖與可見文字；產生人設與計畫時用 |
| POST | `/internal/files/inspect` | 上傳後判斷能否自動改（`bundled_output`、`framework_source` 等） |
| POST | `/internal/files/apply` | 把修改套在副本、做靜態檢查並截前後圖；zip 進、zip 出，由 backend 保存 |

### 3.2 tester → backend

| 方法 | 路徑 | 輸入 | 輸出 |
|---|---|---|---|
| POST | `/internal/agent-steps/decide` | `runId`、`attemptId`、`turn`；第 1 次只附 `action-decision` 的六項輸入，**不附畫面**；之後只附 `toolResult` 與 `screenshot`（可為 `null`） | 一個工具呼叫、`modelTurns`（這次用掉幾個模型回合）、`retryCount` |
| POST | `/internal/agent-steps/judge` | `runId`、`attemptId`、`round`；第 1 次附 `outcome-judgment` 的七項輸入與截圖；第 2 次只附程式核對出的 `problems` | `successJudgment` 與 `retryCount` |

1. **第一次不附畫面**：原設計要模型先要求觀察，網頁內容才只會出現在工具結果裡，降低被網頁文字操控的風險。
2. **壞回覆由 backend 重問。** 原程式是 tester 丟掉壞回覆再送一次；有了防重送，重送會拿到同一個壞答案，永遠卡住。改為 backend 做完下列檢查才回 200：`tools.v1.json` 的 `input_schema`、`elementId` 格式、`action-event.schema.json` 的 `*Params`、`type_text` 與 `select_option` 必須有 `elementId`、座標在該輪的視窗內、`finish_task` 的 `explanation` 不是空白（與 tester 的 `planAction` 相同）。不合就自己重問，最多 `maxInvalidModelOutputs` 次，才回 `model_output_invalid`。`modelTurns` 把這些次數算進去，tester 才能照舊限制總回合數。
3. **引用核對分兩回合**：引用是否屬實由 tester 用證據核對，不符就以 `round=2` 要求更正一次。
4. **資訊隔離**：`decide` 的輸入不可有成功條件、次數上限、網址與停止標籤。輸入一律用 schema 驗證，多一個欄位就拒絕。

### 3.3 防重送、重啟與停止

**執行器說的話只當成請求**（它會開別人寫的網頁，要假設 token 可能外流）。backend 依開始時存下的快照檢查，每次呼叫模型前都查：

| 檢查 | 不符時 |
|---|---|
| 專案存在、沒有結案；這一輪在執行中 | `not_found`、`run_not_active`、`budget_exceeded`（暫停中） |
| 嘗試的人設與任務在快照裡；第一次使用後不能改掛別的人設、任務或輪次 | `not_found` |
| 同一位人設、同一個任務最多 1 ＋「使用者按續跑的次數」次嘗試 | `not_found` |
| `decide` 第 1 次的六項輸入、`judge` 的任務目標與成功條件，和快照完全相同 | `validation_failed` |
| 一次嘗試最多有 `maxActions × modelTurnsPerAction ＋ extraModelTurns` 次得到回答的 `decide`（和執行器的回合上限同一個算法）；`judge` 最多 2 次。算的是有回答的次數，不是送給模型的請求次數：失敗後重送、壞回覆重問都不算，只受花費上限限制 | `turn_out_of_order`、`validation_failed` |
| `judge` 的操作紀錄、錯誤與畫面證據的筆數；一個畫面的文字 20,000 字，其他每段文字 4,000 字 | `validation_failed` |
| 請求大小：`decide` 16 MB、`judge` 80 MB，依實際收到的位元組數；一張截圖的 base64 最多 600 萬字元；一次嘗試的截圖副本最多「可問的次數 × 2 MB」 | `validation_failed` |

截圖在確定還能花錢之後才存；沒有得到回答就刪掉。`judge` 第 2 次要更正的內容由 backend 依第 1 次的判定重算，執行器送來的 `problems` 只代表「需要更正」，不會交給模型。

內容不符合契約格式也回 `validation_failed`。格式、內容與花費都在存截圖之前檢查。

backend 啟動時就檢查契約檔（`TESTER_CONTRACTS`，沒設時找 `contracts/tester` 或 `_import/product_hatcher/contracts`）：有接執行器時，缺檔就不啟動並說明缺哪個；沒接執行器時只印警告，0→1 照常可用。打包 backend 時要一起帶上。

停止後執行器超過 120 秒仍說還在跑，backend 就把這一輪標成已停止，讓出名額；這時拿不到結果，訊息會說這次做完的紀錄沒有收回來。

backend 同時最多處理 3 個步驟請求，從開始收內容算到處理完（執行器一次只送一個，斷線會重送同一個），多的最多等 60 秒；一個請求的內容要在 30 秒內送完。backend 呼叫執行器的逾時是整個請求的總時間。收結果時，截圖張數依這一輪的人設、任務與次數上限計算，總量最多 1 GB，時間是 60 秒加每張 0.35 秒、最多 10 分鐘，超過的不收。報告的 `evidence_missing` 是列出但沒有收進來的張數，報告頁與下載檔都會寫出來。

操作紀錄與畫面內容本身仍只能相信執行器。

以 `(attemptId, turn)` 為鍵存在 SQLite；`judge` 用 `(attemptId, round)`。

| 情況 | 回應 |
|---|---|
| 同鍵、內容相同、已有答案 | 回存好的答案，不再計費 |
| 同鍵、內容相同、還在等模型 | 等同一個結果，不發第二次請求 |
| 同鍵、內容不同 | `409 turn_conflict` |
| 跳號 | `409 turn_out_of_order` |
| 上次失敗（逾時、模型無法使用） | **不存失敗**，重新呼叫 |
| 這一輪已停止或已結束 | `409 run_not_active`，不呼叫模型 |
| 這一輪因花費上限暫停 | `402 budget_exceeded`，不呼叫模型 |

**tester 收到錯誤時**

| 代碼 | tester 的處理 |
|---|---|
| `run_not_active` | 視為已停止：關閉瀏覽器，不再送請求 |
| `budget_exceeded` | 暫停這一輪（§2.5） |
| `unauthorized` | 設定錯誤：不重試，整輪 `failed`，原因 `internal_error` |
| `turn_conflict`、`turn_out_of_order`、`not_found` | 程式錯誤：不重試，該任務記為執行錯誤，原因 `internal_error` |

後兩列的實際代碼寫進日誌。不可借用 `model_*`，否則使用者會以為是 AI 服務的問題。

**實際用了哪個模型**由 backend 依 `(attemptId, turn)` 與 `(attemptId, round)` 記錄，放進公開報告的 `models_used`；`decide`、`judge` 的回應不加欄位，tester 不經手。

- **對話歷史必須落地，不能只放記憶體。** 每一回合在回覆 tester **之前**先寫入：助理訊息原文（含 thinking 與簽章）、工具結果、截圖檔路徑。寫入失敗就回錯誤。不寫進 `llm_raw`；一次嘗試判定完後刪除 thinking 與截圖副本，只留答案與用量。
- **backend 重啟**：tester 以同一個 `turn` 重試，最多等 60 秒；backend 從 SQLite 重建歷史後接續。模型已回、還沒寫入就中斷的那一次會重問，最多多付一次。
- **tester 重啟**：瀏覽器沒了，不能接續。該輪標 `failed`＋`app_interrupted`，已完成的保留，可看部分報告。
- backend 啟動時逐一向 tester 核對未結束的輪；tester 查無此輪就標 `failed`＋`app_interrupted`。
- **停止**：tester 中斷 `decide` 連線。已送出的模型請求**不取消**：backend 讓它跑完、丟棄結果、照樣記帳，不重問也不再送下一次。因此停止後最多多花一次呼叫的費用。
- **失敗時**：`decide` 與 `judge` 的錯誤帶 `modelTurns`、`retryCount`，tester 的紀錄需要這兩個數字。
- **逾時**：backend 一次 `decide` 或 `judge` 的總時限 300 秒，含重試與重問；tester 等 330 秒。原本單次 120 秒 × 重試 3 次 × 重問 3 次可達 18 分鐘，所以要設總時限。

錯誤碼沿用 1→100 的原因碼，另加 `budget_exceeded`。它**不屬於** `executionErrorReason`：tester 收到時把正在跑的人設標 `interrupted`、整輪標 `paused`，關閉瀏覽器並保留進度，不計入連續錯誤次數，也不判任務失敗。

**tester 端已確認的行為**（2026-12-25 對接）：成功一律回 200，包含建立；已停止的一輪重送 `stop` 回同樣結果，已完成或失敗的回 `409 run_not_active`；執行中重送 `resume` 回目前狀態；暫停中的一輪撐得過 tester 重啟；連不上 backend 滿 60 秒，整輪 `failed`＋`internal_error`；同時只跑一輪，暫停中的不佔名額。`success_criteria` 可以是空陣列，表示只問有沒有被擋住。

### 3.4 網址與隔離（待 C、D 線）

- 既有 `preview_url` 寫死 `127.0.0.1:4173`，在 tester 容器裡會連到自己。送出快照時要換成內部主機名稱。
- **上傳的網站必須放在來源的根路徑。** 許多網站與 Vite 預設編譯檔用 `/assets/...`，放在 `/preview/<專案>/` 底下會整頁空白。建議每版一個主機名稱（`<專案>-v<N>.localhost`），P0 先驗證 tester 開得到。
- 0→1 的原型共用同一個來源，只限制來源的話，人設可能走到別的專案。tester 要加路徑前綴限制。

**啟動檢查**：`GET /api/health` 的 `screenshot.ok` 說明驗收能不能截圖。缺 playwright 或 Chromium 時是 `false` 並附原因，啟動紀錄也會有錯誤；部署的健康檢查要一起看這個欄位。

**誰可以呼叫 API（已實作，`backend/app/origin.py`）。** 本工具沒有登入，來源檢查是唯一的一道門。不合格一律回 403 `request_not_allowed`，而且在讀內容之前就拒絕。

| 請求 | 處理 |
|---|---|
| `Host` 不是本機，也不在 `IDEA2POC_ALLOWED_HOSTS` | 拒絕，防 DNS rebinding。健康檢查也一樣 |
| 帶 `Origin`，但不在 `IDEA2POC_ALLOWED_ORIGINS` | **讀取也拒絕**：前端開發伺服器會代轉 `/api`，只靠 CORS 標頭擋不住 |
| 會改資料，沒有 `Origin`，但有 `Sec-Fetch-Site` | 拒絕：是瀏覽器送的，卻說不出來源 |
| 沒有 `Origin` 也沒有 `Sec-Fetch-Site` | 放行：curl、tester、健康檢查、預覽伺服器的 `/_fill`／`/_ask` 代轉。網頁程式無法讓瀏覽器不送這些標頭 |
| `/internal/*` 帶任何 `Origin` | 拒絕；另外仍要驗 `X-Internal-Token` |

- `IDEA2POC_ALLOWED_ORIGINS`：逗號分隔的完整來源，設定後取代預設的 `http://127.0.0.1:5173,http://localhost:5173`。不支援 `*`。
- `IDEA2POC_ALLOWED_HOSTS`：額外的主機名稱，不含埠。compose 內要設 `backend`，預覽伺服器另加自己的服務名稱；本機名稱永遠可用。
- `POST /api/projects/import` 只收 `application/zip`，其餘回 415。
- 存下來的截圖與附件以 `Content-Security-Policy: sandbox` 與 `nosniff` 回應：匯入的專案包可能夾帶 HTML，直接打開時不可執行。
- `/docs` 頁面的「Try it out」因此不能送出寫入請求，除非把後端自己的來源加進清單。

**原型的預覽伺服器（已實作）。** 與 API 不同來源（埠不同）。每個回應都帶 `connect-src 'self' data: blob:; form-action 'self'; base-uri 'self'; object-src 'none'`。`Host` 只收本機、`*.localhost` 與設定的名稱；POST 只收自己的來源與 `null`；任何網站都能送出 `null`，所以 `/_fill`、`/_ask` 另外要求帶一個真實存在的專案編號，沒有就不轉給後端（前端把原型放在 sandbox iframe 裡）。殘餘風險：別的網站也能用 sandbox iframe 送出 `null`，所以仍能消耗 `/_fill`、`/_ask` 的額度，由既有的每日上限擋住；它們不能改專案資料。

**上傳網站的預覽（還沒做，實作時必須符合）：**

1. 每版一個主機名稱 `<專案>-v<N>.localhost`，用另一個埠，不與原型、前端、API 共用來源。只提供 GET 與 HEAD，**沒有** `/_fill`、`/_ask`、`/_tts`。
2. 每個回應都帶上一段的標頭，另加 `frame-ancestors <前端來源>` 與 `X-Content-Type-Options: nosniff`，不送 `Access-Control-Allow-Origin`。
3. 網址只解碼一次，解碼後再確認仍在該版本的資料夾內；`entry` 放進網址前要編碼。
4. 前端用 `sandbox="allow-scripts allow-forms allow-same-origin"` 的 iframe 顯示：來源與前端不同，所以 `allow-same-origin` 只讓網站用自己的儲存空間，碰不到前端。不給 `allow-top-navigation` 與 `allow-popups`。也不給 `allow-downloads`；例外是 0→1 專案（`mode` 為 `0to1`）的原型頁與改版完成頁：那是我們自己產生的原型，它有「匯出」元件，不給的話檔案不會下載；這時也給 `allow="clipboard-write"`。
5. CSP 擋不住圖片與頁面導向送出的 GET。這些請求讀不到內容，寫入則由上表擋下，所以 **GET 端點不可改資料**。

**開放預覽上傳網站的放行條件：全部完成之前，`/versions` 對上傳專案的 `preview_url` 一律回 `null`，前端不顯示預覽。**

| # | 條件 | 誰做 |
|---|---|---|
| 1 | 前端移除 `vite.config.ts` 的 `/live` 代理。代理會讓原型和前端變成同一個來源，原型的程式就能讀寫所有專案 | 工程開發1、工程開發2 |
| 2 | 固定網址改為後端的 `GET /live/<專案>/`，只回 302 轉到目前版本的 `preview_url`，**本身不送任何網站內容**；沒有可看的版本回 404 | C 線 |
| 3 | 獨立預覽伺服器：另一個埠、每版一個主機名稱、只收 GET 與 HEAD、沒有 `/_fill`、`/_ask`、`/_tts`；`Host` 必須對應真實存在的版本，否則 404 | C 線 |
| 4 | 所有回應（含 404 與轉址）都帶 CSP、`frame-ancestors`、`nosniff`，不送 `Access-Control-Allow-Origin` | C 線 |
| 5 | 執行器只能連到受測版本，以及公開網路的子資源（見下方） | D 線 |
| 6 | `/internal/*` 驗 `X-Internal-Token`；沒有設定 token 時 backend 與 tester 都拒絕啟動 | C、D 線 |
| 7 | 用真瀏覽器上傳一個惡意網站驗收：讀寫 API、呼叫 AI、跳出 iframe、讀別的版本，全部要失敗 | 稽核 |

前端取得網址的方式：iframe 與「開新分頁」都用 `/versions` 的 `preview_url`（完整網址，不同來源）；要給別人看的固定網址用 `http://127.0.0.1:8000/live/<專案>/`。不要自己組網址。

**預覽伺服器與網路**：預覽伺服器和 backend 是不同程序、不同容器，只接 `site` 網路；資料庫檔案不掛給它，版本資料夾唯讀。`control` 網路只有 backend 與 tester。compose 由 PM 寫。`/_fill`、`/_ask` 需要連 backend，所以 0→1 原型在內測時這兩項會失敗，要記成限制，不算原型的問題（**待確認**：是否改由 backend 代轉）。

**人設自己的說法**放在公開報告的 `results[].persona_claim`（`completed`／`gave_up`／`blocked`，沒有回報時是 null），來源是 `task-attempt` 的 `personaReport.claim`。它不改變 `outcome`，完成數照 `outcome` 算。`outcome` 是 `completed`、說法卻是 `gave_up` 或 `blocked` 時：

- `needs_review` 一定是 true，`message` 說明條件符合但人設沒有做完。
- 畫面寫「條件符合，但人設放棄」（`blocked` 寫「條件符合，但人設說卡住了」），統計寫「完成 3（其中 1 位說放棄）」。由前端從 `results` 算，不另給數字。結案 PRD 寫「條件符合 3 次（其中 1 位說放棄）」；沒有這種情況時照舊寫「完成 3 次」。
- 舊的一輪沒有存這個值時是 null，照原本的方式顯示。

**被擋的連線**放在 `task-attempt` 的 `blockedConnections`（主機、埠、原因、次數、資源類型 `resourceType`、當時的操作 `actionIds`；後兩項可為 null，舊紀錄沒有），公開報告是 `results[].blocked_connections`。清單放不下時 `blockedConnectionsTruncated` 是 true（選填，沒有視為 false），公開報告是 `results[].blocked_connections_truncated`；backend 丟掉名稱不正常的主機時也是 true。下載的報告與問題整理的 AI 都會被告知清單不完整，但不提供沒列出的數量。

- 只記主機與埠，不記路徑與查詢字串，避免把網頁內容帶進報告。
- 主機名稱仍是受測網頁自己選的文字，可能寫成一句指令。交給模型時和網頁文字一樣當**不可信資料**，不可以放進說明；報告只當純文字顯示。
- 不改變 `outcome`，也不自動判成執行錯誤；報告在該次嘗試旁註明「部分外部內容被我們擋下」。
- 問題整理要看得到這份清單，不可把被擋掉造成的破版列為網站問題。輸入欄位由 AI科學家定。

**受測網頁能不能連公開網際網路（使用者 2026-12-25 決定，由 PM 轉達）**：可以，但只限載入畫面需要的東西，例如字型、樣式與圖片。

| 連線 | 處理 |
|---|---|
| 公開位址、80 或 443 埠：圖片、樣式、字型與程式檔的 GET 與 HEAD | 放行 |
| 公開位址的其他連線：網頁用 fetch、XHR 讀資料（GET 也算）、整頁換頁、表單、POST 等其他方法、WebSocket | 擋下並記錄 |
| 內部、本機、link-local 與 metadata 位址 | 一律擋下，不受設定影響 |

- 部署設定可以切成完全不連公開網路；請求不能指定。
- 殘餘風險：GET 的網址仍能把網頁看得到的內容帶出去。它看得到的只有受測網站與 AI 編的資料。

**每個版本要有自己的來源。** 0→1 原型和上傳的網站都是每版一個主機名稱（`<專案>-v<N>`＋尾碼）。`pathPrefix` 只限制人設走得到的頁面，**不是專案之間的隔離**：同一個來源底下的網頁可以讀彼此的內容。

**內測時執行器放行的來源：** 首版 `allowedOrigins` 只有一個值，就是受測版本自己的來源；網站自己的 API 若在別的來源，首版不支援。人設只能走到 `target.allowedOrigins`（該版本自己的來源）裡、符合 `pathPrefix` 的頁面；公開網路的子資源依上表。API、前端、原型預覽與 tester 自己的位址**一律封鎖**，即使出現在 `allowedOrigins` 也一樣；沿用既有 `gate.ts` 在連線當下檢查的作法，封鎖對象要從本機的埠改成 compose 內的主機名稱與埠（待 D 線）。

### 3.4.1 內測專用預覽埠（compose 的設定見 `deploy/README.md`）

預覽伺服器多開一個只給執行器的埠，產品使用的埠執行器連不到。

| 環境變數（預覽程序） | 意義 |
|---|---|
| `POC_PREVIEW_TEST_PORT` | 有設才開內測埠（例 4174）；不發布到宿主。後端也要設同一個值，見下方「啟動檢查」 |
| `POC_PREVIEW_TEST_BIND` | 執行器那個網路上的位址；必填，不可為 `0.0.0.0` |
| `POC_PREVIEW_BIND` | 產品用埠的位址，可用逗號列多個（對外網路位址＋`127.0.0.1`，後端截圖要用後者）。後端順便開預覽時也適用 |

執行器只改 `UXT_PREVIEW_UPSTREAM` 指向內測埠。

**啟動檢查**（後端）：設了 `UXT_TESTER_URL`、而且 `LLM_MOCK` 沒開時，下列任一項不對就拒絕啟動，並說明缺什麼；示範模式只在日誌警告。

- 沒設內測埠，或 `POC_PREVIEW_TEST_BIND` 空著、是 `0.0.0.0`。
- `POC_PREVIEW_BIND` 含 `0.0.0.0` 或內測埠的位址；兩邊都是本機位址（127.x）也算。
- 內測埠連不到，或在聽的不是內測專用的那一種。預覽是獨立程序（`IDEA2POC_PREVIEW_AUTOSTART=0`）時最多等 60 秒。
- 從內測埠的位址連得到產品預覽埠（預覽程序的設定可能和後端不同，所以實際連一次）。

因此後端要拿到和預覽程序相同的 `POC_PREVIEW_BIND`、`POC_PREVIEW_TEST_BIND`、`POC_PREVIEW_TEST_PORT`，也要連得到內測埠。後端看不到執行器自己的 `UXT_PREVIEW_UPSTREAM`，這一項仍要由部署設定保證。

內測埠的行為：只收 GET／HEAD，只開得到登記中的版本，其他回 404；讀不到登記回 503；沒有舊網址轉址。同時最多處理 32 個連線，超過的直接關掉；產品用的埠不受限。原型的 `/_ask`、`/_fill`、`/_tts` 不呼叫後端，回 200 的「沒開」（`source: "off"`，語音 `ok: false`）。

登記（`test_grants`）：一次使用（一輪或一次觀察）一筆，進行中持續延長，結束、暫停、出錯時刪除，沒刪到的 3 分鐘後失效；續跑重新登記。後端停超過 3 分鐘，進行中那一輪會暫時開不到頁面，直到後端回來。

AI 呼叫紀錄（`test_ai_calls`）：只記 owner 與路徑，不記內容與次數（`calls` 固定是 1）：同一筆登記的同一路徑只寫一次，頁面猛送請求才不會卡住別的寫入。觀察首頁的紀錄在結束時一起刪。同一版同時有兩個使用者時分不出是誰呼叫的，兩邊都記。

已接：

- 分析步驟輸入 `AnalyzeIn.preview_ai`：`{"off": true, "calls": {"/_ask": 1}}`。`off`＝這一輪原型的 AI 功能是關的，0→1 原型一律 true，上傳的網站一律 false；`calls`＝頁面呼叫過的路徑，值固定是 1，不是次數。舊範本做的原型在內測時不呼叫就直接顯示示範回答，所以 `calls` 是空的不代表畫面沒受影響。提示詞（issue-analysis 2.4.4）：因 AI 關閉而出現的示範回答，不列為網站問題。
- 報告 `preview_ai_called`：原型的頁面用到聊天、說話填表或 AI 結果元件，或 `calls` 不是空的，就註明一次；讀不到原始碼時也註明。上傳的網站不註明。
- 內測埠送出的原型 `index.html` 會在 `<head>` 加上 `<meta name="insightdock-ai-test" content="1" />`。範本看到它，表單維持收在按鈕或抽屜裡，`/_ask`、`/_fill` 照常呼叫；語音與拍照仍用示範內容。產品用的埠與上傳的網站不加。只對用新範本做的原型有效。

已知限制：登記中的版本，被攻破的執行器仍讀得到；兩個專案同時在測時兩個都看得到。MVP 用假資料時可接受。

### 3.5 要改的 tester schema（待 D 線）

| 位置 | 現在 | 改為 |
|---|---|---|
| `persona-set` 人數 | 6 | 1～8 |
| `task-specification` 任務數 | 3～5 | 1～5 |
| `task-attempt.order` 上限 | 30 | 不設上限（8×5＝40，續跑還會增加） |
| `chart.totals.personaCount` 上限 | 6 | 8 |
| `runStatus` | 六種 | 加 `paused` |
| `scheduleReason` | 三種 | 加 `budget_paused` |
| `executionErrorReason`（`runError` 沿用） | 十四種 | 加 `internal_error`：「測試程式發生問題，請再試一次」；`reason-codes` 目錄一併加 |

## 4. 人設格式

一位人設同時供辯論與受測使用：

| 欄位 | 來源 |
|---|---|
| `id`、`source_persona_id` | `id` 是 `per_…`；辯論人設的 `P1` 不符合 tester 格式，另存在 `source_persona_id` |
| `name`、`role`、`age`、`background`、`grounded_in`、`is_synthetic` | 0→1 的 `Persona`；`is_synthetic` 固定為 `true` |
| `goal`、`product_familiarity`、`operation_experience`、`exploration_patience`、`strategy`、`strategy_summary` | 1→100 的 `persona` |

送往 tester 時轉成 camelCase，只帶後半部與 `id`、`name`。人數 1～8，預設 6；任務 1～5，預設 1。

## 5. 做不到或代價高的項目

| 項目 | 實際能做到的 |
|---|---|
| 一輪暫停後從同一步接續 | 做不到；重跑停下時的那位人設，會多花一位人設的費用 |
| tester 重啟後接續 | MVP 不做；看部分報告或再測一輪 |
| 0→1 從任一舊版出發 | 只限曾停在 `trial` 的版本；回到已作廢的版本要放寬既有檢查，待驗證 |
| 上傳的編譯檔自動改版 | 做不到；用 `POST /uploads` 換新檔，再測同一批人設 |
| 停止改版中的工作（G1） | MVP 不做。0→1 的步驟在背景執行緒跑，`graph.py` 沒有取消點；畫面不放停止鈕，舊版不受影響 |
| 改版逐項進度（G2） | 只給 `stage` |
| 分流途中碰到專案上限時原地暫停 | 現在做不到：`triage_feedback` 會吞掉例外，改走「新功能」。要改 `graph.py` |
| 退回 0→1 前段 | 會重跑下游並產生費用，因此要 `acknowledge_cost` |
| 匯出整個上傳專案 | 首版不做：上傳專案匯出回 409，0→1 專案包不含內測資料 |
| 真手機內測 | 做不到；`mobile` 只是手機寬度的桌面瀏覽器 |

## 6. 待確認

- 每輪上限 US$5、專案上限 US$3 是暫定值（程式現在的專案預設是 US$5），P0 實測後再定。
- **匯入預設關閉**：`POST /api/projects/import` 回 `403 import_disabled`，不讀內容；命令列只能載入隨附的示範專案，以寫在程式裡的 SHA-256 核對。設 `IDEA2POC_ALLOW_IMPORT=1` 才會打開。**打開之前必須先完成：**
  - 流程快照裡的 `project_id` 沒有核對，可能指到別的專案；`Send` 物件不會被清理。
  - 匯入時要檢查每個欄位的型別與內容；現在只做到專案清單遇到壞資料時不會整個打不開。
  - 大型匯入會拖住其他專案的寫入。
  - 使用者送出決定的瞬間，同時以 `force` 匯入同一個專案，決定可能套到新匯入的內容。
  - 換資料夾途中被強制關閉時不會自動復原；啟動時要處理殘留。
- 待辦（和 PM 一起做，寫 compose 時）：原型的建置改在**獨立程序、獨立使用者**執行，碰不到資料庫、上傳檔與金鑰。目前建置會在解析後檢查 CSS 與 import，擋下已知寫法；之後不再逐一追新的繞法，剩下的風險由這層隔離處理。
- 待辦：匯入專案目前沒有畫面。做這個畫面時，覆蓋同編號的專案（`force=true`）前一定要請使用者確認，並標明是否已結案；預設與自動重試都不可以帶 `force`。
- Haiku 5.5、Sonnet 5.6 的 thinking 往返在 LiteLLM 的實際行為，由 E1 在移植前先驗證。

## 7. 下一版待辦：內測收尾與執行器連線

來源：2026-12-26 對 `cd90c1f`、`d48e367` 的獨立審查，結論是可以合併、沒有必改。第 1～5 項來自這次審查，第 6～8 項是同一晚做加固時記下的，第 9 項是做一鍵啟動時記下的。前八項已對照 `mvp/next`（`ed312c8`）的程式讀過，**都還沒改；除了第 7 項量過讀取時間，都沒有另外實測重現**。路徑省略 `_import/idea2poc/backend/`；行號會隨改版移動，以函式名稱為準。

| # | 現況 | 建議做法 | 完成條件 |
|---|---|---|---|
| 1 | 執行器已結束或暫停、但回應很慢時，`_settle` 會先取結果（最多 3 次、每次 120 秒），再收截圖（最多 600 秒），合計最久約 16 分鐘（依上限推算）。這段期間不會再看有沒有按停止，全機唯一的一輪名額也一直佔著。`app/testing/runs.py` `_result`、`_settle`；`app/testing/shots.py` `collect` | `collect` 每收一張就檢查這一輪是不是「停止中」，是就不再收；`_result` 每次重試之前也檢查 | 收圖途中按停止，正在收的那一張結束後就停止並讓出名額；已收到的截圖保留，沒收到的計入 `evidence_missing` |
| 2 | 只要 `evidence_missing` 大於 0，就說「整理問題時也沒有看到」；分析還沒跑或失敗時，這句話不成立。`app/testing/report_html.py`、`frontend/src/features/testing/report/ReportPage.tsx`；`app/testing/schemas.py` 的欄位說明也有同一句 | 沒收進來的張數照常顯示；後半句只在分析完成後顯示，改成「AI 整理時沒有看到這些圖片」。網頁與下載的報告一起改，欄位說明改了要重新產生 openapi 與 `schema.gen.ts` | 分析未開始、進行中、失敗時都沒有後半句，完成時才有；網頁與下載的報告一致 |
| 3 | (a) 建立這一輪的請求逾時，但執行器其實已經收到：後端直接記為失敗，沒有通知執行器停止，立刻重試會被「已有一輪在進行」擋下。(b) 查詢進度一次最多等 120 秒，離線判定卻是 60 秒，所以一次很慢的查詢失敗就會被當成離線。`app/testing/runs.py` `_follow` | (a) 建立逾時時，記為失敗之前先送停止。(b) 查詢進度的逾時要明顯短於 `OFFLINE_SECONDS`，讓離線之前至少能再試一次；數值實作時再定 | (a) 執行器收到但回應逾時後，可以立刻再開一輪。(b) 單獨一次慢查詢不會讓這一輪失敗 |
| 4 | 連線階段就逾時（主機連不到）也被說成「回應太慢」。`app/testing/tester.py` `call` 的例外處理只看是不是逾時，不分連線前後 | 還沒連上就逾時算「沒有啟動」（`OFFLINE`）；連上之後才逾時算「回應太慢」（`SLOW`）。錯誤代碼不變 | 連不到的主機說「沒有啟動」；連上後不回應說「回應太慢」 |
| 5 | 測試缺口，都在 `tests/test_c3_runs.py`：(a) 收圖時間依張數增加（`BASE_SECONDS`＋`SHOT_SECONDS`×張數）沒有測試，現有測試只把 `MOST_SECONDS` 設成 0。(b) `test_a_tester_that_is_not_running_is_said_so` 在 `d48e367` 之前也會通過，證明不了那次修改 | (a) 補張數少、張數多、碰到上限三種情況。(b) 保留它當回歸測試，另補第 4 項的連線逾時案例 | 把對應的修改還原時，新測試會失敗 |
| 6 | 步驟服務同時只處理 3 個請求（`AT_ONCE`）。斷線後重送的相同請求會等第一個做完、共用答案，不會多花錢；但等待時自己也佔一個位置，連續斷線重送會讓其他請求排隊，等滿 60 秒（`WAIT_SECONDS`）就被拒絕。`app/testing/agent_steps.py` `_Gate`、`_places` | 認出是相同請求、開始等答案時就讓出位置。要讀完內容才能認出，所以讀取期間仍要佔位，記憶體上限才守得住 | 同一個請求重送多次時，另一個不同的請求仍能馬上處理；大請求同時湧入時，記憶體上限不變 |
| 7 | 執行器每給一張截圖，就把這一輪的截圖紀錄整份重讀一次，張數越多越慢：1,800 張時每張約 0.08～0.3 秒（用合成資料量的）。`_import/product_hatcher/src/server/internal/runs.ts` `evidence`、`image` | 這一輪結束後，截圖編號對應的索引只讀一次並留在記憶體；還在跑時照舊。要重建執行器映像 | 1,800 張時，取每張的時間不隨張數增加；`SHOT_SECONDS` 依新的量測重新訂 |
| 8 | 結果超過 40 MB（`MAX_BODY`）時整份不收：測試跑完也花了錢，卻沒有報告，這一輪記為失敗。推算最大的一輪（1,240～1,840 個畫面、每頁 10,000 字）可能超過，還沒有遇過實例。`app/testing/tester.py` `call`、`app/testing/runs.py` `_result` | 先量最大的一輪實際多大，再決定分段取，或讓執行器縮短結果裡重複的頁面文字。只調高上限會增加後端記憶體用量，不建議單獨採用 | 允許設定內最大的一輪能產生報告；真的超過時，至少保留已完成的任務結果 |
| 9 | 建置原型、截圖與驗收都和後端同一個 Linux 使用者。`mvp/clean-child-env` 讓子程序不繼承金鑰之後，同一個使用者仍讀得到 `/proc/<後端>/environ` 裡的金鑰，也讀得到資料庫與上傳檔。要先突破才用得到：`vite build` 只打包、不執行原型原始碼，檔案與 import 都有檢查；較大的入口是截圖與驗收，Chromium 會真的執行 AI 寫的頁面，Playwright 預設不開瀏覽器沙箱。讀程式的判斷，沒有實測 | 新增獨立的 `builder` 容器：沒有金鑰、沒有對外網路、不掛資料庫，只掛原型版本資料夾；建置、截圖、驗收都送過去做。需要一個內部介面，截圖要開的預覽也要接過去。不在同一個容器換使用者：那要拿掉 `no-new-privileges` 與 `cap_drop`。**接真實資料之前要完成**；MVP 用假資料、只在本機，先接受 | 從 `builder` 讀不到金鑰、資料庫與上傳檔，也連不到公開網路；0→1 的建置、截圖、驗收結果和搬移前相同 |

建議順序：3 → 1 → 4（連同 5b）→ 2 → 5a；之後是 8 → 7 → 6。第 3、1 項會讓使用者暫時不能再測；第 2、4、5 項只影響文字或測試；第 8 項後果最重，但只有很大的一輪才可能遇到；第 7、6 項只影響速度與排隊。第 9 項是獨立的一件工作，不排在上面的順序裡。
