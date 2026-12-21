# 模型路由規劃：Claude 雲端＋地端（demo，範圍擴大後）

> **版本:** v0.2 | **更新:** 2026-12-21 | **狀態:** 草稿（T95 建立；**T105 依使用者決定更新**：混用方案定案、「改用地端重試」由人按下、GUIDE 非機敏內容走雲端、預算待定）
>
> **語域**：L2/L3 橋接。
>
> **來源**：使用者決定 D-005（範圍擴大）、D-006（demo 非機敏走 Claude 雲端、機敏只走地端），由 PM 轉述（2026-12-21）。上游：[ADR-003](../04_adr/ADR-003-model-routing-and-data-boundary.md)、[ADR-008](../04_adr/ADR-008-privacy-pipeline-and-media-processing.md)、[ADR-009](../04_adr/ADR-009-demo-tech-stack.md)、[ADR-010](../04_adr/ADR-010-ai-guide-assistant.md)。本檔**不修改** ADR 與 `configs/`；要改的設定寫在 §6「待實作設定」，ADR 要改的地方寫在 §7 給架構師（T94）參考。
>
> 各功能的輸出規格見 [scope-expansion-ai-specs.md](./scope-expansion-ai-specs.md)，評估計畫見 [scope-expansion-eval-plan.md](./scope-expansion-eval-plan.md)。

---

## 1. 路由規則（不因模型換成 Claude 而改）

| 規則 | 內容 |
| --- | --- |
| R1 分級決定路徑 | `exportable`（可外送）→ Claude 雲端；`sensitive`（機敏）與 `unknown`（未知）→ 只走地端 `qwen3-vl:8b-instruct`。 |
| R2 **整個呼叫取最嚴的分級** | 一次模型呼叫的分級＝送進這次呼叫的**所有**內容（輸入資料、context 物件摘要、檔案、先前 AI 結果）裡最嚴的那個：只要有一筆是 `sensitive` 或 `unknown`，整次呼叫就走地端。由閘道在組 prompt **之後**、送出之前判斷，不由功能模組自報。 |
| R3 分級往下游傳 | AI 產出（Evidence、草稿、人設、報告段落）的 `sensitivity` 取它引用的來源中最嚴的那個。由機敏資料推出來的東西仍是機敏，不會因為「是 AI 改寫」就變成可外送。 |
| R4 不自動改道 | 雲端失敗**不自動**改走地端；地端失敗**絕不**改走雲端。兩種都給「重試」「改用人工」。**使用者決定（d）**：雲端失敗時另外提供「**改用地端重試**」按鈕，由人按下才改走地端（邊界不受影響，地端品質較低，畫面要說明）；系統仍不自動改走。地端失敗時沒有對應的「改用雲端」按鈕。 |
| R5 單一入口 | 應用程式碼不得直接呼叫 Anthropic SDK 或 Ollama；一律經過 `core/model_gateway.py`（LiteLLM）。 |
| R6 紀錄不帶內容 | ModelCallRecord 只記 ID、路由、模型 ID、token、耗時、成本、結果碼（ADR-008）。Claude 的回應本文不進紀錄。 |

**demo 的實際效果**：種子資料裡標 `exportable` 的（社群貼文、競品、商店評價、問卷統計、概念書、原型）走 Claude；受訪逐字稿、錄音錄影、真人主訪現場資料標 `sensitive`，走地端。所以「外送 0 次」（NFR-01）的示範情境照舊。

---

## 2. 任務路由總表

