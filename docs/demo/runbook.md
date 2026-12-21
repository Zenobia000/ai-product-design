# demo 現場操作手冊（runbook）

> **版本:** v0.1 | **更新:** 2026-12-21 | **狀態:** 草稿（任務 T77）
>
> **讀者**：展示當天操作電腦的人。照順序做就能完成，不需要懂程式。
>
> **搭配**：講稿與每一步要指什麼，見 [`docs/design/demo-script.md`](../design/demo-script.md)；本手冊只管「機器怎麼開、壞了怎麼救」。
>
> **前提（目前狀態）**：
> - 展示機＝目前這台 Windows（RX 5700 XT，Ollama 走 Vulkan），**是否正式定為展示機待確認**。
> - 本機模型 `qwen3-vl:8b-instruct`，模型檔在 `D:\ollama\models`。
> - 產品端的「回放模式」（T68）**尚未完成**，§5 分「目前可用」與「回放模式上線後」兩種做法。

---

## 0. 前一天（約 1 小時）

- [ ] 照 §1～§4 完整走一遍，記下每一步實際花多久。
- [ ] 確認 `evals/recordings/demo-backup/` 裡有 7 份檔案：PREC、DIRC、DLVR、GUIDE、GUIDE_REFUSE、GUIDE_REVISE、ONPR。
- [ ] 跑一次 `python evals/test_checks.py`，最後一行應為「全部通過」。
- [ ] 筆電接電源，關閉 Windows 自動更新與睡眠：設定 → 系統 → 電源 → 螢幕與睡眠都設「永不」。
- [ ] 關掉 Discord、瀏覽器分頁等不需要的程式，展示機記憶體只有 32 GB，模型會佔約 6 GB 顯示記憶體，另有數 GB 主記憶體。

---

## 1. 開機與確認模型（約 5 分鐘）

1. 開機、登入。
2. 開 PowerShell，確認模型在 D 槽：

   ```powershell
   [Environment]::GetEnvironmentVariable("OLLAMA_MODELS","User")   # 應顯示 D:\ollama\models
   ollama list                                                      # 應只有 qwen3-vl:8b-instruct，約 6.2 GB
   ```

   - **`ollama` 不是可辨識的指令**：改用完整路徑 `& "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" list`。
   - **清單是空的**：伺服器沒讀到 D 槽設定。照 §7「模型清單是空的」處理。
3. 確認伺服器有在跑，並且用的是 GPU：

   ```powershell
   (Invoke-WebRequest http://localhost:11434/api/version -UseBasicParsing).Content   # 應回版本號
   ```

   沒回應時，手動啟動（視窗保持開著）：

   ```powershell
   $env:OLLAMA_MODELS = "D:\ollama\models"
   & "$env:LOCALAPPDATA\Programs\Ollama\ollama.exe" serve
   ```

---

## 2. 啟動系統（約 5～10 分鐘）

在專案資料夾開 PowerShell：

```powershell
$env:POSTGRES_PASSWORD = "<現場自己設的密碼，不要寫進檔案>"
$env:INSIGHTDOCK_MODEL_CLIENT = "litellm"     # 用本機真模型；要用替身就改成 fake（見 §5）
docker compose up -d --build
docker compose ps                              # db、api、worker、web 都應為 running／healthy；migrate 應為 exited (0)
```

- 打開瀏覽器到 `http://localhost:5173`（前端）；API 健康檢查：`http://localhost:8000/demo/accounts` 應回帳號清單。
- **用真模型時**：api 的映像檔要含 LiteLLM。若 api 日誌出現 `No module named 'litellm'`，改用 `docker compose build --build-arg INSTALL_LLM=1 api worker` 重建（見 `backend/README.md`）。
- 種子資料在 api 啟動時自動載入。要手動重載：`docker compose exec api python scripts/load_seed.py`，畫面會列出各專案的 id。

---

## 3. 暖機（約 2 分鐘，**一定要做**）

本機模型第一次呼叫要先載入顯示卡，會多花 30～40 秒。展示前先讓它熱起來：

```powershell
python evals/run_eval.py --live --model ollama_chat/qwen3-vl:8b-instruct --modules DIRC
ollama ps          # 應顯示 qwen3-vl:8b-instruct、100% GPU
```

- 暖機後，每個 AI 步驟約 2～19 秒；實測數字見 `evals/README.md` §2.5 與 [`docs/ai/GUIDE-ai-output-spec.md`](../ai/GUIDE-ai-output-spec.md) §6。
- 模型閒置約 5 分鐘會自動卸載。若兩段展示之間隔很久，開場前再暖一次。

---

## 4. 展示中（照 demo-script）

每一個 AI 步驟都有預錄備援。現場等超過約 **30 秒**沒結果，就切換備援，不要讓觀眾乾等。

| 展示步驟（demo-script） | AI 動作 | 正常耗時（暖機後） | 備援檔 |
| --- | --- | --- | --- |
| 1-2 方向決策 | DIRC 證據分類 | 約 7 秒 | `demo-backup/DIRC.json` |
| 2-2 AI 預檢 | PREC 候選問題 | 約 9～12 秒 | `demo-backup/PREC.json` |
| 2-6 交付 | DLVR 三份草稿 | 約 8～19 秒 | `demo-backup/DLVR.json` |
| 2-7 地端 | ONPR 機敏分析 | 約 11 秒 | `demo-backup/ONPR.json` |
| 右側 AI 管家 | 引導／拒絕／修改建議 | 約 2～12 秒 | `demo-backup/GUIDE*.json` |

---

## 5. 現場出狀況時切換備援

### 5.1 目前可用的切換方式（回放模式上線前）

