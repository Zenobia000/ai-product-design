# CMPR 複測對照擴充端點草案（F14）

> **版本:** v0.1 草稿 | **任務:** T103 | **語域:** L3（工程）
>
> **依據與權威**：
> * 需求：[04-CMPR SRS v0.2](../18_srs/04-CMPR-v1-v2-comparison-decision.md) FR-CMPR-13～20、[BDD 26](../03_bdd/features/26-retest-comparison-extended.feature)、PRD US-026。
> * **既有草案**：[CMPR-api-draft](./CMPR-api-draft.md)（CMPR-1，已實作）。本檔**不改它**，也不改既有端點與欄位：下列全是**新增的唯讀端點**，掛在既有的 `…/comparisons/{comparison_id}` 之下；`result`、`delta`、`retest_rate` 等判定欄位**一字不動**。
> * 資料來源：`TestSession`（[RPRT-api-draft](./RPRT-api-draft.md) §2.1，**提議物件**）、`Issue`／`Judgment`（TRIA）、片段（[CLIP-api-draft](./CLIP-api-draft.md)）。
> * AI 輸出：[AI 規格 F14](../ai/scope-expansion-ai-specs.md)（程式分類；說明文字沿用 RPRT 機制）。
>
> **狀態**：**只有草案**，程式未動。CMPR-1 已實作且已整合；**本擴充不得改變 CMPR-1 的判定行為**（FR-CMPR-19 的回歸測試）。路徑與狀態碼是 CMPR 擴充的提議。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| X1 | **新增指標只作參考，不參與達標判定**：平均花費時間、求助次數、感受分數及其差值都不改變 `result`；判定只看完成率、樣本與可比性（Q-002） | PRD US-026；FR-CMPR-19 |
| X2 | 新增端點**全部唯讀**，不寫任何物件；`Comparison` 與 `Decision` 的寫入仍只走既有端點 | 本檔 |
| X3 | 資料只含**真人**場次（`TestSession`，R6）；AI 人設與內測不計入任何指標 | FR-CMPR-20(a)；FR-SYNT-05 |
| X4 | 指標缺值顯示 `null`（畫面「未記錄」），**不補 0**；缺值不影響其他指標與判定 | FR-CMPR-13 |
| X5 | 平均花費時間＝完成者完成任務所花時間的平均；求助＝研究員記錄的求助次數，附「k／n 位求助過」；感受＝任務後 1～5 自評平均附人數。**PM 決定 2026-12-21，仍標假設** | PM 決定（假設） |
| X6 | 問題變化以**研究員確認的卡住人數**分類：v1>0∧v2=0＝`resolved`；v1>0∧v2>0＝`persisting`（變少仍是）；v1=0∧v2>0＝`new`；兩輪皆 0 不列。兩輪是不是同一問題＝研究員標記卡住時選的 `Issue` 是否相同 | FR-CMPR-15；SRS §6.2 #14 |
| X7 | 精華片段只顯示**已核可**（FR-CLIP-04）且**已遮蔽**（FR-CLIP-18，問 CLIP）的片段；AI 建議的剪輯不直接當精華片段 | FR-CMPR-17 |
| X8 | 場次紀錄彙總與研究員在 `Comparison.rounds` 填的完成數、有效嘗試數不一致時**只提示不改判定**；判定仍用研究員填的值（CMPR-1 已實作） | FR-CMPR-20(b)；SRS §3.2 |
| X9 | **demo 不分角色**；他案成員 404 | 已決 |

路徑前綴：`/api/v1/projects/{project_id}/comparisons/{comparison_id}`。對照不存在或不屬本專案：`404 not_found`。

---

## 2. 端點

### 2.1 多項指標對照（FR-CMPR-13、14、19、20）

`GET …/metrics`

```
{
  "result": "met"|"not_met"|"undeterminable",     // 照抄 Comparison.result，本端點不重算、不影響
  "reference_only": ["avg_duration_s","help","feeling"],   // 明示哪些只作參考
  "rounds": [
    {"round_ref", "role": "baseline"|"retest",
     "valid_attempts": m, "completed": k,
     "completion": {"numerator": k, "denominator": m, "percent": 66.7},
     "avg_duration_s": 135 | null,
     "help": {"total": 7, "k": 3, "n": m} | null,
     "feeling": {"avg": 3.4, "n": 5} | null,
     "source": "test_sessions" | "none"}
  ],
  "deltas": {                                       // 複測 − 初測；方向以文字給前端用
    "completion_pp": 12.5,
    "avg_duration_s": -105, "help_total": -3, "feeling_avg": 0.6
  },
  "delta_text": {"avg_duration_s": "少 1:45", "help_total": "少 3 次", "feeling_avg": "高 0.6 分"},
  "consistency": {"matches_entered": true,
                  "entered": {"completed": k, "valid_attempts": m},
                  "aggregated": {"completed": k, "valid_attempts": m}}
}
```

- `deltas` 與 `delta_text` 可由兩輪資料重算（FR-CMPR-14）；方向用文字（「少 1:45」），不只靠顏色。
- 某輪沒有 `TestSession`：該輪新增指標全為 `null`、`source="none"`，完成率判定照舊（FR-CMPR-20(c)）。
- `consistency.matches_entered=false` 時前端顯示提示與兩組數字；**不改 `result`**（X8）。
- 回歸要求：改動任一新增指標的來源資料（`TestSession` 的 `duration_s`、`help_count`、`feeling_score`），重新讀取 `GET …/comparisons/{id}` 的 `result`、`result_reasons` **不變**。

