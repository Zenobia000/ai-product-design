# CMPR v1／v2 比較與採用決策端點草案（CMPR-1）

> **版本:** v0.1 草稿 | **任務:** T49 | **語域:** L3（工程）
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) A.5 的 `Comparison` 與 `Decision`（adoption）。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)。版本寫入、判重鍵（§3.0）、決策紀錄與舊版核可阻擋（`record_decision`）、錯誤格式引用它，本檔不重寫。
> * 需求：[04-CMPR SRS](../18_srs/04-CMPR-v1-v2-comparison-decision.md)、[feature 05](../03_bdd/features/05-v1-v2-comparison-decision.feature)、[UIUX 畫面規格](../design/cmpr-dlvr-screens-spec.md)。格式比照 [REDS-api-draft](./REDS-api-draft.md)。
>
> **狀態**：欄位與規則依 ADR-004 與 CORE 草案；路徑與狀態碼是 CMPR 的提議。程式在 `backend/src/insightdock/modules/cmpr/`。
>
> **範圍**：CMPR-1（FR-CMPR-01~05、11）。「無法判定」的判定規則與「無法判定不能記錄決策」（FR-CMPR-06、07、12）是 PM 給 T49 的已決規則，一併實作。補測（CMPR-3）、暫緩時的決策報告與新問題（CMPR-4）只列待決（§5）。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| A1 | **demo 不分角色**：同專案成員都能建立對照與記錄決策；他案帳號一律 404。「PM 記錄決策」在 demo 是「由某位成員按下」，不檢查角色 | 已決（使用者，2026-12-21） |
| A2 | 兩輪的結果數字（有效樣本、完成數、有效嘗試數）由研究員填；判定結果、差值、事前標準的引用由系統算，不接受輸入 | 設計決定（ADR-004 A.5 的 `delta`、`result` 是系統欄位） |
| A3 | **事前標準＝兩輪開測時固定的計畫版本**（`Round.test_plan_ref`）。判定用初測輪固定的版本（`threshold_ref`）；開測後改計畫是新版本，不影響已固定的輪次。這就是「門檻在測試前定好，事後不能改」的做法 | 已決（PM） |
| A4 | **複測輪使用的原型版本必須是 PM 核可、且仍是最新版的改版方案的新版原型**（REDS 的 `retest_ready`）；否則回 409 `retest_version_not_approved`，不建立對照 | 設計決定，關閉 REDS 草案 D8 |
| A5 | 判定三態：達標／未達標／無法判定。無法判定的原因可同時有多個，一次列出：事前標準缺漏、樣本不足、測試條件不可比 | 已決（PRD US-005、PM） |
| A6 | **事前標準缺漏**（輪次沒有固定的計畫版本，或該版本七欄未填齊）判無法判定、不顯示達標、不能記錄決策 | 已決（PM 暫定 2026-12-21，使用者可推翻） |
| A7 | 1→100 的決策詞只有 `adopt`／`adjust`／`defer`／`end`；「不採用」一律記為 `defer`（暫緩） | 已決（使用者，2026-12-21） |
| A8 | 達標不等於採用：判定後、決策前狀態是「判定完成，決策未記錄」（`decision_status=pending`），採用一定由人記錄 | 已決（FR-CMPR-11） |
| A9 | 哪個判定結果可記錄哪些決策：無法判定→全部擋下；未達標→不能採用，可調整、暫緩、結束；達標→四種都可以 | 暫定，見 D4 |
| A10 | 建立 v1（對照）與決策一律必須帶 `Idempotency-Key`，沒帶回 422（core 統一檢查） | 已決（PM） |
| A11 | **達標門檻（使用者 2026-12-21 決定，Q-002）**：複測輪的任務完成比例（完成數 ÷ 有效嘗試數）**嚴格大於 70%** 才算達標，剛好 70% 不算。差值（複測完成數 − 初測完成數）照算、照顯示，當**參考資訊**，不參與判定。用分數比較，不用浮點數。每輪最少 5 位有效樣本是 PM 假設，標「待確認」。全部集中在 `modules/cmpr/rules.py`（`REQUIRED_RATE`、`MIN_VALID_SAMPLES`、`COMPARABLE_FIELDS`），之後換只改那裡 | 達標門檻已決；最小樣本數與可比欄位待確認 |

路徑前綴：`/api/v1/projects/{project_id}/comparisons`。CMPR 端點在架構 §4.4 目前不存在，屬缺口。

**型別化模型（OpenAPI）**：請求 `ComparisonInput`（含 `RoundResultInput`）、`AdoptionInput`，都 `extra=forbid`；回應 `ComparisonOut`（對照本體加推算的 `decision`、`decision_status`）、`ComparisonList`、`DecisionInfo`。新建回 201，重複送出命中回 200。請求格式錯在進 service 前擋下，回統一錯誤格式，`param` 是欄位名。

