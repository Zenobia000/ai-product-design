# RPRT 初測報告與真人場次紀錄端點草案（F13）

> **版本:** v0.1 草稿 | **任務:** T103 | **語域:** L3（工程）
>
> **依據與權威**：
> * 需求：[03-RPRT SRS](../18_srs/03-RPRT-first-test-report.md)（FR-RPRT-01～17）、[BDD 25](../03_bdd/features/25-first-test-report.feature)、PRD US-025。
> * 物件：`Issue`、`Judgment`、`Evidence`（[ADR-004 附錄 A.4](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)）、`Round`（A.2）、`TestPlan`（A.3）；**`TestSession`（歸 TRIA，只由研究員登錄，RPRT 與 CMPR 共用）、`ReportNarrative`（歸 RPRT，一輪一份）已定於 [ADR-004 A.12 第 20.1 點](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)**；欄位細節以本檔為草案。
> * 共通能力：[CORE 介面草案](./CORE-interface-draft.md)、[CORE-3 編排草案](./CORE-3-orchestration-api-draft.md)；片段與「已遮蔽」查詢見 [CLIP-api-draft](./CLIP-api-draft.md) §3.9；AI 觀察見 [SYNT-api-draft](./SYNT-api-draft.md)。形式比照 [CMPR-api-draft](./CMPR-api-draft.md)。
> * AI 輸出：[AI 規格 F13](../ai/scope-expansion-ai-specs.md)。
>
> **狀態**：**只有草案**，程式未動。**模組邊界：提議**。報告是**讀取時計算的視圖**（不另存統計）；只有說明文字另存。路徑與狀態碼是 RPRT 的提議。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| R1 | **demo 不分角色**：同專案成員都能登錄與查看；他案一律 404 | 已決（使用者 2026-12-21） |
| R2 | 報告的判定、卡住人數、排序、漏斗、熱點由程式在**讀取時**算，不存、不由人或 AI 改 | FR-RPRT-01；ADR-004 D6 |
| R3 | **判定的事前標準＝該輪開測時固定的計畫版本**（`Round.test_plan_ref`）；開測後改計畫不影響已固定的輪次 | CMPR A3；FR-RPRT-02 |
| R4 | 判定三態沿用 CMPR 命名：`met`／`not_met`／`undeterminable`；無法判定的原因 `result_reasons[]`：`insufficient_sample`（有效樣本不足 5 位；畫面與結果顯示「無法判定（人數不足）」，使用者 2026-12-21）、`no_threshold`（未設門檻）。**用整數比較**（完成數×10 > 有效嘗試數×7），不用浮點數 | 沿用 CMPR；門檻假設見 §7 D2 |
| R5 | 達標門檻（**已決，使用者 2026-12-21**）：初測門檻＝複測門檻，完成率嚴格大於 70%（剛好 70% 不算）、每輪至少 5 位有效樣本（5 位為 **PM 假設**）；**不加結構化欄位**，沿用 Q-002 的規則 | 已決 |
| R6 | `TestSession` 只能由人建立（`created_by`＝人），模組呼叫拒絕；AI 人設與內測**不能**登錄為場次、不計入有效嘗試 | FR-RPRT-15；FR-SYNT-05 |
| R7 | 「卡住」只計**研究員確認**者；系統可提「候選」但不計入卡住人數；候選規則不訂數字 | SRS 名詞；§6.2 #7 |
| R8 | 發現＝TRIA 判定為「支持」的問題；其他列 `pending_issues` | 畫面規格 Q1 |
| R9 | 真人結果與 AI 觀察分開回傳、各自標示；AI 觀察不計入卡住人數與完成率；低信心的 AI 觀察不出現在報告 | FR-RPRT-05、14 |
| R10 | 片段與逐字稿引文只回**已遮蔽**版本；是否已遮蔽一律問 CLIP（`unmasked_clips`），不自行判斷 | FR-RPRT-08；FR-CLIP-18 |
| R11 | 報告端點**沒有任何記錄決策或判定的動作**；未達標只提供下一步入口資訊（REDS） | FR-RPRT-16 |
| R12 | 建立 v1（場次紀錄）必須帶 `Idempotency-Key` | 已決（PM） |
| R13 | 數字只由程式算；說明文字只能照抄（DLVR L10 同規則）；含機敏資料的說明只走地端 | AI 規格 F13 |

路徑前綴：`/api/v1/projects/{project_id}`。

---

## 2. 物件形狀

### 2.1 TestSession（真人場次紀錄，**歸 TRIA**，只由研究員登錄；版本化；本節與 §3.1 暫存於此草案，路由歸 TRIA 模組，TRIA-api-draft 日後引用）

