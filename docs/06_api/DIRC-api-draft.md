# DIRC 方向決策端點草案（DIRC-1）

> **版本:** v0.2 草稿（依架構師 T81 決定修訂）| **任務:** T73 | **語域:** L3（工程）
>
> **v0.2 改動**（ADR-004 A.11，提議中）：direction 只有 `proceed`、`pivot` 必附證據，`need_evidence`、`stop` 可不附（§2.2、§3.3 檢查 6）；通用 `POST /decisions` 不再收任何決策種類（D2 已決）；決策回應加推算的 `basis_retracted`（§3.4）；`TaskType` 與 EvidenceStance 契約列為待實作。
>
> **依據與權威**：
> * 欄位名：[ADR-004 附錄 A](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) A.5 的 `Decision`（`decision_type=direction`、`DirectionOutcome`）與 `EvidenceStance`。
> * 共通能力：[CORE 對外介面草案](./CORE-interface-draft.md)。決策紀錄與舊版阻擋（`record_decision`，§3.6）、run（§3.1）、判重鍵（§3.0）、錯誤格式（§4）引用它，本檔不重寫。
> * 需求：[03-DIRC SRS](../18_srs/03-DIRC-direction-approval-first-prototype.md)、[feature 09](../03_bdd/features/09-direction-approval-first-prototype.feature)、[UIUX 畫面規格](../design/dirc-reds-screens-spec.md) §4、[DIRC AI 輸出規格](../ai/DIRC-ai-output-spec.md)。格式比照 [REDS-api-draft](./REDS-api-draft.md)。
>
> **狀態**：欄位與規則依 ADR-004 與 CORE 草案；路徑與狀態碼是 DIRC 的提議。程式預計放在 `backend/src/insightdock/modules/dirc/`（現為空殼）。**文件規劃期：尚未實作，不動 `backend/`。**
>
> **範圍**：DIRC-1（FR-DIRC-01~03）。四種決策值（轉向、補證、停止，FR-DIRC-04）與重複送出、舊版阻擋（FR-DIRC-05、06）走同一個決策端點，行為一併定義，切片仍歸 DIRC-2。DIRC-3（核可不等於假設成立）只定義「本模組不寫什麼」。DIRC-4（首個方案與真人結果）只列名稱與待決（§5）。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| A1 | **demo 不分角色**：同專案成員都能檢視與記錄決策；他案帳號一律 404（與「不存在」回應相同）。「PM 核可方向」在 demo 是「由成員按下記錄」，不檢查角色 | 已決（使用者，2026-12-21；SRS §3.4 人工把關點的 PM 限制 demo 不強制） |
| A2 | 決策值只有 `proceed`／`pivot`／`need_evidence`／`stop`（DirectionOutcome）；`adopt` 等 1→100 的值回 422，兩組詞不共用 | 已決（ADR-004 A.5；PM） |
| A3 | **決策只由人記錄**：`module:*` 不得記錄（403）；AI 的 `EvidenceStance` 只供參考，任何請求都不接受 `recommended_outcome` 等欄位 | 已決（AI 規格 S2；契約 `Decision.decided_by` 不得為 `module:*`） |
| A4 | 理由必填（非空白）。內容長度上限未定（SRS §3.2 待確認） | 已決（契約檢查）；上限待確認 |
| A5 | 建立決策必須帶 `Idempotency-Key`，沒帶回 422（core 統一檢查） | 已決（PM） |
| A6 | 分類（AI）失敗**不擋決策**：PM 可只看證據清單直接記錄（UIUX §4 D1 錯誤狀態、SRS §3.3） | 已決（SRS） |
| A7 | 決策的 `target_ref` 指**研究設定（KickoffSetup）的版本**（要不要往下做的是這個構想）；PM 看到的證據以 `evidence_ids` 一併送回，由 DIRC 比對（見 §3.3 檢查順序） | **暫定**（本檔提議，見 D3） |
| A9 | **核可條件由 PM 依證據自行判斷，不設硬性門檻**（沒有筆數、比例或支持／反對的下限）；AI 分類只是參考，不影響能否記錄。**唯一的硬性要求**：`proceed`、`pivot` 至少附 **1 筆真人證據**（`Evidence.kind=human_observation`，且在 `evidence_ids` 內）並填理由 | 已決（使用者，2026-12-21；解決 SRS §6.2 #1「方向核可條件」與 Q-001 的核可條件部分） |
| A8 | **核可「推進」不改任何假設狀態**：DIRC 沒有、也不得有呼叫 `Judgment`、`KickoffSetup` 新版、`Project.status` 或 `system_version` 的路徑 | 已決（FR-DIRC-07、08） |

