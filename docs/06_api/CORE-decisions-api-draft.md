# CORE-8 決策紀錄回看介面草案（F15／US-027）

> **版本:** v0.1 草稿 | **任務:** T103 | **語域:** L3（工程）
>
> **依據與權威**：
> * 需求：[00-CORE SRS v0.2](../18_srs/00-CORE-core-shared-capabilities.md) FR-CORE-23～26；PRD US-027；[BDD 27](../03_bdd/features/27-decision-record-review.feature)；[AI 規格 F15](../ai/scope-expansion-ai-specs.md)；[畫面規格 L1](../design/one-to-hundred-expansion-screens-spec.md)。
> * 物件：[ADR-004 附錄 A.5](../04_adr/ADR-004-data-contract-and-evidence-lineage.md) `Decision`（A.12 第 20.2 點已加 `options_considered`）。
> * 既有介面：[CORE-interface-draft](./CORE-interface-draft.md) §3.6 `record_decision`（通用 `POST /decisions` 已不收任何 `decision_type`，只留 `GET /decisions`）、§4 錯誤格式。
>
> **模組歸屬（提議）**：放 CORE，不放 DIRC。理由：`Decision` 是兩條路徑共用的核心物件（`decision_type` 含 direction、approval、adoption、deliverable_review），回看是它的**讀取視圖**，不屬 0→1 專屬；放 DIRC 會讓 1→100 的決策回看依賴 0→1 模組。架構師 T101 可改。
>
> **狀態**：只有草案，程式未動（docs-only 階段）。

---

## 1. 前提

| # | 規則 | 狀態 |
| --- | --- | --- |
| R1 | **凍結卡片不是另存快照**：`Decision` 本身不可變，它的 `target_ref`、`evidence_ids` 都是固定版本的引用；卡片由這些固定引用在讀取時組出，所以同一筆決策重複讀取內容一致 | 設計決定（ADR-004 D6 衍生不存） |
| R2 | 沒有修改或刪除決策的入口；要改主意＝另記一筆新決策（走各模組端點） | PRD US-027；BDD 27；FR-CORE-25 |
| R3 | 決策詞依 `decision_type` 顯示，不混用：direction＝推進／轉向／補證／停止；adoption＝採用／調整／暫緩／結束；approval、deliverable_review＝已核可／已退回；`research_adoption`（0→1 研究結論採納，併入 Decision，ADR-004 A.12 第 20 點.2）＝已採納 | A.5；使用者 2026-12-21 |
| R4 | 證據之後被撤回：卡片保留當時內容，另標「之後被撤回」與日期；不改卡片 | 畫面規格 L1「部分」；FR-CORE-15 |
| R5 | 他案成員一律 404；不洩漏決策是否存在 | FR-CORE-01 |
| R6 | 回看是**讀取**；AI 回答「上次為什麼選 A」由 GUIDE 負責，CORE 只提供唯讀上下文（§5） | FR-CORE-26 |
| R7 | 紀錄裡沒有的理由不補：卡片的 `reason` 為空時如實顯示「當時的紀錄沒有寫理由」 | BDD 27；AI 規格 F15 |

路徑前綴：`/api/v1/projects/{project_id}`。

---

## 2. 物件形狀（回應用，非新儲存物件）

### 2.1 `DecisionSummary`（清單項）

| 欄位 | 說明 | 來源 |
| --- | --- | --- |
| `decision_id` | 決策 ID | A.5 |
| `decision_type` | direction／approval／adoption／deliverable_review | A.5 |
| `outcome`、`outcome_label` | 契約值與依類型的中文詞（R3） | A.5 |
| `decided_by`、`decided_at` | 決策者、時間 | A.5 |
| `target_ref` | 對象 `{id, version}` | A.5 |
| `evidence_count` | 依據證據數（direction、adoption 必有） | A.5 |
| `has_reason` | 是否有寫理由（bool；內容不放清單） | — |
| `later_count` | 之後的紀錄數（推算，§2.2 `later`） | 推算 |

### 2.2 `DecisionCard`（凍結卡片）

