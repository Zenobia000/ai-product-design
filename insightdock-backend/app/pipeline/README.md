# pipeline：訪談錄影的 AI 處理流程

這個資料夾負責**把一場訪談錄影變成可以用的研究資料**：轉成逐字稿、分出誰在說話、遮蔽個資、產生摘要與話題分類，
另外還有訪談中用的「AI 漏問檢核」。對應提案簡報第 28 頁的批次處理流程。

> ⚠️ **請不要刪除這個資料夾或裡面的檔案。** 上傳錄影的 API、#0 調度 Agent、三個模型都會用到這裡的程式，
> 尤其 `redact.py`（個資遮蔽）幾乎每個模組都在用，刪了整個後端會無法啟動。

---

## 整條流程

上傳錄影後，`runner.py` 在背景依序執行（`POST /api/interviews/{id}/recording` 觸發）：

```text
錄影檔
 ↓ ④ transcribe.py   Whisper 轉成逐字稿（每段有開始、結束時間）
 ↓ ④ diarize.py      pyannote 分出說話者，對到每一段逐字稿
 ↓ ⑤ redact.py       遮蔽個資：同時存「原文」和「遮蔽後文字」
 ↓    audio.py       （選用）把講到個資的時間段靜音
 ↓ ⑥ analyze.py      LLM 產生摘要與話題分類，每條都附出處（逐字稿段落 id）
 ↓
存進 store：逐字稿段落、分析結果 → 研究員確認後才會進報告
```

**最重要的原則：先遮蔽，再分析。** 送給 LLM 的只有遮蔽後的文字，原文不會離開後端。
處理進度（目前在哪一步、失敗原因）會寫進 job，前端用 `GET /api/jobs/{job_id}` 查詢。

---

## 每個檔案在做什麼

| 檔案 | 步驟 | 做什麼 | 假模式（預設） | 真模型 |
|---|---|---|---|---|
| `runner.py` | — | 串起整條流程、更新處理進度；任一步失敗就把 job 標成 failed 並記下是哪一步 | — | — |
| `transcribe.py` | ④ 精準轉錄 | 把錄影轉成逐字稿 | 讀 `sample_data/sample_transcript.json` | faster-whisper，`USE_FAKE_TRANSCRIBE=false` |
| `diarize.py` | ④ 說話者分離 | 分出說話者，再依時間重疊對到逐字稿段落 | 用範例檔裡的說話者 | pyannote，`USE_FAKE_DIARIZE=false`，需要 `HF_TOKEN` |
| `redact.py` | ⑤ 個資遮蔽 | 找出並遮蔽手機、市話、身分證／居留證、Email、口語念的手機號碼、同意書上的姓名 | 只用規則 | 加開 CKIP 中文人名辨識，`USE_CKIP_NER=true` |
| `audio.py` | ⑤ 影音遮蔽 | 用 FFmpeg 把含個資的整段話靜音，另存 `_muted` 檔 | 不執行 | `MUTE_AUDIO=true` 且電腦有裝 ffmpeg |
| `analyze.py` | ⑥ AI 分析 | 產生摘要與話題分類，並**檢查出處**：引用不存在段落的結果一律丟掉 | 關鍵字規則 | 呼叫 LLM（目前未串接，見下方） |
| `coverage.py` | ② 漏問檢核 | 對照訪談大綱，列出主訪還沒問到的題目，給主訪參考 | 中文雙字組重疊度比對（門檻 `THRESHOLD = 0.35`） | 呼叫 LLM 做語意比對 |
| `llm.py` | — | 舊寫法 `chat_json()` 的相容入口，新程式請改用 `llm` 套件的 `get_llm()` | — | — |
| `__init__.py` | — | 空檔案，讓 Python 把這個資料夾當成套件 | — | — |

真模型的安裝與設定方式見 `insightdock-backend/README.md` 的「換成真模型」。

---

## 誰在用這裡的程式

| 使用者 | 用到的 |
|---|---|
| `app/routers/interviews.py` | `runner.process_interview`（上傳錄影後的背景處理）、`coverage`（漏問檢核 API） |
| `app/routers/privacy.py`、`app/routers/ai_models.py` | `redact` |
| `app/agents/_common.py`（三個模型共用） | `redact` |
| `app/agents/agent_2_interview_host.py` | `coverage.check_rule_based`（規則版挑下一題） |
| `app/agents/agent_00_orchestrator/`（#0 的 `approval.py`、`router.py`） | `redact` |
| `tests/test_redact.py`、`tests/test_analyze.py` | `redact`、`analyze` |
| `notebooks/InsightDock_整合架構.ipynb` | 說明文件中提到 `runner`、`analyze`、`llm.py` |

**改 `redact.py` 會影響全部模組**：遮蔽規則是個資保護的核心（目標召回率 ≥ 95%，寧可多遮也不要漏），改完一定要跑 `pytest`，並通知其他組員。

---

## 依賴關係

| 檔案 | 依賴 |
|---|---|
| `runner.py` | `app/config.py`、`app/store.py`，以及同資料夾的 `transcribe`、`diarize`、`redact`、`audio`、`analyze` |
| `transcribe.py`、`diarize.py`、`redact.py` | `app/config.py`；真模型才會載入 `faster_whisper`、`pyannote.audio`、`ckip_transformers`（在 `requirements-ml.txt`） |
| `analyze.py` | `llm` 套件、`app/schemas.py`（`Finding`）、`app/store.py`（`new_id`） |
| `coverage.py`、`llm.py` | `llm` 套件 |
| `audio.py` | 只用標準函式庫；執行時需要系統安裝 ffmpeg |

真模型的套件都是**第一次用到時才載入**，而且只載入一次，所以沒裝 `requirements-ml.txt` 也能用假模式跑完整條流程。

---

## 要注意的地方

- **目前先不串接大語言模型**（`llm/registry.py` 的 `LLM_CONNECTED = False`）：`analyze.py`、`coverage.py` 一律走規則版，結果會標成 `generator="rule"`。
- **模型失敗會退回規則版，但不會假裝是模型做的**：`analyze.py` 會把 `generator` 標成 `rule`，並把原因寫進 job 的 `warnings`。
- **出處檢查有兩道防線**：`analyze.py` 丟掉沒有有效出處的結果是第一道，研究員確認是第二道。
- **靜音是整段靜音**：逐字稿只有段落層級的時間，所以含個資的整句話都會被靜音；要只靜音那幾個字，需要開 Whisper 的 `word_timestamps=True`。
- **說話者名稱**：真的 pyannote 只會給 `SPEAKER_00`、`SPEAKER_01`，但漏問檢核和話題分類目前靠 `主訪`／`副訪`／`受訪者` 判斷，前端需要讓研究員指定誰是誰。
- **背景處理**：示範版用 FastAPI 的 BackgroundTasks，伺服器重開工作就會遺失。正式版建議改用 RQ 或 Celery 等工作佇列，進度寫回 Supabase，前端用 Realtime 接收。
- **話題分類標籤**：`analyze.py` 的 `TOPIC_KEYWORDS` 是暫定的，正式版由「資料分析與知識庫」組員從人工標註整理。