### 2.2 問題變化（FR-CMPR-15、16）

`GET …/issue-changes`

```
{ "items": [
    {"issue_ref": {id,version}, "title",
     "change": "resolved" | "persisting" | "new",
     "baseline_stuck": {"n": 4, "m": 6}, "retest_stuck": {"n": 0, "m": 6},
     "text": "卡住的人數 4 → 0",
     "evidence_refs": [...],                        // new、persisting 附證言
     "jump_targets": [{"session_id","at_ms","playable":true|false}]}
  ],
  "new_count": 2,                                  // 決策區提醒「複測出現 n 個新問題」
  "affects_result": false }                        // 固定 false：新出現不改判定
```

- 卡住人數只計研究員確認者（X6）；兩輪都沒有的問題不列。
- `new` 不自動改變 `result`；既有 `[PARTIAL]` 語意（達標但有新問題）由既有端點的狀態呈現，本端點只提供 `new_count`（FR-CMPR-16）。
- 既有 `GET …/comparisons/{id}` 的回應建議**加一個推算欄位** `new_issue_count`（讓決策區提醒不必多打一次請求）：這是對 CMPR-1 的**加欄位**，需 CMPR 擁有者同意，列入 §4 D2。

### 2.3 精華片段（FR-CMPR-17、18）

`GET …/highlights`

```
{ "items": [
    {"issue_ref", "change": "persisting"|"new",
     "clips": [{"clip_ref", "state": "APPROVED"|"DELIVERABLE", "masked": true,
                "playable": true, "session_id", "at_ms"}],
     "empty_reason": null | "no_approved_clip" | "session_unmasked" | "suggestion_failed"}
  ] }
```

- 規則：某問題的精華片段＝**已核可且已遮蔽**、且 `quote_ref` 屬該問題判定所引用的證據的片段（X7）。
- `empty_reason`：`no_approved_clip`（尚無已核可片段，前端導向 CLIP 核可）、`session_unmasked`（來源場次還沒遮蔽完，用 CLIP `unmasked_clips` 判斷）、`suggestion_failed`（AI 剪輯建議失敗）。**不影響完成率判定與決策**（FR-CMPR-18）。
- 不回影音內容，只回參照；播放走受控串流（CLIP D2 待確認）。

`POST …/highlights/suggest`

- 對「仍存在」與「新出現」的問題中**還沒有已核可片段**者，批次要 AI 建議剪輯起訖（每個問題一個 `suggest_clip` 節點，見 [CLIP-api-draft](./CLIP-api-draft.md) §5.3）；`202 run`；人**仍須**在 CLIP 核可後才會出現在 `highlights`。
- 部分失敗：run `PARTIAL`，`failures[]` 逐問題列；`available_actions`：`retry`（只重跑失敗的節點）、`manual`（由研究員在 CLIP 手動建立片段，`POST …/clips`）；失敗畫面文字「精華片段沒剪成。資料還在原地，沒有外送。」；失敗通知發起人（CORE-3 §7）。
- 冪等：任務層鍵（`project_id`＋`suggest_clip`＋排序後 `input_refs`）；重複送出回既有 run。

---

## 3. 與 SRS／BDD 的對照

| FR | 端點 | BDD 26 Scenario | 切片 |
| --- | --- | --- | --- |
| FR-CMPR-13、14 | §2.1 | 對照多項指標 | CMPR-6 |
| FR-CMPR-19 | §2.1 回歸要求；`result` 照抄 | 新增指標只作參考，不改變判定 | CMPR-6 |
| FR-CMPR-20 | §2.1 `rounds[].source`、`consistency` | Background（兩輪真人測試都已完成） | CMPR-6 |
| FR-CMPR-15、16 | §2.2 | 問題依兩輪結果標示變化 | CMPR-7 |
| FR-CMPR-17、18 | §2.3 | 附精華片段 | CMPR-8 |

---

## 4. 待確認與差異（回報用）

| # | 項目 | 狀態 |
| --- | --- | --- |
| D1 | `TestSession` 物件 A.12 沒有（RPRT D1）；若架構師選「在 `RoundResult` 加手填欄位」，§2.1 的資料來源與 §2.2、§2.3 的卡住人數仍需要逐位標記，需重寫 | 缺口，待架構師 T101 |
| D2 | 對既有 `GET …/comparisons/{id}` 加推算欄位 `new_issue_count`（加欄位，不改既有欄位）；CMPR-1 已整合，需擁有者同意 | 待確認 |
| D3 | 新增指標三項定義：PM 已決（2026-12-21，仍標假設）；感受量尺是否即設計稿的量尺待 UX | 已決（假設） |
| D4 | 判定是否改以 `TestSession` 彙總為來源（會改變已完成的 CMPR-1 行為）；本檔不改 | 待 PM |
| D5 | 精華片段「自動剪成」與 CLIP「AI 建議、研究員核可才成立」：本檔以 CLIP 為準；畫面規格 C1 文案需 UIUX 對齊 | 分歧（回報 UIUX） |
| D6 | 兩輪是不是同一問題的對應：本檔用「選同一個 `Issue`」；若需要對應或合併紀錄，需架構師 | 待確認 |
| D7 | BDD 缺口：精華片段不可用、失敗；資料來源與不一致提示 | 缺口（回報 PM／T100） |
