# DLVR AI 輸出規格與種子資料檢查（demo）

> **版本:** v0.2 | **更新:** 2026-12-21 | **狀態:** 草稿（任務 T17；v0.2 依附錄 A `284de76` 對齊）
>
> **語域**：L2/L3 橋接。
>
> **上游**：[SRS DLVR](../18_srs/05-DLVR-deliverables-export.md) §3（FR-DLVR-01~06）、§4（AI-DLVR-01~03）；[ADR-004](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) 附錄 A **Deliverable**、**RequirementItem**、**Decision**（分支 `docs/adr-contract-and-privacy-fixes`，`284de76`，草案；T01 分支已凍結）。本檔不修改上述文件。
>
> **形式**沿用 [PREC](./PREC-ai-output-spec.md)。

---

## 1. AI 在 DLVR 做什麼、不做什麼

- **做**：依一筆「採用」決策和它的證據，產生三份草稿——主管摘要、決策報告、需求草稿（FR-DLVR-01~03）。每份都是「未審核」，給 PM 編輯。
- **不做**：不把草稿標成已審核；不把需求項標成正式（正式需求須帶證據與核可決策，且經 PM 審核，FR-CORE-04、FR-DLVR-04）；不引用已撤回的證據（FR-CORE-15）。

DLVR-1 的 AI 風險：交付物是要給主管和客戶看的，**一句沒有證據的話**被當成研究結論帶出去，代價最高。檢查器能抓「引用了不存在或已撤回的證據」，也能抓「證據裡沒有的數字」（L10）；但**抓不到「整句沒標引用」或「數字照抄但語意誇大」**——這部分只能靠研究員抽樣（AI-DLVR-03）。

---

## 2. 輸出結構

### 2.1 輸入

`project_id`、`run_id`、`adoption_decision`（Decision，`decision_type=adoption`、`outcome=adopt`）、`approval_decision`（方案核可，供需求項的 `decision_ref`）、`issues[]`、`evidence[]`（`kind`＝human_observation、survey_response 等；兩者都算可用真人證據，使用者決定 a、`privacy_status`＝sanitized；只送未撤回、可用的給模型，撤回的仍放在輸入中供檢查器辨識）、`prototype_versions[]`。

### 2.2 輸出

輸出包＝`run_id`、`deliverables[]`、`model_call_records[]`。

**Deliverable**（附錄 A）：共同信封（`created_by`＝`module:DLVR`）＋

| 欄位 | 規則 |
| --- | --- |
| `doc_type` | exec_summary、decision_report、requirements **三種各一份** |
| `source_decision_ref` | 等於本次採用決策（id＋version） |
| `origin` | 必為 `ai_draft`；第一版定下後跨版本沿用，PM 編輯不改它 |
| `body` | Markdown。**每句事實性陳述後以 `[ev:<證據ID>@<版本>]` 標引用**（附錄 A 定案）；匯出時確定性轉成註腳，同版重匯出逐字相同 |
| `review_status` | 必為 `unreviewed` |
| `requirements[]` | 僅 requirements 類，至少一項 |

**RequirementItem**（附錄 A）：`item_id`、`issue_ref`、`evidence_ids`（必須是該 Issue 的證據子集，且未撤回）、`decision_ref`、`is_formal`（**草稿必為 false**）。

畫面的「AI 草稿」標示由 `origin` 與 `review_status` 共同決定（附錄 A），不從 `created_by` 推導——PM 編輯後的新版 `created_by` 會變成人。

範例：[`evals/data/DLVR-output-good.json`](../../evals/data/DLVR-output-good.json)。

---

## 3. 提示詞約束（給實作者）

1. 只根據輸入的決策、問題與證據寫；每句事實性陳述後標 `[ev:證據ID@版本]`，ID 與版本只能來自輸入。
2. 沒有證據支持的推測（例如「預期轉換率提升」）要嘛刪掉，要嘛寫成「待驗證」並不標引用。
3. 數字只能照抄決策理由或證據內容裡出現的，不得計算、換算百分比、四捨五入或推估；要表達變化就照抄兩個原始數字（檢查器 L10）。
4. 三份各產生一份；`review_status` 一律 `unreviewed`，需求項 `is_formal` 一律 `false`。
5. 主管摘要若要引用片段，只能引用已核可片段（FR-DLVR-01）——demo 的 CLIP 延後，**本輪摘要不引用片段**。

---

## 4. 斷言與降級行為

檢查器：[`evals/checks/DLVR-check_output.py`](../../evals/checks/DLVR-check_output.py)。

