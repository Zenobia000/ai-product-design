# tests：自動化測試

這個資料夾是後端的自動化測試（pytest），用來確認程式改動後功能沒有壞掉。**不會連網、不會呼叫真的大語言模型、不會碰資料庫**，所有外部服務都用假的代替，所以在自己電腦上隨時可以跑。

目前共 143 個測試。

> ⚠️ **請不要刪除這個資料夾或裡面的任何檔案。**
>
> - 這些檔案不會在後端執行時載入，看起來像「多餘的」，但它們是全組共用的安全網：任何人改了程式，跑一次 `pytest` 就知道有沒有把別人的功能弄壞。
> - 刪掉後程式照樣能啟動，**所以壞掉也不會有人發現**，直到 Demo 或前端串接時才出事。
> - `conftest.py` 不是測試，但所有測試都靠它設定環境，刪了會整批失敗。
> - `test_openapi.py` 守住和前端約定好的 API 格式，`test_redact.py`、`test_permissions.py` 守住個資與權限，這三個尤其不能拿掉。
> - `__pycache__/` 是 Python 自動產生的快取，可以刪，也已經列在 `.gitignore`，不會上傳。
>
> 測試跟你的修改衝突時，不要直接刪測試：先確認是程式寫錯還是規格真的改了，規格改了就連同測試一起更新，並通知該模組的負責人。

---

## 怎麼跑

在 `insightdock-backend` 資料夾執行：

```bash
# Windows（用專案的虛擬環境）
.venv\Scripts\python -m pytest

# 只跑某一個檔案
.venv\Scripts\python -m pytest tests/test_agent_0.py

# 只跑名稱含有某段文字的測試
.venv\Scripts\python -m pytest -k budget

# 顯示每個測試的名稱與結果
.venv\Scripts\python -m pytest -v
```

### 目前預期的結果：141 passed、2 skipped

整個後端目前**先不串接大語言模型**（`llm/registry.py` 的 `LLM_CONNECTED = False`，#0 的 `ModelGateway` 也暫時一律回 fake 模式），所以 `test_agent_0.py` 裡這 2 個需要 #0 真的走到模型呼叫的測試會自動跳過（skipped），這是預期的：

- `test_local_failure_never_falls_back_to_cloud`
- `test_cloud_planner_uses_llm_and_records_estimated_cost`

把 `LLM_CONNECTED` 改成 `True` 後，這 2 個會自動恢復執行；#0 串接 LLM 後（方法見 `app/agents/agent_00_orchestrator/README.md`）應該全部通過。**只要出現任何 failed，就是程式有問題。**

---

## 每個檔案在測什麼

| 檔案 | 測試數 | 測什麼 | 對應程式 |
|---|---|---|---|
| `conftest.py` | — | 共用設定，不是測試本身（見下方） | — |
| `test_agent_0.py` | 27 | #0 調度 Agent：依 Notion 分工頁與流程圖逐項驗證 | `app/agents/agent_00_orchestrator/` |
| `test_ai_models.py` | 20 | 三個模型：模擬受訪者、AI 訪談主持、報告草稿 | `app/agents/`、`app/routers/ai_models.py` |
| `test_analyze.py` | 4 | AI 分析的出處檢查、模型失敗時退回規則版 | `app/pipeline/analyze.py` |
| `test_api.py` | 6 | 走完 Demo 主流程：建立訪談 → 上傳錄影 → 轉錄、遮蔽、分析 → 研究員確認 → 客戶看結論 | `app/routers/interviews.py`、`app/pipeline/` |
| `test_llm_provider.py` | 17 | LLM 介面：解析模型回覆的 JSON、重試規則、錯誤處理 | `llm/` |
| `test_open_design_client.py` | 53 | Open Design 原型產生服務的 client：送出、輪詢、下載、各種錯誤 | `app/agents/open_design_client.py` |
| `test_openapi.py` | 3 | API 規格沒有被意外改動 | `course_utils/export_openapi.py`、`docs/openapi.json` |
| `test_permissions.py` | 8 | 權限與審核閘門：誰能看什麼、未核准的結論不能進報告 | `app/auth.py`、`app/routers/` |
| `test_redact.py` | 5 | 個資遮蔽規則：姓名、電話、身分證、Email | `app/pipeline/redact.py` |

### `conftest.py`：所有測試共用的設定

pytest 會自動先載入這個檔案。它做三件事：

