# INTV 真人主訪的 AI 副手端點草案（F11）

> **版本:** v0.1 草稿 | **任務:** T103 | **語域:** L3（工程）
>
> **依據與權威**：
> * 需求：[02-INTV SRS](../18_srs/02-INTV-interview-ai-copilot.md)（FR-INTV-01～13）、[BDD 23](../03_bdd/features/23-interview-ai-copilot.feature)、PRD US-023。
> * 物件：[ADR-004 附錄 A.12 第 4 點](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) `LiveSession`；規則 [ADR-013](../04_adr/ADR-013-live-interview-copilot.md)（全地端、兩份逐字稿、即時產物都是草稿）、[ADR-008](../04_adr/ADR-008-privacy-pipeline-and-media-processing.md)（`WS /api/v1/sessions/{id}/live`、審核閘門、受限制內容）。
> * AI 輸出：[AI 規格 F11](../ai/scope-expansion-ai-specs.md)。共通能力：[CORE 介面草案](./CORE-interface-draft.md)、[CORE-3 編排草案](./CORE-3-orchestration-api-draft.md)。
>
> **狀態**：**只有草案**，程式未動。**模組邊界：提議**。**demo：現場跑（展示機）＋錄製備援**（使用者 2026-12-21 更新：展示機 RTX 5060 Ti 16GB 會安裝地端語音辨識）；備援走同一條管線，差別見 SRS §1.2。路徑是 INTV 的提議。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| I1 | **demo 不分角色**，但「主訪者」是場次的資料欄位（`interviewer_id`）：**只有主訪者**能取得 AI 副手內容與（受控情況下）原文；其他本專案成員一律得到**旁聽檢視**。這由**伺服器依 `interviewer_id` 判斷**，不信任網址或參數（`?view=observer` 只是前端路由，不是授權） | ADR-013；FR-INTV-09 |
| I2 | 全地端、`sensitivity=sensitive` 固定且不可改；任何模型呼叫經閘道且 `route=onprem`；外部呼叫數為 0 | ADR-013 第 3 點；FR-INTV-07 |
| I3 | **遮蔽先於顯示與建議**：每段先過自動遮蔽才寫入 `masked_segments`；副手與旁聽只讀這一份；原文只在地端受控儲存，**不進資料庫文字欄、不進日誌** | ADR-013 第 1 點；FR-INTV-03 |
| I4 | 即時產物（遮蔽版逐字稿、提醒、建議）**型別上不能當證據**；結束後須走人工遮蔽審核（CLIP）才可能成為 `Evidence` | A.12 第 4 點；FR-INTV-06、10 |
| I5 | AI **沒有任何通往受訪者的輸出**；建議只給主訪者，「用這句」只是前端複製文字，不是 API | PRD US-023；FR-INTV-05 |
| I6 | `(session_id, seq)` 唯一；重送同段不重複 | A.12；FR-INTV-02、12 |
| I7 | 地端轉錄或副手不可用：訪談照常，不改走外部；副手區停用 | FR-INTV-08 |
| I8 | 即時通道**不走任務佇列**，也不適用心跳卡住判斷與佇列（那些適用場次結束後的 `media_transcribe`） | ADR-013 第 4 點；SRS §1.2 |
| I9 | 建立 v1 的場次必須帶 `Idempotency-Key` | 已決（PM） |
| I10 | **主訪者畫面預設遮蔽版；可「看原文」，按下留稽核紀錄（操作者、時間、場次、段落範圍；不含內容）**；其他成員不可 | 已決（使用者 2026-12-21） |

路徑前綴（REST）：`/api/v1/projects/{project_id}`；即時通道：`WS /api/v1/sessions/{session_id}/live`（ADR-008 已留）。

---

## 2. 物件形狀

### 2.1 LiveSession（A.12 第 4 點；非版本化、可更新的流程狀態）

