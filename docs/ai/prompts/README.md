# 提示詞樣板（demo）

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿（任務 T22）
>
> **讀者**：工程開發（搬進模型閘道與 Worker）。這裡是規格與樣板，不是產品程式碼。
>
> **上游**：[PREC](../PREC-ai-output-spec.md)、[DIRC](../DIRC-ai-output-spec.md)、[DLVR](../DLVR-ai-output-spec.md) 的輸出規格與提示詞約束；ADR-004 附錄 A（`docs/adr-contract-and-privacy-fixes`）。

## 1. 檔案

| 模組 | system | user | 變數（`string.Template` 的 `$名稱`） |
| --- | --- | --- | --- |
| PREC AI 預檢 | `PREC.system.txt` | `PREC.user.txt` | `prototype_version`、`authorized_scope`、`trace` |
| DIRC 證據立場分類 | `DIRC.system.txt` | `DIRC.user.txt` | `hypotheses`、`evidence`、`evidence_count` |
| DLVR 交付草稿 | `DLVR.system.txt` | `DLVR.user.txt` | `decision_outcome`、`decision_reason`、`issues`、`evidence` |
| GUIDE AI 管家（引導／修改建議） | `GUIDE.system.txt` | `GUIDE.user.txt` | `mode`、`role`、`user_message`、`state`、`refs`、`routes`、`extra`（候選下一步或要修改的草稿） |
| GUIDE 拒絕分類 | `GUIDE_CLASSIFY.system.txt` | `GUIDE_CLASSIFY.user.txt` | `user_message` |
| ONPR 地端機敏分析 | `ONPR.system.txt` | `ONPR.user.txt` | `task`、`paragraphs`（`資料ID#段落號：內容`） |

變數怎麼從資料物件填出來、schema 怎麼產生，**以 [`evals/run_eval.py`](../../../evals/run_eval.py) 的 `*_prepare` 函式為參考實作**。

## 2. 三個設計原則（工程搬移時請保留）

1. **模型只產生它該判斷的欄位，其餘由 Worker 補。** 共同信封、`run_id`、`origin`、版本號、`review_status`、`is_formal`、ModelCallRecord 都不交給模型。所以模型「越權填欄位」這類錯誤在結構上就不會發生。參考實作見 `*_assemble`。
2. **引用限制在輸入的 ID 內，靠 schema 強制，不只靠提示詞。** 每次呼叫依輸入動態產生 JSON schema，把 `trace_step_ids`、`evidence_id`、`issue_id`、`evidence_ids` 設成 `enum`（只列輸入中的 ID）。Ollama 的結構化輸出會在解碼時套用 schema，模型無法寫出清單外的 ID。
   - PREC 的 enum 只列 `result=ok` 的步驟，被擋或逾時的步驟根本選不到。
   - **例外**：DLVR 內文中的 `[ev:ID]` 是自由文字，schema 管不到，由檢查器 L5 把關；版本號由 Worker 依輸入補上（未知 ID 不補版本，讓檢查器抓）。
3. **狀態由 Worker 判定，不採模型自報。** PREC 的 `status` 與 `incomplete_steps` 依 trace 計算（PREC 規格 R1、R2）。

## 3. 失敗時

- 模型呼叫失敗、輸出不是 JSON、或不符 schema：整份視同 `ERROR`，畫面顯示原因並提供重試或改人工；**不改走其他模型路徑**（ADR-003）。
- 通過 schema 但檢查器不通過：依各模組規格降級顯示。

## 4. 未驗證

- 這些提示詞**還沒有在任何真模型上跑過**（沒有展示機）。措辭、few-shot 範例是否需要，要等第一次實測（[`evals/README.md`](../../../evals/README.md) §3）再調整。
- PREC 目前只給文字 trace，沒有截圖；截圖如何放進訊息（多模態格式）待 ADR-007 與實測確認。
