# evals：AI 評估素材、檢查器與評估腳本（demo）

> **版本:** v0.2 | **更新:** 2026-12-21 | **狀態:** 草稿（T22 建立；T33 由 `docs/ai/` 搬入，依 [docs/08 §AI 評估素材](../docs/08_project_structure_guide.md)）
>
> **讀者**：工程開發（實測執行者、CI）、PM。工具與評估資料，不是產品程式碼；demo 用的種子資料另放 `backend/seed/`，兩者不混用。
>
> **規格在哪**：各模組 AI 輸出規格與本機模型建議留在 [`docs/ai/`](../docs/ai/)；提示詞樣板在 [`docs/ai/prompts/`](../docs/ai/prompts/)。

## 0. 目錄與總執行入口

```plaintext
evals/
├── data/            # 評估資料：各模組 input、output-good／-bad、研究員／設計師／PM 標註（原 docs/ai 的 seed）
├── checks/          # 各模組檢查器（只用標準函式庫）
├── recordings/      # 手寫的錄製輸出：good、bad、subscribe-good；真模型實測後新增
├── run_eval.py      # 評估管線（真模型或錄製檔）
├── classify_eval.py # AI 管家拒絕分類評估（T62）
├── test_checks.py   # 總執行入口
└── out/             # run_eval 產物，不進版控
```

**一個指令跑完全部**（每個檢查器 × 合格／錯誤資料，加上 run_eval 乾跑、真模型錄製回歸、展示備援與拒絕分類，共 34 個案例）：

| 環境 | 指令 | 結束碼 |
| --- | --- | --- |
| CI／有 pytest | `pytest evals` | pytest 標準（0＝全過） |
| 沒有 pytest | `python evals/test_checks.py` | 0＝全過、1＝有失敗 |

新增種子組或模組時，在 `test_checks.py` 的 `CASES` 加一列。

**種子組**（`run_eval.py --seed-set`）：

| 種子組 | 內容 | 涵蓋模組 |
| --- | --- | --- |
| `default` | 各模組獨立的情境（PREC 訂閱 v3 舊版、DIRC 社區共餐、DLVR 結帳流程） | PREC、DIRC、DLVR |
| `subscribe` | 1→100 訂閱流程故事線，ID 與內容對齊 UIUX 原型（`design/prototypes/tria-prec.html`、`cmpr-dlvr.html`） | PREC、DLVR（DIRC 屬 0→1，本組沒有） |

---

## 1. 這支腳本做什麼

[`run_eval.py`](./run_eval.py) 把一次 AI 評估串成一條線：

```
種子輸入 → 提示詞樣板 → 依輸入產生 JSON schema（ID 用 enum 限定）
        → 模型輸出（真模型或錄製檔）→ schema 驗證 → 組裝成資料契約物件
        → 模組檢查器 → 指標；全部呼叫紀錄 → CORE 檢查器
```

涵蓋 PREC、DIRC、DLVR 三個會呼叫模型的模組。只用 Python 標準函式庫；只有 `--live` 需要 `pip install litellm`。

| 模式 | 指令（在 repo 根目錄） | 需要 |
| --- | --- | --- |
| 乾跑（合格錄製） | `python evals/run_eval.py --replay evals/recordings/good` | 無 |
| 乾跑（錯誤錄製） | `python evals/run_eval.py --replay evals/recordings/bad` | 無 |
| 乾跑（訂閱流程） | `python evals/run_eval.py --seed-set subscribe --replay evals/recordings/subscribe-good` | 無 |
| 真模型 | `python evals/run_eval.py --live --model ollama_chat/qwen3-vl:8b --record evals/recordings/qwen3-vl-8b` | Ollama、litellm |

其他參數：`--modules PREC,DIRC`（只跑部分模組）、`--api-base`（預設 `http://localhost:11434`，或環境變數 `OLLAMA_API_BASE`）。Windows 主控台請先設 `PYTHONIOENCODING=utf-8`。

**結束碼**：`0` 全部通過、`1` 有模組被檢查器降級、`2` 有模組 ERROR（模型呼叫失敗、非 JSON、不符 schema）。

