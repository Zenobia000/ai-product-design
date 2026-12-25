# P05／P06／P09／P10「重新產生這一步」做法（待架構師確認）

畫面規格：`mvp-screens.md` §2.5。對照程式：`mvp/api-skeleton` 80b4b36。分支 `mvp/regenerate-steps`。

## 1. 回到哪個節點

每一步加一個節點 `regen_<步驟>`，從把關點進、做完回到同一個把關點。不新增第二條流程。

| 頁 | 把關點 | 重跑的節點 | 重跑內容與費用 | 說明目前會不會進模型 |
|---|---|---|---|---|
| P05 | `select_pain` | `research` | 整個研究：搜尋、分群、競品、差異化；多次呼叫，四步裡最貴 | **不會**，research 不讀任何回饋 |
| P06 | `debate_decide` | `persona_debate` | 人設＋整場辯論，**一次呼叫**（上限 6000 tokens） | **不會**，輸入只有需求與痛點 |
| P09 | `select_mvp` | `pm_mvp` | 有說明時一次輕量呼叫，調整功能清單；概念書由程式重組 | 會（當成 `user_feedback`） |
| P10 | `select_style` | `uiux_design` | 重出三個風格提案（含設計規格） | 模組說明寫會讀 `user_feedback`，**未實測** |

PM 已同意（2026-12-25）：P06 整場重辯、P05 整個研究重跑、到上限回原把關點。端點另開傾向同意，以架構師為準。

P06 不做「只重做結論」：結論和辯論是同一次呼叫產生的，拆開要新增提示詞，也省不到一次呼叫。

`regen_*` 節點包住既有的 `agent_node`：成功才換上新狀態；**任何例外都不往外丟**，保留原狀態、記下 `{kind, message, note}`，照樣回到把關點。`agent_node` 本來就在深拷貝上做、全部驗證過才存交接物，所以舊結果不會被半套蓋掉。

- `pm/mvp.py` 現在自己吞掉模型錯誤、回原建議。重新產生時要讓它往外丟，否則失敗看起來像成功。
- UIUX 的 `guard.safe` 有程式後備值，同樣的問題要確認。
- 到花費上限：一樣回原把關點，`kind=budget`，舊結果可以決定，不用暫停卡。決定卡上方寫「花費到上限，這次沒有重新產生」，旁邊放「調高上限」，開對話框填新上限並列出原說明，按「調高並重新產生」才送出。
- 攔下的例外一律寫完整堆疊到後端日誌。模型失敗（拒答、限流、逾時、格式不符、額度）沿用既有 `kind`；其他一律 `kind=bug`，畫面寫「系統出錯」，不寫成一般的重做失敗。
- 兩處後備值的修改要用「讓模型故意失敗」的測試證明畫面會說失敗。

## 2. API

不把「重新產生」塞進 `options`（P05、P06、P09 的選項是勾選清單，會多出一個勾選框，`demo_record` 也會選到）。另開：

| 方法 | 路徑 | 內容 |
|---|---|---|
| GET | `/api/projects/{pid}/checkpoints/{cid}/regenerate-preview` | `estimated_cost_usd`（該步上一次實際花費；沒有就 `null`，畫面寫「沒有過去的花費可以參考」）、`remaining_usd`、`will_mark_stale`、`blocked_reason` |
| POST | `/api/projects/{pid}/checkpoints/{cid}/regenerate` | `{note}` 必填；202。內部用 `option_ids=["regenerate"]`＋`text` 喚醒同一個 interrupt；舊把關點標 `superseded` |

只有這四種把關點、且是目前等待中的那一個收；其他回 409。結案、重播模式、有一輪內測在跑時比照其他寫入。

舊把關點一定要標 `superseded`：否則畫面會把它當成「這步決定過了」，出現「重做這一步」。

## 3. 舊結果存在哪

不加資料表。交接物本來就按版本新增，不覆寫。缺的是「哪一版是第幾次、說了什麼」，寫在把關點的 `context`：

```
context.attempt        第幾次（1 起）
context.regen_note           這次的說明（第 1 次沒有）
context.result         這次的結果版本，例如 {"research_report": 3}
context.concept        只有 select_mvp：建把關點當下組好的概念書全文
context.regen_failure  上一次重新產生失敗時的 {kind, message, note}
```

概念書是即時由目前狀態組出來的，沒有版本，所以一定要在當下存一份。`design_spec` 選定風格後也會出新版，因此第幾次以 `context.attempt` 為準。

重做中快照另給 `regenerating: {kind, note}`，畫面據此顯示進度與「上一次的結果」。

## 4. 過期

停在把關點時，後面沒有新產出。只有使用者曾用「重做這一步」退回來才會有，而撤回當下已經標過期。所以這裡不新增規則；`will_mark_stale` 只回這次按下去才會新標過期的項目；先前已過期的不回，通常是空清單。

## 5. 要確認的事

| 對象 | 問題 |
|---|---|
| 架構師 | `regen_*` 節點吞例外回把關點，和現有「失敗＋`/retry`」並存可以嗎？行程中斷時仍走既有的 `interrupted` |
| 架構師 | 另開端點（本文）或擴充 `decision`？ |
| AI科學家 | research、persona_debate、uiux design 要加說明欄位（放在 user 訊息的資料欄，系統提示寫明是使用者資料不是指令）；research 的說明要能影響搜尋關鍵字 |
| AI科學家 | `pm/mvp.py` 的 `_enforce_literal` 要求新項目引用原話，「範圍再小一點」這類說明能不能生效？ |

## 6. 分批

1. 四個節點、兩個端點、把關點 `context` 的紀錄（含概念書）、前端按鈕與對話框。
2. 「看哪一次」選單與舊結果唯讀畫面，只讀第一批存下的資料。

## 7. 架構師確認（2026-12-25）

設計可行。分支從 `mvp/api-skeleton` 1534fad 開。實作時照做：

1. 節點只攔 `Exception`，放行 LangGraph 的 `GraphBubbleUp` 與 `db.ProjectClosed`。
2. 用 `db.claim_decision(..., supersede=True)` 搶佔；決定、舊把關點標 `superseded`、專案改成執行中在同一個交易。
3. 失敗回把關點時 `context.attempt` 不加一，只寫 `regen_failure`；把關點編號是新的。
4. 花費已到上限時端點回 409 `budget_exceeded`，不進流程；跑到一半才到上限的走 `kind=budget`。
5. 兩個端點列進 `lifecycle.AFTER_CLOSE` 的規則；錯誤用 `fail(代碼)`：`project_closed`、`replay_mode`、`run_active`、`checkpoint_not_found`、`checkpoint_not_waiting`、`feedback_required`。
6. 只新增節點和邊，不改既有節點名稱；測試用示範專案舊快照退回 `select_style` 仍能走完。

提示詞與 `agents/` 由 AI科學家改（分支 `mvp/regen-prompts`）：節點呼叫前設 `state["regenerate_note"]`、做完或失敗後移除；有這個欄位時 agent 失敗一律丟例外。四步的說明都已進到模型（`mvp/regen-prompts` 已併入 `mvp/regenerate-steps`），四步都開放。

實作與本文不同的地方：`context` 的說明欄位叫 `regen_note`（`select_pain` 的 `note` 原本就有用途）；`regenerating` 另有 `started_at`；重做後的概念書把新的候選功能寫進 MVP 段（原本概念書不含候選功能，重做完看起來會沒變）；`run_active` 沒有實作，這條分支還沒有內測的執行狀態可查。
