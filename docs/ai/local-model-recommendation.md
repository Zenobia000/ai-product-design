# 本機小模型建議（demo）

> **版本:** v0.2 | **更新:** 2026-12-21 | **狀態:** 建議（T17 建立；**T45 在本機實測後更新推薦**）
>
> **T45 結論（先看這段）**：推薦 **`qwen3-vl:8b-instruct`**（不思考版）。預設標籤 `qwen3-vl:8b` 是 Thinking 版，思考 token 會吃光 4096 context，PREC／DLVR 回空白，**不要用**。本機（RX 5700 XT 8 GB，Vulkan）100% GPU：一輪 PREC＋DIRC＋DLVR 約 31 秒，3 輪檢查器全過。詳細數字見 [`evals/README.md` §2.5](../../evals/README.md)。
>
> **上游**：ADR-009 §2.6（分支 `docs/adr-tech-stack-proposal`，提議中）：應用內模型閘道＋LiteLLM SDK＋本機小模型（Ollama，假設），型號與硬體待 AI科學家定；ADR-003（Proposed）；Q-004（demo 部分）。
>
> **資訊來源與限制**：型號清單依撰寫者的訓練資料（至 2026 年中）加一次網路搜尋（第三方整理，見文末）；**Ollama 官方 library 頁沒有直接查到**。所有型號標籤、檔案大小與硬體需求都要在展示機上以 `ollama pull` 實際確認後才算數；下表硬體欄位是**估計**。

---

## 1. demo 對模型的需求

| 需求 | 來自 | 說明 |
| --- | --- | --- |
| **看得懂截圖** | PREC（AI 預檢用 VLM 判讀原型畫面，ADR-007） | 只用一個模型就要能吃圖片；否則 PREC 要另配視覺模型，違反「單一路由」 |
| 繁體中文輸入與輸出 | 全部模組、NFR-03 | 主要風險是**輸出混入簡體字**；種子資料都是繁中 |
| 穩定輸出 JSON schema | T04、T11、T17 的輸出規格 | Ollama 的結構化輸出（`format` 傳 JSON schema）會在解碼時限制格式，所以**語法層**大致有保障；**語意層**（引用不存在的證據、越權欄位）由各模組檢查器把關 |
| 能在一台展示機跑 | ADR-009、D-003 | 展示機規格**待確認** |
| 不需要強推理 | demo 任務是分類、摘要、依證據草擬 | 小模型夠用；品質不是 demo 驗收條件（各 AI 指標 demo 只記錄） |

---

## 2. 候選

| | A. Qwen3-VL 8B | B. Gemma 3 12B | C. 輕量備案：Gemma 3 4B 或 Qwen3-VL 4B |
| --- | --- | --- | --- |
| Ollama 標籤（待實機確認） | `qwen3-vl:8b` | `gemma3:12b` | `gemma3:4b`／`qwen3-vl:4b` |
| 看截圖 | 可（視覺語言模型） | 可（原生多模態） | 可 |
| 中文能力 | 強；中文是主要訓練語言之一。**風險：繁中提示下仍可能混入簡體字**，待實測 | 中等偏好；多語言模型，繁中可用但用詞可能較生硬，待實測 | 明顯較弱；摘要與草擬品質可能不足以展示 |
| 硬體（**估計**，4-bit 量化） | 獨顯約 8 GB VRAM，或 16 GB 以上統一記憶體（Apple Silicon） | 獨顯約 12 GB VRAM，或 24 GB 以上統一記憶體 | 約 4–6 GB VRAM，或 8–16 GB 記憶體；可 CPU 跑但很慢 |
| 穩定輸出 schema | 搭配 `format` 限制可用；第三方評測指出**不加限制時**會出現 code fence、前置說明文字、自行換 schema | 第三方整理描述其 JSON 輸出輕量穩定；搭配 `format` 限制 | 搭配 `format` 限制可用；語意錯誤率預期較高 |
| 適合 | 預設推薦 | 展示機較強、或 A 的簡體字問題壓不下來時 | 展示機只有筆電內顯時 |

**不列入的選項**：

