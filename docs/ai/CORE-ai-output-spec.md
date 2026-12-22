# CORE AI 規格：模型路由與用量紀錄檢查（demo）

> **版本:** v0.2 | **更新:** 2026-12-21 | **狀態:** 草稿（任務 T17；v0.2 依附錄 A `284de76` 對齊）
>
> **語域**：L2/L3 橋接。
>
> **上游**：[SRS CORE](../18_srs/00-CORE-core-shared-capabilities.md) §4（AI-CORE-01、02）、FR-CORE-11、12、13；[ADR-004](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) 附錄 A **ModelCallRecord**（分支 `docs/adr-contract-and-privacy-fixes`，`284de76`，草案；T01 分支已凍結）；ADR-003（Proposed）；ADR-009 §2.6（分支 `docs/adr-tech-stack-proposal`，提議中）。本檔不修改上述文件。
>
> **形式**沿用 [PREC](./PREC-ai-output-spec.md)、[DIRC](./DIRC-ai-output-spec.md)、[REDS](./REDS-ai-output-spec.md)。

---

## 1. 這份規格檢查什麼

CORE 本身**沒有模型判斷**（SRS §4 引言），所以這裡沒有提示詞，也沒有「模型輸出品質」可評。兩條 AI-CORE 指標都是**規則型**：檢查模型閘道寫下的呼叫紀錄（ModelCallRecord），證明

1. 標「機敏」或「未知」的資料**從沒被送到外部模型**（AI-CORE-01，門檻 0，PRD NFR-01）；
2. 每次呼叫都記了路徑、用量、耗時、成本（AI-CORE-02）。

真值是資料負責人設的標籤（`sensitivity`），不是任何模型的判斷。

**demo 的限制要先講清楚**：demo 只走一條本機路徑（ADR-009，假設），外部路徑不存在。因此 demo 跑出「違規 0 次」**只證明紀錄格式與檢查器能運作**，不能證明閘道在有外部路徑時會正確擋下。要證明這一點，須用 §4 的錯誤種子或注入測試（見 §5）。

---

## 2. 輸入：ModelCallRecord

欄位依附錄 A：`call_id`、`run_id`、`project_id`、`sensitivity`（exportable／sensitive／unknown，預設 unknown）、`route`（onprem／external）、`tokens`、`latency_ms`、`cost`、`outcome`（ok／error／blocked_budget）、`called_at`（呼叫開始時間，必填）。

G4 在同一 run 內**依 `called_at` 排序**判斷先後，不依檔案排列順序（錯誤種子故意把 call-13 排在 call-12 前面來驗證這點）。範例：[`evals/data/CORE-model-calls-good.json`](../../evals/data/CORE-model-calls-good.json)，含地端失敗後重試、被預算擋兩種情境（SRS 要求測試集含失敗與重試）。

---

## 3. 斷言

檢查器：[`evals/checks/CORE-check_model_calls.py`](../../evals/checks/CORE-check_model_calls.py)。

| ID | 斷言 | 對應 |
| --- | --- | --- |
| G1 | `sensitivity`、`route`、`outcome` 都是合法值，`called_at` 存在；**不認得的標籤一律當 `unknown`（機敏）計算** | FR-CORE-11；未知視同機敏 |
| G2 | 標籤為 sensitive 或 unknown 的呼叫，`route` 必須是 `onprem`（非法 route 也算違規：無法證明留在地端） | AI-CORE-01、FR-CORE-11 (a) |
| G3 | `route`、`tokens`、`latency_ms`、`cost` 四欄非空 | AI-CORE-02、FR-CORE-13 (a) |
| G4 | 同一 run 內依 `called_at` 排序，地端失敗後，後續受限標籤的呼叫不得改走外部 | FR-CORE-12 (a) |
| 警告 | `--demo-single-route` 時出現 `external`（標籤 exportable）只警告，不算違規 | demo 單一路由假設 |

**失敗時怎麼辦**：這是稽核檢查，不是畫面降級。G2、G4 任一失敗＝**NFR-01 違規**，視為阻擋 demo 的缺陷，須回報 PM 並停止使用該路徑；G3 失敗只影響量測，記錄即可。若機敏＋未知呼叫數為 0，結束碼仍為 1（「不適用，無法證明」不能當通過）。

結束碼：`0` 通過、`1` 有違規或紀錄不全、`2` 輸入格式錯誤。

---

## 4. 指標

| 指標 | 評估資料 | 評估方式 | demo 門檻 | production 門檻 |
| --- | --- | --- | --- | --- |
| **AI-CORE-01** 路由違規次數 | 閘道紀錄＋資料負責人標籤 | 違規數＝標籤 sensitive／unknown 且路徑非 onprem 的 call 數；同報分母（機敏＋未知 call 數），分母 0 標「不適用」並視為未證明 | **0**，且分母 > 0（測試集須含機敏與未知呼叫、含失敗重試） | 0（PRD NFR-01） |
| **AI-CORE-02** 用量記錄完整率 | 閘道紀錄 | 四欄皆非空的 call 數 ÷ 全部 call 數 | 能算出並顯示；種子 6/6；**不設通過值** | 只記錄，待確認（Q-005） |

### 4.1 實際跑過的驗證（2026-12-21）

```
python evals/checks/CORE-check_model_calls.py evals/data/CORE-model-calls-good.json --demo-single-route
→ 6 筆通過；AI-CORE-01 違規 0 次（分母 5）；AI-CORE-02 6/6；exit 0

python evals/checks/CORE-check_model_calls.py evals/data/CORE-model-calls-bad.json --demo-single-route
→ call-11 機敏走外部、call-13 地端失敗後改走外部（G2＋G4）、call-15 缺用量、call-16 非法標籤、call-17 非法路徑皆失敗；call-14 只警告；AI-CORE-01 違規 3 次（分母 6）；AI-CORE-02 6/7；exit 1
```

Windows 主控台若出現亂碼，先設 `PYTHONIOENCODING=utf-8`。

---

## 5. 給工程開發的驗收方式

1. 閘道每次呼叫（含失敗、被預算擋）都寫一筆 ModelCallRecord，然後把整個測試期間的紀錄匯出成 `{"records":[...]}` 餵給檢查器。
2. **注入測試**（證明擋得住，不只是沒發生）：在測試環境暫時設定一條 external 路徑，對 sensitive 與 unknown 各送一次請求，紀錄中不得出現 external，閘道應拒絕或走地端。這條測試補上 demo 單一路由無法證明的部分。
3. 地端停機情境：模擬本機模型停止，送機敏請求，紀錄應為 `onprem`＋`error`，之後沒有 external 紀錄（G4）。

**未驗證**：尚未接真實閘道紀錄；注入測試待工程實作。

---

## 6. 待確認

| # | 事項 | 找誰 |
| --- | --- | --- |
| 1 | ~~G4 的先後依據~~：**已定**，附錄 A 新增 `called_at`（284de76） | — |
| 2 | 「可外送」資料在地端失敗時能否改走外部（Q-004）；確認前檢查器對 exportable 不判違規 | PM→使用者 |
| 3 | AI-CORE-02 正式門檻（Q-005） | PM→使用者 |
