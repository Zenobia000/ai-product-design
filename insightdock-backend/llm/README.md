# llm：可替換的 LLM 介面

整個後端呼叫大型語言模型都走這個套件。其他程式只認 `LLMProvider` 這個介面、用 `get_llm()` 取得目前的 provider，不直接呼叫某一家的 API。要換模型供應商時，新增一個 provider 類別，再到 `registry.py` 註冊即可。

規則：傳進來的 `system`／`user` 一律是**已經遮蔽個資的文字**，provider 不負責遮蔽。

> ⚠️ **目前整個後端先不串接大語言模型。** `registry.py` 的總開關 `LLM_CONNECTED = False`：不論 `LLM_PROVIDER` 設成什麼，`get_llm()` 一律回傳 `FakeProvider`，各模組自動改走規則版或示範資料，不會呼叫任何雲端或地端模型。要串接時把它改成 `True`，再設定 `LLM_PROVIDER=openai_compatible` 等環境變數。測試用 `set_llm()` 注入的假模型不受影響。

---

## 每個檔案在做什麼

| 檔案 | 做什麼 | 主要內容 |
|---|---|---|
| `__init__.py` | 對外介面：把下面四個檔案的公開名稱集中匯出，其他程式從這裡 import | `LLMError`、`LLMProvider`、`FakeProvider`、`OpenAICompatibleProvider`、`clean_reply`、`parse_json_reply`、`build_from_settings`、`get_llm`、`set_llm` |
| `base.py` | 定義所有 provider 都要遵守的介面，以及統一的錯誤類型 | `LLMProvider`（抽象類別）：`name` 供應商名稱、`enabled` 是否真的會呼叫模型、`chat_json(system, user, *, temperature=0.2) -> dict`；`LLMError`：呼叫失敗或回傳不能用，呼叫端收到後應退回規則版 |
| `parsing.py` | 把模型回覆的文字整理成 JSON 物件 | `clean_reply`：去掉推理模型的 `<think>…</think>`、```` ```json ```` 外框；`parse_json_reply`：解析成 dict，JSON 前後夾了說明文字時取第一個完整的 `{...}`，找不到就丟 `LLMError` |
| `providers.py` | 目前支援的兩種 provider 實作 | `FakeProvider`：不呼叫任何 API（預設，開發與測試用），`enabled=False`，呼叫端看到就改用規則版；`OpenAICompatibleProvider`：呼叫 OpenAI 相容的 `/chat/completions`，OpenAI、Gemini（相容端點）、Groq、本機 Ollama 都能用。會自動重試暫時性錯誤（408、409、429、5xx），金鑰或模型名稱錯（401、404 等）則不重試；供應商不支援 `response_format` 時會自動改成只靠 prompt 要求 JSON |
| `registry.py` | 依設定決定要用哪個 provider，並保存目前使用中的那一個 | 總開關 `LLM_CONNECTED`（目前 `False`，一律 fake）；`build_from_settings`：開關打開時依 `LLM_PROVIDER` 建立 provider；`get_llm`：取得目前的 provider（第一次呼叫時才建立）；`set_llm`：換掉目前的 provider（測試用，傳 `None` 代表下次依設定重建） |

---

## 依賴關係

### 套件內部（由上往下 import，沒有循環）

```text
__init__.py
   ├── registry.py ──→ providers.py、base.py、app.config（settings）
   ├── providers.py ──→ parsing.py、base.py、httpx
   ├── parsing.py  ──→ base.py
   └── base.py        （不依賴任何檔案，只用標準函式庫）
```

| 檔案 | 依賴套件內 | 依賴套件外 |
|---|---|---|
| `base.py` | 無 | 無（標準函式庫 `abc`） |
| `parsing.py` | `base.py` | 無（標準函式庫 `json`、`re`） |
| `providers.py` | `base.py`、`parsing.py` | `httpx`（已在 `requirements.txt`） |
| `registry.py` | `base.py`、`providers.py` | `app/config.py` 的 `settings` |
| `__init__.py` | 以上四個 | 無 |

### 會讀的設定（`app/config.py`，可用環境變數或 `.env` 覆寫）

| 環境變數 | 預設值 | 用途 |
|---|---|---|
| `LLM_PROVIDER` | `fake` | `fake` 或 `openai_compatible` |
| `CLOUD_BASE_URL`（或 `LLM_BASE_URL`） | `https://api.openai.com/v1` | API 位址，換成 Gemini／Groq／Ollama 的端點即可切換供應商 |
| `CLOUD_API_KEY`（或 `LLM_API_KEY`） | 空字串 | API 金鑰 |
| `CLOUD_MODEL`（或 `LLM_MODEL`） | `gpt-4o-mini` | 模型名稱 |
| `LLM_TIMEOUT` | `120` | 單次呼叫逾時（秒） |
| `LLM_MAX_ATTEMPTS` | `2` | 最多嘗試次數（含第一次） |

`CLOUD_*` 和課程 `.env` 的名稱相同，金鑰可以直接沿用；舊名稱 `LLM_*` 仍然有效，兩個都填時以 `LLM_*` 為準。

### 誰在用這個套件

| 使用者 | 用到的名稱 |
|---|---|
| `app/agents/_common.py` | `LLMError`、`LLMProvider`、`get_llm` |
| `app/agents/agent_1_role_play.py`、`agent_2_interview_host.py`、`agent_3_report_generator.py` | `LLMProvider` |
| `app/agents/agent_00_orchestrator/router.py` | `LLMError`、`LLMProvider`、`OpenAICompatibleProvider`、`get_llm` |
| `app/agents/agent_00_orchestrator/exceptions.py` | `LLMError` |
| `app/pipeline/analyze.py`、`coverage.py`、`llm.py` | `LLMError`、`LLMProvider`、`get_llm` |
| `tests/conftest.py`、`test_agent_0.py`、`test_ai_models.py`、`test_llm_provider.py`、`test_permissions.py` | `set_llm`、`LLMError`、`LLMProvider`、`OpenAICompatibleProvider`、`parse_json_reply` |

---

## 用法

```python
from llm import LLMError, get_llm

llm = get_llm()
if llm.enabled:
    try:
        data = llm.chat_json(system_prompt, redacted_text)   # 回傳 dict
    except LLMError:
        data = None   # 退回規則版，並記下原因
```

測試時換成假的 provider：

```python
from llm import set_llm

set_llm(MyStubProvider())   # 測試結束後 set_llm(None) 還原
```

新增供應商：繼承 `LLMProvider`、實作 `chat_json`，再到 `registry.py` 的 `build_from_settings` 加一個 `LLM_PROVIDER` 選項。
