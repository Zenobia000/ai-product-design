# 展示機：地端語音辨識安裝與驗證步驟（給使用者照做）

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿（T105d）
>
> **給誰**：在展示機（RTX 5060 Ti 16GB、CUDA，使用者 2026-12-21 確認）上操作的人。團隊其他成員碰不到那台機器，所以每一步都寫成可以直接照做，並寫明「看到什麼算通過」。
>
> **選型理由**見 [local-asr-selection](./local-asr-selection.md)；F11、F12 的現場／備援規則見 [scope-expansion-ai-specs](./scope-expansion-ai-specs.md#f11-離題偵測與接話建議地端)；備援計畫見 [f11-f12-recording-plan](./f11-f12-recording-plan.md)；8B 模型與 Ollama 的驗證見 [local-model-recommendation §6](./local-model-recommendation.md#6-展示機rtx-5060-ti-16gb)。
>
> **時間**：約半天（**估計**，含下載）。指令在 Windows PowerShell 執行。

---

## 鐵則：訪談音訊全程只在這台機器上

- 模型**只在 S2 下載一次**；之後每次執行都設定離線，S4 會驗證「斷網也能跑」與「執行時沒有對外連線」。
- 不要用任何線上轉錄服務、雲端同步資料夾或會自動上傳的錄音軟體來存測試音檔。
- 測試音檔只用 S5 的**虛構腳本**錄製，不要用真人訪談。

---

## S0 前置確認（5 分鐘）

```powershell
nvidia-smi
```

通過：看到 `NVIDIA GeForce RTX 5060 Ti`、記憶體約 16GB、驅動版本與 CUDA 版本各一行。把整段輸出存下來（貼到回報）。

同時照 [local-model-recommendation §6](./local-model-recommendation.md#6-展示機rtx-5060-ti-16gb) 的 V2、V3 裝好 Ollama 與 `qwen3-vl:8b-instruct`，`ollama ps` 顯示 100% GPU。

## S1 安裝執行環境（20 分鐘）

1. 安裝 Python 3.11（64 位元），勾選「Add to PATH」。
2. 建立工作資料夾與虛擬環境：

```powershell
New-Item -ItemType Directory -Force D:\asr, D:\asr\models, D:\asr\audio, D:\asr\out
cd D:\asr
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install faster-whisper
```

3. NVIDIA 函式庫（cuBLAS、cuDNN 9 for CUDA 12）：照 faster-whisper 官方 README 的 Windows 說明，下載它指向的整包函式庫（Purfview whisper-standalone-win），解壓後把含 `.dll` 的資料夾加進 PATH。

通過：`python -c "import faster_whisper, ctranslate2; print(ctranslate2.get_cuda_device_count())"` 印出 `1`（或以上）。印出 `0` → 函式庫或驅動沒裝好，先停在這裡回報。

## S2 下載並轉換模型（唯一需要連網的步驟，30～60 分鐘）

```powershell
pip install "transformers[torch]"
ct2-transformers-converter --model MediaTek-Research/Breeze-ASR-25 --output_dir D:\asr\models\breeze-asr-25-ct2 --copy_files tokenizer.json preprocessor_config.json --quantization float16
ct2-transformers-converter --model openai/whisper-large-v3-turbo --output_dir D:\asr\models\large-v3-turbo-ct2 --copy_files tokenizer.json preprocessor_config.json --quantization float16
```

- 第一個是主方案（Breeze），第二個是備案（turbo）。
- 若出現「找不到 `tokenizer.json`」之類錯誤，把 `--copy_files` 那段拿掉重跑，並記下錯誤訊息。
- 轉換失敗就記錄錯誤，直接用備案繼續後面的步驟。

通過：兩個資料夾裡都有 `model.bin`。

## S3 CUDA 能跑（10 分鐘）

把下面存成 `D:\asr\asr_check.py`：

```python
import os, sys, time
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ["DO_NOT_TRACK"] = "1"
from faster_whisper import WhisperModel

model_dir, audio = sys.argv[1], sys.argv[2]
t0 = time.time()
model = WhisperModel(model_dir, device="cuda", compute_type="float16")
t1 = time.time()
segments, info = model.transcribe(audio, language="zh", vad_filter=True, beam_size=5)
lines = [f"[{s.start:6.1f}-{s.end:6.1f}] {s.text}" for s in segments]
t2 = time.time()
print("\n".join(lines))
print(f"load_s={t1-t0:.1f} transcribe_s={t2-t1:.1f} audio_s={info.duration:.1f} rtf={(t2-t1)/info.duration:.2f}")
```

先錄一段 10 秒的自己說話（S5 的腳本 1 第一句即可）存成 `D:\asr\audio\hello.wav`，然後：

```powershell
python D:\asr\asr_check.py D:\asr\models\breeze-asr-25-ct2 D:\asr\audio\hello.wav
```

通過：印出逐字稿與最後一行 `rtf=`；執行中另開視窗跑 `nvidia-smi` 看得到 `python` 程序占用 GPU 記憶體。失敗（CUDA 錯誤、找不到 DLL）→ 記下完整錯誤，回報。

## S4 機敏資料不外送（15 分鐘，**必做**）

1. **斷網測試**：關閉 Wi-Fi 並拔掉網路線，重跑 S3 的指令。
   通過：照樣轉錄成功。失敗表示還有東西要連網，不可以進現場展示。
2. **執行中連線檢查**：恢復網路，開兩個 PowerShell。視窗 A 跑一段較長的音檔轉錄（S5 的任一音檔）；視窗 B 在轉錄進行中執行：

```powershell
$p = Get-Process python | Select-Object -ExpandProperty Id
Get-NetTCPConnection -OwningProcess $p -ErrorAction SilentlyContinue | Where-Object { $_.RemoteAddress -notin @('127.0.0.1','::1','0.0.0.0','::') }
```

   通過：沒有任何輸出（表示 python 沒有連到本機以外的位址）。
3. Ollama 同樣檢查一次：在 8B 回答問題時，把上面的 `python` 換成 `ollama` 再跑一次。通過：沒有輸出。
4. 確認錄音存放位置（`D:\asr\audio`）不在 OneDrive 或其他同步資料夾內。

任何一項不通過 → 不可現場跑 F11、F12，改用錄製回放（S8），並回報看到的連線位址。

## S5 繁中轉錄品質（40 分鐘）

**錄音**：用展示時要用的同一支麥克風，在安靜房間錄下面三段（自己念即可，正常語速），存成 `s1.wav`～`s3.wav`。內容全部虛構。

- 腳本 1（台灣口音、一般敘述）：「我一開始看到年繳方案的時候，第一個反應是先找有沒有試用期。後來發現要先綁卡才能試用，我就有點猶豫。」
- 腳本 2（中英夾雜）：「那個 onboarding 的流程有點長，我在 pricing page 停了很久，因為 annual plan 跟 monthly plan 的差別沒有寫清楚。」
- 腳本 3（虛構個資，測遮蔽）：「我叫王小明，電話是 0912-345-678，email 是 test.user@example.com，我在新竹的科技公司上班。」

**轉錄**：主方案與備案各跑一次：

```powershell
foreach ($m in 'breeze-asr-25-ct2','large-v3-turbo-ct2') { foreach ($a in 's1','s2','s3') {
  python D:\asr\asr_check.py D:\asr\models\$m D:\asr\audio\$a.wav > D:\asr\out\$m-$a.txt } }
```

**怎麼看（逐項記錄，不設通過門檻）**：

| 檢查 | 怎麼做 | 記錄 |
| --- | --- | --- |
| 錯字 | 對照腳本逐字比對，數「錯、漏、多」的字 | 每段錯幾個字／總字數 |
| 簡體字 | 看有沒有簡體字或大陸用詞（例如「视频」「信息」） | 有／無，舉例 |
| 中英夾雜 | 腳本 2 的英文詞是否保留成英文 | 每個英文詞對或錯 |
| 個資 | 腳本 3 的電話、Email 是否完整辨識出來（遮蔽規則要靠它們被正確辨識） | 對或錯 |

有簡體字不代表失敗：程式期會加繁體轉換；但要記下來。

## S6 即時延遲（20 分鐘）

1. 從 S5 的輸出最後一行記下每段的 `rtf`（處理時間 ÷ 音檔長度）。`rtf` 小於 1 表示處理得比講話快。
2. 用 10 秒、20 秒、30 秒三種長度的錄音各跑一次，記下 `transcribe_s`。F11 的即時做法是「每講完一段（VAD 切出來，通常幾秒到十幾秒）就辨識一段」，所以觀眾看到字的延遲大約是「這段話的長度＋這段的處理時間」。
3. 記錄，不設門檻。是否「夠即時」由使用者與 PM 看數字決定（待確認）。

麥克風即時串流的端到端測試要等程式期做好 F11 畫面才能測，屆時補在 [demo runbook](../demo/runbook.md)。

## S7 與 8B 同時跑的 VRAM（20 分鐘）

1. 視窗 A：開始記錄 VRAM：

```powershell
nvidia-smi --query-gpu=timestamp,memory.used,memory.total,utilization.gpu --format=csv -l 1 > D:\asr\out\vram.csv
```

2. 視窗 B：讓 8B 常駐並回答一個問題：`ollama run qwen3-vl:8b-instruct --keepalive 30m "用一句話說明什麼是年繳方案"`。
3. 視窗 C：在 8B 還載入著的時候，跑 S5 的 `s1.wav`～`s3.wav` 轉錄（主方案）。
4. 轉錄期間，在視窗 B 再問 8B 一個問題（模擬 F11 同時做離題判斷）。
5. 結束後在視窗 A 按 Ctrl+C，並執行 `ollama ps`。

通過：沒有出現記憶體不足（out of memory）錯誤；`ollama ps` 仍顯示 100% GPU。記錄：`vram.csv` 的最高 `memory.used`、兩邊同時跑時的 `transcribe_s` 與 8B 回答時間（和單獨跑相比）。

## S8 判定與退回錄製

| 結果 | 怎麼做 |
| --- | --- |
| S3、S4、S7 都通過，S5、S6 數字已記錄 | 回報 PM：可以排 F11、F12 現場跑；S5、S6 的數字由使用者與 PM 判斷是否可接受 |
| S4 任一項不通過 | **不可現場跑**。F11、F12 用錄製回放（[f11-f12-recording-plan](./f11-f12-recording-plan.md)） |
| S3 或 S7 不通過（CUDA 錯誤、記憶體不足） | 先換備案模型（turbo）重跑 S3～S7；仍不通過 → 錄製回放 |
| S5 品質使用者判斷不可接受 | 換備案模型比較；兩者都不行 → 錄製回放 |
| 展示當天現場出狀況 | 依 [F11 規格的切換表](./scope-expansion-ai-specs.md#f11-離題偵測與接話建議地端)由操作者按「切換到錄製回放」 |

## 回報內容

把以下貼回給 PM：S0 的 `nvidia-smi` 輸出；S1～S3 是否通過與錯誤訊息；S4 四項結果；S5 每段的錯字數、簡體字、英文詞、個資辨識；S6 的 `rtf` 與 `transcribe_s`；S7 的最高 VRAM 與同時跑的耗時；用的是主方案還是備案。**不要貼音檔**。