模型 ID 依 Anthropic 官方 [Models overview](https://platform.claude.com/docs/en/about-claude/models/overview)（2026-12-21 查閱）：`claude-opus-5-5`、`claude-sonnet-5-5`、`claude-haiku-5-5`。價格（每百萬 token，輸入／輸出）：Opus 5.5 US$4／20、Sonnet 5.5 US$2／10、Haiku 5.5 自 US$0.10／0.50 起。這些 ID 都是固定快照，不會被別的版本取代。

**模型分配已定案（使用者，2026-12-21）**：F07 概念書、F08 HTML 原型用 `claude-opus-5-5`；GUIDE 拒絕分類用 `claude-haiku-5-5`；其餘用 `claude-sonnet-5-5`。費用估算見 [demo-cost-estimate](./demo-cost-estimate.md)。

「理由」欄是依官方說明的模型定位與任務形狀所做的建議。**沒有一項在 Claude 上實測過**（本輪只寫文件、沒有 API 金鑰）；實測後再改。

| 任務 | 典型資料分級 | 路徑 | 建議模型 | 理由 |
| --- | --- | --- | --- | --- |
| F02 反問補齊 | 混合（使用者上傳檔可能是機敏） | 依 R2 | `claude-sonnet-5-5`；有機敏檔時走地端 | 一次一題、要讀懂草稿缺什麼；延遲要短（對話）。Sonnet 定位為速度與能力平衡。 |
| F03 痛點分群 | exportable（公開貼文，demo 為種子） | 雲端 | `claude-sonnet-5-5` | 數十到上百則貼文的分群與引述對應；長 context 能力用得上。 |
| F04 人設、辯論 | exportable（由 F03 結果產生） | 雲端 | 人設與辯論：`claude-sonnet-5-5`；辯論多輪各角色同一模型 | 多輪生成，量大；Opus 成本是 Sonnet 2 倍，先用 Sonnet，品質不足再升。 |
| F04 相似度抽查題目組裝 | 同上 | 不需模型 | — | 抽查由人判斷，系統只抽樣、配對（見規格）。 |
| F05 缺口分析、問卷草擬 | exportable | 雲端 | `claude-sonnet-5-5` | 矩陣整理＋題目草擬；要判斷「證據已足夠的不問」。 |
| F06 開放題分群 | 預設 exportable；若問卷含可識別個人的回答則 sensitive | 依 R2 | `claude-sonnet-5-5`；機敏時地端 | 同 F03 的分群形狀。分數統計由程式算，不經模型。 |
| F07 概念書 | exportable（引用來源若有機敏則依 R2） | 依 R2 | `claude-opus-5-5` | 7 段長文、每段要對證據與「未驗證」標示；官方定位 Opus 為知識工作主力。一份專案通常只產幾次，成本可接受（金額待實測）。 |
| F08 視覺提案（3 案） | exportable | 雲端 | `claude-sonnet-5-5` | 結構化的文字提案（版面、色彩、元件清單），非寫程式。 |
| F08 HTML 原型 | exportable | 雲端 | `claude-opus-5-5` | 產出可互動的單檔 HTML，屬寫程式任務；官方定位 Opus 為長時間寫程式主力。 |
| F09 AI 受測人設 | 依引用的真人證據（多半是 sensitive 的訪談） | 依 R2 | 只引用 exportable 證據時 `claude-sonnet-5-5`；引用到機敏證據時地端 | 人設內容會帶著真人證據的特徵，R3 讓它繼承分級。 |
| F10 AI 受測（點擊、放聲思考） | exportable（原型＋人設）；人設若為 sensitive 則地端 | 依 R2 | `claude-sonnet-5-5`（看截圖＋選下一步） | 每步一次呼叫、步數多，要快；所有現行 Claude 模型都支援圖片輸入。8B 地端版本見 §5。 |
| F10 卡點、熱點彙整 | 由程式從點擊紀錄計算 | 不需模型 | — | 熱點圖、路徑、卡點次數都是統計，不讓模型算數字（ai-06）。 |
| F11 離題偵測、接話建議 | sensitive（真人受訪現場） | **只地端** | `qwen3-vl:8b-instruct` | 現場逐字稿＝機敏。能力見 §5。 |
| F12 個資遮蔽建議 | sensitive（未遮蔽原文） | **只地端** | 規則（regex）＋ `qwen3-vl:8b-instruct` | 遮蔽前的原文不可外送，是整個邊界的起點。 |
| ONPR 機敏分析 | sensitive／unknown | **只地端** | `qwen3-vl:8b-instruct` | 照 [ONPR 規格](./ONPR-ai-output-spec.md)。 |
| F13 初測報告彙整 | 混合：AI 受測（exportable）＋真人測試（多半 sensitive） | 依 R2 | 全為 exportable 時 `claude-sonnet-5-5`；含機敏時地端 | 報告文字段落由模型寫，數字由程式填（DLVR L10 規則）。 |
| F14 複測對照文字 | 同 F13 | 依 R2 | 同 F13 | 指標差異由程式算，模型只寫說明。 |
| F15「上次為什麼選 A」 | Decision 卡片本身＋引用證據 | 依 R2 | `claude-sonnet-5-5`；含機敏時地端 | 屬 GUIDE 導引模式的一種問題（見規格）。 |
| 既有 PREC、DIRC、DLVR、REDS 草稿 | 依輸入 | 依 R2 | `claude-sonnet-5-5` | 規格不變，只換路徑；需重錄一次 Claude 版錄製（評估計畫 §3）。 |
| 既有 GUIDE 回覆 | 依 context | 依 R2：context 全為 `exportable` 時走雲端；有任何機敏或未知物件時走地端 | `claude-sonnet-5-5`；含機敏時地端 | 對話延遲要短。使用者確認 GUIDE 的非機敏內容可以走雲端（2026-12-21）。 |
| 既有 GUIDE 拒絕分類 | 使用者輸入的一句話（可能含機敏內容） | 依 R2 | `claude-haiku-5-5`；含機敏時地端 | 官方定位 Haiku 為分類、路由類的低延遲任務。分類失敗＝不放行（ADR-010），換模型不改這條。 |

**不需要 AI 的功能**：F01 的表單與檔案上傳本身、F16（唯讀分享連結、上線成效錄入）、F17 的已儲存狀態與版本紀錄。理由見 [規格 §1](./scope-expansion-ai-specs.md#1-總覽每個-f-的-ai-需求)。

---

## 3. 呼叫參數（沿用與調整）

| 項目 | 沿用 | Claude 路徑的調整 |
| --- | --- | --- |
| 結構化輸出 | 地端用 LiteLLM `response_format` → Ollama `format`（T45 實測） | Claude 用官方結構化輸出（JSON schema）。**官方限制**（[Structured outputs schema rules](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules)）：不支援 `maxItems`、`minimum`／`maximum`、`minLength`／`maxLength`，`minItems` 只支援 0 或 1；`additionalProperties` 必須 `false`；所有 strict schema 合計最多 24 個選填欄位。**後果**：ai-02 用 `maxItems` 擋無限重複的作法在 Claude 上不能用，必須改成程式端截斷＋檢查器報錯（見評估計畫 §2）。LiteLLM 是否把 `response_format` 正確轉成 Claude 的結構化輸出：**待實測**（地端那條是 T45 實測過，Claude 這條沒有）。 |
| enum 限制 ID | PREC／DLVR 用 enum 限制可引用的 ID | 照用（enum 有支援）。官方有 enum 大小寫的注意事項，ID 一律小寫英數加連字號。 |
| 逾時 | 全域 120 秒；GUIDE 60 秒 | 文字類沿用；長呼叫改用心跳判斷卡住，見 [ai-calls-resume-and-heartbeat](./ai-calls-resume-and-heartbeat.md)。F07 概念書、F08 HTML 原型輸出長，建議 300 秒（**假設**，待實測後改）。第一次用新 schema 會多一段文法編譯時間（官方說明，快取 24 小時），暖機步驟要包含每個 schema 各呼叫一次。 |
| 思考 | 地端用不思考版（ai-01） | 現行 Claude 模型都是 adaptive thinking，思考 token 算在 `max_tokens` 內。保留 ai-01 的防線：`stop_reason` 是 `max_tokens` 時視為 `model_output_invalid`，不當成空結果。effort 建議設 `low` 或 `medium` 以縮短延遲（**待實測**）。 |
| 預算 | `budget.per_project_cost: null`（Q-005） | 雲端開始有真實費用。`cost` 依官方價格表 × token 計算（含快取讀寫），價格表寫在設定檔、不寫死在程式。上限金額**待使用者決定**（§8 第 1 點）；估算見 [demo-cost-estimate](./demo-cost-estimate.md)。達上限照 FR-CORE-13：新呼叫擋下、run 轉 `BLOCKED_BUDGET`、人工流程照常。 |
| 回放（replay） | `evals/run_eval.py --replay` 讀 `evals/recordings/` | 照用。錄製檔多記 `model`（完整模型 ID）與 `route`；Claude 版錄製放 `evals/recordings/claude-<模型>-*`。demo 備援（runbook 方案 B）不分地端或雲端，一律以人工核對過的錄製回放。 |
| 錯誤碼 | `Run.error_code`：`local_model_unavailable`、`budget_exceeded`、`model_output_invalid`、`timeout`、`internal` | 雲端不可用（網路、429 限流、5xx、金鑰無效）需要一個新的碼：建議 `cloud_model_unavailable`（**要改 ADR-004 A 的列舉**，見 §7）。Claude 拒答（`stop_reason: refusal`）歸 `model_output_invalid`。 |
| 金鑰 | — | `ANTHROPIC_API_KEY` 放本機 `.env`（D-006），不進 repo、不進紀錄。缺金鑰時：應用照常啟動，雲端路徑的呼叫回 `cloud_model_unavailable`，機敏路徑不受影響。 |

---

## 4. 資料邊界的驗收（NFR-01 延伸）

1. **外送 0 次**：每個 F 至少一個「混合輸入」案例：context 裡放一筆 `sensitive`，其餘都是 `exportable`。驗收：ModelCallRecord 的 `route` 全為 `onprem`，雲端呼叫次數 0。
2. **分級往下游傳**：由機敏證據產生的 AI 人設（F09）、報告段落（F13）的 `sensitivity` 必須是 `sensitive`；之後引用它們的呼叫也只走地端。
3. **雲端斷線**：拔網路（或給錯的金鑰）時，可外送任務回 `cloud_model_unavailable`、提供重試與人工，**不**自動跑地端；機敏任務不受影響。
4. **受限制內容**：雲端紀錄（ModelCallRecord、應用日誌）同樣跑 ADR-008 的偵測（6 字連續比對＋個資 regex）。

---

## 5. 地端仍要扛的任務：8B 做得到嗎

判斷只依本機實測過的數字（[local-model-recommendation](./local-model-recommendation.md)、[ONPR 規格](./ONPR-ai-output-spec.md)）。沒測過的一律寫「未實測」，不推估。

| 任務 | 需要的能力 | 本機現況 | 判斷 | demo 呈現 |
| --- | --- | --- | --- | --- |
| ONPR 機敏分析 | 讀逐字稿段落、指出疑慮並標來源段落 | 實測過：暖機後每份約 11 秒、冷啟動約 57 秒；檢查器通過 | **做得到** | 現場跑，錄製備援 |
| F12 個資遮蔽建議（文字） | 找出姓名、電話、Email、身分證號、地址、公司名 | 電話、Email、身分證號可用 regex（ADR-008 已定）。姓名、地址、公司名要靠模型，8B 在這類任務上**未實測** | regex 部分做得到；模型部分**未實測** | **現場跑**（使用者決定 C）；錄製回放為備援 |
| F12 轉錄（語音轉文字） | 地端語音辨識 | qwen3-vl 不吃音訊；另裝地端語音辨識（[local-asr-selection](./local-asr-selection.md)） | 8B 不負責；由語音辨識負責，品質**待實測** | **展示機現場跑**；錄製回放為備援 |
| F12 影片人臉模糊 | 人臉偵測＋影像處理 | 屬影像處理流程（ADR-008），不是語言模型任務；本機未安裝也未測 | 現有 8B **不適用** | 放示範圖，標「錄製示範」（PM 決定） |
| F11 即時逐字稿 | 串流語音辨識 | 展示機另裝地端語音辨識（CUDA） | **待實測** | **展示機現場跑**；錄製回放為備援 |
| F11 離題偵測、接話建議 | 讀最近幾句逐字稿＋訪綱，判斷是否離題並建議一句接話 | 文字任務形狀接近 GUIDE；GUIDE 暖機實測 2–12 秒。「即時」要多快沒有定義，F11 本身**未實測** | **未實測**；就算可行也會有數秒延遲 | **展示機現場跑**；錄製回放為備援 |
| F09／F10／F13 的機敏分支 | 依 R2 落到地端時 | 8B 的 PREC／DLVR 實測過能產出（DLVR 約 8–19 秒），但多輪 AI 受測（F10）與長報告**未實測** | **未實測** | 機敏分支以錄製回放示範；demo 主線用可外送資料走 Claude |

**影響**：F11 與 F12 是本次範圍擴大中最依賴地端的部分，使用者決定（C，2026-12-21）：展示機（RTX 5060 Ti 16GB、CUDA）另裝地端語音辨識，F11 即時轉錄與離題偵測、F12 轉錄與遮蔽建議**現場跑**，錄製回放降為備援（[f11-f12-recording-plan](./f11-f12-recording-plan.md)）；人臉模糊仍放示範圖；地端 LLM 維持 8B。安裝與驗證步驟見 [demo-machine-asr-setup](./demo-machine-asr-setup.md)。

---

## 6. 待實作設定（`configs/model-routing.yaml`，本輪不改）

等使用者說「開始開發程式碼」後再套用。以下是建議的形狀，欄位名可由工程調整：

```yaml
routes:
  sensitive: onprem
  unknown: onprem
  exportable: cloud          # 由 onprem 改成 cloud（D-006）

budget:
  per_project_cost: null     # 金額待使用者決定（Q-005）

models:
  onprem:
    client: litellm
    model: ollama_chat/qwen3-vl:8b-instruct
    api_base: http://localhost:11434
    timeout: 120
  cloud:
    client: litellm
    api_key_env: ANTHROPIC_API_KEY   # 只寫環境變數名，值放 .env
    default_model: claude-sonnet-5-5
    timeout: 120
    per_task:                        # 依 §2 總表
      F07_concept_book:   { model: claude-opus-5-5,  timeout: 300 }
      F08_html_prototype: { model: claude-opus-5-5,  timeout: 300 }
      GUIDE_CLASSIFY:     { model: claude-haiku-5-5, timeout: 30 }
    pricing_usd_per_mtok:            # 官方價格表，2026-12-21 查閱
      claude-opus-5-5:   { input: 4,    output: 20 }
      claude-sonnet-5-5: { input: 2,    output: 10 }
      claude-haiku-5-5:  { input: 0.10, output: 0.50 }   # prompt ≤100,000 token；超過時 0.50／2.50（官方依 prompt 長度分級）
```

應用啟動檢查（沿用現有 `core/model_gateway.py` 的做法）：`sensitive` 或 `unknown` 設成 `cloud` 時啟動失敗。新增：`exportable: cloud` 但缺金鑰時**不**啟動失敗，只讓雲端呼叫回 `cloud_model_unavailable`（這樣只有地端時也能 demo 機敏流程）。

---

## 7. ADR 要改的地方（給架構師 T94 參考，本檔不改 ADR）

| ADR | 位置 | 建議修改 |
| --- | --- | --- |
| ADR-003 | §3 規則表、「Demo 範圍決定」 | demo 不再是單一路由：`exportable` → 雲端（Claude），依 D-006。新增 R2「整個呼叫取最嚴分級，由閘道在組 prompt 後判斷」與 R3「AI 產出繼承來源最嚴分級」。B2「不自動改走」擴大成雙向：雲端失敗也不自動改走地端（是否加「改用地端重試」按鈕待使用者決定）。 |
| ADR-003 | §4 重新評估觸發 | 加一條：雲端供應商的資料保存條款（是否保存請求內容、保存多久）不符合專案政策時重審。 |
| ADR-004 附錄 A | `Run.error_code` 列舉 | 加 `cloud_model_unavailable`。 |
| ADR-004 附錄 A | ModelCallRecord | `route` 列舉由 `{onprem, external}` 沿用即可；建議加 `model`（完整模型 ID）欄位，讓成本可依模型核算。 |
| ADR-004 附錄 A | 新物件 | 範圍擴大的 AI 產出物件已由架構師在附錄 A.12（T97）定名：PainPointCluster、SyntheticPersona、DebateSession（`turns`）、Survey、ConceptBook、PrototypeVersion、SyntheticTestRun、LiveSession；本規劃與 [規格 §3](./scope-expansion-ai-specs.md#3-共通規則每個-f-都適用) 已對齊。 |
| ADR-009 | demo 技術選型 | 「demo 只有地端單一路由」由 D-006 取代：加入 Anthropic API（經 LiteLLM）。 |
| ADR-007 | 原型沙箱 | F08 自動產生的 HTML 要在沙箱執行，規格的檢查項見 [規格 F08](./scope-expansion-ai-specs.md#f08-視覺提案與-html-原型)；存放與分享方式待使用者決定（簡報待決第 5 點）。 |
| ADR-008 | 影音處理 | 首版要做轉錄與人臉模糊（D-005）；demo：轉錄在展示機以地端語音辨識現場跑、人臉模糊放示範圖（§5）。即時轉錄是常駐的串流工作，不適合排在 `local_gpu` 佇列「影音最低優先」之後，佇列設計要另外處理（給架構師）。 |

---

## 8. 需要使用者決定

**已決定（2026-12-21，使用者，PM 轉述）**：模型採混用方案（原第 2 點）；雲端失敗提供由人按下的「改用地端重試」（原第 3 點）；原第 4 點先決定不安裝，之後改為**選項 C**：展示機安裝地端語音辨識，F11、F12 現場跑、錄製回放為備援（見 §5）。

仍待決定：

1. **雲端預算**：每案上限金額（`budget.per_project_cost`）與 demo 期間總額：**待使用者決定**。每次完整 demo 的估算見 [demo-cost-estimate](./demo-cost-estimate.md)（估算，未實測）。
2. **雲端資料保存**：可外送資料送到 Anthropic 後的保存條款是否符合專案政策（屬資料負責人確認事項，待確認）。