產物在 `evals/out/`（不進版控）：每個模組的實際提示詞與 schema（`*-prompt.json`）、組裝後輸出（`*-output.json`）、全部呼叫紀錄（`CORE-model-calls.json`）。

**CORE 的特例**：種子資料都是「可外送」，所以 AI-CORE-01（機敏資料有沒有被送到外部）在這裡「不適用」。腳本會說明並不計入結束碼；路由擋不擋得住由 CORE-3 的注入測試證明。

---

## 2. 實際跑過的驗證（2026-12-21，乾跑）

| 情境 | 結果 | 結束碼 |
| --- | --- | --- |
| `--replay recordings/good` | PREC 3 筆、DIRC 6 筆、DLVR 三份＋1 需求項全通過；指標與 T04／T11／T17 的種子結果一致 | **0** |
| `--replay recordings/bad` | PREC：引用不存在的 `step-99` → **schema 擋下（ERROR）**；DIRC：重複分類與漏分類 → 檢查器降級；DLVR：內文引用已撤回與不存在的證據、需求項引用別題證據 → 檢查器降級 | **2** |
| `--live`（本機沒裝 litellm、沒有模型） | 取得輸出失敗 → ERROR，ModelCallRecord 記 `outcome=error`，沒有改走其他路徑 | **2** |

**T33 搬遷後重跑（2026-12-21）**：`python evals/test_checks.py` 17/17 通過、結束碼 0；`pytest evals`（暫存 venv 的 pytest）17 passed、結束碼 0。包含新增的 `--seed-set subscribe` 乾跑（PREC、DLVR 皆 0）與 DLVR 的 L10 數字檢查。

**錄製檔是手寫的**，內容取自種子資料，不是真模型產生的；用途是證明管線本身會動。

### 沒有驗證到的部分

1. **真模型呼叫**：`call_live` 尚未對任何模型實際執行過。
2. **LiteLLM 參數對應**：程式用 `response_format={"type":"json_schema",...}` 搭配 `ollama_chat/` 前綴，**假設** LiteLLM 會把它轉成 Ollama 的 `format`（結構化輸出）。這點沒有實測；若實測發現沒套用，改為直接傳 Ollama 的 `format` 參數。
3. **enum 限制是否真的在解碼時生效**：依 Ollama 結構化輸出的設計應會生效；實測時用 §3 第 6 步確認。
4. **tokens／耗時**：錄製檔的數字是示意值；真模型的 `usage` 欄位名稱是否如程式所寫，待實測。
5. **截圖**：PREC 只送文字 trace，多模態輸入未實作。
6. **簡體字檢查**：是一份常見簡體字清單的啟發式比對，只會印警告；可能漏報，不能取代人工看。

---

## 2.5 真模型實測結果（T45，2026-12-21，本機）

**環境**：Windows 11、Ryzen 5 3600、32 GB RAM、AMD Radeon RX 5700 XT（8 GB）。官方 Ollama 0.40.25，模型放在 `D:\ollama\models`；litellm 1.114.2 裝在 worktree 的 `.venv`。

**GPU**：Ollama 日誌顯示 `library=Vulkan`、`AMD Radeon RX 5700 XT`、可用 7.2 GiB。ROCm 不支援這張卡（日誌：AMD driver is too old），但 Vulkan 可用。`ollama ps` 顯示 **100% GPU**，context 4096。

**LiteLLM 結構化輸出（T22 未驗證的那點）**：已確認。`OllamaChatConfig.map_openai_params` 會把 `response_format={"type":"json_schema",...}` 轉成 Ollama 的 `format`（schema 含 enum）。實際呼叫時，模型也只能在 enum 內作答。

### 並排比較（預設種子組，temperature 0）

| 項目 | `qwen3-vl:8b`（Thinking） | `qwen3-vl:8b-instruct` |
| --- | --- | --- |
| 思考 token | 每次 1,000～1,600；`think:false`、`/no_think`、LiteLLM 參數都關不掉 | 無 |
| PREC | **ERROR**：思考吃光 4,096 context，答案為空（2/2 輪） | 通過；約 9 秒 |
| DIRC | 通過；約 74 秒；一致率 3/5 | 通過；約 7 秒；一致率 **4/5** |
| DLVR | **ERROR**：同 PREC，答案為空（2/2 輪） | 通過；約 8～11 秒 |
| 一輪三模組 | 約 4 分鐘，2/3 模組 ERROR | 約 31 秒，3/3 通過 |
| 重複性 | 第 3 輪因系統記憶體不足被中止，只完成 2 輪 | 3 輪結果完全相同 |

