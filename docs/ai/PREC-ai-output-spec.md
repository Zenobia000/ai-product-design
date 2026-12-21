# PREC AI 輸出規格與種子資料檢查（demo）

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿（任務 T04）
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
2. 每筆候選問題都要引用**本次操作紀錄**裡實際存在且成功執行的步驟（`evidence_ids`）；
3. 程式在顯示前逐筆檢查，不通過的**降級標示**，不刪除、也不默默照常顯示。

**證據的意思（PREC 範圍內）**：一筆候選問題的「證據」是本次預檢操作紀錄（trace）中的步驟 `step_id`，以及該步驟的截圖（截圖存放位置待確認，ADR-005／007）。這是「AI 看到了什麼」的證據，**不是問題成立的證據**；問題是否成立由真人在 TRIA 判定。

---

## 2. 輸出結構（schema）

欄位命名沿用 ADR-004 的 `schema_version`、`project_id`、`*_id`、`evidence_ids` 慣例。**欄位清單是草案，須與架構師 T01（ADR-004 欄位清單）對齊**，見 §7 #1。

### 2.1 預檢輸入（Worker 提供給模型與檢查器）

| 欄位 | 型別 | 說明 |
| --- | --- | --- |
| `schema_version` | string | 草案 `0.1-draft` |
| `project_id`、`run_id` | string | 專案、這次預檢 |
| `prototype_version_id` | string | 啟動時所選的固定原型版本 |
| `test_plan_version_id` | string | 測試計畫版本 |
| `authorized_scope` | string[] | 授權範圍（單位待確認，ADR-007） |
| `data_classification` | string | demo 固定為 `deidentified_seed` |
| `trace[]` | object[] | 操作紀錄：`step_id`、`location`、`action`、`result`（`ok`／`blocked_out_of_scope`／`timeout`／`error`）、`note` |

### 2.2 模型輸出（候選問題清單）

| 欄位 | 型別 | 必填 | 規則 |
| --- | --- | --- | --- |
| `schema_version`、`run_id` | string | 是 | 與輸入一致 |
| `status` | enum | 是 | `DONE`／`PARTIAL`／`ERROR`（SRS §2.2）；trace 有任一步非 `ok` 就不得為 `DONE` |
| `incomplete_steps[]` | `{step_id, reason}` | 是（可空） | 每個非 `ok` 步驟逐項列原因（「被擋」與「真的壞」分開，ADR-007） |
| `model_route` | object | 是 | `path`、`assumption`（demo 必為 `true`）、`tokens`、`latency_ms`、`cost`（取不到填 `null`，不編數字） |
| `candidates[].candidate_id` | string | 是 | 原始識別碼；計數以此為單位（SRS §4） |
| `candidates[].source_label` | string | 是 | 固定「AI 觀察」；禁止「已證實」類字樣 |
| `candidates[].location` | string | 是 | 發生位置，非空 |
| `candidates[].steps` | string[] | 是 | 重現步驟，皆須為本次 trace 的 `step_id` |
| `candidates[].prototype_version_id` | string | 是 | 須等於輸入的 `prototype_version_id` |
| `candidates[].evidence_ids` | string[] | 是 | 至少 1 個；皆須為本次 trace 中 `result=ok` 的 `step_id` |
| `candidates[].summary` | string | 是 | 一句話描述可能的問題 |
| `candidates[].hypothesis` | string | 否 | 給真人測試的待驗假設 |
| `candidates[].display_label` | string | — | **由檢查器寫入**，模型不填；見 §4 |

範例：[`seed/prec-output-good.json`](./seed/prec-output-good.json)。

---

## 3. 提示詞約束（給實作者）

提示詞全文由工程開發2 實作時撰寫，但必須包含以下約束（可逐條在輸出上驗證）：

