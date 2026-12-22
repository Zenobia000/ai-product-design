# 地端語音辨識選型（F11、F12，展示機）

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿（T105d）
>
> **語域**：L2/L3 橋接。
>
> **來源**：使用者決定 C（2026-12-21，PM 轉述）：展示機（RTX 5060 Ti 16GB、CUDA）安裝地端語音辨識，F11 即時轉錄與 F12 轉錄現場跑，錄製回放為備援。安裝與驗證步驟見 [demo-machine-asr-setup](./demo-machine-asr-setup.md)。
>
> **資料來源**：各專案官方 GitHub 與 Hugging Face 模型卡，2026-12-21 查閱（網址列在 §5）。表中引用的數字都是**官方頁面在它自己的條件下**的數字，不是我們的實測；展示機上的品質、延遲、VRAM 全部**待實測**。

---

## 1. 需求

| # | 需求 | 理由 |
| --- | --- | --- |
| N1 | 完全離線：辨識時不得有任何網路呼叫或遙測 | 訪談音訊屬機敏，全程只在地端（ADR-003、ADR-008） |
| N2 | 繁體中文、台灣口音、中英夾雜 | 受訪者是台灣使用者；產品訪談常夾英文名詞 |
| N3 | NVIDIA CUDA，Windows 可用 | 展示機 RTX 5060 Ti、Windows |
| N4 | F11 要「近即時」：邊講邊出字；F12 是整段事後轉錄 | 兩種用法 |
| N5 | 與 `qwen3-vl:8b-instruct` 同時放在 16GB VRAM | 地端 LLM 維持 8B（使用者決定） |
| N6 | 授權允許 demo 使用 | — |

---

## 2. 候選比較

| 候選 | 授權（官方） | 台灣華語、中英夾雜的證據（官方） | CUDA、Windows | 即時（串流） | VRAM、速度（官方數字與條件） |
| --- | --- | --- | --- | --- | --- |
| **Breeze-ASR-25**（MediaTek Research，以 Whisper-large-v2 微調） | Apache-2.0 | **有**：模型卡宣稱針對台灣華語與中英夾雜最佳化。字錯率（WER，越低越好）與 Whisper large-v2／large-v3 比較：CommonVoice16-zh-TW 7.97 vs 9.84／8.95；中英夾雜 CSZS-zh-en 13.01 vs 29.49／26.43；ASCEND-MIX 16.38 vs 21.01／25.13。也有它**沒贏**的資料集：Formosa-Course 9.94 vs large-v2 9.50、FormosaSpeech 22.09 vs large-v3 21.22 | 模型本身是 Hugging Face 格式；要用 faster-whisper（CUDA）須**自行轉換**成 CTranslate2 格式，官方沒有提供轉換版 | 本身不串流；靠執行環境切段 | 官方沒有提供；體積與 Whisper-large-v2 相同等級 |
| **Whisper large-v3-turbo**（OpenAI） | MIT | 支援 99 種語言；**沒有**台灣華語的官方數字；沒有說明是否輸出繁體 | 同上（經 faster-whisper 或 whisper.cpp） | 同上 | 模型卡：809M 參數（large-v3 剪枝，解碼層 32→4）；VRAM 官方沒寫 |
| **Whisper large-v3**（OpenAI） | Apache-2.0 | 同上；官方宣稱比 large-v2 錯誤減少 10%～20%（非台灣專屬） | 同上 | 同上 | 官方沒寫 |
| **SenseVoice／Paraformer**（FunASR） | 程式碼 MIT；**模型權重另有授權**（FunASR Model License），商用與否在官方 issue 中仍有疑問 | **沒有**台灣專屬數據；官方沒說輸出繁體或簡體 | 經 PyTorch `device="cuda"` | Paraformer 有官方串流版；SenseVoice 沒有官方串流 | 官方沒寫；模型預設從 ModelScope 或 HF 下載，遙測行為官方沒寫 |

**執行環境**（跑上面模型的程式）：

| 執行環境 | 授權 | CUDA | 即時 | 離線與遙測（官方） |
| --- | --- | --- | --- | --- |
| **faster-whisper**（SYSTRAN，CTranslate2） | MIT | 需 CUDA 12＋cuDNN 9（新版 CTranslate2 只支援這組）；Windows 可用官方 README 指向的整包 NVIDIA 函式庫 | 不內建串流；內建 Silero VAD（去除無聲段），可用「VAD 切段＋逐段辨識」做近即時 | 可從本機資料夾載入模型；設 `HF_HUB_OFFLINE=1` 時不連 Hugging Face，`HF_HUB_DISABLE_TELEMETRY=1` 關閉 HF 函式庫遙測。官方效能表（large-v2、beam 5、RTX 3070 Ti 8GB）：fp16 4,525MB、int8 2,926MB |
| **whisper.cpp**（ggml） | MIT | `-DGGML_CUDA=1` 自行編譯；Windows 可用 MSVC | 有 `whisper-stream` 範例（官方稱「naive」，每 0.5 秒取樣麥克風） | 推論時沒有文件記載的網路呼叫；VRAM 官方沒寫 |

