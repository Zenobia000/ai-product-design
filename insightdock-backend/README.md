# InsightDock 2.0 後端骨架（FastAPI）

對應提案簡報第 26～33 頁。這是**骨架**：整條流程已經能跑完，但 AI 模型預設用假的（`sample_data/` 裡的示範訪談），
每個要換成真模型的地方都有註解，負責的組員照著換就好。

```
錄影上傳 → Whisper 轉錄 → pyannote 分出說話者 → 個資遮蔽 → LLM 分析（附出處）→ 研究員確認 → 依角色分享
                                                 ↑ 先遮蔽，LLM 只拿到去識別化的文字
```

## 快速開始

需要 **Python 3.11 以上**（建議 3.12）。先用 `python --version` 確認；3.10 以下 `pip install` 會失敗（`httpx2` 只支援 3.11+）。

```bash
cd insightdock-backend
python -m venv .venv
.venv\Scripts\activate            # Windows（Mac/Linux：source .venv/bin/activate）
pip install -r requirements.txt
uvicorn app.main:app --reload
```

打開 http://127.0.0.1:8000/docs ，可以直接在網頁上試打每一支 API。
右上角沒有登入按鈕：開發模式下用 `X-Dev-Role` 標頭切換角色（`researcher`／`team`／`client`）。

沒有 `.env` 也能跑（全部用假模型＋記憶體資料）。要改設定時再複製一份：`copy .env.example .env`（Mac/Linux：`cp .env.example .env`），`.env` 不會上傳 GitHub。

跑測試：`pytest`（143 個測試，會走完簡報 Demo 的整條流程，並檢查權限、審核閘門、LLM 介面、三模型與 #0 調度 Agent）。目前預期結果是 141 passed、2 skipped（還沒串 LLM），說明見 `tests/README.md`

也可以用 `notebooks/demo.ipynb` 一格一格看流程。

## API 一覽

| API | 誰能用 | 對應簡報 |
|---|---|---|
| `POST /api/interviews` | 研究員 | 建立訪談（大綱、同意書姓名、保存天數） |
| `POST /api/interviews/{id}/recording` | 研究員 | ③ 錄影上傳，回傳工作編號，背景處理 |
| `GET /api/jobs/{job_id}` | 研究員、團隊 | 處理進度（目前跑到哪一步） |
| `GET /api/interviews/{id}/transcript` | 研究員看原文、團隊看遮蔽後 | ④⑤ 轉錄＋遮蔽結果 |
| `GET /api/interviews/{id}/findings` | 研究員、團隊 | ⑥ AI 摘要與話題，每條附出處 |
| `PATCH /api/findings/{id}` | 研究員 | ⑦ 確認流程：採納／修改／駁回 |
| `GET /api/interviews/{id}/report` | 所有人（客戶用） | ⑦ 只有確認過的結論＋遮蔽後片段；有核准的報告稿時優先呈現 |
| `POST /api/interviews/{id}/coverage-check` | 研究員、團隊 | ② AI 漏問檢核 |
| `POST /api/redact` | 研究員 | 單獨測個資遮蔽（算召回率、給受測者預覽） |
| `POST /api/admin/retention/run` | 研究員 | 保存期限到期自動刪除 |
| `POST /api/model-sessions` | 研究員、團隊 | 模型 1、2：建立模擬受訪者或 AI 訪談主持的工作階段 |
| `GET /api/model-sessions/{id}`、`POST …/turns`、`POST …/close` | 建立者 | 讀取對話紀錄、送出一回合、結束工作階段 |
| `POST /api/interviews/{id}/report-drafts` | 研究員 | 模型 3：用已核准結論產生報告草稿 |
| `GET／PATCH /api/report-drafts/{id}` | 建立者（研究員） | 讀取、修改、核准或駁回草稿 |
| `/api/research-runs/…`（11 支） | 研究員 | #0 調度 Agent：開案、派工、真人把關點、預算（明細見 `app/routers/README.md`） |

預測遊戲、測試關卡、即時逐字稿（Web Speech API）延用 1.0 的前端＋Supabase，不經過這個後端。

## 資料夾結構與分工