- 台灣在地繁中模型（例如 TAIDE、Breeze 系列）：繁中用詞最自然，但多為純文字，PREC 的截圖判讀要另配模型，打破單一路由；Ollama 上的可得性也未確認。
- 更新或更大的型號（例如 Gemma 4 26B／31B、Qwen 3.5／3.6 系列）：搜尋顯示已陸續出現，但大小超出一般展示機，或 Ollama 支援狀態不明。展示機若有 24 GB 以上 VRAM，可再評估。

---

## 3. 推薦

**推薦 A：Qwen3-VL 8B 的 Instruct 版（Ollama 標籤 `qwen3-vl:8b-instruct`）**，B（Gemma 3 12B）為第一備案。

> T45 實測補充：同為 Qwen3-VL 8B，Ollama 預設標籤 `qwen3-vl:8b` 是 Thinking 版（`renderer qwen3-vl-thinking`），而且關不掉思考；Instruct 版（`renderer qwen3-vl-instruct`）速度約快 10 倍，DIRC 一致率也較高（4/5 vs 3/5）。在本機 8 GB VRAM 上，12B 放不下，所以這次沒有實測 B。

理由：一個模型同時處理截圖與中文，符合 demo 單一路由；硬體門檻最低的「夠用」選項；schema 穩定性靠 Ollama 格式限制加各模組檢查器兩層把關，不單靠模型本身。

**主要風險與對策**：

1. **簡體字混入**：系統提示明寫「只用繁體中文（台灣用語）」；建議在各檢查器加一條「輸出含常見簡體字」的警告（本輪不做，列為待辦）。若實測壓不下來，改用 B。
2. **展示機硬體未知**：若只有內顯或 8 GB 記憶體，降到 C，並在展示時說明 AI 品質不是本輪驗收項目。
3. **型號標籤變動**：以第 4 節實測為準，不以本表為準。

---

## 4. 定案前的實測（建議由工程開發在展示機上跑，約半天）

1. `ollama pull` A、B（必要時 C），記錄實際檔案大小與記憶體占用。
2. 用 T04／T11／T17 的種子輸入，各跑一次 PREC、DIRC、REDS、DLVR 的提示（帶 `format` JSON schema），把輸出餵給對應檢查器。
3. 每個候選記錄：檢查器結束碼與降級筆數、單次耗時（`latency_ms`）、輸出是否混入簡體字（人工看）。
4. 選「檢查器降級最少、耗時可接受、沒有簡體字」者；結果回寫本檔與 ADR-009 待確認第 2 項。

這份實測**不是 production 評估**，只用來挑 demo 能穩定展示的型號。

---

## 5. 待確認

| # | 事項 | 找誰 |
| --- | --- | --- |
| 1 | 展示機是否就用這台（T45 已實測：可用，100% GPU）；換機器要重跑 `evals/README.md` §3 | PM→使用者 |
| 2 | DLVR 單次耗時可接受門檻（實測 8～17 秒，首次載入多 30～40 秒） | PM→使用者 |
| 3 | ~~實測由誰做~~：AI科學家，T45 已完成 | — |
| 4 | Thinking 版 `qwen3-vl:8b` 已下載在 D 槽（6.2 GB），不再使用；要不要刪除 | PM→使用者 |

---

## 6. 展示機候選（RTX 5060 Ti，待確認）

> 新增於 T105b（2026-12-21）。PM 告知：另一台裝 NVIDIA RTX 5060 Ti 的機器可以當 demo 錄影機。**我們碰不到那台機器**，以下只是驗證清單；VRAM、速度、能同時跑什麼全部**待確認**，不填數字。由能操作那台機器的人照做，結果回寫本節。

**要驗證的事**：