---

## 3. 推薦

**推薦：Breeze-ASR-25，以 faster-whisper（CUDA）執行，自行轉成 CTranslate2 格式；F11 用「VAD 切段＋逐段辨識」做近即時；輸出一律再轉繁體（台灣用詞）。備案：Whisper large-v3-turbo，同一執行環境。**

理由：

1. **N2 只有 Breeze 有證據**：它是候選中唯一有台灣華語與中英夾雜官方數字的模型，而且在中英夾雜資料集上差距最大（13.01 vs 26.43～29.49）。它不是每個資料集都贏（§2），所以仍要用我們自己的訂閱訪談音檔驗證。
2. **授權清楚**：Breeze Apache-2.0、faster-whisper MIT。FunASR 的模型權重授權有疑問，不選。
3. **離線可驗證**：faster-whisper 能從本機資料夾載入，並有官方的離線與關遙測環境變數，能寫成驗證步驟（N1）。
4. **VRAM 有參考值**：faster-whisper 官方表中，同一模型尺寸（large-v2）在 int8 約 2.9GB、fp16 約 4.5GB（RTX 3070 Ti 的條件）。加上 8B 模型（本機實測約 6.2GB 檔案），在 16GB 內**有機會**並存；展示機上的實際值**待實測**（setup S7）。
5. **備案只換模型不換程式**：large-v3-turbo 參數量約一半、解碼層少很多，預期較快；品質沒有台灣數據，Breeze 轉換失敗或太慢時才換。

**不推薦 whisper.cpp 作為主方案**：需要自行編譯 CUDA 版，官方 README 對新顯卡架構的編譯參數寫法看起來不一致（需自行確認），對使用者在展示機上照做的門檻較高。可作為 faster-whisper 在展示機上裝不起來時的第二備案。

---

## 4. 風險與要先驗證的事

| 風險 | 為什麼 | 驗證（見 setup） |
| --- | --- | --- |
| Breeze 轉成 CTranslate2 後品質下降或轉換失敗 | 官方沒有提供轉換版 | S5 用同一份音檔比對；失敗時改 large-v3-turbo |
| 新顯卡（RTX 50 系列）與 CTranslate2 的 CUDA 相容性 | 官方 README 只說需要 CUDA 12＋cuDNN 9，沒有列出支援的顯卡架構 | S3：能在 `device="cuda"` 下載入並完成一次轉錄 |
| 輸出是簡體或大陸用詞 | Whisper 系列官方沒說明輸出繁體 | S5：檢查簡體字；所有輸出一律經繁體轉換（例如 OpenCC 的台灣用詞設定，授權與設定程式期確認） |
| 近即時的延遲 | faster-whisper 不內建串流；切段越長越準但越慢 | S6：量每段處理時間與「說完到出字」的延遲，只記錄 |
| 與 8B 同時跑時 VRAM 不夠或互相拖慢 | 兩個模型同一張卡 | S7 |
| 不小心連網（模型下載、遙測） | HF 函式庫預設會連網 | S4：斷網跑一次、並檢查程序的網路連線 |

---

## 5. 官方來源（2026-12-21 查閱）

- Breeze-ASR-25 模型卡：<https://huggingface.co/MediaTek-Research/Breeze-ASR-25>（論文 arXiv 2506.11130）
- Whisper large-v3：<https://huggingface.co/openai/whisper-large-v3>；large-v3-turbo：<https://huggingface.co/openai/whisper-large-v3-turbo>
- faster-whisper：<https://github.com/SYSTRAN/faster-whisper>
- whisper.cpp：<https://github.com/ggml-org/whisper.cpp>
- FunASR：<https://github.com/modelscope/FunASR>；SenseVoice：<https://github.com/FunAudioLLM/SenseVoice>
- Hugging Face Hub 環境變數（離線、遙測）：<https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables>

**未能從官方確認**：各專案最新版本號與日期；Whisper 系列是否預設輸出繁體；large-v3／turbo 在 faster-whisper 上的 VRAM；ModelScope 的遙測行為。
