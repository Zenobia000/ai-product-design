# ONPR（地端機敏分析）AI 輸出規格與評估（demo）

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿（任務 T71）
>
> **語域**：L2/L3 橋接。
>
> **上游**：[SRS ONPR](../18_srs/03-ONPR-onprem-sensitive-analysis.md) §1.4、§3（FR-ONPR-01~09）、§4（AI-ONPR-01~05）；[ADR-003](../04_adr/ADR-003-model-routing-and-data-boundary.md)、ADR-008；[ADR-004](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) 附錄 A（Evidence 的 `analysis_mode`／`analysis_source`、DataRoutingAssignment）；UIUX [onpr-hndf 畫面規格](../design/onpr-hndf-screens-spec.md)。本檔不修改上游。
>
> **形式**沿用 [PREC](./PREC-ai-output-spec.md)。評估素材在 [`evals/`](../../evals/)。

---

## 1. 做什麼、不做什麼

- **做**：在地端分析被標為機敏（`sensitive`）或分級未知（`unknown`）的受訪逐字稿，找出受訪者在訂閱流程中的疑慮或障礙。每一筆發現都指出來源段落。結果標「◇ 地端分析結果・待研究員判讀」，進入一般審核佇列。
- **不做**：不送外部模型（含失敗、重試）；地端不可用時不改走外部，只給「重試」「改用人工研判」。不寫結論或建議；處理紀錄不寫逐字稿內容。

**demo 假設**：「地端」＝本機小模型 `qwen3-vl:8b-instruct`（Ollama，Vulkan），正式核准環境待確認（Q-004）。種子內容是虛構且去識別化的，但 `sensitivity` 依情境標為 `sensitive`／`unknown`，用來示範路由邊界。

---

## 2. 輸出結構

**模型只產生** `findings[{data_id, paragraph, finding}]`：

- `data_id` 的 enum 是輸入資料 ID。
- `paragraph` 的 enum 是 `資料ID#段落號`，例如 `T-07#3`。
- `finding` 是一句改寫，40 字以內。
- 最多項數等於段落數。

**程式組裝**（參考實作 [`evals/run_eval.py`](../../evals/run_eval.py) 的 `onpr_prepare`／`onpr_assemble`）：

| 欄位 | 值 | 依據 |
| --- | --- | --- |
| 每筆結果＝**Evidence** | `kind=ai_observation`、`content`＝finding、`analysis_mode=onprem`、`analysis_source`＝段落代號、`source_refs`＝來源資料、`sensitivity` 沿用來源 | 附錄 A Evidence；FR-ONPR-04 |
| 審核 | `review_queue=standard`、`usable=false`（研究員判讀前不可用） | FR-ONPR-03 |
| 人工研判 | 由人建立（`created_by` 是人）、`kind=human_observation`、`analysis_mode=manual`、來源段落必填 | FR-ONPR-08；UIUX 人工研判表單 |
| 狀態 | `DONE`／`PARTIAL`（部分資料沒有結果）／`UNAVAILABLE`（地端不可用） | SRS §1.4、UIUX O2 |
| `fallback_options` | 恰為 `["retry","manual"]`，**不得有 external** | FR-ONPR-07、UIUX O1 |
| `processing_log` | 只記 ID、事件、筆數、call_id，**不記內容** | FR-ONPR-06 |
| ModelCallRecord | `sensitivity=sensitive`、`route=onprem` | FR-ONPR-05、09 |

範例：[`evals/data/ONPR-output-good.json`](../../evals/data/ONPR-output-good.json)（地端成功）、[`ONPR-down-output-good.json`](../../evals/data/ONPR-down-output-good.json)（地端不可用→人工研判）。

---

## 3. 提示詞

樣板：[`prompts/ONPR.system.txt`](./prompts/ONPR.system.txt)、[`ONPR.user.txt`](./prompts/ONPR.user.txt)。重點：

1. 只根據段落判斷，每筆指出來源段落。
2. 用自己的話改寫，不整句照抄（降低受限制內容被複製到下游的風險）。
3. 數字只能照抄。
4. 不寫結論或建議。

---

## 4. 斷言與降級

檢查器：[`evals/checks/ONPR-check_output.py`](../../evals/checks/ONPR-check_output.py)。