| 欄位 | 說明 | 規則 |
| --- | --- | --- |
| `decision` | 全部儲存欄位：類型、結果、理由、決策者、時間、對象版本 | 原樣，不加工 |
| `options` | 「當時的選項」＝`Decision.options_considered`（**系統欄位快照**，由擁有模組建立決策時帶入；ADR-004 A.12 第 20 點.2），**標出被選者**（`chosen=true`）；舊決策（沒有此欄）退回「該 `decision_type` 的結果列舉」並標 `degraded=true` | 已定 |
| `evidence[]` | 依據證據：`{ref:{id,version}, kind, summary, retracted, retracted_at}` | `ref` 固定版本；`summary` 是證據內容摘要（受分級與遮蔽規則約束）；`retracted` 由撤回紀錄推算（R4） |
| `project_versions[]` | 當時的專案版本：測試計畫、原型版本等引用 | 依對象類型推算（下表） |
| `unverified` | 「還沒驗證」：標示為 AI 推測、尚無真人證據的項目清單 | 推算：決策對象上被標為 AI 來源、且不在 `evidence[]` 的項目；缺資料時為空 |
| `later[]` | 「之後做了什麼」：`{kind, ref, at}` | 推算（見下）；沒有就不顯示 |
| `reason` | 理由（人寫的文字）或 `null` | R7 |

**`project_versions` 推算表**（只沿固定版本的引用走，不取「最新」）：

| `target_ref` 類型 | 推算出的專案版本 |
| --- | --- |
| `Comparison`（adoption） | 兩輪 `Round.test_plan_ref`、各輪 `Round.prototype_version_ref` |
| `RedesignProposal`（approval） | `new_prototype_version_ref`、`issue_ref` |
| `KickoffSetup`（direction） | 該設定版本；引用的假設與證據版本 |
| `Deliverable`（deliverable_review） | 該交付版本及其 `source_refs` |

**`later[]` 推算規則**：(a) 引用本決策的後續紀錄（HNDF 上線成效紀錄，`decision_ref` 指向本筆）；(b) 同一 `target_ref.id` 之後更新版本的決策；(c) 本決策核可的方案之後建立的新原型版本。只列**存在**的，不補。

---

## 3. 端點

### 3.1 決策清單

`GET /api/v1/projects/{project_id}/decisions?type=&outcome=&target_id=&limit=&starting_after=`

- **對應**：FR-CORE-23。
- **回應**：`200 {"items":[DecisionSummary]}`，新到舊；`type`、`outcome` 篩選；游標分頁沿用 CORE §3.14（`limit`／`starting_after`）；demo 規模（單案 20 筆）可不實作分頁，待確認。
- **權限**：專案成員；他案 404。
- **注意**：這是既有 `GET /decisions` 的擴充（加 `outcome_label`、`evidence_count`、`later_count` 等推算欄位），**不改變既有欄位**。**只列 `Decision`**（ADR-004 A.12 第 20.8 點）；`Judgment`、`PainSelection`、`Hypothesis`、`PersonaSpotCheck` 不列，從決策的血緣回查。

### 3.2 決策卡片

`GET /api/v1/projects/{project_id}/decisions/{decision_id}`

- **對應**：FR-CORE-24。
- **回應**：`200 DecisionCard`。
- **證據摘要的衛生**：`summary` 取證據的 `content` 摘要，屬使用者資料，受分級約束；含機敏者只回給本專案成員，**不進任何紀錄**（NFR-CORE-03）。證據是 `sanitized` 之前的原文不回傳。
- **失敗**：他案或不存在 → 404 `not_found`。

### 3.3 嘗試修改或刪除（明確拒絕並留稽核）

`PUT|PATCH|DELETE /api/v1/projects/{project_id}/decisions/{decision_id}`

- **對應**：FR-CORE-25。
- **行為**：一律 `409 immutable_object`（新錯誤碼，提議），`message`：「決策紀錄不能修改。要改主意，請到原本的頁面另記一筆新決策。」，`hint` 回該類型的記錄入口（例如 adoption → CMPR 的決策端點）；**寫一筆稽核紀錄**（操作者、時間、操作、結果＝拒絕），不改任何資料。
- **為什麼明確回 409 而不是不註冊路由**：不註冊會回 405 且沒有稽核紀錄；BDD 27 要求「系統拒絕修改」，FR-CORE-25(d) 要求嘗試動作可查。
- 他案成員仍是 404（不洩漏存在與否）。