1. 只能依據提供的 trace 與截圖判斷；`evidence_ids`、`steps` 只能填 trace 中出現的 `step_id`。
2. 不能引用 `result` 不是 `ok` 的步驟當證據；這些步驟改列在 `incomplete_steps`。
3. 每筆候選問題標「AI 觀察」；不得使用「已證實」「確定是問題」等字眼。
4. 只輸出符合 §2.2 的 JSON；沒有發現時輸出空的 `candidates`（對應 FR-PREC-03 的空清單）。
5. 不要猜測用量與成本，這些欄位由 Worker 從模型閘道寫入。

---

## 4. 自動斷言與降級行為

檢查器：[`checks/check_prec_output.py`](./checks/check_prec_output.py)（只用 Python 標準函式庫）。工程可直接搬進測試，或在 Worker 寫入前呼叫同等邏輯。

### 4.1 候選問題層（逐筆）

| ID | 斷言 | 對應 |
| --- | --- | --- |
| A1 | §2.2 必填欄位都存在 | FR-PREC-04、05 |
| A2 | `source_label` ＝「AI 觀察」 | FR-PREC-05 |
| A3 | 位置、步驟、版本三欄非空 | FR-PREC-04、AI-PREC-03 |
| A4 | `prototype_version_id` 等於啟動時所選版本 | FR-PREC-04 |
| A5 | `evidence_ids` 非空，且 `evidence_ids`、`steps` 皆存在於本次 trace | 證據回查（本 demo 主風險） |
| A6 | `evidence_ids` 不引用 `result≠ok` 的步驟 | FR-PREC-12、ADR-007 |

### 4.2 預檢層

| ID | 斷言 | 對應 |
| --- | --- | --- |
| R1 | trace 有非 `ok` 步驟時，`status` 不得為 `DONE` | FR-PREC-12 |
| R2 | 每個非 `ok` 步驟都列在 `incomplete_steps` 並附原因 | FR-PREC-12 |
| R3 | `model_route.assumption` 為 `true` | §5 demo 假設須可見 |

### 4.3 降級行為（失敗時畫面怎麼做）

- 任一 A 斷言失敗的候選：`display_label` 設為「AI 觀察（證據未通過檢查）」，畫面上與一般 AI 觀察**視覺上可區分**，並顯示失敗原因；**不刪除、不隱藏**，研究員可自行決定是否納入。
- 降級的候選**不得**被列入真人測試安排的預設勾選（呼應 FR-PREC-13 人工把關）。
- 不得把禁止的標籤（例如「已證實問題」）顯示到畫面上；一律以「AI 觀察（證據未通過檢查）」取代。
- R1 失敗：畫面以 `PARTIAL` 顯示，不採信模型自報的 `DONE`（狀態以 trace 判定為準）。
- R2 失敗：由檢查器依 trace 自動補列缺漏的未完成步驟與原因。
- 檢查器結束碼：`0` 全通過、`1` 有失敗（已降級）、`2` 輸入格式錯誤（整份輸出視同 `ERROR`，顯示失敗原因、提供重試與繼續人工測試）。

> 降級的畫面文案與樣式交給 UIUX；以上只定義行為。

---

## 5. Demo 單一路由假設

使用者已決定（經 PM 轉達，2026-12-21）：

- demo **只使用去識別化種子資料**（本檔 `seed/` 全為虛構：網域用 `example.test`、受測者以 P1~P3 代號，無個資）。
- demo **只走一條模型路徑**；`model_route.path` 記為 `assumed_single_route`，`assumption: true`。實際使用哪個模型由工程開發2 依模型閘道設定填寫，本檔不指定。
- 地端路徑在畫面與說明一律標「**假設**」。ADR-003、ADR-008 維持 Proposed；Q-004（地端 GPU、資料所在地、地端失敗能否改走外部）仍待確認。
- 因此 demo 的 AI-PREC-05 只能證明「有記錄欄位」，**不代表**正式環境的路由與成本。

---

## 6. 指標的評估方式與門檻

**兩種門檻分開標**：「demo 門檻」＝本輪用種子資料展示時要達到的；「production 門檻」＝正式驗收，沒有來源的一律「待確認」。