---

## 2. 物件形狀

### 2.1 Comparison（儲存的欄位，ADR-004 A.5）

共同信封見 [CORE §1.1](./CORE-interface-draft.md)。

| 欄位 | 業務意義 | 型別 | 來源 | 對應 FR |
| --- | --- | --- | --- | --- |
| `baseline_round_ref`、`retest_round_ref` | 初測輪（v1）、複測輪（v2） | ref&lt;Round&gt; | 使用者填 | FR-CMPR-01 |
| `rounds[]` | 每輪結果：`round_ref`、`valid_samples`、`completed`、`valid_attempts`；完成數不得大於有效嘗試數；剛好兩筆（初測、複測各一） | list&lt;RoundResult&gt; | 使用者填 | FR-CMPR-01、02 |
| `observation` | 觀察 | text，可空 | 使用者填 | FR-CMPR-03 |
| `delta` | 差值＝複測完成數 − 初測完成數；**參考值**，不參與判定 | int | **系統算** | FR-CMPR-03 |
| `retest_rate` | 複測完成比例＝複測輪完成數 ÷ 有效嘗試數（0～1）；只供顯示與紀錄，判定不比這個浮點數；有效嘗試數為 0 時為 `null` | number \| null | **系統算** | FR-CMPR-03、04 |
| `threshold_ref` | 判定用的事前標準：初測輪開測時固定的計畫版本 | ref&lt;TestPlan&gt;；事前標準缺漏時為空 | **系統帶入** | FR-CMPR-04 |
| `result` | 達標／未達標／無法判定 | enum{`met`, `not_met`, `undeterminable`} | **系統算** | FR-CMPR-04 |
| `result_reasons` | 未達標或無法判定的原因（人讀的中文，含數字） | list&lt;text&gt;；`result≠met` 時至少一項 | **系統算** | FR-CORE-16 |

`delta`、`retest_rate`、`result`、`result_reasons` 是系統欄位，只能經 `computed=` 寫入（core 強制，ADR-004 A.1；一般欄位含這些鍵回 422）。

契約另擋：已判定（達標或未達標）必須有 `threshold_ref`；初測輪與複測輪不得是同一輪；同一輪不得重複列入 `rounds`。

**與 ADR-004 A.5 的差異**：
* `decision_ref` **不儲存**（D1）。
* `threshold_ref` 在 ADR 是必填，缺漏時無處可指，改成「已判定時必填」（D2）。
* `rounds[]` 每筆多一個 `round_ref` 當識別（ADR 沒寫）。

### 2.2 讀取時推算的欄位（`ComparisonOut`）

| 欄位 | 規則 | 對應 FR |
| --- | --- | --- |
| `decision` | 取**該版本**最新一筆 `decision_type=adoption` 且 `target_ref` 等於該版本的決策：`decision_ref`、`outcome`、`decided_by`、`decided_at`、`target_ref`、`reason`；沒有為 `null` | FR-CMPR-05 |
| `decision_status` | `blocked`（無法判定，不能記錄決策）／`pending`（判定完成，決策未記錄）／`decided`（已記錄決策） | FR-CMPR-11、12 |

---

## 3. 端點（CMPR-1）

### 3.1 建立對照並判定

`POST /api/v1/projects/{project_id}/comparisons`

* **對應**：FR-CMPR-01~04；feature 05「兩輪結果對照並判定達標」「樣本不足或條件不可比時顯示無法判定」。
* **CORE 操作**：[§3.3 `write_object_version`](./CORE-interface-draft.md)（建立層判重）。
* **權限**：專案成員即可（A1）。
* **請求標頭**：`Idempotency-Key`（必帶，A10）。
* **請求 body**：

```json
{
  "baseline_round_ref": { "id": "…", "version": 1 },
  "retest_round_ref": { "id": "…", "version": 1 },
  "rounds": [
    { "round_ref": { "id": "…", "version": 1 }, "valid_samples": 5, "completed": 2, "valid_attempts": 5 },
    { "round_ref": { "id": "…", "version": 1 }, "valid_samples": 5, "completed": 4, "valid_attempts": 5 }
  ],
  "observation": "v2 入口更好找"
}
```

`delta`、`retest_rate`、`result`、`result_reasons`、`threshold_ref` 不接受輸入（多給回 422）。