訂閱流程種子組（`--seed-set subscribe`，Instruct）：PREC 通過，約 12 秒；DLVR 約 17 秒，檢查器抓到一個格式錯的引用 `[ev:1]` 並降級（結束碼 1）。這是檢查器正常運作。

錄製檔：`recordings/qwen3-vl-8b-think-r1`、`-r2`、`-run1`（Thinking 基準），`recordings/qwen3-vl-8b-instruct-r1`～`-r3`、`-subscribe`。這些都是**真模型輸出**，不是手寫。

### 實測中修正的地方（都在這次一起改）

1. **陣列無限重複**：DLVR 的 `evidence_ids` 一直重複 `ev-12`，直到撐爆 context。修正：schema 加 `maxItems`，validate 也支援 `maxItems`。
2. **已撤回證據外洩到提示詞**：問題清單列出了已撤回的 `ev-15`，模型照抄進草稿。修正：問題清單只列可用證據。
3. **引用格式**：模型寫成 `[ev-21]`。修正：組裝時只把輸入中存在的 ID 正規化成 `[ev:ev-21]`，其他寫法不動，仍交給 L5 抓。
4. **需求項引用新版證據**：觸發 L8。修正：需求項 `evidence_ids` 的 enum 只列「問題本身」的證據。
5. **誤解案例**：模型以為「運費最後才出現」是該保留的設計。修正：使用者提示補上「adopt＝採用新版；問題是已判定成立的舊版問題」，並加內文格式範例。
6. **引用錯置、宣稱「無風險」**：DLVR 提示詞新增第 10～12 條（決策理由的事實不標證據、必須寫限制、需求不得把複測秒數當門檻）。
7. **簡體字**：模型寫出「犹」，啟發式清單補上。

### 人工檢視（清單第 9 步）

- **好**：Instruct 版沒有簡體字警告（補字前的「犹」除外），DIRC 理由通順，DLVR 結構與引用格式正確。
- **仍有的品質問題（檢查器抓不到，需人工或提示詞再調）**：訂閱流程 DLVR 寫出「樣本數僅 7 人」（實際每輪 5 人），需求仍寫出「20 秒內完成」。小模型對第 11、12 條的遵守不穩定。
- **指標的限制**：live 輸出的候選 ID 依出現順序編號（`cand-001`…），和種子裡的真人判定**不是同一個候選**。所以 live 跑出的 AI-PREC-01／02 數字不能拿來和種子比較；要有意義，需要研究員針對這次真模型的候選重新判定。

### 對 PM 的數字

DLVR 單次耗時（Instruct，本機 GPU）：預設種子組 **8～11 秒**，訂閱流程 **約 17 秒**。第一次呼叫要載入模型，多約 30～40 秒。可接受門檻待使用者定。

## 2.6 展示備援：現場切換到錄製輸出（T62）

> 展示當天的完整操作（開機、暖機、切換、重設、故障處理）見 [`docs/demo/runbook.md`](../docs/demo/runbook.md)；人工核對的做法見 [`docs/ai/human-review-procedure.md`](../docs/ai/human-review-procedure.md)。

使用者決定 demo 現場跑真模型，並準備一份**經人工檢查**的錄製輸出當備援：[`recordings/demo-backup/`](./recordings/demo-backup/)。

- **內容**：PREC、DLVR、GUIDE（引導、拒絕、修改建議）、ONPR（T71）用訂閱流程故事線，DIRC 用社區共餐。都是 qwen3-vl:8b-instruct 的真輸出，AI科學家逐句看過。每份的 `fixes` 欄列出人工修正了什麼：例如把「樣本數僅 7 人」改成「每輪 5 人」，刪掉把複測秒數寫成需求的句子，補上模型漏掉的「找不到入口」。原始輸出保留在 `recordings/qwen3-vl-8b-instruct-demo-raw/`。
- **什麼時候切換**：真模型逾時（60 秒）、回空白、檢查器 ERROR，或展示機 GPU 抓不到。
- **怎麼切換**（在 repo 根目錄）：