| 指標 | 評估資料（真值來源） | 評估方式 | demo 門檻 | production 門檻 |
| --- | --- | --- | --- | --- |
| **AI-PREC-01** 真人確認率 | [`seed/prec-human-observations.json`](./seed/prec-human-observations.json)：研究員**先記錄**的真人觀察（虛構） | 真人支持數 ÷ 足以判定數；同時報樣本量與路徑；分母 0 標「不適用」 | 能算出並顯示數值與樣本量即可（種子資料下為 1/2，n=2）；**不設通過值** | 待確認（Q-002）；PRD §2.1 的 ≥70% 僅為參考值 |
| **AI-PREC-02** 判定覆蓋率 | 同上 | 足以判定數 ÷ 去重後全部候選數 | 能算出並顯示即可（種子：2/3）；不設通過值 | 待確認（Q-002） |
| **AI-PREC-03** 欄位完整率 | 模型輸出本身（規則檢查，非真值比對） | 斷言 A1＋A3 通過數 ÷ 全部候選數 | **100%**（好的種子輸出必須 3/3；壞的種子輸出必須被抓到 2/3） | 100%（SRS 本檔推導，非 PRD 明訂） |
| **AI-PREC-04** 完成情形 | trace 的 `result` | `DONE`／`PARTIAL`／`ERROR` 分別計數；狀態以 trace 判定，不採模型自報（R1） | 種子輸入必須呈現 `PARTIAL`，且兩個未完成步驟各有原因 | 只記錄，待確認（Q-004） |
| **AI-PREC-05** 路徑與成本 | 模型閘道紀錄 | 每次預檢記錄路徑、用量、耗時、成本；取不到填 `null` | 欄位存在且 `assumption=true` | 只記錄，待確認（Q-004、Q-005） |

> 種子資料下的 50%、67% 是**種子的設計結果**，用來展示算法，不是模型品質的量測，不得引用為成效。

### 6.1 實際跑過的驗證（2026-12-21）

```
python docs/ai/checks/check_prec_output.py docs/ai/seed/prec-run-input.json docs/ai/seed/prec-output-good.json docs/ai/seed/prec-human-observations.json
→ 3 筆通過；AI-PREC-03 3/3；01＝1/2；02＝2/3；04＝PARTIAL；exit 0

python docs/ai/checks/check_prec_output.py docs/ai/seed/prec-run-input.json docs/ai/seed/prec-output-bad.json
→ cand-101（A5 引用不存在 step-99）、cand-102（A2 禁用標籤、A3 空位置）、cand-103（A4 版本不符）皆降級；R1、R2 失敗；AI-PREC-03 2/3；exit 1
```

Windows 主控台若出現亂碼，先設 `PYTHONIOENCODING=utf-8`。

**未驗證**：尚未接上真實模型輸出（目前兩份輸出皆為手寫種子）；截圖證據的存在性未檢查（存放位置待確認）。

---

## 7. 待確認／需回報 PM

| # | 事項 | 影響 | 找誰 |
| --- | --- | --- | --- |
| 1 | §2 欄位名稱（`candidate_id`、`evidence_ids`、`steps`、`source_label`、`display_label`）須與架構師 T01 的 ADR-004 欄位清單對齊 | 改名只需同步本檔、種子與檢查器 | 架構師 |
| 2 | PREC 的「證據」是 trace 步驟（AI 看到的），跟 TRIA 的真人證據 `Evidence` 是不同物件；SRS／ADR-004 目前沒寫清楚兩者的區分 | 若混用，AI 觀察可能被誤當真人證據（違反 FR-PREC-13） | 架構師→PM（若要改 SRS） |
| 3 | 降級候選「不預設勾選」是本檔提出的行為，SRS FR-PREC-13 沒有明寫 | 需要的話補進 SRS | PM |
| 4 | 截圖的存放位置與檢查方式待確認（ADR-005／007） | A5 目前只檢查 `step_id`，沒有檢查截圖 | 架構師 |
| 5 | AI-PREC-01／02 的正式門檻（Q-002）、路由與成本（Q-004、Q-005） | production 門檻仍為空 | PM→使用者 |