| 欄位 | 說明 | 寫入 |
| --- | --- | --- |
| `session_id`、`project_id`、`round_ref` | 場次、專案、輪次 | 建立時 |
| `interviewer_id` | 主訪者（唯一可取得副手內容者） | 建立時（＝呼叫者） |
| `interviewee_label` | 受訪者代號（不存真實身分） | 建立時 |
| `interview_guide_ref` | 訪綱版本（`InterviewGuide`，歸 INTV，0→1 與 1→100 共用；ADR-004 A.12 第 20 點.1） | 建立時 |
| `status` | `live`／`ended`／`pending_review`／`reviewed` | 系統 |
| `media_asset_ref`、`transcript_ref` | 場次結束時產生的 `MediaAsset` 與 `Transcript`（raw 版段落只存在受控地端儲存；取代 `raw_audio_uri`、`raw_transcript_uri`，ADR-004 A.12 第 20 點.1）；`status`≠`live` 時有 | 系統 |
| `masked_segments[]` | `{seq, start_ms, end_ms, speaker, text, mask_count}`，追加；`(session_id, seq)` 唯一 | 系統（遮蔽後追加） |
| `copilot_hints[]` | `{hint_id, seq, kind(off_topic／suggestion), topic_id, text}`，標「AI 建議」；`text` 只存模型輸出的建議句，不存逐字稿內容 | 系統 |
| `consent_recorded_by` | 記錄受訪者同意的人（人） | 建立時（＝呼叫者）；同意形式待確認 |
| `source` | `{kind: "live"／"replay", replay_id?}`（**demo 提議欄位**，區分現場與錄製備援（備援切換條件待 AI科學家 T105d）） | 建立時 |

**推算**：`guide_progress`＝訪綱每題 `{question_id, covered}` 與「已問 k／n」，由 `covered_now` 累計（程式算，不採模型自報）。`has_unreviewed_hint_feedback` 等不存。

---

## 3. REST 端點

### 3.0 訪綱（`InterviewGuide`，FR-INTV-15）

- `POST …/interview-guides`（需 `Idempotency-Key`）：`{ "questions": [{question_id, section, text, hypothesis_ref?}], "source_refs": [...] }` → `201`；`origin=human`（人建立）；AI 草稿（`origin=ai_draft`）須人確認：`POST …/interview-guides/{id}/versions` 帶 `confirmed:true` 寫新版本，才可被場次載入。
- `POST …/interview-guides/{id}/versions`：改題目，帶 `expected_prev_version`；`409 stale_version`。
- `GET …/interview-guides`、`GET …/interview-guides/{id}?version=`。
- 場次建立時固定載入一個版本（§3.1）；0→1 的假設排進訪綱由人操作（T102 的 Hypothesis API）。

### 3.1 建立並開始場次

`POST …/interview-sessions`（需 `Idempotency-Key`）

- 請求：`{ "round_ref", "interview_guide_ref", "interviewee_label", "checklist": {"consent_signed": true, "recording_allowed": true, "local_asr_ready": true}, "source": {"kind":"replay","replay_id":"…"} }`。
- 規則：`checklist` 三項**必須全為 true**，否則 `422 validation_failed`（`param` 列出未勾項）；`consent_recorded_by`、`interviewer_id`＝呼叫者；`sensitivity=sensitive`；`status=live`。同意的記錄形式待確認。
- 回應：`201 LiveSessionOut`＋`ws_url`；同鍵同內容 `200`；同鍵不同內容 `409 version_conflict`。他案輪次 `reference_not_found`。

### 3.2 讀取場次

`GET …/interview-sessions/{session_id}?after_seq=`

- **主訪者**：回 `LiveSessionOut`：`masked_segments`（`after_seq` 之後）、`copilot_hints`、`guide_progress`、`status`。
- **其他成員（旁聽）**：回精簡版：只有 `masked_segments` 與 `status`；**沒有** `copilot_hints`、`guide_progress` 的受訪者識別欄、`interviewee_label` 以外的欄位；伺服器依 I1 判斷。延遲（旁聽版延後 n 秒或改事後觀看）**待確認**（ADR-013 §5）。
- 他案成員 `404 not_found`。
- 這是 WebSocket 的**輪詢備援**；兩者回傳同一個資料形狀。

`GET …/interview-sessions?round_id=`：場次清單（最新狀態，不含逐字稿內容）。

### 3.3 結束場次

`POST …/interview-sessions/{session_id}/end`

