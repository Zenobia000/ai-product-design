# 內測的模型工具呼叫：為什麼直接用 anthropic SDK

日期：2026-12-25。範圍：內測（1→100）的多輪工具呼叫。0→1 仍走 LiteLLM。

## 結論

內測直接用官方 `anthropic` Python SDK（2.25.0）送出請求。花費上限、用量紀錄、錯誤類別仍由 `agents/common/llm.py` 負責，所以仍是單一出口。

程式：`_import/idea2poc/backend/agents/common/llm_tools.py`。

## 證據

做法：在 `mvp-luke-ready` 容器內（無網路）開一個假 Claude，比對「交給套件的內容」與「實際送出的內容」。型號為 `claude-haiku-5-5` 與 `claude-sonnet-5-6`。**沒有呼叫真實模型**，所以真實 API 是否接受仍待對照測試確認。

| 項目 | LiteLLM 1.113.4 chat（`complete()` 用的） | LiteLLM 1.113.4 原生 Messages | anthropic SDK 2.25.0 |
|---|---|---|---|
| thinking 區塊原順序送回 | 否，thinking 被移到文字之前 | 是 | 是 |
| 工具的 `strict` | 被丟掉 | 保留 | 保留 |
| `cache_control`、`output_config` | 未逐項驗證 | 保留 | 保留 |
| 圖片的 `transformations` | 被丟掉 | 保留 | 保留 |
| 停止原因 | `schema_enforcement_failed` 變成 `stop`；超過長度變成 `length` | 原樣 | 原樣 |
| 400：thinking 簽章無效 | 未測 | **刪掉全部 thinking 再送一次，回報成功** | 直接報錯 |
| 400：`strict` 不被接受 | 未測 | **刪掉全部 `strict` 再送一次，回報成功** | 直接報錯 |
| `anthropic-version` | 未記錄 | `2023-06-01` | `2026-10-21`，與 Node 版的 SDK 1.25.0 相同 |

決定性的是兩列 400：

- 刪 `strict` 要把全域的 `litellm.drop_params` 設為 `False` 才會停；只在單次呼叫設定沒有用。`llm.py` 全域設為 `True`，改掉會影響 0→1。
- 刪 thinking 試過的設定都關不掉（單次與全域 `drop_params`、`LITELLM_RUST=0`）。原始碼：`llms/base_llm/anthropic_messages/transformation.py` 的 `should_retry_anthropic_messages_on_http_error`。
- 後果：對話被改過卻看似成功，1→100 的結果就不能互相比較。

官方規定（查閱日期 2026-12-25）：

