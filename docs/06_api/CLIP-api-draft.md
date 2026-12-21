# CLIP 轉錄、去識別化與證言片段端點草案（F12、US-010）

> **版本:** v0.1 草稿 | **任務:** T103 | **語域:** L3（工程）
>
> **依據與權威**：
> * 需求：[04-CLIP SRS v0.2](../18_srs/04-CLIP-highlight-clip-delivery.md)（FR-CLIP-01～18）、[BDD 10](../03_bdd/features/10-highlight-clip-delivery.feature)、[BDD 24](../03_bdd/features/24-transcription-deidentification.feature)、PRD US-010、US-024。
> * 規則：[ADR-008](../04_adr/ADR-008-privacy-pipeline-and-media-processing.md)（管線、審核閘門、受限制內容、「影音管線排進本輪」更新節）、[ADR-013](../04_adr/ADR-013-live-interview-copilot.md)（場次結束後進本管線）。
> * AI 輸出：[AI 規格 F12](../ai/scope-expansion-ai-specs.md)。共通能力：[CORE 介面草案](./CORE-interface-draft.md)、[CORE-3 編排草案](./CORE-3-orchestration-api-draft.md)（`local_gpu` 佇列、續跑、通知）。
>
> **狀態**：**只有草案**，程式未動。**CLIP 從沒有過 API 草案**（SRS §6.2 #7 與架構 §4.4 的缺口），本檔一次補 US-010 與 F12。**模組邊界：提議**。**demo：轉錄與遮蔽建議現場跑（展示機 RTX 5060 Ti 16GB）＋錄製備援；人臉模糊放示範圖並標「錄製示範」**（使用者 2026-12-21 更新）；差別見 SRS §1.6。物件 `MediaAsset`、`Transcript`、`Clip` 歸 CLIP，遮蔽建議＝`RedactionReview.items`（A.12 第 15 點，不另立物件），皆已定於 [ADR-004 A.12 第 20.1 點](../04_adr/ADR-004-data-contract-and-evidence-lineage.md)；欄位細節以本檔為草案。

---

## 1. 前提與已決規則

| # | 規則 | 狀態 |
| --- | --- | --- |
| P1 | **demo 不分角色**：同專案成員都能操作；他案帳號一律 404。「研究員」「遮蔽審核人」是資料欄位（`decided_by`），不是權限 | 已決（使用者 2026-12-21） |
| P2 | 影音與原文逐字稿只在**地端受控儲存**（Raw／Sanitized 兩區，demo 為本機兩個目錄）；資料庫只存位置與雜湊；外送外部模型為 0 | ADR-008；FR-CLIP-11 |
| P3 | **遮蔽建議不存原文片段**：只存段落、起訖字元、類別、替代文字、來源與處理狀態；原文只能由原文逐字稿讀出（本專案成員、地端） | AI 規格 F12；FR-CLIP-12(d) |
| P4 | **確認前不能送分析或交付**：`privacy_status=raw` 的逐字稿與媒體被任何分析、引用、匯出消費者讀取時，一律 `409 redaction_pending`（新錯誤碼，提議） | FR-CLIP-14；BDD 24 |
| P5 | 每筆遮蔽建議的處理與「確認並送出」都是**人的動作**，記錄 `decided_by`／時間；沒有系統代為確認的路徑 | FR-CLIP-13、15 |
| P6 | 「確認並送出」寫出 `sanitized` 逐字稿**新版本**（原 `raw` 版不變）＋一筆 `Decision(decision_type=approval, target_ref=Transcript@版本)`；逐字稿重新產生後，對舊版的核可不適用（`stale_version`） | FR-CLIP-15；FR-CORE-07 |
| P7 | **模型層失敗不放行**：只回規則層建議並標示「AI 建議不可用，請人工檢查」；不能因模型失敗就讓內容進分析 | AI 規格 F12；FR-CLIP-12(e) |
| P8 | 轉錄固定進 **`local_gpu` 佇列**（人臉模糊正式版同；demo 為示範圖，無任務），顯示 `phase=queued／executing`；失敗「資料還在原地，沒有外送」，可重試（從失敗節點續跑）或改人工 | CORE-3 §6；FR-CLIP-17 |
| P9 | 片段是否「已遮蔽」是**讀取時推算**（來源逐字稿 `sanitized` 且影片已套用人臉模糊），不存；下游（DLVR、RPRT、CMPR）都問同一個方法 | FR-CLIP-18 |
| P10 | 建立 v1（媒體資產、片段）必須帶 `Idempotency-Key` | 已決（PM） |
| P11 | AI 只**建議**剪輯起訖；核可是研究員的人工決策，綁定起訖版本；調整後須重新核可；未核可的建議不可匯出 | FR-CLIP-02～05 |