| 欄位 | 說明 | 寫入 |
| --- | --- | --- |
| 共同信封 | `created_by` 必須是人；`sensitivity`＝取自 `media_ref`／`transcript_ref`，缺則機敏（未知視同機敏） | — |
| `round_ref` | 所屬輪次（`ref<Round>`） | 一般 |
| `participant_label` | 受測者代號（不存真實身分） | 一般 |
| `task_ref` | 計畫的核心任務（索引或文字） | 一般 |
| `valid`、`completed` | 是否有效嘗試、是否完成（`completed` 為真時 `valid` 必為真） | 一般（研究員標記） |
| `duration_s`、`help_count`、`feeling_score` | 花費時間（秒，≥0，可空）、求助次數（≥0）、感受 1～5（可空） | 一般 |
| `events[]` | `{t_ms, kind(click／input／scroll／pause／navigate／abandon), screen_id, hotspot_id?, x?, y?}`；筆數上限待確認 | 一般（匯入或登錄） |
| `stuck_marks[]` | `{screen_id, hotspot_id?, at_ms, source(rule／human), confirmed_by?}`；**只有 `confirmed_by` 非空者計入** | 人 |
| `stuck_issue_refs[]` | 卡在哪些問題（`ref<Issue>`） | 人 |
| `key_moments[]` | `{km_id, kind(abandon／say_do_gap／other), at_ms, note, origin(rule／human／ai_suggested), confirmed_by?}`；`ai_suggested` 未確認不算 | 人／系統（規則的 `abandon`） |
| `media_ref`、`transcript_ref`、`live_session_ref` | 錄影、逐字稿、場次 | 一般 |

驗證：`feeling_score` 超出 1～5、負數、`completed` 且非 `valid` → `422 validation_failed`（`param` 指欄位）；`round_ref` 非本專案 → `reference_not_found`；引用 `SyntheticPersona`／`SyntheticTestRun` → `422`（R6）。

### 2.2 ReportNarrative（AI 說明文字，歸 RPRT，**一輪一份**，取代 `ReportSection`，版本化，`origin=ai_draft`）

| 欄位 | 說明 |
| --- | --- |
| `round_ref`、`input_refs[]` | 產生時的輸入版本（判定、證據、場次）；用於判斷是否過期 |
| `narratives[]` | `{finding_id, subject(human／ai_tester), text(≤120 字，含 [ev:ID@版本]), cited_ids[], key_moments[{clip_id, label, note}]}`；`subject=ai_tester` 的說明一律寫「AI 受測者」 |
| `run_id` | 產生它的 run（`task_type=report_narrative`，新 TaskType 提議） |

---

## 3. 端點

### 3.1 場次紀錄（FR-RPRT-15、09）

| 方法與路徑 | 說明 |
| --- | --- |
| `POST …/test-sessions`（需 `Idempotency-Key`） | 登錄一位真人場次 → `201`；同鍵同內容 `200`；同鍵不同內容 `409 version_conflict` |
| `POST …/test-sessions/{id}/versions` | 改欄位（含確認卡住、標記關鍵時刻），帶 `expected_prev_version`；`409 stale_version` |
| `GET …/test-sessions?round_id=` | 該輪各場次最新版（摘要） |
| `GET …/test-sessions/{id}?version=` | 單筆 |
| `POST …/test-sessions/{id}/stuck-marks/{index}/confirm` | 研究員確認一個卡住標記（把規則候選轉成已確認，記 `confirmed_by`）；＝寫新版本 |
| `POST …/test-sessions/{id}/key-moments`／`…/{km_id}/confirm` | 研究員新增關鍵時刻／確認 AI 建議的關鍵時刻（人，記 `confirmed_by`） |

規則：`abandon` 類關鍵時刻在 `events` 有 `abandon` 事件或任務未完成而結束時由規則自動帶入（`origin=rule`），不需人確認也算；`say_do_gap` 只有人標記或人確認 AI 建議後才算（FR-RPRT-09）。**沒有刪除端點**：更正＝新版本。

### 3.2 報告（FR-RPRT-01～05、16、17）

`GET …/rounds/{round_id}/report`

回應 `200 ReportOut`（全部為讀取時計算）：