路徑前綴：`/api/v1/projects/{project_id}`。DIRC 端點在架構 §4.4 目前不存在，屬缺口。

**型別化模型（OpenAPI）**：請求 `ClassifyInput`、`DirectionDecisionInput`，都 `extra=forbid`；回應 `DirectionOut`（含 `StanceItemOut`、`ClassificationInfo`）、`DirectionDecisionOut`、`DirectionDecisionList`。新建回 201，重複送出命中回 200。

---

## 2. 物件與推算欄位

### 2.1 EvidenceStance（AI 分類，儲存，ADR-004 A.5）

共同信封見 [CORE §1.1](./CORE-interface-draft.md)；`created_by=module:dirc`。契約目前**還沒有**，要加在 `core/contracts/`（比照 `redesign.py`）並註冊進 `OBJECT_KINDS`（D4）。

| 欄位 | 業務意義 | 型別 | 必填 | 對應 FR |
| --- | --- | --- | --- | --- |
| `origin` | 固定 `ai_observation`（畫面的「AI 分類」由此推導） | enum（只用 `ai_observation`） | 是，處理器設定 | FR-DIRC-01、NFR-DIRC-01 |
| `run_id` | 產生它的 run | id | 是，處理器設定 | FR-CORE-09 |
| `kickoff_ref` | 分類所針對的研究設定版本 | ref&lt;KickoffSetup&gt; | 是 | FR-DIRC-01 |
| `evidence_ref` | 被分類的證據（含版本） | ref&lt;Evidence&gt; | 是 | FR-DIRC-01 |
| `stance` | 支持／反對／未知 | enum{`support`,`oppose`,`unknown`} | 是 | FR-DIRC-01 |
| `rationale` | 一句理由 | text，非空白 | 是 | AI-DIRC-01 |

**沒有任何欄位需要 `computed=`**：`origin`、`run_id`、`created_by` 全由處理器寫入，不經任何 API 請求；EvidenceStance 不宣告 `system_fields`。禁止欄位（`outcome`、`recommended_outcome`、`decision`、`hypothesis_status`）由 `extra=forbid` 擋下，並在輸出檢查器的 S2 再擋一次。

寫入用節點層鍵（`run_id`＋節點 ID `stance:{evidence_id}`＋輪次）：Worker 重投、重試不會多出第二份，也不會重複呼叫模型。

### 2.2 Decision（direction，儲存，ADR-004 A.5）

沿用 core 的 `Decision`，不另開物件。`allow_new_version=False`：改判是新增另一筆，前筆不改。

| 欄位 | 在 DIRC 的值 | 對應 FR |
| --- | --- | --- |
| `decision_type` | 固定 `direction` | FR-DIRC-03 |
| `target_ref` | 研究設定的版本（A7） | FR-DIRC-03、06 |
| `outcome` | `proceed`／`pivot`／`need_evidence`／`stop` | FR-DIRC-02、04 |
| `reason` | 必填，非空白 | FR-DIRC-02 |
| `evidence_ids` | PM 決策時看到的證據（含版本）。**`proceed`、`pivot` 必填；`need_evidence`、`stop` 可為空**（A.11 第 2 點：沒有證據正是需要補證或停止的情境）。契約條件：`decision_type=direction` 且 `outcome∈{proceed, pivot}`，或 `decision_type=adoption` 時必填 | FR-DIRC-03、06 |
| `decided_by`、`decided_at` | 由介面層解出與系統寫入，**不接受輸入** | FR-DIRC-03、NFR-02 |

`decided_at` 不納入判重比對（`idempotency_exclude`，core 已有）。`Decision` 沒有系統欄位，DIRC 不用 `computed=`。

### 2.3 讀取時推算的欄位（不儲存）