路徑前綴：`/api/v1/projects/{project_id}`。

---

## 2. 物件形狀（已定於 ADR-004 A.12 第 20 點.1，欄位細節以本檔為草案）

### 2.1 MediaAsset（媒體資產，版本化；原檔不入資料庫）

| 欄位 | 說明 |
| --- | --- |
| 共同信封 | `sensitivity` 預設機敏（未知視同機敏）；`created_by` 為人（匯入）或 `module:clip`（衍生物） |
| `kind` | `audio`／`video`／`derived_video` |
| `storage_uri`、`sha256` | 受控儲存位置與雜湊（**不存內容**） |
| `duration_ms` | 長度 |
| `consent_scope` | 授權範圍（缺則不可匯入，FR-CLIP-10） |
| `privacy_status` | `raw`／`sanitized` |
| `session_ref` | 來源場次（INTV `LiveSession`，可空） |
| `derived_from` | 衍生物指向原媒體（人臉模糊版） |
| `face_blur_applied` | 人臉模糊已套用（衍生物為 true） |

### 2.2 Transcript（逐字稿，版本化）

| 欄位 | 說明 |
| --- | --- |
| `media_ref` | 來源媒體資產 |
| `segments[]` | `{seq, start_ms, end_ms, speaker, text}`；`raw` 版**段落內容只存在受控地端儲存**，資料庫只存參照；`sanitized` 版可存段落（A.12 第 20.1 點）；API 回傳 `text` 前檢查（§3.3） |
| `privacy_status` | `raw`／`sanitized`（人工確認遮蔽後才寫出 `sanitized` 版本） |
| `alignment` | 對齊來源：`auto`（來源時間資料）／`manual`（補標），逐段 |

### 2.3 RedactionReview（遮蔽審核，A.12 第 15 點；版本化，每份逐字稿一份，研究員逐筆處理即寫新版本）；遮蔽建議＝`items` 的一筆

| 欄位 | 說明 |
| --- | --- |
| `transcript_ref` | 被審核的逐字稿（`Transcript` **raw 版本**） |
| `items[]` | `{item_id, paragraph, offset, length, kind, source, decision, replacement, decided_by, decided_at}`；`kind`：`name`／`address`／`org`／`phone`／`email`／`national_id`／`account`／`other_identifier`；`source`∈{`rule`, `ai`}；`decision`∈{`pending`, `accepted`, `edited`, `rejected`, `manual_added`}；**不含原文片段**（只存位置、位移、長度與類別） |
| （`complete`） | **不存**：所有 `items` 的 `decision` 都不是 `pending` 才為真，才可「確認並送出」 |

`sensitivity` 固定 sensitive。規則：`ai` 來源的 `span` 必須是該段原文的連續子字串（逐字比對，不合者丟棄並計數，AI-CLIP-06）；規則層與模型層建議合併去重。

### 2.4 Clip（片段，版本化；US-010）

| 欄位 | 說明 |
| --- | --- |
| `media_asset_ref`、`quote_ref` | 來源媒體、引文（`Evidence`） |
| `start_ms`、`end_ms` | 起訖，`start < end` 且在媒體長度內 |
| `origin`、`stage` | `origin`：`ai_draft`（AI 建議）／`human`（手動指定）；`stage`∈{`suggested`, `adjusted`}（A.12 第 20.1 點）；`privacy_status` 取自來源 |
| `alignment_status` | `auto`／`manual` |
| （推算）`state` | `SUGGESTING`／`READY_FOR_REVIEW`／`APPROVED`／`MASKING_PENDING`／`DELIVERABLE`（SRS §2.2；不存） |
| （推算）`masked` | 已遮蔽（P9） |

---

## 3. 端點（F12：轉錄與去識別化）

### 3.1 匯入媒體

`POST …/media-assets`（需 `Idempotency-Key`）

