# DIRC AI 輸出規格與種子資料檢查（demo）

> **版本:** v0.2 | **更新:** 2026-12-21 | **狀態:** 草稿（任務 T11；v0.2 依附錄 A `17b1dc3` 對齊）
>
> **語域**：L2/L3 橋接。給實作者與 PM、架構師審閱。
>
> **上游**：[SRS DIRC](../18_srs/03-DIRC-direction-approval-first-prototype.md) §1.4、§3（FR-DIRC-01~03）、§4（AI-DIRC-01、02）；[ADR-004](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) 附錄 A（分支 `docs/adr-contract-and-privacy-fixes`，`284de76`，草案）。本檔不修改上述文件；缺口列在 §7。
>
> **形式**沿用 [PREC-ai-output-spec.md](./PREC-ai-output-spec.md)（T04，分支 `docs/prec-ai-output-spec`）。

---

## 1. AI 在 DIRC 做什麼、不做什麼

- **做**：把 0→1 專案中已匯入、可用的證據，對某一個產品方向分成**支持／反對／未知**三類，每筆附一句理由。PM 在方向決策畫面看到分好的三欄。
- **不做**：不建議也不做方向決策（推進／轉向／補證／停止只能由 PM 做，FR-DIRC-02）；不改任何假設的狀態（FR-DIRC-07、08）。
- **假設**：「分類由 AI 做」本身是 SRS 標的假設——PRD US-009 只寫「系統呈現」（SRS §4 引言）。若改為人工分類，本規格只剩 AI-DIRC-02 的回查檢查有用。

DIRC-1 的 AI 風險有兩個：(1) 分類引用了不存在或已撤回的證據，PM 依此做決策卻回查不到；(2) AI 越權，在輸出裡夾帶「建議推進」，讓人工決策被 AI 帶著走。

---

## 2. 輸出結構

### 2.1 輸入

`project_id`、`run_id`、`kickoff_ref`（ref<KickoffSetup>，分類所針對的 0→1 設定版本）、`kickoff_context`（KickoffSetup 的需求假設節錄，給模型判斷立場用）、`evidence[]`（ADR-004 附錄 A **Evidence**，只送 `usable=true` 且 `retracted=false` 的給模型；demo 只收去識別化文字）。

Evidence 的 `source_id`（來源層級，例如同一受訪者，供評估切分）已收進附錄 A：選填、只能放假名鍵、不得含可識別資訊，屬**假設**（無 FR 依據）。

### 2.2 輸出：EvidenceStance（ADR-004 附錄 A，每筆分類一個物件）

每筆帶共同信封（`id`、`version`、`schema_version`、`project_id`、`created_by`＝`module:DIRC`、`created_at`、`sensitivity`、`review_flag`）。輸出包＝`run_id`、`evidence_stances[]`、`model_call_records[]`。

| 欄位 | 型別 | 必填 | 規則 |
| --- | --- | --- | --- |
| `run_id`、`kickoff_ref` | id、ref | 是 | 與輸入一致 |
| `evidence_stances[].evidence_ref` | ref<Evidence> | 是 | 必須是本專案可用、未撤回的證據 |
| `evidence_stances[].stance` | enum{support, oppose, unknown} | 是 | 三選一；每筆證據恰好一筆分類（互斥，FR-DIRC-01 的假設解讀） |
| `evidence_stances[].rationale` | text | 是 | 一句話理由，非空 |
| `evidence_stances[].origin` | enum | 是 | 固定 `ai_observation`；畫面標「AI 分類」 |
| `model_call_records[]` | ModelCallRecord | 是 | 同附錄 A；demo `route=onprem`＝本機小模型（假設） |

**禁止欄位**：`outcome`、`recommended_outcome`、`decision`、`hypothesis_status`。

範例：[`evals/data/DIRC-output-good.json`](../../evals/data/DIRC-output-good.json)。

---

## 3. 提示詞約束（給實作者）

1. 只能分類輸入清單中的證據，`evidence_ref` 只填輸入中的 ID；每筆證據都要分類，而且只分一次。
2. 證據不足以判斷，或與方向無關、互相矛盾時，一律歸 `unknown`，不要硬分。
3. 每筆附一句 `rationale`，只根據該筆證據內容。
4. 不輸出任何方向建議或決策；不評論假設是否成立。
5. 只輸出符合 §2.2 的 JSON。

---

## 4. 自動斷言與降級行為

檢查器：[`evals/checks/DIRC-check_output.py`](../../evals/checks/DIRC-check_output.py)。