| 欄位 | 規則 | 對應 FR |
| --- | --- | --- |
| `state`（方向狀態） | 取最新一筆 direction 決策（對象為目前研究設定的最新版）：沒有→`PENDING_DECISION`；`proceed`→`DECIDED`；`need_evidence`→`AWAITING_EVIDENCE`；`pivot`／`stop`→`CLOSED_OUT`。決策對象不是研究設定最新版時，視為沒有（舊版決策不適用新版）。`STALE` 與 `ERROR` 是**請求被拒或分類失敗的結果**，不是儲存狀態 | SRS §2.2 |
| 三欄分組 | 見 §3.1 規則。每筆可用證據恰好出現在一欄 | FR-DIRC-01 |
| `label`（每筆） | `ai_classified`（通過檢查，畫面「AI 分類（參考）」）／`ai_check_failed`（分類未通過檢查，顯示 `failures`）／`ai_unclassified`（AI 未分類，含證據已更新而分類指向舊版）。**永遠由程式依檢查結果決定**，不採模型給的任何欄位 | NFR-DIRC-01；AI 規格 §4 |

---

## 3. 端點（DIRC-1）

### 3.1 檢視方向決策頁（支持／反對／未知）

`GET /api/v1/projects/{project_id}/direction`

* **對應**：FR-DIRC-01、03（歷史）、NFR-DIRC-01；feature 09「檢視證據並記錄方向決策」（Then 畫面呈現支持、反對與未知）；UIUX D1、D2。
* **權限**：專案成員即可（A1）。
* **前提**：專案是 0→1 且有研究設定，否則 409 `invalid_state`（1→100 專案沒有方向決策）。
* **成功回應**：`200`，`DirectionOut`：

| 欄位 | 說明 |
| --- | --- |
| `kickoff_ref` | 目前研究設定的最新版（`{id, version}`），PM 決策時送回 |
| `evidence_basis` | 目前可用、未撤回的證據清單（每筆 `{id, version}`），PM 決策時**整份送回**作為 `evidence_ids`（D3） |
| `state` | §2.3 的方向狀態 |
| `columns` | `{support:[…], oppose:[…], unknown:[…]}`，每筆 `StanceItemOut`（見下）。`classification.status` 不是 `DONE` 時三欄為空，證據改放 `unclassified` |
| `unclassified` | 分類尚未完成或失敗時，所有可用證據的單一清單（UIUX「分類失敗只列出證據」）；分類完成時為空陣列 |
| `classification` | `{status, run_id, checked_at}`：`NONE`（從未分類）／`RUNNING`／`DONE`／`PARTIAL`／`ERROR`／`BLOCKED_BUDGET`；`run_id` 供前端查 core 的 `GET /runs/{run_id}` 與 `POST /runs/{run_id}/fallback` |
| `latest_decision` | 最新一筆決策（§3.4 的 `DirectionDecisionOut` 形狀），沒有為 `null` |
| `can_record` | 有至少一筆可用證據為 `true`；否則 `false`（只影響畫面提示，伺服器端仍以 §3.3 檢查為準） |

`StanceItemOut`：`evidence`（`id`、`version`、`kind`、`content` 摘要、`source_uri`、`consent_scope`）、`stance`（`support`／`oppose`／`unknown`）、`rationale`、`label`、`failures`（`label=ai_check_failed` 時列原因，例如「重複分類」「理由為空」）。

* **分組規則**（程式，不採模型分組）：取**最新一次 `DONE`／`PARTIAL` run** 的 EvidenceStance，逐筆比對目前可用證據：
  1. 證據不存在、已撤回、`usable=false`：**不出現**（AI 規格 D1；已撤回者不得出現在支持或反對欄）。
  2. 同一證據被分類兩次以上、`stance` 非三值、`rationale` 空白、`kickoff_ref`／`run_id` 與本次不符（D2~D5）：放「未知」欄，`label=ai_check_failed`，`failures` 寫原因。
  3. 可用證據沒有分類（S1），或分類指向的證據版本已被新版取代：放「未知」欄，`label=ai_unclassified`。
  4. 其餘依 `stance` 分欄，`label=ai_classified`。
  降級只寫在這份回應，**不寫回資料物件**（AI 規格 §4）。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員、專案不存在 | 404 | `not_found` | A1；core 稽核記一筆被拒請求 |
| 專案不是 0→1，或還沒有研究設定 | 409 | `invalid_state` | |

### 3.2 啟動 AI 分類

`POST /api/v1/projects/{project_id}/direction/classifications`

