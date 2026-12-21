# PREC AI 輸出規格與種子資料檢查（demo）

> **版本:** v0.4 | **更新:** 2026-12-21 | **狀態:** 草稿（任務 T04；v0.3 依 ADR-004 附錄 A 對齊；v0.4 依稽核 T18 修正，任務 T25c）
>
> **語域**：L2/L3 橋接。給工程開發2 實作、給 PM 與架構師審閱。
>
> **上游**：[SRS PREC](../18_srs/02-PREC-ai-precheck.md) §1.4、§2.2、§3.4、§4；[ADR-004](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)（欄位命名）；[ADR-003](../04_adr/ADR-003-model-routing-and-data-boundary.md)、ADR-007（皆 Proposed）。本檔**不修改**上述文件；發現的缺口列在 §7。
>
> **範圍**：PREC-1 為主（候選問題清單），兼顧 PREC-3 的 `PARTIAL` 標示。

---

## 1. 這份規格解決什麼

PREC 的 AI 會產出「候選問題」。demo 最大的 AI 風險是**證據回查失真**：AI 寫出的觀察，引用了這次操作裡根本沒有的步驟，或把「被擋」講成「壞掉」。本規格要求：

1. AI 輸出一律是結構化 JSON，不是自由文字；
2. 每筆候選問題都要引用**本次操作紀錄**裡實際存在且成功執行的步驟（`trace_step_ids`；`evidence_ids` 只指真人證據，預檢階段必須為空，見 A7）；
3. 程式在顯示前逐筆檢查，不通過的**降級標示**，不刪除、也不默默照常顯示。

**證據的意思（PREC 範圍內）**：一筆候選問題的「證據」是本次預檢操作紀錄（trace）中的步驟 `step_id`，以及該步驟的截圖（截圖存放位置待確認，ADR-005／007）。這是「AI 看到了什麼」的證據，**不是問題成立的證據**；問題是否成立由真人在 TRIA 判定。

---

## 2. 輸出結構（schema）

欄位名稱以 [ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)（分支 `docs/adr-contract-and-privacy-fixes`，草案；T01 分支已凍結）為權威：PREC 的候選問題就是附錄 A 的 **Issue**，用量記在 **ModelCallRecord**。架構師已於 2026-12-21 對齊。

### 2.1 預檢輸入（Worker 提供給模型與檢查器）

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| `schema_version`、`project_id`、`run_id` | text／id | 契約版本、專案、這次預檢 |
| `prototype_version_ref` | ref（`{id, version}`） | 預檢所選的固定原型版本 |
| `test_plan_ref` | ref | 測試計畫版本 |
| `authorized_scope` | list<text> | 授權範圍（單位待確認，ADR-007） |
| `sensitivity` | enum{exportable, sensitive, unknown} | 資料標籤，預設 `unknown`；demo 種子為 `exportable` |
| `trace[]` | object[] | 操作紀錄：`step_id`、`location`、`action`、`result`（`ok`／`blocked_out_of_scope`／`timeout`／`error`）、`note`。trace 本身的物件定義不在本檔範圍 |

### 2.2 模型輸出

一次預檢的輸出包＝`status`、`incomplete_steps[]`、`issues[]`、`model_call_records[]`。

| 欄位 | 型別 | 必填 | 規則 |
| --- | --- | --- | --- |
| `status` | enum | 是 | `DONE`／`PARTIAL`／`ERROR`（SRS §2.2）；trace 有任一步非 `ok` 就不得為 `DONE` |
| `incomplete_steps[]` | `{step_id, reason}` | 是（可空） | 每個非 `ok` 步驟逐項列原因（「被擋」與「真的壞」分開，ADR-007） |

**Issue（每筆候選問題）**：共同信封（`id`、`version`、`schema_version`、`project_id`、`created_by`＝`module:PREC`、`created_at`、`sensitivity`、`review_flag`）加上：

| 欄位 | 型別 | 必填 | 規則 |
| --- | --- | --- | --- |
| `origin` | enum Origin | 是 | 固定 `ai_observation`；畫面的「AI 觀察」由此推導，不另存 |
| `title` | text | 是 | 一句話描述可能的問題 |
| `location` | text | 是 | 發生位置，非空 |
| `steps` | list<text> | 是 | 重現步驟（文字），非空 |
| `trace_step_ids` | list<id> | 是（≥1） | **AI 看到了什麼**：皆須為本次 trace 中 `result=ok` 的 `step_id` |
| `prototype_version_ref` | ref | 是 | 須等於預檢所選版本 |
| `run_id` | id | 是 | 等於本次預檢 |
| `evidence_ids` | list<ref<Evidence>> | — | **預檢階段必須為空**；只指真人證據，TRIA 判定時才連上 |
| `verdict` | enum | 是 | 預檢產出時為 `none` |