- 僅主訪者；`status` 從 `live` 轉 `ended`，隨即排入場次轉錄任務 `media_transcribe`（固定進 **`local_gpu` 佇列**，ADR-006、CORE-3 §6），完成後轉 `pending_review`，導向 CLIP 的轉錄遮蔽。
- 回應：`202 {"session_id","status":"ended","run_id","queue":"local_gpu"}`；重複呼叫回 `200` 同內容（冪等）。
- 非 `live`：`409 invalid_state`。
- **demo**：現場場次的 `media_transcribe` 在展示機跑地端語音辨識；備援場次載入預錄逐字稿（CLIP-5）。

### 3.4 提醒回饋（會後）

`POST …/interview-sessions/{session_id}/hints/{hint_id}/feedback`

- 請求：`{ "used": true|false, "helpful": true|false|null }`；僅主訪者。
- 只存 `topic_id`、時間、`used`、`helpful`（FR-INTV-05、11）；**不存逐字稿內容**。
- 回應：`200`；重複送出覆蓋同一筆回饋（同 `hint_id` 一筆）。
### 3.5 切到錄製備援（**僅 demo**）
#XX

`POST …/interview-sessions/{session_id}/replay`
- 動作：把預錄逐字稿依時間戳逐段送進**同一條**遮蔽、副手、旁聽過濾管線；備援時模型層遮蔽與副手輸出為錄製值。切換條件（延遲、辨識失敗次數）待 AI科學家 T105d，不在此編數字；畫面須標「錄製備援」。
- 請求：`{ "speed": 1.0 }`；只有 `source.kind="replay"` 的場次可呼叫，且需設定開關（production 組態關閉）；其他回 `409 invalid_state`。
- 動作：把預錄逐字稿依時間戳逐段送進**同一條**遮蔽、副手、旁聽過濾管線；規則層遮蔽現場跑，模型層遮蔽與副手輸出為錄製值（SRS §1.2）。
- 不宣稱：備援不證明語音辨識、延遲或漏遮率；現場跑的延遲與漏遮率仍未量測。

---

### 3.6 看原文（主訪者，留紀錄）

`POST …/interview-sessions/{session_id}/raw-view`

- 請求：`{ "from_seq": 12, "to_seq": 20 }`；**僅主訪者**（I1），其他成員 `403`（demo 回 `404 not_found` 同旁聽規則，不洩漏）。
- 動作：**先寫一筆稽核紀錄**（操作者、時間、`session_id`、`from_seq`～`to_seq`，不含內容），**寫成功才**從地端受控儲存讀出該範圍的原文回傳；寫入失敗則不回原文。
- 回應：`200 {"segments":[{seq,start_ms,end_ms,speaker,text(原文)}]}`；回應內容**不進日誌**、不進任何紀錄；範圍上限待確認。
- 不改變遮蔽版、不使原文成為證據（I4）。原文尚未落地（地端轉錄不可用、沒有原文可讀）時回 `409 invalid_state`。

## 4. 即時通道（WebSocket）

`WS /api/v1/sessions/{session_id}/live`

| 方向 | 訊息 | 內容 |
| --- | --- | --- |
| 用戶端→伺服器 | `audio_chunk`（**production**） | `{chunk_id, bytes}`；`chunk_id` 去重；demo 現場跑時使用；備援時不使用（回放來源由伺服器端推進） |
| 伺服器→主訪者 | `segment` | `{seq, start_ms, end_ms, speaker, text(已遮蔽), mask_count}` |
| 伺服器→主訪者 | `hint` | `{hint_id, seq, kind, topic_id, text}`（**只送主訪者連線**） |
| 伺服器→主訪者 | `progress` | `{covered:[question_id…], current_topic, asked, total}` |
| 伺服器→全部 | `status` | `{status}`：`live`／`ended`／`pending_review`；旁聽連線只收 `segment`（已遮蔽）與 `status` |
| 伺服器→全部 | `error` | `{code}`：`local_asr_unavailable`／`local_copilot_unavailable`／`connection_degraded`；只有代碼，不含內容 |