| # | 驗證項 | 怎麼驗 | 記錄什麼 | 通過的意思 |
| --- | --- | --- | --- | --- |
| V1 | 顯示卡與 VRAM | `nvidia-smi` | 型號、VRAM 總量、驅動版本 | 記下實際 VRAM（**待確認**）；不要用 Windows 工作管理員或 WMI 的數字（[ai-09](../lessons-learned/ai-09-wmi-vram-4gb-cap.md)） |
| V2 | Ollama 用 CUDA | 安裝官方 Ollama，設 `OLLAMA_MODELS`（[ai-08](../lessons-learned/ai-08-ollama-models-env-not-picked-up.md)），`ollama serve` 的 log 看偵測到的 GPU 與後端；跑一次模型後 `ollama ps` | log 中的 GPU 後端、`ollama ps` 的 PROCESSOR 欄 | 後端是 CUDA，模型 100% 在 GPU |
| V3 | 模型 | `ollama pull qwen3-vl:8b-instruct`（**不要**用預設 `qwen3-vl:8b`，那是思考版，[ai-01](../lessons-learned/ai-01-thinking-model-empty-output.md)） | 模型大小、載入後 VRAM 占用 | 能完整載入 |
| V4 | 8B 速度 | 依 [`evals/README.md`](../../evals/README.md) §3 跑 PREC、DIRC、DLVR、GUIDE、ONPR 的 `--live`，冷啟動一次、暖機後各三次 | 每個模組的 `latency_ms`、冷啟動時間 | 只記錄，與本機（RX 5700 XT）的實測並列；不設門檻（使用者決定：只記實際值） |
| V5 | 品質 | 同 V4 的輸出跑檢查器 | 檢查器結束碼、降級筆數、有無簡體字 | 與本機結果一致或更好 |
| V6 | 同時跑什麼 | 模型載入後，再開第二個模型請求，或同時跑一個影音處理工作（若有工具） | 兩者並行時的 VRAM 峰值、各自耗時、有無記憶體不足錯誤 | 決定 `local_gpu` 佇列能否放寬到同時 2 件（見 [ai-calls-resume-and-heartbeat §3](./ai-calls-resume-and-heartbeat.md#3-分佇列與同時數量ai-呼叫相關部分)）；沒驗前維持 1 |
| V7 | 錄影 | 錄影軟體與 Ollama 同時跑，重複 V4 一次 | 錄影期間的耗時變化 | 錄影不讓模型掉出 GPU |

**F11、F12 錄製檔能不能在那台機器上重錄**：

- 可以重錄的部分：F11 離題判斷與接話建議、F12 模型層遮蔽建議都只需要地端 `qwen3-vl:8b-instruct` 加種子逐字稿，不需要語音辨識或人臉偵測。V2～V5 通過後，照 [f11-f12-recording-plan](./f11-f12-recording-plan.md) §3 的案例重錄即可。
- 重錄後錄製檔的 `_note` 要寫明機器（RTX 5060 Ti）與日期，`latency_ms` 會是那台的值；回放時的節奏跟著改變，demo 腳本提到的秒數要同步更新。
- 同一個模型、同一份提示詞，換顯卡後輸出仍可能不同，**重錄後一定要重新人工核對**（f11-f12-recording-plan §5），不能沿用本機錄製的核對結果。
- 不能重錄的部分：語音轉文字、人臉模糊。這兩項本來就不錄（逐字稿人工撰寫、人臉模糊放示範圖），換機器也不變。

**待確認**：那台機器由誰操作驗證；是否只當錄影機，還是也當現場展示機（若當展示機，[demo runbook](../demo/runbook.md) 的開機與 Ollama 檢查步驟要改成 NVIDIA 版本）。

---

**搜尋來源**（第三方，2026；僅作候選參考）：
[Best Vision Models You Can Run Locally（InsiderLLM）](https://insiderllm.com/guides/vision-models-locally/)、
[PhotoPrism：Ollama models](https://docs.photoprism.app/user-guide/ai/ollama-models/)、
[PhotoPrism：Vision Model Comparison](https://docs.photoprism.app/developer-guide/vision/model-comparison/)、
[qwen-vlmbench（Hugging Face）](https://huggingface.co/AbstractPhil/qwen-benchmark)、
[Ollama：new engine for multimodal models](https://registry.ollama.ai/blog/multimodal-models)、
[Roboflow：Gemma 3 12B vs Qwen3 VL 8B](https://playground.roboflow.com/ocr/gemma-3-12b-vs-qwen3-vl-8b-instruct)