**ModelCallRecord（每次模型呼叫）**：`call_id`、`run_id`、`project_id`、`sensitivity`、`route`（`onprem`／`external`）、`tokens`、`latency_ms`、`cost`、`outcome`（`ok`／`error`／`blocked_budget`）、`called_at`（呼叫開始時間，必填）。demo 單一路由的假設記在這裡，不寫在 Issue（§5）。

範例：[`evals/data/prec-output-good.json`](../../evals/data/prec-output-good.json)。

---

## 3. 提示詞約束（給實作者）

提示詞全文由工程開發2 實作時撰寫，但必須包含以下約束（可逐條在輸出上驗證）：

1. 只能依據提供的 trace 與截圖判斷；`trace_step_ids` 只能填 trace 中出現且 `result=ok` 的 `step_id`。
2. 非 `ok` 的步驟改列在 `incomplete_steps`，不當作觀察依據。
3. `origin` 一律 `ai_observation`；`title` 不得使用「已證實」「確定是問題」等字眼。
4. `evidence_ids` 留空——模型沒有權限連結真人證據。
5. 只輸出符合 §2.2 的 JSON；沒有發現時輸出空的 `issues`（對應 FR-PREC-03 的空清單）。
6. 不要猜測用量與成本；ModelCallRecord 由 Worker 從模型閘道寫入，不由模型產生。

---

## 4. 自動斷言與降級行為

檢查器：[`evals/checks/check_prec_output.py`](../../evals/checks/check_prec_output.py)（只用 Python 標準函式庫）。工程可直接搬進測試，或在 Worker 寫入前呼叫同等邏輯。

### 4.1 Issue 層（逐筆）

| ID | 斷言 | 對應 |
| --- | --- | --- |
| A1 | §2.2 必填欄位都存在；`run_id` 等於本次預檢 | FR-PREC-04、05 |
| A2 | `origin` ＝ `ai_observation` | FR-PREC-05 |
| A3 | 位置、步驟、版本三欄非空 | FR-PREC-04、AI-PREC-03 |
| A4 | `prototype_version_ref` 等於預檢所選版本 | FR-PREC-04 |
| A5 | `trace_step_ids` 非空，且皆存在於本次 trace | 證據回查（本 demo 主風險） |
| A6 | `trace_step_ids` 不引用 `result≠ok` 的步驟 | FR-PREC-12、ADR-007 |
| A7 | `evidence_ids` 為空 | FR-PREC-13；AI 軌跡不得當真人證據 |

### 4.2 預檢層

| ID | 斷言 | 對應 |
| --- | --- | --- |
| R1 | trace 有非 `ok` 步驟時，`status` 不得為 `DONE` | FR-PREC-12 |
| R2 | 每個非 `ok` 步驟都列在 `incomplete_steps` 並附原因 | FR-PREC-12 |
| R3 | 本次預檢至少一筆 ModelCallRecord，欄位齊全（含 `called_at`）且 `route` 為合法值 | AI-PREC-05 |

### 4.3 降級行為（失敗時畫面怎麼做）

- 任一 A 斷言失敗的 Issue：畫面顯示「AI 觀察（證據未通過檢查）」，與一般 AI 觀察**視覺上可區分**，並顯示失敗原因；**不刪除、不隱藏**。降級標示是檢查器的衍生結果，記在檢查紀錄，**不寫回 Issue**（附錄 A 不含此欄）。
- 降級的候選**不預設勾選**進真人測試安排——使用者已決定（2026-12-21），SRS 列為 **FR-PREC-14**。
- `origin` 非 `ai_observation` 時，不得把模型給的值（例如 `verified`）顯示到畫面。
- R1 失敗：畫面以 `PARTIAL` 顯示，不採信模型自報的 `DONE`（狀態以 trace 判定為準）。
- R2 失敗：由檢查器依 trace 補列缺漏的未完成步驟與原因。
- 檢查器結束碼：`0` 全通過、`1` 有失敗（已降級）、`2` 輸入格式錯誤（整份輸出視同 `ERROR`，顯示失敗原因、提供重試與繼續人工測試）。

> 降級的畫面文案與樣式交給 UIUX；以上只定義行為。

---

## 5. Demo 單一路由假設

使用者已決定（經 PM 轉達，2026-12-21）：

- demo **只使用去識別化種子資料**（本檔 `seed/` 全為虛構：網域用 `example.test`、受測者以 P1~P3 代號，無個資）。
- demo **只走一條模型路徑**，記在 ModelCallRecord 的 `route`；依附錄 A，demo 的 `onprem`＝本機小模型，屬**假設**。實際使用哪個模型由工程開發2 依模型閘道設定填寫，本檔不指定。
- 地端路徑在畫面與說明一律標「**假設**」。ADR-003、ADR-008 維持 Proposed；Q-004（地端 GPU、資料所在地、地端失敗能否改走外部）仍待確認。
- 因此 demo 的 AI-PREC-05 只能證明「有記錄欄位」，**不代表**正式環境的路由與成本。