- 請求：`{ "kind", "consent_scope", "session_ref"?, "source": {"kind":"seed","sample_id":"…"} }`。**大檔上傳**（multipart／分段）的形式**待確認**（Q-003）；demo 只收預先準備的樣本（`source.kind=seed`）。缺 `consent_scope` → `422 validation_failed`（`param=consent_scope`）。
- 回應：`201 MediaAssetOut`（`privacy_status=raw`、`sensitivity=sensitive`）；同鍵同內容 `200`；他案 404。

`GET …/media-assets`、`GET …/media-assets/{id}`：只回中繼資料，**不回影音內容**；內容播放走受控串流端點（待確認，P2）。

### 3.2 轉錄

`POST …/media-assets/{id}/transcribe`

- 回應：`202 {run_id, status:"RUNNING", queue:"local_gpu", phase:"queued"|"executing", reused}`；任務層冪等（`project_id`＋`media_transcribe`＋`media_ref@版本`）。
- 完成：產生 `Transcript`（`raw`）v1；`DONE`。demo：展示機現場跑地端語音辨識；失敗或延遲過高時切預錄逐字稿備援（切換條件待 AI科學家 T105d，畫面標「錄製備援」）；**不宣稱品質或延遲達標**。
- 失敗：`ERROR`＋`error_code`；畫面文字「資料還在原地，沒有外送」；`available_actions`：`retry`（從失敗節點續跑）、`manual`（手動匯入逐字稿，見 3.3）。外部呼叫為 0。**硬條件（使用者 2026-12-21）：斷網可轉錄、對外連線 0**；字錯率與延遲先只記錄，不設門檻。**硬條件（使用者 2026-12-21）：斷網可轉錄、對外連線 0**；字錯率與延遲先只記錄（`ModelCallRecord` 的耗時，不設門檻）。
- 多場次一起轉：`PARTIAL`，`failures[]` 逐場列（CORE-3 §3.3）。

### 3.3 逐字稿讀取與手動匯入

- `GET …/transcripts/{id}?version=&view=`：`view=raw` 只在 `privacy_status=raw` 且為本專案成員時回 `text`（地端受控）；`view=masked` 回已套用遮蔽的文字（確認前以「建議遮蔽處標記」呈現，不改原文）。`sanitized` 版本兩者同。回傳內容**不進日誌**（P3、NFR-CORE-03）。
- `POST …/transcripts`（需 `Idempotency-Key`）：研究員**手動匯入**逐字稿文字（文字逐字稿第二入口，ADR-008 更新節；匯入預設 `sanitized` 的舊規則**待確認**：本檔一律先視為 `raw`，除非資料負責人標示已去識別化）。
- 缺時間資料時的手動補標：`POST …/transcripts/{id}/alignments`（US-010，見 §5.2）。

### 3.4 遮蔽建議

`POST …/transcripts/{id}/redaction-reviews/generate`（建立該逐字稿的 `RedactionReview` v1，`items` 皆 `pending`）

- 回應：`202 run`（地端；規則層＋模型層；路由為地端，進 `local_gpu` 佇列）。
- 規則層（Email、台灣手機、身分證格式）**現場跑**；模型層（姓名、地址、機構）demo 也現場跑，備援時為錄製建議。模型層失敗：只存規則層建議，`Run` 以 `PARTIAL` 結束，`partial_reasons` 含 `model_layer_unavailable`（這是 partial_reasons 的值，**不是錯誤碼**，T101b）；**不放行**（P7）。
- 路由：只走地端；`sensitivity=sensitive`。

`GET …/redaction-reviews/{id}?include_span=`

- 回 `{items[…], counts:{pending, accepted, edited, rejected, manual_added}, total, complete}`；預設**不含原文片段**；`include_span=true` 才由原文逐字稿依位置讀出 `span` 供「原文片段（只在地端畫面顯示）」，讀取不進任何紀錄。

### 3.5 逐筆確認

- `POST …/redaction-reviews/{id}/items/{item_id}/decision`：`{ "action": "accept"|"edit"|"reject", "replacement"?: "…", "expected_prev_version": n }`；`edit` 必帶 `replacement`；**寫入 `RedactionReview` 新版本**（舊版保留；版本不符 `409 stale_version`）；記錄 `decided_by`／`decided_at`；已處理的可再改（新動作覆蓋，保留稽核紀錄）。回 `200`。
- `POST …/redaction-reviews/{id}/items`：研究員**手動新增**遮蔽 `{ "paragraph", "offset", "length", "kind", "replacement", "expected_prev_version" }`（`decision=manual_added`），寫新版本。
- `POST …/redaction-reviews/{id}/accept-all`：「全部照建議」。請求必帶 `{ "acknowledged": true }`（對應確認對話框；缺則 `422`）；把全部 `pending` 逐筆設為 `accepted`，**每筆各有 `decided_by`／時間**；地點類誤判提示屬前端文案。