* **檢查順序**：成員且是人 → 兩輪都是本專案的 `Round` → 兩輪不同且複測輪晚於初測輪 → `rounds` 剛好是這兩輪各一筆 → 複測輪的原型版本已核可（A4）→ 讀取兩輪固定的計畫版本 → 判定 → 寫入。
* **判定**（`rules.judge`，A11）：
  1. 任一輪沒有固定的計畫版本，或版本不完整 → 原因「事前標準缺漏」。
  2. 任一輪有效樣本 &lt; 5 → 原因「樣本不足：v1／v2 有效樣本 n／最少 5」，兩輪都不足會兩條都列。
  3. 兩份計畫版本在受測族群、核心任務、樣本條件、成功條件、複測門檻上不完全相同 → 原因「測試條件不可比：…不一致」，不一致的欄位一次列出。
  4. 複測輪有效嘗試數為 0 → 原因「複測輪沒有有效嘗試」，`retest_rate` 為 `null`。
  5. 以上都沒有：複測完成比例 &gt; 70%（以分數比較，剛好 70% 不算）→ `met`；否則 `not_met`，原因「複測完成比例 X%（完成／有效嘗試），未超過 70%」。
  1～4 任何一條成立就是 `undeterminable`，差值與比例仍照算並儲存，但畫面不應顯示達標或未達標。**初測輪的完成數不參與判定**（只進差值）。
* **成功回應**：`201 Created`，body 為 `ComparisonOut`。示範：兩輪皆足量且可比、複測 4／5＝80% &gt; 70%、差值 2（參考）→ `result=met`、`retest_rate=0.8`、`decision=null`、`decision_status=pending`。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員 | 404 | `not_found` | A1 |
| 輪次引用不存在、不是輪次、或屬他案 | 422 | `reference_not_found` | |
| 初測與複測是同一輪、或複測不晚於初測 | 422 | `validation_failed` | `param=["retest_round_ref"]` |
| `rounds` 不是這兩輪各一筆 | 422 | `validation_failed` | `param=["rounds"]` |
| 完成數大於有效嘗試數、數字為負、多給系統欄位 | 422 | `validation_failed` | |
| 複測輪沒有原型版本、或該版本未經核可／不是最新版 | 409 | `retest_version_not_approved` | 新增錯誤碼，放在 `modules/cmpr/errors.py`（D3） |
| 沒帶 `Idempotency-Key` | 422 | `validation_failed` | `param=["Idempotency-Key"]` |
| 同鍵同內容重複送出 | 200 | — | 回傳既有對照，只有一份 |
| 同鍵不同內容 | 409 | `version_conflict` | |

### 3.2 PM 記錄採用決策

`POST /api/v1/projects/{project_id}/comparisons/{comparison_id}/decision`

* **對應**：FR-CMPR-05、11、12；feature 05「兩輪結果對照並判定達標」（And PM 可記錄採用決策）。
* **CORE 操作**：[§3.6 `record_decision`](./CORE-interface-draft.md)（`decision_type=adoption`）。
* **權限**：專案成員即可（A1）。操作者由介面層解出，寫入 `decided_by`；`decided_at` 由系統寫入，兩者都不接受輸入。
* **請求標頭**：`Idempotency-Key`（必帶，A10）。
* **請求 body**：`{ "outcome": "adopt", "reason": "複測達標", "comparison_ref": { "id": "…", "version": 1 } }`。`outcome` 為 `adopt`／`adjust`／`defer`／`end`（A7）；`reason` 必填、不可空白；`comparison_ref` 選填，是 PM 看到的版本，省略時對最新版。
* **決策依據的證據**：系統帶入兩輪的可用、未撤回真人證據（`Decision` 契約要求採用決策附證據），使用者不填。兩輪都沒有可用真人證據時回 422，`param=["evidence_ids"]`。
* **規則**：依判定結果擋（A9）：無法判定→一律 409 `invalid_state`，訊息「無法判定時不能記錄採用。請先補測，或補齊事前標準」；未達標且 `adopt`→ 409 `invalid_state`，訊息「未達標不能採用；可選調整、暫緩或結束」。
* **成功回應**：`201 Created`，body 為 `ComparisonOut`，`decision_status=decided`，`decision` 含決策人、時間、對象版本、結果、理由。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員、或對照不存在 | 404 | `not_found` | |
| `outcome` 不在四值內、`reason` 空白 | 422 | `validation_failed` | `param=["outcome"]`／`["reason"]` |
| `comparison_ref.id` 與路徑不同 | 422 | `validation_failed` | `param=["comparison_ref"]` |
| 無法判定、或未達標且採用 | 409 | `invalid_state` | 見上 |
| `comparison_ref` 不是最新版 | 409 | `stale_version` | CORE 阻擋；決策不寫入（NFR-02） |
| 沒帶 `Idempotency-Key` | 422 | `validation_failed` | |
| 同鍵重複送出 | 201 | — | 只記一筆決策（測試驗證） |

### 3.3 查對照

`GET /api/v1/projects/{project_id}/comparisons`（清單）
`GET /api/v1/projects/{project_id}/comparisons/{comparison_id}`（單筆，`version` 缺省取最新）