---

## 6. 指標的評估方式與門檻

**兩種門檻分開標**：「demo 門檻」＝本輪用種子資料展示時要達到的；「production 門檻」＝正式驗收，沒有來源的一律「待確認」。

| 指標 | 評估資料（真值來源） | 評估方式 | demo 門檻 | production 門檻 |
| --- | --- | --- | --- | --- |
| **AI-PREC-01** 真人確認率 | [`evals/data/prec-human-observations.json`](../../evals/data/prec-human-observations.json)：研究員**先記錄**的真人觀察（虛構）。專家問卷回覆（`survey_response`）也算真人證據（使用者決定 a，2026-12-21），程式期種子可加入；公開社群貼文不算 | 真人支持數 ÷ 足以判定數；同時報樣本量與路徑；分母 0 標「不適用」 | 能算出並顯示數值與樣本量即可（種子資料下為 1/2，n=2）；**不設通過值** | 待確認（Q-002）；PRD §2.1 的 ≥70% 僅為參考值 |
| **AI-PREC-02** 判定覆蓋率 | 同上 | 足以判定數 ÷ 去重後全部候選數 | 能算出並顯示即可（種子：2/3）；不設通過值 | 待確認（Q-002） |
| **AI-PREC-03** 欄位完整率 | 模型輸出本身（規則檢查，非真值比對） | A1、A3 皆通過的 Issue 數 ÷ 全部候選數 | **100%**（好的種子輸出必須 3/3；壞的種子輸出必須被抓到 2/3） | 100%（SRS 本檔推導，非 PRD 明訂） |
| **AI-PREC-04** 完成情形 | trace 的 `result` | `DONE`／`PARTIAL`／`ERROR` 分別計數；狀態以 trace 判定，不採模型自報（R1） | 種子輸入必須呈現 `PARTIAL`，且兩個未完成步驟各有原因 | 只記錄，待確認（Q-004） |
| **AI-PREC-05** 路徑與成本 | 模型閘道紀錄 | 每次預檢記錄路徑、用量、耗時、成本；取不到填 `null` | 每次預檢至少一筆 ModelCallRecord，欄位齊全（R3）；種子的數字是示意值 | 只記錄，待確認（Q-004、Q-005） |

> 種子資料下的 50%、67% 是**種子的設計結果**，用來展示算法，不是模型品質的量測，不得引用為成效。

### 6.1 實際跑過的驗證（2026-12-21，欄位對齊後重跑）

```
python evals/checks/check_prec_output.py evals/data/prec-run-input.json evals/data/prec-output-good.json evals/data/prec-human-observations.json
→ 3 筆通過；AI-PREC-03 3/3；01＝1/2；02＝2/3；04＝PARTIAL；exit 0

python evals/checks/check_prec_output.py evals/data/prec-run-input.json evals/data/prec-output-bad.json
→ cand-101（A5 引用不存在 step-99）、cand-102（A2 origin=verified、A3 空位置）、cand-103（A4 版本不符）、cand-104（A7 預檢就填 evidence_ids）皆降級；R1、R2、R3（route=cloud）失敗；AI-PREC-03 3/4；exit 1
```

Windows 主控台若出現亂碼，先設 `PYTHONIOENCODING=utf-8`。

**未驗證**：尚未接上真實模型輸出（目前兩份輸出皆為手寫種子）；截圖證據的存在性未檢查（存放位置待確認）。

---

## 7. 待確認／需回報 PM

| # | 事項 | 影響 | 找誰 |
| --- | --- | --- | --- |
| 1 | ~~欄位名稱與 ADR-004 對齊~~：**已完成**（架構師，ce49899→17b1dc3）。附錄 A 仍是草案，改名時需同步本檔、種子與檢查器 | — | 架構師 |
| 2 | PREC 的 AI 軌跡與真人證據已用 `trace_step_ids`／`evidence_ids` 分開；SRS 文字是否補正，PM 之後統一排 | — | PM |
| 3 | ~~降級候選不預設勾選~~：**已決定**，SRS FR-PREC-14 | — | — |
| 4 | ~~`sensitivity` 值~~：**已定** exportable／sensitive／unknown，種子已改 | — | — |
| 5 | ~~`hypothesis`~~：架構師不收（無 FR 依據），**已刪除** | — | — |
| 6 | 截圖的存放位置與檢查方式待確認（ADR-005／007） | A5 目前只檢查 `step_id`，沒有檢查截圖 | 架構師 |
| 7 | AI-PREC-01／02 的正式門檻（Q-002）、路由與成本（Q-004、Q-005） | production 門檻仍為空 | PM→使用者 |