* **對應**：FR-DIRC-01（AI 輔助，SRS §4 標為假設）；AI-DIRC-01、02。
* **CORE 操作**：[§3.1 `create_run`](./CORE-interface-draft.md)，`task_type=direction_classify`（**新增列舉值**，D4）。`input_refs` ＝ 研究設定 ref ＋ 目前所有可用證據的 ref（排序後）。
* **權限**：專案成員即可（A1）；`module:*` 不得啟動。
* **請求 body**：`{}`（研究設定與證據由伺服器取最新，不接受輸入）。多給欄位回 422。
* **檢查順序**：成員且是人 → 專案是 0→1 且有研究設定 → 至少一筆可用證據（沒有證據沒東西可分類，回 422 `validation_failed`、`param=["evidence"]`）→ 受理。
* **成功回應**：`202 Accepted`，body 為 `ClassificationInfo`：`status=RUNNING`、`run_id`、`progress`（文字，不給百分比）。完成後由 §3.1 的 `classification` 讀到。預算已達時回 202、`status=BLOCKED_BUDGET`、帶停止原因；人工流程不受影響（A6）。
* **冪等**：**任務層**（不需 `Idempotency-Key`）：鍵＝`project_id`＋`task_type`＋排序後 `input_refs` 雜湊。同研究設定、同證據集重複啟動回 `200` 與既有 run；**證據有新增、撤回或新版時 `input_refs` 變了，會是新的 run**（這是故意的：分類對象變了）。
* **敏感度**：run 的 `sensitivity` 由伺服器依證據取最嚴者（`sensitive`／`unknown` 只走地端，`exportable` 才可能走外部，由 core 路由表決定）；請求不能指定。
* **Worker**：處理器 `DirectionClassifyJob` 於 `worker.build_handlers` 註冊（寫法同 `PrecheckJob`）：

```python
def build_handlers(core: CoreServices) -> dict[TaskType, Handler]:
    return {
        TaskType.precheck: PrecheckJob(core.objects, core.gateway, SeedTraceProvider()),
        TaskType.direction_classify: DirectionClassifyJob(core.objects, core.gateway),  # DIRC-1
    }
```

  處理器：讀研究設定與證據 → 只送 `usable=true` 且 `retracted=false` 的證據給模型（AI 規格 §2.1）→ 呼叫閘道（結構化輸出，schema 限制 `evidence_ref` 為輸入 ID、`stance` 三值）→ 逐筆寫 EvidenceStance（節點層鍵）。模型失敗：run `ERROR`，可 `retry`／`manual`（manual＝不分類，PM 直接決策，A6）；輸出不合契約：整份視同失敗（AI 規格 §4 結束碼 2），不寫任何 EvidenceStance。完成狀態由程式判定：每筆可用證據都有通過檢查的分類＝`DONE`，否則 `PARTIAL`＋`partial_reasons`。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員 | 404 | `not_found` | |
| 專案不是 0→1／沒有研究設定 | 409 | `invalid_state` | |
| 沒有可用證據 | 422 | `validation_failed` | `param=["evidence"]`；不建立 run |
| 多給欄位 | 422 | `validation_failed` | |
| `module:*` 身分 | 403 | `permission_denied` | A3 |
| 地端不可用 | （不是請求錯誤） | — | run 進 `ERROR`，`classification.status=ERROR`；不改走外部（FR-CORE-12） |

### 3.3 記錄方向決策

`POST /api/v1/projects/{project_id}/direction/decisions`

* **對應**：FR-DIRC-02、03、04、05、06、07、08（人工把關點 1）；feature 09「檢視證據並記錄方向決策」「其他方向決策」（Examples：轉向、補證、停止）「核可推進與假設成立分開記錄」；UIUX D1、D2。
* **CORE 操作**：[§3.6 `record_decision`](./CORE-interface-draft.md)（`decision_type=direction`）。
* **權限**：專案成員即可（A1）。操作者由介面層解出，寫入 `decided_by`；`decided_at` 由系統寫入，兩者都不接受輸入。
* **請求標頭**：`Idempotency-Key`（必帶，A5）。
* **請求 body**：

```json
{
  "kickoff_ref": { "id": "…", "version": 1 },
  "outcome": "proceed",
  "reason": "六位受訪者中四位主動提到想要預約功能",
  "evidence_ids": [ { "id": "…", "version": 1 } ]
}
```