規則：
- 連線重連後以 `after_seq` 補送，**依 `seq` 去重**（I6）。
- 認證：demo 的 `X-Demo-User` 標頭在瀏覽器 WebSocket 無法自訂；連線認證方式**待確認**（不在此發明）。
- 旁聽連線：伺服器依 I1 只推送旁聽可見的訊息；主訪者專屬訊息不會寫進旁聽連線。
- `local_copilot_unavailable`：副手區停用，`segment` 仍照常；`local_asr_unavailable`：逐字稿暫停，錄影照常，結束後重試（FR-INTV-08）。
- 紀錄衛生：連線與訊息的日誌只記 `session_id`、`seq`、型別、代碼；不記文字（NFR-CORE-03）。

---

## 5. 副手服務（內部契約）

| 項目 | 規則 |
| --- | --- |
| 輸入 | 遮蔽版最近 N＝6 句（假設）、訪綱 `{topic_id, text}` 清單、已涵蓋 `topic_id`；**不含原文** |
| 輸出（模型） | `{current_topic: enum(topic_id｜off_topic), covered_now: [enum], suggestion: ≤30 字}`；`suggestion` 只在 `off_topic` 時採用；模型輸出不合 schema 則丟棄、不顯示 |
| 檢查 | `current_topic` 與 `covered_now` 必屬訪綱（100%）；`suggestion` 經 ADR-008 個資偵測不含個資，否則丟棄並計數 |
| 逾時 | 10 秒（假設）；逾時不顯示提醒，訪談照常 |
| 路由 | 只走地端，`route=onprem`；`ModelCallRecord` 只記路徑、用量、耗時、成本、`model`，不含內容 |

---

## 6. 與 SRS 的對照（驗收追溯）

| FR | 介面 |
| --- | --- |
| FR-INTV-01、13 | §3.1（含 `checklist` 與 `consent_recorded_by`） |
| FR-INTV-02、12 | §3.2、§4（`seq` 去重、`after_seq` 補送） |
| FR-INTV-03 | I3；§4 `segment`（已遮蔽）；§3.5（規則層真跑） |
| FR-INTV-04 | §3.2 `guide_progress`、§4 `progress` |
| FR-INTV-05、06、07、08、11 | §4 `hint`、§5、§3.4、I2、I4、I7 |
| FR-INTV-09 | §3.2 旁聽、§4（I1） |
| FR-INTV-10 | §3.3；後續見 [CLIP-api-draft](./CLIP-api-draft.md) 的審核與 `redaction_pending` |

---

## 7. 錯誤碼

| `code` | 情境 | HTTP |
| --- | --- | --- |
| `validation_failed` | `checklist` 未全勾、缺欄位 | 422 |
| `invalid_state` | 非 `live` 結束；非備援場次呼叫 replay | 409 |
| `not_found` | 他案成員或不存在 | 404 |
| `version_conflict` | 同 `Idempotency-Key` 內容不同 | 409 |
| `local_asr_unavailable`／`local_copilot_unavailable` | 只出現在 WebSocket `error` 訊息 | — |

---

## 8. 待確認與差異（回報用）

| # | 項目 | 狀態 |
| --- | --- | --- |
| D1 | 主訪者即時畫面：**已決（使用者 2026-12-21）**預設遮蔽版，「看原文」按下留紀錄（§3.6）；ADR-013 第 1 點待架構師修訂 | 已決 |
| D2 | 訪綱：**已定**（A.12 第 20.1 點）`InterviewGuide` 歸 INTV 共用；端點見 §3.0 | 已決 |
| D3 | WebSocket 認證方式、旁聽延遲、旁聽者是否可含外部人、同意記錄形式 | 待確認 |
| D4 | `LiveSession.source`（現場／錄製備援）是 demo 提議欄位，A.12 沒有 | 提議，待架構師 |
| D5 | N＝6、10 秒、30 字、節流秒數皆假設；延遲與漏遮率 備援不量測；現場跑可記錄但仍無目標值 | 待 AI科學家 |
| D6 | 觀察表分頁（來自 SYNT）：讀 [SYNT-api-draft](./SYNT-api-draft.md) §3.6，旁聽檢視看不到 | 備註 |
