# 設計大師與 docs 名稱對照表

> 整理日期：2026-12-22　｜　比對對象：`design_agent\`（設計大師，含其共同規格、SRS 暫時替代版） vs `ai-product-design\docs\`
>
> docs 欄的主要來源：`docs/18_srs/07-PROT-auto-prototype.md`（PROT 自動產生原型）、`docs/18_srs/07-CNPT-concept-brief.md`（CNPT 概念書）、`docs/04_adr/ADR-004`（資料契約）、`docs/04_adr/ADR-010`（AI 面板）、`docs/02_project_brief_and_prd.md`（PRD）、`docs/18_srs/00-CORE-core-shared-capabilities.md`（CORE）。

## 先說明

- **設計大師不等於 PM。** 在 docs 裡，PM 是「做決定的人」（方向決策、核可改版、決定採用）。設計大師做的「產生三個方案給人挑」，在 docs 裡對應的是 **PROT 模組**，挑方案的人是**設計師**。和 PM 比較接近的是**管理大師**（負責把關核可）。
- docs 裡的「設計大師（AI）」「研究大師（AI）」「開發大師（AI）」只是 InsightDock 網頁右側 AI 面板的**角色名稱**，不是獨立的 Agent（ADR-010 §6.2）。

**對應標記**

| 標記 | 意思 |
|---|---|
| ＝ | 基本相同 |
| ≈ | 部分對應，概念相近但做法不同 |
| ✗ | docs 裡沒有對應 |

---

## 一、角色

| 設計大師這邊 | docs 這邊 | 對應 | 說明 |
|---|---|---|---|
| 設計大師 | **PROT 模組**（產生提案與原型）；AI 面板角色名「設計大師（AI）」 | ≈ | 面板的「設計大師（AI）」只是名稱，不是代理人 |
| 研究大師 | 上游研究模組：INTK、PAIN、PERS、SURV、CNPT；面板名「研究大師（AI）」；真人角色是 **UX 研究員** | ≈ | docs 沒有「研究大師 Agent」 |
| 管理大師 | **PM**（方向決策 DIRC、改版核可 REDS、採用決策 CMPR） | ≈ | docs 沒有 AI 審核者，核可一律由人做 |
| 開發大師 | 面板名「開發大師（AI）」（負責 HTML 原型、交付物、分享與成效頁）；下游模組 HNDF、PLAN、DLVR | ≈ | docs 沒有「開發大師 Agent」 |
| 人類使用者（挑選方案的人） | **設計師**（在 PROT 選定視覺提案） | ＝ | |
| 人工暫代管理大師審核 | — | ✗ | |
| 審核者身分 `reviewer_kind` | `created_by`：人 或 `module:<代號>`（系統） | ≈ | docs 用這個欄位區分人和系統 |

## 二、資料物件

| 設計大師這邊 | docs 這邊 | 對應 | 說明 |
|---|---|---|---|
| 研究包（Research Package） | 專案內的研究資料：KickoffSetup、PainSelection、Hypothesis、Evidence、問卷統計 | ≈ | docs 不打包成一份，而是各自成為物件 |
| **共同規格**（CommonSpec） | **概念書**（ConceptBook，7 段） | ≈ | 兩者都是「設計前要遵守的規格」 |
| 需求 `REQ-xxx` | 概念書的 `mvp_scope.features[]`（`feature_id`） | ≈ | PRD 另有 US-xxx、BR-xx，層級不同 |
| 選配功能 `OPT-xxx` | — | ✗ | 概念書不分必要和選配 |
| 禁止功能 `FBD-xxx` | — | ✗ | 沒有對應；最接近的是概念書「取捨」段 |
| 限制 `CON-xxx` | 概念書「可行性」段（市場、技術、策略／商業） | ≈ | |
| 產品目標 `GOAL-xxx` | 概念書「5W1H」「價值主張」段 | ≈ | |
| 目標使用者 `USR-xxx` | 概念書「人物卡」段 | ≈ | |
| 待決議題 `ISS-xxx` | 每段的「未驗證」（`unverified`）；文件裡的「待確認」 | ≈ | |
| 來源 `SRC-xxx` | `Evidence`、`source_refs`、`cited_refs` | ≈ | |
| 研究發現 `FND-xxx` | `Evidence`（`human_observation`、`survey_response` 等） | ≈ | docs 嚴格區分真人證據和 AI 產出 |
| 術語表 | — | ✗ | |
| 設計方向（Strategy） | 視覺提案的 `name`、`tradeoff` | ≈ | |
| **設計預案 A／B／C**（Proposal） | **視覺提案** ×3：`PrototypeVersion`（`stage=visual_candidate`） | ＝ | 都是恰好 3 個 |
| 方案組 `set_vN` | `candidate_group` | ＝ | |
| 功能 `FR-xxx` | 覆蓋對照 `coverage`（`feature_id` 對應到哪些畫面） | ≈ | |
| 畫面 `UI-xxx`、線框圖 | `screens`（`screen_id`，HTML 裡的 `data-screen`） | ≈ | docs 要的是能操作的 HTML，不是線框圖 |
| 元件 `CMP-xxx` | 視覺提案的 `components` | ≈ | |
| 流程 `FLOW-xxx` | 可點處 `hotspots`（`goes_to` 跳到哪個畫面） | ≈ | |
| 外觀 Design Tokens | `palette`（#RRGGBB）、設計 token | ≈ | |
| 驗收 `AC-xxx` | — | ✗ | PROT 不要求；BDD 情境是另一層 |
| 系統架構、資料 `DATA`、風險 `RISK`、成本工期估算 | — | ✗ | 不在 PROT 範圍 |
| 設計決策 `DEC-xxx` | — | ✗ | docs 的 `Decision` 是**人的決策紀錄**，意思不同 |
| Canonical Spec（PDF／MD 的單一資料來源） | 資料庫裡的物件本身 | ✗ | |
| `Product_Design_Proposals.pdf`／`.md` | 畫面 N7（3 欄並排比較） | ≈ | docs 不產 PDF |
| `test1_(名稱)` 等單一方案檔 | 單一 `PrototypeVersion` | ≈ | |
| **`Approved_Design.md`** | **已登錄的互動原型**：`PrototypeVersion`（`stage=interactive`，有 `confirmed_by`／`confirmed_at`） | ≈ | |
| `handoff.json`、交接 | **送去測試**：HNDF 開 1→100 專案（`source_decision_ref`） | ≈ | |
| 補件請求（SupplementRequest） | 方向決策「補證」（`need_evidence`） | ≈ | docs 是 PM 的決定，不是向 Agent 要資料 |

## 三、流程與關卡

| 設計大師這邊 | docs 這邊 | 對應 | 說明 |
|---|---|---|---|
| 第一道審核 | — | ✗ | 最接近的是 PM「確認」概念書（CNPT），但 PROT 不要求先確認 |
| 第二道審核（85 分門檻） | — | ✗ | docs 沒有分數 |
| `select --confirm` | 選定提案＋**二次確認**（`confirmation`）＝由人發起 `generate_prototype` Run | ＝ | |
| `revise`（修改方案） | 修改循環 `design_review` → `resume_run`（附修改指示） | ≈ | docs 是對原型修改 |
| `redo`（全部重做） | 重新產生視覺提案（新的 Run 1） | ≈ | |
| `mix`（混合方案） | — | ✗ | |
| `reject-all`（全部拒絕） | — | ✗ | |
| `request-research`（要求補研究） | DIRC「補證」 | ≈ | |
| `retry-generation` | CORE 重試；雲端失敗時由人按「改用地端重試」（`retry-onprem`） | ≈ | |
| 程式驗證（覆蓋、禁止功能、追溯） | `check_proposals`（恰好 3 個、色票合法）＋靜態檢查 H1～H5 | ≈ | |
| 差異度門檻 0.35 | — | ✗ | |
| 修正上限 `REPAIR_ROUNDS=2` | 自動重產上限（待確認） | ≈ | |

## 四、任務狀態

| 設計大師這邊 | docs（CORE Run 狀態） | 對應 |
|---|---|---|
| `GENERATING` | `RUNNING` | ＝ |
| `GATE1_PENDING`、`GATE2_PENDING`、`AWAITING_HUMAN_SELECTION` | `AWAITING_HUMAN` | ≈ |
| `GENERATION_FAILED` | `ERROR` | ＝ |
| `DRAFTS_READY` | `DONE`；只產出 2 個提案時是 `PARTIAL` | ≈ |
| `SELECTION_CONFIRMED` | 選定（由 `Run.created_by` 推算，不另存） | ≈ |
| `HANDOFF_PENDING`、`HANDED_OFF` | — | ✗（送測和交接在同一個動作完成） |
| `PAUSED` | 卡住（stalled，讀取時推算的旗標，不是狀態） | ≈ |
| 其他（`SPEC_DRAFTED`、`ALL_REJECTED`、`CANCELLED` 等） | — | ✗ |

## 五、資訊狀態與標示

| 設計大師這邊 | docs 這邊 | 對應 | 說明 |
|---|---|---|---|
| `CONFIRMED` | 有引用可用真人證據（`cited_refs`） | ≈ | |
| `INFERRED` | **AI 推測**（`ai_inferred`，由程式依「有沒有引用」判定） | ≈ | docs 不採模型自報 |
| `PROPOSED` | AI 建議／AI 產生 | ≈ | |
| `UNKNOWN` | 未驗證（`unverified`）、待確認；可行性的 `unknown` | ≈ | |
| `CONFLICT` | DIRC 呈現「支持／反對／未知」 | ≈ | |
| `INFEASIBLE` | 可行性的 `risky`（有風險） | ≈ | 意思不完全相同 |
| 測試產物（`TEST_` 前綴） | 示範資料、種子資料 | ≈ | |
| 內部草案 | 未選定的 `visual_candidate` | ≈ | |
| 待交接 | — | ✗ | |

## 六、技術

| 設計大師這邊 | docs 這邊 | 對應 |
|---|---|---|
| Ollama `qwen3.5:9b` | 地端模型（`local_gpu` 佇列）；可外送資料走雲端 `claude-opus-5-5` | ≈ |
| — | 資料分級：`exportable`（可外送）／`sensitive`（機敏）／`unknown`（未知） | ✗ |
| `LLMProviderPort`、`adapters/llm` | `core/model_gateway.py`（LiteLLM），透過 `ModelClient` port | ≈ |
| `ports/`、`adapters/` | `core/ports.py`、`platform/` | ≈ |
| `workflow.py`、`state.py` 狀態機 | `prototype_graph`（LangGraph） | ≈ |
| `storage\`（JSON 檔） | PostgreSQL＋LangGraph checkpoint | ≈ |
| `generation_cache`（中斷續跑） | 節點層冪等鍵（`run_id`＋節點＋輪次） | ≈ |
| Token 預算 `LLM_TOKEN_BUDGET` | 預算上限（CORE NFR-03） | ≈ |
| CLI 指令 | 網頁畫面 N7／N8＋AI 面板決策按鈕 | ≈ |
| 程式位置 `design_agent\design_master\` | `backend/.../modules/prot/` | ≈ |