### 3.4 新決策照舊走各模組端點

另記新決策不是本檔的端點：direction→DIRC、approval→REDS、adoption→CMPR、deliverable_review→DLVR（`record_decision` 的模組呼叫，CORE §3.6）。新決策出現在清單中，舊決策不變，兩筆並存。

---

## 4. 與 SRS／BDD 的對照

| FR | 端點 | BDD 27 Scenario |
| --- | --- | --- |
| FR-CORE-23 清單 | §3.1 | 回看凍結的決策卡片（開啟前） |
| FR-CORE-24 凍結卡片 | §3.2 | 回看凍結的決策卡片 |
| FR-CORE-25 不可改 | §3.3 | 決策卡片事後不可修改 |
| FR-CORE-26 AI 回答的上下文 | §5（服務層方法） | 問 AI 當時為什麼這樣選；紀錄裡沒有的理由不自行補上（回答面屬 GUIDE） |

---

## 5. 給 GUIDE 的唯讀上下文（服務層，不是 HTTP 端點）

`get_decision_context(user_id, project_id, decision_id) → DecisionContext`

| 項目 | 規則 |
| --- | --- |
| 呼叫者 | GUIDE 服務（伺服器端）；先以 `user_id` 檢查是本專案成員，否則等同不存在 |
| 回傳 | `DecisionCard` 的子集：`decision`（含 `reason`）、`options`、`evidence[]`（固定版本與摘要）、`later[]`；加 `has_reason`（bool） |
| 寫入 | 無任何寫入 |
| 與 `resolve_as` | 本方法是 core 的**唯讀讀取方法**，檢查來源專案成員資格（對齊架構師「`resolve_as` 不放寬、跨專案內容經 core 唯讀方法讀」的做法）；只讀本專案決策，不跨專案 |
| 用法 | GUIDE 把它放進 `context_refs`；回答的 `citations` 必須含該決策（AI 規格 F15）；`has_reason=false` 時回答必須是「當時的紀錄沒有寫理由」，不推測 |

**GUIDE SRS 需補**（不在本檔、也不在 T103 範圍，回報 PM）：問「為什麼選 A」的導引模式與其 FR（引用必含決策、查無紀錄不補、不產生修改提案）。

---

## 6. 新增錯誤碼

| `code` | 情境 | HTTP |
| --- | --- | --- |
| `immutable_object` | 對決策（或其他不可變紀錄）送修改或刪除 | 409 |

其餘沿用 [CORE §4.2](./CORE-interface-draft.md)（`not_found`、`validation_failed`）。

---

## 7. 待確認與差異（回報用）

| # | 項目 | 狀態 |
| --- | --- | --- |
| D1 | `options_considered`：**已定（ADR-004 A.12 第 20 點.2）**推翻先前 (C) 案；各擁有模組（DIRC、REDS、CMPR、DLVR）建立決策時須帶入快照，已完成的 CMPR、REDS 要補 | 已決（有補工） |
| D2 | 決策紀錄清單只列 `Decision`：**已定**（ADR-004 A.12 第 20.8 點）；`Judgment` 等人工紀錄不同列 | 已決 |
| D3 | `unverified`（還沒驗證）的資料來源：本檔的推算規則是假設；ADR-004 沒有「AI 推測的項目」的集中欄位 | 待確認 |
| D4 | `later[]` 的規則 (c)「本決策核可的方案之後建立的新原型版本」需要方案→新版本的反向查詢，A.5 無此索引；先不實作也不影響其他欄位 | 待確認 |
| D5 | 證據 `summary` 的長度與遮蔽規則（機敏證據在決策卡片上顯示多少） | 待確認（資料負責人） |
| D6 | BDD 27 的第三、四個 Scenario（問 AI）屬 GUIDE；GUIDE SRS 尚無對應 FR；PRD、BDD、GUIDE SRS 這一輪都不在 T103 範圍 | 缺口（回報 PM） |
| D7 | 分頁是否實作（單案 20 筆） | 待確認 |