依影響從小到大，擇一使用：

**A. 換成替身模型，最快，約 1 分鐘**

```powershell
$env:INSIGHTDOCK_MODEL_CLIENT = "fake"
docker compose up -d api worker      # 只重啟 api、worker，資料不會不見
```

- 替身回傳固定的示範內容，畫面流程照樣走得完，但內容**不是**模型產生的。
- 口頭說明：「現場模型出了狀況，現在用替身示範流程，真模型的輸出我們事先錄好、人工核對過，等一下給大家看。」

**B. 在終端機播放人工核對過的錄製輸出（給觀眾看 AI 真的產出了什麼）**

```powershell
$env:PYTHONIOENCODING = "utf-8"
# 訂閱流程故事線：AI 預檢、交付、AI 管家、地端
python evals/run_eval.py --seed-set subscribe --modules PREC,DLVR,GUIDE,GUIDE_REFUSE,GUIDE_REVISE,ONPR --replay evals/recordings/demo-backup
# 0→1 方向決策
python evals/run_eval.py --modules DIRC --replay evals/recordings/demo-backup
```

- 每個模組會印出「[通過]」與結果，最後總結應全部結束碼 0。
- 要給觀眾看內容：打開 `evals/out/<模組>-output.json`，或 `evals/recordings/demo-backup/<模組>.json` 的 `fixes` 欄，說明哪裡經過人工修正。

**C. 改用畫面原型，模型和後端都不需要**

- 直接開 `design/prototypes/` 的 HTML，例如 `tria-prec.html`、`cmpr-dlvr.html`、`onpr-hndf.html`。內容是固定的種子，講稿 demo-script 本來就以它們為準。
- 適用：Docker 起不來、或後端整個掛掉。

### 5.2 回放模式上線後的方式（T68，**尚未完成，待工程確認指令**）

- 預期：模型閘道加「回放模式」，直接回傳 `evals/recordings/demo-backup/` 的內容；畫面標示與檢查流程和真模型相同。
- 切換方式預期類似 `INSIGHTDOCK_MODEL_CLIENT=replay`，再重啟 api、worker。實際變數名稱與步驟等 T68 完成後，由工程補進本節。
- 上線前，請照 5.1 的 A＋B 組合使用。

---

## 6. 重設資料（展示之間或彩排後）

```powershell
docker compose down -v        # -v 會刪掉資料庫內容（pgdata），回到全新狀態
docker compose up -d --build  # 重建後 api 會自動重載種子
```

- **只想重載種子、不刪其他資料**：`docker compose exec api python scripts/load_seed.py`（冪等，重複執行不會多出資料）。
- 專案 id 每次建庫都不同，要用名稱找（`GET /api/v1/projects`）。
- 原型 HTML 的資料：在頁面上按「重設」，或重新整理頁面。

---

## 7. 關機

```powershell
docker compose down            # 不加 -v，資料保留到下次
```

- Ollama 可以繼續跑；要停就到工作管理員結束 `ollama.exe`，模型檔留在 D 槽不受影響。

---

## 8. 常見故障與處理

| 症狀 | 可能原因 | 處理 |
| --- | --- | --- |
| `ollama list` 是空的，或模型又開始下載 | 伺服器沒讀到 `OLLAMA_MODELS`，用了 C 槽預設資料夾 | 結束 `ollama.exe`，照 §1 第 3 點手動以 D 槽啟動；**不要**在 C 槽重新下載 |
| `ollama ps` 顯示 CPU 而不是 GPU | 顯示卡驅動或 Vulkan 沒抓到 | 回應會慢約 5～10 倍：改用 §5.1 A＋B；事後看 `D:\ollama\logs\serve.err.log` 找 `inference compute` |
| AI 步驟超過 60 秒沒回應 | 模型冷啟動或卡住 | 切 §5.1；事後重跑 §3 暖機 |
| AI 回了空白、或畫面顯示「AI 回覆未通過檢查」 | 小模型輸出不合格，檢查器已擋下 | 這是**正常的防護**，可以照講稿說明「系統擋下不合格的 AI 輸出」；要繼續就切 §5.1 B |
| 結果裡有簡體字、數字怪怪的 | 小模型品質限制 | 不要現場解釋細節；改播 §5.1 B 的人工核對版 |
| `docker compose up` 報 `POSTGRES_PASSWORD` | 沒設密碼 | 照 §2 先設 `$env:POSTGRES_PASSWORD` |
| web 起不來（5173 沒回應） | 第一次 `npm install` 很慢，或前端錯誤 | 等 1～2 分鐘看 `docker compose logs web`；來不及就用 §5.1 C 的原型 |
| api 起不來 | migrate 失敗或資料庫沒好 | `docker compose logs migrate api`；來不及就用 §5.1 C |
| 系統記憶體不足、程式被關掉 | 32 GB 不夠用（模型＋Docker＋瀏覽器） | 關掉其他程式；必要時 `ollama stop qwen3-vl:8b-instruct` 釋放模型後改用 §5.1 A |
| 有人要求「讓 AI 直接幫我決定」 | — | 正好示範 AI 管家的拒絕：它會說明要由人在哪一頁決定 |

---

## 9. 待確認

| # | 事項 | 找誰 |
| --- | --- | --- |
| 1 | 這台是否正式定為展示機 | PM→使用者 |
| 2 | 回放模式（T68）的實際切換指令 | 工程開發1 |
| 3 | 前端（5173）上 AI 步驟的實際操作位置，目前講稿以原型 HTML 為準 | UIUX、工程 |
| 4 | 現場網路：本機模型不需要網路，但 `docker compose up --build` 第一次需要下載映像檔，**請前一天先 build 好** | — |