```
# 訂閱流程故事線（PREC、DLVR、AI 管家）
python evals/run_eval.py --seed-set subscribe --modules PREC,DLVR,GUIDE,GUIDE_REFUSE,GUIDE_REVISE --replay evals/recordings/demo-backup
# 0→1 方向決策
python evals/run_eval.py --modules DIRC --replay evals/recordings/demo-backup
# 地端機敏分析（T71）
python evals/run_eval.py --modules ONPR --replay evals/recordings/demo-backup
```

  兩者都應回結束碼 0，已列入 `test_checks.py`。產品程式要怎麼接這份備援（例如模型閘道的「回放模式」），由工程決定；這裡只保證內容正確、格式可通過檢查器。

- **AI 管家實測與拒絕分類**：見 [`docs/ai/GUIDE-ai-output-spec.md`](../docs/ai/GUIDE-ai-output-spec.md) §5、§6。

## 3. 展示機實測清單（約半天）

> 前提：使用者已核准技術棧（ADR-009），且展示機已確定。目前**展示機待定**，型號先假設 Qwen3-VL 8B（PM 2026-12-21）。

**準備（約 1 小時）**

- [ ] 1. 記錄展示機規格：作業系統、CPU、記憶體、GPU 型號與 VRAM（或 Apple Silicon 統一記憶體），寫進 [`docs/ai/local-model-recommendation.md`](../docs/ai/local-model-recommendation.md) §5。
- [ ] 2. 安裝 Ollama，`ollama --version` 記下版本。
- [ ] 3. `pip install litellm`，`python -c "import litellm; print(litellm.__version__)"` 記下版本。
- [ ] 4. 下載候選模型：`ollama pull qwen3-vl:8b`、`ollama pull gemma3:12b`（硬體不夠就改 `gemma3:4b`）。記下實際檔案大小；若標籤不存在，到 Ollama library 找最接近的並記錄。

**連通（約 30 分鐘）**

- [ ] 5. 乾跑確認環境：`python evals/run_eval.py --replay evals/recordings/good`，結束碼應為 0。
- [ ] 6. 單模組試跑：`python evals/run_eval.py --live --model ollama_chat/qwen3-vl:8b --modules DIRC`。
  - 若結束碼為 2 且訊息是「不符 schema」：結構化輸出可能沒套用（見 §2 第 2 點），回報 AI科學家。
  - 打開 `evals/out/DIRC-output.json`，確認 `evidence_ref` 全在輸入清單內。

**正式比較（每個模型約 1 小時）**

- [ ] 7. 每個候選跑全部模組並錄製：
  `python evals/run_eval.py --live --model ollama_chat/<型號> --record evals/recordings/<型號>`
  同一模型跑 **3 次**（溫度已設 0，仍可能有變動），每次換一個 `--record` 目錄。
- [ ] 8. 每次記下：各模組結束碼、降級筆數、`[警告] 簡體字`、各模組 `latency_ms`、記憶體尖峰（工作管理員或 `ollama ps`）。
- [ ] 9. 人工看一次輸出：DIRC 理由是否通順、DLVR 摘要有沒有寫出證據裡沒有的數字、有沒有簡體字。

**決定（約 30 分鐘）**

- [ ] 10. 選型規則，依序比：
  (a) 3 次都沒有 ERROR；
  (b) 降級筆數最少；
  (c) 沒有簡體字；
  (d) 單次 DLVR 耗時在展示可接受範圍內（**門檻待 PM 定**，本清單不編數字）。
- [ ] 11. 結果寫回 `local-model-recommendation.md`（型號、硬體、實測數字）與 ADR-009 待確認第 2 項；選中模型的錄製檔留在 `recordings/` 供之後乾跑回歸。
- [ ] 12. 回報 PM：選定型號、三次結束碼、未解決問題。

這份實測**不是 production 評估**：樣本只有種子資料，只用來挑 demo 能穩定展示的型號。
