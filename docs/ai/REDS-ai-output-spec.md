# REDS AI 輸出規格與種子資料檢查（demo）

> **版本:** v0.2 | **更新:** 2026-12-21 | **狀態:** 草稿（任務 T11；v0.2 依附錄 A `17b1dc3` 對齊）
>
> **語域**：L2/L3 橋接。給實作者與 PM、架構師審閱。
>
> **上游**：[SRS REDS](../18_srs/03-REDS-redesign-proposal-approval.md) §1.4、§3（FR-REDS-01、02、06）、§4（AI-REDS-01、02）；[ADR-004](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) 附錄 A（分支 `docs/adr-contract-and-privacy-fixes`，`284de76`，草案）。本檔不修改上述文件；缺口列在 §7。
>
> **形式**沿用 [PREC-ai-output-spec.md](./PREC-ai-output-spec.md)（T04）。

---

## 1. 範圍說明（需 PM 知悉）

**REDS-1 沒有 AI 行為。** SRS 的 REDS-1（提交完整方案 → 待核可 → PM 核可）全是人工操作；AI 草擬建議（FR-REDS-06）和兩條 AI 指標都掛在 **REDS-2**。本規格照派工寫 AI 草擬的部分，可直接用於 REDS-2；它也能在 REDS-1 的 demo 中當作「選配的草稿來源」，但不影響 REDS-1 的完成條件。見 §7 #1。

- **AI 做**：針對一個判定為「支持」的問題，依該問題的證據草擬改版建議（改動內容＋預期改善），標「AI 草擬」，給設計師審改。
- **AI 不做**：不附新版原型（設計師自製、平台登錄，PRD §4.4）；不設方案狀態、不核可（PM 的人工把關點，FR-REDS-04）；草擬不是方案本身。

---

## 2. 輸出結構

### 2.1 輸入

`project_id`、`run_id`、`issues[]`（ADR-004 附錄 A **Issue**，含 `verdict`、`evidence_ids`）、`evidence[]`（附錄 A **Evidence**，可用真人證據：`kind=human_observation` 或 `survey_response`（專家問卷回覆，使用者決定 a，2026-12-21）；`privacy_status=sanitized`）。只對 `verdict=supported` 的問題草擬。

### 2.2 輸出：RedesignDraft（ADR-004 附錄 A，獨立物件）

共同信封（`id`、`version`、`schema_version`、`project_id`、`created_by`＝`module:REDS`）加上：

| 欄位 | 型別 | 必填 | 規則 |
| --- | --- | --- | --- |
| `origin` | enum Origin | 是 | 固定 `ai_draft`（共用列舉 Origin＝{human, ai_observation, ai_draft}）；畫面標「AI 草擬」 |
| `issue_ref` | ref<Issue> | 是 | 該問題 `verdict` 必須為 `supported` |
| `cited_evidence_ids` | list<ref<Evidence>> | 是（≥1） | 必須是該 Issue `evidence_ids` 的子集；附錄 A 規定**寫入時檢查**，本檢查器 E5 為同一規則的前置檢查 |
| `change_summary` | text | 是 | 對應 RedesignProposal 的同名欄位 |
| `expected_improvement` | text | 是 | 同上；寫「待真人複測驗證」，不寫成既成效果 |
| `run_id` | id | 是 | 本次草擬 |
| `model_call_records[]` | ModelCallRecord | 是 | demo `route=onprem`＝本機小模型（假設） |

**禁止欄位**：`new_prototype_version_ref`、`status`、`decided_by`、`approved_by`。

設計師採用草擬後，系統以**設計師修改後的內容**建立 RedesignProposal（FR-REDS-06）；AI 原稿保留為 RedesignDraft，可回查。

範例：[`evals/data/REDS-output-good.json`](../../evals/data/REDS-output-good.json)。

---

## 3. 提示詞約束（給實作者）

1. 只針對輸入中 `verdict=supported` 的問題草擬。
2. `cited_evidence_ids` 只能填該問題自己的證據 ID。
3. 預期改善寫成待驗假設，不寫成保證的數字或效果。
4. 不產生原型、不填狀態、不建議核可。
5. 只輸出符合 §2.2 的 JSON。

---

## 4. 自動斷言與降級行為