### 3.6 確認並送出

`POST …/transcripts/{id}/confirm-redaction`

- 請求：`{ "transcript_version": n, "acknowledged_viewed": true|false }`。
- 前置：`RedactionReview.complete` 為真（沒有 `pending`），否則 `409 redaction_pending`（`pending_count`）；**沒有任何建議**（模型沒找到個資）時，`acknowledged_viewed` 必須為 true（「我已看過逐字稿」），否則 `422`；`transcript_version` 不是最新 → `409 stale_version`（P6）。
- 動作：寫出 `sanitized` Transcript 新版本（套用 `accepted`／`edited`／`manual_added`；`rejected` 不套用）＋ `Decision(decision_type=approval, outcome=approved, target_ref=Transcript raw 版本)`（決策級，二次確認，A.12 第 19.6 點），記錄確認人、時間、遮蔽處數。
- 回應：`201 {transcript_ref(sanitized), decision_ref, redaction_count}`。冪等：同一版本重複送出回 `200` 既有結果。
- 之後：`sanitized` 逐字稿才可被 TRIA 登錄為證據、被分析與交付消費（P4）；INTV 場次轉 `reviewed`（FR-INTV-10）。

### 3.7 送分析前的閘門（消費者共用）

`require_sanitized(transcript_or_media_ref)`：TRIA 登錄證據、PREC／ONPR 分析、DLVR 匯出與分享在讀取逐字稿或媒體前呼叫；`privacy_status=raw` → `409 redaction_pending`，提示「還有 n 處待確認，先完成遮蔽確認」。**例外**：核准地端環境內的分析可用 `raw`（ADR-008 第 5 點、US-007），由 ONPR 的授權路徑處理，不經本閘門。BDD 24「未確認遮蔽的內容不能送分析」的驗收面＝任一消費者端點對 `raw` 內容回 `redaction_pending`，且不產生資料變更。

### 3.8 人臉模糊

`POST …/media-assets/{id}/face-blur`

- 請求：`{ "enabled": true }`（預設開啟，畫面規格 E9）。
- 回應：正式版 `202 run`（`local_gpu`）；**demo 不跑**：直接以預先處理好的衍生 `MediaAsset` 呈現並標「錄製示範」。完成產生衍生 `MediaAsset`（`derived_from`、`face_blur_applied=true`）。demo：預先處理好的衍生影片（畫面標「錄製示範」），**不宣稱人臉偵測可用**。畫面中的文字（螢幕上的姓名）遮蔽是否進首版待確認。
- 未套用前，該影片對應的片段 `masked=false`（P9）。

### 3.9 「已遮蔽」查詢（給 DLVR、RPRT、CMPR）

`unmasked_clips(clip_refs[]) → [{clip_ref, reasons[]}]`（服務層；HTTP 備援 `POST …/clips/masking-status`，只回清單與原因代碼）。`reasons`：`transcript_not_sanitized`、`face_blur_missing`、`media_not_found`。**推算，不快取舊值**（FR-CLIP-18(d)）。

---

## 4. 與 F12 SRS 的對照

| FR | 端點 | 切片 |
| --- | --- | --- |
| FR-CLIP-10 | §3.1 | CLIP-5 |
| FR-CLIP-11、17 | §3.2；CORE-3 §6、§3 | CLIP-5 |
| FR-CLIP-12 | §3.4 | CLIP-6 |
| FR-CLIP-13 | §3.5 | CLIP-6 |
| FR-CLIP-14 | §3.7 | CLIP-6 |
| FR-CLIP-15 | §3.6 | CLIP-6 |
| FR-CLIP-16 | §3.8 | CLIP-7 |
| FR-CLIP-18 | §3.9 | CLIP-6、7 |

---

## 5. 端點（US-010：引文跳轉、剪輯、核可、匯出）

> 這些是 SRS 原有 FR-CLIP-01～09 的端點（先前沒有草案）；邏輯不變，只補路徑。