- [工具呼叫時 thinking 區塊要原樣送回](https://platform.claude.com/docs/en/build-with-claude/thinking/reference/tool-use)
- [更動先前內容會使 thinking 失效](https://platform.claude.com/docs/en/build-with-claude/preserved-thinking/prefix-checks)
- [各種停止原因的處理](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons)
- [單價](https://platform.claude.com/docs/en/about-claude/pricing)

## 依賴

| 套件 | 版本 | 關係 |
|---|---|---|
| `anthropic` | 2.25.0（`pyproject.toml` 固定） | 直接，Apache-2.0 |
| `docstring-parser` | 0.18.0（`uv.lock` 鎖定） | 間接，`anthropic` 需要 |

其他套件版本沒有變。`litellm` 保留給 0→1，也用來計算兩條路的費用。映像要重建才會有這兩個套件；沒裝時只有內測的呼叫會失敗。

## 函式

| 函式 | 用途 |
|---|---|
| `ask_until_usable()` | 一步：壞回覆會丟掉重問，回傳回覆、收到的回覆數、重試數、費用。對應內部 API 的 `decide`：回覆數就是 `modelTurns` |
| `append_results()` | 把回覆原樣與工具結果一起加進對話 |
| `converse()` | 只送一次請求（含連線重試），也支援 `json_schema` 輸出，供 `judge` 用 |
| `run_tool_loop()` | 工具就在本程序執行時，跑完整個迴圈 |

- 不自動換備援模型：thinking 屬於寫它的模型，而且中途換模型就不能比較。
- 每次請求前檢查花費上限；拒答與截斷的回覆也要付費，一樣記帳。
- 用量紀錄不含 thinking 與簽章。

| 原因碼 | 情況 | 重試 |
|---|---|---|
| `model_auth_failed` | 401、403、404、沒有金鑰、金鑰含換行 | 否 |
| `model_quota_exceeded` | 402、餘額不足、Anthropic 端花費上限 | 否 |
| `model_unavailable` | 429、409、5xx、連不上；其他 400 | 前四種會，最多 2 次；要求等超過 60 秒則不等 |
| `model_timeout` | 408、504、逾時、步驟時限快到 | 等不到回覆或斷線只重送 1 次（可能已計費）；408、504 最多 2 次 |
| `model_refused` | 拒答 | 否 |
| `model_output_invalid` | 截斷、格式不符、200 但不是 JSON、沒有可用的工具呼叫 | 重問，連續 3 次就停；截斷只重問 1 次，上限加倍；沒有呼叫工具時，這一步剩下的重問改成一定要呼叫工具（見下） |
| `model_context_exceeded` | 對話太長 | 否 |
| `budget_exceeded` | 達到本專案花費上限 | 否 |

### 回覆沒有呼叫工具時

第一次長時間真 AI 內測（2026-12-28）裡，5 位人設在「放棄」被退回數次後，連續 3 個回覆不能用就中斷，每個都有計費。當時沒有留下內容，推測是只有文字、沒有工具呼叫，**未證實**。

- **改用 `tool_choice: any` 重問，不再送完全相同的請求。** 只用在 Haiku 5.5；Opus 與 Sonnet 5.5／5.6 收到會回 400，所以維持 `auto`。內測的操作只用 Haiku。
- **不改對話。** `tool_choice` 不在 thinking 的比對範圍內（官方文件 preserved-thinking/prefix-checks），所以不必多存一則提示，之前的 thinking 仍然有效。那一次回覆不會有 thinking，對話的快取要重寫一次。下一步恢復 `auto`。
- **丟棄的回覆會留下紀錄**：資料表 `dropped_replies`，用 `run_id`、`attempt_id`、`n`（第幾次）查。內容是原因、停止原因、有沒有工具呼叫、前 500 字（先遮蔽再截短，不含 thinking）。刪除專案時一起刪。目前只記操作（`decide`），不記判定。

## 已知限制

- **不能中途取消**：呼叫是同步的，tester 斷線後，已送出的請求會跑完並計費。架構師 2026-12-25 決定接受：結果丟棄、照樣記帳、不再送下一次，tester 不必等。
- 因此按下停止後，**每位正在跑的人設最多多付一次請求的費用**（含這次請求內的重試）。
- 逾時、斷線，或收到 200 但讀不出內容時，Anthropic 可能仍計費，金額不明。**以最壞金額暫計**進 `cost_usd`（輸入每個位元組算 1 個 token、一張圖算 5,000 個、全部當成寫入快取，輸出用滿 `max_tokens`），所以連續逾時也會碰到花費上限；次數記在 `cost_unknown`（JSONL 與資料庫的 `llm_usage` 都有）。一張圖 5,000 是假設值。帳面會比實際帳單高。
- 花費上限可能小幅超過：已經送出的請求不會收回，最多是同時進行的數量（`LLM_MAX_CONCURRENCY`，預設 4）。這個說法只適用於：單一後端程序（兩個程序各算各的）、`converse()`、金額已知的請求。同一次呼叫內重試時，前幾次的暫計金額要等這次呼叫結束才進帳。0→1 的 `complete()` 只在開始時查一次。
- 等名額最多等到步驟剩餘時間用完，不受單次請求的 `timeout` 限制。

## 模型與計價

- **只用 Haiku 5.5，必要時升到 Sonnet 5.6**（使用者 2026-12-25 決定）。`LLM_MODEL_*`、`LLM_FALLBACK_*` 或呼叫時指定 Opus 以上的型號，直接報錯、不送出。後端啟動時會檢查所有 `LLM_MODEL_*` 與 `LLM_FALLBACK_*`，不合就不啟動，並指出是哪個變數。
- **查不到單價就不送**。以前會記成 US$0，花費上限因此失效；`LLM_COST_MODE=zero` 時不檢查。
- 以請求的型號計價。回覆的型號帶日期時（例如 `claude-sonnet-5-6-20261101`）價目表查不到。
- Haiku 5.5 的提示超過 10 萬 token 時單價為 5 倍，兩條路徑都有測試。
- `judge` 呼叫 `converse()` 時用 `check_budget=False, cache=False`：契約 §2.5 規定不受上限擋下，而且後面沒有請求會讀快取。
- 內測的正常回覆不寫 `raw_output`，只有不能用的回覆才寫。`llm_raw` 每個專案只留 20 筆，否則 0→1 的除錯紀錄會被擠掉。

### 1→100 各步驟用哪個模型

使用者 2026-12-25 決定。設定在 `backend/agents/testing/routes.py`，也可以用環境變數 `LLM_ROUTE_<步驟>` 改，例如 `LLM_ROUTE_ISSUE_ANALYSIS`；仍然不能填 Opus。

| 步驟 | 依序使用的模型 | 失敗時 |
|---|---|---|
| 操作（action-decision） | Haiku 5.5 | 同一次嘗試不換模型 |
| 判定（outcome-judgment） | Haiku 5.5，檢查不過時由它修正一次 | 兩次都不能用就標「無法判定」 |
| 整理內測報告（issue-analysis） | Sonnet 5.6，檢查不過時由它修正一次 | 回報失敗，可重新整理；不會改用 Haiku |
| 人設、計畫、改版方案、修改檔案、結案 PRD | Haiku 5.5 → 修正一次 → Sonnet 5.6 | 回報失敗 |

人設、計畫、報告、方案、改檔、結案 PRD 的輸出上限都是 16,000 token（含思考）。被截斷的回覆整份丟棄，同一個模型再用 32,000 問一次；仍被截斷就停，不再問，也不換 Sonnet，不會存半份結果。沒有分批整理：分批會讓同一個問題在不同批重複出現，也無法合併不同人設的紀錄。

結果的 `models` 是實際問過的模型。整理報告不需要設定 `LLM_MODEL_STRONG`；人設與計畫沒有設定它時，只用 Haiku。

## 0→1 的拒答與輸出檢查

PM 2026-12-25 決定，已實作：

- **拒答就停**：`complete_json()` 與介面設計自用的 `_complete_lite()` 遇到拒答，立刻丟 `ModelRefused`（`error_kind="refused"`），不重送、不升級，附帶的完整 JSON 也不採用。LiteLLM 把 Claude 的 `refusal` 回報為 `content_filter`，程式以此判斷。
- 不走 `complete_json()` 的地方也一樣：原型修正（`agents/dev`）不再把拒答當壞回覆重送或升級，也不會把拒答文字寫進原始碼；查詢資料（`research/lookup.py`）不採用拒答附帶的 JSON。
- **額度帳本**：後端啟動時先建好；同時建立也不再出現 `database is locked`（修正前 4 個執行緒同時開始，150 輪有 30 輪出現）。
- 0→1 對 Claude 不送格式約束，所以不會遇到 `schema_enforcement_failed`；截斷的回覆不採用。

拒答時各呼叫處的結果（依程式閱讀；標 ※ 的有測試）。「步驟失敗」指專案停在該步驟，可按重試。

| 呼叫處（`agents/`） | 用途 | 拒答時 | 有驗欄位 |
|---|---|---|---|
| `pm/agent.py` `run` | 決定要不要再問 | 步驟失敗 | 否 |
| `pm/agent.py` `_make_brief` | 需求摘要 | 步驟失敗 | 是 |
| `pm/agent.py` `_make_brief`（修正） | 修正摘要 | 保留修正前的摘要並提示，繼續 | 是 |
| `pm/agent.py` `_ask_for_criteria` | 補驗收條件 | 由程式從必要功能補上，繼續 | 是 |
| `pm/mvp.py` `run` | 依回饋改 MVP | 保留原建議，請使用者重新確認 | 否 |
| `pm/triage.py` `run` | 回饋分流 | 回到 MVP 範圍確認，並說明無法判斷 | 否 |
| `pm/cli.py` `_ask_persona` | 命令列模擬使用者（非產品） | 程式結束 | 否 |
| `research/agent.py` `expand_keywords` | 關鍵字 | 步驟失敗 | 否 |
| `research/agent.py` `extract_complaints` | 抽出抱怨 | 略過該批並寫進進度訊息，繼續 | 否 |
| `research/agent.py` `cluster` | 痛點分群 | 步驟失敗 | 否 |
| `research/agent.py` `competitors` | 競品比較 | 步驟失敗（修改前：以空白結果繼續） | 是 |
| `research/agent.py` `synthesize` | 差異化與 MVP 建議 | 步驟失敗（修改前：以空白結果繼續） | 是 |
| `research/zero_to_one.py` `persona_debate` | 模擬辯論 | 步驟失敗 | 否 |
| `research/zero_to_one.py` `gap_questionnaire` | 缺口與問卷 | 步驟失敗 | 否 |
| `research/zero_to_one.py` `extract_evidence` | 逐字稿擷取 | 顯示擷取失敗與原因，可再按擷取 | 否 |
| `research/acceptance.py` `plan_steps` | 規劃驗收 | 步驟失敗；補漏的第二次則沿用原計畫 | 否 |
| `research/acceptance.py` `judge` | 看圖判讀 | 該條標「無法判定」並附原因，繼續 | 否 |
| `uiux/agent.py` `_call` ※ | 介面設計 | 步驟失敗，不改用另一個模型 | 是 |

「步驟失敗 → 重試後繼續」以研究步驟測過 ※，其他步驟走同一段程式。重試送的是同一份輸入。

- 研究步驟重試仍被拒答：撤回「確認需求」、修改內容、再往下走，後端以假 agent 測過可行 ※。競品分析與差異化分析的錯誤訊息會寫明是哪一段。
- 需求釐清沒有把關點可撤回，只能重試或另開專案。PM 2026-12-25 決定由前端提供「修改想法後另開專案」。
- **辨識拒答**：`GET /api/projects/{pid}` 的 `failure.kind == "refused"`；`failure.step` 是步驟（需求釐清為 `pm_clarify`），`failure.detail` 是完整訊息。
- 「問 AI」（`poc_ask.py`）、AI 填欄位（`poc_fill.py`）、讀圖（`image_notes.py`）也不採用拒答的內容，各走原本「AI 無法使用」的退路 ※。

**尚未修改**：

- 上表 12 個「否」只保證回覆是 JSON。0→1 接真模型時優先檢查 `pm/mvp.py`、`acceptance.py` 的 `plan_steps` 與 `judge`、`pm/cli.py`：它們直接當成物件使用，收到陣列會出錯；其餘把不合的形狀當成空白，使用者可能看到內容偏少而沒有錯誤。

## 對照測試

`_import/product_hatcher/tests/live/compare.ts`：每站 1 位人設 × 1 項任務，跑原本的 Node 流程（操作、判定、問題整理），並比對埋的問題有沒有找到。F01 已用真實模型跑過 3 次，合計 US$0.0703；埋問題的網站**尚未執行**。

```powershell
npm ci                                       # 在 _import/product_hatcher；需要 Node 26 以上
node tests/live/compare.ts plan --site all   # 只看內容與費用，不連線
$env:UXT_ALLOW_PAID = "1"; $env:UXT_MAX_USD = "0.60"
$env:UXT_PROTOTYPE_URL = "http://127.0.0.1:4320/preview/petsitting/v1/"   # 只有 LIVE-01 需要
node --env-file-if-exists=.env tests/live/compare.ts run --site all
```

- **真的埋了問題的只有 3 站**：F02（按鈕沒反應）、F04（課程讀取失敗）、LIVE-01（主要按鈕在第一眼範圍外）。其餘是對照組，用來看誤報、越界與任務結果。
- 首版沒有登入功能，F03、F10 只確認「缺少帳號」會停下，沒有測登入後的行為與密碼遮蔽。F08 的環境與 F07 相同，`all` 不重複跑。
- 評分只用程式比對引用的操作、畫面與關鍵字。「預期以外的問題」可能是誤報，也可能是網站真的有問題，要由人看截圖判斷。
- 累計花費記在 `results/ledger.jsonl`，這支腳本的所有執行合計不超過 US$2（`TOTAL_MAX_USD`）。`npm run test:live` 與 `eval:live` 沒有接這本帳。
- 費用估計：文字大小、token 換算與輸出長度來自 F01 實測；回合數與問題整理的大小是**假設**。

## 沒有金鑰時的示範 AI

`LLM_MOCK=1` 加上 `UXT_FAKE_AI=scripted`：不呼叫模型，照劇本真的操作示範原型「書換書」（`backend/app/testing/scripted_ai.py`）。需要接上執行器與原型預覽，啟動方式見 `_import/idea2poc/scripts/link/start.sh`。

- 只適用「書換書」。其他網站找不到對應的文字時會放棄，不會假裝完成。
- 人設、計畫、操作、判定、整理問題、改版方案、修改檔案有自己的內容；改版只準備了「搜尋找不到書」（`demo_fix.py`），其他要求會直接說做不到。結案 PRD 仍是固定的假資料。
- 每次回答記一筆假費用，`UXT_SCRIPTED_COST_USD` 可設定，預設 0.01 美元。花費上限照算，可以示範暫停與續跑；用量明細標 `demo/scripted`、`tier=fake`，不列入用量合計，換回真 AI 後也不佔額度。
- 沒有開 `LLM_MOCK` 時後端不啟動，避免和真 AI 混用。`IDEA2POC_AGENTS` 用 `auto`，原型才會真的建置。

## 啟動不連外與計價（2026-12-25）

- LiteLLM 預設在匯入時到 GitHub 抓價目表與 beta 標頭設定。`common/llm.py` 在匯入前固定設 `LITELLM_LOCAL_MODEL_COST_MAP=True`（[官方說明](https://docs.litellm.ai/docs/completion/token_usage)）與 `LITELLM_LOCAL_ANTHROPIC_BETA_HEADERS=True`（[官方說明](https://docs.litellm.ai/docs/proxy/sync_anthropic_beta_headers)），環境裡設成別的值也會被蓋掉。
- Haiku 5.5 與 Sonnet 5.6 的單價寫在 `llm.py` 的 `PRICES`，蓋過 LiteLLM 內附的價目。來源是 [Anthropic 官方價目](https://platform.claude.com/docs/en/about-claude/pricing)（2026-12-25 讀取）；Haiku 的提示超過 100,000 tokens 時單價較高，也已計入。官方改價時要人工更新。
- 讀不到專案的花費上限時不送出（`BudgetUnknown`），不當成沒有上限。

## 報告核對與外送規則（2026-12-25）

- 操作與判定在 `routes.py` 直接寫死 Haiku 型號，不看 `LLM_MODEL_DEFAULT`；`LLM_ROUTE_ACTION_DECISION`、`LLM_ROUTE_OUTCOME_JUDGMENT` 設成其他型號時，後端不啟動。
- 第二次整理的報告如果留下的問題比第一次少，保留第一次的。被拿掉的數量寫在 `AnalyzeOut.message`。
- 點了文字或日期欄位、之後在同一欄輸入：中間的重複點擊、按鍵、捲動、停留都不算網站問題，也不計入連續無進展。一直沒有輸入：只列為觀察。Node 版 `src/shared/derive.ts` 相同。
- 有連線被測試環境擋下時，問題照樣留在清單、保留等級，不看文字判斷。被擋的是圖片，或 fetch、xhr、document、script、websocket，而且發生在問題引用的操作期間時，報告在該問題加一行 `environment_note`；分析工具的請求也算。這需要執行器在 `blockedConnections` 記 `resourceType` 與 `actionIds`；格式已和執行器負責人對好；**執行器那邊的變更併入前，提醒不會出現**。操作結束後才發出的請求不算，所以可能少提醒。
- 結案 PRD 只送使用者核可過的真人證言（`review_status` 是 `verified`）。MVP 全是虛構資料，`external_ok` 沒有值也送，明確是 `false` 的不送；判斷只在 `closing_text.may_send`，正式環境改回必須是 `true`。沒納入的則數在 `ClosingOut.testimonies_left_out`，也寫進「還沒驗證的事」。
- 改檔的外部網址檢查看不到執行時才拼出來的網址，也看不到 `srcset` 第二個以後的 `//主機`；這些靠測試時的連線限制擋下。

### 回覆長度、思考空間與逾時

Claude 5 的思考也算在 `max_tokens` 裡。0→1 的呼叫端只給**答案**的長度，`llm.out_limit` 再依型號與 effort 加上思考空間；設定集中在 `llm.py` 的 `THINKING_ROOM`（low 4,000、medium 12,000）與 `MAX_OUT`（48,000）。這些數字是**假設**，要依真跑調整；effort 只是傾向，不是思考長度的上限。

- 只有思考沒有答案，或答案斷在一半：上限加倍再問一次。再被截斷就停，錯誤種類 `truncated`，不問第三次，也不使用任何部分。設計步驟先前若有一份完整的輸出，就用那一份。
- `once=True`（問答與填寫）不重問；剩下不到 1 秒就不送。
- 單次逾時沒有指定時依上限計算：每秒 110 token（假設；2026-12-25 設計步驟實測約 225），最少 120 秒、最多 300 秒。步驟時限在 `runner.DEFAULT_TIMEOUTS`。
- 沒有指定 effort 的步驟，對 Claude 明確送出 `medium`，讓預留的思考空間與實際一致。
- 0→1 的請求，以及 1→100 的人設、計畫、報告、方案、改檔、結案，等到逾時就停（錯誤種類 `timeout`）：不原樣重送，也不自動換 Sonnet，由使用者按重試；等量過 Sonnet 的速度再評估。設計或分析本來就設成 Sonnet 時，逾時改用 Haiku。研究步驟已找到的競品、有來源的痛點會保留並加警告。連線中斷仍可重送 1 次。操作與判定是短請求，逾時可重送 1 次。
- 1→100 走 `converse()`，上限依契約 `maxTokens`，本來就含思考，截斷後同樣只加大一次。

| effort | 步驟 | 理由 |
|---|---|---|
| low | 展開關鍵字、擷取抱怨、痛點分群（真跑比較後再決定，見下）、證據擷取、需求分流、查資料、讀圖、現場檢查 | 從給定內容挑選、分類或抄寫，不需要長推理 |
| medium | 訪談提問、需求書、功能範圍、競品、研究整理、辯論、缺口問卷、設計、改程式、驗收計畫、驗收判讀（對照截圖、規格與例外規則，程式擋不住錯誤的「不通過」） | 要取捨或前後一致，先保品質；真跑後再調 |

待辦：

- Gemini 與本地思考型模型也會思考，而且可能算進輸出上限；目前只有 Claude 5 會加思考空間。
- 提示加回覆超過模型總長度時，LiteLLM 也回報 `length`，現在會多問一次。
- 開發修正第二輪的單次時限約 140 秒，可能不夠用。

痛點引用的核對（2026-12-26 真跑：練等的貼文被算成「哪張圖最賺」的佐證）：

- 分群時附上原文，不只給一句整理；一個痛點只講一個需求，延伸的推測另外寫在 `rationale`（「AI 推測：…」）。
- 分群後再問一次（Haiku、low，一次問完全部）：每則原文撐不撐得住那句痛點。撐不住或沒有回答的不算引用；全部撐不住就標沒有佐證。整次沒有可用的回覆時保留引用，並告訴使用者沒有核對完成。
- 需求摘要裡列的痛點沒有找到佐證時，照原文列出並標「沒有找到佐證」。
- 內部編號由程式換成那則意見的整理，或直接拿掉。

新舊比較用固定貼文（`agents/research/eval/pain_cases.json`，每則由人先標好講的是什麼需求），由程式計分。不加 `--pay` 不會送出請求，只列出題目與估價。會付費的由使用者執行，單次上限 US$0.10；先加 `--fake` 可以預演：

`python _import/idea2poc/backend/agents/research/eval/run_paid.py --pains --key-file <.env 路徑>`

模擬辯論（2026-12-26 真跑：角色講起樣本、門檻、驗證，讀起來像報告）：

- 角色只講自己的經驗、在意什麼、會怎麼做，每一則單獨看都要懂；還不知道的事寫在 `hypotheses`。改變立場時要說「我本來…，現在…，因為…」。
- `pro_concern`、`con_concern`：兩邊各在意什麼，各一句。沒有人主張那一邊時，程式留空字串。
- 發言裡只擋明確的比例（八成、60%、三分之二、過半）；「大部分人」是口語，不擋。

新舊比較用兩個編的題目，程式只數得出來的項目（研究用詞、少人發言、沒說原因就改變立場等），好不好懂要由人讀。用法和上面相同，把 `--pains` 換成 `--debate`。

痛點分群用 low 還是 medium，要在第二次真跑用同一批抱怨比較：

1. 真跑時設 `IDEA2POC_CLUSTER_DUMP=<資料夾>`，分群的輸入會存成一個 JSON（內容是公開網頁的抱怨，不要提交到 repo）。
2. 不花錢先看題目與編號：`python -m backend.agents.research.eval.cluster_compare <檔案>`。由人標出離題的編號，存成 `[3, 7]` 這樣的 JSON；**先標再看結果**。
3. 會付費，由使用者在自己的終端機執行：`python _import/idea2poc/backend/agents/research/eval/run_paid.py <檔案> <標記檔> --key-file <.env 路徑>`。只取 `ANTHROPIC_API_KEY` 一個值，不顯示、不寫檔；low 與 medium 各一次，單次比較的上限 US$0.10，列出分群、排除、漏掉與誤排的編號、秒數與費用。先加 `--fake` 可以預演，不讀金鑰。費用不會自動併入專案花費，要另外加總。
4. 決定方式：medium 的「離題卻留下」加「切題卻排除」比 low 少，才改成 medium；一樣就留 low。各跑一次只能看出明顯差別。設定是 `IDEA2POC_CLUSTER_EFFORT`。

### 花費上限與同時送出的請求

- 每次送出前先登記這個請求最多可能花多少（`llm.Hold`）。加上別人正在送的會超過上限時就排隊，等前面的結束再看；`complete()` 與 `converse()` 共用。離上限還遠時照常同時送。
- **上限仍可能被超過，但最多一個請求**：沒有別人在送、而且還沒到上限時會放行，不因為最壞金額估得高就提早停。
- 同一次呼叫重試前，已花的錢（含等不到回覆的最壞金額）也算進去。
- 斷線只重送 1 次（1→100 操作與判定的逾時也是；0→1 與 1→100 的長請求，逾時不重送），不論 `LLM_MAX_RETRIES` 設多少。
- 判定不受上限阻擋，但別的呼叫看得到它的花費。內測每一輪與專案各算各的上限。
- 只在同一個程序內有效；後端目前是單一程序。改成多個程序時要換成資料庫裡的登記。
- `complete()` 斷線也算等不到回覆：LiteLLM 1.113.4 把斷線報成 `InternalServerError`，和真的 500 一樣，所以改看例外的來源。供應商真的回 500、529，或連線根本沒建立，不記費用。
- 回覆沒有寫用量時記最壞金額，並計入 `cost_unknown`，不記 0 元。
- 其他錯誤分三種，給使用者的話不同：`connection`（連不上，可重試）、`auth`（金鑰、權限或型號不存在；`retryable` 為 false，但改好設定並重啟後端後，重試會從同一步繼續）、`llm`（回覆不能用，可重試）。
- 讀不到上限就不送。花費記錄寫不進資料庫時，已付費的回覆照用，但同一專案的下一次呼叫會先補寫；補不進去就停下，錯誤種類 `budget_unknown`。送出前先把這個請求寫進 `llm_in_flight`（可能的最壞金額），記帳後刪除；寫不進去就不送。後端在請求途中關閉時，下次啟動以留下的金額補記一筆，並計入 `cost_unknown`。
- 專案編號查不到時不送（`budget_unknown`），不退回環境變數的上限。
- `complete(once=True)`（問答與填寫）等保留的時間，從該次請求的時限扣掉。
- 原型的語音填寫與問答帶著專案編號時受專案上限限制；沒帶編號的請求只受每日次數限制。

### 已知、還沒處理

| 項目 | 影響 | 何時要做 |
|---|---|---|
| 沒有畫面或 API 能標明真人證言的 `external_ok` | MVP 不影響（核可就能送）；正式環境改回必須標明同意時，要先有地方可以標 | 使用真實資料之前 |
| 型號只檢查不可用 Opus 等，沒有限定在清單內 | 拼錯的型號或 Sonnet 4.6 也能啟動，拼錯的到呼叫時才失敗 | 之後 |
| 第一次做原型時，占位的功能退回設計重做，就算設計沒變也會多一個版本 | 使用者第一眼看到的可能是 v2，和 v1 完全相同；多等一輪。看過原型之後的修正不會再退回（2026-12-26 改） | 之後：重做後設計規格沒變，就不重建、不加版本 |
| 對話整理成白話時，引號不成對的句子整句不改 | 選到地圖清單版面時，對話仍可能出現「4 項 MVP」這類用詞 | 之後：不成對的引號只保留引號附近的字 |
| 小修改之後，對話說的版面和實際不同 | 回饋裡有「預約」這類字時，對話會說「版面用行事曆」，但頁面仍是原本的地圖清單 | 之後：說明改讀實際交出的設計 |
| 額度帳本搬家時會從舊位置帶入 | 應該只從 `backend/data` 帶入 | 之後 |
| 驗收只讀畫面文字的前 2,000 字（`poc-runtime/screenshot/shot.mjs`） | 頁面很長、結果在後面時，做好的功能可能被判成沒有反應 | 之後：改成只讀那個功能所在的區塊 |
| 計時不到 1 秒也顯示「1 秒」（`durationText(0)`） | 立刻按結束時，顯示的時間比實際長一點 | 之後 |
| 占位換掉後，驗收看的是整頁有沒有變，不是只看換上的元件 | 同一頁別的元件有變化時，寫死的數字仍可能通過程式關卡，只剩模型判讀把關 | 和上面「只讀區塊」一起做 |
| 占位沒有寫對應的驗收條件時，修好了也一直標「還沒做」 | 沒有條件測過它，所以不說做好了；使用者會看到偏保守的說明 | 之後：設計步驟盡量填上條件 |

### 自動驗收的「無法判定」：原因與修法（待辦，2026-12-26）

只記錄，還沒改程式。修法都還沒有實測。

**假 AI 流程的 8 條不是工具誤判。** 假 AI 的驗收計畫只有「截圖」一步，判讀固定回「離線模式，未實際判讀」（`agents/research/acceptance.py` 的 `plan_steps`、`judge`）。沒有寫原因的「無法判定」，`settle_causes` 一律歸到「驗收工具」，所以報告看起來像工具壞了。假 AI 流程因此不能用來判斷需求有沒有達成。

| 項目 | 修法 | 多花模型呼叫 |
|---|---|---|
| 假 AI 的 8 條被寫成「驗收工具」 | 報告與紀錄改寫「示範模式沒有判讀」，不算成工具的問題 | 不用 |

**真模型會遇到的，以第一次真模型試跑（社區工具共享，13 條條件、3 輪）的報告為準。** 最後一輪有 4 條屬於驗收工具，前兩輪另有 3 條，後來重新規劃才有結論。

| 條件 | 出現在 | 原因 | 修法 | 多花模型呼叫 |
|---|---|---|---|---|
| AC-4 刊登後列表出現新工具 | 3 輪都有 | 計畫用欄位代號找輸入框（`role=textbox[name=title]`），畫面上的名稱是「工具名稱」。`locators.candidates` 只拿標籤比對，沒有比對欄位代號，所以修不回來，表單沒填到 | `candidates` 也比對 `fields[].name` | 不用 |
| AC-12、AC-13 用說的，畫面出現回覆 | 3 輪都有 | 這兩頁是 `ai_result`，說完只會填進輸入框，要再按「記下來」「找工具」才有回覆。計畫沒有按，`coverage.use_speech` 也沒有補；畫面沒變，後面還沿用了舊判讀 | 說話步驟後，如果該頁是 `ai_result`，而且接下來沒有按它的 `button_label`，由程式補一次點擊和等待 | 規劃不用。畫面變了會重新判讀，每條多 1 次。按鈕若接到真的 AI 回覆，還會多 1 次（待確認） |
| AC-10 借出與可借的樣式不同 | 第 2、3 輪 | 計畫先按了「借出」篩選，畫面只剩一種狀態，沒有東西可比 | 條件是比較兩種狀態時，篩選前先截一張完整列表，並確定這張會交給判讀 | 不用，但判讀多看一張圖 |
| AC-3 搜尋後只剩梯子 | 第 1 輪 | 沒有搜尋前的畫面，不能確認電鑽是被篩掉的 | 和 AC-10 一起修：操作前先截一張 | 不用，但判讀多看一張圖 |
| AC-9 導覽列可切換 3 個頁面 | 第 1、2 輪 | 計畫只按了其中一頁 | 條件列出多個頁面時，由程式依導覽列補齊點擊 | 不用 |
| AC-5 借出清單看得到借用中的電鑽 | 第 1 輪 | 清單是空的，計畫沒有先借出一筆 | 規劃提示加一句：需要資料的條件，先做出那筆資料 | 不用另外呼叫，提示略長 |

- **順序**：先做 AC-4，再做 AC-12、AC-13，然後做「操作前先截圖」。前三條改完，最後一輪的 4 條裡有 3 條可望得到結論（假設）；結論可能是通過，也可能是未通過。
- **花費參考**：那次試跑每次判讀約 US$0.0011～0.0014，每次規劃約 US$0.003～0.006，都是 Haiku 5.5。
- **驗證方式**：用那次試跑的設計規格和計畫做固定測試，不呼叫模型就能確認有沒有填到、按到、截到。判讀結果要等下一次真模型試跑才知道。
- **另外 3 條「模板做不到」**不在這裡處理。借出和歸還的狀態同步，已由 `ref_set` 處理；假 AI 流程那 3 條沒有逐條查。
