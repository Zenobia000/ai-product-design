# ONPR（地端機敏分析）AI 輸出規格與評估（demo）

> **版本:** v0.2 | **更新:** 2026-12-21 | **狀態:** 草稿（T71 建立；**T84 依 ADR-008（T78）與 ADR-004 A.11（T81）同步**）
>
> **程式期同步 evals（待辦）**：本版只改規格。`evals/checks/ONPR-check_output.py`、`evals/run_eval.py` 的 `onpr_*`、`evals/data/ONPR-*` 仍是 v0.1 的寫法：`source_refs`、`review_queue`、連續 8 字、一次呼叫分析全部資料、靠呼叫紀錄判斷不可用。要等使用者說「開始開發程式碼」後，依本版同步；差異清單見 §8。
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

**呼叫粒度**：**每份資料一次模型呼叫**（ADR-004 A.11，ONPR D6），讓「部分資料失敗＝PARTIAL」（FR-ONPR-11）可驗；耗時隨資料數線性增加。

**段落**：demo 不另存段落結構。資料的 `content` **以換行切分，第 1 行＝第 1 段**；資料名稱取首行前 20 字，只供顯示、不存（A.11）。

**模型只產生** `findings[{paragraph, finding}]`（一次呼叫只看一份資料，所以不需要 `data_id`）：

- `paragraph` 的 enum 是該份資料的 `資料ID#段落號`，例如 `T-07#3`。
- `finding` 是一句改寫，40 字以內。
- 最多項數等於該份資料的段落數。

**程式組裝**（參考實作 [`evals/run_eval.py`](../../evals/run_eval.py) 的 `onpr_prepare`／`onpr_assemble`）：

| 欄位 | 值 | 依據 |
| --- | --- | --- |
| 每筆結果＝**Evidence** | `kind=ai_observation`、`content`＝finding、`sensitivity` 沿用來源。**系統欄位**（只由 ONPR 經 `computed` 寫入，API 不得帶入）：`analysis_mode=onprem`、`analysis_source`＝段落代號（人看得懂的定位文字）、`derived_from`＝被分析的逐字稿版本（list<ref<Evidence>>，至少一筆） | ADR-004 A.11 第 5 點；FR-ONPR-04 |
| 審核 | 審核佇列＝TRIA 證據清單（`kind=ai_observation` 可篩選），不另設佇列欄位。AI 結果 `usable=false`，**永遠不被改寫**（`usable` 是系統欄位） | A.11 第 5 點（D3）；FR-ONPR-03 |
| 人工研判 | 由人建立（`created_by`＝研究員）、`kind=human_observation`、`analysis_mode=manual`、來源段落必填。**研究員「判讀可採用」AI 結果＝以自己名義登錄一筆人工研判**，`derived_from` 同時指向原逐字稿與該 AI 結果。同一來源版本、同一段落、同一研究員只能一筆，重複送出時回傳既有那筆 | A.11 第 5 點；FR-ONPR-08 |
| 狀態 | `DONE`／`PARTIAL`（部分資料的呼叫失敗或沒有結果）／`UNAVAILABLE`。**UNAVAILABLE 由 `Run.error_code=local_model_unavailable` 判斷**，不再掃描模型呼叫紀錄；`error_reason` 只給人看 | A.11（Run.error_code）；SRS §1.4、UIUX O2 |
| `fallback_options` | 恰為 `["retry","manual"]`，**不得有 external** | FR-ONPR-07、UIUX O1 |
| `processing_log` | 只記 ID、事件、筆數、call_id，**不記內容**（ADR-008：紀錄類只允許 ID、Ref、列舉、錯誤碼、欄位名、數量、耗時、token、成本、網域） | FR-ONPR-06；ADR-008 |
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
| O3 | 來源段落存在且屬於該資料（AI-ONPR-02）；`derived_from` 至少一筆、指向該逐字稿的版本 | 標「來源無法回查」 |
| O4 | `sensitivity` 沿用來源，不得被降級 | 稽核失敗，不顯示 |
| O5 | 內容非空、數字出現在來源段落；AI 結果 `usable=false` | 標「未通過檢查」 |
| R1 | 機敏／未知呼叫沒有外送（AI-ONPR-01）；同一 run 地端失敗後沒有改走外部（AI-ONPR-05，依 `called_at` 排序） | **NFR-01 違規**，回報並停用該路徑 |
| R2 | 失敗選項恰為重試＋人工 | 畫面只顯示這兩個 |
| R3 | 處理紀錄與呼叫紀錄不含逐字稿任何**連續 6 字**，也不含個資格式（電子郵件、台灣手機、身分證）（AI-ONPR-04；ADR-008）。分析結果（Evidence）本身是資料物件，**不套用**此比對 | **NFR-01 違規**，回報 |
| R4 | `Run.error_code=local_model_unavailable` 時狀態必須是 UNAVAILABLE；部分資料失敗必須是 PARTIAL，不得標 DONE；有 ModelCallRecord 與 `called_at` | 改顯示 UNAVAILABLE／PARTIAL |