`kickoff_ref`、`outcome`、`reason` 必填；`evidence_ids` 是 PM 畫面上看到的 `evidence_basis`（`proceed`、`pivot` 必填；`need_evidence`、`stop` 可省略或送空陣列，送了仍會做第 5 步比對）。`decided_by`、`decided_at`、`decision_type`、`state` 等不接受輸入（多給回 422）。
* **檢查順序**（任一不過就不寫入；被拒請求只進稽核紀錄，不留決策）：
  1. 成員且是人（`module:*`→403）。
  2. 欄位齊全且型別正確；`outcome` 屬 DirectionOutcome；`reason` 非空白 → 否則 422。
  3. `kickoff_ref` 是本專案的 KickoffSetup 且存在 → 否則 422 `reference_not_found`。
  4. **舊版阻擋**：`kickoff_ref` 不是研究設定最新版 → 409 `stale_version`（core，FR-CORE-07）。
  5. **證據比對**：`outcome` 為 `proceed`、`pivot`，或請求有帶 `evidence_ids` 時，`evidence_ids` 必須**等於**目前 `evidence_basis`（集合相同、每筆版本都是最新）。證據有新版、新增或被撤回 → 409 `stale_version`，message 指出差異（不洩漏內容）；FR-DIRC-06（D3 說明暫定範圍）。`need_evidence`、`stop` 且沒帶 `evidence_ids`：略過比對（沒有看過證據就沒有「看過的版本」可過期）。
  6. **證據要求（A9）**：`proceed`、`pivot` 的 `evidence_ids` 必須包含**至少 1 筆真人證據**（`kind=human_observation`；只有市場、競品、AI 觀察不算）：缺或全不是真人證據→422 `validation_failed`（`param=["evidence_ids"]`，message 說明需要至少一筆真人證據）。**不檢查筆數上限、不檢查支持與反對的比例、不看 AI 分類結果**。專案**沒有任何可用證據**時 `proceed` 回 409 `invalid_state`（「沒有可比較的證據，不能推進」，SRS §3.3 假設行為）；`pivot`、`need_evidence`、`stop` 不受此限（A.11 第 2 點）。
  7. 寫入 Decision（建立層判重）。
* **成功回應**：`201 Created`，body 為 `DirectionDecisionOut`：決策本體（`id`、`version`、`outcome`、`reason`、`decided_by`、`decided_at`、`target_ref`、`evidence_ids`）加推算的 `state`（`DECIDED`／`AWAITING_EVIDENCE`／`CLOSED_OUT`）。同鍵同內容重複送出回 `200` 與既有決策。
* **只新增一筆決策**：這個端點不寫任何其他物件。測試以「寫入前後 `Judgment`、`KickoffSetup`、`Issue`、`Evidence`、`Project` 的版本與數量全同」驗證（FR-DIRC-07、08；A8）。「補證」不自動建立任何東西，缺口清單由前端依 `latest_decision.state` 顯示；「轉向」後新方向由 KICK 的新版端點登錄（D6）。
* **失敗**：

| 情境 | 狀態碼（提議） | `code` | 備註 |
| --- | --- | --- | --- |
| 非專案成員，或專案不存在 | 404 | `not_found` | A1 |
| `outcome` 不是四值之一（含 `adopt` 等） | 422 | `validation_failed` | `param=["outcome"]` |
| 理由空白 | 422 | `validation_failed` | `param=["reason"]`；選項與已填內容由前端保留 |
| 缺必填、多給系統欄位、型別錯 | 422 | `validation_failed` | `param` 是欄位名 |
| 沒帶 `Idempotency-Key` | 422 | `validation_failed` | `param=["Idempotency-Key"]` |
| `kickoff_ref` 不存在或不是研究設定 | 422 | `reference_not_found` | |
| `kickoff_ref` 或任一證據已被新版取代、證據集有增減 | 409 | `stale_version` | 決策不寫入、決策數不增加（FR-DIRC-06） |
| 沒有可用證據卻選推進 | 409 | `invalid_state` | `need_evidence`、`stop` 不擋（A.11） |
| `proceed`／`pivot` 沒附任何真人證據 | 422 | `validation_failed` | `param=["evidence_ids"]`（A9）；契約只擋「完全沒附」，「至少 1 筆真人證據」由 DIRC service 檢查（D10） |
| 同鍵同內容重複送出 | 200 | — | 只有一份決策（FR-DIRC-05） |
| 同鍵不同內容 | 409 | `version_conflict` | |
| `module:*` 身分 | 403 | `permission_denied` | A3 |

### 3.4 查決策紀錄

`GET /api/v1/projects/{project_id}/direction/decisions`（歷史，新到舊）
`GET /api/v1/projects/{project_id}/direction/decisions/{decision_id}`（單筆）