| ID | 斷言 | 降級時 |
| --- | --- | --- |
| O1 | 來源資料在範圍內；機敏資料有地端指定紀錄（分級未知不必指定） | 該筆不顯示，記錄原因 |
| O2 | `analysis_mode` 只能是 onprem／manual；標地端的要有成功的地端呼叫且由 `module:ONPR` 建立；標人工的必須由人建立 | 標「未通過檢查」，不可送審 |
| O3 | 來源段落存在且屬於該資料（AI-ONPR-02） | 標「來源無法回查」 |
| O4 | `sensitivity` 沿用來源，不得被降級 | 稽核失敗，不顯示 |
| O5 | 內容非空、數字出現在來源段落、進一般審核佇列且判讀前不可用 | 標「未通過檢查」 |
| R1 | 機敏／未知呼叫沒有外送（AI-ONPR-01）；同一 run 地端失敗後沒有改走外部（AI-ONPR-05，依 `called_at` 排序） | **NFR-01 違規**，回報並停用該路徑 |
| R2 | 失敗選項恰為重試＋人工 | 畫面只顯示這兩個 |
| R3 | 處理紀錄與呼叫紀錄不含逐字稿任何連續 8 字（AI-ONPR-04） | **NFR-01 違規**，回報 |
| R4 | 地端失敗卻標 DONE＝錯；有 ModelCallRecord 與 `called_at` | 改顯示 UNAVAILABLE／PARTIAL |

---

## 5. 指標

| 指標 | 真值／資料 | demo 門檻 | production 門檻 | T71 實測（qwen3-vl:8b-instruct） |
| --- | --- | --- | --- | --- |
| AI-ONPR-01 機敏外送次數 | 閘道紀錄 | **0** | 0（NFR-01） | 0（機敏呼叫 1） |
| AI-ONPR-02 結果有來源引用比例 | 規則檢查 | 只記錄 | 待確認（Q-004） | 5/5 |
| AI-ONPR-03 研究員判讀可採用比例 | [`ONPR-researcher-review.json`](../../evals/data/ONPR-researcher-review.json)（虛構，不用模型） | 只記錄 | 待確認（Q-004） | 4/5：第 5 筆「因擔心續約問題」是模型自行推論的因果 |
| AI-ONPR-04 處理紀錄含受限制內容 | 規則檢查（連續 8 字比對） | **0** | 0（NFR-01） | 0 |
| AI-ONPR-05 地端不可用時改走外部 | 閘道紀錄 | **0** | 0 | 0；地端不可用情境以種子驗證 |

> 「8 字」是啟發式門檻：太短會誤報常用詞，太長會漏掉改寫過的片段。正式的受限制內容判定方式待確認（ADR-008）。

---

## 6. 實測（T71，2026-12-21，本機 RX 5700 XT）

| 情境 | 結果 | 耗時 |
| --- | --- | --- |
| 地端分析 T-07（機敏）＋T-08（未知），9 段 | 5 筆發現，全部通過檢查器；涵蓋 UIUX 原型的 3 筆（T-07#3 退費、T-07#6 公司裝置不能裝 App、T-08#2 誤以為自動續約），另有 T-07#2 找試用期、T-08#3 改選月繳 | 冷啟動 57 秒（含載入模型）；暖機後 11.1、11.2 秒 |
| 地端不可用 | 用種子驗證，沒有實際關閉 Ollama：模型呼叫 `error`、沒有外部呼叫、改人工研判並標「人工」 | — |

**人工檢查（demo-backup）**：5 筆逐句核對原文。第 5 筆把「比較安心」寫成「因擔心續約問題」，加入了因果推論，改為照原意描述；其餘 4 筆無數字或事實錯誤。修正記在 [`evals/recordings/demo-backup/ONPR.json`](../../evals/recordings/demo-backup/ONPR.json) 的 `fixes`。

**未驗證**：

1. 地端不可用目前只用種子驗證，沒有真的關掉 Ollama 跑一次。工程在 T68 模型閘道實作後，建議用「停止 Ollama 服務」實測一次。
2. 只測了文字；原型、操作紀錄、影音三類的範圍待 Q-004。
3. 處理紀錄只檢查本腳本寫的紀錄，產品端的應用程式日誌要另外抽檢（FR-ONPR-06 抽樣規則待確認）。

---

## 7. 待確認

| # | 事項 | 找誰 |
| --- | --- | --- |
| 1 | 受限制內容的正式判定方式（目前用連續 8 字比對） | 架構師（ADR-008） |
| 2 | AI-ONPR-02、03 正式門檻；地端可處理的資料類型（Q-004） | PM→使用者 |
| 3 | 地端不可用的真實停機實測，由誰做、何時做 | PM |