1. **把環境設成測試模式**：假的轉錄與語者分離、假的 LLM、不驗證登入（`AUTH_DISABLED=true`），不需要任何金鑰或外部服務。
2. **提供 `StubLLM`**：測試用的假模型，可以指定它要回傳什麼、或故意丟出錯誤，並記下收到的 prompt，用來檢查「送給模型的是不是遮蔽後的文字」。用法：`set_llm(StubLLM(reply={...}))`。
3. **每個測試結束後自動還原模型設定**（`set_llm(None)`），避免測試互相影響。

### `test_agent_0.py`：#0 調度 Agent（27 個）

| 類別 | 驗證內容 |
|---|---|
| 0→1 找方向 | 派工研究後停在專家問卷；概念要有 roadmap、驗證方式與證據矩陣；轉向會帶新問題回到拆解任務；停止會結案 |
| 1→100 測試與改版 | 推進後跨階段交接並鎖定測試版本；測試條件改了要另存新版；退回改版會重出方案；複測未達標不能採用 |
| 成果交付 | 從開案一路走到交付與上線成效；從既有產品開案；下一輪必須接在已交付的上一輪後面 |
| 資料分級路由 | 分級不明全走地端；公開資料走雲端但原型與受測者資料留在地端；問題含個資會被當成機敏並遮蔽；依任務難度選模型 |
| 預算與失敗處理 | 地端失敗絕不改送雲端；預算用完會擋下計費工作但人工流程照常；失敗可重試或人工補上；逾時會記下原因 |
| 狀態與防呆 | 同一個 idempotency key 只建立一筆；同時送出相同內容只執行一次；送錯把關點會被拒絕；背景模式可輪詢；不合法或沒權限的請求不會推進流程 |

### `test_ai_models.py`：三個模型（20 個）

- **模擬受訪者**：必須有人設；fake 模式要標明是規則版；送給模型和模型回覆的內容都要遮蔽個資；模型失敗要回報。
- **AI 訪談主持**：必須有訪綱；規則版會照訪綱逐題問。
- **報告草稿**：只能引用已核准的結論；模型捏造的出處會被拿掉；只有研究員能建立、編輯、核准。
- **對話與權限**：對話只有建立者看得到；關閉後唯讀；只有建立者能關閉。
- **給客戶的報告**：草稿核准前顯示結論、核准後顯示客戶版；引用的結論被撤回時草稿要跟著撤下；資料保存期限到期時草稿一起刪除。

### `test_llm_provider.py`：LLM 介面（17 個）

用 `httpx.MockTransport` 模擬各家 API 的回應，**不會真的連網**。驗證：能解析各種包裝（`<think>`、```` ```json ````、前後夾說明文字）；JSON 錯誤會重試、超過次數放棄；暫時性錯誤（5xx、連線失敗）會重試，金鑰錯誤不重試；供應商不支援 JSON 模式時自動改用 prompt 要求 JSON。

### `test_open_design_client.py`：Open Design client（53 個）

測試前會自動把環境設成「離線、時間可控」，**不會真的連到 Open Design 服務**。驗證送出設計任務、輪詢進度、下載原型的正常流程，以及設定錯誤、逾時、各種 HTTP 錯誤、不安全或過大的下載檔案等情況都會被正確擋下。

---

## 寫新測試的慣例

- 檔名用 `test_*.py`，函式名稱用 `test_` 開頭，名稱直接寫出「預期的行為」，例如 `test_roadmap_stop_closes_run`。
- 需要模擬模型回覆時用 `conftest.py` 的 `StubLLM`，不要連真的 API。
- 打 API 用 FastAPI 的 `TestClient`；切換角色用 header `X-Dev-Role`（`researcher`／`team`／`client`）。
- 要在測試中暫時改設定或替換物件，用 pytest 的 `monkeypatch`，測試結束會自動還原。
- 每個檔案開頭寫一句 docstring，說明這個檔案在測什麼。

---

## 測試失敗時

| 失敗的檔案 | 通常代表 |
|---|---|
| `test_openapi.py` | 有人改到 API 格式。刻意的就執行 `python course_utils/export_openapi.py` 重新匯出並通知前端；不是刻意的就把程式改回來（見 `course_utils/README.md`） |
| `test_redact.py`、`test_permissions.py` | 個資遮蔽或權限出問題，**最優先處理**，可能讓客戶看到不該看的資料 |
| 其他 | 先看失敗訊息和測試名稱，找到對應的程式（上表「對應程式」欄），通知該模組的負責人 |