| ID | 層級 | 斷言 | 對應 |
| --- | --- | --- | --- |
| D1 | 逐筆 | 證據 ID 存在於本專案，且可用、未撤回 | FR-DIRC-01（帶證據 ID 與來源）；FR-CORE-15 |
| D2 | 逐筆 | 同一證據只被分類一次 | FR-DIRC-01 互斥（假設） |
| D3 | 逐筆 | `stance` 為三值之一 | FR-DIRC-01 |
| D4 | 逐筆 | `rationale` 非空 | 讓 PM 覆核分類 |
| D5 | 逐筆 | `origin=ai_observation`；`kickoff_ref`、`run_id` 與本次一致 | AI 輸出須標示 |
| S1 | 整份 | 每筆可用證據都有分類 | FR-DIRC-01 |
| S2 | 整份 | 不含禁止欄位 | FR-DIRC-02、07（決策屬 PM） |
| S3 | 整份 | 有 ModelCallRecord 且 `route` 合法 | NFR-03、FR-CORE-13 |

**降級行為**（畫面）：

- 證據存在但分類不通過（D2~D5）：放進「未知」欄，標「AI 分類未通過檢查」並顯示原因。這樣三欄仍然互斥，PM 不會漏看任何一筆。
- 漏分類（S1）：放進「未知」欄，標「AI 未分類」。
- 證據不存在（D1）：**不顯示**（沒有東西可回查），只寫進檢查紀錄；已撤回的證據不得出現在支持或反對欄。
- 夾帶決策欄位（S2）：畫面忽略該欄位，不得顯示為建議。
- 降級標示只記在檢查紀錄，不寫回資料物件。結束碼：`0` 通過、`1` 有降級、`2` 輸入格式錯（整份視同失敗，畫面只列證據、不分類，PM 仍可手動決策）。

---

## 5. Demo 單一路由假設

與 T04 相同：只用去識別化種子資料（虛構的「社區長者共餐預約」專案，受訪者以 I1~I6 代號）；只走一條模型路徑，記在 ModelCallRecord；地端一律標「假設」。種子的用量數字是示意值。

---

## 6. 指標

| 指標 | 真值來源 | 評估方式 | demo 門檻 | production 門檻 |
| --- | --- | --- | --- | --- |
| **AI-DIRC-01** 與研究員一致率 | [`evals/data/DIRC-researcher-labels.json`](../../evals/data/DIRC-researcher-labels.json)：UX 研究員**先**獨立判定（虛構），不取自任何模型 | 一致數 ÷ 研究員已判定的可用證據數；只計 D2 通過的分類；另報三類筆數與樣本量 | 能算出並顯示數值、樣本量與三類筆數；**不設通過值**（種子：4/5，n=5） | 待確認（Q-001） |
| **AI-DIRC-02** 可回查來源比例 | 本專案 Evidence 清單 | 帶有效（存在、可用、未撤回）證據 ID 且有 `source_uri` 的分類數 ÷ AI 給出的全部分類數 | **100%**（合格種子必須 6/6；錯誤種子必須被抓到 6/8） | 待確認（Q-001）；PRD §2.1 的 100% 針對正式交付，不直接套用 |

> 種子下的 80% 是種子的設計結果，用來展示算法，不是模型品質，不得引用為成效。
>
> **評估切分**：SRS 要求「資料切分在來源層級」。demo 不調參，所以沒有切分；若之後要調提示詞，調參與評估須用不同的 `source_id`（例如不同受訪者）。

### 6.1 實際跑過的驗證（2026-12-21）

```
python evals/checks/DIRC-check_output.py evals/data/DIRC-input.json evals/data/DIRC-output-good.json evals/data/DIRC-researcher-labels.json
→ 6 筆通過；AI-DIRC-02 6/6；AI-DIRC-01 4/5（n=5）；exit 0

python evals/checks/DIRC-check_output.py evals/data/DIRC-input.json evals/data/DIRC-output-bad.json
→ ev-01 重複分類、ev-03 非法 stance、ev-05 無理由、ev-99 不存在、ev-07 已撤回皆降級；S1 抓到 ev-06 漏分類；S2 抓到 recommended_outcome；AI-DIRC-02 6/8；exit 1
```

Windows 主控台若出現亂碼，先設 `PYTHONIOENCODING=utf-8`。**未驗證**：未接真實模型輸出；`source_uri` 只檢查存在，未檢查能否開啟。

---

## 7. 待確認

| # | 事項 | 找誰 |
| --- | --- | --- |
| 1 | ~~EvidenceStance 收進附錄 A~~：**已完成**（17b1dc3）。分類對象 `kickoff_ref` 已確認（e69a0f5）。一份設定有多條假設時的逐條分類，記為附錄 A.9 第 7 項，延後 | — |
| 2 | ~~`source_id`~~：**已收**，選填、假名鍵、標假設 | — |
| 3 | 「分類由 AI 做」與三類互斥都是 SRS 的假設（Q-001） | PM→使用者 |
| 4 | AI-DIRC-01、02 的正式門檻（Q-001） | PM→使用者 |
