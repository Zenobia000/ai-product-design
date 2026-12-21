# 範圍擴大評估計畫（demo）

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿（T95）
>
> **語域**：L3。
>
> **範圍**：[scope-expansion-ai-specs](./scope-expansion-ai-specs.md) 每個功能要加的檢查器與錄製案例；換到 Claude 後，[ai-01～ai-10](../lessons-learned/README.md) 哪些坑還要守。路由見 [model-routing-plan](./model-routing-plan.md)。
>
> **本輪只寫計畫**：`evals/` 的程式、資料、錄製都不動，等使用者說「開始開發程式碼」後由 PM 派工實作。

---

## 1. 每個功能的檢查器與錄製案例

沿用 [`evals/`](../../evals/) 的管線：提示詞 → 動態 schema（enum 限制 ID）→ 模型或回放 → schema 驗證 → 組裝契約物件 → 功能檢查器 → CORE 檢查器（ModelCallRecord）。每個功能至少三組錄製：`good`（應通過）、`bad`（人工改壞，應被抓到）、`mixed-sensitivity`（混一筆機敏，應全走地端）。

| 功能 | 檢查器（建議檔名） | 檢查項 | 錄製案例 |
| --- | --- | --- | --- |
| F02 | `F02-check_output.py` | `target_field` 是空欄位；同欄位不連問；`ai_inferred` 必無引用、`file` 必有引用；`done` 時問題為空 | good（3 輪）、bad（重問同欄位、ai_inferred 帶引用）、mixed（上傳一份機敏檔） |
| F03 | `F03-check_output.py` | 引述逐字比對；每則貼文最多一群；群數與引述數上限；人數由程式算（輸出中不得有數字欄位）；`who` 只用輸入值 | good、bad（改寫過的引述、一則貼文兩群）、subscribe 第二組種子 |
| F04 | `F04-check_output.py` | `stance` 合法；`responds_to` 只指向先前發言；無引用的發言不得進 `agreed`；`unresolved` 有來源發言；人設名不等於種子真人姓名 | good（3 輪）、bad（指向未來發言、無引用卻進 agreed）、PARTIAL（第 2 輪失敗） |
| F04 相似度 | `F04-similarity_sample.py`（程式，不是模型） | 抽樣隨機、配對同群、打亂順序；結果以「像：x／n」呈現 | 固定亂數種子的錄製 |
| F05 | `F05-check_output.py` | 非 unknown 的矩陣格都有引用；每條假設被問或有證據地略過；評價引述逐字比對；題數上限 | good、bad（has 無引用、假設沒處理） |
| F06 | 共用 F03 檢查器（換欄位名） | 同 F03 | good、mixed（回答標機敏 → 地端） |
| F07 | `F07-check_output.py` | 7 段各一次；每段有引用或未驗證；引用在輸入中且未撤回；數字出現在輸入（沿用 DLVR L10）；MVP 目標值無來源時為「待確認」；不得把 AI 人設當證據引用 | good、bad（缺段、捏造數字、引用撤回證據） |
| F08 | `F08-check_html.py` | H1～H5（見規格）；提案恰好 3 個 | good、bad（外部 script、hotspot 指向不存在畫面、無示範資料標示） |
| F09 | `F09-check_output.py` | `grounded_on` 只引用輸入證據；校準狀態由程式判斷；分級繼承正確 | good、mixed（引用機敏證據 → 人設為 sensitive、後續 F10 走地端） |
| F10 | `F10-check_session.py` | 每步 `hotspot_id` 合法；步數上限；統計重算一致；低信心規則 | good（2 人設 × 2 任務）、bad（點不存在熱區）、give_up 案例 |
| F11 | `F11-check_output.py` | `current_topic` 合法；只在離題時有建議；建議不含個資（ADR-008 偵測）；紀錄不含內容 | 錄製回放：一段含離題、一段全程在題 |
| F12 | `F12-check_output.py` | 規則層對種子個資 100% 抓到；`span` 逐字比對；模型失敗時不放行；紀錄不含 `span` 原文 | good、bad（span 不在原文）、model-down（只剩規則層） |
| F13、F14 | `REPORT-check_output.py` | 數字與程式算值一致；真人與 AI 發現分列；低信心 AI 發現不在報告；片段全部已遮蔽；未設門檻時不判定 | good、bad（AI 發現寫成「使用者」、數字不符） |
| F15 | 沿用 GUIDE 檢查器 | `citations` 含被問的 Decision；沒寫理由時不得推測 | GUIDE 種子加 2 題 |
| 續跑與心跳 | 擴充 `CORE-check_model_calls.py`（`call_key` 去重） | RS-1～RS-9，見 [ai-calls-resume-and-heartbeat §5](./ai-calls-resume-and-heartbeat.md#5-評估計畫要補的案例) | 中斷模擬錄製 |
| 改用地端重試 | 擴充 `CORE-check_model_calls.py` | 雲端失敗後，只有人按下才出現 `route=onprem` 的同一 `call_key` 呼叫；沒按就沒有 | 雲端斷線＋人按下、雲端斷線＋沒按 兩組 |
| 即時轉錄（F11、F12 現場跑） | `ASR-check_transcript.py`（建議） | T1 輸出全為繁體（簡體字數＝0，轉換後）；T2 規則層遮蔽後畫面文字不含 Email、手機、身分證號；T3 字錯率依參考腳本計算（只記錄，不設門檻）；T4 每段處理時間與 rtf（只記錄）；T5 原始音訊與未遮蔽文字不進任何紀錄（ADR-008 偵測）；T6 執行時無對外連線（[setup S4](./demo-machine-asr-setup.md#s4-機敏資料不外送15-分鐘必做)，展示前人工驗證，程式期改成自動測試） | 展示機上用 S5 三段虛構腳本錄音；與錄製備援共用 |
| F11、F12 錄製 | 見 F11、F12 列 | 錄製案例 R-F11-1～3、R-F12-1～4，見 [f11-f12-recording-plan](./f11-f12-recording-plan.md) | 同左 |
| 路由（全部） | 擴充 `CORE-check_model_calls.py` | mixed 案例的 `route` 全為 `onprem`；`model` 欄位與路由一致（onprem 只能是地端模型）；雲端錯誤碼正確 | 每個功能的 mixed 錄製；一組雲端斷線錄製 |

**既有功能**（PREC、DIRC、DLVR、GUIDE、REDS）：規格不變，用 Claude 重錄一次 `claude-sonnet-5-5-*` 錄製，跑原本的檢查器。人工核對後替換 demo 備援中走雲端的那幾段。

---

## 2. ai-01～ai-10 在 Claude 上還要不要守

判斷依官方文件與坑的成因。「可能消失」只是預期，**一律保留檢查**，因為機敏資料仍走地端 8B，同一份程式要兩條路都過。

| 坑 | 成因 | Claude 路徑 | 結論 |
| --- | --- | --- | --- |
| [ai-01](../lessons-learned/ai-01-thinking-model-empty-output.md) 思考模型輸出空白 | 思考 token 吃光輸出上限 | 現行 Claude 模型都是 adaptive thinking，思考 token 算在 `max_tokens` 內（官方說明），仍可能被截斷 | **要守**：`stop_reason=max_tokens` 判為 `model_output_invalid`；`max_tokens` 依任務設定 |
| [ai-02](../lessons-learned/ai-02-array-infinite-repeat.md) 陣列無限重複 | 小模型重複生成 | 機率預期較低，但 **Claude 結構化輸出不支援 `maxItems`**（官方 schema 限制），原本的防線失效 | **要守，改作法**：程式端截斷＋檢查器報錯；schema 依路由產生兩種版本（地端有 `maxItems`、雲端沒有） |
| [ai-03](../lessons-learned/ai-03-retracted-evidence-leak.md) 撤回證據外洩 | 組 prompt 時沒過濾 | 與模型無關 | **要守** |
| [ai-04](../lessons-learned/ai-04-citation-format-drift.md) 引用格式漂移 | 自由文字裡的引用格式 | 預期較少，但 Markdown 內文不受 schema 控制 | **要守**：正規化與檢查照舊 |
| [ai-05](../lessons-learned/ai-05-simplified-chinese-leak.md) 簡體字混入 | 模型語言偏好 | 預期較少，未實測 | **要守**：繁中檢查照舊 |
| [ai-06](../lessons-learned/ai-06-small-model-fabricated-numbers.md) 捏造數字 | 模型自己算或編數字 | 較大的模型仍可能自行推算 | **要守**：數字由程式算、L10 檢查照舊 |
| [ai-07](../lessons-learned/ai-07-refusal-with-next-actions.md) 拒絕時還給下一步 | 組裝規則 | 與模型無關 | **要守** |
| [ai-08](../lessons-learned/ai-08-ollama-models-env-not-picked-up.md) Ollama 模型路徑 | 本機環境 | 不適用雲端；地端仍適用 | 地端路徑要守 |
| [ai-09](../lessons-learned/ai-09-wmi-vram-4gb-cap.md) WMI 顯存 4GB | 本機環境 | 不適用雲端；地端仍適用 | 地端路徑要守 |
| [ai-10](../lessons-learned/ai-10-8-char-match-misses-paraphrase.md) 8 字比對漏抓改寫 | 偵測方法 | 與模型無關；雲端紀錄同樣要偵測 | **要守**（6 字＋個資 regex） |

**Claude 路徑的新風險**（官方文件所載，未實測）：

1. schema 限制：所有 strict schema 合計最多 24 個選填欄位、16 個聯合型別欄位；超過會回 400。規則：schema 欄位一律列為必填，選填用空字串或空陣列表示。
2. 第一次使用某個 schema 有文法編譯延遲（快取 24 小時）：demo 前暖機要把每個 schema 各呼叫一次。
3. enum 大小寫注意事項：ID 一律小寫。
4. 限流（429）與網路錯誤 → `cloud_model_unavailable`；要有斷線錄製。
5. `stop_reason: refusal` → `model_output_invalid`。

---

## 3. 執行順序（程式期）

1. 路由與錯誤碼（CORE 檢查器擴充、mixed 錄製）先做；這是外送 0 次的保證，其他功能都依賴它。
2. 既有功能用 Claude 重錄並跑原檢查器。
3. 新功能依 demo 主線順序：F02 → F03 → F04 → F05 → F06 → F07 → F08 → F09／F10 → F13／F14 → F15。
4. 地端：F12 規則層（與 `_restricted.py` 一起）→ F11、F12 模型層錄製回放。
5. 每項完成後跑 `python evals/test_checks.py`，並照 [人工核對流程](./human-review-procedure.md) 核對錄製後放進 `evals/recordings/demo-backup/`。

---

## 4. 待確認

- 每個功能一次呼叫的實際 token 與費用：Claude 實測後回報，取代 [demo-cost-estimate](./demo-cost-estimate.md) 的估算。
- 本檔標「假設」的數量與門檻，實測後調整。