| ID | 層級 | 斷言 | 對應 |
| --- | --- | --- | --- |
| L1 | 整份 | 三種草稿都有 | FR-DLVR-01~03 |
| L2 | 整份 | 依據的決策 `outcome=adopt` | FR-DLVR-01 |
| L3 | 每份 | `source_decision_ref` 等於本次採用決策 | FR-DLVR-01 |
| L4 | 每份 | `review_status=unreviewed` 且 `origin=ai_draft` | FR-DLVR-04（人工把關） |
| L5 | 每份 | 內文引用都帶版本，且證據存在、未撤回、版本相符 | FR-CORE-15、AI-DLVR-03 的規則前置 |
| L6 | 每項需求 | `is_formal=false` | FR-CORE-04、FR-DLVR-04 |
| L7 | 每項需求 | `issue_ref` 存在 | FR-DLVR-03 |
| L8 | 每項需求 | `evidence_ids` 非空、存在、未撤回，且屬於該問題 | FR-CORE-04 |
| L9 | 每項需求 | `decision_ref` 存在 | FR-CORE-04 |
| L10 | 每份 | 內文數字（去掉引用、識別字如 `v4`／`P1`、清單編號後）都出現在決策理由或可用證據內容中，或是原型版本號 | 提示詞約束「數字只能照抄證據」；**啟發式**，同一數字出現在別處即放行 |
| S1 | 整份 | 有 ModelCallRecord（含 `called_at`） | NFR-03 |

**降級行為**：

- 不通過的草稿或需求項標「AI 草稿（未通過檢查）」與原因，**不刪除**；PM 仍可開啟編輯。
- 引用已撤回證據（L5、L8）：該句或該項標「待複核」，且這份草稿在 PM 處理前**不可匯出**（同 FR-CORE-15 的匯出阻擋）。
- 缺草稿類型（L1）：畫面顯示「未產生」，PM 可手寫。
- AI 自標的 `reviewed`／`is_formal=true` 一律不採用，存檔時改回 `unreviewed`／`false`。

結束碼：`0` 通過、`1` 有降級、`2` 輸入格式錯誤（不顯示草稿，PM 手寫）。

---

## 5. 指標

| 指標 | 真值／資料 | 評估方式 | demo 門檻 | production 門檻 |
| --- | --- | --- | --- | --- |
| **AI-DLVR-01** 需求草稿回查完整率 | 本專案物件（規則檢查，不用模型） | 四項皆可解析的需求項數 ÷ 需求項總數。四項＝問題（`issue_ref`）、版本（**本檔解讀**：該問題的 `prototype_version_ref` 存在）、測試證據（`evidence_ids` 存在且未撤回）、核可決策（`decision_ref`） | **100%**（合格種子 1/1；錯誤種子須被抓到，2/4） | 正式需求 100%（PRD §2.1）；草稿階段待確認（Q-006） |
| **AI-DLVR-02** 草稿人工修改率 | [`evals/data/DLVR-pm-edits.json`](../../evals/data/DLVR-pm-edits.json)（虛構） | PM 改過的需求項數 ÷ 需求項總數；另記摘要、報告是否被改 | 能算出並顯示；**不設通過值**，只作品質參考 | 只記錄，待確認（Q-006） |
| **AI-DLVR-03** 草稿無依據陳述率 | [`evals/data/DLVR-researcher-annotations.json`](../../evals/data/DLVR-researcher-annotations.json)：研究員逐句標註（虛構），不用模型 | 無法連回任何證據的陳述數 ÷ 抽樣陳述數；切分規則記在標註檔；以專案為抽樣單位 | 能算出並顯示樣本量；**不設通過值**（種子 1/6，故意放一句沒依據的推測，證明檢查器抓不到、只能靠人工） | 只記錄，待確認（Q-006）；抽樣數待確認 |

### 5.1 實際跑過的驗證（2026-12-21）

```
python evals/checks/DLVR-check_output.py evals/data/DLVR-input.json evals/data/DLVR-output-good.json evals/data/DLVR-pm-edits.json evals/data/DLVR-researcher-annotations.json
→ 三份與 req-01 通過；AI-DLVR-01 1/1；02 1/1；03 1/6（n=6）；exit 0

python evals/checks/DLVR-check_output.py evals/data/DLVR-input.json evals/data/DLVR-output-bad.json
→ L1 缺決策報告；del-exec 自標已審核、origin 冒充 human、引用 ev-99、已撤回的 ev-15 與不存在的版本 ev-21@9；del-req 依據錯的決策；req-11 自標正式、req-12 問題不存在、req-13 引用他題證據、req-14 無決策 ID；AI-DLVR-01 2/4；exit 1
```

Windows 主控台若出現亂碼，先設 `PYTHONIOENCODING=utf-8`。**未驗證**：未接真實模型輸出；AI-DLVR-02 只比對是否有編輯紀錄，未做文字差異（差異門檻同 REDS，待確認）。

---

## 6. 待確認

| # | 事項 | 找誰 |
| --- | --- | --- |
| 1 | ~~引用格式與匯出~~：**已定**（284de76）`[ev:<ID>@<版本>]`，匯出轉註腳、同版逐字相同；註腳轉換由工程實作，本檢查器不含 | — |
| 2 | ~~Deliverable origin~~：**已定**，新增 `origin`（human／ai_draft） | — |
| 3 | AI-DLVR-01 的「版本」本檔解讀為問題的原型版本；SRS 未定義 | PM |
| 4 | 三條指標的草稿階段門檻與抽樣數（Q-006） | PM→使用者 |