---

## 5. 指標

| 指標 | 真值／資料 | demo 門檻 | production 門檻 | T71 實測（qwen3-vl:8b-instruct） |
| --- | --- | --- | --- | --- |
| AI-ONPR-01 機敏外送次數 | 閘道紀錄 | **0** | 0（NFR-01） | 0（機敏呼叫 1） |
| AI-ONPR-02 結果有來源引用比例 | 規則檢查 | 只記錄 | 待確認（Q-004） | 5/5 |
| AI-ONPR-03 研究員判讀可採用比例 | 產品內：被研究員以人工研判採用（某筆 `manual` 的 `derived_from` 指向它）的 AI 結果數 ÷ 已判讀的 AI 結果數。demo 評估：[`ONPR-researcher-review.json`](../../evals/data/ONPR-researcher-review.json)（虛構，不用模型） | 只記錄 | 待確認（Q-004） | 4/5：第 5 筆「因擔心續約問題」是模型自行推論的因果 |
| AI-ONPR-04 處理紀錄含受限制內容 | 規則檢查（連續 6 字＋個資正規式，ADR-008） | **0** | 0（NFR-01） | 0 |
| AI-ONPR-05 地端不可用時改走外部 | 閘道紀錄 | **0** | 0 | 0；地端不可用情境以種子驗證 |

> **比對字數改為 6 字**（ADR-008 採納 T77 實測）：跟無關文件比對的誤報，6 字和 8 字都是 0；但模型改寫過的內容，8 字抓到 0／5、6 字抓到 1／5。紀錄類本來就不應有任何內容，所以偵測偏向抓得到。樣本只有 9 段，正式值待真實資料。主要手段仍是「結構上不放」，比對只是稽核；驗收與 CI 判失敗，執行期不比對。共用實作放 `evals/checks/_restricted.py`（程式期）。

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
| 1 | ~~受限制內容判定~~：**已定**（ADR-008，T78）：結構上不放＋連續 6 字＋個資正規式 | — |
| 2 | AI-ONPR-02、03 正式門檻；地端可處理的資料類型（Q-004） | PM→使用者 |
| 3 | 地端不可用的真實停機實測，由誰做、何時做 | PM |

---

## 8. 程式期同步 evals 的差異清單（T84 記錄，現在不改程式）

| 項目 | 現在的 evals（v0.1） | 依本版要改成 |
| --- | --- | --- |
| 來源欄位 | `source_refs` | `derived_from`（list<ref<Evidence>>） |
| 審核欄位 | `review_queue=standard` | 移除；只檢查 `usable=false` |
| 呼叫粒度 | 一次呼叫分析全部資料，`findings` 含 `data_id` | 每份資料一次呼叫，`findings` 不含 `data_id`；ModelCallRecord 每份一筆 |
| 段落 | 種子 `paragraphs[{no,text}]` | 種子改成 `content` 以換行分段 |
| 不可用判斷 | 掃描 ModelCallRecord 的 `error` | 讀 `Run.error_code=local_model_unavailable` |
| R3 比對 | 連續 8 字 | 連續 6 字＋個資正規式，改用共用模組 `evals/checks/_restricted.py` |
| 人工研判採用 AI 結果 | 種子未涵蓋 | 新增種子：`derived_from` 同時指向逐字稿與 AI 結果；同一來源、段落、研究員重複送出只有一筆 |
| 錄製檔 | `qwen3-vl-8b-instruct-onpr`、`demo-backup/ONPR.json` 為一次呼叫的格式 | 改成每份資料一次呼叫後，重新錄製並重新人工核對 |