* **對應**：FR-DIRC-03（Then 方向決策與理由被記錄；重新載入可查回結果、理由、操作者、時間、對象證據版本）；UIUX D2 決策歷史。
* **權限**：專案成員即可。
* **成功回應**：`200`，`DirectionDecisionList`（`items[]`）或單筆 `DirectionDecisionOut`。每筆含 `id`、`outcome`、`reason`、`decided_by`、`decided_at`、`target_ref`、`evidence_ids`、`state`（以該決策本身推算：`proceed`→`DECIDED` 等）、`current`（是否適用目前研究設定最新版：對象版本等於最新版為 `true`，舊版決策為 `false`，只用於標示）、`basis_retracted`（**讀取時推算，不存**：`evidence_ids` 中任一筆證據目前已撤回為 `true`；Decision 寫入後固定、撤回流程**不為 Decision 寫狀態版本**，A.11 第 4 點；`evidence_ids` 為空時為 `false`）。`basis_retracted=true` 時畫面標示「決策依據的證據已撤回，請複核」，決策本身不變。
* **失敗**：他案、不存在，或 `decision_id` 不是 direction 決策 → 404 `not_found`。

---

## 4. 與 SRS 的對照（驗收追溯）

| 端點 | FR | BDD Scenario（feature 09） | 切片 |
| --- | --- | --- | --- |
| `GET …/direction`（§3.1） | FR-DIRC-01、NFR-DIRC-01 | 檢視證據並記錄方向決策（Then 畫面呈現支持、反對與未知） | DIRC-1 |
| `POST …/direction/classifications`（§3.2） | FR-DIRC-01（AI 輔助）；AI-DIRC-01、02 | 同上（無獨立 Scenario；SRS §6.2 #6 假設） | DIRC-1 |
| `POST …/direction/decisions`（§3.3，`proceed`） | FR-DIRC-02、03 | 檢視證據並記錄方向決策（When 選擇「推進」並填理由；Then 被記錄） | DIRC-1 |
| `POST …/direction/decisions`（§3.3，其餘三值） | FR-DIRC-04 | 其他方向決策（Examples：轉向、補證、停止） | DIRC-2 |
| `POST …/direction/decisions`（§3.3，重複送出、舊版） | FR-DIRC-05、06 | 無（SRS §6.2 #3 缺口，SA 補寫） | DIRC-2 |
| `POST …/direction/decisions`（§3.3，寫入範圍） | FR-DIRC-07、08 | 核可推進與假設成立分開記錄 | DIRC-3 |
| `GET …/direction/decisions`（§3.4） | FR-DIRC-03 | 檢視證據並記錄方向決策（Then 被記錄，可查回） | DIRC-1 |

DIRC-1 DoD 對應：PM 開啟方向決策頁（§3.1）→ 看到三欄各自的項目與來源 → 選「推進」填理由送出（§3.3）→ 重新載入可查回結果、理由、操作者、時間、對象證據版本（§3.4）。

**BDD 綁定（預計）**：`backend/tests/bdd/steps/test_09_direction_approval.py` 先綁「檢視證據並記錄方向決策」與「其他方向決策」「核可推進與假設成立分開記錄」（寫入前後物件數量比對）；「登錄首個原型…」屬 DIRC-4 不綁。重複送出與舊版阻擋用單元／整合測試驗，並請 SA 補 Scenario（SRS §6.2 #3）。AI 部分：模型一律用 `FakeModelClient`，另有 `RUN_LOCAL_MODEL=1` 才跑的真模型測試；輸出檢查沿用 `evals/checks/DIRC-check_output.py` 的 D1~D5、S1~S3 邏輯（移植成 `modules/dirc/checks.py`，比照 PREC）。

---

## 5. DIRC-2 以後（只列名稱與待決，不展開）

| 切片 | 內容 | 待決點 |
| --- | --- | --- |
| DIRC-2 | 其餘三值、重複送出、舊版阻擋 | 端點已含在 §3.3，只差 BDD 缺口（SRS §6.2 #3）；D1 的「無證據」規則 |
| DIRC-3 | 核可與假設判定分開 | 端點行為已定（A8）；測試要證明「沒有任何入口」，可加靜態檢查：`modules/dirc` 不得 import `tria.service` 的 `judge`（import-linter） |
| DIRC-4 | 首個方案與真人結果、商業訊號、首版需求草稿 | 需新物件（FirstPrototype／真人結果／商業訊號／需求草稿），欄位 ADR-004 附錄 A 都還沒有；「已有推進決策才可登錄」（SRS §3.3 假設）；`DONE`／`PARTIAL` 判定規則的系統欄位屆時走 `computed=`；與 HNDF 的「原型連結」帶入有關（HNDF D5） |
| DIRC-5 | 自動生成原型、外部平台串接 | 延後（PRD §4.4） |