```
app/
├── main.py              入口、CORS
├── config.py            所有設定（讀 .env）
├── schemas.py           API 輸入／輸出格式            ← 系統架構設計：API 規格
├── auth.py              角色權限（Supabase JWT）       ← 資料庫
├── store.py             資料存取（目前存記憶體）       ← 資料庫：換成 Supabase
├── routers/
│   ├── interviews.py    訪談、上傳、逐字稿、確認、報告、漏問檢核
│   ├── privacy.py       個資遮蔽、保存期限
│   ├── ai_models.py     三模型：模擬受訪者、AI 訪談主持、報告草稿
│   └── orchestrator.py  #0 調度 Agent（研究任務）
└── pipeline/            AI 分析管線（見 app/pipeline/README.md）← 後端
    ├── runner.py        串起整條批次處理
    ├── transcribe.py    Whisper 轉錄                  ← 語音辨識模型
    ├── diarize.py       pyannote 說話者分離            ← 語音辨識模型
    ├── redact.py        個資遮蔽規則＋CKIP NER         ← 個資去識別化
    ├── audio.py         FFmpeg 個資段落靜音             ← 個資去識別化
    ├── analyze.py       LLM 摘要、話題分類、檢查出處     ← 模型選用與評估
    ├── coverage.py      漏問檢核
    └── llm.py           相容入口（舊的 chat_json），新程式改用 llm/
llm/                     可替換的 LLM 介面（見 llm/README.md）← 模型選用與評估
├── base.py              LLMProvider 介面、LLMError
├── providers.py         FakeProvider、OpenAICompatibleProvider（重試、JSON 模式退回）
├── parsing.py           清掉 <think>、```json 外框後解析 JSON
└── registry.py          get_llm()：依 .env 選 provider；LLM_CONNECTED 總開關
app/agents/              #0 調度 Agent 與三個模型（構想見 notebooks/THREE_AGENT_IMPLEMENTATION.md）
├── agent_00_orchestrator/  #0 調度 Agent（見該資料夾的 README.md）
├── agent_1_role_play.py    模型 1：依合成角色模擬受訪者回答
├── agent_2_interview_host.py  模型 2：AI 訪談主持，建議下一題
├── agent_3_report_generator.py  模型 3：產生、修改報告草稿（每段附來源）
├── _common.py           三個模型共用：呼叫模型、遮蔽、規則版標記
├── engines.py           相容入口，ai_models.py 從這裡匯入三個模型
├── open_design_client.py  Open Design 原型產生服務的 client（見 docs/open_design_integration.md）
├── schemas.py           session、訊息、報告草稿格式
└── store.py             暫存在記憶體（重開就消失）
supabase/                資料表與 RLS 草稿（見 supabase/README.md）← 資料庫
sample_data/             示範用假訪談（個資皆為虛構）
course_utils/export_openapi.py  匯出 API 規格          ← 系統架構設計：API 規格
docs/openapi.json        前端串接用的 API 規格（由上面的腳本產生）
notebooks/
├── demo.ipynb                              一格一格看整條流程
├── InsightDock_整合架構.ipynb               整合架構提案與施工交接
├── THREE_AGENT_IMPLEMENTATION.md           三模型構想（小組討論稿）
├── THREE_AGENT_INTEGRATED_PROPOSAL.ipynb   三模型串接示意（用虛構角色）
└── API_CONTRACT.md                         給前端的 API 合約與變更紀錄
tests/                   自動測試（見 tests/README.md）
```

## 換成真模型

複製 `.env.example` 成 `.env`，再依需要修改：

| 要換的 | 怎麼做 |
|---|---|
| Whisper 轉錄 | `pip install -r requirements-ml.txt`，設 `USE_FAKE_TRANSCRIBE=false`、`WHISPER_MODEL=small`（有 GPU 可用 `large-v3`） |
| 說話者分離 | 到 Hugging Face 同意 `pyannote/speaker-diarization-3.1` 的條款，設 `HF_TOKEN`、`USE_FAKE_DIARIZE=false` |
| 中文人名辨識 | 設 `USE_CKIP_NER=true`（第一次會下載模型） |
| 生成模型 | 把 `llm/registry.py` 的 `LLM_CONNECTED` 改成 `True`，設 `LLM_PROVIDER=openai_compatible`、`CLOUD_API_KEY`、`CLOUD_MODEL`（名稱同課程的 `.env`；舊的 `LLM_*` 也可以）。Gemini、Groq 改 `CLOUD_BASE_URL`；地端 Ollama 填 `LOCAL_BASE_URL`、`LOCAL_MODEL` |
| 登入驗證 | 設 `AUTH_DISABLED=false`、`SUPABASE_JWT_SECRET`，前端送 `Authorization: Bearer <access_token>` |
| 個資段落靜音 | 安裝 ffmpeg，設 `MUTE_AUDIO=true` |

注意：說話者分離產生的是 `SPEAKER_00`、`SPEAKER_01`，要在前端讓研究員指定誰是主訪、誰是受訪者；
漏問檢核和話題分類目前靠 `主訪`／`副訪`／`受訪者` 這幾個名稱判斷。

## API 規格與 LLM 介面

**API 規格**：前端照 `docs/openapi.json` 串接（也可匯入 Postman 或用來產生 TypeScript 型別）。
改了 `schemas.py` 或 `routers/` 之後執行 `python course_utils/export_openapi.py` 重新匯出，並通知前端。
`tests/test_openapi.py` 會在規格和程式不一致時失敗；只比對路徑、參數、欄位與選項值，不同 FastAPI 版本不會誤報。

**LLM 介面**：分析和漏問檢核都透過 `llm` 套件的 `get_llm()` 呼叫模型，不直接呼叫某家 API。

- 模型回覆包在 ```json 外框或帶 `<think>` 時會自動清掉；格式錯或暫時性錯誤（429、5xx、連線失敗）會再試一次（`LLM_MAX_ATTEMPTS`）
- 供應商不支援 `response_format` 時自動改成只靠 prompt 要求 JSON
- 模型失敗時仍退回規則版讓流程跑完，但 `Finding.generator`／`CoverageResponse.generator` 會標成 `rule`，
  `Job.warnings` 會寫下原因，前端應該顯示給研究員看
- 要接新的供應商：在 `llm/providers.py` 新增一個 `LLMProvider` 子類別，再到 `registry.py` 註冊

## 還沒做、正式版要補的

- **資料存 Supabase**：`store.py` 改寫成 SupabaseStore（方法名稱不變），錄影改由前端直接上傳 Supabase Storage
- **三模型資料存 Supabase**：模型對話、訊息、報告草稿目前也存在記憶體，伺服器重開就消失
- **工作佇列**：一小時錄影要跑好幾分鐘，`BackgroundTasks` 換成 RQ 或 Celery，伺服器重開也不會遺失工作
- **進度推播**：jobs 狀態寫回 Supabase，前端用 Realtime 接收
- **評估腳本**：用人工標註測試集算字錯率、遮蔽召回率、出處正確率（簡報第 30 頁指標）
- **個資遮蔽的限制**：規則抓不到地址、公司名；口語數字只處理了手機（零九開頭），其他要靠 CKIP 和人工標註找漏網之魚