### 5.1 引文定位

`GET …/quotes/{evidence_id}/media-position?version=`

- 回 `{ media_ref, start_ms, end_ms, alignment_status: "auto"|"manual", seekable }`；缺時間資料時 `seekable=false`，提示可手動補標（FR-CLIP-01、06）。不回影音內容。

### 5.2 手動補標

`POST …/quotes/{evidence_id}/alignments`（需 `Idempotency-Key`）：`{ "start_ms", "end_ms"? }`；落在媒體長度內，否則 `422`（FR-CLIP-06）；寫入後 `alignment_status=manual`（FR-CLIP-07）。

### 5.3 剪輯建議、調整、核可、匯出

| 方法與路徑 | 說明 |
| --- | --- |
| `POST …/clips/suggest` | `{ "quote_ref" }` → `202 run`（`task_type=suggest_clip`，新 TaskType 提議，`cloud`／`local_gpu` 佇列（依路由））；AI 建議起訖，標「AI 建議」；失敗可重試或改手動指定起訖（`POST …/clips` 手動建立，`origin=human`） |
| `GET …/clips`、`GET …/clips/{id}?version=` | 清單／單筆，附推算的 `state`、`masked`（P9） |
| `POST …/clips/{id}/versions` | 調整起訖，帶 `expected_prev_version`；舊版與建議版仍可回查；調整後舊核可不適用（FR-CLIP-03、04） |
| `POST …/clips/{id}/approve` | 研究員核可（人）：`Decision(approval)`，`target_ref=Clip@版本`；非最新版 `409 stale_version`；只有人可呼叫（FR-CLIP-04） |
| `POST …/clips/{id}/export` | 需 `Idempotency-Key`；前置：已核可、且 `masked=true`（或不需遮蔽），否則 `409`（`approval_required`／`redaction_pending`）；產出檔起訖等於核可版；留匯出紀錄（操作者、時間、版本、結果）（FR-CLIP-05、08、09）。**FFmpeg 是否 demo 真跑待確認**，不在則以預先剪好的檔案示範並標明 |

批次中部分被擋：整體 `PARTIAL`，逐片段列原因（FR-CLIP-09）。

---

## 6. 新錯誤碼

| `code` | 情境 | HTTP |
| --- | --- | --- |
| `redaction_pending` | 對 `raw` 內容送分析、交付、匯出，或確認並送出時還有待確認的建議 | 409 |
| `approval_required` | 對未核可的片段匯出 | 409 |

`immutable_object`（409）已收進統一錯誤表（T101b）。遮蔽建議模型層失敗**不是錯誤碼**：Run 以 `PARTIAL` 結束，`partial_reasons` 含 `model_layer_unavailable`。其餘沿用 [CORE §4.2](./CORE-interface-draft.md)。

---

## 7. 待確認與差異（回報用）

| # | 項目 | 狀態 |
| --- | --- | --- |
| D1 | 物件與 TaskType：**已定**（A.12 第 20.1、20.3 點）：`MediaAsset`、`Transcript`、`Clip` 歸 CLIP；遮蔽建議＝`RedactionReview.items`；`suggest_clip`、`clip_render` 列入 TaskType；**不加 `media_face_blur`**（demo 只放示範圖）。新錯誤碼 `redaction_pending`、`approval_required` 仍待架構師列入 | 大致已決 |
| D2 | 媒體格式、大小、上傳形式、受控串流（Q-003 重審；demo 只收預備好的樣本） | 待確認 |
| D3 | 文字逐字稿手動匯入的預設 `privacy_status`（舊 demo 規則預設 `sanitized`，ADR-004 A.4 待確認項 9；本檔先視為 `raw`） | 分歧，待資料負責人 |
| D4 | 遮蔽審核人角色（demo 為資料欄位，不分角色） | 已決（demo） |
| D5 | 畫面中文字遮蔽（螢幕上的姓名）是否進首版 | 待確認 |
| D6 | FFmpeg 是否 demo 真跑；展示機（RTX 5060 Ti 16GB）同時跑 8B 與語音辨識**未量測**（**主要風險**）；現場→備援切換條件待 AI科學家 T105d | 待確認／風險 |
| D7 | BDD 缺口：失敗與逾時、模型層不可用不放行、重新產生逐字稿後須重確認、「已遮蔽」查詢 | 缺口（回報 PM／T100） |
