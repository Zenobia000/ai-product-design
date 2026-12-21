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
├── test_checks.py   # 總執行入口
└── out/             # run_eval 產物，不進版控
```

**一個指令跑完全部**（每個檢查器 × 合格／錯誤資料，加上 run_eval 三組乾跑，共 17 個案例）：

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