```
{
  "round_ref": {id, version},
  "threshold": {"test_plan_ref": {id, version}, "defined_by": "user_id", "defined_at": "ts",
                 "rule": "rate_gt_0.70", "min_valid_samples": 5, "defined": true   // defined=false 只在該輪沒有固定的計畫版本時},
  "result": "met" | "not_met" | "undeterminable",
  "result_reasons": ["insufficient_sample" | "no_threshold" ...],
  "counts": {"valid_attempts": m, "completed": k},          // 附人數，不只百分比
  "rate": {"numerator": k, "denominator": m, "percent": 66.7},   // percent 僅顯示用
  "findings": [ {"finding_id": issue_id, "title", "stuck": {"n": 4, "m": 6},
                 "judgment_ref", "evidence_refs": [{id,version}], 
                 "clips": [{"clip_ref", "session_id", "at_ms", "playable": true|false, "reason"?}],
                 "ai_cross": "ai_also_listed" | "ai_not_found" | null } ],   // 依 stuck.n 由多到少，同數依 issue_id 遞增
  "pending_issues": [ {issue_id, title} ],                    // 尚未判定或非支持
  "ai_observations": [ {issue_id, label: "AI 觀察", found_by: "AI 受測者", ...} ],   // 只含高信心；與 findings 分開
  "key_moments": [ {session_id, km_id, kind, at_ms, confirmed} ],
  "sessions": [ {session_id, participant_label, completed, playable, reason?} ],
  "narrative": {"status": "none"|"fresh"|"stale", "ref"?},
  "state": "NOT_READY" | "READY" | "PARTIAL",
  "partial_reasons": [ "session_unmasked:{session_id}" | "narrative_failed" ... ],
  "next_step": {"kind": "submit_redesign", "enabled": true|false}   // 僅入口資訊，不記錄任何決策
}
```

- **判定規則**（R4、R5）：`valid_attempts < 5`（初測與複測都至少 5 位，使用者 2026-12-21，以 `TestSession` 的 `valid=true` 計） → `undeterminable`＋`insufficient_sample`；該輪沒有固定的計畫版本（事前標準缺漏）→ `undeterminable`＋`no_threshold`；否則 `completed×10 > valid_attempts×7` 為 `met`，其餘 `not_met`。`valid_attempts` 與 `completed` 取自該輪 `TestSession`（只含真人）。
- `NOT_READY`：該輪沒有任何已判定的問題 → 回 `200` 與 `state=NOT_READY`（不是錯誤）。
- 他案或不存在的輪次：`404 not_found`。
- `findings[].clips[].playable=false` 時 `reason` 為 `session_unmasked`（來自 CLIP 查詢）；其餘照常（FR-RPRT-08）。
- `ai_cross` 只在該輪有 SYNT 結果時出現（FR-RPRT-13）；不改排序與判定。

### 3.3 視覺化資料（FR-RPRT-06、07）

| 方法與路徑 | 說明 |
| --- | --- |
| `GET …/rounds/{round_id}/report/heatmap?screen_id=&kind=stuck\|clicks` | `{screen_id, cells[{hotspot_id, name, stuck_n, stuck_m, click_count}], summary_text, table_rows[], total_sessions}`；`stuck` 只計已確認卡住；只計真人場次；`summary_text` 是**樣板產生**的中文摘要（≤3 句，不經模型）；`table_rows` 供資料表替代（區域、點擊次數、卡住人數 `n／m`、佔比、對應問題） |
| `GET …/rounds/{round_id}/report/funnel` | `{steps[{screen_id, name, reached_n, reached_m}], summary_text, table_rows[]}`；各頁到達人數由 `events` 算 |

原型的畫面與可點處（`screens`、`hotspots`）缺漏時 → `422 prototype_not_testable`，說明缺什麼（人工提供原型的缺口，SYNT §6.2 #1）。

### 3.4 場次回看（FR-RPRT-08、10）

| 方法與路徑 | 說明 |
| --- | --- |
| `GET …/rounds/{round_id}/report/sessions` | 場次清單：標題、是否完成任務、`playable`（用 CLIP `unmasked_clips` 判斷） |
| `GET …/rounds/{round_id}/report/sessions/{session_id}` | `{media: {playback_ref, captions_ref(遮蔽後逐字稿), face_blur: true}, key_moments[], jump_targets[{finding_id, at_ms}]}`；**未遮蔽完時不回 `media`**，回 `playable=false` 與 `reason=session_unmasked`（`200`，不是錯誤）；影片不自動播放屬前端 |

`playback_ref` 是受控串流的參照（形式待確認，CLIP D2），**不是影音內容**，也不在日誌。

### 3.5 AI 說明文字（FR-RPRT-11、12）