---

## 6. 待確認與差異（SRS、ADR 或契約之間的矛盾，不直接改）

| # | 狀態 | 差異或問題 | 出處或處理者 |
| --- | --- | --- | --- |
| D1 | **已決**（v0.2） | 原「契約對所有 direction 結果都要證據」：A.11 第 2 點改為只有 `proceed`、`pivot` 必填，`need_evidence`、`stop` 可空（`adoption` 照舊必填）。仍待實作：`core/contracts/decision.py` 的 validator 與 ADR-004 A.5 一起改 | 架構師（已決）；CORE，程式期 |
| D2 | **已決**（v0.2） | 通用 `POST /projects/{id}/decisions` **不收任何 `decision_type`**，只保留 `GET /decisions` 讀取（A.11 第 3 點）。寫入一律經各模組端點（direction→DIRC，approval→REDS，adoption→CMPR，deliverable_review→DLVR），由模組呼叫 core 的 `record_decision`。要改 `core/api.py` 與 [CORE 介面草案](./CORE-interface-draft.md) §3.6（本分支已同步改文件） | 架構師（已決）；CORE，程式期 |
| D3 | 暫定 | SRS 說核可只對「對象證據版本」有效，ADR-004 A.5 的 `Decision.target_ref` 是**單一**物件版本；UIUX D1 又寫「證據集 第 1 版（6 筆可用）」，資料層**沒有「證據集」物件**。本檔暫定：`target_ref`＝研究設定版本，證據用 `evidence_ids` 整份送回比對（集合不同＝過期）；「證據集第 N 版」要由前端以決策序號或不顯示。若要做真正的證據集版本，需新增物件與 ADR-004 欄位 | PM、UIUX、架構師 |
| D4 | 待補 | 缺口：`EvidenceStance` 契約與 `TaskType.direction_classify` 都還不存在（`core/contracts/ops.py` 的 `TaskType` 只有 `precheck`、`onprem_analysis`）。需 CORE 加列舉值與契約檔、註冊 `OBJECT_KINDS` | CORE（工程開發1） |
| D5 | 已決 | SRS §3.4 寫「決策權限限 PM 角色」；demo 不分角色（A1）。真案角色限制保留，待重啟角色時再定 | PM |
| D6 | 待決 | 「轉向」後新方向如何重新進入 KICK（SRS §6.2 #9 已決：回到 KICK 建立新假設）。KICK 草案有 `POST …/kickoff-setup/versions`，但 DIRC 決策與新研究設定版本之間沒有連結欄位（新版不知道自己是「轉向」造成）。是否要在 KickoffSetup 新版記 `source_decision_ref`，目前沒有 FR 要求，先不做 | SA、KICK |
| D7 | 延後 | 一份研究設定有多條需求假設時，分類要不要逐條（ADR-004 A.9 第 7 項已延後）。本檔 EvidenceStance 只有 `kickoff_ref`，一筆證據一個立場；demo 種子只有一條需求假設 | 架構師 |
| D8 | **已決**（v0.2） | 證據撤回後的決策：Decision 固定，撤回流程不為它寫狀態版本；回應以推算的 `basis_retracted` 標示（A.11 第 4 點，§3.4）。`RetractionService.withdraw` 掃 `references_to` 時要**排除 Decision**（現行會對引用者寫 `pending_review`，Decision `allow_new_version=False`，程式期要驗證並排除） | 架構師（已決）；CORE，程式期 |
| D10 | 待實作 | A9 的「至少 1 筆真人證據」：`Decision` 契約（A.11 第 2 點）只要求 `evidence_ids` 非空，不看證據種類；DIRC service 要讀證據確認有 `human_observation`。是否把它收進契約 validator（契約看不到證據內容，做不到）或 ADR-004 A.5 加一句，交架構師 | 架構師、DIRC |
| D9 | 待決 | 理由長度上限（SRS §3.2 待確認）、AI-DIRC-01、02 的正式門檻（Q-001）。本檔不設上限，沿用 core 通用的文字上限 | PM→使用者 |