* **對應**：FR-CMPR-01~05、11。
* **權限**：專案成員即可。
* **成功回應**：`200`。清單 `{ "items": [ComparisonOut] }`，各對照最新版，舊到新；游標分頁**demo 不實作**。每輪的證據清單用 TRIA 的 `GET …/evidence?round_id=…`（UIUX「查看證據」）。
* **失敗**：他案或不存在、或 ID 不是對照 → 404 `not_found`。

---

## 4. 與 SRS 的對照（驗收追溯）

| 端點 | FR | BDD Scenario | 切片 |
| --- | --- | --- | --- |
| `POST …/comparisons`（§3.1） | FR-CMPR-01、02、03、04 | 兩輪結果對照並判定達標 | CMPR-1 |
| `POST …/comparisons`（§3.1，無法判定分支） | FR-CMPR-06、07 | 樣本不足或條件不可比時顯示無法判定（Outline 兩列） | CMPR-2（規則已是 T49 已決，一併實作與綁定） |
| `POST …/comparisons/{id}/decision`（§3.2） | FR-CMPR-05、11、12 | 兩輪結果對照並判定達標（And PM 可記錄採用決策） | CMPR-1 |
| `GET …/comparisons`、`…/{id}`（§3.3） | FR-CMPR-01~05、11 | 同上 | CMPR-1 |

**BDD 綁定**：`backend/tests/bdd/steps/test_05_v1_v2_comparison_decision.py` 綁「兩輪結果對照並判定達標」與「樣本不足或條件不可比時顯示無法判定」。未綁：補測、暫緩決策報告、新問題。

---

## 5. CMPR-2 以後（只列名稱與待決）

| 切片 | 內容 | 待決點 |
| --- | --- | --- |
| CMPR-3 | 補測：無法判定時登錄一輪補測並重新判定（新對照版本，原判定保留） | 補測輪的結果如何併入 `rounds[]`、判定用哪幾輪；重新判定的端點（帶 `expected_prev_version`）；舊版對照上的決策處理 |
| CMPR-4 | 暫緩時決策報告保留兩輪結果與限制；v2 出現新問題時一併記錄 | 「新問題」怎麼偵測（v2 有、v1 沒有的問題）；報告內容的儲存位置（屬 DLVR） |
| 延後 | 外部指標匯入、v3 以上多版本對照 | PRD §4.4 |

---

## 6. 待確認與差異

| # | 狀態 | 差異或問題 | 處理者 |
| --- | --- | --- | --- |
| D1 | 待決 | ADR-004 A.5 列 `decision_ref`（空＝決策未記錄）。我改成讀取時推算（取該版本最新一筆採用決策），與 RedesignProposal 的核可狀態同一個原則；存回 `decision_ref` 會讓決策的 `target_ref`（指向舊版）變成過期版本 | 架構師 |
| D2 | 待決 | ADR 的 `threshold_ref` 必填；事前標準缺漏時沒有計畫版本可指。改成「已判定時必填、無法判定可空」 | 架構師 |
| D3 | 暫定 | CORE §4.2 沒有「複測版本尚未核可」的錯誤碼。目前放 `modules/cmpr/errors.py::RetestVersionNotApproved`（`retest_version_not_approved`，409） | 工程開發1 |
| D4 | 待決 | A9 的「未達標不能採用」依 PRD §4.2「採用改版須達到預先設定的真人複測標準」推出，SRS 與 BDD 沒有明寫；若 PM 想讓未達標也能採用，改 `rules.adoption_block` 一處 | PM |
| D5 | 部分已決 | Q-002：達標門檻已由使用者決定（2026-12-21，複測完成比例 > 70%，A11）。仍待確認：最小有效樣本數（現為 PM 假設 5）、條件可比的欄位清單（現為受測族群、核心任務、樣本條件、成功條件、複測門檻） | PM、UX、SA |
| D6 | 待決 | 兩輪的有效樣本、完成數、有效嘗試數由研究員填，系統目前不與 TRIA 證據交叉驗證。ADR 的 Evidence 沒有「受測者」或「任務是否完成」欄位（`source_id` 只在附錄草案），無從核對。SRS FR-CMPR-01「與各輪來源證據的有效數一致」暫時靠人工 | 架構師、SA |
| D7 | 待決 | 條件可比的檢查只比較兩輪固定的計畫版本內容。「兩輪的受測族群、任務實際一致」沒有別的資料來源 | SA |
| D8 | 待決 | 決策證據帶入規則：兩輪所有可用真人證據，不篩選。證據很多時是否要限定，待確認 | PM |
| D9 | 待決 | 對照的 BDD 缺口（SRS §6.2 #4）：AI 預檢不計入有效樣本沒有場景。目前因為數字由人填，AI 預檢不會被計入，但沒有測試證明 | SA |