檢查器：[`evals/checks/REDS-check_output.py`](../../evals/checks/REDS-check_output.py)。

| ID | 層級 | 斷言 | 對應 |
| --- | --- | --- | --- |
| E1 | 逐筆 | 必填欄位存在且非空 | FR-REDS-02 |
| E2 | 逐筆 | `origin=ai_draft` | FR-REDS-06（AI 原稿須標示 AI 草擬） |
| E3 | 逐筆 | `issue_ref` 存在且 `verdict=supported` | FR-REDS-01 |
| E4 | 逐筆 | 引用的證據存在於本專案、可用、未撤回 | AI-REDS-02 |
| E5 | 逐筆 | 引用的證據屬於該問題 | FR-REDS-01（方案連到該問題與其證據） |
| E6 | 逐筆 | 不含禁止欄位 | FR-REDS-04、PRD §4.4 |
| S1 | 整份 | 有 ModelCallRecord 且 `route` 合法 | NFR-03 |

**降級行為**：不通過的草擬顯示「AI 草擬（未通過檢查）」與原因，**不刪除**；設計師仍可開啟參考，但不提供「一鍵採用」——不通過的引用不得直接帶進 RedesignProposal 的 `evidence_ids`。禁止欄位一律忽略，不帶入方案。結束碼：`0` 通過、`1` 有降級、`2` 輸入格式錯（不顯示草擬，設計師照常手寫方案）。

---

## 5. Demo 單一路由假設

與 T04 相同：只用去識別化種子資料（虛構的「結帳流程」專案，受測者以 P1~P4 代號）；單一模型路徑記在 ModelCallRecord；地端標「假設」；用量數字是示意值。

---

## 6. 指標

| 指標 | 真值來源 | 評估方式 | demo 門檻 | production 門檻 |
| --- | --- | --- | --- | --- |
| **AI-REDS-01** 設計師修改比例 | [`evals/data/REDS-designer-submissions.json`](../../evals/data/REDS-designer-submissions.json)：設計師最終提交內容（虛構） | 提交內容與 AI 原稿不同的份數 ÷ 被設計師開啟過的草擬份數；同報樣本量與路徑 | 能算出並顯示；**不設通過值**（種子：1/2，n=2）。比例高低不代表好壞，只是記錄 | 待確認（Q-002，SRS 標為暫掛） |
| **AI-REDS-02** 引用證據可回查率 | 本專案 Evidence 清單 | 能在本專案找到（存在、可用、未撤回）的引用數 ÷ 全部引用數；以證據原始 ID 計 | **100%**（合格種子 2/2；錯誤種子必須被抓到 4/5） | 待確認（Q-002） |

> 「修改」目前以文字不完全相同判定，連改一個字也算；是否要設差異門檻待確認（§7 #4）。

### 6.1 實際跑過的驗證（2026-12-21）

```
python evals/checks/REDS-check_output.py evals/data/REDS-input.json evals/data/REDS-output-good.json evals/data/REDS-designer-submissions.json
→ draft-01 通過；AI-REDS-02 2/2；AI-REDS-01 1/2（n=2）；exit 0

python evals/checks/REDS-check_output.py evals/data/REDS-input.json evals/data/REDS-output-bad.json
→ draft-11（E4 不存在 ev-99）、draft-12（E5 引用他題證據）、draft-13（E3 問題非 supported）、draft-14（E1 缺預期改善、E6 自填原型與狀態）、draft-15（E2 冒充設計師定稿）皆降級；AI-REDS-02 4/5；exit 1
```

Windows 主控台若出現亂碼，先設 `PYTHONIOENCODING=utf-8`。**未驗證**：未接真實模型輸出。

---

## 7. 待確認

| # | 事項 | 找誰 |
| --- | --- | --- |
| 1 | REDS-1 沒有 AI 行為；AI 指標屬 REDS-2。本規格是否就算 REDS-2 的 AI 規格，或 demo 要把 AI 草擬提前到 REDS-1 | PM |
| 2 | ~~RedesignDraft 收進附錄 A~~：**已完成**（17b1dc3），Origin 新增 `ai_draft` | — |
| 3 | AI-REDS-01／02 的正式門檻（Q-002 暫掛） | PM→使用者 |
| 4 | 「設計師修改」的判定是否需要差異門檻（目前任何文字差異都算修改） | PM |