| 方法與路徑 | 說明 |
| --- | --- |
| `POST …/rounds/{round_id}/report/narratives` | 產生說明（`202 run`；任務層冪等：`project_id`＋`report_narrative`＋排序後 `input_refs`）；含機敏資料只走地端；每個發現一段（每段一次呼叫） |
| `GET …/rounds/{round_id}/report/narratives/{id}?version=` | 讀取；回 `ReportNarrative` 加推算的 `stale`（`input_refs` 與目前判定、證據、場次版本不一致為 true） |
| `POST …/narratives/{id}/versions` | 研究員編輯（新版本，帶 `expected_prev_version`）；標「AI 草稿」直到人修改 |

檢查（`checks`，同 DLVR 檢查器做法）：數字與程式值 100% 一致；`[ev:ID@版本]` 屬本次輸入、無已撤回、帶版本；寫「AI 受測者」處與真人分開（AI-RPRT-01～03）。不合者整段丟棄，報告顯示「說明文字沒有產生」，統計照常（失敗行為，AI 規格 F13）。

---

## 4. 與 SRS 的對照（驗收追溯）

| FR | 端點 | 切片 |
| --- | --- | --- |
| FR-RPRT-01、02、17 | §3.2 `result`、`threshold`、`state` | RPRT-1 |
| FR-RPRT-15 | §3.1 | RPRT-1 |
| FR-RPRT-03、04、05、16 | §3.2 `findings`、`pending_issues`、`ai_observations`、`next_step` | RPRT-2 |
| FR-RPRT-06、07 | §3.3 | RPRT-3 |
| FR-RPRT-08、09、10 | §3.4、§3.1 key-moments、§3.2 `clips` | RPRT-4 |
| FR-RPRT-11、12、13、14 | §3.5、§3.2 `ai_cross`、`ai_observations`、`narrative` | RPRT-5 |

---

## 5. 失敗行為與錯誤碼

| 情境 | 結果 |
| --- | --- |
| 說明文字產生失敗（雲端或地端不可用、輸出不合 schema、逾時） | `Run` 為 `ERROR` 或 `PARTIAL`；報告 `state=PARTIAL`、`partial_reasons` 含 `narrative_failed`；`available_actions`：`retry`、`manual`；雲端失敗另有 `retry_onprem`（CORE-3 §4）；統計照常 |
| 場次未遮蔽完 | 該場 `playable=false`、`state=PARTIAL`、`partial_reasons` 含 `session_unmasked:{id}`；其餘照常 |
| 新錯誤碼 | 無新增；沿用 `validation_failed`、`reference_not_found`、`version_conflict`、`stale_version`、`not_found`、`prototype_not_testable`（SYNT 提議） |

---

## 6. 內部契約（不是 HTTP）

| 呼叫 | 說明 |
| --- | --- |
| `clip.unmasked_clips(clip_refs)` | 問 CLIP；報告不自行判斷「已遮蔽」 |
| `synthetic_tests.reportable(run_id)` | 問 SYNT 取高信心的 AI 觀察；報告不自己算信心 |
| `triage.supported_findings(round_id)` | 問 TRIA 取判定為支持的問題與其證據 |
| `TestSession` 聚合 | `aggregate(round_id) → {valid_attempts, completed, avg_duration_s, help_total, help_k, feeling_avg, feeling_n, stuck_by_issue}`；CMPR 擴充共用（見 [CMPR-extended-api-draft](./CMPR-extended-api-draft.md)） |

---

## 7. 待確認與差異（回報用）

| # | 項目 | 狀態 |
| --- | --- | --- |
| D1 | `TestSession` 歸 TRIA、`ReportNarrative` 一輪一份、`report_narrative` 已列：**已定**（A.12 第 20.1、19.8 點）；`TestSession` 同時是 CMPR 擴充的資料來源 | 已決 |
| D2 | 初測門檻已決（使用者 2026-12-21）：沿用 Q-002 規則，不加結構化欄位；`no_threshold` 只表示事前標準缺漏 | 已決 |
| D3 | 場次行為紀錄的來源（原型受測連結 `AccessLink` `prototype_session`、研究員手動登錄或種子匯入）；demo 暫以種子與手動，不宣稱自動蒐集 | 待確認 |
| D4 | 原型畫面與可點處缺漏（人工提供原型）；熱點圖與漏斗的前置條件 | 缺口（同 SYNT D2） |
| D5 | 「卡住」候選規則（重複點擊、停留）無來源，不訂數字 | 待確認 |
| D6 | 同數排序規則（問題 ID 遞增）為提議 | 提議 |
| D7 | `result` 命名沿用 CMPR（`met`／`not_met`／`undeterminable`）；SRS 的 `VERDICT_*` 是畫面狀態名，兩者一對一 | 備註 |
| D8 | BDD 缺口：樣本不足、未設門檻、漏斗、說明過期、說明失敗、未遮蔽場次 | 缺口（回報 PM／T100） |
