# course_utils：開發用的小工具

這個資料夾放的是開發、提交前要手動執行的工具程式，不是後端服務的一部分，啟動 API 時不會載入。

| 檔案 | 做什麼 |
|---|---|
| `export_openapi.py` | 匯出後端的 API 規格（OpenAPI JSON）到 `docs/openapi.json`，給前端串接用；也能檢查規格有沒有過期 |

---

## export_openapi.py：匯出 API 規格

### 這是什麼

後端用 FastAPI 寫，FastAPI 會依照 `app/routers/` 的路由和 `schemas.py` 的資料格式，自動產生一份描述所有 API 的規格，稱為 OpenAPI。內容包括：

- 有哪些 API 路徑、用哪個 HTTP 方法（GET／POST／PUT…）
- 每支 API 要帶哪些參數、Request 送什麼格式
- Response 回傳什麼格式、有哪些欄位和選項值

這支程式把這份規格存成 `docs/openapi.json` 並提交到 Git。前端照著這份檔案串接，不用一直問後端「這支 API 要傳什麼」。

### 怎麼用

在 `insightdock-backend` 資料夾執行：

```bash
# 重新產生 docs/openapi.json
python course_utils/export_openapi.py

# 只檢查 docs/openapi.json 是不是最新的（不會改檔案）
python course_utils/export_openapi.py --check
```

`--check` 的結果：

- 印出「docs/openapi.json 是最新的」→ 結束代碼 0，沒問題
- 印出「docs/openapi.json 已過期…」→ 結束代碼 1，表示程式裡的 API 和檔案對不上

### 什麼時候要執行

改了 `schemas.py` 或 `app/routers/` 底下的檔案，而且**是刻意要改 API**（新增欄位、改名稱、新增路徑等），就要：

1. 執行 `python course_utils/export_openapi.py` 重新匯出
2. 把更新後的 `docs/openapi.json` 和程式一起提交
3. 通知前端 API 有變動

如果只是重構、沒打算改 API，就不用匯出；用 `--check` 確認沒有不小心改到即可。

### 它比對的是「API 合約」

`--check` 不會逐字比對整份 JSON，因為不同版本的 FastAPI 產生的細節會有些微差異。它只比對前端真正依賴的部分：

- 每支 API 的路徑、HTTP 方法、參數
- Request 用哪個格式、成功回應（2xx）用哪個格式
- 每個格式有哪些欄位、哪些欄位必填、選項值（enum）有哪些

這些有任何一項不同，就判定為過期。

### 和測試的關係

`tests/test_openapi.py` 會 import 這支程式，跑 pytest 時自動檢查：

| 測試 | 檢查什麼 |
|---|---|
| `test_openapi_file_is_up_to_date` | `docs/openapi.json` 和目前程式一致（等同 `--check`） |
| `test_contract_detects_field_changes` | 確認比對真的有效：拿掉一個欄位或選項值時，要判定為不一致 |
| `test_public_paths_unchanged` | 前端依賴的 API 路徑清單沒有被拿掉或改名 |

所以**不能刪掉這支程式**，否則上面 3 個測試會失敗。測試失敗時代表有人改到 API 格式：確認是刻意的變動，就重新匯出並通知前端；不是刻意的，就把程式改回來。

### 程式裡的函式

| 函式 | 做什麼 |
|---|---|
| `current_spec()` | 載入 `app.main` 的 FastAPI app，取得目前程式產生的 OpenAPI 規格 |
| `render()` | 把規格轉成排序好、縮排過的 JSON 文字（輸出的檔案內容） |
| `saved_spec()` | 讀出已提交的 `docs/openapi.json` |
| `contract(spec)` | 從規格中取出「API 合約」部分，用來比對 |
| `is_up_to_date()` | 比對已提交的檔案和目前程式的合約是否一致 |
| `main()` | 命令列入口：有 `--check` 就只檢查，沒有就寫入 `docs/openapi.json` |

### 依賴

- 會 import `app.main`，所以後端本身要能正常 import（相關套件見 `requirements.txt`）
- 其他只用 Python 標準函式庫（`argparse`、`json`、`re`、`copy`、`pathlib`）
- 輸出檔：`docs/openapi.json`；使用者：`tests/test_openapi.py`、前端
